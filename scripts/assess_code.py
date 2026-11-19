"""Build a local standard-library Python sandbox and retain isolated program execution."""
import argparse
import io
import json
import os
import re
import selectors
import shutil
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
import time
import uuid
from pathlib import Path

from experiment import ROOT, digest, now, read, save

DEFAULT_ENV = ROOT / 'results/sandbox/python-image.json'


def docker(*args, **kwargs):
    return subprocess.run(['docker', *args], check=True, capture_output=True, **kwargs)


def build_image(destination):
    executable = Path(sys.executable).resolve()
    stdlib = Path(sysconfig.get_path('stdlib'))
    if not str(stdlib).startswith('/usr/lib/python'):
        raise ValueError('Build with the system /usr/bin/python3 interpreter')
    sources = {str(executable): executable}
    for path in stdlib.rglob('*'):
        if path.is_file() and '__pycache__' not in path.parts:
            sources[str(path)] = path.resolve()
    binaries = [executable] + list(stdlib.glob('lib-dynload/*.so'))
    for path in binaries:
        proc = subprocess.run(['ldd', str(path)], text=True, capture_output=True)
        if proc.returncode:
            raise ValueError(f'Cannot resolve runtime dependencies: {path}')
        if 'not found' in proc.stdout:
            raise ValueError(f'Missing dependency: {proc.stdout}')
        for name in re.findall(r'(?:=>\s+|^\s*)(/\S+)\s+\(', proc.stdout, re.MULTILINE):
            sources[name] = Path(name).resolve()
    dockerfile = (f'FROM scratch\nCOPY rootfs/ /\nUSER 65534:65534\nWORKDIR /work\n'
                  f'ENTRYPOINT ["{executable}", "-I", "-S", "-B"]\n').encode()
    with tempfile.TemporaryFile() as context:
        with tarfile.open(fileobj=context, mode='w') as archive:
            item = tarfile.TarInfo('Dockerfile')
            item.size = len(dockerfile)
            archive.addfile(item, io.BytesIO(dockerfile))
            for name in ('tmp', 'work', 'input'):
                item = tarfile.TarInfo('rootfs/' + name)
                item.type = tarfile.DIRTYPE
                item.mode = 0o1777 if name in ('tmp', 'work') else 0o755
                archive.addfile(item)
            for target, source in sorted(sources.items()):
                info = tarfile.TarInfo('rootfs/' + target.lstrip('/'))
                info.size = source.stat().st_size
                info.mode = source.stat().st_mode & 0o777
                with source.open('rb') as stream:
                    archive.addfile(info, stream)
        context.seek(0)
        built = docker('build', '--network=none', '--pull=false', '-q', '-', stdin=context)
    image_id = built.stdout.decode().strip().splitlines()[-1]
    inspect = json.loads(docker('image', 'inspect', image_id).stdout)[0]
    destination.parent.mkdir(parents=True, exist_ok=True)
    save(destination, {'created_at': now(), 'image_id': inspect['Id'],
                       'python_executable': str(executable), 'python_version': sys.version,
                       'build': 'FROM scratch; local system Python, stdlib, and ldd dependencies only',
                       'source_hashes': {name: digest(source.read_bytes()) for name, source in sources.items()}})
    print(f'Built {inspect["Id"]}; manifest: {destination}')


def command(image, source, name):
    return ['docker', 'run', '--pull=never', '--name', name, '--log-driver=none',
            '--network=none', '--read-only', '--cap-drop=ALL',
            '--security-opt=no-new-privileges', '--user=65534:65534',
            '--memory=512m', '--memory-swap=512m', '--pids-limit=32', '--cpus=1',
            '--ulimit=cpu=10:10', '--ulimit=fsize=1048576:1048576', '--ulimit=nofile=64:64',
            '--tmpfs=/tmp:rw,nosuid,nodev,noexec,size=16m,mode=1777',
            '--tmpfs=/work:rw,nosuid,nodev,noexec,size=16m,mode=1777',
            '--workdir=/work',
            '--mount', f'type=bind,src={source.resolve()},dst=/input/solution.py,readonly',
            image, '/input/solution.py']


def execute(source, output, image_manifest=DEFAULT_ENV, wall_seconds=15, output_bytes=1048576):
    environment = read(image_manifest)
    output.mkdir(parents=True, exist_ok=False)
    name = 'graph-assess-' + uuid.uuid4().hex
    argv = command(environment['image_id'], source, name)
    started = time.monotonic()
    result = {'started_at': now(), 'source_sha256': digest(source.read_bytes()),
              'image_id': environment['image_id'], 'command': argv,
              'limits': {'wall_seconds_including_container_start': wall_seconds,
                         'cpu_seconds': 10, 'memory_mib_aggregate': 512, 'pids': 32,
                         'combined_output_bytes': output_bytes, 'network': 'none'},
              'status': 'sandbox_error'}
    save(output / 'request.json', result)
    process = None
    try:
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True)
        selector = selectors.DefaultSelector()
        with (output / 'stdout.txt').open('xb') as stdout, (output / 'stderr.txt').open('xb') as stderr:
            selector.register(process.stdout, selectors.EVENT_READ, stdout)
            selector.register(process.stderr, selectors.EVENT_READ, stderr)
            used = 0
            while selector.get_map():
                if time.monotonic() - started > wall_seconds:
                    result['status'] = 'timeout'
                    break
                for key, _ in selector.select(timeout=0.05):
                    chunk = os.read(key.fileobj.fileno(), 65536)
                    if not chunk:
                        selector.unregister(key.fileobj)
                        continue
                    available = max(0, output_bytes - used)
                    key.data.write(chunk[:available])
                    used += len(chunk)
                    if used > output_bytes:
                        result['status'] = 'output_limit'
                        break
                if result['status'] == 'output_limit':
                    break
        selector.close()
        if result['status'] in ('timeout', 'output_limit'):
            # Close the attached client before killing a container whose output pipe is full.
            process.kill()
            process.wait(timeout=5)
            process.stdout.close()
            process.stderr.close()
            subprocess.run(['docker', 'kill', name], capture_output=True, timeout=10)
        exit_code = process.wait(timeout=10)
        inspected = json.loads(docker('inspect', name).stdout)[0]
        save(output / 'container.json', {key: inspected[key] for key in
                                        ('Id', 'Image', 'State', 'HostConfig', 'Mounts', 'NetworkSettings')})
        if result['status'] not in ('timeout', 'output_limit'):
            result['status'] = ('resource_limit' if inspected['State'].get('OOMKilled') or exit_code in (137, 152)
                                else 'completed' if exit_code == 0 else 'runtime_error')
        result.update(exit_code=exit_code, container_exit_code=inspected['State']['ExitCode'],
                      output_bytes_retained=min(used, output_bytes))
    except Exception as error:
        result['error'] = str(error)
        if process and process.poll() is None:
            process.kill()
            process.wait()
    finally:
        # Only the UUID-named assessment container created by this invocation is removed.
        subprocess.run(['docker', 'rm', '-f', name], capture_output=True, timeout=15)
        result.update(ended_at=now(), latency_seconds=time.monotonic() - started)
        save(output / 'result.json', result)
    return result


def extract(run):
    response = (run / 'response.txt').read_text()
    blocks = re.findall(r'^```python\s*\n(.*?)^```\s*$', response, re.MULTILINE | re.DOTALL)
    if len(blocks) != 1:
        raise ValueError(f'Expected one Python block, found {len(blocks)}: {run}')
    directory = run / 'submitted'
    directory.mkdir(exist_ok=False)
    source = directory / 'solution.py'
    source.write_text(blocks[0])
    save(directory / 'extraction.json', {'created_at': now(), 'method': 'single python fenced block; no edits',
                                       'response_sha256': digest((run / 'response.txt').read_bytes()),
                                       'source_sha256': digest(source.read_bytes())})
    return source


PROBES = {
    'isolation': '''import os, socket, pathlib, json
assert os.getuid() == 65534
assert not pathlib.Path('/home/j.mazine/repos/graph-exc-bench').exists()
assert not pathlib.Path('/var/run/docker.sock').exists()
assert set(p.name for p in pathlib.Path('/sys/class/net').iterdir()) == {'lo'}
assert not os.environ.get('BENCH_PROBE_HOST_ONLY')
try:
    pathlib.Path('/outside').write_text('forbidden')
except OSError:
    pass
else:
    raise AssertionError('root writable')
pathlib.Path('/tmp/scratch').write_text('allowed')
print(json.dumps({'uid':os.getuid(), 'interfaces':['lo'], 'root_read_only':True}))
''',
    'wall_limit': 'import time\ntime.sleep(30)\n',
    'memory_limit': 'data = bytearray(1024 * 1024 * 1024)\n',
    'cpu_limit': 'while True:\n pass\n',
    'output_limit': 'while True:\n print("x" * 65536, flush=True)\n',
    'process_limit': '''import subprocess
children=[]
try:
    for _ in range(40):
        children.append(subprocess.Popen(['/usr/bin/python3.12','-I','-S','-c','import time; time.sleep(5)']))
except OSError:
    print('process limit enforced', flush=True)
else:
    raise AssertionError('process limit not enforced')
finally:
    for child in children: child.kill()
    for child in children: child.wait()
''',
}


def probe(directory, image_manifest):
    directory.mkdir(parents=True, exist_ok=False)
    outcomes = {}
    for name, content in PROBES.items():
        source = directory / (name + '.py')
        source.write_text(content)
        source.chmod(0o644)
        result = execute(source, directory / name, image_manifest,
                         wall_seconds=2 if name == 'wall_limit' else 15,
                         output_bytes=8192 if name == 'output_limit' else 1048576)
        expected = {'wall_limit': 'timeout', 'memory_limit': 'resource_limit',
                    'cpu_limit': 'resource_limit', 'output_limit': 'output_limit'}
        container_path = directory / name / 'container.json'
        verified = False
        if container_path.exists() and not result.get('error'):
            container = read(container_path)
            host = container['HostConfig']
            verified = (host['Memory'] == 512 * 1024 * 1024 and host['PidsLimit'] == 32 and
                        host['NetworkMode'] == 'none' and host['ReadonlyRootfs'] and
                        'ALL' in host['CapDrop'] and
                        all(not mount['RW'] for mount in container['Mounts'] if mount['Type'] == 'bind'))
        outcomes[name] = {'actual': result['status'], 'expected': expected.get(name, 'completed'),
                          'verified': verified, 'image_id': result['image_id']}
    save(directory / 'summary.json', outcomes)
    if any(v['actual'] != v['expected'] or not v['verified'] for v in outcomes.values()):
        raise ValueError(f'Sandbox probe failure: {outcomes}')
    print(json.dumps(outcomes, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['build-image', 'probe', 'pilot'])
    parser.add_argument('--image-manifest', type=Path, default=DEFAULT_ENV)
    parser.add_argument('--output', type=Path, default=ROOT / 'results/sandbox/probes-v2')
    parser.add_argument('--directory', type=Path, default=ROOT / 'results/sol-qwen14b-text-pilot-v1')
    args = parser.parse_args()
    if args.command == 'build-image':
        build_image(args.image_manifest)
    elif args.command == 'probe':
        probe(args.output, args.image_manifest)
    else:
        probes = read(args.output / 'summary.json')
        image = read(args.image_manifest)['image_id']
        if any(v['actual'] != v['expected'] or not v.get('verified') or v.get('image_id') != image
               for v in probes.values()) or len(probes) != len(PROBES):
            raise ValueError('Sandbox probes must pass before execution')
        units = sorted(args.directory.glob('runs/*.code.*/response.txt'))
        units += sorted(args.directory.glob('overnight/*/larger-thinking/runs/*.code.*/response.txt'))
        for response in units:
            run = response.parent
            source = extract(run)
            result = execute(source, run / 'execution', args.image_manifest)
            print(f'{run}: {result["status"]}', flush=True)


if __name__ == '__main__':
    main()
