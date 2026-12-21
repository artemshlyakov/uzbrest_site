"""Bundle only published pages and their local dependencies for the domain root."""
import re
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
output = Path(sys.argv[1]) if len(sys.argv)>1 else root.parent / 'bazilik33.ru.zip'
pages = ['index.html', 'menu/index.html', 'privacy/index.html', 'robots.txt', 'sitemap.xml',
         'site.css', 'metrika.js', 'app.js', 'reader.js', 'interior.js', 'page-flip.js']
files = set(pages) | {'favicon.png', 'favicon.ico'}
for page in pages:
    content = (root / page).read_text()
    files.update(re.findall(r'assets/[\w./-]+\.(?:webp|svg|jpe?g|png|woff2|mp4)\b', content))
for license_file in root.glob('assets/**/*-*.txt'):
    if license_file.name.endswith(('-OFL.txt', '-LICENSE.txt')):
        files.add(license_file.relative_to(root).as_posix())
with ZipFile(output, 'w') as archive:
    for name in sorted(files):
        item = ZipInfo.from_file(root / name, name)
        item.external_attr = 0o100644 << 16
        if name.endswith(('.html', '.xml', '.css', '.js', '.svg', '.txt')):
            item.compress_type = ZIP_DEFLATED
        archive.writestr(item, (root / name).read_bytes())
with ZipFile(output) as archive:
    if archive.testzip() is not None:
        raise RuntimeError('CRC error')
print(f'{output} — {len(files)} files, {output.stat().st_size/1048576:.1f} MiB')
