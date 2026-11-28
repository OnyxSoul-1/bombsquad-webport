#!/usr/bin/env python3
# PORT BY ONYX$OUL-1
"""Prepare your own offline assets. This tool downloads and distributes no game data.

With no arguments, select your authorized, official BombSquad 1.8.11 desktop
executable. A separate temporary cache/config/mods directory is used. The
*official game* may use the Internet to populate that cache on its first run.
Quit it normally once its title/menu is fully visible.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('executable', nargs='?', type=Path, help='The official game, not an APK, installer or PS4 package')
    ap.add_argument('--ba-data', type=Path, help='Matching ba_data directory, if not beside the executable')
    ap.add_argument('--cache', type=Path, help='Use an already warm portable cache, without launching a game; also give --ba-data')
    ap.add_argument('--output', type=Path, default=Path.cwd()/'my-bombsquad.baw')
    a = ap.parse_args()
    out = a.output.expanduser().resolve()
    if out.suffix.lower() != '.baw':
        ap.error('Output must be a .baw file.')
    if out.exists():
        ap.error('Output already exists. Move it aside or specify --output NEW-NAME.baw.')
    if (HERE/'site').resolve() in out.parents:
        ap.error('Keep your private game data outside the public site directory.')
    exe = a.executable
    if not exe and not a.cache:
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk(); root.withdraw()
            chosen = filedialog.askopenfilename(title='Select your official BombSquad 1.8.11 executable')
            root.destroy()
        except Exception:
            chosen = input('Full path to your official BombSquad executable: ').strip().strip('"')
        if not chosen: raise SystemExit('Cancelled; no files written.')
        exe = Path(chosen)
    if exe:
        exe = exe.expanduser().resolve()
        if not exe.is_file() or exe.suffix.lower() in {'.apk','.pkg','.zip','.msi','.dmg'}:
            ap.error('Select the installed desktop game executable, not a download package.')
    data = a.ba_data
    if not data and exe:
        candidates = [exe.parent/'ba_data', exe.parent.parent/'Resources'/'ba_data', exe.parent.parent/'ba_data']
        data = next((d for d in candidates if (d/'manifest.json').is_file()), None)
    if not data: ap.error('Cannot locate ba_data. Give --ba-data followed by the folder containing its manifest.json.')
    data = data.expanduser().resolve()
    try:
        bundled = json.loads((data/'manifest.json').read_bytes())['asset_package_versions']['1345']['apverid']
    except (OSError, KeyError, ValueError):
        ap.error('This ba_data does not match BombSquad 1.8.11 build 23099.')
    if bundled != 'a-0.babuiltinassets.261122': ap.error('Unexpected built-in asset package version.')
    out.parent.mkdir(parents=True, exist_ok=True)

    def pack(cache):
        # Finish atomically: an interrupted job never masquerades as a usable pack.
        with tempfile.TemporaryDirectory(dir=out.parent, prefix='.ba-pack-') as tmp:
            part = Path(tmp)/out.name
            subprocess.run([sys.executable, str(HERE/'pack.py'), 'assets', str(data), str(cache), str(part)], check=True)
            part.replace(out)
        print('Ready:', out, '\nKeep this file private. Choose it in the web launcher or copy it privately to your phone.', flush=True)

    if a.cache:
        pack(a.cache.expanduser().resolve()); return
    assert exe
    with tempfile.TemporaryDirectory(prefix='ba-local-assets-') as tmp:
        base = Path(tmp); config = base/'config'; cache = base/'cache'; mods = base/'mods'
        for d in (config, cache, mods): d.mkdir()
        (config/'config.json').write_text('{"Lang":"English"}', encoding='utf-8')
        env = dict(os.environ, BA_FORCE_TEXTURE_PROFILE='fallback_v1')
        print('Opening your official game in a separate cache. Let it finish its first-run download.\nOnce its main menu is fully visible, quit the game normally to finish packing.', flush=True)
        res = subprocess.run([str(exe), '-B', '-d', str(data.parent), '-C', str(config), '-a', str(cache), '-m', str(mods)], cwd=exe.parent, env=env)
        if res.returncode != 0 and not (cache/'manifest.json').is_file():
            raise SystemExit(f'The official game exited with code {res.returncode} before its cache was ready.')
        pack(cache)


if __name__ == '__main__':
    try: main()
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        raise SystemExit(f'Could not prepare game data: {exc}') from exc
