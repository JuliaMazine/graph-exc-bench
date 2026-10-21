"""Validate source integrity, task records, and readiness; no model calls."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def local_file(path, root=ROOT):
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root.resolve()) or not resolved.is_file():
        raise ValueError(f'Invalid repository file: {path}')
    return resolved


def check_task(task, root=ROOT):
    if not re.fullmatch(r'g20\d{2}-e[12]-v[1-4]-q[1-3]', task['id']):
        raise ValueError('Invalid task ID')
    statement = local_file(task['statement_path'], root).read_text(encoding='utf-8')
    if not statement.strip():
        raise ValueError('Empty statement')
    if task['status'] not in ('draft', 'ready'):
        raise ValueError('Unknown task status')
    for attachment in task['attachments']:
        local_file(attachment, root)
    if task['status'] == 'ready':
        review = task['review']
        if not all(review.get(k) for k in
                   ('statement_verified', 'reference_verified', 'reviewer', 'reviewed_on')):
            raise ValueError('Ready task requires completed statement/reference review')
        if task['representation'] not in ('text', 'normalized_graph', 'image'):
            raise ValueError('Ready task requires reviewed representation')
        if task['representation'] == 'image' and not task['attachments']:
            raise ValueError('Image task requires attachments')
        contract = task['contract']
        if not isinstance(contract.get('input'), dict):
            raise ValueError('Ready task requires a concrete JSON object input')
        if not isinstance(contract.get('output'), dict) or not contract['output']:
            raise ValueError('Ready task requires output keys and semantics')
        if not contract.get('constraints') or not contract.get('method'):
            raise ValueError('Ready task requires constraints and method')
        if statement.startswith('<!-- UNREVIEWED'):
            raise ValueError('Remove draft marker after reviewing statement')


def validate(root=ROOT):
    sources = json.loads((root / 'data/raw/sources.json').read_text())
    source_ids = {s['id'] for s in sources}
    if len(source_ids) != len(sources):
        raise ValueError('Duplicate source IDs')
    for source in sources:
        content = local_file(source['path'], root).read_bytes()
        if hashlib.sha256(content).hexdigest() != source['sha256']:
            raise ValueError(f"Source checksum mismatch: {source['id']}")
    inventory = json.loads((root / 'data/tasks/index.json').read_text())
    if len(set(inventory)) != len(inventory):
        raise ValueError('Duplicate task IDs')
    ready = 0
    for task_id in inventory:
        task = json.loads(local_file(f'data/tasks/{task_id}.json', root).read_text())
        if task['id'] != task_id or task['source_id'] not in source_ids:
            raise ValueError(f'Invalid inventory entry: {task_id}')
        source = next(s for s in sources if s['id'] == task['source_id'])
        if not 1 <= task['page'] <= source['pages']:
            raise ValueError('Invalid source page')
        check_task(task, root)
        ready += task['status'] == 'ready'
    print(f'Validated {len(sources)} source checksums and {len(inventory)} tasks: '
          f'{ready} ready, {len(inventory) - ready} draft.')


if __name__ == '__main__':
    validate()
