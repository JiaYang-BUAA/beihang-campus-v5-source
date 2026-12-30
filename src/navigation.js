// Screen-space annotations. The underlying map keeps the whole gesture surface.
export function createNavigation({viewer,norm,project,go,details,redraw,change}){
  const $=id=>document.getElementById(id);
  const canvas=$('name-layer'),ctx=canvas.getContext('2d'),field=$('name-query');
  const bar=$('name-bar'),list=$('name-matches'),card=$('name-card'),density=$('name-density');
  const flag=$('names'),status=$('name-status'),ui=[bar,card,status,$('hide-panel'),document.querySelector('.view-tools'),document.querySelector('.compass')].filter(Boolean);
  let on=false,all=false,selected=null,labels=[],lookup=[],campus,layout=null,boxes=[],dots=[];
  const widthCache=new Map(),previous=new Set();
  const button=(txt,click)=>{const b=document.createElement('button');b.type='button';b.textContent=txt;b.onclick=click;return b};
  function invalidate(){layout=null;redraw()}
  const observer=new ResizeObserver(invalidate);
  [viewer,...ui].forEach(e=>observer.observe(e));
  function close(){list.hidden=true;field.setAttribute('aria-expanded','false')}
  function clearSelection(){
    selected=null;field.value='';card.hidden=true;close();previous.clear();invalidate()
  }
  function load(data){
    campus=data;clearSelection();boxes=[];dots=[];
    const buildings=new Map(data.items.map(b=>[b.id,b]));
    labels=data.names.map(n=>({...n,b:buildings.get(n.id)}));
    lookup=labels.map(n=>{
      const raw=n.short?[n.title,...n.aliases]:[n.title,n.b.name,n.id,...(n.b.aliases||[])];
      const own=[n.title,...(n.aliases||[])].map(norm);
      return {n,raw:raw.map(norm).filter(Boolean),own}
    });
    field.placeholder=data.names.some(n=>n.id==='JK112')?'搜楼名、新主A':data.names.some(n=>n.id==='JK201-E')?'搜楼名、国实D':'搜楼名、C3';
    if(on)invalidate();
  }
  function set(value){
    on=value;viewer.classList.toggle('naming',on);flag.setAttribute('aria-pressed',String(on));
    flag.title=on?'关闭楼名':'回到全景并显示楼名';
    canvas.hidden=bar.hidden=status.hidden=!on;
    clearSelection();change(on)
  }
  const streetView=code=>code.startsWith('refine-obs-walk')||code.startsWith('refine-obs-ground')||code.startsWith('refine-obs-sight');
  function entrances(n,q){
    const doors=n.doors||[];
    if(doors.length<2||!q)return doors;
    if(n.id==='L102'&&q.includes('后门'))q='南门';
    if(n.id==='JK112'&&q.endsWith('a座西门'))q='ah门';
    if(n.id==='JK112'&&q.endsWith('g座东门'))q='gh门';
    // A bare place such as 南门 or 南区大台阶 can itself be a view label.
    // Only a more specific query should hide its other street views.
    const exact=doors.filter(([name,code])=>{
      const part=norm(name.replace(/^看/,''));
      return q.endsWith(part)&&(!streetView(code)||q.length>part.length);
    });
    return exact.length===1?exact:doors
  }
  function choose(n,focus=true){
    if(!on)set(true);
    const query=norm(field.value);
    selected=n;field.blur();field.value='';close();previous.clear();
    card.hidden=false;
    $('name-picked').textContent=n.title;
    const hint=$('name-hint');
    hint.textContent=n.hint||'';hint.hidden=!n.hint;
    const detail=$('name-detail');
    detail.onclick=()=>details(n);
    {
      const direct=$('name-entrance'),picker=$('name-doors');
      const doors=entrances(n,query);
      direct.hidden=doors.length!==1;picker.hidden=doors.length<2;
      direct.onclick=picker.onchange=null;picker.replaceChildren();
      if(doors.length===1){
        const [name,code,title]=doors[0];
        direct.textContent=name;direct.title=title;direct.onclick=()=>details(n,code)
      }else if(doors.length>1){
        const menu=n.id==='SH-WEST'?'选庭院':n.id==='XY-NORTH'?'选楼梯':
          (n.id==='G109'||n.id==='PT201'||doors.some(([,code])=>streetView(code)))?'选近景':'选入口';
        picker.setAttribute('aria-label',menu==='选近景'?'选择近景':menu+'近景');
        picker.add(new Option(menu,'',true,true));picker.options[0].disabled=true;
        for(const [,code,title] of doors)picker.add(new Option(title,code));
        picker.onchange=()=>details(n,picker.value)
      }
    }
    const parts=$('name-wings');parts.replaceChildren();
    const related=labels.filter(a=>a.short&&(a.id===n.id||(n.id.startsWith('JK201-')&&a.id.startsWith('JK201-'))));
    for(const a of related){
      const b=button(a.short,()=>choose(a));b.setAttribute('aria-pressed',String(a===n));
      b.setAttribute('aria-label',a.title);parts.append(b)
    }
    parts.hidden=!related.length;
    if(focus)go(n);invalidate()
  }
  function search(){
    const q=norm(field.value),r=[];
    for(const {n,raw,own} of lookup){
      let score=0;
      if(q){
        if(n.short&&own.includes(q))score=8;
        else if(n.wing&&raw.some(a=>/^[a-z]+$/.test(a.slice(-1))&&q.startsWith(a)&&/^\d{2,4}$/.test(q.slice(a.length))))score=7;
        else if(norm(n.title)===q)score=6;
        else if(raw.includes(q))score=5;
        else if(raw.some(s=>s.startsWith(q)))score=3;
        else if(raw.some(s=>s.includes(q)))score=1;
        else continue
      }
      r.push({n,score})
    }
    r.sort((a,b)=>b.score-a.score||b.n.priority-a.n.priority);
    const content=document.createDocumentFragment();
    for(const {n} of r){
      const b=button(n.title,()=>choose(n));b.dataset.place=n.key;
      const tag=document.createElement('span');tag.textContent=n.wing?'分座':n.b.feature?'地标':n.group?'楼群':'定位';
      b.append(tag);content.append(b)
    }
    if(!r.length){const p=document.createElement('p');p.textContent='本校区没有匹配位置，试试简称或切换校区。';content.append(p)}
    list.replaceChildren(content);list.hidden=false;list.scrollTop=0;field.setAttribute('aria-expanded','true')
  }
  field.onfocus=field.oninput=field.onclick=search;
  bar.addEventListener('keydown',e=>{
    if(e.isComposing)return;
    if(e.key==='Escape'){e.stopPropagation();close();field.blur()}
    if(e.key==='Enter'&&e.target===field){e.preventDefault();list.querySelector('button')?.click()}
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){
      e.preventDefault();if(list.hidden)search();
      if(e.target===field)list.querySelector('button')?.focus();
      else if(e.key==='ArrowUp')(e.target.previousElementSibling||field).focus();
      else e.target.nextElementSibling?.focus()
    }
  });
  document.addEventListener('pointerdown',e=>{if(!bar.contains(e.target)&&!list.hidden){close();field.blur()}},true);
  bar.addEventListener('focusout',e=>{if(e.relatedTarget&&!bar.contains(e.relatedTarget))close()});
  density.onclick=()=>{
    all=!all;density.setAttribute('aria-pressed',String(all));density.textContent=all?'智能排布':'全部显示';
    close();previous.clear();invalidate()
  };
  $('name-dismiss').onclick=clearSelection;
  $('name-picked').onclick=()=>{if(selected)go(selected)};
  function measure(){
    const r=viewer.getBoundingClientRect(),w=Math.round(r.width),h=Math.round(r.height);
    const scale=Math.min(devicePixelRatio||1,2);
    if(canvas.width!==Math.round(w*scale)||canvas.height!==Math.round(h*scale)){
      canvas.width=Math.round(w*scale);canvas.height=Math.round(h*scale)
    }
    ctx.setTransform(scale,0,0,scale,0,0);
    const block=[];
    for(const a of ui){
      const v=a.getBoundingClientRect();
      if(v.width&&v.height)block.push({l:v.left-r.left-4,t:v.top-r.top-4,r:v.right-r.left+4,b:v.bottom-r.top+4})
    }
    layout={w,h,block,phone:w<=650};
  }
  const font=(px,bold)=>(bold?'650 ':'500 ')+px+'px "Microsoft YaHei","PingFang SC",system-ui,sans-serif';
  function width(text,style){
    const k=style+text;
    if(!widthCache.has(k)){ctx.font=style;widthCache.set(k,Math.ceil(ctx.measureText(text).width))}
    return widthCache.get(k)
  }
  function draw(){
    if(!on||!campus)return;
    if(!layout)measure();
    const {w,h,block,phone}=layout;
    ctx.clearRect(0,0,w,h);boxes=[];dots=[];
    const projected=project(labels,w,h);
    const grouped=new Map();
    for(const p of projected){
      if(!p.n.wing)continue;
      const g=grouped.get(p.n.id)||[Infinity,-Infinity,Infinity,-Infinity];
      g[0]=Math.min(g[0],p.x);g[1]=Math.max(g[1],p.x);g[2]=Math.min(g[2],p.y);g[3]=Math.max(g[3],p.y);
      grouped.set(p.n.id,g)
    }
    const busy=block.slice(),stable=previous;
    const overlap=(l,t,r,b,a)=>l<a.r&&r>a.l&&t<a.b&&b>a.t;
    const hole=(x,y)=>block.some(a=>x>=a.l&&x<=a.r&&y>=a.t&&y<=a.b);
    for(const p of projected){
      const {x,y,n}=p;
      if(x<1||y<1||x>=w-1||y>=h-1)continue;
      if(hole(x,y)&&selected!==n)continue;
      const g=grouped.get(n.id);
      const open=g&&(g[1]-g[0]>112||g[3]-g[2]>86||selected?.id===n.id);
      if(n.wing&&!open&&!all)continue;
      p.score=(selected===n?500:n.wing&&open?220:n.priority)+(stable.has(n.key)?4:0);
      dots.push(p)
    }
    dots.sort((a,b)=>b.score-a.score);
    previous.clear();
    const pad=all?1:phone?4:5;
    for(const p of dots){
      const {x,y,n}=p,pick=selected===n,major=n.priority>=97&&!n.wing;
      const special=pick||major||n.wing;
      const fs=pick?14:all?(phone?10:11):phone?(special?12:11):(special?13:12);
      const style=font(fs,special),text=n.wing?n.short:n.title;
      const ww=width(text,style)+(all?8:special?17:13),hh=fs+(all?5:phone?12:10);
      const cx=Math.max(ww/2+4,Math.min(w-ww/2-4,x));
      // Prefer directly above the roof. Nearby slots get thin leader lines.
      const offsets=[[0,-hh-8],[0,8],[-ww*.47,-hh-8],[ww*.47,-hh-8],[-ww*.47,8],[ww*.47,8],[0,-2*hh-13],[0,hh+13]];
      if(special||all)offsets.push([-ww*.7,-hh/2],[ww*.7,-hh/2],[-ww*.57,-2*hh-12],[ww*.57,-2*hh-12],[-ww*.57,hh+12],[ww*.57,hh+12]);
      let slot=null,fallback=null;
      for(const [dx,dy] of offsets){
        const l=Math.round(cx+dx-ww/2),t=Math.round(y+dy),r=l+ww,b=t+hh;
        if(l<2||r>w-2||t<3||b>h-3)continue;
        if(block.some(a=>overlap(l,t,r,b,a)))continue;
        if(!fallback)fallback={l,t,r,b};
        if(!busy.some(a=>overlap(l-pad,t-pad,r+pad,b+pad,a))){slot={l,t,r,b};break}
      }
      if(!slot&&all)slot=fallback;
      if(!slot)continue;
      busy.push(slot);previous.add(n.key);
      boxes.push({...slot,p,text,style,pick,major,wing:n.wing})
    }
    // All pins remain visible even as smart spacing temporarily hides text.
    for(const {x,y,n} of dots){
      ctx.beginPath();ctx.arc(x,y,selected===n?4:2.5,0,Math.PI*2);
      ctx.fillStyle=selected===n?'#cb5422':n.wing?'#135fa9':'#17604d';ctx.fill();
      ctx.lineWidth=1.1;ctx.strokeStyle='#ffffff';ctx.stroke()
    }
    for(const {l,t,r,b,p,pick} of boxes){
      ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(Math.max(l+5,Math.min(r-5,p.x)),Math.max(t,Math.min(b,p.y)));
      ctx.lineWidth=pick?2.4:1.1;ctx.strokeStyle=pick?'#b64111':'#264d4ecc';ctx.stroke()
    }
    for(let i=boxes.length-1;i>=0;i--){
      const {l,t,r,b,text,style,pick,major,wing}=boxes[i];
      ctx.beginPath();if(ctx.roundRect)ctx.roundRect(l+.5,t+.5,r-l-1,b-t-1,all?3:6);else ctx.rect(l,t,r-l,b-t);
      ctx.fillStyle=pick?'#aa390f':wing?'#1b5894':major?'#105e4e':'#fffffff5';ctx.fill();
      ctx.strokeStyle=pick||major||wing?'#ffffff':'#648982';ctx.lineWidth=pick?2:1;ctx.stroke();
      ctx.font=style;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=pick||major||wing?'#fff':'#143a42';
      ctx.fillText(text,(l+r)/2,(t+b)/2+.5)
    }
    const message=all?'全部显示 · 点楼名定位':phone?'点楼名定位 · 双指放大展开':'点楼名定位 · 滚轮放大展开更多楼名和分座';
    if(status.textContent!==message)status.textContent=message
  }
  function hit(x,y){
    if(!on)return false;
    const rect=viewer.getBoundingClientRect();x-=rect.left;y-=rect.top;
    const b=boxes.find(a=>x>=a.l-1&&x<=a.r+1&&y>=a.t-2&&y<=a.b+2);
    let n=b?.p.n;
    if(!n){
      let best=layout?.phone?11:6;
      for(const p of dots){const dist=Math.hypot(x-p.x,y-p.y);if(dist<best){n=p.n;best=dist}}
    }
    if(n){choose(n);return true}
    return false
  }
  function jump(key){
    const n=labels.find(a=>a.key===key);if(!n)return false;
    choose(n);return true
  }
  if(new URLSearchParams(location.search).has('inspect'))window.inspectLabels=()=>({on,all,selected:selected?.key,count:labels.length,pins:dots.length,
    boxes:boxes.map(({l,t,r,b,p,text})=>({l,t,r,b,x:p.x,y:p.y,text,key:p.n.key}))});
  return {set,load,draw,hit,jump,clear:clearSelection,get active(){return on},get picked(){return selected}};
}
