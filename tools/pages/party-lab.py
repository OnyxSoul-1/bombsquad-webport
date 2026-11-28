#!/usr/bin/env python3
# PORT BY ONYX$OUL-1 | No pip, Git, WAN, elevated privileges or special browser flags.
"""After Hours: prepare public code locally, then host the game on loopback and (optionally) controllers on Wi-Fi."""
import argparse, hashlib, io, json, os, runpy, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE='BombSquad-Party-Lab-Public.zip';BASE_HASH='3ff4675c3422c622996fb20430cd7a29591d10fac979776d9bef7931f301ff03'
CACHE=ROOT/'local-public-game';LABEL='Party-Lab-After-Hours';M=json.loads((ROOT/'code-files.json').read_text(encoding='utf8'));sha=lambda b:hashlib.sha256(b).hexdigest()
def bail(s):raise SystemExit(s)
def safe(name):return isinstance(name,str) and not name.startswith('/') and '\\' not in name and all(v not in ('','.','..') for v in name.split('/'))
if not all(safe(n) for n in [*M['source'],*M['site']]):bail('Invalid public code inventory.')

def sources(base):
    result={};full=(ROOT/'engine').is_dir()
    donor=None
    try:
        if not full:
            candidates=[base] if base else [ROOT/BASE,ROOT.parent/BASE,Path.cwd()/BASE,Path.home()/'Downloads'/BASE];d=next((p for p in candidates if p and p.is_file()),None)
            if not d:bail('Compact edition: put the original '+BASE+' (do not unzip it) next to party-lab.py, or use --base PATH. The complete Linux kit does not need this second ZIP.')
            if d.stat().st_size!=7411244 or sha(d.read_bytes())!=BASE_HASH:bail('Wrong public base ZIP. Expected the unmodified web.4 '+BASE+'. Nothing changed.')
            donor=zipfile.ZipFile(d)
        for name,h in M['source'].items():
            p=ROOT/('engine' if full else 'update')/name
            b=p.read_bytes() if p.is_file() else donor.read('BombSquad-Party-Lab/'+name) if donor else None
            if b is None or sha(b)!=h:bail('Missing or changed public code: '+name)
            result[name]=b
    finally:
        if donor:donor.close()
    return result

def install(base):
    stamp=CACHE/'build-record.json';tag=sha((ROOT/'code-files.json').read_bytes())
    if CACHE.exists():
        if not stamp.is_file():bail('An unrelated folder named local-public-game already exists. Move it aside first.')
        record=json.loads(stamp.read_text(encoding='utf8'))
        if record.get('release')!=tag or set(record.get('site',{}))!=set(M['site']):bail('Cached build is from another release. Rename local-public-game and run again.')
        for n,h in record['site'].items():
            p=CACHE/'site'/n
            if p.is_symlink() or not p.is_file() or sha(p.read_bytes())!=h:bail('Cached file changed: '+n+'. Rename local-public-game, then rebuild.')
        return CACHE/'site'
    with tempfile.TemporaryDirectory(prefix='.preparing-',dir=ROOT) as td:
        work=Path(td);src=work/'source';target=work/'generated';target.mkdir();dst=target/'site'
        for n,b in sources(base).items():p=src/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        print('Preparing the public game code from local files (first run only)…',flush=True)
        subprocess.run([sys.executable,'-B',str(src/'tools/export_site.py'),str(dst)],check=True)
        inventory={p.relative_to(dst).as_posix():sha(p.read_bytes()) for p in dst.rglob('*') if p.is_file()}
        if set(inventory)!=set(M['site']):bail('Unexpected public output. Nothing installed.')
        (target/'build-record.json').write_text(json.dumps({'release':tag,'site':inventory},sort_keys=True)+'\n',encoding='utf8');target.rename(CACHE)
    return CACHE/'site'

def bundle(base,out):
    if out.exists():bail('Output ZIP exists; choose a new filename.')
    data=sources(base)
    with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        def put(name,buf):
            info=zipfile.ZipInfo(LABEL+'/'+name,(2026,11,28,0,0,0));info.create_system=3;info.external_attr=(0o100644<<16);z.writestr(info,buf,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
        for n in M['kit']+['code-files.json']:put(n,(ROOT/n).read_bytes())
        for n,b in sorted(data.items()):put('engine/'+n,b)
    print('Complete PUBLIC Linux kit:',out,'(no .baw or personal HTML).')

def main():
    ap=argparse.ArgumentParser(add_help=False);ap.add_argument('--base',type=Path);ap.add_argument('--build-only',action='store_true');ap.add_argument('--bundle',type=Path);opts,rest=ap.parse_known_args()
    if sys.version_info[:2]<(3,8):bail('Use Python 3.8 or newer. No packages are needed.')
    if '--help' in rest or '-h' in rest:
        print(__doc__+'\npython3 party-lab.py [--lan] [--ip YOUR_WIFI_IPV4] [--show-ips] [--port 8784] [--pad-port 8785] [--no-open]\nAdvanced: --build-only, --base PATH (compact edition), --bundle NEW.zip (make the complete shareable public kit).');return
    if opts.bundle:bundle(opts.base,opts.bundle);return
    site=install(opts.base)
    if opts.build_only:print('Ready:',site);return
    # Serve exactly the public site files, never a directory or arbitrary path from a client.
    allowed={'/'+n:site/n for n in M['site'] if not n.startswith('.') and n!='_headers'};allowed['/']=site/'index.html';sys.argv=[sys.argv[0],*rest];runpy.run_path(str(site/'play-offline.py'))['main'](allowed)
if __name__=='__main__':main()
