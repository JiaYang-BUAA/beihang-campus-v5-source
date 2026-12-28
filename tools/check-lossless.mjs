import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {unpack} from '../src/unpack.js';
import assert from 'node:assert/strict';
const info=JSON.parse(fs.readFileSync('build/geometry.json','utf8')),rows=[];
for(const [c,a] of Object.entries(info)){
 const t=performance.now(),b=fs.readFileSync('build/models/'+a.path.split('/').at(-1)),out=await unpack(b,a);
 const h=createHash('sha256').update(Buffer.from(out)).digest('hex');
 assert.equal(h,a.sha256,c);
 assert.equal(b.length,a.bytes);assert.equal(createHash('sha256').update(b).digest('hex'),a.packedSha256);
 if(a.codec==='zstd'){
  const fallback=await unpack(b,a,false);
  assert.equal(createHash('sha256').update(Buffer.from(fallback)).digest('hex'),a.sha256,c+' JS fallback');
  await assert.rejects(unpack(b.subarray(0,b.length-2),a,false),/长度异常/);
  const bad=Buffer.from(b);bad[6]^=1;
  await assert.rejects(unpack(bad,a,false),/包头异常/);
 }
 rows.push({c,codec:a.codec,verifiedFallback:a.codec==='zstd',packedSha256:a.packedSha256,sha256:h,length:out.byteLength,compressed:b.byteLength,ms:Math.round(performance.now()-t)});
 console.log(c,h,rows.at(-1).ms)
}
fs.writeFileSync('qa/lossless.json',JSON.stringify(rows,null,2))
