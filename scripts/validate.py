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


def task_source(task, root=ROOT):
    sources = json.loads((root / 'data/raw/sources.json').read_text())
    matches = [source for source in sources if source['id'] == task['source_id']]
    if len(matches) != 1:
        raise ValueError('Unknown or duplicate task source')
    return matches[0]


def check_task(task, root=ROOT, input_mode=None):
    if not re.fullmatch(r'g20\d{2}-e[12]-v[1-4]-q[1-3]', task['id']):
        raise ValueError('Invalid task ID')
    source = task_source(task, root)
    local_file(source['path'], root)
    if not isinstance(task['page'], int) or not 1 <= task['page'] <= source['pages']:
        raise ValueError('Invalid source page')
    if task['group'] not in range(1, 5) or task['question'] not in range(1, 4):
        raise ValueError('Invalid exercise locator')
    expected_id = f"{task['source_id']}-v{task['group']}-q{task['question']}"
    if task['id'] != expected_id or task['page'] != (task['group'] - 1) // 2 + 1:
        raise ValueError('Inconsistent exercise locator')
    mode = input_mode or task['input_mode']
    if mode not in ('pdf', 'text', 'structured'):
        raise ValueError('Unknown input mode')
    if mode == 'structured':
        from structured_tasks import check_record, load_task
        check_record(load_task(task['id'], root), root, require_ready=True)
    if mode == 'text':
        if not task.get('transcription_path'):
            raise ValueError('Text input requires a transcription path')
        statement = local_file(task['transcription_path'], root).read_text(encoding='utf-8')
        if not statement.strip():
            raise ValueError('Empty transcription')
        if not task['review'].get('transcription_verified') or statement.startswith('<!-- UNREVIEWED'):
            raise ValueError('Text input requires a verified complete transcription, including visual data')
    if task['status'] not in ('draft', 'ready'):
        raise ValueError('Unknown task status')
    if task['status'] == 'ready':
        review = task['review']
        if not all(review.get(k) for k in
                   ('locator_verified', 'reviewer', 'reviewed_on')):
            raise ValueError('Ready task requires locator review (no reference solution required)')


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
    if (root / 'data/structured/tasks').is_dir():
        from structured_tasks import check_exports
        structured = check_exports(root)
        checked = sum(r['review']['status'] == 'ai_source_checked' for r in structured)
        print(f'Structured condition: {checked} AI-source-checked, '
              f'{len(structured) - checked} unresolved; independent review pending.')


if __name__ == '__main__':
    validate()
