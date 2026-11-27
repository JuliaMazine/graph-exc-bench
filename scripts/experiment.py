"""Freeze and collect text/structured Sol/Ollama experiments (Python standard library only)."""
import argparse
import contextlib
import hashlib
import json
import os
import platform
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from render_prompt import render
from validate import ROOT, local_file, task_source, validate


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    with path.open('x', encoding='utf-8') as output:
        json.dump(value, output, ensure_ascii=False, indent=2)
        output.write('\n')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


@contextlib.contextmanager
def progress(label):
    stopped = threading.Event()
    started = time.monotonic()

    def report():
        while not stopped.wait(15):
            print(f'  {label}: waiting for response ({int(time.monotonic() - started)}s elapsed)',
                  file=sys.stderr, flush=True)

    thread = threading.Thread(target=report, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stopped.set()
        thread.join()


def http(base, route, body=None, timeout=30):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(base.rstrip('/') + route, data=data,
                                     headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def model_info(config):
    base = config['collection']['ollama_url']
    tags = json.loads(http(base, '/api/tags'))['models']
    models = {}
    for model in config['models']:
        if model['provider'] == 'ollama':
            found = next((m for m in tags if m['name'] == model['model_snapshot']), None)
            if not found:
                raise ValueError(f"Model not installed: {model['model_snapshot']}")
            expected = model.get('expected_digest_prefix')
            if expected and not found['digest'].startswith(expected):
                raise ValueError('Installed model digest differs from pilot configuration')
            models[model['id']] = found
    return {'models': models, 'ollama_version': json.loads(http(base, '/api/version'))}


def resolve_codex(config):
    requested = os.environ.get('CODEX_BIN') or config['collection']['codex_binary']
    located = shutil.which(requested)
    if located:
        return str(Path(located).resolve())
    # Respect explicit paths and overrides; only auto-discover the default command.
    if requested == 'codex' and not os.environ.get('CODEX_BIN'):
        architecture = {'AMD64': 'x86_64', 'arm64': 'aarch64'}.get(
            platform.machine(), platform.machine())
        system = {'Linux': 'linux', 'Darwin': 'macos', 'Windows': 'windows'}.get(platform.system())
        executable = 'codex.exe' if system == 'windows' else 'codex'
        candidates = []
        for location in ('.vscode', '.vscode-server', '.vscode-insiders', '.vscode-server-insiders'):
            candidates.extend((Path.home() / location / 'extensions').glob(
                f'openai.chatgpt-*/bin/{system}-{architecture}/{executable}'))
        candidates = [p for p in candidates if p.is_file() and os.access(p, os.X_OK)]
        if candidates:
            return str(max(candidates, key=lambda p: p.stat().st_mtime).resolve())
    raise ValueError(f'Codex executable not found: {requested}. Install Codex or set '
                     'CODEX_BIN to the full path of your executable.')


def preflight(config):
    info = model_info(config)
    binary = resolve_codex(config)
    info['codex_binary'] = binary
    for args in ([binary, '--version'], [binary, 'login', 'status']):
        proc = subprocess.run(args, capture_output=True, text=True, timeout=30)
        if proc.returncode:
            raise ValueError(proc.stderr or proc.stdout)
        info[' '.join(args[1:])] = (proc.stdout + proc.stderr).strip()
    info['python'] = platform.python_version()
    return info


def prepare(config_path, destination, root=ROOT):
    config = read(config_path)
    validate(root)
    if config['modality'] != 'text' or config['status'] != 'pilot':
        raise ValueError('This collector requires text modality and pilot status')
    input_mode = config.get('input_mode', 'text')
    if input_mode not in ('text', 'structured'):
        raise ValueError('Unsupported text input mode')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', config['experiment_id']):
        raise ValueError('Invalid experiment ID')
    models = config['models']
    if len({m['id'] for m in models}) != len(models):
        raise ValueError('Duplicate model IDs')
    for model in models:
        if not re.fullmatch(r'[A-Za-z0-9_-]+', model['id']):
            raise ValueError('Invalid model ID')
        if model['provider'] not in ('codex_cli', 'ollama'):
            raise ValueError('Unsupported provider')
    tasks = config['pilot_task_ids']
    if not tasks or len(set(tasks)) != len(tasks):
        raise ValueError('Pilot task IDs must be nonempty and unique')
    if set(tasks) & set(config['main_task_ids']):
        raise ValueError('Pilot and main task IDs overlap')
    files = {'prompts/system.md', 'prompts/code.md', 'prompts/no_code.md',
             'data/raw/sources.json', 'scripts/experiment.py', 'scripts/render_prompt.py',
             'scripts/validate.py', 'templates/run_metadata.json', 'templates/assessment.json'}
    if input_mode == 'structured':
        files.update(('scripts/structured_tasks.py', 'data/structured/manifest.json',
                      'data/structured/task.schema.json'))
    requests = {}
    units = []
    for task_id in tasks:
        task_path = f'data/tasks/{task_id}.json'
        task = read(local_file(task_path, root))
        files.update((task_path, task_source(task, root)['path']))
        if input_mode == 'structured':
            record_path = f'data/structured/tasks/{task_id}.json'
            record = read(local_file(record_path, root))
            files.add(record_path)
        else:
            files.add(task['transcription_path'])
        for track in config['tracks']:
            request = render(task, track, root=root, input_mode=input_mode)
            if input_mode == 'structured':
                if request['attachments']:
                    raise ValueError('Structured requests must have zero attachments')
                request['structured_input'] = {
                    'record_path': record_path,
                    'record_sha256': digest(local_file(record_path, root).read_bytes()),
                    'manifest_sha256': digest(local_file('data/structured/manifest.json', root).read_bytes()),
                    'source_pdf_sha256': record['source']['sha256'],
                    'review_status': record['review']['status'],
                    'independent_review_status': record['review']['independent_review']}
            request_name = f'{task_id}.{track}.json'
            requests[request_name] = request
            for model in models:
                for repetition in range(1, config['repetitions'] + 1):
                    units.append({'run_id': f'{task_id}.{model["id"]}.{track}.r{repetition}',
                                  'task_id': task_id, 'track': track, 'model_id': model['id'],
                                  'repetition': repetition, 'request_file': request_name})
    random.Random(config['order_seed']).shuffle(units)
    if not units:
        raise ValueError('Empty schedule')
    for index, unit in enumerate(units, 1):
        unit['scheduled_order'] = index
    hashes = {name: digest(local_file(name, root).read_bytes()) for name in sorted(files)}
    revision = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=root, text=True,
                              capture_output=True, check=True).stdout.strip()
    destination.mkdir(parents=True, exist_ok=False)
    (destination / 'requests').mkdir()
    (destination / 'runs').mkdir()
    save(destination / 'config.json', config)
    for name, request in requests.items():
        save(destination / 'requests' / name, request)
    (destination / 'system.md').write_bytes((root / 'prompts/system.md').read_bytes())
    save(destination / 'order.json', units)
    frozen = ['config.json', 'order.json', 'system.md'] + [f'requests/{n}' for n in requests]
    save(destination / 'manifest.json', {
        'prepared_at': now(), 'repo_commit': revision, 'source_hashes': hashes,
        'frozen_hashes': {name: digest((destination / name).read_bytes()) for name in frozen},
        'note': 'Working-tree content is pinned by hashes even if not committed.'})
    return units


def verify_frozen(directory, root=ROOT):
    manifest = read(directory / 'manifest.json')
    for folder, hashes in ((root, manifest['source_hashes']),
                           (directory, manifest['frozen_hashes'])):
        for name, expected in hashes.items():
            if digest(local_file(name, folder).read_bytes()) != expected:
                raise ValueError(f'Frozen input changed: {name}; prepare a new experiment directory')
    return read(directory / 'config.json')


def codex_command(binary, model, system_path, workdir, answer):
    command = [binary, 'exec', '--ignore-user-config', '--ignore-rules', '--ephemeral',
               '--skip-git-repo-check', '--sandbox', 'read-only', '--json',
               '--color', 'never', '--cd', str(workdir), '--model', model['model_snapshot'],
               '--output-last-message', str(answer)]
    overrides = {
        'model_instructions_file': str(system_path.resolve()),
        'model_reasoning_effort': model['reasoning_setting'],
        'web_search': 'disabled', 'agents.enabled': False, 'project_doc_max_bytes': 0,
        'developer_instructions': '', 'approval_policy': 'never',
    }
    for key, value in overrides.items():
        command += ['-c', key + '=' + json.dumps(value)]
    # Per-invocation overrides; never change the user's Codex defaults.
    for feature in ('shell_tool', 'shell_snapshot', 'apps', 'plugins', 'hooks',
                    'multi_agent', 'multi_agent_v2', 'memories', 'browser_use',
                    'browser_use_external', 'computer_use', 'image_generation',
                    'view_image', 'skill_search', 'skill_mcp_dependency_install',
                    'goals', 'sleep_tool', 'artifact', 'code_mode_host'):
        command += ['--disable', feature]
    return command + ['-']


def parse_codex(raw):
    events = []
    observed = []
    usage = None
    failed = False
    for line in raw.splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        events.append(event)
        if event.get('type') == 'turn.completed':
            usage = event.get('usage')
        if event.get('type') in ('turn.failed', 'error'):
            failed = True
        item = event.get('item', {})
        # Nonfatal runtime diagnostic items can precede a successful completed turn.
        # Top-level error/turn.failed events above still fail collection.
        if item.get('type') and item['type'] not in ('agent_message', 'reasoning', 'error'):
            observed.append(item)
    return events, observed, usage, failed


def collect_unit(directory, config, unit, root=ROOT):
    model = next(m for m in config['models'] if m['id'] == unit['model_id'])
    request = read(directory / 'requests' / unit['request_file'])
    run_dir = directory / 'runs' / unit['run_id']
    run_dir.mkdir(exist_ok=False)  # Never overwrite an earlier response or interrupted run.
    (run_dir / 'attempts').mkdir()
    metadata = read(root / 'templates/run_metadata.json')
    metadata.update({k: unit[k] for k in ('run_id', 'task_id', 'track', 'repetition', 'scheduled_order')})
    metadata.update(experiment_id=config['experiment_id'], started_at_utc=now(),
                    repo_commit=read(directory / 'manifest.json')['repo_commit'],
                    config_sha256=digest((directory / 'config.json').read_bytes()),
                    rendered_request_sha256=request['request_sha256'],
                    provider=model['provider'], model_requested=model['model_snapshot'],
                    settings_requested=model, input_mode=request['input_mode'],
                    target_locator=request['target_locator'], collection_status='failed')
    metadata['attachments'] = request['attachments']
    if request['input_mode'] == 'structured':
        metadata['structured_input'] = request['structured_input']
    save(run_dir / 'rendered_request.json', request)
    timeout = config['generation_limits']['timeout_seconds']
    start = time.monotonic()
    try:
        if model['provider'] == 'ollama':
            environment = model_info(config)
            save(run_dir / 'environment.json', environment)
        else:
            metadata['protocol_deviations'].extend([
                'Codex CLI may add runtime context and change instruction roles; not a direct API request.',
                'Codex CLI output-token limit is not enforced; compute budgets differ between providers.',
                'Requested tool features disabled; absence of tool calls does not prove an empty tool catalog.'
            ])
        for index in range(config['retry_policy']['max_retries'] + 1):
            attempt = run_dir / 'attempts' / f'{index + 1:02d}'
            attempt.mkdir()
            metadata['attempt_ids'].append(attempt.name)
            error_kind = None
            try:
                if model['provider'] == 'ollama':
                    payload = {'model': model['model_snapshot'], 'messages': request['messages'],
                               'stream': False, 'think': model['think'],
                               'options': {key: model[key] for key in
                                           ('temperature', 'top_p', 'top_k', 'num_ctx', 'seed')}}
                    payload['options']['num_predict'] = config['generation_limits']['max_output_tokens']
                    save(attempt / 'request.json', payload)
                    with progress(model['model_snapshot']):
                        raw = http(config['collection']['ollama_url'], '/api/chat', payload, timeout)
                    (attempt / 'response.json').write_bytes(raw)
                    response = json.loads(raw)
                    message = response.get('message', {})
                    answer = message.get('content', '')
                    metadata.update(model_actual=response.get('model'),
                                    input_tokens=response.get('prompt_eval_count'),
                                    output_tokens=response.get('eval_count'),
                                    finish_reason=response.get('done_reason'),
                                    tool_calls_observed=message.get('tool_calls', []))
                    if not response.get('done') or message.get('tool_calls'):
                        raise ValueError('Incomplete response or unexpected tool call')
                    metadata['settings_actual'] = {'model_digest': environment['models'][model['id']]['digest']}
                else:
                    with tempfile.TemporaryDirectory(prefix='graph-bench-') as tmp:
                        answer_path = Path(tmp) / 'answer.txt'
                        command = codex_command(resolve_codex(config), model,
                                                directory / 'system.md', Path(tmp), answer_path)
                        payload = {'command': command, 'stdin': request['messages'][1]['content'],
                                   'instructions': request['messages'][0]['content']}
                        save(attempt / 'request.json', payload)
                        try:
                            with progress(model['model_snapshot']):
                                proc = subprocess.run(command, input=payload['stdin'].encode(),
                                                      capture_output=True, timeout=timeout, cwd=tmp)
                        except subprocess.TimeoutExpired as error:
                            (attempt / 'events.jsonl').write_bytes(error.stdout or b'')
                            (attempt / 'stderr.txt').write_bytes(error.stderr or b'')
                            raise
                        (attempt / 'events.jsonl').write_bytes(proc.stdout)
                        (attempt / 'stderr.txt').write_bytes(proc.stderr)
                        events, calls, usage, failed = parse_codex(proc.stdout.decode())
                        save(attempt / 'response.json', {'events': events, 'exit_code': proc.returncode})
                        metadata.update(tool_calls_observed=calls, token_usage=usage,
                                        finish_reason='error' if proc.returncode or failed else 'completed')
                        metadata['runtime_diagnostics'] = [event['item'] for event in events
                                                          if event.get('item', {}).get('type') == 'error']
                        if usage:
                            metadata.update(input_tokens=usage.get('input_tokens'),
                                            output_tokens=usage.get('output_tokens'))
                        if proc.returncode or failed:
                            raise ValueError('Codex failed; see retained events and stderr')
                        if calls:
                            raise ValueError('Unexpected Codex tool/activity item; see retained events')
                        answer = answer_path.read_text(encoding='utf-8') if answer_path.exists() else ''
                (attempt / 'response.txt').write_text(answer, encoding='utf-8')
                if not answer.strip():
                    raise ValueError('Empty final answer (possibly thinking exhausted the token budget)')
                metadata['actual_request_sha256'] = digest((attempt / 'request.json').read_bytes())
                for name in ('request.json', 'response.json', 'response.txt'):
                    shutil.copyfile(attempt / name, run_dir / name)
                metadata['collection_status'] = 'collected'
                metadata.pop('last_error', None)
                break
            except urllib.error.HTTPError as error:
                (attempt / 'http_error.txt').write_bytes(error.read())
                error_kind = 'provider_unavailable' if error.code == 429 or error.code >= 500 else 'request_error'
                message = str(error)
            except (TimeoutError, subprocess.TimeoutExpired) as error:
                error_kind, message = 'timeout', str(error)
            except urllib.error.URLError as error:
                error_kind, message = 'transport_error', str(error)
            except (ValueError, OSError) as error:
                error_kind, message = 'collection_error', str(error)
            save(attempt / 'error.json', {'kind': error_kind, 'message': message, 'at': now()})
            metadata['last_error'] = {'kind': error_kind, 'message': message}
            if error_kind not in config['retry_policy']['only']:
                break
    except KeyboardInterrupt:
        metadata.update(collection_status='interrupted',
                        last_error={'kind': 'user_interrupt', 'message': 'Interrupted with Ctrl+C'})
        if 'attempt' in locals():
            save(attempt / 'error.json', {**metadata['last_error'], 'at': now()})
        raise
    except Exception as error:
        metadata['last_error'] = {'kind': 'preflight_error', 'message': str(error)}
    finally:
        metadata.update(ended_at_utc=now(), latency_seconds=time.monotonic() - start)
        save(run_dir / 'metadata.json', metadata)
        assessment = read(root / 'templates/assessment.json')
        assessment.update(experiment_id=config['experiment_id'], run_id=unit['run_id'],
                          task_id=unit['task_id'], track=unit['track'])
        save(run_dir / 'assessment.json', assessment)
    return metadata


def status(directory):
    units = read(directory / 'order.json')
    counts = {}
    for unit in units:
        run = directory / 'runs' / unit['run_id']
        state = read(run / 'metadata.json')['collection_status'] if (run / 'metadata.json').exists() else (
            'interrupted' if run.exists() else 'pending')
        counts[state] = counts.get(state, 0) + 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('prepare', 'preflight'):
        command = sub.add_parser(name)
        command.add_argument('--config', type=Path, default=ROOT / 'configs/calibration.qwen14b.structured.json')
        if name == 'prepare':
            command.add_argument('--output', type=Path)
    for name in ('collect', 'status'):
        command = sub.add_parser(name)
        command.add_argument('directory', type=Path)
        if name == 'collect':
            command.add_argument('--limit', type=int, default=1,
                                 help='Maximum new units; default 1. Existing runs are never repeated.')
    args = parser.parse_args()
    try:
        if args.command == 'preflight':
            config = read(args.config)
            if config.get('experiment_kind') == 'configuration_calibration':
                raise ValueError('Use scripts/calibrate_qwen.py preflight for the GPU-guarded calibration')
            print(json.dumps(preflight(config), ensure_ascii=False, indent=2))
        elif args.command == 'prepare':
            if read(args.config).get('experiment_kind') == 'configuration_calibration':
                raise ValueError('Use scripts/calibrate_qwen.py prepare to freeze condition budgets and seeds')
            destination = args.output or ROOT / 'results' / read(args.config)['experiment_id']
            units = prepare(args.config, destination)
            print(f'Prepared {len(units)} units in {destination}; no model calls made.')
        elif args.command == 'status':
            print(json.dumps(status(args.directory), indent=2))
        else:
            directory = args.directory.resolve()
            config = verify_frozen(directory)
            if config.get('experiment_kind') == 'configuration_calibration':
                raise ValueError('Use scripts/calibrate_qwen.py launch for condition settings and the GPU guard')
            if args.limit < 1:
                raise ValueError('--limit must be positive')
            info = preflight(config)
            selected = [u for u in read(directory / 'order.json')
                        if not (directory / 'runs' / u['run_id']).exists()][:args.limit]
            if not selected:
                print('No pending units. Failed/interrupted runs are retained and never silently repeated.')
            for unit in selected:
                print(f'Collecting {unit["run_id"]}', flush=True)
                result = collect_unit(directory, config, unit)
                save(directory / 'runs' / unit['run_id'] / 'preflight.json', info)
                print(result['collection_status'], flush=True)
                if result['collection_status'] != 'collected':
                    raise ValueError(f'Collection stopped after failure: {result.get("last_error")}')
    except KeyboardInterrupt:
        parser.exit(130, '\nInterrupted. Attempt retained; continuation skips existing runs.\n')
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f'Error: {error}\n')


if __name__ == '__main__':
    main()
