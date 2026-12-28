import { unpack } from './unpack.js';
// An isolated model viewer for objects whose visible form is known but whose coordinates are not.
export function setupArtwork(THREE,OrbitControls,loader,studyList,locate){
 const by=id=>document.getElementById(id),box=by('study'),mount=by('study-stage');
 let renderer,scene,cam,ctl,mesh,base,request=0,idx=0,bounds,ready=false;
 const tabs=by('study-tabs');
 const draw=()=>{if(ready&&box.open)renderer.render(scene,cam)};
 const reset=(angle=0)=>{
  if(!ready)return;
  cam.fov=32;cam.updateProjectionMatrix();
  const span=Math.max(bounds.x/Math.max(.31,cam.aspect),bounds.y)*.62;
  const dist=span/Math.tan(cam.fov*Math.PI/360)+bounds.z*.48;
  ctl.target.set(0,0,0);
  cam.position.set(Math.sin(angle)*dist,(idx===0?-.045:.028)*dist,Math.cos(angle)*dist);
  cam.lookAt(ctl.target);ctl.minDistance=Math.max(.68,dist*.11);ctl.maxDistance=dist*3.4;ctl.update();draw();
 };
 const size=()=>{
  if(!box.open||!renderer)return;
  const w=mount.clientWidth,h=mount.clientHeight;
  if(w<2||h<2)return;
  renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();
  reset();
 };
 function init(){
  renderer=new THREE.WebGLRenderer({antialias:true,alpha:true,powerPreference:'low-power'});
  renderer.setPixelRatio(Math.min(1.8,devicePixelRatio));renderer.outputColorSpace=THREE.SRGBColorSpace;
  renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.07;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
  renderer.domElement.setAttribute('aria-label','拖动查看背面，滚轮放大查看细部');mount.appendChild(renderer.domElement);
  scene=new THREE.Scene();cam=new THREE.PerspectiveCamera(32,1,.017,126);
  ctl=new OrbitControls(cam,renderer.domElement);ctl.addEventListener('change',draw);ctl.enableDamping=false;ctl.enablePan=true;
  ctl.minPolarAngle=.087;ctl.maxPolarAngle=Math.PI-.087;
  scene.add(new THREE.HemisphereLight(0xe8f4ff,0xb1a38f,1.94));
  const key=new THREE.DirectionalLight(0xffefde,3.74);key.position.set(-5.1,6.2,5.4);key.castShadow=true;
  key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.000065;key.shadow.normalBias=.004;
  Object.assign(key.shadow.camera,{left:-5,right:5,top:5,bottom:-5,near:1,far:26});key.shadow.camera.updateProjectionMatrix();
  const side=new THREE.DirectionalLight(0xcbe2ff,1.42);side.position.set(5,1.34,2.4);
  const rim=new THREE.DirectionalLight(0xfff1d9,2.34);rim.position.set(-2.8,4.2,-4.4);scene.add(side,key,rim);
  base=new THREE.Mesh(new THREE.PlaneGeometry(24,24),new THREE.ShadowMaterial({opacity:.25}));
  base.receiveShadow=true;base.rotation.x=-Math.PI/2;scene.add(base);
  new ResizeObserver(size).observe(mount);
 }
 function clearObject(m){if(!m)return;m.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.dispose()}});scene.remove(m)}
 async function show(i){
  const id=++request,item=studyList[i];idx=i;ready=false;
  if(!box.open)box.showModal();
  if(!renderer)init();clearObject(mesh);mesh=null;renderer.clear();size();
  const ship=item.id==='SZ';
  by('location-card').hidden=true;by('locate-evidence').setAttribute('aria-expanded','false');by('locate-evidence').textContent='展开位置依据';
  by('lawn-dot').setAttribute('visibility',ship?'visible':'hidden');
  by('teaching-area').setAttribute('visibility',ship?'hidden':'visible');
  by('study-go').textContent=ship?'前往南侧草坪':'俯看教学楼群';
  by('location-title').textContent=ship?'一号楼与五号楼之间的南端':'教学楼文化广场';
  by('location-a').textContent=ship?'2011 年 6 月，校方记录《神舟》落成于教学楼群南侧草坪。':'2010 年 12 月，校方记录在教学楼文化广场安装校歌浮雕，材质为紫铜和不锈钢。';
  by('location-b').textContent=ship?'两次实拍都能看见中间的九列窄窗和两翼白梁。斜视影像里，车位在两栋楼之间中断，低采光顶以南留有一块草坪。':'2018 和 2019 年图文采用同一张安装照。画面能看清砖墙、白色分隔和局部窄窗，缺少楼号和完整转角。';
  by('location-c').textContent=ship?'从车行道北侧朝两楼之间看。红点表示推定位置，不能用于放样。':'按外框反推，镜头在作品左前方，离墙约 9 至 10 米。裁切会影响估计。下沉广场另有两道不同主题的墙，具体安装墙面待核。';
  by('cross-art').href=ship?'https://blog.sciencenet.cn/blog-220220-1483560.html':'https://image.thepaper.cn/www/image/11/254/388.jpg';
  by('cross-art').textContent=ship?'2025 年近照 ↗':'浮雕原图 ↗';
  by('study-name').textContent=item.name;by('study-link').href=item.link;by('study-note').textContent=item.notes;
  for(const [k,b] of [...tabs.children].entries())b.setAttribute('aria-pressed',String(k===i));
  mount.removeAttribute('data-model');
  by('study-note').textContent='正在打开单体模型…';
  let bytes;
  if(item.glb)bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(item.glb):Uint8Array.from(atob(item.glb),c=>c.charCodeAt(0));
  else{
    const response=await fetch(item.file);
    if(!response.ok)throw Error('单体模型下载失败');
    if(item.package){
      const b=new Uint8Array(await response.arrayBuffer());
      if(globalThis.crypto?.subtle){
        const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),n=>n.toString(16).padStart(2,'0')).join('');
        if(hash!==item.package.packedSha256)throw Error('单体模型校验失败')
      }
      bytes=new Uint8Array(await unpack(b,{...item.package,ranges:[]}))
    }else bytes=new Uint8Array(await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
  }
  if(id!==request)return;
  by('study-note').textContent=item.notes;
  const gltf=await loader.parseAsync(bytes.buffer,'');
  if(id!==request){clearObject(gltf.scene);return}
  mesh=gltf.scene;const lim=new THREE.Box3().setFromObject(mesh);bounds=lim.getSize(new THREE.Vector3());
  mesh.position.sub(lim.getCenter(new THREE.Vector3()));
  mesh.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;
   // Neutral, warm metal with a desaturated rim, separate from the campus sky.
   if(o.material.userData?.layer==='metal'||o.material.userData?.layer==='bronze'){
    o.material.metalness=.32;o.material.roughness=.51;
    o.material.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',[
     'vec3 r=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);',
     'float v=.13+.44*smoothstep(-.23,.43,r.y)+.18*pow(1.-abs(dot(normalize(vViewPosition),normal)),2.);',
     'outgoingLight+=v*(.029+diffuseColor.rgb*.47);','#include <opaque_fragment>'].join('\n'))};
   }
  }});
  base.visible=item.id==='SZ';base.position.y=-.5*bounds.y-.003;scene.add(mesh);
  ready=true;mount.dataset.model=item.id;size();
 }
 function open(i){show(i).catch(e=>{if(i!==idx)return;by('study-note').textContent='暂时无法打开，请检查网络后再点作品名称。';console.error(e)})}
 studyList.forEach((v,k)=>{const b=document.createElement('button');b.textContent=v.name;b.onclick=()=>open(k);tabs.appendChild(b)});
 by('study-go').onclick=()=>{const id=studyList[idx].id;box.close();locate(id)};
 by('locate-evidence').onclick=()=>{
  const card=by('location-card');card.hidden=!card.hidden;
  by('locate-evidence').setAttribute('aria-expanded',String(!card.hidden));by('locate-evidence').textContent=card.hidden?'展开位置依据':'收起位置依据';
  if(!card.hidden)card.scrollIntoView({block:'nearest'});
 };
 by('open-study').onclick=()=>open(0);
 by('study-camera').onclick=()=>{
   if(!ready||!mesh)return;
   const lens=studyList[idx].lens;
   cam.fov=2*Math.atan(Math.tan(lens.fov*Math.PI/360)*Math.max(1,lens.aspect/cam.aspect)*1.065)*180/Math.PI;
   cam.updateProjectionMatrix();
   ctl.target.fromArray(lens.target).add(mesh.position);
   cam.position.fromArray(lens.eye).add(mesh.position);
   const d=ctl.target.distanceTo(cam.position);
   ctl.minDistance=.18*d;ctl.maxDistance=d*5.2;cam.lookAt(ctl.target);ctl.update();draw();
 };
 by('study-front').onclick=()=>reset();by('study-side').onclick=()=>reset(-.71);by('study-back').onclick=()=>reset(Math.PI-.22);
 box.addEventListener('close',()=>{request++;ready=false;clearObject(mesh);mesh=null;if(renderer){renderer.renderLists.dispose();renderer.clear()}mount.dataset.model=''});
 return {open,addLinks(c,q,level,fragment){
   if(c!=='shahe'||(!q&&level!=='feature')||(level&&level!=='feature'))return 0;
   const hits=studyList.map((item,i)=>[item,i]).filter(([item,i])=>!q||((item.name+(i?'校歌主题浮雕仰望星空雕塑':'神舟飞船雕塑航天器')).includes(q)));
   for(const [item,i] of hits){const b=document.createElement('button');b.className='study-result';b.textContent=item.name+' · 看独立模型';b.onclick=()=>open(i);fragment.append(b)}
   return hits.length;
 }};
}
