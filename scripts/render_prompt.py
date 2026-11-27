"""Prepare provider-neutral prompts; never run agents or generated code."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from validate import ROOT, check_task, local_file, task_source


def render(task, track, preview=False, root=ROOT, input_mode=None):
    if track not in ('code', 'no_code'):
        raise ValueError('Unknown track')
    mode = input_mode or task['input_mode']
    check_task(task, root, input_mode=mode)
    if task['status'] != 'ready' and mode != 'structured' and not preview:
        raise ValueError('Task is not ready; review it first or use --preview for preparation only')
    system = (root / 'prompts/system.md').read_text(encoding='utf-8')
    template = (root / f'prompts/{track}.md').read_text(encoding='utf-8')
    source = task_source(task, root)
    locator = {'page': task['page'], 'group': task['group'], 'question': task['question']}
    position = (task['group'] - 1) % 2 + 1
    target = (f"Source: {source['original_filename']}\n"
              f"Target: PDF page {task['page']} (1-based), exercise group {position} on that page "
              f"(group {task['group']} in document order), numbered question {task['question']}. "
              'Groups are counted top to bottom; question numbering restarts at 1 in each group. '
              'Solve only this exercise, including all its subquestions.')
    if mode == 'pdf':
        statement = target + '\nRead the statement, tables, matrices, and diagrams directly from the attached PDF.'
        paths = [source['path']]
    elif mode == 'structured':
        from structured_tasks import load_task, render_statement
        statement = target + '\n\n' + render_statement(load_task(task['id'], root))
        paths = []
    else:
        statement = target + '\n\n' + local_file(task['transcription_path'], root).read_text(encoding='utf-8')
        paths = []
    values = {'STATEMENT': statement}
    # Single-pass substitution: statement text cannot become a second template.
    content = re.sub(r'\{\{(STATEMENT)\}\}', lambda m: values[m[1]], template)
    if preview:
        content = 'PREPARATION PREVIEW — NOT A BENCHMARK RUN.\n\n' + content
    messages = [{'role': 'system', 'content': system}, {'role': 'user', 'content': content}]
    attachments = [{'path': p, 'sha256': hashlib.sha256(local_file(p, root).read_bytes()).hexdigest()}
                   for p in paths]
    digest = hashlib.sha256(json.dumps({'messages': messages, 'attachments': attachments},
                           ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return {'task_id': task['id'], 'track': track, 'preview': preview,
            'input_mode': mode, 'target_locator': locator,
            'messages': messages, 'attachments': attachments, 'request_sha256': digest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task_id')
    parser.add_argument('--track', required=True, choices=['code', 'no_code'])
    parser.add_argument('--preview', action='store_true')
    parser.add_argument('--input-mode', choices=['pdf', 'text', 'structured'], default=None)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    inventory = json.loads((ROOT / 'data/tasks/index.json').read_text())
    if args.task_id not in inventory:
        parser.error('Task ID is not in the inventory')
    task = json.loads((ROOT / f'data/tasks/{args.task_id}.json').read_text())
    try:
        result = render(task, args.track, args.preview, input_mode=args.input_mode)
    except ValueError as error:
        parser.error(str(error))
    # Avoid silently overwriting a previously retained request.
    with args.output.open('x', encoding='utf-8') as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write('\n')
    print(f'Wrote {args.output} (preview={args.preview})')


if __name__ == '__main__':
    main()
