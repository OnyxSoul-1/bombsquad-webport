// PORT BY ONYX$OUL-1
// Only the tab holding an explicit personal-session capability can request a private pack.
// Normal static hosts use the local File API; the service worker never caches a pack.
import {getPack} from './browser-pack.mjs';
const savedPack=await getPack();
const params = new URLSearchParams(location.hash.slice(1));
let ticket = params.get('play') || '';
try {
  if (/^[A-Za-z0-9_-]{40,90}$/.test(ticket)) {
    sessionStorage.setItem('ba:personal:' + location.pathname,ticket);
    history.replaceState(null, '', location.pathname + location.search);
  } else { ticket = sessionStorage.getItem('ba:personal:' + location.pathname) || ''; }
} catch { /* Session storage is optional. The key stays in memory. */ }
if (!/^[A-Za-z0-9_-]{40,90}$/.test(ticket)) ticket='';
export const storedGameFile = () => savedPack;
export const hasAttachedPack = () => !!ticket || !!savedPack;
const CHUNK = 24 * 1024 * 1024;
export function selectedPack(files) {
  const selected=Array.from(files);
  if (!selected.length) return null;
  if (selected.length===1 && !/\.part\d*$/i.test(selected[0].name)) {
    if(selected[0].size<12) throw Error('This file is empty or incomplete.');
    return selected[0];
  }
  const items=selected.map(file=>{ const m=/^(.*\.baw)\.part([1-9]\d*)$/i.exec(file.name);
    if(!m) throw Error('Choose one whole .baw OR every .baw.partN, not both.');
    return {file,base:m[1],n:Number(m[2])}; }).sort((a,b)=>a.n-b.n);
  if(items.length>64) throw Error('Too many game-data parts.');
  for(let i=0;i<items.length;i++) {
    const {file,base,n}=items[i];
    if(base!==items[0].base||n!==i+1) throw Error('Missing, duplicate or mixed parts. Select all numbered parts of the same .baw at once.');
    if(file.size<=0 || file.size>CHUNK || (i+1<items.length && file.size!==CHUNK)) throw Error('Damaged part '+n+'; expected 24 MiB slices and one final slice.');
  }
  return new Blob(items.map(x=>x.file), {type:'application/octet-stream'});
}
export async function openGameStream(file,signal) {
  if(file) return file.stream();
  if(savedPack)return savedPack.stream();
  if(!ticket) throw Error('Select your .baw or all of its numbered parts.');
  const res=await fetch('./_personal/game',{signal,headers:{'X-Local-Play':ticket},cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',redirect:'error'});
  if(!res.ok)throw Error('The attached personal session is unavailable. Start the local launcher again or select your own .baw.');
  return res.body;
}
