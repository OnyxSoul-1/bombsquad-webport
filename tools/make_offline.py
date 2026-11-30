#!/usr/bin/env python3
# PORT BY ONYX$OUL-1
"""Add the single export action to a Party Lab site and compile its small offline adapters. Never read player data."""
import argparse, hashlib, json, re, shutil
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
WEB=HERE/'web'
PUBLIC=('offline-host.mjs','offline-view.html','offline-phone.html','party.css','arenas.json','caps.mjs','vendor/qrcode.js','vendor/jsQR.js','notices.txt','ballisticakit.mjs','ballisticakit.wasm','runtime.baw')
BUTTON='<div id="personalExport"><button id="downloadFullGame" type="button" hidden>Download full game HTML offline</button><p class="sub" id="downloadState" role="status" hidden></p></div>'
MODULE='<script type="module" src="./offline-export.mjs"></script>'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('Adapter mismatch: '+a[:100])
    return s.replace(a,b,1)
def module(name,s,exports):
    return 'const '+name+' = await (async()=>{\n'+re.sub(r'\bexport (?=(?:async )?(?:const|function) )', '', s)+'\nreturn {'+','.join(exports.split())+'};\n})();\n'
def use(s,original,target):
    return re.subn(r"import \{([^}]+)\} from '\./"+re.escape(original)+r"\.mjs';",r'const {\1}='+target+';',s,count=1)[0]
def add(site):
    read=lambda f:(site/f).read_text();write=lambda f,s:(site/f).write_text(s)
    index=read('index.html').replace(MODULE,'').replace(BUTTON,'');launcher=read('launcher.mjs'); original=index
    index=once(index,'multiple></details></section>','multiple></details>'+BUTTON+'</section>');index=once(index,'</body>',MODULE+'</body>');write('index.html',index)
    local=read('local-data.mjs');marker='export const storedGameFile = () => savedPack;';
    if marker not in local:
        local=once(local,'export const hasAttachedPack',marker+'\nexport const hasAttachedPack');local=once(local,'async function openGameStream(file)', 'async function openGameStream(file,signal)');local=once(local,"fetch('./_personal/game',{headers:","fetch('./_personal/game',{signal,headers:");write('local-data.mjs',local)
    body=original.split('<body>',1)[1].split('<script type="module" src="./boot.mjs">',1)[0];body=once(body,'<details id="picker" open>','<details id="picker" hidden>');body=once(body,'<button id="offline">','<button id="offline" hidden>');body=once(body,'<button id="forget">','<button id="forget" hidden>');body=once(body,'href="./notices.txt"','id="localNotices"');body=once(body,'LOCAL EDITION','OFFLINE EDITION');body=once(body,'No online room, signaling server or relay. Use your regular Wi-Fi, not a guest network.', 'No Internet needed. Save the <a id="phoneFile" download="BombSquad-Phone-Pad.html">included controller HTML</a> and share that small file with your phone locally. Open it in a browser, then paste the host’s invitation code there. Use regular Wi-Fi, not a guest network.');body=once(body,'Use the phone camera, or open the controller link on the phone using local sharing.','Scan or copy the invitation text into the controller HTML on the phone. No website is required.');body=once(body,'Show controller link','Show invitation text');write('offline-view.html',body)
    lan=once(read('lan.mjs'),'t.src=new URL(file,import.meta.url)','t.src=O.url(file.replace(/^\\.\\//,\'\'))');lanNames='rtc nonce makeNote readNote qr scanReply copyFrom';head='// Generated from the same Party Lab sources. PORT BY ONYX$OUL-1\n';ls=module('LAN',lan,lanNames)
    pads=use(read('pads.mjs'),'lan','LAN');pads=once(pads,"const u=new URL('pad.html',location.href);u.hash=note;$('#offer').value=u.href;","$('#offer').value=note;");pads=once(pads,"qr($('#offerQR'),u.href)","qr($('#offerQR'),note)");ps=module('PADS',pads,'startPads')
    cat=once(read('catalog.mjs'),"await (await fetch(new URL('./arenas.json',import.meta.url))).json()","JSON.parse(await O.blob('arenas.json').text())");cs=module('CAT',cat,'fresh catalogue gameList mapList validatePack roundOK makeLaunch nameOK builtin arenas rules packExample arenaKey')
    stud=module('STUDIO',use(read('studio.mjs'),'catalog','CAT'),'editorGrid designRows startStudio localArtwork onNeedArt');check=module('CHECK',(WEB/'offline-check.mjs').read_text(),'checkGamePack');
    setup=use(use(read('setup.mjs'),'catalog','CAT'),'studio','STUDIO');setup=once(setup,'const PORTABLE=null;','const PORTABLE=O.seed;');setup=once(setup,"await import('./pads.mjs')",'PADS');ss=module('SETUP',setup,'partyConfig enablePads')
    keys=module('KEYS',read('keyboards.mjs'),'installKeyboards')
    launch=use(launcher,'keyboards','KEYS');launch=once(launch,"import {selectedPack,openGameStream,hasAttachedPack} from './local-data.mjs';","const selectedPack=()=>null, hasAttachedPack=()=>true, openGameStream=async()=>O.blob('game.baw').stream();");launch=use(launch,'setup','SETUP');launch=once(launch,"new Worker('./caps.mjs'","new Worker(O.url('caps.mjs')");launch=once(launch,"import('./ballisticakit.mjs')","import(O.url('ballisticakit.mjs'))");launch=once(launch,"await create({preRun:","await create({mainScriptUrlOrBlob:O.url('ballisticakit.mjs'),locateFile:name=>O.url(name),preRun:");launch=once(launch,"await fetch('runtime.baw')","new Response(O.blob('runtime.baw'))");launch=once(launch,"status('Your personal pack is attached. Choose a mode and launch.');","$('#attached').textContent='● Game data included in this HTML';status('Offline ready. Choose a mode and launch.');")
    # The downloaded edition must never contact a service worker, a private endpoint or a static file.
    launch=launch.split("$('#offline').onclick=",1)[0];write('offline-host.mjs',head+'export default async function startOffline(O){\n'+ls+ps+cs+stud+check+ss+keys+"let artStarted=false;STUDIO.onNeedArt(async()=>{if(artStarted)return;artStarted=true;try{const {previews}=await CHECK.checkGamePack(O.blob('game.baw'));STUDIO.localArtwork(previews);document.querySelector('#artNote').textContent='Artwork from the game pack inside this HTML.'}catch(e){document.querySelector('#artNote').textContent='Local previews unavailable: '+e.message}});\n"+launch+'\n}\n')
    phone=use(read('phone.mjs'),'lan','LAN');p=read('pad.html');p=once(p,'<link rel="stylesheet" href="./party.css">','<style>'+read('party.css')+'</style>');p=once(p,'<script type="module" src="./phone.mjs"></script>', '<script src="data:text/javascript;base64,'+__import__('base64').b64encode((site/'vendor/qrcode.js').read_bytes()).decode()+'"></script><script type="module">\n'+module('LAN',once(lan,'await script(\'./vendor/qrcode.js\');', ''),lanNames)+phone+'\n</script>');p=once(p,'<title>', '<link rel="icon" href="data:,"><title>');write('offline-phone.html',p)
    spec={f:{'bytes':(site/f).stat().st_size,'sha256':hashlib.sha256((site/f).read_bytes()).hexdigest()} for f in PUBLIC};m=json.dumps(spec,separators=(',',':'));write('offline-spec.json',m+'\n');helper=once((HERE/'tools/play-offline.py').read_text(),repr('__INLINE_PAD_PAGE__'),repr((WEB/'lan-pad.html').read_text()));write('play-offline.py',helper);js=(WEB/'player.js').read_text().replace('__HELPER__', json.dumps(helper).replace('<','\\u003c'));assert '</script' not in js.lower();tpl=(WEB/'player-template.html').read_text();write('offline-player-v5-keys.html',once(once(tpl,'__PUBLIC_SPEC__',m),'__READER_JS__',js));
    for f in ('offline-export.mjs','offline-check.mjs','offline-validate.mjs'):shutil.copyfile(WEB/f,site/f)
    # Old personal files point at a reader with immutable pins. Serve the exact
    # previous one as well as the reader for new exports, including in the Linux kit.
    legacy=(HERE/'tools/pages/legacy-reader-v5.html').read_bytes()
    if hashlib.sha256(legacy).hexdigest()!='a71a636ef4af5e48be240f68cd73801deb2ba641b80bb5ab54a8d302d0ca84b3':
        raise ValueError('Original web.5 reader checksum changed')
    (site/'offline-player-v5.html').write_bytes(legacy)
    html=read('index.html');html=once(html,BUTTON,BUTTON[:-6]+'<a href="./play-offline.py" download="play-offline.py" class="sub">Save Linux launcher (.py)</a></div>');write('index.html',html)
    print('Public offline export ready:',site)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('site',type=Path);add(p.parse_args().site.resolve())
