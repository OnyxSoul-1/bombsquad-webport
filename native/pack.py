#!/usr/bin/env python3
# PORT BY ONYX$OUL-1
"""Prepare a public Python runtime or an explicitly local, privately held asset file.
No fetch, no credentials or mods/configs, no native executables, no account data.
Usage: pack.py runtime SOURCE CPYTHON TOOL_SITE OUT  |  pack.py assets BA_DATA CACHE OUT
"""
import sys, gzip, struct, json, hashlib, re, os
from pathlib import Path

# Exact required set for the public metascan in this pinned build.
REQUIRED = frozenset('1243 1345 896 637 897 1231 1230 1417 1418 1249 1257'.split())
COORDS = frozenset(('constant', 'language/eng', 'textures/fallback_v1.gamma.regular',
                    'audio/vorbis_v1.regular', 'meshes/bob_v1.regular'))

def files(root, skip=()):
    for p in sorted(root.rglob('*')):
        rel=p.relative_to(root)
        if p.is_file() and not p.is_symlink() and not any(x in skip or x.startswith('.') for x in rel.parts): yield p,rel.as_posix()

def addtree(pairs,root,prefix,pred,skip=()):
    for p,rel in files(root,skip):
        if pred(p):pairs[prefix+'/'+rel]=p

def write(out,pairs,precompile=False):
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',compresslevel=4,mtime=0) as f:
        f.write(b'BAWEB1\n')
        def record(name,b):
            n=name.encode();f.write(struct.pack('<HI',len(n),len(b)));f.write(n);f.write(b)
        for name,p in sorted(pairs.items()):
            b=p if isinstance(p, bytes) else p.read_bytes()
            if name=='/ba_data/python-site-packages/urllib3/__init__.py':
                # Its fetch adapter is for Pyodide. Our offline embedding is
                # real CPython but provides no Pyodide js proxy module.
                b=b.replace(b'if sys.platform == "emscripten":',b'from importlib.util import find_spec as _find_spec\nif sys.platform == "emscripten" and _find_spec("js") is not None:')
            record(name,b)
            if precompile and name.endswith('.py'):
                # The engine runs opt level 1 and sets PYTHONPYCACHEPREFIX.
                # Unchecked hash pycs are tied to this exact embedded source
                # package; source remains available to the real metascan.
                import importlib.util as u, marshal
                code=compile(b,name,'exec',dont_inherit=True,optimize=1)
                pyc=u.MAGIC_NUMBER+struct.pack('<I',1)+u.source_hash(b)+marshal.dumps(code)
                record('/cache/pyc'+name[:-3]+'.cpython-314.opt-1.pyc',pyc)
        f.write(bytes(6))
    print(f'{out.name}: {len(pairs)} files, {out.stat().st_size:,} bytes')

def main():
    argv=sys.argv[1:]
    if not argv or argv[0] not in {'assets','runtime'} or len(argv)!={'assets':4,'runtime':5}.get(argv[0]):
        raise SystemExit(__doc__)
    mode,*args=argv; out=Path(args.pop()).resolve(); pairs={}
    if mode=='runtime':
        src,py,site=map(lambda p:Path(p).resolve(),args)
        skip={'__pycache__','test','tests','ensurepip','idlelib','tkinter','turtledemo','venv','lib2to3','pydoc_data'}
        addtree(pairs,py/'Lib','/pylib',lambda p:p.suffix=='.py',skip)
        keep=lambda p:p.suffix in {'.py','.zstddict'}
        addtree(pairs,src/'src/assets/ba_data/python','/ba_data/python',keep,{'__pycache__','baplus'})
        for name in ('efro','bacommon','bacommontools'):
            addtree(pairs,src/'tools'/name,'/ba_data/python/'+name,keep,{'__pycache__'})
        pairs['/ba_data/python-site-packages/typing_extensions.py']=site/'typing_extensions.py'
        for n in ('certifi','urllib3','websockets'):
            addtree(pairs,site/n,'/ba_data/python-site-packages/'+n,lambda p:p.suffix in {'.py','.pem'}, {'__pycache__'})
    elif mode=='assets':
        data,cache=map(lambda p:Path(p).resolve(),args)
        # Import only manifests and content-addressed files. Never package
        # user preferences, logs, mods, recordings, keys, accounts or saves.
        bundle=json.loads((data/'manifest.json').read_bytes()); warm=json.loads((cache/'manifest.json').read_bytes())
        if '1345' not in bundle.get('asset_package_versions',{}):raise SystemExit('Wrong ba_data: expected build 23099 (builtin package 1345).')
        if warm.get('v')!=4 or not warm.get('p'):raise SystemExit('Missing downloaded cache; launch the matching official game first.')
        built = bundle['asset_package_versions']; local = warm['p']
        missing = REQUIRED - (built.keys() | local.keys())
        if missing: raise SystemExit('Cache not ready for 23099. Missing packages: ' + ', '.join(sorted(missing)) + '. Let the matching official game reach its menu, then quit.')
        for n in REQUIRED:
            fm = set(built.get(n,{}).get('flavor_manifests',{})) | set(local.get(n,{}).get('fm',{}))
            if COORDS - fm:
                raise SystemExit('Package '+n+' lacks '+', '.join(sorted(COORDS-fm))+'. Use prepare.py to warm an English fallback_v1 cache.')
        def dump(o): return json.dumps(o, sort_keys=True, separators=(',',':')).encode()
        # Reconstruct using only the schema needed for this build. Do not
        # serialize account metadata, source paths, timestamps, or other packages.
        bx={k:{'apverid':v['apverid'],'flavor_manifests':{c:h for c,h in v['flavor_manifests'].items() if c in COORDS}} for k,v in built.items() if k in REQUIRED}
        cx={k:{'fm':{c:h for c,h in v['fm'].items() if c in COORDS},'lu':0.0} for k,v in local.items() if k in REQUIRED}
        pairs['/ba_data/manifest.json']=dump({'asset_package_versions':bx})
        pairs['/cache/manifest.json']=dump({'v':4,'p':cx,'f':{h:0.0 for v in cx.values() for h in v['fm'].values()}})
        # Keep only referenced assets, not outdated blobs or unneeded desktop
        # BC7 textures. Universal fallback_v1 can be uploaded to WebGL2.
        def blob(h):
            if not isinstance(h,str) or not re.fullmatch('[0-9a-f]{64}',h):raise ValueError('Invalid asset hash')
            for root,prefix in ((data,'/ba_data'),(cache,'/cache')):
                rel='assets/'+h[:2]+'/'+h[2:]; f=root/rel
                if f.is_file() and not f.is_symlink():
                    key=prefix+'/'+rel
                    if key not in pairs and hashlib.sha256(f.read_bytes()).hexdigest()!=h:raise ValueError('Damaged blob: '+h)
                    pairs[key]=f;return f
            raise FileNotFoundError('Missing local asset '+h)
        def include(flavors):
            for name,h in flavors.items():
                if name.startswith('textures/') and 'fallback_v1' not in name:continue
                if name.startswith('language/') and name!='language/eng':continue
                m=json.loads(blob(h).read_bytes())
                for tags in m['e'].values():
                    for entry in tags.values():blob(entry['h'])
        for v in bx.values():include(v['flavor_manifests'])
        for v in cx.values():include(v['fm'])
    else:raise SystemExit(__doc__)
    if mode=="runtime" and sys.version_info[:3]!=(3,14,2):raise SystemExit("Build runtime.baw with Python 3.14.2")
    write(out,pairs,precompile=mode=="runtime")
if __name__=='__main__':main()
