import { inflateZstd } from './assets/vendor/fzstd.js';

// All decoders restore the same known-size buffer, then undo the reversible
// byte lanes. Keep both functions self-contained for the isolated blob worker.
async function restore(bytes,asset,inflate,native=true){
  const zstd=asset.codec==='zstd',out=new Uint8Array(asset.rawBytes);
  if(bytes.length!==asset.bytes)throw Error('模型包长度异常');
  if(zstd){
    const header=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
    // Our writer uses one ordinary frame, a 4-byte content size, no external
    // dictionary, and a maximum 16 MiB history window, including on phones.
    if(bytes.length<10||header.getUint32(0,true)!==0xfd2fb528||header.getUint8(4)!==128||
       header.getUint8(5)>112||header.getUint32(6,true)!==asset.rawBytes)throw Error('模型包头异常');
  }
  let decoder=null,pos=0;
  if(native||!zstd){
    try{decoder=new DecompressionStream(zstd?'zstd':'gzip')}
    catch(err){if(!zstd)throw err}
  }
  if(decoder){
    const rd=new Response(bytes).body.pipeThrough(decoder).getReader();
    while(true){
      const {done,value}=await rd.read();if(done)break;
      if(pos+value.length>out.byteLength)throw Error('模型解压长度异常');
      out.set(value,pos);pos+=value.length
    }
  }else{
    if(inflate(bytes,out)!==out)throw Error('模型解压异常');
    pos=out.byteLength
  }
  const glb=new DataView(out.buffer);
  if(pos!==asset.rawBytes||glb.getUint32(0,true)!==0x46546c67||glb.getUint32(8,true)!==asset.rawBytes)throw Error('模型未能完整解压');
  const lanes=[Uint8Array,Uint8Array,Uint16Array,null,Uint32Array];
  let tmp=new ArrayBuffer(0);
  for(const [start,count,width,cols,lag,lane] of asset.ranges){
    const stride=cols*width/lane,n=stride*count;
    if(stride>1){
      if(tmp.byteLength<n*lane)tmp=new ArrayBuffer(n*lane);
      const dst=new lanes[lane](out.buffer,start,n),src=new lanes[lane](tmp,0,n);
      src.set(dst);
      for(let j=0;j<stride;j++){
        for(let a=j*count,i=j;i<n;i+=stride)dst[i]=src[a++]
      }
    }
    if(lag){
      const dst=new lanes[width](out.buffer,start,count*cols),delta=Math.abs(lag)*cols;
      if(lag<0){
        // Invert the folded signed delta in the original fixed-width word.
        // The first row stays absolute. This runs in the existing model worker.
        for(let i=delta;i<dst.length;i++){
          const v=dst[i];dst[i]=dst[i-delta]+((v>>>1)^-(v&1));
        }
      }else{
        for(let i=delta;i<dst.length;i++)dst[i]+=dst[i-delta]
      }
    }
  }
  return out.buffer
}

export function unpack(bytes,asset,native=true){
  return restore(bytes,asset,inflateZstd,native)
}

export async function decodeCampus(bytes,asset,signal){
  if(signal.aborted)throw new DOMException('已切换校区','AbortError');
  const mainDecode=()=>{performance.mark('campus-main-decode');return unpack(bytes,asset)};
  if(!globalThis.Worker)return mainDecode();
  let worker,url;
  try{
    url=URL.createObjectURL(new Blob(['const inflate=',inflateZstd.toString(),';const restore=',restore.toString(),
      ';onmessage=async e=>{try{const b=await restore(...e.data,inflate);postMessage(b,[b])}catch(err){postMessage(String(err.message))}}'],{type:'text/javascript'}));
    worker=new Worker(url)
  }catch{
    if(url)URL.revokeObjectURL(url);
    return mainDecode()
  }
  let abort;
  try{
    return await new Promise((resolve,reject)=>{
      abort=()=>reject(new DOMException('已切换校区','AbortError'));
      signal.addEventListener('abort',abort,{once:true});
      worker.onmessage=e=>{
        if(e.data instanceof ArrayBuffer){performance.mark('campus-worker-decode');resolve(e.data)}
        else reject(Error(e.data))
      };
      worker.onerror=e=>{e.preventDefault();reject(Error('解压线程未能启动'))};
      // Keep a small compressed copy in case this browser disallows blob workers.
      worker.postMessage([bytes,asset])
    })
  }catch(e){
    if(signal.aborted)throw e;
    return mainDecode()
  }finally{
    worker.terminate();URL.revokeObjectURL(url);signal.removeEventListener('abort',abort)
  }
}
