// PORT BY ONYX$OUL-1 — device-local only. No fetch, HTTP endpoint or upload.
const DB='personal-bombsquad:'+new URL('./',import.meta.url).pathname;
function open(){return new Promise((resolve,reject)=>{const q=indexedDB.open(DB,1);q.onupgradeneeded=()=>q.result.createObjectStore('private');q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error)})}
async function access(mode,act){const db=await open();try{return await new Promise((ok,no)=>{const t=db.transaction('private',mode),r=act(t.objectStore('private'));t.oncomplete=()=>ok(r.result);t.onabort=()=>no(t.error||Error('Local storage was not available.'));t.onerror=()=>no(t.error)})}finally{db.close()}}
export async function getPack(){try{const b=await access('readonly',s=>s.get('23099'));return b instanceof Blob?b:null}catch{return null}}
export const keepPack=b=>access('readwrite',s=>s.put(b,'23099'));
export const forgetPack=()=>access('readwrite',s=>s.delete('23099'));
