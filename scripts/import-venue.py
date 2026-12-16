#!/usr/bin/env python3
"""Generate web copies from a directory of approved menu sheets or interior photos."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from PIL import Image, ImageOps

root = Path(__file__).resolve().parents[1]
manifest = root / 'venue.json'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('kind', choices=('pages', 'photos'))
parser.add_argument('directory', type=Path)
args = parser.parse_args()
menu = args.kind == 'pages'
venue = json.loads(manifest.read_text())
previous = {item['src']: item for item in venue[args.kind]}


def natural(path):
    return [int(segment) if segment.isdigit() else segment.lower()
            for segment in re.split(r'(\d+)', path.name)]


files = sorted((p for p in args.directory.iterdir()
                if not p.name.startswith('.') and p.is_file()
                and p.suffix.lower() in {'.jpg', '.jpeg', '.webp', '.png'}), key=natural)
if not files:
    parser.error('No JPEG, PNG or WebP files found')

entries = []
for number, path in enumerate(files, 1):
    token = hashlib.sha256(path.read_bytes()).hexdigest()[:14]
    stem = f'assets/venue/{args.kind}-{token}'
    src, preview = stem + '.webp', stem + '-small.webp'
    if any(entry['src'] == src for entry in entries):
        parser.error(f'Duplicate image: {path.name}')
    with Image.open(path) as original:
        image = ImageOps.exif_transpose(original).convert('RGB')
    image.info.clear()
    limit = 2600 if menu else 1920
    image.thumbnail((limit, limit), Image.Resampling.LANCZOS)
    image.save(root / src, quality=94 if menu else 88, method=5)
    width, height = image.size
    image.thumbnail((720, 1050) if menu else (1080, 1440), Image.Resampling.LANCZOS)
    image.save(root / preview, quality=87 if menu else 80, method=5)
    label = ('Меню, страница ' if menu else 'Интерьер чайханы, фото ') + str(number)
    entry = dict(previous.get(src, {'title': label}), src=src, preview=preview, width=width, height=height)
    if menu:
        entry['thumb'] = stem + '-thumb.webp'
        image.thumbnail((400, 600), Image.Resampling.LANCZOS)
        image.save(root / entry['thumb'], quality=81, method=5)
    entries.append(entry)
    print(number, path.name, src)
venue[args.kind] = entries
manifest.write_text(json.dumps(venue, ensure_ascii=False, indent=2) + '\n')
print('Review titles and order in venue.json, then run python3 scripts/build-seo.py')
