// PORT BY ONYX$OUL-1 — GitHub Pages cannot set custom response headers natively.
async function boot(){
 const notice=document.querySelector('#status'),key='ba-isolation:'+new URL('./',location).pathname;
 if(!crossOriginIsolated&&isSecureContext&&window.top===window&&navigator.serviceWorker){
   let tried=false;try{tried=sessionStorage.getItem(key)==='1'}catch{}
   if(!tried){try{notice.textContent='Preparing browser game threads…';await navigator.serviceWorker.register('./sw.js',{scope:'./'});await navigator.serviceWorker.ready;
      if(!navigator.serviceWorker.controller)await new Promise((yes,no)=>{const timer=setTimeout(()=>no(Error('Please reload the page to enable game threads.')),9000);navigator.serviceWorker.addEventListener('controllerchange',()=>{clearTimeout(timer);yes()},{once:true})});
      sessionStorage.setItem(key,'1');location.reload();return;}catch(e){notice.textContent=e.message||String(e)}}
 }else if(crossOriginIsolated){try{sessionStorage.removeItem(key)}catch{}}
 await import('./launcher.mjs');
}boot().catch(e=>{document.querySelector('#status').textContent='Could not start: '+e.message});
