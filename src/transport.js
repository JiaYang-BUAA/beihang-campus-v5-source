// This starts with the HTML so module loading never holds up the selected campus.
(function startDelivery(files) {
  'use strict';
  const namespace='buaa-v5-geometry',assets=Object.values(files).map(a=>new URL(a.path,location.href).href);
  const mark=name=>performance.mark('campus-'+name);
  const offline=location.protocol==='file:';
  const first=location.hash.slice(1).split('/')[0];
  const byId=id=>document.getElementById(id);
  const initial=Object.hasOwn(files,first)?first:'xueyuan';
  let firstLoad=null,partial=null;
  const asHex=u=>Array.from(u,v=>v.toString(16).padStart(2,'0')).join('');
  async function valid(a,buffer) {
    if(buffer.byteLength!==a.bytes)return false;
    if(!globalThis.crypto?.subtle)return true;
    return asHex(new Uint8Array(await crypto.subtle.digest('SHA-256',buffer)))===a.packedSha256;
  }
  async function localCache() {
    if(offline||!globalThis.isSecureContext)return;
    try{return await caches.open(namespace)}catch{}
  }
  async function transfer(a,signal,onProgress) {
    if(offline) {
      const text=byId(a.path).textContent;
      if(Uint8Array.fromBase64)return Uint8Array.fromBase64(text);
      const out=new Uint8Array(a.bytes);
      for(let i=0,n=0;i<text.length;i+=262144){
        const s=atob(text.slice(i,i+262144));
        for(let k=0;k<s.length;k++)out[n++]=s.charCodeAt(k)
      }
      return out
    }
    // First visit starts the request immediately. A stored hint only enables
    // a cache lookup. Neither a stale marker nor blocked storage stops loading.
    const key=namespace+':'+a.path.split('/').pop().split('.')[0];
    let likely=true;
    try{likely=localStorage.getItem(key)===a.packedSha256}catch{}
    const storage=localCache();
    if(likely){
      const cache=await storage;
      if(cache)try{
        const saved=await cache.match(a.path);
        if(saved){
          const bytes=await saved.arrayBuffer();
          if(await valid(a,bytes)){
            mark('cached');onProgress(a.bytes,true);return new Uint8Array(bytes)
          }
          await cache.delete(a.path)
        }
      }catch{}
    }
    if(signal.aborted)throw new DOMException('已切换校区','AbortError');
    // Keep at most one incomplete campus in the current tab. No partial
    // response is ever written to Cache Storage or handed to the decoder.
    const saved=partial?.sha===a.packedSha256?partial:null;
    if(saved)partial=null;
    const bytes=saved?.bytes||new Uint8Array(a.bytes);
    let loaded=saved?.n||0,last=0,attempt=0;
    function remember(){
      if(loaded>=65536&&loaded<a.bytes)partial={sha:a.packedSha256,bytes,n:loaded}
    }
    while(true){
      const ctrl=new AbortController();
      let timer,slow=false,canRetry=true,restart=false;
      const offset=loaded;
      const cancel=()=>ctrl.abort();
      const watchdog=()=>{clearTimeout(timer);timer=setTimeout(()=>{slow=true;ctrl.abort()},25000)};
      if(signal.aborted){remember();throw new DOMException('已切换校区','AbortError')}
      signal.addEventListener('abort',cancel,{once:true});
      watchdog();
      try{
        mark(offset?'resuming':'request');
        if(offset)onProgress(loaded,false,true);
        const opts={signal:ctrl.signal};
        if(offset){
          opts.headers={Range:'bytes='+offset+'-'};
          opts.cache='no-store'
        }else if(attempt)opts.cache='reload';
        const res=await fetch(a.path,opts);
        if(res.status===206){
          if(!offset||res.headers.get('Content-Range')!=='bytes '+offset+'-'+(a.bytes-1)+'/'+a.bytes){
            restart=!!offset;loaded=0;ctrl.abort();throw Error('模型续传范围不符')
          }
        }else if(res.status===200){
          // Some proxies ignore Range. Use this complete response from byte zero.
          if(offset){loaded=0;onProgress(0,false,false)}
        }else{
          if(res.status===416&&offset){loaded=0;restart=true}
          else canRetry=res.status>=500;
          throw Error('模型请求失败（'+res.status+'）')
        }
        const reader=res.body.getReader();
        while(true){
          const {done,value}=await reader.read();
          if(done)break;
          watchdog();
          if(loaded+value.length>a.bytes){loaded=0;canRetry=false;ctrl.abort();throw Error('模型大小异常')}
          bytes.set(value,loaded);loaded+=value.length;
          if(loaded===a.bytes||performance.now()-last>65){
            last=performance.now();onProgress(loaded,false,offset>0&&res.status===206)
          }
        }
        if(loaded!==a.bytes)throw Error('模型没有完整下载');
        clearTimeout(timer);
        if(!await valid(a,bytes)){
          loaded=0;canRetry=!!offset;throw Error('模型内容校验失败')
        }
        if(signal.aborted)throw new DOMException('已切换校区','AbortError');
        break;
      }catch(e){
        if(signal.aborted){remember();throw new DOMException('已切换校区','AbortError')}
        // Retry a broken stream once. An invalid range can only fall back to a full request.
        if(restart&&attempt<=1){attempt=2;continue}
        if(canRetry&&attempt===0&&(offset||loaded>=65536)){
          attempt++;
          if(loaded===a.bytes)loaded=0;
          continue
        }
        if(canRetry)remember();
        if(slow)throw Error('模型下载超时，可重试或先查平面图');
        throw e
      }finally{clearTimeout(timer);signal.removeEventListener('abort',cancel)}
    }
    // Copy while the array still belongs to the UI thread. The application
    // transfers its buffer to the decode worker immediately after read().
    const copy=new Response(bytes);
    storage.then(async cache=>{
      if(!cache)return;
      await cache.put(a.path,copy);
      try{localStorage.setItem(key,a.packedSha256)}catch{}
      return cache.keys().then(keys=>{
        for(const k of keys)if(k.url.startsWith(new URL('./assets/models/',location.href).href)&&!assets.includes(k.url))cache.delete(k).catch(()=>{})
      })
    }).catch(()=>{});
    return bytes
  }
  function begin(c){
    const a=files[c],ctrl=new AbortController();
    const job={c,ctrl,n:0,cached:false,notify:null};
    job.result=transfer(a,ctrl.signal,(n,cache,resume=false)=>{
      job.n=n;job.cached=cache;job.resume=resume;
      if(job.notify)job.notify(n,cache,resume);
      else if(firstLoad===job&&byId('progress')){
        const p=Math.round(n*90/a.bytes);
        byId('progress').value=p;byId('loading-percent').textContent=p+'%'
      }
    }).then(bytes=>({bytes}),error=>({error}));
    return job
  }
  if(!offline)firstLoad=begin(initial);
  window.campusDelivery={
    initial,
    async read(c,signal,update){
      if(firstLoad&&firstLoad.c!==c)firstLoad.ctrl.abort();
      const job=(firstLoad?.c===c)?firstLoad:begin(c);
      firstLoad=null;
      const cancel=()=>job.ctrl.abort();signal.addEventListener('abort',cancel,{once:true});
      job.notify=update;update(job.n,job.cached,job.resume);
      try{
        const {error,bytes}=await job.result;
        if(error)throw error;
        mark('bytes-ready');return bytes
      }finally{signal.removeEventListener('abort',cancel)}
    }
  };
})(__MODEL_FILES__);
