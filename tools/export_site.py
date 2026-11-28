#!/usr/bin/env python3
# PORT BY ONYX$OUL-1
"""Restore the complete public Party Lab website. CPython 3.14.2; no network, game media, C++ compiler or pip packages."""
import argparse, gzip, hashlib, json, lzma, shutil, subprocess, sys, tempfile
from pathlib import Path
from make_offline import add
ROOT=Path(__file__).resolve().parents[1]; PAYLOAD=ROOT/'payload'
INPUT=('index.html boot.mjs launcher.mjs local-data.mjs browser-pack.mjs caps.mjs ballisticakit.mjs notices.txt party.css setup.mjs catalog.mjs arenas.json pads.mjs lan.mjs pad.html phone.mjs vendor/qrcode.js vendor/jsQR.js vendor/LICENSE-jsQR.txt vendor/LICENSE-qrcode.txt sw.js receive.html receive.mjs asset-tools.zip _headers').split()
sha=lambda b:hashlib.sha256(b).hexdigest()

def materialize(destination):
    if sys.implementation.name!='cpython' or sys.version_info[:3]!=(3,14,2):raise SystemExit('Use CPython 3.14.2 to reproduce the embedded interpreter’s bytecode. The included GitHub Pages workflow installs it automatically.')
    m=json.loads((PAYLOAD/'release.json').read_bytes());pins=m['packed_sha256'];names=('ballisticakit.wasm.xz','python-sources.baweb.xz','runtime-order.json.xz')
    if set(pins)!=set(names) or any(sha((PAYLOAD/n).read_bytes())!=pins[n] for n in names):raise ValueError('Corrupted or missing public-code payload.')
    w=lzma.decompress((PAYLOAD/names[0]).read_bytes())
    if not w.startswith(b'\0asm') or sha(w)!=m['wasm_sha256']:raise ValueError('Wrong Wasm engine')
    destination=destination.resolve();destination.mkdir(parents=True,exist_ok=True)
    if any(destination.iterdir()):raise ValueError('Choose a new or empty output folder, never the repository or your Downloads folder.')
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        work=Path(tmp);site=work/'public';site.mkdir();raw=work/'runtime.raw';(site/'ballisticakit.wasm').write_bytes(w)
        subprocess.run([sys.executable,'-I','-S','-B',str(ROOT/'tools/compile_runtime.py'),str(PAYLOAD/names[1]),str(PAYLOAD/names[2]),str(raw)],check=True)
        if sha(raw.read_bytes())!=m['runtime_raw_sha256']:raise ValueError('Runtime did not match the pinned release. Use a standard release build of CPython 3.14.2.')
        with raw.open('rb') as src,(site/'runtime.baw').open('wb') as out,gzip.GzipFile(filename='',fileobj=out,mode='wb',compresslevel=4,mtime=0) as gz:shutil.copyfileobj(src,gz,512*1024)
        for name in INPUT:
            src=ROOT/'web'/name;dst=site/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
        (site/'.nojekyll').touch();add(site)
        for f in site.iterdir():shutil.move(str(f),destination/f.name)
    print('Verified complete public site:',destination,'\nWasm and uncompressed Python runtime match the release hashes. No personal files used.')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('destination',type=Path);materialize(ap.parse_args().destination)
