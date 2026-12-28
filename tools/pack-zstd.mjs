// A checked, reversible final step after pack_geometry.py. Either representation
// is accepted by the page while building, but only one model per campus ships.
import fs from 'node:fs';
import path from 'node:path';
import {createHash}from 'node:crypto';
import assert from 'node:assert/strict';
import {gunzipSync,zstdCompressSync,zstdDecompressSync,constants as K}from 'node:zlib';
import {unpack}from '../src/unpack.js';
const [cache]=process.argv.slice(2);
const read=n=>JSON.parse(fs.readFileSync(n,'utf8'));
const atomic=(file,b)=>{const tmp=file+'.zstd.tmp';fs.writeFileSync(tmp,b);fs.renameSync(tmp,file)};
const sha=b=>createHash('sha256').update(b).digest('hex');
const where='build/geometry.json',report='qa/pack.json';
const original=read(where),meta=read(where),qa=read(report),origQA=read(report);
const folder='build/models/';
const level=22,windowLog=24;
if(cache)fs.mkdirSync(cache,{recursive:true});
async function compress(id){
 const a=meta[id],row=qa[id],before=fs.readFileSync(folder+path.basename(a.path));
 assert.equal(sha(before),a.packedSha256);assert.equal(before.length,a.bytes);assert.equal(row.after,a.bytes);
 if(a.codec==='zstd'&&row.zstd?.level===level&&row.zstd?.windowLog===windowLog){
  assert.equal(sha(new Uint8Array(await unpack(before,a,false))),a.sha256);
  console.log('verified existing',id,a.bytes);return
 }
 assert.equal(a.codec,'gzip');
 const payload=gunzipSync(before),digest=sha(payload),start=Date.now();
 const memo=cache&&path.join(cache,'models-'+digest.slice(0,18)+'-'+level+'-'+windowLog+'.zst');
 assert.equal(payload.length,a.rawBytes);
 const data=memo&&fs.existsSync(memo)?fs.readFileSync(memo):zstdCompressSync(payload,{params:{
  [K.ZSTD_c_compressionLevel]:level,[K.ZSTD_c_windowLog]:windowLog,[K.ZSTD_c_contentSizeFlag]:1}});
 assert(data.length<before.length);
 assert(payload.equals(zstdDecompressSync(data)));
 const h=sha(data),file=id+'.'+h.slice(0,14)+'.bin';
 const cfg={...a,codec:'zstd',packedSha256:h,path:'./assets/models/'+file,bytes:data.length};
 // Exercise the pure JS compatibility path even when the runtime has native Zstd.
 assert.equal(sha(new Uint8Array(await unpack(data,cfg,false))),a.sha256);
 if(memo&&!fs.existsSync(memo))atomic(memo,data);
 if(!fs.existsSync(folder+file))atomic(folder+file,data);
 assert.equal(sha(fs.readFileSync(folder+file)),h);
 meta[id]=cfg;
 row.zstd={level,windowLog,node:process.version,zstd:process.versions.zstd,transformedSha256:digest,
   gzipBytes:before.length,gzipSha256:a.packedSha256,bytes:data.length,packedSha256:h,rawSHA256:a.sha256};
 row.after=data.length;
 console.log(id,before.length,'->',data.length,Math.round((1-data.length/before.length)*1000)/10+'%',Date.now()-start+'ms')
}
for(const id of Object.keys(meta))await compress(id);
// Independent sculpture studies are opened only on request. A small history
// window produces the same 4-byte length header as the three larger files.
const art={};
for(const row of read('src/assets/campuses.json').artwork){
 const raw=Buffer.from(row.glb,'base64');assert.equal(sha(raw),row.sha256);
 const data=zstdCompressSync(raw,{params:{
  [K.ZSTD_c_compressionLevel]:19,[K.ZSTD_c_windowLog]:18,[K.ZSTD_c_contentSizeFlag]:1}});
 const h=sha(data),file=row.id.toLowerCase()+'.'+h.slice(0,14)+'.bin';
 const cfg={codec:'zstd',packedSha256:h,bytes:data.length,rawBytes:raw.length,sha256:row.sha256};
 assert.equal(sha(new Uint8Array(await unpack(data,{...cfg,ranges:[]},false))),row.sha256);
 if(!fs.existsSync(folder+file))atomic(folder+file,data);
 assert.equal(sha(fs.readFileSync(folder+file)),h);
 art[row.id]={...cfg,file};console.log('art',row.id,raw.length,data.length)
}
atomic('build/study-models.json',JSON.stringify(art));
assert.deepEqual(read(where),original);assert.deepEqual(read(report),origQA);
atomic(where,JSON.stringify(meta));atomic(report,JSON.stringify(qa,null,2));
