"""Collect the matched structured Sol follow-up without local GPU use."""
import argparse
import fcntl
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from experiment import ROOT, collect_unit, digest, now, prepare, read, resolve_codex, save, status, verify_frozen


def matched_order(reference, units):
    indexed = {(u['task_id'], u['track'], u['repetition']): u for u in units}
    result = []
    seen = set()
    for unit in reference:
        key = (unit['task_id'], unit['track'], unit['repetition'])
        if key not in seen:
            seen.add(key)
            result.append(dict(indexed[key], scheduled_order=len(result) + 1))
    if seen != set(indexed):
        raise ValueError('Reference schedule differs from Sol schedule')
    return result


def preflight(config):
    binary = resolve_codex(config)
    result = {'binary': binary, 'binary_sha256': digest(Path(binary).read_bytes()), 'checked_at': now()}
    for name, args in [('version', ['--version']), ('login_status', ['login', 'status'])]:
        proc = subprocess.run([binary] + args, capture_output=True, text=True, timeout=30)
        if proc.returncode:
            raise ValueError(proc.stderr or proc.stdout)
        result[name] = (proc.stdout + proc.stderr).strip()
    if 'Logged in using ChatGPT' not in result['login_status']:
        raise ValueError('Expected existing ChatGPT login')
    return result


def prepare_sol(config_path, directory):
    config = read(config_path)
    if config['input_mode'] != 'structured' or len(config['models']) != 1 or config['models'][0]['provider'] != 'codex_cli':
        raise ValueError('Expected one structured Codex CLI model')
    reference = ROOT / config['collection']['reference_bundle']
    verify_frozen(reference)
    units = prepare(config_path, directory)
    # Compare complete rendered input records, including text, provenance and empty attachments.
    for path in (directory / 'requests').glob('*.json'):
        if read(path) != read(reference / 'requests' / path.name):
            raise ValueError('Input mismatch: ' + path.name)
    order = matched_order(read(reference / 'order.json'), units)
    (directory / 'order.json').write_text(json.dumps(order, indent=2) + '\n')
    manifest = read(directory / 'manifest.json')
    manifest['frozen_hashes']['order.json'] = digest((directory / 'order.json').read_bytes())
    for name in ('scripts/collect_sol.py', 'configs/sol.structured.json', 'docs/sol-structured.md'):
        manifest['source_hashes'][name] = digest((ROOT / name).read_bytes())
    evidence = {'reference_bundle': str(reference), 'reference_manifest_sha256': digest((reference / 'manifest.json').read_bytes()),
                'request_hashes': {p.name: digest(p.read_bytes()) for p in sorted((reference / 'requests').glob('*.json'))},
                'matched_units': len(order), 'matched_requests': 12}
    save(directory / 'matched-inputs.json', evidence)
    manifest['frozen_hashes']['matched-inputs.json'] = digest((directory / 'matched-inputs.json').read_bytes())
    (directory / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return len(order)


def run(directory, session):
    # Cross-process lock prevents duplicate collectors; existing run directories are never repeated.
    with (directory / 'collector.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        config = verify_frozen(directory)
        info = preflight(config)
        save(session / 'preflight.json', info)
        deadline = time.monotonic() + config['collection']['max_session_hours'] * 3600
        for unit in read(directory / 'order.json'):
            if (directory / 'runs' / unit['run_id']).exists():
                continue
            if time.monotonic() >= deadline:
                print('Session time budget reached; remaining units pending.', flush=True)
                break
            verify_frozen(directory)
            print('Collecting ' + unit['run_id'], flush=True)
            result = collect_unit(directory, config, unit)
            print(result['collection_status'], flush=True)
        save(session / 'summary.json', {'ended_at': now(), 'counts': status(directory), 'correctness_assessment': 'pending'})
        print(json.dumps(status(directory)), flush=True)


def launch(directory):
    verify_frozen(directory)
    session = directory / 'sessions' / str(time.time_ns())
    session.mkdir(parents=True)
    with (session / 'collection.log').open('x') as log:
        proc = subprocess.Popen([sys.executable, '-u', str(Path(__file__).resolve()), 'run', str(directory), '--session', str(session)],
                                cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    save(session / 'launcher.json', {'pid': proc.pid, 'launched_at': now(), 'session': str(session)})
    print(json.dumps({'pid': proc.pid, 'log': str(session / 'collection.log')}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['prepare', 'launch', 'run', 'status'])
    parser.add_argument('directory', type=Path)
    parser.add_argument('--session', type=Path)
    args = parser.parse_args()
    directory = args.directory.resolve()
    if args.command == 'prepare':
        print('Prepared', prepare_sol(ROOT / 'configs/sol.structured.json', directory), 'matched units')
    elif args.command == 'launch':
        launch(directory)
    elif args.command == 'run':
        if args.session is None:
            parser.error('run requires --session')
        run(directory, args.session)
    else:
        print(json.dumps(status(directory), indent=2))


if __name__ == '__main__':
    main()
