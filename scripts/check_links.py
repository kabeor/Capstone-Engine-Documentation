"""Check the rendered VitePress links, including fragments and the Pages base path."""

import json
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if 'id' in attributes:
            self.ids.add(attributes['id'])
        if tag == 'a' and attributes.get('href'):
            self.links.append(attributes['href'])


dist = Path('docs/.vitepress/dist')
base = '/docs/'
pages = {base + path.relative_to(dist).as_posix(): Page(path)
         for path in dist.rglob('*.html')}
if base + 'index.html' not in pages:
    raise SystemExit("Run npm run build first.")

versions = json.loads(subprocess.check_output(['node', 'scripts/site.mjs', 'versions']))
prefixes = sorted((base + entry['path'] for entry in versions.values()), key=len, reverse=True)


def edition(url):
    return next((prefix for prefix in prefixes if url.startswith(prefix)), None)


errors = set()
for entry in versions.values():
    root = base + entry['path']
    pin = "capstone==" + entry['pythonVersion']
    if pin not in (dist / entry['path'] / 'requirements.txt').read_text().splitlines():
        errors.add(f"{root} has the wrong Python package pin")
    for name in pages:
        if edition(name) == base and root + name[len(base):] not in pages:
            errors.add(f"Missing equivalent page under {root} for {name}")

checked = 0
for name, page in pages.items():
    for link in page.links:
        target = urlsplit(urljoin(name, link))
        if target.scheme or target.netloc:
            continue
        path = unquote(target.path)
        if edition(path) != edition(name):
            errors.add(f"Cross-edition link: {name} -> {link}")
        if path.startswith(base) and path.endswith('/requirements.txt') and (dist / path[len(base):]).is_file():
            continue
        if path.endswith('/'):
            path += 'index.html'
        checked += 1
        if path not in pages or (target.fragment and unquote(target.fragment) not in pages[path].ids):
            errors.add(f"{name} -> {link}")

if errors:
    raise SystemExit("\n".join(sorted(errors)))
print(f"Checked {checked} internal links in {len(pages)} HTML files.")
