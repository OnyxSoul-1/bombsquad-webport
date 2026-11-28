// PORT BY ONYX$OUL-1
// Non-game worker: check the exact graphics/clock APIs needed before allocating the engine.
try{const gl=new OffscreenCanvas(4,4).getContext('webgl2');const ok=!!gl&&typeof requestAnimationFrame==='function';gl?.getExtension('WEBGL_lose_context')?.loseContext();self.postMessage(ok)}catch{self.postMessage(false)}
