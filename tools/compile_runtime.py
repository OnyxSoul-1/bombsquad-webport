#!/usr/bin/env python3
# PORT BY ONYX$OUL-1. Private implementation of export_site.py; compile pinned text only, never import the game.
# An isolated child keeps the publishing CLI's imports out of CPython's string-intern table (marshal ref flags).
import gzip, hashlib, importlib.util, io, json, lzma, marshal, re, struct, sys
from pathlib import Path

def compile_runtime(source_archive, order_archive, dest):
    if sys.version_info[:3]!=(3,14,2) or sys.implementation.name!='cpython':raise ValueError('CPython 3.14.2 required')
    f=io.BytesIO(lzma.decompress(Path(source_archive).read_bytes()));order=json.loads(lzma.decompress(Path(order_archive).read_bytes()));records={}
    if f.read(7)!=b'BAWEB1\n' or len(order)!=len(set(order)) or len(order)!=2387:raise ValueError('Invalid public source header / order')
    while True:
        n,l=struct.unpack('<HI',f.read(6))
        if not n:
            if l or f.read(1):raise ValueError('Invalid source pack terminator')
            break
        name=f.read(n).decode();b=f.read(l)
        if len(b)!=l or name in records or not re.fullmatch(r'/(?:ba_data/python(?:-site-packages)?|pylib)/[\w./-]+',name) or '..' in name or '/assets/' in name:raise ValueError('Unexpected public code record')
        records[name]=b
    for name,b in tuple(records.items()):
        if name.endswith('.py'):
            # The temporary code object avoids an extra root-reference flag in the marshal encoding.
            records['/cache/pyc'+name[:-3]+'.cpython-314.opt-1.pyc']=importlib.util.MAGIC_NUMBER+struct.pack('<I',1)+importlib.util.source_hash(b)+marshal.dumps(compile(b,name,'exec',dont_inherit=True,optimize=1))
    if set(records)!=set(order):raise ValueError('Unexpected code record set')
    with Path(dest).open('xb') as out:
        out.write(b'BAWEB1\n')
        for name in order:
            k=name.encode();b=records[name];out.write(struct.pack('<HI',len(k),len(b))+k+b)
        out.write(bytes(6))
if __name__=='__main__':compile_runtime(*sys.argv[1:])
