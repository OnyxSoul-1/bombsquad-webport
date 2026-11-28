#!/usr/bin/env python3
"""Check this repo's hand-written Markdown links and, optionally, its exported field guide."""
import argparse
import base64
import re
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'guide/art/after-hours.svg'


def prose(path):
    # This project uses inline Markdown links and fenced code blocks.
    return re.sub(r'^\s*```[^\n]*\n.*?^\s*```[^\n]*$', '', path.read_text(encoding='utf-8'), flags=re.M | re.S)


def anchors(path):
    def slug(heading):
        return ''.join(c for c in heading.lower() if c in ' -_' or unicodedata.category(c)[0] in 'LN').replace(' ', '-')
    return {slug(line.group(1).strip()) for line in re.finditer(r'^#{1,6} +(.+)$', prose(path), re.M)}


def check_docs():
    docs = [ROOT / 'README.md', ROOT / 'CREDITS.md', *sorted((ROOT / 'guide').glob('*.md'))]
    count = 0
    for path in docs:
        for ref in re.findall(r'\]\(([^)\s]+)\)', prose(path)):
            link = urlsplit(ref)
            if link.scheme in ('https', 'mailto'):
                continue
            assert not link.scheme and not link.netloc, (path, ref)
            dest = (path.parent / unquote(link.path)).resolve() if link.path else path
            assert ROOT in dest.parents and dest.exists(), (path, ref)
            if link.fragment and dest.suffix == '.md':
                assert unquote(link.fragment) in anchors(dest), (path, ref)
            count += 1
    print(f'OK: {len(docs)} project Markdown files; {count} local link targets checked.')


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs, self.ids, self.images = [], set(), []

    def handle_starttag(self, tag, pairs):
        a = dict(pairs)
        if 'id' in a:
            assert a['id'] not in self.ids, a['id']
            self.ids.add(a['id'])
        if tag == 'a':
            self.hrefs.append(a['href'])
        if tag == 'img':
            assert a.get('alt')
            self.images.append(a['src'])


def check_site(site):
    guide = Links()
    guide.feed((site / 'field-guide.html').read_text(encoding='utf-8'))
    assert len(guide.images) == 1 and guide.images[0].startswith('data:image/svg+xml;base64,')
    assert base64.b64decode(guide.images[0].split(',', 1)[1], validate=True) == ART.read_bytes()
    assert {'first-round', 'account-only', 'pads', 'workshop'} <= guide.ids
    for ref in guide.hrefs:
        link = urlsplit(ref)
        assert not link.scheme and not link.netloc and not link.path.startswith('/'), ref
        if link.fragment:
            assert not link.path and link.fragment in guide.ids, ref
        if link.path:
            dest = (site / link.path).resolve()
            if dest.is_dir():
                dest = dest / 'index.html'
            assert site in dest.parents and dest.is_file(), ref
    game = Links()
    game.feed((site / 'index.html').read_text(encoding='utf-8'))
    assert {'./field-guide.html', './field-guide.html#account-only'} <= set(game.hrefs)
    assert 'field-guide.html' not in (site / 'offline-view.html').read_text(encoding='utf-8')
    print('OK: hosted guide, embedded cover, same-scope links and offline isolation at', site)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path, nargs='?', help='output of tools/export_site.py or the workflow Pages directory')
    args = parser.parse_args()
    if not __debug__:
        sys.exit('Run without -O so validation assertions are enabled.')
    check_docs()
    if args.site:
        root = args.site.resolve()
        check_site(root)
        if (root / 'web/index.html').is_file():
            check_site(root / 'web')
