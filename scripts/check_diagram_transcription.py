"""Check eight dense edge lists against source PDF pixels (Poppler + optional Pillow)."""
import itertools
import json
import math
import subprocess
import tempfile
from pathlib import Path

from structured_tasks import ROOT, check_record, load_task


def detected_edges(image, points):
    edges = set()
    for u, v in itertools.combinations(points, 2):
        x, y = points[u]
        a, b = points[v]
        length = math.hypot(a - x, b - y)
        # A straight line through another marked vertex represents multiple edges.
        if any(t not in (u, v) and abs(math.hypot(i - x, j - y) +
               math.hypot(a - i, b - j) - length) < 1 for t, (i, j) in points.items()):
            continue
        samples = []
        for step in range(12, int(length) - 12):
            px, py = x + (a - x) * step / length, y + (b - y) * step / length
            samples.append(min(image.getpixel((round(px + dx), round(py + dy)))
                           for dx in (-1, 0, 1) for dy in (-1, 0, 1)) < 160)
        if samples and sum(samples) / len(samples) > .85:
            edges.add(tuple(sorted((u, v))))
    return edges


def main():
    from PIL import Image
    checks = json.loads((ROOT / 'data/structured/diagram-checks.json').read_text())
    total = 0
    with tempfile.TemporaryDirectory(prefix='graph-source-check-') as directory:
        rendered = {}
        for fixture in checks['fixtures']:
            record = check_record(load_task(fixture['task_id']))
            source = record['source']
            key = (source['id'], source['page'])
            if key not in rendered:
                prefix = Path(directory) / f'{key[0]}-{key[1]}'
                subprocess.run(['pdftoppm', '-f', str(key[1]), '-l', str(key[1]),
                                '-singlefile', '-scale-to', str(checks['render_long_side_pixels']),
                                '-png', str(ROOT / source['path']), str(prefix)], check=True,
                               capture_output=True)
                rendered[key] = Image.open(prefix.with_suffix('.png')).convert('L')
            image = rendered[key]
            scale = image.height / 1800
            rounding = round if fixture.get('round_crop') else int
            image = image.crop(tuple(rounding(p * scale) for p in fixture['crop_at_page_height_1800']))
            detected = detected_edges(image, fixture['vertices_in_crop'])
            graph = record['objects'][0]
            expected = {tuple(sorted((e['u'], e['v']))) for e in graph['edges']}
            if expected != detected:
                raise ValueError(f'{record["id"]}: missing={detected - expected}, unsupported={expected - detected}')
            total += len(expected)
            print(f'{record["id"]}: {len(expected)} edges match source pixels')
    print(f'{len(checks["fixtures"])} diagrams, {total} edges checked. This is a transcription check, not independent review.')


if __name__ == '__main__':
    main()
