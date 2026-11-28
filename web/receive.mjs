// PORT BY ONYX$OUL-1 — browser-to-browser handoff. Accept only the exact paired opener and origin.
import {keepPack} from './browser-pack.mjs';
const x=new URLSearchParams(location.hash.slice(1)), state=x.get('state'), src=x.get('from'), label=document.querySelector('#state'), peer=window.opener;
history.replaceState(null,'',location.pathname);
let ok=false;try{const u=new URL(src);ok=u.origin===src&&(u.protocol==='https:'||u.hostname==='127.0.0.1'||u.hostname==='localhost')}catch{}
if(!ok||!peer||!/^[-_a-zA-Z0-9]{32,90}$/.test(state||'')){label.textContent='Start from your own private launch button, not a copied handoff address.';}else{
 const timeout=setTimeout(()=>{label.textContent='Your launch tab did not respond. Return to it and press Open game again.'},45000);
 const receive=async e=>{if(e.origin!==src||e.source!==peer||e.data?.state!==state||e.data?.type!=='BA-LOCAL-PACK')return;
  removeEventListener('message',receive);clearTimeout(timeout);
  try{const b=e.data.blob;if(!(b instanceof Blob)||b.size<=12||b.size>260*1024*1024)throw Error('Unexpected game-data size.');const sig=new Uint8Array(await b.slice(0,2).arrayBuffer());if(sig[0]!==31||sig[1]!==139)throw Error('Not a game-data pack.');label.textContent='Verifying and saving in this browser…';const h=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await b.arrayBuffer())),n=>n.toString(16).padStart(2,'0')).join('');if(h!==e.data.sha256)throw Error('Private transfer failed the integrity check.');await keepPack(b);peer.postMessage({type:'BA-SAVED',state},src);window.opener=null;location.replace('./');}catch(err){label.textContent=err.message||String(err)}
 };addEventListener('message',receive);peer.postMessage({type:'BA-READY',state},src);
}
