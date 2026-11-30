// PORT BY ONYX$OUL-1
import {selectedPack,openGameStream,hasAttachedPack} from './local-data.mjs';
import {partyConfig,enablePads} from './setup.mjs';
import {installKeyboards} from './keyboards.mjs';
const keys=installKeyboards();
let syncLocalConfig=null;
const pads=await enablePads();
const $ = s=>document.querySelector(s);
const status = message => { $('#status').textContent = message; };
const line = value => {
  const text=String(value), el=$('#log'); el.textContent=(el.textContent+'\n'+text).trim().slice(-12000); el.scrollTop=el.scrollHeight;
  console.log('[BA] '+text);
  if (text.trim()==='Party keyboard committed') {syncLocalConfig?.();status(keys.savedMessage());}
  if (text.includes('Construct-mode asset gate opened')) status('Game data ready · opening the native title screen…');
  if(text.includes('Party title ready'))status('Ready · Press Play on the game title screen.');
  if(text.includes('Party mode selected:'))status('Local lobby · Everyone presses Jump to join, then Jump again to ready.');
  if (text.includes('Party lobby: ')) status('Lobby · '+text.split('Party lobby: ').pop()+'. Everyone joins, then everyone readies.');
  if (text.includes('Party round: ')) status('Playing · '+text.split('Party round: ').pop());
  if (text.includes('ba.lifecycle: Local round: ')) status('Playing · '+text.split('ba.lifecycle: Local round: ').pop());
  if (text.includes('Construct-mode asset bring-up failed')) status('Game data incomplete. Rebuild the .baw with the matching portable cache.');
};
async function unpack(module,stream,kind){
 const r=stream.pipeThrough(new DecompressionStream('gzip')).getReader();let buf=new Uint8Array(0),at=0,bytes=0,count=0;
 async function read(n){let res=new Uint8Array(n),dest=0;while(dest<n){if(at===buf.length){const d=await r.read();if(d.done)throw Error('Incomplete data pack');buf=d.value;at=0;}const take=Math.min(n-dest,buf.length-at);res.set(buf.subarray(at,at+take),dest);at+=take;dest+=take;}return res;}
 const dec=new TextDecoder();if(dec.decode(await read(7))!=='BAWEB1\n')throw Error('Invalid file: use pack.py to prepare your game data.');
 const dirs=new Set();while(true){const head=await read(6),v=new DataView(head.buffer);const n=v.getUint16(0,true),len=v.getUint32(2,true);if(n===0&&len===0)break;if(!n||n>640||len>80000000||count>16000||(bytes+=len)>900000000)throw Error('Data pack exceeds accepted bounds.');const path=dec.decode(await read(n));if(path.includes('..')||path.includes('\\')||path.includes('//')||!path.startsWith('/')||!(kind==='game'?/^\/(ba_data|cache)\/(manifest\.json|assets\/[0-9a-f]{2}\/[0-9a-f]{62})$/:/^\/(cache\/pyc|pylib|ba_data\/python|ba_data\/python-site-packages)\/[a-zA-Z\d_./-]+$/).test(path))throw Error('Unexpected path in pack: '+path);const dir=path.slice(0,path.lastIndexOf('/'));if(!dirs.has(dir)){module.FS.mkdirTree(dir);dirs.add(dir);}module.FS.writeFile(path,await read(len),{canOwn:true});if(++count%80===0)status((kind==='game'?'Opening your game data':'Loading Python')+' · '+Math.round(bytes/1048576)+' MB');}
 if(at<buf.length || !(await r.read()).done)throw Error('Extra content after the end of the pack.');
 line(`${kind}: ${count} files mounted`);
}
function checkRenderer(){return new Promise((resolve,reject)=>{
  const worker=new Worker('./caps.mjs',{type:'module'});const timer=setTimeout(()=>complete(false),7500);
  function complete(ok){clearTimeout(timer);worker.terminate();if(ok)resolve();else reject(Error('This browser cannot run WebGL 2 on a game worker. Try an up-to-date hardware-accelerated Chrome or Firefox browser in its own tab.'));}
  worker.onmessage=e=>complete(e.data===true);worker.onerror=()=>complete(false);
})}
$('#retry').onclick=()=>location.reload();
let busy=false;
async function start(mode){if(busy)return;let file=null,party=null; if(mode==='game'){try{party=partyConfig();file=selectedPack($('#data').files)}catch(e){$('#launcherror').textContent=e.message;status(e.message);return} if(!file&&!hasAttachedPack()){$('#picker').open=true;$('#launcherror').textContent='Attach your build-23099 .baw or all matching parts under Game data & first play. Controller devices need no game data.';status('Game data is not attached yet.');return;}}
 if(!window.crossOriginIsolated||!window.SharedArrayBuffer){status('Open in a separate browser tab using HTTPS or localhost. The server must enable cross-origin isolation for game threads.');return;}
 busy=true;document.querySelectorAll('.setup button').forEach(b=>b.disabled=true);status('Starting WebAssembly…');
 let allocated=false;try{if(mode!=='version'&&typeof DecompressionStream==='undefined')throw Error('Your browser needs gzip DecompressionStream support.');if(mode==='game')await checkRenderer();const create=(await import('./ballisticakit.mjs')).default;
 const m=await create({preRun:[mod=>{Object.assign(mod.ENV,{LANG:'en_US.UTF-8',BA_WEB_LOCAL_MODE:$('#mode').value,BA_WEB_TOUCH:navigator.maxTouchPoints>0?'1':'0',BA_AUDIO_SOURCE_COUNT:'8',BA_WINDOW_SIZE:'768x432',PYTHON_COLORS:'0',NO_COLOR:'1',BA_FORCE_TEXTURE_PROFILE:'fallback_v1',BA_LOG_LEVELS:'ba.lifecycle=INFO,ba.assetmanager=INFO,ba.graphics=INFO'});}],canvas:$('#canvas'),print:line,printErr:line,onAbort:e=>{$('#retry').hidden=false;line('Engine aborted: '+e);status('Engine stopped. See the log below.');},onExit:c=>{$('#retry').hidden=false;line('Engine exited: '+c);status(c===0?'Engine exited. Reload before starting again.':'Engine stopped (code '+c+').');}});
 allocated=true; m.FS.mkdirTree('/config');m.FS.mkdirTree('/cache');m.FS.mkdirTree('/mods');
 if(mode==='version'){m.callMain(['--version']);return;}
 const res=await fetch('runtime.baw');if(!res.ok)throw Error('Missing runtime.baw: '+res.status);await unpack(m,res.body,'runtime');
 if(mode==='python'){status('Checking the embedded interpreter…');m.callMain(['-B','-c','import sys; from importlib.util import find_spec; mods=("_babase","_bascenev1","_baclassic","_bauiv1"); assert all(find_spec(k).origin=="built-in" for k in mods); print("CPython",sys.version.split()[0],"/ registered native modules:",*mods,flush=True)']);return;}
 await unpack(m,await openGameStream(file),'game');keepLocalProgress(m);m.FS.writeFile('/config/party.json',JSON.stringify(party));pads.attach(m);status('Starting the original Ballistica app…');document.body.classList.add('launched');$('#canvas').focus();
 m.callMain(['-B','-C','/config','-a','/cache','-m','/mods']);
 }catch(e){status(e.message||String(e));line(e.stack||String(e));if(allocated){$('#retry').hidden=false}else{busy=false;document.querySelectorAll('.setup button').forEach(b=>b.disabled=false)};}}
$('#start').onclick=()=>start('game');$('#version').onclick=()=>start('version');$('#python').onclick=()=>start('python');$('#data').onchange=()=>{try{const files=$('#data').files; selectedPack(files); status(files.length>1?`${files.length} data parts selected`:files[0]?.name||'No file selected');}catch(e){status(e.message)}};
if(hasAttachedPack()){
 $('#attached').hidden=false;$('#picker').open=false;status('Your personal pack is attached. Choose a mode and launch.');
}

// Keep campaign progress under its original key. Keyboard prefs have their own
// allowlisted store; no device pack, account config or other controllers go into it.
function keepLocalProgress(mod){
  const key='ba-solo-progress:23099:1', path='/config/config.json';
  const pick=o=>Object.fromEntries(['Campaigns','Selected Coop Game'].filter(k=>o&&Object.hasOwn(o,k)).map(k=>[k,o[k]]));
  let cfg={};try{const old=localStorage.getItem(key);if(old&&old.length<300000)cfg=pick(JSON.parse(old));}catch{}
  let last=JSON.stringify(cfg);
  keys.mount(mod,cfg,$('#mode').value==='campaign');mod.FS.writeFile(path,JSON.stringify(cfg));
  // Native Save flushes the actual config before signalling us. Read it again on
  // leave/blur for the other native settings paths; never overwrite an unsaved draft.
  const save=syncLocalConfig=()=>{try{const c=JSON.parse(mod.FS.readFile(path,{encoding:'utf8'}));keys.sync(c);
    const json=JSON.stringify(pick(c));if(json.length<300000&&json!==last){localStorage.setItem(key,json);last=json;}
  }catch{ /* A native atomic rename can temporarily leave no config at this path. */ }};
  setInterval(save,1500);window.addEventListener('pagehide',save);window.addEventListener('blur',save);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)save();});
  document.querySelector('#leave').onclick=()=>{if(confirm('Return to the launcher? Your current round will end.')){save();location.reload();}};
}
$('#full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await $('#player').requestFullscreen();}catch{status('Full screen is unavailable in this browser. Rotate your device for a wider view.')}$('#canvas').focus()};
if(!window.crossOriginIsolated || typeof SharedArrayBuffer==='undefined'){
 const warning=$('#envwarn');warning.hidden=false;warning.append('Game threads are unavailable in this view. ');const link=document.createElement('a');link.href='./';link.target='_blank';link.rel='noopener';link.textContent='Open in a separate tab';warning.append(link,' using HTTPS or localhost, served with COOP/COEP headers.');
}
$('#offline').onclick=async function(){const out=$('#cachestate');this.disabled=true;try{const r=await navigator.serviceWorker.register('./sw.js',{scope:'./'});await navigator.serviceWorker.ready;const ch=new MessageChannel();const done=new Promise((ok,no)=>{const t=setTimeout(()=>no(Error('Engine was not saved.')),150000);ch.port1.onmessage=e=>{clearTimeout(t);e.data==='OK'?ok():no(Error(e.data))}});out.textContent='Saving public engine…';(r.active||(await navigator.serviceWorker.ready).active).postMessage('CACHE_PUBLIC_ENGINE',[ch.port2]);await done;out.textContent='Offline ready on this device.';}catch(e){out.textContent=e.message}finally{this.disabled=false}};
// A private first-play handoff opens the roster first, never auto-launches an old mode.
if(new URLSearchParams(location.search).has('start'))history.replaceState(null,'',location.pathname);
$('#forget').onclick=async()=>{if(confirm('Remove this website’s local game-data copy from this browser?')){await (await import('./browser-pack.mjs')).forgetPack();location.reload()}};
