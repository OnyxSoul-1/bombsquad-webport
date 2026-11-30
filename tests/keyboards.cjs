// PORT BY ONYX$OUL-1. Local-only native regression. No game media is sent to a server.
// BA_URL=http://127.0.0.1:8252/ ASSETFILE=/path/to/your.baw node tests/keyboards.cjs
// Requires playwright-core and Chromium. QA_DIR (optional) receives two local screenshots.
const {chromium}=require('playwright-core'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const url=process.env.BA_URL||'http://127.0.0.1:8252/',file=process.env.ASSETFILE;
assert.equal(new URL(url).hostname,'127.0.0.1','Run against a local built site only');assert(file,'Set ASSETFILE to your own compatible data');
const sleep=ms=>new Promise(r=>setTimeout(r,ms)),log=s=>console.log('PASS '+s),profileKey='onyx:party-keyboards:23099:1',progressKey='ba-solo-progress:23099:1';
// Observation only: do not set/wrap game inputs, change native mappings or call Save from code.
const scene=fs.readFileSync(path.join(__dirname,'observe.py'),'utf8').replace('color=[round(v,2)', 'jump=bool(node and node.jump_pressed), punch=bool(node and node.punch_pressed), pickup=bool(node and node.pickup_pressed), color=[round(v,2)');
const ui=`
import bauiv1 as bui
import onyxparty
def keyboard_qa_tick():
    win=bui.app.ui_v1.get_main_window()
    if not win:return
    ctrl=getattr(win,'controller',None)
    print('KEYWINDOW '+json.dumps([type(win).__name__,type(ctrl).__name__,bool(getattr(win,'_subcontainer',None)),getattr(win,'_unique_id',None),getattr(win,'_settings',{}),onyxparty.keyboard_problem(win._unique_id,win._settings) if hasattr(win,'_unique_id') else None,babase.apptime()]),flush=True)
with babase.ContextRef.empty(): babase.app._keyboard_qa_ui=babase.AppTimer(.20,keyboard_qa_tick,repeat=True)
`;
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/chromium-headless-shell',args:['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--disable-background-timer-throttling','--disable-renderer-backgrounding','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required','--js-flags=--liftoff-only --no-wasm-tier-up']});
try{const c=await b.newContext({viewport:{width:960,height:640},serviceWorkers:'block'});let state={},win=[],latestError='',unexpected=[],started=0,loaded=0;
  await c.route('**/launcher.mjs',async r=>{const resp=await r.fetch(),code=await resp.text(),mark="m.callMain(['-B','-C','/config','-a','/cache','-m','/mods'])";assert(code.includes(mark));return r.fulfill({response:resp,body:code.replace(mark,mark.slice(0,-2)+",'-e',"+JSON.stringify(scene+'\n'+ui)+"])" )});});
  const p=await c.newPage();p.setDefaultTimeout(15000);const cdp=await c.newCDPSession(p);
  const shot=async name=>{if(process.env.QA_DIR){const bytes=(await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:84,fromSurface:true})).data;fs.writeFileSync(path.join(process.env.QA_DIR,name+'.jpg'),Buffer.from(bytes,'base64'));}};
  c.on('request',r=>{if(/^https?:/.test(r.url())&&(!r.url().startsWith(url)||!['HEAD','GET'].includes(r.method())))unexpected.push(r.method()+' '+new URL(r.url()).pathname);});
  p.on('dialog',d=>d.accept());p.on('pageerror',e=>{latestError=e.message;console.error(e)});p.on('console',m=>{const t=m.text();if(process.env.QA_DIR&&!t.includes('PARTYQA {')&&!t.includes('KEYWINDOW ['))fs.appendFileSync(path.join(process.env.QA_DIR,'engine.log'),t+'\n');if(t.includes('PARTYQA {'))state=JSON.parse(t.slice(t.indexOf('PARTYQA {')+8));else if(t.includes('KEYWINDOW ['))win=JSON.parse(t.slice(t.indexOf('KEYWINDOW [')+10));else if(t.includes('Party title ready'))loaded++;else if(/Traceback \(most recent call last\)|Engine aborted:|Fatal Error:/.test(t))latestError=t;});
  const wait=async(label,fn,ms=25000)=>{const end=Date.now()+ms;while(!fn()){if(latestError||Date.now()>end){await shot('failure');throw Error(`${label}: ${latestError}; window=${JSON.stringify(win)}; scene=${JSON.stringify(state)}`);}await sleep(75);}};
  const settings=async name=>{await wait(name,()=>win[1]===name&&win[2]);await sleep(420);};
  const prefs=()=>p.evaluate(k=>JSON.parse(localStorage.getItem(k)),profileKey);
  const domReady=()=>p.waitForFunction(()=>typeof document.querySelector('#keysOpen')?.onclick==='function'&&document.querySelector('#limit').options.length===8);
  const click=async(x,y)=>{const r=await p.locator('#canvas').boundingBox();await p.mouse.move(r.x+r.width*x,r.y+r.height*y,{steps:3});await sleep(100);await p.mouse.down();await sleep(110);await p.mouse.up();};
  const key=async k=>{await p.keyboard.down(k);await sleep(140);await p.keyboard.up(k);};
  const bind=(n,k)=>p.locator(`[data-seat="${n}"][data-binding="${k}"]`);
  const launch=async()=>{state={};win=[];loaded=0;await p.locator('#data').setInputFiles(file);await p.click('#start');started++;await wait('native title '+started,()=>loaded&&state.a==='MainMenuActivity',90000);await sleep(750);};
  await p.goto(url);await domReady();assert.equal(await p.textContent('#jump1'),'K');assert.equal(await p.textContent('#jump2'),'2');
  const legacy={Campaigns:{Easy:{Selection:'Onslaught Training'}},'Selected Coop Game':'Easy:Onslaught Training'};await p.evaluate(([k,v])=>localStorage.setItem(k,JSON.stringify(v)),[progressKey,legacy]);
  await p.click('#keysOpen');await p.click('#keysCompact');await bind(1,'buttonRight').click();await key('KeyN');assert.match(await p.textContent('#keysMsg'),/Player 2/);await key('F2');assert.match(await p.textContent('#keysMsg'),/reserved/);await key('KeyE');await bind(2,'buttonLeft').click();await key('KeyH');await p.click('#keysSave');await p.reload();await domReady();assert.equal(await p.textContent('#jump1'),'F');assert.equal(await p.textContent('#jump2'),'N');
  await p.click('#keysOpen');await p.click('#keysClassic');await p.click('#keysCancel');assert.equal((await prefs()).players['#2'].buttonLeft,104);log('compact preset and both seat edits survived reload; duplicate/reserved keys and Cancel did not overwrite the layout.');
  await p.selectOption('#limit','2');await launch();await click(.102,.963);await settings('AllSettingsController');await click(.34,.51);await settings('ControlsSettingsController');await click(.50,.472);await wait('native P1 config',()=>win[3]==='#1');assert.equal(win[4].buttonRight,101);await sleep(500);
  // Verify the switch is really persisted, not unconditionally forced on next game.
  await click(.45,.66);await p.waitForFunction(k=>JSON.parse(localStorage.getItem(k)).enabled===false,profileKey);await click(.45,.66);await p.waitForFunction(k=>JSON.parse(localStorage.getItem(k)).enabled===true,profileKey);
  await click(.601,.562);await sleep(350);await key('KeyN');await wait('native P1 captured colliding P2 key',()=>win[4]?.buttonJump===110);await sleep(550);await click(.628,.356);await sleep(500);assert.equal(win[3],'#1');assert.equal((await prefs()).players['#1'].buttonJump,102);
  await click(.601,.562);await sleep(350);await key('KeyZ');await wait('native P1 captured Z',()=>win[4]?.buttonJump===122);await sleep(550);await click(.628,.356);await settings('ControlsSettingsController');assert.equal((await prefs()).players['#1'].buttonJump,122);
  await click(.50,.537);await wait('native P2 config',()=>win[3]==='#2');assert.equal(win[4].buttonLeft,104);await sleep(480);await click(.601,.628);await sleep(350);await key('KeyX');await wait('native P2 captured X',()=>win[4]?.buttonJump===120);assert.equal(win[5],null);const t=win[6];await wait('key capture dismissal',()=>win[6]>t+1.3);await click(.628,.328);
  await wait('P2 Settings Save returned to Controllers',()=>win[1]==='ControlsSettingsController');assert.equal((await prefs()).players['#2'].buttonJump,120);await p.reload();await domReady();assert.equal(await p.textContent('#jump1'),'Z');assert.equal(await p.textContent('#jump2'),'X');assert.deepEqual(await p.evaluate(k=>JSON.parse(localStorage.getItem(k)),progressKey),legacy);log('actual Settings → Controllers → Keyboard / Keyboard P2 Save, checkbox and collision feedback; immediate page reload kept Z/X and existing campaign progress.');
  await p.click('#keysOpen');await shot('saved-keyboard-layout');await p.click('#keysCancel');await launch();await click(.50,.70);await wait('real two-seat lobby',()=>state.a==='MultiTeamJoinActivity'&&state.cap===2);await sleep(650);
  await key('KeyF');await key('KeyN');await sleep(450);assert.equal(state.roster,0,'old jump keys must not join players');await key('KeyZ');await wait('P1 native join',()=>state.roster===1);await key('KeyX');await wait('P2 native join',()=>state.roster===2);await sleep(400);await key('KeyZ');await key('KeyX');
  const active=()=>state.game==='Beacon Dash'&&state.map==='The Pad'&&state.players?.length===2&&state.players.every(p=>p.actor==='PlayerSpaz');await wait('two real actors',()=>active()&&state.time>.9,40000);const pair=()=>['Keyboard #1','Keyboard #2'].map(k=>state.players?.find(x=>x.device===k));const both=(fn)=>active()&&pair().every(Boolean)&&fn(...pair());
  const keys=async (method,...names)=>{for(const n of names)await p.keyboard[method](n);};
  await keys('down','KeyE','KeyH');await wait('both move independently',()=>both((a,b)=>a.lr>.9&&b.lr<-.9),6000);await keys('up','KeyE','KeyH');await wait('release is neutral',()=>both((a,b)=>!a.lr&&!b.lr));
  await keys('down','KeyZ','KeyX');await wait('both native jumps',()=>both((a,b)=>a.jump&&b.jump),5000);await keys('up','KeyZ','KeyX');
  await keys('down','KeyG','KeyU');await wait('P1 punches while P2 picks up',()=>both((a,b)=>a.punch&&!a.pickup&&b.pickup&&!b.punch),5000);await keys('up','KeyG','KeyU');
  await keys('down','KeyT','KeyO');await wait('both native bombs',()=>both((a,b)=>a.bomb&&b.bomb),5000);await shot('two-keyboard-round');await keys('up','KeyT','KeyO');await p.click('#keysInGame');assert.match(await p.textContent('#keysRows'),/Jump \/ join \/ readyZX/);await p.click('#keysCancel');assert(await p.locator('#canvas').evaluate(n=>n===document.activeElement));
  assert.equal(latestError,'');assert.deepEqual(unexpected,[]);log('old jump keys no longer join. Z and X joined and readied two distinct native keyboards on The Pad; opposite movement, neutral releases, jumps, punch/pickup, two held bombs and live key card verified.');
} finally {await b.close();}})().catch(e=>{console.error(e.stack);process.exitCode=1;});
