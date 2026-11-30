// PORT BY ONYX$OUL-1. Pure policy checks; no game data or browser required.
import assert from 'node:assert/strict';
import {preset,bindingProblem,keyFromEvent,installKeyboards} from '../web/keyboards.mjs';
for(const name of ['classic','compact'])assert.equal(bindingProblem(preset(name)),'');
const event=(code,key,extra={})=>keyFromEvent({code,key,...extra});
assert.equal(event('Digit2','2'),50);assert.equal(event('Numpad2','2',{location:3}),1073741914);
assert.equal(event('ArrowLeft','ArrowLeft'),1073741904);assert.equal(event('Space',' '),32);
assert.equal(event('KeyQ','q'),113);assert.equal(event('KeyQ','a'),97);
for(const k of ['F5','Escape','Tab','Enter','Control','Meta','Dead','`','İ'])assert.equal(event(k,k),null);
for(const extra of [{ctrlKey:true},{metaKey:true},{altKey:true},{shiftKey:true},{repeat:true},{isComposing:true}])assert.equal(event('KeyQ','q',extra),null);
const p=preset('compact');p.players['#1'].buttonJump=p.players['#2'].buttonJump;assert.match(bindingProblem(p),/Player 1.*Player 2/);
p.players['#1'].buttonJump=1073741914;assert.match(bindingProblem(p),/supported/);
assert.equal(preset().players['#1'].buttonJump,107);assert.equal(preset().players['#2'].buttonJump,50);
assert.equal(preset('compact').players['#1'].buttonJump,102);assert.equal(preset('compact').players['#2'].buttonJump,110);
console.log('PASS: shared-keyboard presets, native symbols, reserved keys and cross-seat collisions.');

// Exercise the mount/readback contract independently of timing in the UI. The
// stand-ins below have no player data, no native implementation and no network.
const key='onyx:party-keyboards:23099:1',db=new Map(),nodes=new Map();
Object.defineProperty(globalThis,'localStorage',{configurable:true,value:{getItem:k=>db.get(k)??null,setItem:(k,v)=>db.set(k,v)}});
globalThis.window={addEventListener(){}};
globalThis.document={querySelector(s){if(!nodes.has(s))nodes.set(s,{value:'ffa',addEventListener(){}});return nodes.get(s);}};
let policy;const mod={FS:{writeFile(p,s){assert.equal(p,'/config/keyboard-policy.json');policy=JSON.parse(s);}}};
const stored=preset('compact');stored.players['#2'].buttonJump=120;stored.enabled=false;db.set(key,JSON.stringify(stored));
let cfg={},host=installKeyboards();host.mount(mod,cfg,false);assert.equal(cfg['Keyboard P2 Enabled'],false);assert.deepEqual(cfg.Controllers.Keyboard,stored.players);assert.deepEqual(policy.defaults,preset().players);
cfg['Keyboard P2 Enabled']=true;cfg.Controllers.Keyboard['#1'].buttonJump=122;cfg.Controllers.Other={ignored:123};host.sync(cfg);const beforeSolo=db.get(key);assert.equal(JSON.parse(beforeSolo).enabled,true);assert(!beforeSolo.includes('ignored'));
cfg={};host=installKeyboards();host.mount(mod,cfg,true);assert.equal(cfg['Keyboard P2 Enabled'],false);host.sync(cfg);assert.equal(db.get(key),beforeSolo);
cfg={};host=installKeyboards();host.mount(mod,cfg,false);assert.equal(cfg['Keyboard P2 Enabled'],true);assert.equal(cfg.Controllers.Keyboard['#1'].buttonJump,122);assert.equal(cfg.Controllers.Keyboard['#2'].buttonJump,120);
console.log('PASS: a disabled second keyboard stays disabled on boot; solo does not overwrite either map or the party preference.');
