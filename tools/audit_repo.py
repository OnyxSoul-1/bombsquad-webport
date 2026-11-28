#!/usr/bin/env python3
# PORT BY ONYX$OUL-1
"""Check the public release inventory and refuse obvious personal files. Never adds files to Git."""
import argparse, hashlib, io, json, os, re, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];CAT='PUBLIC-FILES.tsv';CREDIT='PORT BY ONYX$OUL-1'
TOP={'.gitignore','.gitattributes','README.md','LICENSE','LICENSE-upstream.txt','CREDITS.md',CAT,'.github','payload','native','game','guide','licenses','tests','tools','web'}
BIN={'payload/ballisticakit.wasm.xz','payload/python-sources.baweb.xz','payload/runtime-order.json.xz','web/asset-tools.zip'}
FORBID={'private','owner-preview','.netlify','.env','.ssh','claims','claim-url','live-url','ticket','credentials','secrets'}

def inventory():
    rows=[];bins=set();pins=json.loads((ROOT/'payload/release.json').read_bytes())['packed_sha256']
    for parent,dirs,files in os.walk(ROOT):
        folder=Path(parent);rel=folder.relative_to(ROOT);dirs[:]=sorted(d for d in dirs if d!='__pycache__' and not(rel==Path('.') and d in ('.git','_site','node_modules')))
        for n in list(dirs)+files:
            p=folder/n;r=p.relative_to(ROOT);name=r.as_posix()
            if p.is_symlink() or r.parts[0] not in TOP or set(r.parts)&FORBID or '\t' in name or '\n' in name:raise ValueError('Unexpected or private path: '+name)
            if n in dirs or name==CAT:continue
            if re.search(r'\.baw(?:\.part\d+)?$|\.(?:pem|key|log|apk|apks|bundle|bat|exe)$',n,re.I) or p.stat().st_size>4*1048576:raise ValueError('Unapproved artifact: '+name)
            b=p.read_bytes();h=hashlib.sha256(b).hexdigest()
            if name in BIN:
                bins.add(name)
                if name.endswith('.xz') and pins.get(n)!=h:raise ValueError('Public payload checksum failed: '+name)
                if name.endswith('.zip'):
                    with zipfile.ZipFile(io.BytesIO(b)) as z:
                        if set(z.namelist())!={'prepare.py','pack.py','Read me.txt'} or z.testzip() or sum(i.file_size for i in z.infolist())>45000:raise ValueError('Unexpected asset helper contents')
            else:
                try:t=b.decode('utf-8')
                except UnicodeError:raise ValueError('Unapproved binary: '+name) from None
                if '\x00' in t or n.endswith('.html') and re.search(r'<!-- BA-PERSONAL-HTML-[0-9]+ -->', t[:2048]):raise ValueError('Personal or binary content: '+name)
                if re.search(r'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|(?:github_pat_|gh[pousr]_)[A-Za-z0-9_]{24,}',t):raise ValueError('Possible credential: '+name)
            rows.append((name,len(b),h))
    if bins!=BIN:raise ValueError('Missing public payload file')
    return '# PORT BY ONYX$OUL-1\npath\tbytes\tsha256\tport_credit\n'+''.join(f'{n}\t{s}\t{h}\t{CREDIT}\n' for n,s,h in sorted(rows))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--refresh',action='store_true',help='after reviewing intentional source changes, refresh the digest inventory');a=ap.parse_args();t=inventory();f=ROOT/CAT
    if a.refresh:f.write_text(t)
    elif not f.is_file() or t!=f.read_text():raise SystemExit('Public inventory differs. Review changes before publishing; do not add a personal pack or HTML.')
    print('Public port inventory verified; no personal game HTML, media archive or private activation sender is included.')
