// Site planting. Retain each survey instance matrix and the full source mesh in
// the downloaded model. Rebuild the small shared plant prototypes for the web
// view only, including woody forks and sprigs that do not turn with the camera.
export function buildPlanting(T){
 const selected=/^(Broadleaf grove [0-9]+|(?:Shahe pair of evergreens|Courtyard cedar|South Lake willow|Braced sapling|Way tree|Lü Yuan plane tree [0-2]|Crabapple in front of cafe|Garden clipped shrub [0-2]|Privet|Tuft|New North flower spikes|Dwarf maple|Yellow privet|Spirea) \| paint)$/;
 const tau=Math.PI*2,V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
 const rand=seed=>()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 function broadleaf(){
  const canvas=document.createElement('canvas');canvas.width=canvas.height=512;
  const ctx=canvas.getContext('2d'),r=rand(125484);
  if(!ctx)return null;
  ctx.lineCap='round';
  function stem(x,y,X,Y,h,tone){
   ctx.strokeStyle=tone;ctx.lineWidth=h;
   ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(X,Y);ctx.stroke();
  }
  function leaf(x,y,ang,l,w){
   // Unit gray luminosity modulated by per-shoot and per-tree colour.
   const m=124+Math.floor(129*r());
   ctx.save();ctx.translate(x,y);ctx.rotate(ang);
   ctx.fillStyle='rgb('+[m,m,Math.floor(.948*m)].join(',')+')';
   ctx.beginPath();ctx.moveTo(0,0);ctx.bezierCurveTo(w,-l*.17,w*.82,-l*.71,0,-l);
   ctx.bezierCurveTo(-w*.42,-l*.78,-w*1.33,-l*.31,0,0);ctx.fill();
   ctx.fillStyle='rgba(43,56,11,.15)';ctx.beginPath();ctx.moveTo(0,0);
   ctx.bezierCurveTo(w,-l*.17,w*.82,-l*.71,0,-l);ctx.fill();
   stem(0,-.04*l,0,-.85*l,.96,'rgba(232,234,182,.44)');
   ctx.restore()
  }
  // An open margin prevents repetitions or little white fringes with mipmaps.
  ctx.save();ctx.beginPath();ctx.rect(23,6,483,500);ctx.clip();
  let old=[255,511];
  for(let k=0;k<11;k++){
   const y=472-k*38,x=255+Math.sin(k*.75)*12;
   stem(...old,x,y,4.72-.316*k,'#a5996a');old=[x,y];
   for(const sign of [-1,1]){
    const reach=(95+76*Math.sin((k+1)*.34))*(.88+.22*r());
    const X=x+sign*reach,Y=y-66-47*r();
    stem(x,y,X,Y,2.46,'#a8a480');
    for(let u=0;u<5;u++){
     const t=.098+.225*u,p=x*(1-t)+X*t,q=y*(1-t)+Y*t;
     const dir=sign*(1.06+(u%2===0?-.59:.45)+.41*(r()-.5));
     const a=p+Math.sin(dir)*(21+30*r()),b=q-Math.cos(dir)*(25+35*r());
     stem(p,q,a,b,1.27,'#928e66');
     for(let j=0;j<4;j++){
      const f=.34+.228*j;
      const px=p*(1-f)+a*f,py=q*(1-f)+b*f;
      leaf(px,py,dir+.8*(j%2?1:-1)+(r()-.5)*.64,28+31*r(),11+12*r())
     }
     leaf(a,b,dir,26+28*r(),12+10*r());
    }
   }
  }
  ctx.restore();
  // The single solid texel island serves the continuous twig and support meshes.
  ctx.fillStyle='#fff';ctx.fillRect(0,0,19,19);
  const tex=new T.CanvasTexture(canvas);tex.colorSpace=T.SRGBColorSpace;
  tex.anisotropy=2;tex.wrapS=tex.wrapT=T.ClampToEdgeWrapping;return tex;
 }
 let atlas;
 function fromSurvey(o){
  const key=o.material.name,grass=key.startsWith('Tuft'),spikes=key.startsWith('New North'),braced=key.startsWith('Braced');
  const cedar=key.startsWith('Courtyard cedar'),plane=key.startsWith('Lü Yuan plane tree'),crab=key.startsWith('Crabapple');
  const spruce=cedar||key.startsWith('Shahe pair of evergreens'),willow=key.startsWith('South Lake'),tall=key.startsWith('Way'),low=key.startsWith('Garden clipped')||key.startsWith('Privet')||key.startsWith('Yellow')||key.startsWith('Spirea');
  const autumn=key.startsWith('Dwarf'),grove=key.startsWith('Broadleaf');
  const seed=(key.match(/[0-9]+/)||[braced?53:tall?192:low?29:78])[0]*812873;
  const r=rand(seed),a=[],n=[],f=[],uv=[],co=[],base=o.geometry;
  base.computeBoundingBox();
  const size=base.boundingBox.getSize(V()).multiplyScalar(.50),center=base.boundingBox.getCenter(V());
  const vert=(p,nn,u,v,color)=>{
   a.push(p.x,p.y,p.z);n.push(nn.x,nn.y,nn.z);uv.push(u,v);co.push(color.r,color.g,color.b)
  };
  const wood=(p,nn,color)=>vert(p,nn,.016,.983,color);
  function limb(p,q,bottom,top,k=4){
   const axis=q.clone().sub(p).normalize();
   const right=axis.clone().cross(Math.abs(axis.y)>.82?V(0,0,1):V(0,1)).normalize();
   const tangent=axis.clone().cross(right).normalize(),start=a.length/3;
   const shade=new T.Color(0x685947).multiplyScalar(.74+r()*.41);
   for(let i=0;i<k;i++){
    const t=tau*i/k,v=right.clone().multiplyScalar(Math.cos(t)).addScaledVector(tangent,Math.sin(t));
    wood(p.clone().addScaledVector(v,bottom),v,shade);wood(q.clone().addScaledVector(v,top),v,shade);
    const l=start+2*i,h=start+2*((i+1)%k);f.push(l,h,h+1,l,h+1,l+1)
   }
  }
  if(plane||crab||braced||tall||willow||spruce){
   // Retain the precise braces, the fastening ring and the trunks. The original
   // brown and green faces belong to separate welded vertex sets.
   const {position,normal,color}=base.attributes,idx=base.index,cache=new Map();
   for(let i=0;i<idx.count;i++){
    const k=idx.getX(i);
    if(color.getX(k)<color.getY(k))continue;
    if(!cache.has(k)){
     cache.set(k,a.length/3);
     wood(V().fromBufferAttribute(position,k),V().fromBufferAttribute(normal,k),new T.Color().fromBufferAttribute(color,k));
    }
    f.push(cache.get(k))
   }
   if(f.length%3)throw new Error('木支架面不连续')
  }
  if(spikes){
   // Small herbaceous drifts around the stepping stones. Each seed head has
   // its own lean, short lateral spikes and a tapering straw-coloured tip.
   const level=V(0,1,0);
   for(let i=0;i<7;i++){
    const t=i*2.399963+.29*r(),v=V(Math.cos(t),0,Math.sin(t)),ortho=V(-v.z,0,v.x);
    const root=v.clone().multiplyScalar(.062*Math.sqrt(i));
    const sway=.054+r()*.066,ht=.295+r()*.219;
    for(let j=0;j<6;j++){
     const u=j*2.399963+.44*r(),dir=V(Math.cos(u),0,Math.sin(u)),side=V(-dir.z,0,dir.x);
     const bend=.092+r()*.102,height=(.17+r()*.18)*(1-.052*j),w=.009+.011*r();
     const col=new T.Color([0x668b3c,0x829940,0x798850,0xb19250,0x809342,0x9eaa58][j]);
     for(let k=0;k<3;k++){
      const amt=k/2,p=root.clone().addScaledVector(dir,bend*amt*amt).addScaledVector(level,-.024+height*amt*(1.8-amt));
      const normal=dir.clone().multiplyScalar(-1).addScaledVector(level,.14+amt*1.45).normalize();
      const ix=a.length/3,shade=col.clone().multiplyScalar(.44+.71*amt);
      for(const sign of [-1,1])wood(p.clone().addScaledVector(side,sign*w*(1-.964*amt)),normal,shade);
      if(k)f.push(ix-2,ix-1,ix+1,ix-2,ix+1,ix);
     }
    }
    const bend=root.clone().addScaledVector(level,ht*.56).addScaledVector(v,sway*.22);
    const tip=root.clone().addScaledVector(level,ht).addScaledVector(v,sway);
    const stem=new T.Color(0x978653);
    for(const tangent of [v,ortho]){
     const ix=a.length/3;
     for(const [p,w]of [[root,.0049],[bend,.0036],[tip,.0028]]){
      for(const sign of [-1,1])wood(p.clone().addScaledVector(tangent,sign*w),level,stem)
     }
     for(let j=ix;j<ix+4;j+=2)f.push(j,j+1,j+3,j,j+3,j+2)
    }
    for(let j=0;j<6;j++){
     const q=(j+.24)/6,ang=2.39996*j+t,spread=.035*(1-.82*q),out=V(Math.cos(ang),0,Math.sin(ang));
     const s=bend.clone().lerp(tip,.41+.56*q),mid=s.clone().addScaledVector(out,spread).addScaledVector(level,.016);
     const bud=mid.clone().addScaledVector(out,spread*.38).addScaledVector(level,.037-.011*q);
     const side=V(-out.z,0,out.x),ix=a.length/3;
     const hue=new T.Color([0xb77e76,0xc0907a,0xa55f75,0xcc987c,0xcf918e,0xd9a89a][(i+j)%6]);
     wood(s,out,stem);
     for(const sign of [-1,1])wood(mid.clone().addScaledVector(side,.011*sign),out,hue);
     wood(bud,level,hue.clone().multiplyScalar(1.24));f.push(ix,ix+1,ix+2,ix+1,ix+3,ix+2)
    }
   }
  }else if(grass){
   // Bent blades in concentric tussocks, with the older leaves held lower.
   for(let i=0;i<33;i++){
    const angle=i*2.399963,v=V(Math.cos(angle),0,Math.sin(angle));
    const ortho=V(-v.z,0,v.x),age=i/33,ht=.411*(1.012-.46*age)*(.67+.44*r());
    const width=.008+.0094*r(),radius=.078*Math.sqrt(age);
    const color=new T.Color([0x809836,0x939e42,0xa1ae4b,0x6a8b2e,0xc0af65][i%5]);
    for(let j=0;j<3;j++){
     const t=j/2,h=t*ht*(1.44-.47*t-.38*age*t),pt=V(0,h-.023,0).addScaledVector(v,radius+(.025+age*.19)*t*t);
     const q=V(v.x*-.55,.09+.78*t,v.z*-.55).normalize(),ix=a.length/3;
     const tone=color.clone().multiplyScalar(.5+.72*t);
     for(const s of [-1,1])wood(pt.clone().addScaledVector(ortho,s*width*(1-t*.93)),q,tone);
     if(j)f.push(ix-2,ix-1,ix+1,ix-2,ix+1,ix)
    }
   }
  }else if(spruce){
   // The paired conifers have broad, nearly horizontal tiers. Needles are
   // short, crossed, depth-tested sprays attached to fixed branch positions.
   const tiers=cedar?17:7;
   for(let tier=0;tier<tiers;tier++){
    const yy=cedar?2.37+tier*.852:1.179+tier*.497;
    const reach=cedar?(2.811*(1-Math.pow(tier/17,1.34))+.051):1.944-.215*tier;
    const count=cedar?(11-Math.floor(tier/3)):9-Math.floor(tier/2);
    for(let i=0;i<count;i++){
     const t=tier*.723+tau*(i+.13*r())/count,main=V(Math.cos(t),0,Math.sin(t)),axis=V(-main.z,0,main.x);
     const len=reach*(.79+.33*r());
     const p=V(.007,yy-.14,0),m=p.clone().addScaledVector(main,len*.52),tip=p.clone().addScaledVector(main,len);
     m.y+=.038+.13*r();tip.y+=.311+.166*r();
     if(cedar){
      p.y+=.46;m.y+=.16;tip.y+=.71*r()-.32;
      limb(p,m,.055-.0026*tier,.019,4);limb(m,tip,.018,.006,3)
     }else{limb(p,m,.044-.003*tier,.023,4);limb(m,tip,.024,.007,3)}
     for(let j=0;j<11;j++){
      const a0=.13+.079*j,start=p.clone().lerp(tip,a0),side=j===10?0:j%2?1:-1;
      const end=start.clone().addScaledVector(main,.342+.33*r()).addScaledVector(axis,side*(.13+.383*r())*(1.14-.052*tier));
      end.y+=cedar?.204+.702*r():.241+.17*r();
      const nn=main.clone().multiplyScalar(.54).addScaledVector(axis,side*.37);nn.y=.516;nn.normalize();
      for(let layer=0;layer<2;layer++){
       const ortho=axis.clone().applyAxisAngle(end.clone().sub(start).normalize(),layer*1.45+r()*.381);
       const width=cedar?(.333+.32*r())*(1-.027*tier):.201+.163*r(),ix=a.length/3;
       const tone=new T.Color([0x426941,0x4f783e,0x4e703c,0x638348,0x4b663e][(i+tier+j)%5]).multiplyScalar(cedar?.71+.022*tier:.71+.08*tier);
       for(const [k,s] of [[0,-1],[0,1],[1,1],[1,-1]]){
        const v=(k?end:start).clone().addScaledVector(ortho,s*width*(1.18-.31*k));
        vert(v,nn,s<0?.051:.988,k,tone.clone().multiplyScalar(k?1.47:.65))
       }
       f.push(ix,ix+1,ix+2,ix,ix+2,ix+3)
      }
     }
    }
   }
  }else{
   if(braced){center.set(0,2.74,0);size.set(1.31,1.26,1.22)}
   if(willow){center.set(.09,5.03,.14);size.set(3.47,2.331,3.41)}
   if(crab){center.set(.04,4.11,.17);size.set(3.28,2.051,2.91)}
   if(plane){center.set(.27,7.75,.38);size.set(4.55,3.78,4.42)}
   if(tall){center.set(0,5.38,0);size.set(2.75,2.43,2.84)}
   if(low){center.set(0,.276,0);size.set(.486,.321,.448)}
   if(autumn){center.set(0,1.94,0);size.set(1.53,1.176,1.31)}
   const at=(x,y,z)=>V(x*size.x+center.x,y*size.y+center.y,z*size.z+center.z);
   const area=Math.min(size.x,size.y*1.2,size.z);
   const trunk=at(0,willow?-1.37:low?-.96:braced?-1.005:tall?-.81:-.87,0);
   if(autumn)limb(V(0,-.05,0),trunk,.058,.035,6);
   limb(trunk,at(.031,.55,-.015),area*(braced?.034:.057),area*.014,5);
   const count=willow?23:plane?30:crab?26:low?8:braced?13:14;
   const colours=willow?[0x7e9d45,0x97b55a,0x92ad52,0x7e9e54]:autumn?[0x99422a,0xab4939,0xbe5d4a]:key.startsWith('Yellow')?[0x9daf44,0xa7b547,0x89ab39]:
    braced?[0x90b74e,0x7ca43d,0xaec85c]:low?[0x72983e,0x78a145,0x648c32]:[0x8bb150,0x87a844,0x7da04d,0x728e3c,0x9db956];
   for(let i=0;i<count;i++){
    const angle=i*2.399963+r()*.32;
    const y=-.64+1.326*(i+.2)/count+.165*r();
    const extent=((willow?.55:.4)+.245*r())*Math.sqrt(1-y*y);
    const sx=Math.cos(angle),sz=Math.sin(angle);
    const root=at(.021*Math.max(0,y),Math.max(-.79,y-.383),-.01*Math.max(0,y));
    const mid=at(sx*extent*.46,y-.156,sz*extent*.46);
    const tip=at(sx*extent,y,sz*extent);
    const radius=area*(braced?.011:low?.019:.029);
    limb(root,mid,radius,radius*.52,4);limb(mid,tip,radius*.52,radius*.148,3);
    const shade=new T.Color(colours[(i+Math.floor(r()*3))%colours.length]).multiplyScalar((.81+.48*r())*(1+.28*y));
    // Fixed branch tips trail down from the long outer limbs by the lake.
    // Each spray follows a separate in-world curve even during orbiting.
    if(willow&&i>1&&i<count-1){
     const out=V(sx,0,sz),end=tip.clone().addScaledVector(out,.74+.56*r());
     end.y+=.16+r()*.35;
     limb(tip,end,.034,.012,5);
     for(let h=0;h<11;h++){
      const t=angle+.63*(r()-.5);
      const side=V(-Math.sin(t),0,Math.cos(t));
      const start=end.clone().lerp(tip,r()*.81).addScaledVector(side,(r()-.5)*1.22);
      const length=Math.min(start.y-.729,1.08+r()*2.51),width=.113+.291*r();
      const ix=a.length/3;
      const tone=shade.clone().multiplyScalar(1.14+.41*r());
      for(let k=0;k<=4;k++){
       const q=k/4;
       const u=start.clone().addScaledVector(out,.158*Math.sin(q*2.64)+.561*q);
       u.y-=length*q;
       u.addScaledVector(side,.058*Math.sin(q*4+h));
       for(const sign of [-1,1]){
        const p=u.clone().addScaledVector(side,sign*width*(1.13-.37*q));
        const nn=out.clone().addScaledVector(side,.4*sign);nn.y=.68-q*.57;
        vert(p,nn.normalize(),sign<0?.049:1,q,tone.clone().multiplyScalar(.74+.39*q));
       }
       if(k){const m=ix+2*k;f.push(m-2,m-1,m+1,m-2,m+1,m)}
      }
     }
    }
    const sprays=low?6:plane?19:crab?18:braced?9:10;
    for(let j=0;j<sprays;j++){
     const u=angle+j*2.3999,tilt=j===0?-1.33:r()*2.31-.8;
     const d=V(Math.cos(u)*Math.cos(tilt),Math.sin(tilt),Math.sin(u)*Math.cos(tilt));
     const rootPos=tip.clone().lerp(mid,j%2?.08+r()*.62:.04);
     const right=V(-Math.sin(u),0,Math.cos(u)).applyAxisAngle(d,(r()-.5)*2.53);
     const factor=(low?.803:braced?.487:plane?.505:.639)*(.72+.56*r())*(j===0?.697:1);
     const w=factor*(.277+.244*r()),l=factor*.991;
     const n0=V(sx*.59,.41+.257*y,sz*.59).addScaledVector(d,.35).normalize();
     const col=shade.clone().multiplyScalar(.86+.34*r());
     const ix=a.length/3;
     for(const [k,s]of [[0,-1],[0,1],[1,1],[1,-1]]){
      const p=rootPos.clone().add(d.clone().multiply(size).multiplyScalar(l*(k-.055)))
       .add(right.clone().multiply(size).multiplyScalar(w*s*(.81+k*.23)));
      const normal=n0.clone().addScaledVector(right,.29*s).addScaledVector(d,.3*k).normalize();
      vert(p,normal,s<0?.049:1,k,col.clone().multiplyScalar(.51+k*.87));
     }
     f.push(ix,ix+1,ix+2,ix,ix+2,ix+3)
    }
   }
  }
  const geometry=new T.BufferGeometry();
  for(const [key,data,dim] of [['position',a,3],['normal',n,3],['uv',uv,2],['color',co,3]])geometry.setAttribute(key,new T.Float32BufferAttribute(data,dim));
  geometry.setIndex(f);geometry.computeBoundingSphere();geometry.computeBoundingBox();return geometry;
 }

 const report=[];
 function grow(o){
  if(!o.isInstancedMesh||!selected.test(o.material.name))return;
  if(atlas===undefined)atlas=broadleaf();
  if(!atlas)return;
  const key=o.material.name,source=o.geometry,material=o.material;
  const target=fromSurvey(o),grass=key.startsWith('Tuft')||key.startsWith('New North');
  report.push({key,count:o.count,base:source.index.count/3,rendered:target.index.count/3});
  o.geometry=target;
  o.boundingBox=null;o.boundingSphere=null;
  o.material=new T.MeshStandardMaterial({name:key+' - field',vertexColors:true,
    side:T.DoubleSide,roughness:.9,metalness:0,map:grass?null:atlas,
    alphaTest:grass?0:.283,alphaToCoverage:!grass,shadowSide:T.DoubleSide});
  o.material.userData={layer:grass?'swale':'fronds'};
  // A second material in the GLB never shares this prototype. They are
  // replaced before any GPU allocation, while the download stays intact.
  source.dispose();material.dispose();
 }
 return {grow,report}
}
