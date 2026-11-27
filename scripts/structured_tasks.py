"""Validate and export the vision-free task condition; no model or GPU calls."""
import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = {'graph', 'matrix', 'relation', 'table', 'board', 'domino_set'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_task(task_id, root=ROOT):
    inventory = json.loads((root / 'data/tasks/index.json').read_text())
    require(task_id in inventory, 'Unknown task ID')
    return json.loads((root / f'data/structured/tasks/{task_id}.json').read_text())


def check_record(record, root=ROOT, require_ready=False):
    require(record['schema_version'] == '1.0', 'Unknown schema version')
    task_id = record['id']
    task = json.loads((root / f'data/tasks/{task_id}.json').read_text())
    sources = json.loads((root / 'data/raw/sources.json').read_text())
    source = next(s for s in sources if s['id'] == task['source_id'])
    expected = {'id': source['id'], 'path': source['path'], 'sha256': source['sha256'],
                **{key: task[key] for key in ('page', 'group', 'question')}}
    require(record['source'] == expected, f'{task_id}: source/locator mismatch')
    require(hashlib.sha256((root / source['path']).read_bytes()).hexdigest() == source['sha256'],
            f'{task_id}: PDF checksum mismatch')
    require(record['language'] == 'ru' and bool(record['statement_ru'].strip()),
            f'{task_id}: missing statement')
    review = record['review']
    require(review['status'] in ('ai_source_checked', 'needs_review'), 'Unknown review status')
    require(review['reviewer_type'] == 'AI' and all(review.get(k) for k in
            ('reviewer', 'reviewed_on', 'method', 'independent_review')), 'Incomplete AI review attribution')
    if review['status'] == 'needs_review':
        require(bool(review.get('issues')), 'Unresolved record needs explicit issues')
    if require_ready:
        require(review['status'] == 'ai_source_checked', f'{task_id}: structured transcription needs review')
    require(isinstance(record['objects'], list), 'Objects must be a list')
    ids = [o['id'] for o in record['objects']]
    require(len(ids) == len(set(ids)), 'Duplicate object IDs')
    for obj in record['objects']:
        kind = obj['kind']
        require(kind in KINDS, f'Unknown object kind: {kind}')
        if kind == 'graph':
            vertices = obj['vertices']
            require(vertices and all(isinstance(v, str) for v in vertices), 'Invalid vertices')
            require(len(vertices) == len(set(vertices)), 'Duplicate vertices')
            require(isinstance(obj['directed'], bool) and isinstance(obj['multigraph'], bool),
                    'Graph flags must be booleans')
            pairs = []
            edge_ids = []
            for edge in obj['edges']:
                u, v = edge['u'], edge['v']
                require(u in vertices and v in vertices and u != v, 'Invalid edge endpoint or loop')
                edge_ids.append(edge['id'])
                pairs.append((u, v) if obj['directed'] else tuple(sorted((u, v))))
                if 'weight' in edge:
                    require(type(edge['weight']) in (int, float) and math.isfinite(edge['weight']),
                            'Invalid edge weight')
            require(len(edge_ids) == len(set(edge_ids)), 'Duplicate edge IDs')
            require(obj['multigraph'] or len(pairs) == len(set(pairs)), 'Parallel edges in a simple graph')
            if 'layout' in obj:
                require(set(obj['layout']) == set(vertices), 'Layout must cover all vertices')
                require(all(len(p) == 2 and all(type(x) in (int, float) and math.isfinite(x) for x in p)
                            for p in obj['layout'].values()), 'Invalid layout coordinates')
            for key in ('start_vertex', 'target_vertex'):
                require(key not in obj or obj[key] in vertices, f'Invalid {key}')
            if 'bipartition' in obj:
                a, b = map(set, obj['bipartition'])
                require(not a & b and a | b == set(vertices), 'Invalid bipartition')
                require(all((e['u'] in a) != (e['v'] in a) for e in obj['edges']),
                        'Edge within a bipartition part')
            used = set()
            for u, v in obj.get('initial_matching', []):
                pair = (u, v) if obj['directed'] else tuple(sorted((u, v)))
                require(pair in pairs and u not in used and v not in used, 'Invalid initial matching')
                used.update((u, v))
        elif kind == 'matrix':
            rows = obj['rows']
            require(rows and rows[0] and len({len(row) for row in rows}) == 1, 'Ragged matrix')
            require(all(type(x) is int and x >= 0 for row in rows for x in row), 'Invalid matrix value')
            if 'm' in obj:
                require(len(rows) == obj['m'] and len(rows[0]) == obj['n'], 'Matrix shape mismatch')
        elif kind == 'relation':
            entities = [r['entity'] for r in obj['rows']]
            require(len(entities) == len(set(entities)), 'Duplicate relation entities')
            require(all(len(r['related']) == len(set(r['related'])) for r in obj['rows']),
                    'Duplicate relation values')
        elif kind == 'table':
            require(obj['columns'] and len(set(obj['columns'])) == len(obj['columns']), 'Invalid table columns')
            require(all(len(r) == len(obj['columns']) for r in obj['rows']), 'Ragged table')
        elif kind == 'board':
            cells = obj['missing_cells']
            require(obj['index_base'] == 1 and obj['rows'] > 0 and obj['columns'] > 0, 'Invalid board')
            require(len(cells) == len(set(map(tuple, cells))), 'Duplicate missing cells')
            require(all(len(c) == 2 and 1 <= c[0] <= obj['rows'] and 1 <= c[1] <= obj['columns']
                        for c in cells), 'Missing cell outside board')
        elif kind == 'domino_set':
            require(obj['values'] and len(obj['values']) == len(set(obj['values'])), 'Invalid domino values')
    return record


def model_input(record):
    """Allowlist excludes curation notes, review, topic labels, and references."""
    return {'task_id': record['id'], 'language': record['language'],
            'statement_ru': record['statement_ru'], 'objects': record['objects']}


def render_statement(record):
    data = model_input(record)
    intro = ('Данные рисунков и таблиц приведены ниже в JSON. Это полное описание входных данных. '
             'У неориентированного графа каждое ребро записано один раз; отсутствие пары в списке '
             'означает отсутствие ребра. Метки добавлены только для обозначения объектов. '
             'Координаты layout задают расположение на рисунке, а не длины или веса. '
             'Поле weight задаёт вес только там, где он указан явно. '
             'Разные id рёбер обозначают разные физические объекты, в том числе при одинаковых концах. '
             'Строки матриц записаны сверху вниз, столбцы — слева направо. '
             'Если описаны физические заборы, вершины обозначают стыки заборов, а не отделения парка.')
    return record['statement_ru'] + '\n\n' + intro + '\n\n```json\n' + json.dumps(
        {'objects': data['objects']}, ensure_ascii=False, indent=2) + '\n```\n'


def records(root=ROOT):
    inventory = json.loads((root / 'data/tasks/index.json').read_text())
    paths = list((root / 'data/structured/tasks').glob('*.json'))
    require({p.stem for p in paths} == set(inventory), 'Structured inventory mismatch')
    return [check_record(load_task(t, root), root) for t in inventory]


def write_exports(root=ROOT):
    data = records(root)
    dest = root / 'data/structured'
    (dest / 'text').mkdir(exist_ok=True)
    for record in data:
        prefix = ('<!-- CANDIDATE TRANSCRIPTION: unresolved source review; do not collect. -->\n\n'
                  if record['review']['status'] == 'needs_review' else '')
        (dest / 'text' / f'{record["id"]}.ru.md').write_text(prefix + render_statement(record), encoding='utf-8')
    (dest / 'tasks.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in data), encoding='utf-8')
    # Model-ready batch intentionally excludes unresolved candidates and curator fields.
    (dest / 'model-inputs.jsonl').write_text(''.join(json.dumps(model_input(r), ensure_ascii=False) + '\n'
        for r in data if r['review']['status'] == 'ai_source_checked'), encoding='utf-8')
    entries = []
    for path in sorted((dest / 'tasks').glob('*.json')):
        entries.append({'path': path.relative_to(root).as_posix(),
                        'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    (dest / 'manifest.json').write_text(json.dumps({'schema_version': '1.0', 'records': entries,
        'review_counts': dict(Counter(r['review']['status'] for r in data))}, indent=2) + '\n')
    return data


def check_exports(root=ROOT):
    data = records(root)
    dest = root / 'data/structured'
    manifest = json.loads((dest / 'manifest.json').read_text())
    require(len(manifest['records']) == len(data), 'Manifest inventory mismatch')
    require({e['path'] for e in manifest['records']} ==
            {f'data/structured/tasks/{r["id"]}.json' for r in data}, 'Manifest inventory mismatch')
    for entry in manifest['records']:
        require(hashlib.sha256((root / entry['path']).read_bytes()).hexdigest() == entry['sha256'],
                'Stale record digest; rebuild exports')
    require([json.loads(s) for s in (dest / 'tasks.jsonl').read_text().splitlines()] == data, 'Stale JSONL export')
    expected = [model_input(r) for r in data if r['review']['status'] == 'ai_source_checked']
    require([json.loads(s) for s in (dest / 'model-inputs.jsonl').read_text().splitlines()] == expected,
            'Stale model input export')
    for record in data:
        prefix = ('<!-- CANDIDATE TRANSCRIPTION: unresolved source review; do not collect. -->\n\n'
                  if record['review']['status'] == 'needs_review' else '')
        require((dest / 'text' / f'{record["id"]}.ru.md').read_text() == prefix + render_statement(record),
                'Stale text export')
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('validate', 'build'))
    args = parser.parse_args()
    data = write_exports() if args.command == 'build' else check_exports()
    counts = Counter(r['review']['status'] for r in data)
    print(f'{len(data)} structured tasks: {dict(counts)}. Independent review pending.')


if __name__ == '__main__':
    main()
