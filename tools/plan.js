const $=id=>document.getElementById(id),viewer=$('viewer'),canvas=$('plan-canvas'),ctx=canvas.getContext('2d');
const records=JSON.parse($('plan-data').textContent);
let data,campus,surfaces,targets,locked=null,w,h,scale=1,base=1,cx=0,cz=0,pending=false,whole=true;
function request(){if(!pending){pending=true;requestAnimationFrame(draw)}}
function fit(){
 locked=null;
 const pts=data.items.flatMap(b=>b.foot.flatMap(p=>p.shell)),X=pts.map(x=>x[0]),Z=pts.map(x=>x[1]);
 const a=Math.min(...X),b=Math.max(...X),c=Math.min(...Z),d=Math.max(...Z);
 scale=base=Math.max(.01,Math.min((w-70)/(b-a),(h-130)/(d-c)));
 cx=(a+b)/2+16/scale;cz=(c+d)/2-14/scale;whole=true;request()
}
function src(){
 const id=nav.picked?.key||'',k=id||'1';
 const address='#'+campus+(id?'/'+encodeURIComponent(id):'');
 if(location.hash!==address)history.replaceState(null,'',address);
 $('to3d').href='./?names='+encodeURIComponent(k)+'#'+campus;
 if(nav.picked?.b.td||nav.picked?.b.groundKind){
  const dest=new URL($('to3d').href);dest.search='';dest.hash=campus+'/'+encodeURIComponent(k);$('to3d').href=dest.href
 }
 $('name-detail').textContent=nav.picked?.b.td?'看十关 ↗':'看三维 ↗'
}
function ground(){
 // Shared decimetre coordinates, compiled once on switching campus.
 ctx.save();ctx.scale(.1,.1);ctx.lineJoin='round';
 for(const [kind,fill,edge] of [
   ['walk','#fffdf5','#d5d8c6'],['road','#c6cfd1','#9eafb5'],
   ['water','#83c4d5','#509aaa'],['bridge','#fffbee','#938e7b']
 ]){
   const path=surfaces[kind];if(!path)continue;
   ctx.fillStyle=fill;ctx.fill(path,'evenodd');
   if(scale>.5||kind!=='walk'){
    ctx.strokeStyle=edge;ctx.lineWidth=Math.min(4.6,(kind==='walk'?4.8:7.4)/scale);ctx.stroke(path)
   }
 }
 ctx.restore()
}
function sportContext(){
 const court=(x,z,side,len,c)=>{
  ctx.fillStyle=c;ctx.fillRect(x,z,side,len);
  ctx.strokeStyle='#f8fdf8';ctx.lineWidth=.57;ctx.strokeRect(x+1.1,z+1.1,side-2.2,len-2.2);
  ctx.beginPath();
  if(side>len){ctx.moveTo(x+side/2,z+1);ctx.lineTo(x+side/2,z+len-1)}
  else{ctx.moveTo(x+1,z+len/2);ctx.lineTo(x+side-1,z+len/2)}
  ctx.stroke()
 };
 if(campus==='shahe'){ctx.fillStyle='#d3e4c9';ctx.fillRect(227.7,47,193.4,62.7)}
 for(const [id,x,z,width,len]of data.sportsPlan){
  ctx.save();ctx.translate(x,z);
  const pitch=id==='pitch',horizontal=id==='school-volley'||(id.includes('soccer')&&campus!=='hangzhou');
  if(pitch){
   const [radius,half]=campus==='xueyuan'?[37,45]:campus==='shahe'?[36.5,42.195]:[34.5,42];
   if(campus==='shahe')ctx.rotate(.222878);
   for(const [r,color]of [[radius+9.76,campus==='xueyuan'?'#7aafcb':'#d49776'],[radius,'#b4cba0']]){
    ctx.beginPath();ctx.arc(0,-half,r,Math.PI,2*Math.PI);ctx.arc(0,half,r,0,Math.PI);ctx.closePath();ctx.fillStyle=color;ctx.fill();
   }
  }
  if(horizontal)ctx.rotate(Math.PI/2);
  const blue=campus==='xueyuan'&&id==='basket';
  const paint=id==='school-volley'?'#cf9076':id==='school-basket'?'#78ae9d':blue?'#7caecd':pitch||id.includes('soccer')?'#91b582':id.includes('volley')?'#dfce9c':id.includes('tennis')?'#8baacb':id==='west-basket'?'#889dc5':'#91bcaf';
  court(-width/2,-len/2,width,len,paint);
  if((blue||id==='school-basket')&&scale>=.85){
   ctx.fillStyle=blue?'#406e9a':'#c48266';
   for(const sign of [-1,1]){
    ctx.save();ctx.scale(1,sign);
    ctx.fillRect(-2.45,-len/2+1.1,4.9,5.25);
    ctx.strokeRect(-2.45,-len/2+1.1,4.9,5.25);
    if(scale>2.2){
     ctx.beginPath();ctx.arc(0,-len/2+6.35,1.75,0,Math.PI);
     ctx.lineWidth=.27;ctx.stroke();
     ctx.beginPath();ctx.arc(0,-len/2+2.25,Math.min(width/2-1.1,6.65),0,Math.PI);ctx.stroke()
    }
    ctx.restore()
   }
  }
  if(id==='school-volley'&&scale>=1.5){
   ctx.beginPath();for(const z of [-3,3]){ctx.moveTo(-width/2,z);ctx.lineTo(width/2,z)}ctx.stroke()
  }
  if(id.includes('basket')||pitch||id.includes('soccer')&&id!=='school-soccer'){
   ctx.beginPath();ctx.arc(0,0,pitch?8.9:width*.12,0,2*Math.PI);ctx.stroke()
  }
  ctx.restore()
 }

}
function places(b){
 const x=[],z=[];b.outlines=[];
 for(const p of b.foot){
  const line=new Path2D();
  for(const ring of [p.shell,...p.holes||[]]){
   ring.forEach(([u,v],i)=>{if(i)line.lineTo(u,v);else line.moveTo(u,v);x.push(u);z.push(v)});line.closePath()
  }
  b.outlines.push(line)
 }
 b.extent=[Math.min(...x),Math.min(...z),Math.max(...x),Math.max(...z)];
 const [l,t,r,d]=b.extent;b.size=(r-l)*(d-t)
}
function hitGround(x,y){
 if(!nav.active||nav.hit(x,y))return;
 const rect=canvas.getBoundingClientRect(),u=cx+(x-rect.x-w/2)/scale,v=cz+(y-rect.y-h/2)/scale;
 ctx.save();ctx.resetTransform();
 // An outline may be an individual wing or a shared connection. A single
 // entry per building ID loses the distinction between the two sports halls.
 let selected='';
 for(const b of targets){
  const [l,t,r,d]=b.extent;
  if(u<l||u>r||v<t||v>d)continue;
  const hits=b.outlines.flatMap((p,i)=>ctx.isPointInPath(p,u,v,'evenodd')?[b.foot[i].nameKey||b.key]:[]);
  if(!hits.length)continue;
  const blocks=[...new Set(hits.filter(k=>k&&k!==b.key))];
  selected=blocks.length===1?blocks[0]:b.key;
  if(selected)break
 }
 ctx.restore();
 if(selected)nav.jump(selected)
}
function focusPlan(n){
 whole=false;locked=n;cx=n.at[0];cz=n.at[2];
 if(n.b.td){
  const [a,b]=n.b.td.axis;
  scale=Math.max(.5,Math.min(5,(w-104)/Math.max(9,Math.abs(a[0]-b[0])),(h-192)/Math.max(9,Math.abs(a[2]-b[2]))));cx+=18/scale;cz+=8/scale
 }else if(!n.wing&&(n.short||n.group||n.b.size>6800||['sport','garden','courtyard'].includes(n.b.groundKind))){
  let [l,t,r,d]=n.b.extent;
  if(n.key!==n.id){
   const shape=n.b.foot.filter(p=>p.nameKey===n.key).flatMap(p=>p.shell);
   if(shape.length){
    const x=shape.map(q=>q[0]),z=shape.map(q=>q[1]);
    l=Math.min(...x);r=Math.max(...x);t=Math.min(...z);d=Math.max(...z)
   }
  }
  const spare=w<=650?72:110;
  const ch=Math.min(h*.45,$('name-card').getBoundingClientRect().height);
  scale=Math.min(7,Math.max(base,Math.min((w-spare)/Math.max(36,r-l+21),Math.max(88,h-ch-107)/Math.max(36,d-t+19))));
  cx=(l+r)/2+19/scale;cz=(t+d)/2+(ch*.5-30)/scale
 }else scale=Math.max(base*1.7,Math.min(6,(w-85)/(n.wing?76:126)));
 src();request()
}
function lowerGardens(){
 if(surfaces.bed){
  ctx.save();ctx.scale(.1,.1);ctx.fillStyle='#a7c79d';ctx.fill(surfaces.bed,'evenodd');ctx.restore()
 }
 if(scale<.78)return;
 for(const [id,axis,c,d,a,b,n,down] of data.flights){
  ctx.save();
  if(axis)ctx.transform(0,1,1,0,0,0);
  const length=b-a;
  ctx.translate(a,c);
  if(!down){ctx.translate(length,0);ctx.scale(-1,1)}
  const gradient=ctx.createLinearGradient(0,0,length,0);
  gradient.addColorStop(0,'#fffefa');gradient.addColorStop(1,'#9babb1');
  ctx.fillStyle=gradient;ctx.fillRect(0,0,length,d-c);
  ctx.lineWidth=.75/scale;ctx.strokeStyle='#687e85';ctx.strokeRect(0,0,length,d-c);
  const skip=Math.ceil(1.55*n/(scale*length));
  ctx.lineWidth=.56/scale;ctx.beginPath();
  for(let j=skip;j<n;j+=skip){const u=j*length/n;ctx.moveTo(u,0);ctx.lineTo(u,d-c)}
  ctx.stroke();ctx.restore()
 }
}
const nav=createNavigation({viewer,norm,redraw:request,change(on){if(on)fit();src()},
 project(labels){return labels.map(n=>({n,x:w/2+(n.at[0]-cx)*scale,y:h/2+(n.at[2]-cz)*scale}))},
 go:focusPlan,
 details(n,code){
  src();const dest=new URL($('to3d').href);
  if(code){
   dest.search='';dest.hash=campus+'/'+encodeURIComponent(n.id)+'?view='+encodeURIComponent(code)
  }
  location.href=dest.href
 }
});
$('name-detail').textContent='看三维 ↗';
function resize(){
 const r=viewer.getBoundingClientRect(),d=Math.min(2,devicePixelRatio||1);w=r.width;h=r.height;
 canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);ctx.setTransform(d,0,0,d,0,0);
 if(whole&&data)fit();else if(locked&&locked===nav.picked)focusPlan(locked);request()
}
function draw(){
 pending=false;if(!data)return;
 ctx.fillStyle='#e5f0e3';ctx.fillRect(0,0,w,h);ctx.save();ctx.translate(w/2,h/2);ctx.scale(scale,scale);ctx.translate(-cx,-cz);
 ground();sportContext();
 for(const b of data.items){
  if(b.id==='ROOF')continue;
  const selected=nav.picked?.id===b.id?nav.picked.key:'';
  const part=selected&&selected!==b.id;
  const sel=!!selected&&!part;
  const plot=b.groundKind==='garden'||['HZ-IMPRESSION','HZ-WET','HZ-RIPPLES','SH-AXIS'].includes(b.id);
  if((b.groundKind==='sport'||plot)&&!sel)continue;
  ctx.fillStyle=b.groundKind==='sport'?'#fffbe510':b.groundKind&&!sel?(b.groundKind==='courtyard'?'#e8d9b6bc':'#acd7aa66'):b.td?(sel?'#b34524':'#bd6247'):sel?'#efad79':b.id==='SH-AXIS'?'#a4d8e6':b.feature?'#9dc5a6':/公寓|住宅|宿舍/.test(b.name)?'#c9d6cd':/教学|主楼|科研|图书|实验/.test(b.name)?'#9cbbcb':'#d5cfc1';
  if(sel&&(plot||b.groundKind==='courtyard'))ctx.fillStyle=b.groundKind==='courtyard'?'#ffc56638':'#fffbdd16';
  ctx.strokeStyle=sel?'#aa390f':'#718f87';ctx.lineWidth=(sel?2:.75)/scale;
  for(const p of b.outlines){ctx.fill(p,'evenodd');ctx.stroke(p)}
  if(part){
   ctx.fillStyle='#efad79';ctx.strokeStyle='#aa390f';ctx.lineWidth=2/scale;
   b.outlines.forEach((p,i)=>{if(b.foot[i].nameKey===selected){ctx.fill(p,'evenodd');ctx.stroke(p)}})
  }
  if(b.td){
   const [a,e]=b.td.axis;
   ctx.save();ctx.translate(a[0],a[2]);ctx.rotate(Math.atan2(e[2]-a[2],e[0]-a[0]));
   const length=Math.hypot(e[0]-a[0],e[2]-a[2]);
   ctx.fillStyle='#fff2d6';ctx.strokeStyle='#fff2d6';ctx.lineWidth=.78;
   if(scale>.91){
    ctx.fillRect(0,-.28,length,.56);
    for(const p of b.td.stops){
     const at=Math.hypot(p[0]-a[0],p[2]-a[2]);ctx.fillRect(at-.47,-3.15,.94,6.3)
    }
   }
   for(const u of [6,length-7]){
    ctx.beginPath();ctx.moveTo(u-2.6,-2.25);ctx.lineTo(u+1.5,0);ctx.lineTo(u-2.6,2.25);ctx.stroke()
   }
   ctx.restore()
  }
 }
 lowerGardens();ctx.restore();nav.draw();src();
 const size=10**Math.floor(Math.log10(84/scale)),m=[5,2,1].find(k=>k*size*scale<97)*size;
 $('scale').style.width=m*scale+'px';$('scale').textContent=m+' m'
}
function setCampus(key){
 campus=Object.hasOwn(records,key)?key:'xueyuan';data=records[campus];
 surfaces=Object.fromEntries(Object.entries(data.paths).map(([k,d])=>[k,new Path2D(d)]));
 const keys=new Set(data.names.map(n=>n.key));
 for(const b of data.items){if(!b.outlines)places(b);b.key=keys.has(b.id)?b.id:''}
 targets=data.items.filter(b=>b.id!=='ROOF'&&(b.key||b.foot.some(p=>p.nameKey))).sort((a,b)=>a.size-b.size);
 nav.load(data);fit();src();
 for(const b of document.querySelectorAll('[data-campus]')){const a=b.dataset.campus===campus;b.classList.toggle('active',a);b.setAttribute('aria-pressed',String(a));b.onclick=()=>setCampus(b.dataset.campus)}
 $('north').style.transform='rotate('+data.north+'deg)';window.campusViewer={selected:campus,loaded:true};
}
function zoom(by,x=w/2,y=h/2){
 locked=null;const old=scale;scale=Math.min(Math.max(base*16,16),Math.max(base*.72,scale*by));
 cx+=(x-w/2)*(1/old-1/scale);cz+=(y-h/2)*(1/old-1/scale);whole=false;request()
}
const pts=new Map();
let press=null;
function center(){
 const [a,b]=[...pts.values()];
 return b?[(a.x+b.x)/2,(a.y+b.y)/2,Math.hypot(b.x-a.x,b.y-a.y)]:[a.x,a.y,0]
}
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pts.set(e.pointerId,{x:e.clientX,y:e.clientY});press=pts.size===1?[e.clientX,e.clientY]:null};
canvas.onpointermove=e=>{
 if(!pts.has(e.pointerId))return;
 const [x,y,r]=center();pts.set(e.pointerId,{x:e.clientX,y:e.clientY});const [X,Y,R]=center();
 if(press&&Math.hypot(X-press[0],Y-press[1])<5)return;
 press=null;locked=null;whole=false;cx-=(X-x)/scale;cz-=(Y-y)/scale;
 const rect=canvas.getBoundingClientRect();if(r>2&&R>2)zoom(R/r,X-rect.x,Y-rect.y);request()
};
canvas.onpointerup=e=>{if(press&&pts.size===1)hitGround(e.clientX,e.clientY);press=null;pts.delete(e.pointerId)};
canvas.onpointercancel=e=>{press=null;pts.delete(e.pointerId)};
canvas.onwheel=e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.002),e.offsetX,e.offsetY)};
$('zoom-in').onclick=()=>zoom(1.55);$('zoom-out').onclick=()=>zoom(1/1.55);
$('reset').onclick=()=>{nav.clear();fit()};$('names').onclick=()=>nav.set(!nav.active);
function follow(){
 const [area,...tail]=location.hash.slice(1).split('/');
 setCampus(area);if(!nav.active)nav.set(true);
 if(tail.length){let id='';try{id=decodeURIComponent(tail.join('/'))}catch{}
  if(id)nav.jump(id)
 }
}
resize();follow();addEventListener('hashchange',follow);
new ResizeObserver(resize).observe(viewer);

