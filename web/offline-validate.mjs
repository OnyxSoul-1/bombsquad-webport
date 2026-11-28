// PORT BY ONYX$OUL-1. Hashing/decompression happens off the UI thread. The worker is discarded on reselection.
import {checkGamePack} from './offline-check.mjs';
self.onmessage=async e=>{try{const info=await checkGamePack(e.data,null,n=>postMessage({files:n}));postMessage({ok:true,records:info.records,previews:info.previews})}catch(err){postMessage({error:err?.message||'Invalid or incomplete game data.'})}};
