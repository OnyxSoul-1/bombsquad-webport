#!/usr/bin/env python3
# PORT BY ONYX$OUL-1. Public source only; never run the game on the packager's Python.
"""Create the code pack. Its own embedded CPython 3.14.2 compiles modules as they are imported."""
import io, json, lzma, re, struct, sys
from pathlib import Path

def compile_runtime(source_archive,order_archive,dest):
    game=Path(__file__).resolve().parents[1]/'game';order=json.loads(lzma.decompress(Path(order_archive).read_bytes()))
    if len(order)!=2387 or len(set(order))!=2387:raise ValueError('Wrong public base')
    order=[p for p in order if not p.startswith('/cache/pyc/')]+['/ba_data/python/onyxstudio.py'];records={}
    src=io.BytesIO(lzma.decompress(Path(source_archive).read_bytes()))
    if src.read(7)!=b'BAWEB1\n':raise ValueError('Wrong source header')
    while True:
        n,l=struct.unpack('<HI',src.read(6))
        if not n:
            if l or src.read(1):raise ValueError('Damaged source end')
            break
        name=src.read(n).decode();b=src.read(l)
        if len(b)!=l or name in records or not re.fullmatch(r'/(?:ba_data/python(?:-site-packages)?|pylib)/[\w./-]+',name) or '..' in name or '/assets/' in name:raise ValueError('Unexpected source path')
        records[name]=b
    for short in ('onyxparty','onyxstudio'):records['/ba_data/python/'+short+'.py']=(game/(short+'.py')).read_bytes()
    path='/ba_data/python/bauiv1lib/mainmenu.py';old=b"level = classic.getcampaign('Easy').get_selected_level()\n                classic.launch_coop_game(f'Easy:{level}', args={";new=b"level = onyxparty.cooperative_mission()\n                classic.launch_coop_game(level, args={"
    if records[path].count(old)!=1:raise ValueError('Wrong native menu base')
    records[path]=records[path].replace(old,new)
    marker=b'            selected_child=play_button,\n        )';assert records[path].count(marker)==1
    # Signal only after the actual Play widget's entry animation, not merely asset registration.
    records[path]=records[path].replace(marker,marker+b"\n        if app.env.platform.value == 'web' and app.plus is None:\n            bui.apptimer(thistdelay+0.4,lambda:print('Party title ready',flush=True))")
    # Apply the web-only keyboard fixes to the pinned, shipped Python source.
    # Each anchor must occur exactly once; never silently patch a different runtime.
    kb='/ba_data/python/bauiv1lib/settings/keyboard.py'
    def patch(path,old,new):
        before=old.encode();after=new.encode()
        if records[path].count(before)!=1:raise ValueError('Unexpected keyboard source: '+path)
        records[path]=records[path].replace(before,after)
    patch(kb,"        for button in [", "        if default and bui.app.env.platform.value == 'web':\n            import onyxparty\n            self._settings.update(onyxparty.keyboard_policy()['defaults'][self._unique_id])\n            return\n        for button in [")
    patch(kb,'        dst = bui.app.classic.get_input_device_config(',
          "        if bui.app.env.platform.value == 'web':\n            import onyxparty\n            problem = onyxparty.keyboard_problem(self._unique_id, self._settings)\n            if problem:\n                bui.screenmessage(problem, color=(1, 0.7, 0.3))\n                return\n\n        dst = bui.app.classic.get_input_device_config(")
    patch(kb,'if bui.app.classic is not None:\n            bui.app.classic.master_server_v1_post(',
             'if bui.app.plus is not None and bui.app.classic is not None:\n            bui.app.classic.master_server_v1_post(')
    patch(kb,'        bui.app.config.apply_and_commit()\n',"        bui.app.config.apply_and_commit()\n        if bui.app.env.platform.value == 'web':\n            onyxparty.keyboard_committed()\n")
    # Releasing a different held key while capturing must not overwrite the actual keydown.
    patch(kb,"        self._settings[self._capture_button] = event['button']\n        if event['type'] == 'BUTTONDOWN':",
             "        if event['type'] == 'BUTTONDOWN':\n            self._settings[self._capture_button] = event['button']")
    patch('/ba_data/python/bauiv1lib/config.py','        cfg.apply_and_commit()\n\n\n#: Where',
          "        cfg.apply_and_commit()\n        if self._configkey == 'Keyboard P2 Enabled' and bui.app.env.platform.value == 'web':\n            import onyxparty\n            onyxparty.keyboard_committed()\n\n\n#: Where")
    if set(records)!=set(order) or len(order)!=1196:raise ValueError('Unexpected source record set')
    with Path(dest).open('xb') as out:
        out.write(b'BAWEB1\n')
        for name in order:
            path=name.encode();b=records[name];out.write(struct.pack('<HI',len(path),len(b))+path+b)
        out.write(bytes(6))
if __name__=='__main__':compile_runtime(*sys.argv[1:])
