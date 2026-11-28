#!/usr/bin/env python3
# PORT BY ONYX$OUL-1
"""Owner tool for an intentional edit to public Python game code. Does not repin input archives or Wasm."""
import hashlib
import json
import tempfile
from pathlib import Path
from compile_runtime import compile_runtime


def main():
    root = Path(__file__).resolve().parents[1]
    payload = root / 'payload'
    desc = payload / 'release.json'
    m = json.loads(desc.read_bytes())
    for name in ('ballisticakit.wasm.xz', 'python-sources.baweb.xz', 'runtime-order.json.xz'):
        if hashlib.sha256((payload / name).read_bytes()).hexdigest() != m['packed_sha256'][name]:
            raise ValueError('Unexpected change to an existing pinned input: ' + name)
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / 'runtime.raw'
        compile_runtime(payload / 'python-sources.baweb.xz', payload / 'runtime-order.json.xz', raw)
        digest = hashlib.sha256(raw.read_bytes()).hexdigest()
    if digest == m['runtime_raw_sha256']:
        print('Runtime pin already matches.')
        return
    print('Old runtime:', m['runtime_raw_sha256'], '\nNew runtime:', digest)
    m['runtime_raw_sha256'] = digest
    desc.write_text(json.dumps(m, indent=2)+'\n', encoding='utf8')
    print('Review payload/release.json, then refresh PUBLIC-FILES.tsv after reviewing all public source changes.')


if __name__ == '__main__':
    main()
