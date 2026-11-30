// PORT BY ONYX$OUL-1. Native SDL key *symbols*, not browser keyCode numbers.
// Both editors, the game config and the reference card use the same two maps.
const store = 'onyx:party-keyboards:23099:1';
const ids = ['#1', '#2'];
const actions = {
  buttonUp:'Move up', buttonLeft:'Move left', buttonDown:'Move down', buttonRight:'Move right',
  buttonJump:'Jump / join / ready', buttonPunch:'Punch', buttonPickUp:'Pick up', buttonBomb:'Bomb', buttonStart:'Menu',
};
const fields = id => Object.keys(actions).filter(k => k !== 'buttonStart' || id === '#2');
const scan = n => 0x40000000 + n;
const arrows = {ArrowUp:scan(82), ArrowLeft:scan(80), ArrowDown:scan(81), ArrowRight:scan(79)};
const keypad = Object.fromEntries(Array.from({length:10}, (_,i) => ['Numpad'+i, scan(i ? 88+i : 98)]));
const padValues = new Set(Object.values(keypad));
const labels = new Map();
for (const c of "abcdefghijklmnopqrstuvwxyz0123456789,./;'[]\\-=") labels.set(c.charCodeAt(0),c.toUpperCase());
labels.set(32,'Space');
for (const [code,value] of Object.entries(arrows)) labels.set(value, {ArrowUp:'↑',ArrowLeft:'←',ArrowDown:'↓',ArrowRight:'→'}[code]);
for (const [code,value] of Object.entries(keypad)) labels.set(value,'Num '+code.slice(6));
const label = n => labels.get(n) ?? 'Unknown';
const allowed = id => [...labels.keys()].filter(n => id === '#2' || !padValues.has(n));
const title = (id,k) => `Player ${id.slice(1)} · ${actions[k]}`;
export function preset(name='classic') {
  const compact = name === 'compact';
  const chars = s => Array.from(s,c=>c.charCodeAt(0));
  const rows = [chars(compact?'wasdfgrt':'wasdkjio'), compact ? chars('ijklnmuo0') : [...Object.values(arrows),...chars('21340')]];
  return {enabled:true,players:Object.fromEntries(ids.map((id,i)=>[id,Object.fromEntries(fields(id).map((k,j)=>[k,rows[i][j]]))]))};
}
export function keyFromEvent(e) {
  if (e.isComposing || e.metaKey || e.ctrlKey || e.altKey || e.shiftKey || e.repeat) return null;
  if (Object.hasOwn(keypad,e.code)) return keypad[e.code];
  if (e.location === 3 || e.code?.startsWith('Numpad')) return null;
  if (Object.hasOwn(arrows,e.key)) return arrows[e.key];
  // SDL's Emscripten adapter receives the unmodified printable symbol for this layout.
  if (e.key?.length !== 1 || e.key.charCodeAt(0)>127) return null;
  const n=e.key.toLowerCase().charCodeAt(0);
  return labels.has(n) ? n : null;
}
export function bindingProblem(profile) {
  const used = new Map();
  if (typeof profile?.enabled !== 'boolean') return 'Choose whether to enable Player 2.';
  for (const id of ids) for (const k of fields(id)) {
    const n=profile.players?.[id]?.[k];
    if (!labels.has(n) || (id === '#1' && padValues.has(n))) return `Choose a supported key for ${title(id,k)}.`;
    if (used.has(n)) return `${label(n)} is assigned to both ${used.get(n)} and ${title(id,k)}. Pick a free key.`;
    used.set(n,title(id,k));
  }
  return '';
}
function clean(p) { // Never persist other controllers, account state or unknown keys.
  if (bindingProblem(p)) throw Error('Invalid keyboard profile');
  return {enabled:p.enabled,players:Object.fromEntries(ids.map(id=>[id,Object.fromEntries(fields(id).map(k=>[k,p.players[id][k]]))]))};
}
export function installKeyboards() {
  const $=s=>document.querySelector(s), dlg=$('#keysDlg'), msg=$('#keysMsg');
  let current=preset(), draft, waiting=null, playing=false, solo=false, previous='', storageOK=true;
  function read() {
    try {const item=localStorage.getItem(store); if(item && item.length<5000) current=clean(JSON.parse(item));}
    catch { /* Keep the last good in-memory layout. */ }
  }
  function write(next) {
    current=clean(next);
    try {localStorage.setItem(store,JSON.stringify(current));storageOK=true;} catch {storageOK=false;}
    summary();
  }
  const soloNow=()=>playing ? solo : $('#mode').value==='campaign';
  const cell=(tag,text)=>{const el=document.createElement(tag);el.textContent=text;return el};
  function summary() {
    for (const id of ids) {
      const p=current.players[id], n=id.slice(1), el=$('#keysHow'+n);
      const row=Object.entries(actions).filter(([k])=>k!=='buttonStart').map(([k,v])=>`${v}: ${label(p[k])}`);
      el.textContent=(id==='#2' && (soloNow() || !current.enabled) ? 'Off for this session. ' : '')+row.join(' · ');
      const badge=$('#jump'+n);
      badge.textContent=id==='#2' && (soloNow() || !current.enabled) ? (soloNow()?'Solo':'Off') : label(p.buttonJump);
    }
    if (!storageOK) $('#keysNotice').textContent='Browser storage is blocked or full. These keys work in this tab only.';
  }
  function render() {
    const p=draft;const body=$('#keysRows');body.replaceChildren();
    // Put the key both players need to enter a match in the first visible row.
    for (const k of ['buttonJump', ...Object.keys(actions).filter(k=>k!=='buttonJump')]) {
      const action=actions[k];
      const row=document.createElement('tr'),head=cell('th',action);head.scope='row';row.append(head);
      for (const id of ids) {
        const td=document.createElement('td');row.append(td);
        if (!fields(id).includes(k)) {td.append(cell('kbd','Esc'));continue;}
        const v=p.players[id][k];
        if (playing) {td.append(cell('kbd',label(v)));continue;}
        const b=cell('button',label(v));b.type='button';b.dataset.seat=id.slice(1);b.dataset.binding=k;
        b.setAttribute('aria-label',`${title(id,k)}: ${label(v)}. Change key`);
        b.onclick=()=>{stopCapture();waiting={id,k,b};b.classList.add('listening');b.textContent='Press a key…';msg.textContent=`${title(id,k)}: press the new key. Esc cancels.`};td.append(b);
      }body.append(row);
    }
    $('#keysEnabled').checked=p.enabled;$('#keysEditOnly').hidden=playing;$('#keysSave').hidden=playing;
    $('#keysCancel').textContent=playing?'Back to game':'Cancel';$('#keysExplanation').textContent=playing?
      'These are your live bindings. To change them in the game, open Settings → Controllers → Configure Keyboard (or Keyboard P2) and press Save.':
      'Click a player’s key, then press its replacement. Esc cancels. Each key can belong to only one action.';
    $('#keysSolo').textContent=soloNow()?'Solo campaign uses Player 1 only. Your two-player layout is kept.':!p.enabled?'Player 2 is off. Its keys are kept for next time.':'';
  }
  function stopCapture() {if(waiting){const {b,id,k}=waiting;b.classList.remove('listening');b.textContent=label(draft.players[id][k]);waiting=null;}}
  function open() {if (!playing && storageOK) read();draft=clean(current);stopCapture();msg.textContent='';render();dlg.showModal();}
  function close() {stopCapture();dlg.close();}
  $('#keysOpen').onclick=open;$('#keysHowOpen').onclick=open;$('#keysInGame').onclick=open;
  dlg.addEventListener('close',()=>{stopCapture();if(playing)$('#canvas').focus();});
  dlg.addEventListener('cancel',()=>stopCapture());
  $('#keysCancel').onclick=close;
  for(const name of ['compact','classic']) $('#keys'+(name==='classic'?'Classic':'Compact')).onclick=()=>{stopCapture();draft={...preset(name),enabled:draft.enabled};render();msg.textContent=`${name==='compact'?'Small keyboard':'Classic'} layout selected. Press Save controls to keep it.`};
  $('#keysEnabled').onchange=e=>{stopCapture();draft.enabled=e.target.checked;render();};
  $('#keysSave').onclick=()=>{stopCapture();const problem=bindingProblem(draft);if(problem){msg.textContent=problem;return;}write(draft);if(storageOK)$('#keysNotice').textContent='Controls saved in this browser.';close();};
  window.addEventListener('keydown',e=>{
    if (!dlg.open) return;
    // While looking at the live reference, don't let the game consume dialog keys.
    if (!waiting){if(playing)e.stopImmediatePropagation();return;}
    if(e.key==='Tab'){stopCapture();msg.textContent='Key change cancelled.';return;}
    e.preventDefault();e.stopImmediatePropagation();if(e.repeat)return;
    if(e.key==='Escape'){stopCapture();msg.textContent='Key change cancelled.';return;}
    const {id,k,b}=waiting,n=keyFromEvent(e);
    if(n===null || !allowed(id).includes(n)){msg.textContent='That key is reserved or unsupported. Try a letter, top-row number, arrow or Space.';return;}
    for(const other of ids) for(const field of fields(other)) if((id!==other || k!==field) && draft.players[other][field]===n){msg.textContent=`${label(n)} already belongs to ${title(other,field)}. Press a free key instead.`;return;}
    draft.players[id][k]=n;stopCapture();b.setAttribute('aria-label',`${title(id,k)}: ${label(n)}. Change key`);msg.textContent=`${title(id,k)} → ${label(n)}. Press Save controls when done.`;
  },true);
  $('#mode').addEventListener('change',summary);window.addEventListener('storage',e=>{if(!playing&&!dlg.open&&e.key===store){read();summary();}});
  read();summary();
  return {
    mount(mod,cfg,campaign) {
      if(storageOK)read();playing=true;solo=campaign;
      cfg['Keyboard P2 Enabled']=!solo && current.enabled;cfg.Controllers={Keyboard:clean(current).players};
      const policy={actions,defaults:preset().players,allowed:Object.fromEntries(ids.map(id=>[id,allowed(id)]))};
      mod.FS.writeFile('/config/keyboard-policy.json',JSON.stringify(policy));previous=JSON.stringify(current);summary();
    },
    sync(cfg) {
      const p={enabled:solo?current.enabled:cfg['Keyboard P2 Enabled'],players:cfg.Controllers?.Keyboard};
      if(bindingProblem(p))return;
      const next=clean(p), serialized=JSON.stringify(next);if(serialized===previous)return;
      previous=serialized;write(next);if(dlg.open){draft=clean(current);render();}
    },
    savedMessage:()=>storageOK?'Keyboard controls saved in this browser.':'Browser storage unavailable. Keys work in this tab only.',
  };
}
