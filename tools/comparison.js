'use strict';
const el=id=>document.getElementById(id);
function readData(id){
 const n=el(id),v=JSON.parse(n.textContent);
 n.remove();return v;
}
const data=readData('data'),references=readData('references');
const all=Object.values(data).flat(),hasPhotos=Object.keys(references).length>0;
const names={xueyuan:'学院路',shahe:'沙河',hangzhou:'杭州'};
const tabs=Array.from(document.querySelectorAll('[data-campus]'));
const modes=Array.from(document.querySelectorAll('[data-split]'));
const last={},div=el('divider'),list=el('list'),frame=el('frame'),filter=el('query');
const pad=n=>String(n).padStart(2,'0');
const clean=text=>text.normalize('NFKC').replace(/[()\s·　-]/g,'').toLowerCase();
let current='',picked,rows=[],real=hasPhotos;
el('all').textContent=all.length;
el('local').hidden=!hasPhotos;
if(hasPhotos)document.title='北航三校区 · 本机实景对照';
const kind=v=>v.menu||/720yun[.]/.test(v.url)?'全景':/航片|俯视|卫星|Wayback|World Imagery|正射|影像图/i.test(v.sourceTitle)?'俯视图':
 /校图|地图|平面图|导览图|总平面/.test(v.sourceTitle)?'校图':'实景';
function split(value){
 div.value=value;const n=Number(div.value);
 frame.style.setProperty('--split',n+'%');
 frame.classList.toggle('start',n<=1);
 frame.classList.toggle('end',n>=99);
 div.setAttribute('aria-valuetext','上版 '+n+'%，精修 '+(100-n)+'%');
 modes.forEach(b=>b.setAttribute('aria-pressed',String(!real&&Number(b.dataset.split)===(n===0||n===100?n:42))));
 el('local').setAttribute('aria-pressed',String(real));
}
function button(v,i){
 const b=document.createElement('button'),img=document.createElement('img'),s=document.createElement('span'),sm=document.createElement('small');
 b.type='button';b.className='item';b.title=v.name+' · '+v.title;
 img.alt='';img.loading=i<12?'eager':'lazy';img.decoding='async';img.src=v.thumb;img.draggable=false;
 sm.textContent=pad(i+1)+'　'+v.name;
 s.append(sm,v.title);b.append(img,s);b.addEventListener('click',()=>show(v));return b;
}
function reveal(){
 const b=list.children[rows.indexOf(picked)];
 if(!b)return;
 const lr=list.getBoundingClientRect(),br=b.getBoundingClientRect();
 if(br.top<lr.top||br.bottom>lr.bottom)list.scrollTop+=br.top-lr.top-6;
 if(br.left<lr.left||br.right>lr.right)list.scrollLeft+=br.left-lr.left-4;
}
function updateView(){
 const v=picked,source=el('source'),ref=references[v.code],k=kind(v);
 real=real&&!!ref;
 document.body.classList.toggle('real',real);
 el('pair').hidden=!real;frame.hidden=real;
 el('local').disabled=!ref;
 el('notice').textContent=real?'本机资料核对 · 参考图与模型视角可能不同':'V5 · 同机位模型对照';
 el('after').src=v.after;el('before').src=v.before;
 el('after').alt=v.title+'，本次模型';el('before').alt=v.title+'，上版模型';
 if(real){
   const p=el('photo');el('photoType').textContent=k==='全景'?'全景截图':k==='实景'?'实景参考':k+'参考';
   el('photoMissing').hidden=true;el('zoomSource').hidden=false;
   el('currentPhoto').src=v.after;el('currentPhoto').alt=v.title+'，本次模型';
   p.alt=v.sourceTitle;p.hidden=false;
   p.onerror=()=>{p.hidden=true;el('photoMissing').hidden=false;el('zoomSource').hidden=true};
   p.src=ref;
 }
 el('note').textContent=real?v.compare:v.description;
 el('direction').textContent=v.direction;
 el('compare').textContent=v.compare;
 el('limits').textContent=v.limits;
 el('menuLabel').hidden=el('menu').hidden=!v.menu;el('menu').textContent=v.menu||'';
 source.href=v.url;source.title=v.sourceTitle;
 source.textContent='看'+(k==='实景'?(/\.(jpe?g|png|webp)(\?|$)/i.test(v.url)?'原图':'出处'):k)+' ↗';
 source.setAttribute('aria-label','查看对应来源 · '+v.sourceTitle);
 el('origin').href=v.sourcePage||v.url;el('origin').textContent=v.sourceTitle+' ↗';
 el('open').href='./北航三校区导览-V5楼名导航版.html#'+v.campus+'/'+encodeURIComponent(v.id)+'?view='+encodeURIComponent(v.code);
 const i=rows.indexOf(picked);
 el('serial').textContent=i<0?'0 / 0':pad(i+1)+' / '+pad(rows.length);
 for(const [j,item]of Array.from(list.children).entries())item.setAttribute('aria-current',String(i===j));
 el('prev').disabled=el('next').disabled=rows.length<2;
 split(div.value);reveal();
}
function rebuild(){
 const words=filter.value.trim().split(/\s+/).map(clean).filter(Boolean);
 rows=data[current].filter(v=>{
  const text=clean([v.id,v.name,v.title,v.description,v.compare,v.sourceTitle,v.search].join(' '));
  return words.every(word=>text.includes(word));
 });
 list.replaceChildren(...rows.map(button));
 list.scrollTop=0;list.scrollLeft=0;
 el('title-count').textContent=(words.length?'匹配':names[current]+' · ')+rows.length+' 组';
 el('clear').hidden=!filter.value;el('empty').hidden=!!rows.length;
 list.hidden=!rows.length;
}
function show(v,fromHash=false){
 if(!v)return;
 if(v.campus!==current||!rows.includes(v)){
   current=v.campus;filter.value='';
   tabs.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.campus===current)));
   rebuild();
 }
 picked=v;last[current]=v;
 el('subject').textContent=v.title;
 el('building').textContent=v.name;
 el('place').textContent=names[current];
 updateView();
 if(!fromHash&&location.hash.slice(1)!==v.code)history.replaceState(null,'','#'+v.code);
}
function go(d){
 if(!rows.length)return;
 const i=rows.indexOf(picked);
 show(rows[(i+d+rows.length)%rows.length]);
}
function initial(){show(all.find(v=>v.code===location.hash.slice(1))||data.xueyuan[0],true)}
function find(){
 rebuild();if(!rows.length){updateView();return}
 show(rows.includes(picked)?picked:rows[0]);
}
function reset(){filter.value='';find();filter.focus({preventScroll:true})}
filter.addEventListener('input',e=>{if(!e.isComposing)find()});
filter.addEventListener('compositionend',find);
filter.addEventListener('keydown',e=>{
 if(e.isComposing)return;
 if(e.key==='Escape')reset();
 if(e.key==='Enter'&&rows.length){filter.blur();show(rows[0])}
});
el('clear').onclick=el('clearAll').onclick=reset;
div.addEventListener('input',()=>split(div.value));
modes.forEach(b=>b.onclick=()=>{real=false;div.value=b.dataset.split;updateView()});
el('local').onclick=()=>{real=true;updateView()};
tabs.forEach(b=>b.onclick=()=>{
 const k=b.dataset.campus;
 if(k===current&&filter.value){filter.value='';rebuild()}
 show(last[k]||data[k][0]);
});
el('prev').onclick=()=>go(-1);el('next').onclick=()=>go(1);
window.addEventListener('keydown',e=>{
 if(e.target===div||e.target===filter||e.altKey||e.ctrlKey||e.metaKey||el('openView').open)return;
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();go(e.key==='ArrowRight'?1:-1)}
 if(e.key==='/'){e.preventDefault();filter.focus()}
});
window.addEventListener('hashchange',initial);
window.addEventListener('resize',()=>requestAnimationFrame(reveal));

// The two renders use one transform. A photograph has its own pan and zoom
// because it can be a different lens, a plan or an oblique panorama.
const dlg=el('openView'),surface=el('largeScene'),control=el('bigSplit');
const largeButtons=Array.from(dlg.querySelectorAll('[data-big]'));
const clamp=(v,l,h)=>Math.max(l,Math.min(v,h));
let mode='after',transforms={},points=new Map(),gesture=null;
const transform=()=>transforms[mode==='photo'?'photo':'model'];
const blank=()=>({x:0,y:0,z:1});
function apply(){
 const t=transform(),world=mode==='photo'?el('bigReal'):el('bigAfter');
 const w=surface.clientWidth,h=surface.clientHeight;
 const ratio=world.naturalWidth&&world.naturalHeight?world.naturalWidth/world.naturalHeight:1.6;
 const dx=Math.max(0,(Math.min(w,h*ratio)*t.z-w)*.5);
 const dy=Math.max(0,(Math.min(h,w/ratio)*t.z-h)*.5);
 t.x=clamp(t.x,-dx,dx);t.y=clamp(t.y,-dy,dy);
 const css='translate3d('+t.x+'px,'+t.y+'px,0) scale('+t.z+')';
 if(mode==='photo')world.style.transform=css;
 else el('bigBefore').style.transform=world.style.transform=css;
 el('scaleNum').textContent=Math.round(100*t.z)+'%';
 el('zoomIn').disabled=t.z>=6;el('zoomOut').disabled=t.z<=1;
 surface.style.cursor=t.z>1?'grab':'zoom-in';
}
function bigMode(s){
 mode=s;
 const ref=mode==='photo',u=mode==='split',b=Number(control.value);
 const n=u?b:mode==='before'?100:0;
 surface.style.setProperty('--big-split',n+'%');
 el('slideZone').hidden=!u;el('bigLine').hidden=!u||!b||b===100;
 el('mask').hidden=ref||!n;el('bigAfter').hidden=ref;el('bigReal').hidden=!ref;
 for(const x of largeButtons){
  x.hidden=x.dataset.big==='photo'&&(!references[picked.code]||!el('photoMissing').hidden);
  x.setAttribute('aria-pressed',String(x.dataset.big===s));
 }
 apply();
}
function enlarge(choice){
 const v=picked;
 transforms={photo:blank(),model:blank()};
 el('bigTitle').textContent=names[current]+' · '+v.title;
 el('bigAfter').src=v.after;el('bigBefore').src=v.before;
 if(references[v.code])el('bigReal').src=references[v.code];
 control.value=Number(div.value)>0&&Number(div.value)<100?div.value:50;
 dlg.showModal();bigMode(choice);
}
function change(to,x=0,y=0){
 const t=transform(),next=clamp(to,1,6),k=next/t.z;
 t.x=x+(t.x-x)*k;t.y=y+(t.y-y)*k;t.z=next;apply();
}
function pos(e){
 const r=surface.getBoundingClientRect();
 return [e.clientX-r.left-r.width*.5,e.clientY-r.top-r.height*.5];
}
function now(){
 const [[x,y],[a,b]=[x,y]]=points.values();
 return {x:(x+a)/2,y:(y+b)/2,d:Math.max(1,Math.hypot(a-x,b-y))};
}
surface.addEventListener('pointerdown',e=>{
 if(e.button!==0||points.size>=2)return;
 surface.setPointerCapture(e.pointerId);points.set(e.pointerId,pos(e));gesture=now();
});
surface.addEventListener('pointermove',e=>{
 if(!points.has(e.pointerId))return;
 points.set(e.pointerId,pos(e));const q=now(),t=transform();
 t.x+=q.x-gesture.x;t.y+=q.y-gesture.y;
 if(points.size===2)change(t.z*q.d/gesture.d,q.x,q.y);else apply();
 gesture=q;
});
function end(e){
 points.delete(e.pointerId);gesture=points.size?now():null;
}
for(const type of ['pointerup','pointercancel','lostpointercapture'])surface.addEventListener(type,end);
surface.addEventListener('wheel',e=>{
 e.preventDefault();change(transform().z*Math.exp(-e.deltaY*.0017),...pos(e));
},{passive:false});
surface.addEventListener('dblclick',e=>change(transform().z>1?1:2.4,...pos(e)));
const zoom=()=>enlarge(Number(div.value)===100?'before':Number(div.value)===0?'after':'split');
el('enlarge').onclick=zoom;
for(const [id,func]of [['zoomSource',()=>enlarge('photo')],['zoomModel',()=>enlarge('after')]]){
 const pane=el(id).parentElement;
 pane.onclick=func;pane.classList.add('press');
}
el('closeBig').onclick=()=>dlg.close();
dlg.addEventListener('close',()=>{points.clear();gesture=null});
el('zoomIn').onclick=()=>change(transform().z*1.5);
el('zoomOut').onclick=()=>change(transform().z/1.5);
el('scaleNum').onclick=()=>change(1);
largeButtons.forEach(b=>b.onclick=()=>bigMode(b.dataset.big));
control.oninput=()=>bigMode('split');
el('bigReal').onload=()=>{if(dlg.open&&mode==='photo')apply()};
window.addEventListener('resize',()=>{if(dlg.open)requestAnimationFrame(apply)});
dlg.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey||e.target===control)return;
 if(e.key==='+'||e.key==='='){e.preventDefault();change(transform().z*1.5)}
 if(e.key==='-'){e.preventDefault();change(transform().z/1.5)}
 if(e.key==='0'){e.preventDefault();change(1)}
 if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){
  e.preventDefault();const v=transform();
  v.x+=e.key==='ArrowLeft'?40:e.key==='ArrowRight'?-40:0;
  v.y+=e.key==='ArrowUp'?40:e.key==='ArrowDown'?-40:0;apply();
 }
});
split(42);initial();
