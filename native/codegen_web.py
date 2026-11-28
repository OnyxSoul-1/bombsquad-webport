#!/usr/bin/env python3
# PORT BY ONYX$OUL-1
"""PCOMMAND driver for the pinned fork's public codegen Makefile.
Use on a separate checkout prepared for the web. No game APIs are replaced.
BA_SOURCE and a Python 3.14 environment with pconfig/requirements_build.txt required.
"""
from pathlib import Path
import os,sys
r=Path(os.environ['BA_SOURCE']).resolve()
sys.path[:0]=[str(r/'tools'),str(r/'src/codegen'),str(r/'src/assets/ba_data/python')]
from batools import pcommands,pcommands2,pcommands3
if sys.argv[1]=='gen_monolithic_register_modules':
    # Documented spinoff feature exclusion, applied ONLY to registration of
    # built-in Python modules. No cloud/account/entitlement API is faked.
    from batools.featureset import FeatureSet
    original=FeatureSet.get_all_for_project
    FeatureSet.get_all_for_project=staticmethod(lambda root:[f for f in original(root) if f.name!='plus'])
for module in (pcommands,pcommands2,pcommands3):
    fn=getattr(module,sys.argv[1],None)
    if fn is not None and sys.argv[1].startswith('gen_'):
        fn();break
else:
    raise SystemExit(f'Not a build generator: {sys.argv[1]}')
