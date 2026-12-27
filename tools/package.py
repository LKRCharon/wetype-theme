"""Build one independent release archive from the repository root."""
import argparse
import pathlib
import re
import stat
import zipfile

root = pathlib.Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('platform', choices=['mac', 'win'])
parser.add_argument('version')
args = parser.parse_args()
if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+(?:-alpha\.[0-9]+)?', args.version):
    parser.error('Expected a version like 0.3.19 or 0.1.0-alpha.1')
dest = root / 'dist'
dest.mkdir(exist_ok=True)
# Standalone offline editor, identical for both platforms.
html = (root / 'themes/theme-picker.html').read_text(encoding='utf-8')
js = (root / 'themes/theme-palettes.js').read_text(encoding='utf-8')
marker = '<script src="theme-palettes.js"></script>'
if html.count(marker) != 1 or '</script' in js.lower():
    raise ValueError('Cannot embed palette safely')
(dest / 'wetype-theme-picker.html').write_text(
    html.replace(marker, '<script>' + js + '</script>'), encoding='utf-8')
files = {}
if args.platform == 'mac':
    base = root / 'macos'
    for directory in ('scripts', 'references'):
        for path in (base / directory).rglob('*'):
            if path.is_file() and path.suffix in ('.sh','.pl','.pm','.m','.c','.md','.html','.js','') and not path.name.startswith('.'):
                files[str(path.relative_to(base))] = path
    for name in ['README.md','MAINTAINING.md','Contribution.md']:
        files[name] = base / name
else:
    files['wetype-theme.exe'] = dest / 'wetype-theme.exe'
    files['README.md'] = root / 'windows/README.md'
    for name in ['theme-picker.html','theme-palettes.js']:
        files['themes/'+name] = root / 'themes' / name
archive = dest / ('wetype-theme-%s-v%s.zip' % (args.platform, args.version))
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for name, path in sorted(files.items()):
        if not path.resolve().is_relative_to(root) or not path.is_file():
            raise ValueError(path)
        z.write(path.resolve(), 'wetype-theme/' + name)
with zipfile.ZipFile(archive) as z:
    assert not z.testzip()
    assert not any(stat.S_ISLNK(f.external_attr >> 16) for f in z.infolist())
print(archive)
