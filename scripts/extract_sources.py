"""Extract PDF text without overwriting reviewed task statements (requires Poppler)."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def repair(text):
    # Font-map repair, not a claim that the resulting text is source-verified.
    text = text.replace('\x9d', '№').replace('¾', '«').replace('¿', '»')
    return ''.join(bytes([ord(c)]).decode('cp1251', errors='replace')
                   if 128 <= ord(c) <= 255 else c for c in text).replace('\x15', '–')


def main():
    sources = json.loads((ROOT / 'data/raw/sources.json').read_text())
    destination = ROOT / 'data/extracted'
    destination.mkdir(exist_ok=True)
    for source in sources:
        raw = subprocess.check_output(
            ['pdftotext', '-layout', str(ROOT / source['path']), '-'], text=True)
        (destination / (source['id'] + '.raw.txt')).write_text(raw, encoding='utf-8')
        (destination / (source['id'] + '.repaired.txt')).write_text(repair(raw), encoding='utf-8')
        print('Extracted', source['id'])


if __name__ == '__main__':
    main()
