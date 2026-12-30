// Optional. Compare two trusted local, inspect-enabled offline editions.
// The previous edition is a user-supplied path. No web requests or uploads.
import fs from 'node:fs';
import {createRequire} from 'node:module';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';

const root=fileURLToPath(new URL('../',import.meta.url));
const file=p=>path.join(root,p);
const text=p=>fs.readFileSync(file(p),'utf8').replace(/^\uFEFF/,'');
const read=p=>JSON.parse(text(p));
const sha=b=>createHash('sha256').update(b).digest('hex');
const from=process.argv[2];
if (!from||!fs.existsSync(from)||path.extname(from).toLowerCase()!=='.html') {
  throw new Error('Run after the full build. Pass the previous offline .html file as the only argument.');
}
const base=path.resolve(from),current=file('北航三校区导览-V5楼名导航版.html');
const previousSha=sha(fs.readFileSync(base)),currentSha=sha(fs.readFileSync(current));
assert.notEqual(previousSha,currentSha,'The two HTML files must be different.');
const {chromium}=createRequire(import.meta.url)('playwright');
const plan={
  xueyuan:['sightportico-front','sightbridge-lake','sightlife8-facade','sightcafe-main','sightislet-reed','sightweishi-steps','sightdepot-front','sighthill-two','sightoffice-return','sightlife8-porch','sighttea-fork','sightspring-falls','sightshore-curve','sightlife-bands','sightlife2-porch','sightlife3-east','sightlife4-shades','sightislet-pair','sightbridge-baluster'],
  shahe:['sightsh-glass','sightsh4-one','sightsh4-wings','sightsh6-walk','sightsh8-corner','sightsh-tail','sightsh2-lane','sightsh3-glass','sightsh5-star','sightsh5-label','sightsh7-nine'],
  hangzhou:['sighthz2-garden','sighthz3-entry','sighthz-deck','sighthz7-seats','sighthz4-start','sighthz5-corner','sighthz6-bend','sighthz-front','sighthz3-pairs','sighthz4-rows']
};
const pref=/^refine-obs-sight[a-z0-9]+-/;
const sources=new Map();
for(const input of fs.readdirSync(file('evidence')).filter(p=>/^sight-.*\.json$/.test(p)).sort()){
  const content=read('evidence/'+input);
  for(const row of content.comparisons){
    assert(pref.test(row.code)&&!sources.has(row.code),input+' '+row.code);
    for(const k of ['sourceTitle','url','compare','direction','limits'])assert(row[k]?.trim(),input+' '+row.code+' '+k);
    for(const u of [row.url,row.sourcePage].filter(Boolean)){
      const url=new URL(u);
      assert.equal(url.protocol,'https:');
      assert(!url.username&&!url.password);
    }
    sources.set(row.code,row);
  }
}
const cam=read('src/assets/campuses.json').campuses;
const report={previousSha,currentSha,width:1440,height:900,campuses:{}};
const browser=await chromium.launch({channel:'chrome',headless:true,args:[
  '--disable-sync','--disable-background-networking','--mute-audio','--no-first-run',
  '--num-raster-threads=1','--enable-unsafe-swiftshader'
]});
const ctx={viewport:{width:report.width,height:report.height},offline:true,reducedMotion:'reduce'};
async function render(f,campus,entries) {
  const p=await browser.newPage(ctx),errors=[];
  p.setDefaultTimeout(225000);
  p.on('pageerror',e=>errors.push(e.message));
  p.on('request',r=>{if(/^https?:/i.test(r.url()))errors.push(r.url())});
  const out=[];
  try {
    await p.goto(pathToFileURL(f).href+'?inspect=1#'+campus,{waitUntil:'domcontentloaded'});
    await p.waitForFunction(c=>window.campusViewer?.loaded&&window.campusViewer.selected===c&&window.poseReady?.(),campus);
    await p.addStyleTag({content:'html,body,.app,#viewer,#canvas-host{position:absolute!important;inset:0!important;width:100vw!important;height:100vh!important;padding:0!important;margin:0!important;max-height:none!important;overflow:hidden!important}.app>*:not(#viewer),#viewer>*:not(#canvas-host){display:none!important}'});
    await p.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))));
    for (const v of entries) {
      const frame=await p.evaluate(({campus,v})=>{
        if(campus==='shahe')window.inspectSeason(!!v.dry,!!v.spray);
        window.inspectPose(v.target,v.eye,v.fov||43);
        const gl=document.querySelector('#canvas-host canvas'),copy=document.createElement('canvas');
        copy.width=gl.width;copy.height=gl.height;
        copy.getContext('2d').drawImage(gl,0,0);
        const mini=document.createElement('canvas');mini.width=248;mini.height=155;
        const small=mini.getContext('2d');small.imageSmoothingQuality='high';small.drawImage(gl,0,0,248,155);
        return {actual:window.getPose(),width:gl.width,height:gl.height,src:copy.toDataURL('image/webp',.87),thumb:mini.toDataURL('image/webp',.78)};
      },{campus,v});
      assert.equal(frame.width,report.width);
      assert.equal(frame.height,report.height);
      assert.match(frame.src,/^data:image\/webp;base64,/);
      assert(frame.src.length>1200);
      out.push(frame);
    }
    assert.deepEqual(errors,[]);
  } finally {await p.close()}
  return out;
}
const data={};
try {
  for(const [campus,first] of Object.entries(plan)) {
    const order=new Map(first.map((code,i)=>['refine-obs-'+code,i]));
    const entries=read('evidence/site-built-'+campus+'.json').entries.filter(e=>pref.test(e.code));
    const linked=cam[campus].items.flatMap(b=>(b.near||[]).map(v=>v[3]?.code)).filter(c=>pref.test(c));
    assert.deepEqual(linked.sort(),entries.map(v=>v.code).sort());
    entries.sort((a,b)=>(order.get(a.code)??1000)-(order.get(b.code)??1000));
    assert.equal(new Set(entries.map(e=>e.code)).size,entries.length);
    assert(Array.from(order.keys()).every(code=>entries.some(v=>v.code===code)));
    const before=await render(base,campus,entries),after=await render(current,campus,entries);
    const audit=report.campuses[campus]=[];
    data[campus]=entries.map((v,i)=>{
      const a=before[i],b=after[i];
      const diff=Math.max(...a.actual.flat().map((x,j)=>Math.abs(x-b.actual.flat()[j])));
      assert(diff<1e-6,v.code);
      assert.notEqual(a.src,b.src,v.code);
      assert.match(v.url,/^https:\/\//);
      const building=cam[campus].items.find(e=>e.id===v.id);
      assert(building?.near?.some(([title,,,extra])=>extra?.code===v.code&&title===v.title),v.code);
      audit.push({id:v.id,code:v.code,fov:v.fov||43,pose:a.actual,maxDelta:diff,
                  before:sha(a.src),after:sha(b.src)});
      const name=({L108:'如心楼',L208:'校区服务中心'})[v.id]||building.name.split('（')[0].split(' · ')[0];
      const {id,code,title,description}=v;
      const ref=sources.get(code);
      assert(ref,code);
      if(ref.title)assert.equal(title,ref.title,code);
      const {url,sourceTitle,sourcePage,compare,direction,limits,menu}=ref;
      const search=[building.name,...(building.aliases||[]).filter(a=>a.length<=15&&!building.near.some(n=>n[0]===a))].join(' ');
      return {campus,id,code,name,title,description,search,url,sourceTitle,sourcePage,compare,direction,limits,menu,
              thumb:b.thumb,before:a.src,after:b.src};
    });
    console.log(campus,entries.length,'aligned pairs');
  }
} finally {await browser.close()}
assert.equal(Object.values(data).flat().length,sources.size);
const page=text('tools/comparison.html')
  .replace('/*__REVIEW_CSS__*/',()=>text('tools/comparison.css'))
  .replace('__REVIEW_JS__',()=>text('tools/comparison.js'))
  .replace('__ICON__',fs.readFileSync(file('src/assets/favicon.svg')).toString('base64'))
  .replace('__TWIN_DATA__',()=>JSON.stringify(data).replace(/</g,'\\u003c'));
const dest=file('北航三校区导览-V5外景前后对照.html');
fs.writeFileSync(dest,page);
fs.mkdirSync(file('qa'),{recursive:true});
fs.writeFileSync(file('qa/compare-poses.json'),JSON.stringify({...report,pageSha:sha(page)},null,2)+'\n');
console.log(dest,Buffer.byteLength(page));
