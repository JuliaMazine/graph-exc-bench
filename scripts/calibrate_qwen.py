"""Freeze and run the fully scheduled Qwen settings calibration, without adaptive fallbacks."""
import argparse
import contextlib
import csv
import fcntl
import json
import os
import random
import statistics
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from experiment import ROOT, collect_unit, digest, http, model_info, now, prepare, read, save, verify_frozen

DEFAULT_CONFIG = ROOT / 'configs/calibration.qwen14b.structured.json'


def resolved_config(config, unit):
    result = json.loads(json.dumps(config))
    model = next(m for m in result['models'] if m['id'] == unit['model_id'])
    model['seed'] = config['repetition_seeds'][unit['repetition'] - 1]
    result['generation_limits']['max_output_tokens'] = model['max_output_tokens']
    return result, model


def prepare_calibration(config_path, directory):
    config = read(config_path)
    if config.get('input_mode') != 'structured':
        raise ValueError('Next calibration requires structured inputs')
    if config.get('experiment_kind') != 'configuration_calibration':
        raise ValueError('Expected a calibration configuration')
    if (config['repetitions'] != len(config['repetition_seeds']) or
            config['repetitions'] != len(set(config['repetition_seeds']))):
        raise ValueError('Repetitions require distinct declared seeds')
    if {m['id'] for m in config['models']} != {'thinking', 'direct'} or config['collection']['fallbacks']:
        raise ValueError('Expected thinking/direct settings with no fallbacks')
    if any(m['provider'] != 'ollama' for m in config['models']):
        raise ValueError('Calibration supports local Ollama only')
    if len({(m['model_snapshot'], m['expected_digest_prefix']) for m in config['models']}) != 1:
        raise ValueError('Both conditions must use the same pinned checkpoint')
    for model in config['models']:
        if model['think'] != (model['id'] == 'thinking'):
            raise ValueError('Condition name and thinking setting disagree')
        if not 0 < model['max_output_tokens'] < model['num_ctx'] - 2048:
            raise ValueError('Generation budget must leave space for the input')
    if config['repetitions'] != 2 or len(config['pilot_task_ids']) != 6:
        raise ValueError('This calibration requires six tasks and two repetitions')
    original = prepare(config_path, directory)
    rng = random.Random(config['order_seed'])
    blocks = [(task, rep) for task in config['pilot_task_ids'] for rep in (1, 2)]
    rng.shuffle(blocks)
    lookup = {(u['task_id'], u['repetition'], u['track'], u['model_id']): u for u in original}
    order = []
    for task, repetition in blocks:
        tracks, conditions = list(config['tracks']), ['thinking', 'direct']
        rng.shuffle(tracks)
        rng.shuffle(conditions)
        for track in tracks:
            for condition in conditions:
                unit = lookup[(task, repetition, track, condition)]
                _, model = resolved_config(config, unit)
                unit['resolved_settings'] = {k: model[k] for k in
                                             ('seed', 'think', 'num_ctx', 'temperature', 'top_p',
                                              'top_k', 'max_output_tokens')}
                unit['scheduled_order'] = len(order) + 1
                order.append(unit)
    (directory / 'order.json').write_text(json.dumps(order, indent=2) + '\n')
    manifest = read(directory / 'manifest.json')
    manifest['frozen_hashes']['order.json'] = digest((directory / 'order.json').read_bytes())
    for path in (Path(__file__), config_path.resolve(), ROOT / 'docs/calibration.md'):
        relative = str(path.resolve().relative_to(ROOT))
        manifest['source_hashes'][relative] = digest(path.read_bytes())
    manifest['note'] += ' Per-condition budgets and repetition seeds are resolved before collection.'
    (directory / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (directory / 'telemetry').mkdir()
    verify_frozen(directory)
    print(f'Frozen {len(order)} units in {directory}; no generation requests made.')
    return order


def preflight(config):
    gpu = gpu_snapshot(config)
    if not gpu_available(config, gpu):
        raise ValueError(f'GPU not ready: {gpu}')
    info = model_info(config)
    model = next(m for m in config['models'] if m['id'] == 'thinking')
    load = {'model': model['model_snapshot'], 'prompt': '', 'stream': False,
            'keep_alive': '10m', 'options': {'num_ctx': model['num_ctx'], 'num_predict': 0}}
    response = json.loads(http(config['collection']['ollama_url'], '/api/generate', load, timeout=180))
    if response.get('response') or response.get('eval_count', 0):
        raise ValueError('Expected a load-only preflight without generated text')
    running = json.loads(http(config['collection']['ollama_url'], '/api/ps'))
    found = next((m for m in running['models'] if m['name'] == model['model_snapshot']), None)
    if not found or found.get('context_length') != model['num_ctx']:
        raise ValueError('Could not confirm the requested 32768 context')
    if not found.get('size') or found.get('size_vram') != found['size']:
        raise ValueError('Larger context is not fully on GPU; no calibration responses will be collected')
    info.update(checked_at=now(), gpu_before_load=gpu, gpu_after_load=gpu_snapshot(config), load_request=load,
                load_response=response, loaded_model=found)
    return info



def ollama_server_identity(pid):
    """Identify a runner's stable server parent, including start time against PID reuse."""
    try:
        proc = Path('/proc') / str(pid)
        argv = (proc / 'cmdline').read_bytes().decode().split('\0')
        if len(argv) < 2 or Path(argv[0]).name != 'ollama' or argv[1] != 'runner':
            return None
        parent_pid = int((proc / 'stat').read_text().split(') ', 1)[1].split()[1])
        parent = Path('/proc') / str(parent_pid)
        parent_argv = (parent / 'cmdline').read_bytes().decode().split('\0')
        if len(parent_argv) < 2 or Path(parent_argv[0]).name != 'ollama' or parent_argv[1] != 'serve':
            return None
        fields = (parent / 'stat').read_text().split(') ', 1)[1].split()
        return {'pid': parent_pid, 'start_ticks': int(fields[19])}
    except (OSError, UnicodeError, ValueError, IndexError):
        return None


def gpu_snapshot(config):
    index = config['collection']['gpu_guard']['gpu_index']
    args = ['nvidia-smi', f'--id={index}',
            '--query-gpu=name,memory.total,memory.used,memory.free,utilization.gpu',
            '--format=csv,noheader,nounits']
    proc = subprocess.run(args, check=True, capture_output=True, text=True, timeout=10)
    name, total, used, free, utilization = next(csv.reader(proc.stdout.splitlines()))
    processes = subprocess.run(['nvidia-smi', f'--id={index}',
                                '--query-compute-apps=pid,process_name,used_gpu_memory',
                                '--format=csv,noheader,nounits'], check=True, capture_output=True,
                               text=True, timeout=10)
    apps = []
    for row in csv.reader(processes.stdout.splitlines()):
        if not row:
            continue
        pid, executable, memory = (value.strip() for value in row)
        apps.append({'pid': int(pid), 'process_name': executable,
                     'used_mib': int(memory) if memory.isdigit() else None,
                     'server_identity': ollama_server_identity(int(pid))})
    return {'name': name.strip(), 'total_mib': int(total), 'used_mib': int(used),
            'free_mib': int(free), 'utilization_percent': int(utilization), 'compute_apps': apps}


def gpu_available(config, snapshot, credit=0, allowed_compute_pids=(), allowed_server=None):
    guard = config['collection']['gpu_guard']
    # A missing/failed compute-process query must never count as an idle device.
    if 'compute_apps' not in snapshot:
        raise ValueError('Cannot establish GPU compute-process ownership')
    foreign = [app for app in snapshot['compute_apps']
               if app['pid'] not in allowed_compute_pids and
               not (allowed_server and app.get('server_identity') == allowed_server)]
    return (not foreign and snapshot['free_mib'] + credit >= guard['minimum_free_mib'] and
            snapshot['utilization_percent'] <= guard['maximum_utilization_percent'])


def wait_for_gpu(config, directory, deadline, credit_own_model=False, allowed_compute_pids=(),
                 allowed_server=None):
    guard = config['collection']['gpu_guard']
    ready_since = None
    with (directory / 'gpu-readiness.jsonl').open('a') as stream:
        while time.monotonic() < deadline:
            record = {'at': now(), 'credit_own_cached_model': credit_own_model}
            try:
                snapshot = gpu_snapshot(config)
                credit = 0
                if credit_own_model:
                    running = json.loads(http(config['collection']['ollama_url'], '/api/ps', timeout=5))
                    expected = config['models'][0]['model_snapshot']
                    credit = sum(m.get('size_vram', 0) for m in running['models'] if m['name'] == expected) // (1024 * 1024)
                record.update(snapshot, cached_model_credit_mib=credit,
                              allowed_compute_pids=sorted(allowed_compute_pids), allowed_server=allowed_server)
                available = gpu_available(config, snapshot, credit, allowed_compute_pids, allowed_server)
            except Exception as error:
                record['error'] = str(error)
                available = False
            record['available'] = available
            stream.write(json.dumps(record) + '\n')
            stream.flush()
            if available:
                ready_since = ready_since if ready_since is not None else time.monotonic()
                stable_seconds = 0 if credit_own_model else guard['idle_seconds']
                if time.monotonic() - ready_since >= stable_seconds:
                    print(f'{now()} GPU ready: {json.dumps(record)}', flush=True)
                    return True
            else:
                ready_since = None
            report(directory, 'waiting_for_gpu')
            print(f'{now()} Waiting for GPU: {json.dumps(record)}', flush=True)
            time.sleep(min(2, guard['poll_seconds']) if credit_own_model else guard['poll_seconds'])
    return False


@contextlib.contextmanager
def telemetry(config, unit, directory):
    stopped = threading.Event()
    model = next(m for m in config['models'] if m['id'] == unit['model_id'])
    path = directory / 'telemetry' / (unit['run_id'] + '.jsonl')
    with path.open('x') as stream:
        def sample():
            record = {'at': now(), 'requested_context': model['num_ctx']}
            try:
                response = json.loads(http(config['collection']['ollama_url'], '/api/ps', timeout=5))
                record['models'] = [m for m in response['models'] if m['name'] == model['model_snapshot']]
            except Exception as error:
                record['error'] = str(error)
            stream.write(json.dumps(record) + '\n')
            stream.flush()

        def observe():
            while not stopped.is_set():
                sample()
                if stopped.wait(config['collection']['gpu_telemetry_seconds']):
                    break

        thread = threading.Thread(target=observe, daemon=True)
        thread.start()
        try:
            yield
        finally:
            stopped.set()
            thread.join()
            sample()


def report(directory, state, active=None):
    units = read(directory / 'order.json')
    by_condition = {name: {'scheduled': 24, 'collected': 0, 'failed': 0, 'interrupted': 0,
                           'pending': 0, 'active_or_incomplete': 0, 'complete_final_responses': 0,
                           'token_limit': 0, 'output_tokens': 0, 'latencies_seconds': []}
                    for name in ('thinking', 'direct')}
    for unit in units:
        row = by_condition[unit['model_id']]
        run = directory / 'runs' / unit['run_id']
        if (run / 'metadata.json').exists():
            metadata = read(run / 'metadata.json')
            row[metadata['collection_status']] += 1
            row['complete_final_responses'] += bool(metadata['collection_status'] == 'collected'
                                                     and metadata.get('finish_reason') != 'length')
            row['token_limit'] += metadata.get('finish_reason') == 'length'
            row['output_tokens'] += metadata.get('output_tokens') or 0
            row['latencies_seconds'].append(metadata['latency_seconds'])
        else:
            row['active_or_incomplete' if run.exists() or active == unit['run_id'] else 'pending'] += 1
    for row in by_condition.values():
        values = row.pop('latencies_seconds')
        row['median_latency_seconds'] = round(statistics.median(values), 2) if values else None
    summary = {'updated_at': now(), 'state': state, 'active_run': active,
               'scheduled_units': len(units), 'by_condition': by_condition,
               'correctness_assessment': 'pending', 'adaptive_fallbacks': False, 'input_mode': 'structured',
               'experiment_id': read(directory / 'config.json')['experiment_id']}
    text = ('# Qwen structured-input calibration: collection\n\n'
            f'Updated: {summary["updated_at"]}. State: **{state}**. '
            f'Active unit: `{active or "none"}`.\n\n'
            '48 fixed units: six development tasks × code/no-code × thinking/direct × two repetitions. '
            'No adaptive fallbacks, repairs, answer selection, or correctness feedback. '
            '**Mathematical assessment is pending.**\n\n'
            '| Setting | Scheduled | Collected | Complete final responses | Failed | Token limit | Pending |\n'
            '| --- | --- | --- | --- | --- | --- | --- |\n')
    for name, row in by_condition.items():
        text += (f'| {name} | 24 | {row["collected"]} | {row["complete_final_responses"]} | '
                 f'{row["failed"]} | {row["token_limit"]} | {row["pending"]} |\n')
    text += ('\nPending counts exclude active/incomplete directories and interrupted attempts; '
             '`summary.json` retains all categories. Collected truncated responses are retained '
             'but do not count as complete final responses.\n\n'
             'Thinking: 24,576 generated tokens, 32,768 context. Direct: 8,192 generated tokens, '
             '16,384 context. Both use temperature 0.6, top-p 0.95, top-k 20; repetition seeds '
             '20261118 and 20261119 are paired across conditions. These are comparisons of settings '
             'with different budgets and context sizes, not an isolated causal effect of thinking.\n\n'
             f'Local artifacts: `{directory.relative_to(ROOT)}`. Frozen requests, settings, order, '
             'preflight context check, raw responses, GPU-placement telemetry, and session logs '
             'are retained. Existing artifacts are never overwritten or automatically resampled. '
             'See [protocol](calibration.md).\n')
    (directory / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    (directory / 'collection-report.md').write_text(text)
    (ROOT / 'docs/calibration-collection-report.md').write_text(text)
    return summary


def run(directory, session):
    with (directory / 'collection.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Calibration runner already active')
        config = verify_frozen(directory)
        units = read(directory / 'order.json')
        save(session / 'started.json', {'at': now(), 'pid': os.getpid()})
        deadline = time.monotonic() + config['collection']['max_session_hours'] * 3600
        state = 'completed'
        try:
            if not wait_for_gpu(config, directory, deadline):
                state = 'time_limit'
                return
            checked = preflight(config)
            save(session / 'preflight.json', checked)
            servers = [app.get('server_identity') for app in
                       checked.get('gpu_after_load', {}).get('compute_apps', [])]
            if len(servers) != 1 or not servers[0]:
                raise ValueError('Cannot establish exclusive Ollama server ownership after preflight')
            own_server = servers[0]
            for unit in units:
                if (directory / 'runs' / unit['run_id']).exists():
                    continue
                # Keep a bounded session, reserving time for all eligible operational retries.
                reserve = config['generation_limits']['timeout_seconds'] * (1 + config['retry_policy']['max_retries']) + 60
                if deadline - time.monotonic() < reserve:
                    state = 'time_limit'
                    break
                if not wait_for_gpu(config, directory, deadline - reserve, credit_own_model=True,
                                    allowed_server=own_server):
                    state = 'time_limit'
                    break
                verify_frozen(directory)
                effective, model = resolved_config(config, unit)
                if unit['resolved_settings'] != {k: model[k] for k in unit['resolved_settings']}:
                    raise ValueError('Resolved settings differ from frozen order')
                print(f'{now()} Collecting {unit["scheduled_order"]}/48 {unit["run_id"]}; '
                      f'seed={model["seed"]}, context={model["num_ctx"]}, '
                      f'budget={model["max_output_tokens"]}', flush=True)
                report(directory, 'running', unit['run_id'])
                with telemetry(effective, unit, directory):
                    result = collect_unit(directory, effective, unit)
                save(directory / 'runs' / unit['run_id'] / 'calibration.json', {
                    'condition': model['id'], 'resolved_settings': unit['resolved_settings'],
                    'seed_policy': config['collection']['seed_policy'],
                    'telemetry': str(directory / 'telemetry' / (unit['run_id'] + '.jsonl')),
                    'adaptive_fallbacks': False, 'input_mode': 'structured',
                    'experiment_id': config['experiment_id']})
                print(f'  {result["collection_status"]}; finish={result.get("finish_reason")}; '
                      f'tokens={result.get("output_tokens")}; seconds={result["latency_seconds"]:.1f}', flush=True)
                report(directory, 'running')
        except KeyboardInterrupt:
            state = 'interrupted'
            raise
        except Exception:
            state = 'runner_error'
            raise
        finally:
            summary = report(directory, state)
            print(f'{now()} Session ended: {json.dumps(summary)}', flush=True)


def launch(directory):
    verify_frozen(directory)
    for path in Path('/proc').iterdir():
        if not path.name.isdigit() or int(path.name) == os.getpid():
            continue
        try:
            argv = (path / 'cmdline').read_bytes().decode().split('\0')
        except (OSError, UnicodeError):
            continue
        if any(Path(a).name in ('calibrate_qwen.py', 'experiment.py', 'overnight.py') for a in argv if a) and any(a in argv for a in ('run', 'collect')):
            raise ValueError(f'Another collection process is active: PID {path.name}')
    with (directory / 'collection.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Calibration runner already active')
    session = directory / 'sessions' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    session.mkdir(parents=True, exist_ok=False)
    with (session / 'collection.log').open('xb') as log:
        process = subprocess.Popen([sys.executable, '-u', str(Path(__file__).resolve()),
                                    'run', '--directory', str(directory), '--session', str(session)], cwd=ROOT,
                                   stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                   start_new_session=True)
    save(session / 'launcher.json', {'pid': process.pid, 'at': now()})
    (directory / 'latest-session.json').write_text(json.dumps({'pid': process.pid, 'directory': str(session)}, indent=2) + '\n')
    print(f'Started PID {process.pid}\nLog: {session / "collection.log"}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['prepare', 'preflight', 'launch', 'run', 'status'])
    parser.add_argument('--config', type=Path, default=DEFAULT_CONFIG)
    parser.add_argument('--directory', type=Path, default=ROOT / 'results/qwen14b-structured-calibration-v2')
    parser.add_argument('--session', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'prepare':
            prepare_calibration(args.config, args.directory.resolve())
            report(args.directory.resolve(), 'prepared')
        elif args.command == 'preflight':
            result = preflight(read(args.config))
            if args.output:
                save(args.output, result)
            print(json.dumps(result, indent=2))
        elif args.command == 'launch':
            launch(args.directory.resolve())
        elif args.command == 'status':
            print((args.directory / 'summary.json').read_text())
        else:
            if not args.session:
                raise ValueError('run requires --session')
            run(args.directory.resolve(), args.session.resolve())
    except KeyboardInterrupt:
        parser.exit(130, '\nInterrupted; existing artifacts retained.\n')
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f'Error: {error}\n')


if __name__ == '__main__':
    main()
