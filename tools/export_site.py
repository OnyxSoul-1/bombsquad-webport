#!/usr/bin/env python3
# PORT BY ONYX$OUL-1
"""Build the GitHub Pages edition and the offline Linux download from public source only."""
import argparse
import base64
import csv
import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

from export_game import materialize as build_game

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / 'tools' / 'pages'
OLD_READER_SHA = '7e3fa1e37bd31ad2e4d94b1590be42541f8be563ecb890c7288cb6fb0a116996'
KIT = {
    'party-lab.py': 'tools/pages/party-lab.py',
    'START-HERE.md': 'guide/AFTER-HOURS.md',
    'lantern.pack.json': 'guide/lantern.pack.json',
    'LICENSE': 'LICENSE',
    'LICENSE-upstream.txt': 'LICENSE-upstream.txt',
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_linux_zip(site):
    """Rebuild a self-contained kit. Never recursively zip the repo or user's folder."""
    with (ROOT / 'PUBLIC-FILES.tsv').open(encoding='utf8', newline='') as f:
        next(f)  # release comment
        public = {r['path']: (int(r['bytes']), r['sha256']) for r in csv.DictReader(f, delimiter='\t')}

    def source(name):
        if name not in public or name.startswith('/') or '..' in Path(name).parts or '\\' in name:
            raise ValueError('Not an audited public input: ' + name)
        p = ROOT / name
        if p.is_symlink() or not p.is_file() or ROOT not in p.resolve().parents:
            raise ValueError('Invalid public input: ' + name)
        b = p.read_bytes()
        if public[name] != (len(b), sha(b)):
            raise ValueError('Public input changed since review: ' + name)
        return b

    names = source('tools/pages/linux-source-files.txt').decode('utf8').splitlines()
    if names != sorted(set(names)):
        raise ValueError('Duplicate or unordered Linux kit input list')
    # The offline kit uses the standalone game builder, not this Pages wrapper.
    engine = {n: source('tools/export_game.py' if n == 'tools/export_site.py' else n) for n in names}
    manifest = {'edition': '1.8.11-web.5 / After Hours',
                'source': {n: sha(b) for n, b in engine.items()},
                'site': sorted(p.relative_to(site).as_posix() for p in site.rglob('*') if p.is_file()),
                'kit': list(KIT)}
    with zipfile.ZipFile(site / 'party-lab-linux.zip', 'x') as z:
        def put(name, data):
            i = zipfile.ZipInfo('Party-Lab-After-Hours/' + name, (2026, 11, 28, 0, 0, 0))
            i.create_system = 3
            i.external_attr = 0o100644 << 16
            z.writestr(i, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        for name, path in KIT.items():
            put(name, source(path))
        put('code-files.json', (json.dumps(manifest, indent=2) + '\n').encode())
        for name, data in engine.items():
            put('engine/' + name, data)


def add_pages_files(site):
    spec = json.loads((site / 'offline-spec.json').read_bytes())
    if '<!-- BA-READER-5 -->' not in (site / 'offline-player-v5-keys.html').read_text(encoding='utf8'):
        raise ValueError('Missing current full-HTML reader')
    for name, pin in spec.items():
        data = (site / name).read_bytes()
        if (len(data), sha(data)) != (pin['bytes'], pin['sha256']):
            raise ValueError('Embedded resource checksum mismatch: ' + name)
    write_linux_zip(site)  # before adding the hosting-only extras
    shutil.copyfile(ROOT / KIT['START-HERE.md'], site / 'linux-guide.txt')
    shutil.copyfile(ROOT / KIT['lantern.pack.json'], site / 'lantern.pack.json')
    # Hosted documentation only: keep links out of the kit and pinned offline game.
    guide = (ROOT / 'web/field-guide.html').read_text(encoding='utf8')
    art = (ROOT / 'guide/art/after-hours.svg').read_bytes()
    asset = 'src="../guide/art/after-hours.svg"'
    if guide.count(asset) != 1:
        raise ValueError('Missing local field-guide cover')
    guide = guide.replace(asset, 'src="data:image/svg+xml;base64,' + base64.b64encode(art).decode('ascii') + '"')
    (site / 'field-guide.html').write_text(guide, encoding='utf8')
    index = site / 'index.html'
    html = index.read_text(encoding='utf8')
    marker = '<div class="by">BALLISTICA 1.8.11'
    before_cards = '<div id="bookGrid"'
    if html.count(marker) != 1 or html.count(before_cards) != 1:
        raise ValueError('Hosting guide/download insertion points changed')
    mib = (site / 'party-lab-linux.zip').stat().st_size / (1024 * 1024)
    link_opts = 'target="_blank" rel="noopener noreferrer"'
    html = html.replace(marker, (
        '<div class="row"><a download="party-lab-linux.zip" href="./party-lab-linux.zip">'
        f'↓ Complete offline Linux kit · {mib:.1f} MiB</a>'
        f'<a href="./field-guide.html" {link_opts}>Player field guide ↗</a></div>' + marker
    ))
    html = html.replace(before_cards, (
        f'<p class="sub"><a href="./field-guide.html#account-only" {link_opts}>'
        'Why do I see initials or “Account only”? ↗</a></p>' + before_cards
    ))
    index.write_text(html, encoding='utf8')

    # Old personal exports contain this versioned reader URL. Keep the actual
    # independently pinned web.4 reader; never relabel web.5 code as web.4.
    legacy = (PAGES / 'legacy-reader-v4.html').read_bytes()
    if sha(legacy) != OLD_READER_SHA:
        raise ValueError('Immutable public web.4 reader differs from its released checksum')
    (site / 'offline-player-v4.html').write_bytes(legacy)
    sw = site / 'sw.js'
    script = sw.read_text(encoding='utf8')
    if script.count('const urls=new Set(') != 1 or script.count('onyx-public-party:v5.2:') != 1:
        raise ValueError('Service worker setup changed')
    # Distinct Pages cache after an owner edits a public resource, at either path scope.
    tag = hashlib.sha256()
    for f in sorted(site.rglob('*')):
        if f.is_file():
            tag.update(f.relative_to(site).as_posix().encode() + b'\0' + hashlib.sha256(f.read_bytes()).digest())
    script = script.replace('onyx-public-party:v5.2:', 'onyx-public-party:web5-' + tag.hexdigest()[:16] + ':')
    script = script.replace('const urls=new Set(', "files.push('offline-player-v4.html','field-guide.html');\nconst urls=new Set(")
    # On an update, keep only byte-verified *public readers* previously saved at
    # this same scope. Never copy game media, personal HTML or unrelated cached files.
    pins = {}
    for name in ('offline-player-v4.html', 'offline-player-v5.html', 'offline-player-v5-keys.html'):
        data = (site / name).read_bytes()
        pins[name] = [len(data), sha(data)]
    script += """
self.addEventListener('install',event=>event.waitUntil((async()=>{
  const readers=__READER_PINS__,keys=(await caches.keys()).filter(k=>k!==cn&&k.startsWith('onyx-public-party:')&&k.endsWith(':'+base.pathname));
  if(!keys.length)return;
  const dest=await caches.open(cn);
  for(const [name,[size,digest]] of Object.entries(readers)){
    const u=new URL(name,base).href;
    for(const key of keys){
      const r=await (await caches.open(key)).match(u);if(!r||!r.ok)continue;
      const b=await r.clone().arrayBuffer();if(b.byteLength!==size)continue;
      const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
      if(hash===digest){await dest.put(u,r);break}
    }
  }
})().catch(()=>{})));
""".replace('__READER_PINS__', json.dumps(pins, separators=(',', ':')))
    sw.write_text(script, encoding='utf8')


def materialize(destination):
    destination = destination.expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        raise ValueError('Choose a new or empty output folder')
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        site = Path(tmp) / 'site'
        build_game(site)
        add_pages_files(site)
        if destination.exists():
            destination.rmdir()  # only an empty dir; never replace user files
        site.rename(destination)
    print('GitHub Pages build ready:', destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    materialize(parser.parse_args().destination)
