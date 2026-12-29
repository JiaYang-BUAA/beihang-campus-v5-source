// Restore the exact binary glTF delivered to the WebGL loader. No geometry conversion.
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import {unpack} from '../src/unpack.js';

const root=fileURLToPath(new URL('../',import.meta.url));
const dir=process.argv[2] || 'snapshot';
assert(['snapshot','build'].includes(dir),'Choose snapshot or build.');
const input=path.join(root,dir),out=path.join(root,'build','glb');
const info=JSON.parse(fs.readFileSync(path.join(input,'geometry.json'),'utf8'));
const sha=b=>createHash('sha256').update(b).digest('hex');
const manifest={};
fs.mkdirSync(out,{recursive:true});
for(const key of ['xueyuan','shahe','hangzhou']){
  const m=info[key];
  const bytes=fs.readFileSync(path.join(input,'models',path.basename(m.path)));
  assert.equal(sha(bytes),m.packedSha256,key);
  const raw=Buffer.from(await unpack(bytes,m));
  assert.equal(sha(raw),m.sha256,key);
  assert.equal(raw.readUInt32LE(0),0x46546c67);
  assert.equal(raw.readUInt32LE(4),2);
  assert.equal(raw.readUInt32LE(8),raw.length);
  assert.equal(raw.readUInt32LE(16),0x4e4f534a);
  const cfg=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)).toString('utf8'));
  for(const resource of [...cfg.buffers,...(cfg.images||[])])assert(!resource.uri,'External reference');
  const glb=key+'.glb';
  fs.writeFileSync(path.join(out,glb),raw);
  manifest[glb]={bytes:raw.length,sha256:sha(raw),triangles:m.triangles,
                 requiredExtensions:cfg.extensionsRequired||[],nodes:cfg.nodes.length};
  console.log(glb,raw.length,sha(raw));
}
fs.writeFileSync(path.join(out,'models.json'),JSON.stringify(manifest,null,2)+'\n');
