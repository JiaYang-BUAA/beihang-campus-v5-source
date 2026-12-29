import {pondHeader,pondWaves,pondBed} from './mirror-finish.js';
import * as ThreeModule from './assets/vendor/three.module.js';
import {OrbitControls as Orbit} from './assets/vendor/addons/controls/OrbitControls.js';
import {GLTFLoader as Loader} from './assets/vendor/addons/loaders/GLTFLoader.js';
import {decodeCampus} from './unpack.js';
import {preparePrograms} from './programs.js';
import campusData from '../build/campuses.json';
import {createNavigation} from './navigation.js';
import {setupArtwork} from './artwork.js';
import {buildPlanting} from './planting.js';
import {createPhotoLighting} from './photo-light.js';
const $=id=>document.getElementById(id);
const showBootError=error=>{$('loading-title').textContent='三维浏览暂时无法启动';$('loading-detail').textContent='请使用支持 WebGL 2 的较新浏览器，并检查站点资源是否完整。'+(error?.message?' '+error.message:'');$('retry').hidden=false;$('retry').onclick=()=>location.reload();document.querySelector('.loader-mark').hidden=true;console.error(error)};
try{start(ThreeModule,Orbit,Loader,campusData)}catch(e){showBootError(e)}

function start(THREE,OrbitControls,GLTFLoader,data){
  if(!('DecompressionStream'in window)&&Object.values(data.campuses).some(c=>c.model.codec!=='zstd'))throw new Error('当前浏览器不支持模型解压，请更新浏览器后重试。');
  const host=$('canvas-host'),viewer=$('viewer');
  let renderer;
  // Campus-wide views must still distinguish the model's closely layered surfaces.
  try{renderer=new THREE.WebGLRenderer({antialias:true,logarithmicDepthBuffer:true,alpha:false,powerPreference:'high-performance'});}catch(e){throw new Error('WebGL 2 不可用，请启用浏览器硬件加速。');}
  renderer.setClearColor(0xdfe7e6);renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=.99;
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.autoUpdate=false;
  renderer.shadowMap.type=THREE.PCFSoftShadowMap;host.appendChild(renderer.domElement);
  renderer.domElement.setAttribute('aria-label','拖动旋转，滚轮或双指缩放，右键或双指平移，双击聚焦表面');
  const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(43,1,.1,15000);
  const controls=new OrbitControls(camera,renderer.domElement);
  controls.enableDamping=true;controls.maxPolarAngle=Math.PI*.79;controls.minPolarAngle=.03;
  controls.enablePan=true;controls.screenSpacePanning=true;controls.autoRotateSpeed=.5;
  controls.maxDistance=5000;controls.minDistance=.12;controls.zoomToCursor=true;
  // Keep all registered viewpoints at their original focal length.
  // Inside the former 3 m stop add optical magnification continuously.
  const macroStart=.48;
  const lensAt=d=>d<macroStart?1.2/Math.max(controls.minDistance,d):Math.sqrt(3/Math.min(3,d));
  const nearWeight=d=>1-THREE.MathUtils.smoothstep(Math.log(Math.max(controls.minDistance,d)),Math.log(4),Math.log(160));
  function tuneCamera(){
    const d=controls.getDistance(),k=nearWeight(d);
    const lens=lensAt(d),clip=Math.max(.004,Math.min(.1,d*.04));
    if(camera.zoom!==lens||camera.near!==clip){
      camera.zoom=lens;camera.near=clip;camera.updateProjectionMatrix();
    }
    // OrbitControls uses the unzoomed FOV for pan increments. Compensate
    // for the optical lens so one drag stays controllable at full zoom.
    controls.panSpeed=(1.22+1.13*k)/lens;
    controls.rotateSpeed=1.05+.36*k;
    controls.dampingFactor=.26+.18*k;
    controls.zoomSpeed=1.4+.36*k;
  }
  tuneCamera();
  const hemi=new THREE.HemisphereLight(0xd7e7ff,0xb8b6aa,1.60);scene.add(hemi);
  const sun=new THREE.DirectionalLight(0xfff1d8,2.52);sun.position.set(570,920,510);scene.add(sun);scene.add(sun.target);
  sun.castShadow=true;
  const side=Math.min(renderer.capabilities.maxTextureSize,innerWidth<700?2048:4096);
  sun.shadow.mapSize.set(side,side);
  Object.assign(sun.shadow.camera,{left:-860,right:860,bottom:-870,top:870,near:25,far:2450});sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.normalBias=.29;sun.shadow.bias=-.00019;sun.shadow.radius=2.4;
  const fill=new THREE.DirectionalLight(0xe7f3ff,.50);fill.position.set(500,450,-500);scene.add(fill);
  // A photographic daylight reference for glazing. The gradient follows the view,
  // while individual mullions, reveals and cornices remain shadow-casting geometry.
  const sky=new THREE.Mesh(new THREE.SphereGeometry(7800,32,18),new THREE.ShaderMaterial({
    side:THREE.BackSide,depthWrite:false,depthTest:false,
    vertexShader:'varying vec3 dir; void main(){dir=position; gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);}',
    fragmentShader:`varying vec3 dir;
     void main(){
      vec3 d=normalize(dir);
      float h=clamp(d.y*1.8,0.,1.);
      vec3 col=mix(vec3(.83,.906,.943),vec3(.225,.50,.89),pow(h,.61));
      float g=pow(max(0.,dot(d,normalize(vec3(.58,.91,.51)))),16.);
      gl_FragColor=vec4(col+g*vec3(.21,.18,.115),1.);
      #include <colorspace_fragment>
     }`}));
  sky.frustumCulled=false;sky.renderOrder=-1000;scene.add(sky);
  const photo=createPhotoLighting(THREE,renderer,scene,camera,sun,hemi,fill,sky);
  function season(flag){
    photo.setSeason(flag);
    const el=$('water-season');el.hidden=!photo.active;
    el.setAttribute('aria-pressed',String(photo.drained));
    el.lastElementChild.textContent=flag?'看倒影':'看池底';
    el.title=flag?'切回注水状态与水面倒影':'查看秋季池岸、喷头和护栏';
    el.setAttribute('aria-label',el.title);
    renderPending=true;
  }
  $('water-season').onclick=()=>season(!photo.drained);
  // Analytic sky and paving contributions for exposed bronze and brushed metal.
  // Preserve the underlying PBR colours on re-export, avoid black metals indoors.
  function metalDaylight(mat){
    mat.onBeforeCompile=shader=>{
      shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
        vec3 nWorld=inverseTransformDirection(normal,viewMatrix);
        vec3 refl=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
        float diffuse=.44+.48*smoothstep(-.7,.87,nWorld.y);
        vec3 skySpec=mix(vec3(.18,.14,.095),vec3(.34,.42,.49),smoothstep(-.23,.30,refl.y));
        float occ=clamp(.26+.67*max(nWorld.y,0.)+.055*nWorld.z,.16,1.);
        float edge=pow(1.-abs(dot(normal,normalize(vViewPosition))),3.);
        vec3 baseColor=max(vec3(.003),diffuseColor.rgb);
        outgoingLight+=baseColor*diffuse*.73+skySpec*(occ+.33*edge)*(.145+baseColor*.47);
        outgoingLight+=vec3(.087,.075,.052)*pow(max(dot(refl,normalize(vec3(.19,.58,.62))),0.),26.);
        #include <opaque_fragment>`);
    };
    mat.customProgramCacheKey=()=> 'sculptures-daylight';
  }
  function glazing(material,campus){
    material.onBeforeCompile=shader=>{
      shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
       vec3 reflected=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
       float h=clamp(reflected.y,0.0,1.0);
       float graz=pow(1.-abs(dot(normal,normalize(vViewPosition))),3.);
       vec3 skyglow=mix(vec3(.31,.45,.575),vec3(.16,.38,.71),sqrt(h));
       skyglow*=.12+.88*smoothstep(-.035,.16,reflected.y);
       float day=clamp(dot(outgoingLight,vec3(.31,.5,.19))*4.,.11,.83);
       float neutral=clamp((diffuseColor.b-diffuseColor.r)*3.,0.,1.);
       float sheen=smoothstep(-.12,.085,reflected.y);
       vec3 point=(cameraPosition-inverseTransformDirection(normalize(vViewPosition),viewMatrix)*length(vViewPosition));
       float xycourtyard=${campus==='xueyuan'?'1.':'0.'}*step(276.,point.x)*step(point.x,498.)*step(49.,point.z)*step(point.z,229.);
       outgoingLight=outgoingLight*1.05+skyglow*(.24+graz*.56)*(.32+day)+vec3(.038,.083,.128)*neutral*sheen;
       outgoingLight*=mix(vec3(1.),vec3(.56,.924,1.30),xycourtyard);
       #include <opaque_fragment>`);
    };
  }
  // One on-demand target for nearby lakes and the polished Hall 9 floor.
  // All receivers share the target, so at most one reflecting plane is drawn.
  let waterCache=null;
  const renderDirect=renderer.render.bind(renderer);
  renderer.render=(sc,cam)=>{
    if(sc===scene&&cam===camera){
      cam.updateMatrixWorld();sc.updateMatrixWorld();
      photo.paintFacade();
      if(waterCache)waterCache.paint(renderer,sc,cam);
      if(photo.drawMain(renderDirect))return;
    }
    renderDirect(sc,cam);
  };
  function releaseWater(){
    waterCache?.buffer?.dispose();waterCache=null;
  }
  function installWater(meshes){
    if(!meshes.length)return;
    const reflected=new THREE.PerspectiveCamera(),eye=new THREE.Vector3(),to=new THREE.Vector3();
    const plane=new THREE.Plane(new THREE.Vector3(0,1,0),0),planes=[plane];
    const viewVolume=new THREE.Frustum(),vp=new THREE.Matrix4();
    const sample={value:null},matrix={value:new THREE.Matrix4()},jetLevel={value:0};
    const probe=new THREE.Vector3(),hit=new THREE.Vector3();
    const cache=waterCache={buffer:null,active:'',frames:0};
    const waters=meshes.map(mesh=>{
      const mat=mesh.material,layer=mat.userData.layer;
      const marble=layer==='site-marble',lake=!marble&&layer.startsWith('site-'),strength={value:0};
      mesh.castShadow=false;
      if(lake){mat.roughness=.54;mat.metalness=.074}
      const pos=mesh.geometry.attributes.position;
      if(!mesh.geometry.boundingBox)mesh.geometry.computeBoundingBox();
      const box=mesh.geometry.boundingBox;
      const center=box.getCenter(new THREE.Vector3());
      const level=pos.getY(0);
      const zero=selected==='hangzhou'?[0,0]:[-5,-35];
      const focus=lake||marble?[center.x,center.z]:zero;
      // Keep the dry-season residual basin independent from either natural lake.
      const runoff=layer==='runoff',pond=layer==='pool'&&selected==='shahe';
      const finish=mat.onBeforeCompile;
      mat.customProgramCacheKey=()=>'campus-reflection-4-'+layer;
      mat.onBeforeCompile=source=>{
        if(marble)finish(source);
        if(pond){source.uniforms.uJets=jetLevel;source.fragmentShader=pondHeader+source.fragmentShader}
        Object.assign(source.uniforms,{uMirror:sample,uStrength:strength,uPlaneMatrix:matrix});
        source.vertexShader='uniform mat4 uPlaneMatrix; varying vec4 vMirror; varying vec3 vFlat;\n'+source.vertexShader.replace('#include <project_vertex>',[
         '#include <project_vertex>',
         'vFlat=(modelMatrix*vec4(transformed,1.)).xyz;',
         'vMirror=uPlaneMatrix*vec4(vFlat,1.);'].join('\n'));
        if(marble){
          // Use the actual reflected columns, lamps and wall. A small
          // filtered footprint softens the image on the polished stone.
          source.fragmentShader='uniform sampler2D uMirror;uniform float uStrength;varying vec4 vMirror;\n'+source.fragmentShader.replace('#include <opaque_fragment>',[
            'if(uStrength>.001){',
            'vec2 at=clamp(vMirror.xy/max(.001,vMirror.w)*.5+.5,.006,.994);',
            'vec3 reflection=texture2D(uMirror,at).rgb*.42;',
            'vec2 stepR=vec2(.0018,.0027);',
            'reflection+=(texture2D(uMirror,at+stepR).rgb+texture2D(uMirror,at-stepR).rgb)*.145;',
            'stepR.x=-stepR.x;',
            'reflection+=(texture2D(uMirror,at+stepR).rgb+texture2D(uMirror,at-stepR).rgb)*.145;',
            'float graze=1.-abs(normalize(cameraPosition-vSite).y);',
            'float sheen=.087+.318*pow(graze,2.55);',
            'outgoingLight=mix(outgoingLight,reflection*vec3(1.,.978,.942),sheen*uStrength);',
            '}','#include <opaque_fragment>'].join('\n'));
          return
        }
        source.fragmentShader='uniform sampler2D uMirror; uniform float uStrength; varying vec4 vMirror; varying vec3 vFlat;\n'+source.fragmentShader.replace('#include <opaque_fragment>',[
         'float footprint=length(fwidth(vFlat.xz));',
         'float graze=1.-clamp(abs(dot(normalize(cameraPosition-vFlat),vec3(0.,1.,0.))),0.,1.);',
         'float swell=sin(vFlat.z*2.81+vFlat.x*.51+cos(vFlat.x*.61))*sin(vFlat.z*3.09-vFlat.x*.33);',
         'float ripple=sin(vFlat.z*9.7+vFlat.x*.54+cos(vFlat.z*4.47))*sin(vFlat.z*7.21-vFlat.x*.88);',
         'float wav=.36*swell*(1.-smoothstep(.22,1.02,footprint))+.76*ripple*(1.-smoothstep(.071,.32,footprint));',
         'wav+=.24*sin(vFlat.x*4.+vFlat.z*29.)*(1.-smoothstep(.023,.112,footprint));',
         lake?'vec3 still=mix(outgoingLight*vec3(.68,.83,.86),vec3(.151,.288,.373),.11+.53*pow(graze,2.7))+.014*wav;':'vec3 still=outgoingLight;',
         'vec3 unlitWater=outgoingLight;outgoingLight=still;',
         'if(uStrength>.001){',
         'vec2 uvR=vMirror.xy/max(.001,vMirror.w)*.5+.5;',
         lake?'uvR+=vec2(.00124,.00315)*wav;':'uvR+=vec2(.00022,.00075)*wav;',
         pond?pondWaves:'',
         'vec3 ref=texture2D(uMirror,clamp(uvR,.002,.998)).rgb;',
         runoff?'vec3 body=vec3(.102,.067,.035); ref*=vec3(.94,.68,.43);':
         lake?'vec3 body=unlitWater*vec3(.59,.83,.84);':'vec3 body=unlitWater*vec3(.36,.51,.45);',
         lake?'float blend=.204+.549*pow(graze,2.18);':'float blend=(.29+.61*pow(graze,2.6))*'+(runoff?'.615;':'1.;'),
         pond?pondBed:'',
         'outgoingLight=mix(outgoingLight,mix(body+.011*wav,ref*vec3(.69,.79,.81),blend),uStrength);',
         '}','#include <opaque_fragment>'].join('\n'));
      };
      return {mesh,level,box,focus,strength,layer};
    });
    cache.paint=(r,sc,cam)=>{
      jetLevel.value=photo.spraying?1:0;
      cache.active='';
      for(const o of waters)o.strength.value=0;
      if(cam.position.y>=210)return;
      vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
      viewVolume.setFromProjectionMatrix(vp);
      let active=null,best=Infinity,next=Infinity;
      for(const o of waters){
        if(!o.mesh.visible||!viewVolume.intersectsBox(o.box)||cam.position.y<=o.level+.18)continue;
        if(o.layer==='site-marble'&&(cam.position.y>8.5||o.box.distanceToPoint(cam.position)>9.0))continue;
        const dx=controls.target.x-o.focus[0],dz=controls.target.z-o.focus[1];
        let d=Math.hypot(dx,dz);
        if(selected==='shahe'){
          // When looking across South Lake towards the tall buildings, the
          // camera target can be north of BOTH pools. Give the foreground
          // plane priority according to the portion below the horizon.
          let weight=0;
          for(const v of [-.87,-.60,-.33,-.05]){
            for(const x of [-.73,-.36,0,.36,.73]){
              probe.set(x,v,.5).unproject(cam).sub(cam.position);
              if(probe.y>=-.000001)continue;
              hit.copy(cam.position).addScaledVector(probe,(o.level-cam.position.y)/probe.y);
              const mx=Math.min(hit.x-o.box.min.x,o.box.max.x-hit.x);
              const mz=Math.min(hit.z-o.box.min.z,o.box.max.z-hit.z);
              weight+=THREE.MathUtils.smoothstep(Math.min(mx,mz),-2,2)*(1-.25*v)
            }
          }
          d=.33*d+.67*o.box.distanceToPoint(cam.position)-4.65*weight;
        }
        if(d<best){next=best;best=d;active=o}else next=Math.min(next,d);
      }
      if(!active)return;
      const waterY=active.level;
      const d=Math.hypot(cam.position.x-active.focus[0],cam.position.y,cam.position.z-active.focus[1]);
      const strength=Math.max(0,Math.min(1,active.layer==='site-marble'?(9-active.box.distanceToPoint(cam.position))*.333:1,(410-d)/136,(210-cam.position.y)/79,(cam.position.y-waterY-.18)*2,(next-best)/27));
      if(strength<=.001)return;
      if(!cache.buffer){
        const width=Math.min(1024,Math.max(480,host.clientWidth));
        cache.buffer=new THREE.WebGLRenderTarget(width,Math.round(width*.67),{depthBuffer:true,type:THREE.UnsignedByteType,
          minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,generateMipmaps:false});
        sample.value=cache.buffer.texture;
      }
      plane.constant=-waterY+.006;
      eye.copy(cam.position);eye.y=2*waterY-eye.y;
      cam.getWorldDirection(to);to.y=-to.y;to.add(eye);
      reflected.position.copy(eye);reflected.up.set(0,1,0).applyQuaternion(cam.quaternion);reflected.up.y*=-1;
      reflected.lookAt(to);reflected.near=cam.near;reflected.far=cam.far;
      reflected.projectionMatrix.copy(cam.projectionMatrix);
      reflected.projectionMatrixInverse.copy(cam.projectionMatrixInverse);reflected.updateMatrixWorld();
      matrix.value.multiplyMatrices(reflected.projectionMatrix,reflected.matrixWorldInverse);
      const old=r.getRenderTarget(),prev=r.clippingPlanes,needs=r.shadowMap.needsUpdate;
      // All water samplers reference the same texture. Exclude every active
      // material during the pass so no draw reads its own render attachment.
      const hidden=meshes.filter(o=>o.visible);
      for(const o of hidden)o.visible=false;
      r.clippingPlanes=planes;r.shadowMap.needsUpdate=false;
      try{r.setRenderTarget(cache.buffer);r.clear();r.render(sc,reflected);
        cache.active=active.layer;cache.frames++;active.strength.value=strength;
      }finally{r.setRenderTarget(old);r.clippingPlanes=prev;r.shadowMap.needsUpdate=needs;for(const o of hidden)o.visible=true;}
    };
  }
  let selected='xueyuan',model=null,activeRequest=0,abort=null,radius=800,center=new THREE.Vector3(),cameraTween=null,renderPending=true,toastTimer=0,isBusy=false;
  const loader=new GLTFLoader(),reduceMotion=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const niceBytes=b=>b>=1e6?(b/1e6).toFixed(1)+' MB':Math.round(b/1000)+' KB';
  function toast(text){clearTimeout(toastTimer);$('toast').textContent=text;$('toast').hidden=false;toastTimer=setTimeout(()=>$('toast').hidden=true,5000)}
  let closeLens=null;
  function composeView(){
    const w=host.clientWidth,h=host.clientHeight,card=$('explorer');
    if(!w||!h)return;
    const mobile=w<=650,closed=viewer.classList.contains('compact');
    const padding=closed?0:Math.min(card.offsetWidth/2,w*.185);
    let below=mobile&&!closed?Math.min(55,h*.09):0;
    if(closeLens){
      // Keep the target in the usable part of a portrait viewport. The
      // record can wrap, especially with the location picker or large fonts.
      const margin=mobile&&!closed?Math.min(h*.59,card.offsetTop+card.offsetHeight+8):0;
      const freeWidth=Math.max(166,mobile?w-8:w-(closed?20:card.offsetWidth+78));
      const scale=Math.max(1,h/(h-margin),closeLens.aspect*h/freeWidth);
      const field=2*Math.atan(Math.tan(closeLens.fov*Math.PI/360)*scale)*180/Math.PI;
      camera.fov=Math.min(mobile?111:108,field);
      below=margin*.5;
    }
    camera.setViewOffset(w,h,mobile?0:-padding,-below,w,h);
    camera.updateProjectionMatrix();renderPending=true;
  }
  function onResize(){
    renderer.setSize(host.clientWidth,host.clientHeight,false);
    composeView()
  }
  new ResizeObserver(onResize).observe(host);onResize();
  new ResizeObserver(()=>{
    if(closeLens&&!$('explorer').classList.contains('expanded'))composeView()
  }).observe($('explorer'));
  function disposeModel(obj){if(!obj)return;if(obj===model){releaseWater();photo.end()}obj.traverse(o=>{if(o.isMesh){o.geometry.dispose();for(const m of Array.isArray(o.material)?o.material:[o.material]){for(const key of Object.keys(m)){if(m[key]?.isTexture)m[key].dispose();}m.dispose();}}});scene.remove(obj);renderer.renderLists.dispose();}
  function stopMotion(){
    controls.autoRotate=false;$('auto-rotate').setAttribute('aria-pressed','false');
    cameraTween=null;
    // OrbitControls retains its last angular and pan velocities even after autoRotate=false.
    const t=controls.target.clone(),p=camera.position.clone(),d=controls.enableDamping;
    controls.enableDamping=false;controls.update();controls.target.copy(t);camera.position.copy(p);
    controls.update();controls.enableDamping=d;
  }
  function moveTo(target,position,instant=false){
    atArrival=false;followTD=false;lastHit=null;stopMotion();
    // Allow an explicit upward view under a roof. All other destinations
    // retain the normal ground-level orbit stop, including the arrival view.
    const polar=Math.atan2(Math.hypot(position.x-target.x,position.z-target.z),position.y-target.y);
    const maxPolar=Math.min(Math.PI-.025,Math.max(Math.PI*.79,polar+.009));
    if(instant||reduceMotion){
      controls.maxPolarAngle=maxPolar;
      camera.position.copy(position);controls.target.copy(target);controls.update();
      cameraTween=null;renderPending=true;
    }else{
      controls.maxPolarAngle=Math.max(controls.maxPolarAngle,maxPolar);
      cameraTween={start:performance.now(),from:camera.position.clone(),to:position.clone(),targetFrom:controls.target.clone(),targetTo:target.clone(),maxPolar};
    }
  }
  function loading(title,detail){$('loading').hidden=false;$('loading-title').textContent=title;$('loading-detail').textContent=detail;$('retry').hidden=true;document.querySelector('.loader-mark').hidden=false;$('progress').value=0;$('loading-percent').textContent='0%';}
  async function downloadModel(campus,asset,request,signal,warming){
    const bytes=await window.campusDelivery.read(campus,signal,(loaded,cached,resume)=>{
      if(request!==activeRequest)return;
      const p=Math.round(90*loaded/asset.bytes);
      $('progress').value=p;$('loading-percent').textContent=p+'%';
      $('loading-detail').textContent=cached?'已找到本机缓存':loaded?(resume?'续传中 · ':'')+niceBytes(loaded)+' / '+niceBytes(asset.bytes):'正在连接校园地图…';
    });
    if(request!==activeRequest)throw new DOMException('已切换校区','AbortError');
    $('loading-detail').textContent='正在展开三维模型…';$('progress').value=92;$('loading-percent').textContent='92%';
    const buffer=await decodeCampus(bytes,asset,signal);
    if(request!==activeRequest)throw new DOMException('已切换校区','AbortError');
    warming?.stop();
    performance.mark('campus-decoded');
    $('progress').value=97;$('loading-percent').textContent='97%';$('loading-detail').textContent='正在绘制楼宇与街道…';
    return buffer
  }

  const panel=$('explorer'),mobile=()=>host.clientWidth<=650;
  const v=a=>new THREE.Vector3(...a),byId=id=>data.campuses[selected].items.find(b=>b.id===id);
  let current=null,page='home',cameFrom='home',matching=[],outline=null,showOutline=false,clickStart=null;
  let lastCampus=null,baseSize=null,roofParts=[],roofHidden=false,isWhole=true,atArrival=false;
  function setRoof(hidden){
    roofHidden=!!hidden&&roofParts.length>0;
    for(const part of roofParts)part.visible=!roofHidden;
    photo.setCanopy(!roofHidden);
    const b=$('canopy');b.hidden=!roofParts.length;
    b.setAttribute('aria-pressed',String(roofHidden));
    b.lastElementChild.textContent=roofHidden?'显屋盖':'隐屋盖';
    b.title=roofHidden?'显示中央大屋顶':'隐藏中央大屋顶';
    b.setAttribute('aria-label',b.title);
    renderer.shadowMap.needsUpdate=true;renderPending=true;
  }
  $('canopy').onclick=()=>setRoof(!roofHidden);
  function el(tag,text,klass=''){const e=document.createElement(tag);e.textContent=text;if(klass)e.className=klass;return e}
  let selectedView='',sourceLabel='';
  function locationHash(code=''){
    const path='#'+selected+(current?'/'+encodeURIComponent(current.id):'');
    return current&&code?path+'?view='+encodeURIComponent(code):path
  }
  function markHash(code=''){
    selectedView=code;
    syncPlan(selected);
    const h=locationHash(code);
    $('copy-value').hidden=true;
    if(location.hash!==h){
      const url=new URL(location.href);url.hash=h;
      if(location.protocol!=='file:'){
        url.searchParams.delete('detail');url.searchParams.delete('photo')
      }
      history.replaceState(null,'',location.protocol==='file:'?h:url.href);
    }
  }
  function locationLink(){
    // The fragment keeps all building and lens links on the same cacheable HTML.
    // Do not pass through preview parameters, local paths or an inspection flag.
    const url=new URL('https://jiayang-buaa.github.io/beihang-campus-v5/');
    url.hash=locationHash(selectedView);
    if(current?.td&&tdAt>0)url.searchParams.set('td',tdAt===1?'entry':tdAt===12?'down':tdAt===13?'exit':String(tdAt-1));
    return url.href
  }
  $('copy-location').onclick=async()=>{
    if(!current)return;
    const place=current,link=locationLink(),field=$('copy-value');field.hidden=true;
    try{
      await navigator.clipboard.writeText(link);
      if(place===current)toast(selectedView?(location.protocol==='file:'?'已复制网页版链接，近景以线上版本为准':'已复制近景链接'):'已复制位置链接');
    }catch{
      if(place!==current||link!==locationLink())return;
      field.hidden=false;field.value=link;field.focus();field.select();
      toast(mobile()?'长按链接即可复制':'请复制选中的链接');
    }
  };
  function showPage(name,closed=false){
    photo.setSpray(false);closeLens=null;
    tdBar(name==='record'?current:name==='home'&&landmarkReturn?byId(landmarkReturn.id):null);
    page=name;for(const s of ['home','directory','record'])$(s).hidden=s!==name;
    panel.dataset.page=name;panel.scrollTop=0;
    panel.classList.remove('expanded');$('expand').textContent='展开记录';$('expand').setAttribute('aria-expanded','false');
    fold(closed);
  }
  function fold(value){
    viewer.classList.toggle('compact',value);
    $('hide-panel').setAttribute('aria-expanded',String(!value));
    $('hide-panel').title=value?'展开地标和搜索':'收起面板';
    $('hide-panel').setAttribute('aria-label',$('hide-panel').title);
    panel.inert=value;onResize();
  }
  function clearOutline(){
    if(outline){scene.remove(outline);outline.geometry.dispose();outline.material.dispose();outline=null;}
    showOutline=false;$('pin').setAttribute('aria-pressed','false');$('pin').textContent='标出轮廓';renderPending=true;
  }
  function plotOutline(){
    clearOutline();if(!current?.target)return;
    // Draw a 2D plan projection. Its elevated position is purely for visibility.
    const t=[];
    for(const p of current.foot)for(const r of [p.shell,...(p.holes||[])]){
      for(let k=0;k<r.length;k++){
        const [x,z]=r[k],[X,Z]=r[(k+1)%r.length];
        t.push(x,1.1,z,X,1.1,Z);
      }
    }
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(t,3));
    const m=new THREE.LineBasicMaterial({color:0xffaf26,transparent:true,opacity:1,depthTest:false,depthWrite:false,toneMapped:false});
    outline=new THREE.LineSegments(g,m);outline.renderOrder=1000;scene.add(outline);showOutline=true;
    $('pin').setAttribute('aria-pressed','true');$('pin').textContent='隐藏轮廓';renderPending=true;
  }
  // TD is a physical corridor. The route follows the model's ground axis,
  // and its close-ups use the same local station coordinates as the geometry.
  let tdPlace=null,tdAt=0,followTD=false;
  function tdBar(b){
    const prev=tdPlace;
    tdPlace=b?.td?b:null;
    $('td-nav').hidden=!tdPlace;
    viewer.classList.toggle('has-td',!!tdPlace);
    if(!tdPlace)followTD=false;
    if(!tdPlace||tdPlace===prev)return;
    tdAt=0;
    $('td-station').replaceChildren(...tdPlace.td.poses.map(([label],i)=>new Option(label,String(i))));
    updateTD();
  }
  function updateTD(){
    $('td-station').value=String(tdAt);
    $('td-prev').disabled=tdAt===0;
    $('td-next').disabled=tdAt===tdPlace.td.poses.length-1;
    $('td-next').title=tdAt===0?'查看入口':tdAt===1?'查看第一关':'下一处';
    $('td-strip').style.width=(tdAt/(tdPlace.td.poses.length-1)*100)+'%';
    $('td-say').textContent=tdPlace.td.poses[tdAt][0];
  }
  function tdCamera(b,i,instant=false){
    // On short landscape phones the expanded mobile card covers the course.
    // Leave its reopen button visible, and keep custom camera moves intact.
    if(tdPlace===b&&mobile()&&matchMedia('(max-height:540px) and (orientation:landscape)').matches&&!viewer.classList.contains('compact'))fold(true);
    const [,t,p]=b.td.poses[i],T=v(t),E=v(p);
    const W=host.clientWidth,H=host.clientHeight,wide=W>650,folded=viewer.classList.contains('compact');
    const room=wide?Math.max(260,W-(folded?125:panel.offsetWidth+136)):Math.max(230,W-65);
    if(!i){
      // Fit the far sign and the near gate between the panel and station picker.
      const A=v(b.td.axis[0]),B=v(b.td.axis[1]),along=B.clone().sub(A).normalize();
      const lateral=new THREE.Vector3(-along.z,0,along.x);
      const nav=$('td-nav'),named=viewer.classList.contains('naming');
      const left=wide&&panel.offsetWidth?panel.offsetLeft+panel.offsetWidth+30:12;
      const right=W-(wide?91:54);
      const up=named?(wide?90:68):(!wide&&panel.offsetHeight?panel.offsetTop+panel.offsetHeight+8:16);
      const bottom=nav.offsetHeight?nav.offsetTop-10:H-(named?62:16);
      const aerial=(right-left)/Math.max(100,bottom-up)>1.18;
      const dir=along.clone().multiplyScalar(aerial?-70:-117).addScaledVector(lateral,(aerial?104:37)*(selected==='shahe'?-1:1));
      dir.y=aerial?96:88;dir.normalize();
      const pivot=A.clone().lerp(B,.5),points=[];
      for(const end of [A,B])for(const side of [-4.35,4.35])for(const y of [0,4.45]){
        const q=end.clone().sub(pivot).addScaledVector(lateral,side);q.y=y;points.push(q);
      }
      camera.fov=53;
      const [aim,eye]=fitScene(pivot,dir,points,left,up,right,Math.max(up+75,bottom),aerial?137:145,1500);
      T.copy(aim);E.copy(eye);
    }else{
      const depth=E.distanceTo(T),span=i===1?10.9:i===2?11.8:9.8;
      const vfov=2*Math.atan(span*H/(2*depth*room))*180/Math.PI;
      camera.fov=Math.min(110,Math.max(i===1?53:49,vfov));
    }
    camera.updateProjectionMatrix();isWhole=false;moveTo(T,E,instant);followTD=tdPlace===b;
  }
  function tdGo(i,instant=false){
    if(!tdPlace||isBusy||!model||i<0||i>=tdPlace.td.poses.length)return;
    if(panel.classList.contains('expanded'))setExpanded();
    clearOutline();tdAt=i;updateTD();tdCamera(tdPlace,i,instant)
  }
  $('td-station').onchange=e=>tdGo(Number(e.target.value));
  $('td-prev').onclick=()=>tdGo(tdAt-1);
  $('td-next').onclick=()=>tdGo(tdAt+1);
  $('td-whole').onclick=()=>tdGo(0);

  let previewId=null,landmarkReturn=null;
  function markPreview(id){
    previewId=id||null;
    syncPlan(selected);
    if(page==='home')tdBar(id?byId(id):null);
    for(const row of $('landmarks').children){
      const active=!!id&&row.dataset.id===id;
      row.classList.toggle('is-preview',active);
      row.querySelector('.landmark-view').setAttribute('aria-pressed',String(active));
    }
  }
  function home(restore=false,closed=false){
    const saved=restore===true&&landmarkReturn;
    if(!saved)landmarkReturn=null;
    $('query').value='';$('level').value='';clearOutline();current=null;cameFrom='home';showPage('home',closed);markHash();
    markPreview(saved?saved.id:null);
    landmarkReturn=null;
    if(saved){
      panel.scrollTop=saved.scroll;$('landmarks').scrollLeft=saved.left;
      saved.button.focus({preventScroll:true});
    }
  }
  // Oblique views registered to the three campus screenshots. The reference
  // aspect describes the map itself, excluding the header and footer.
  const entrances={
    xueyuan:{eye:[820.741,271.918,-488.176],aim:[203.275,12,-165.840],aspect:2.286,fov:33.922,narrowAim:[315,13,-95],rise:80,narrowFov:49},
    shahe:{eye:[343.235,197.344,655.918],aim:[-41.262,12,40.507],aspect:3290/1331,fov:29.053,narrowAim:[6,13,98],rise:49,narrowFov:42},
    hangzhou:{eye:[-642.714,267.681,372.829],aim:[-86.461,12,57.521],aspect:2.286,fov:36.930,narrowAim:[-114,13,78],rise:99,narrowFov:55.5}
  };
  function arrival(){
    const shot=entrances[selected];
    const ratio=host.clientWidth/Math.max(host.clientHeight,1);
    const blend=THREE.MathUtils.smoothstep(ratio,.56,1.32);
    const eye=v(shot.eye);
    eye.y+=shot.rise*(1-blend);
    const target=v(shot.narrowAim).lerp(v(shot.aim),blend);
    // Preserve the horizontal framing on laptops. Limit the vertical field
    // on phones so the campus stays large enough to explore.
    const heightScale=Math.max(1,shot.aspect/Math.max(ratio,.1));
    const cap=THREE.MathUtils.lerp(shot.narrowFov,44,blend);
    camera.fov=Math.min(cap,2*Math.atan(Math.tan(shot.fov*Math.PI/360)*heightScale)*180/Math.PI);
    camera.updateProjectionMatrix();
    isWhole=false;moveTo(target,eye,true);atArrival=true;
  }
  function overview(instant=false){
    if(!model)return;
    photo.setSpray(false);
    camera.fov=43;camera.updateProjectionMatrix();
    // Fit the actual perspective projection of all four perimeter corners.
    // Resolve the available rectangle after the panels, including on narrow screens.
    isWhole=true;
    const W=host.clientWidth,H=host.clientHeight;
    const full=viewer.classList.contains('compact');
    const left=mobile()||full?10:panel.offsetLeft+panel.offsetWidth+31,right=W-(viewer.classList.contains('naming')?(mobile()?55:92):(mobile()?12:92));
    const up=viewer.classList.contains('naming')?(mobile()?67:89):(mobile()&&!full?132:23),bottom=H-(viewer.classList.contains('naming')?52:mobile()?80:76);
    const dir=v(mobile()?[.20,1.89,1]:[.49,1.44,1]).normalize();
    const points=[];
    for(const u of [-.5,.5])for(const w of [-.5,.5])for(const h of [-12,30]){
      points.push(v([u*baseSize.x,h-center.y,w*baseSize.z]));
    }
    const [aim,eye]=fitScene(center,dir,points,left,up,right,bottom,radius*.91,radius*11);
    moveTo(aim,eye,instant);
  }
  // A single perspective fit serves both the whole campus and the TD corridor.
  function fitScene(pivot,dir,points,left,up,right,bottom,minD,maxD){
    const ox=host.clientWidth/2-camera.view.offsetX,oy=host.clientHeight/2-camera.view.offsetY;
    const f=host.clientHeight*.5/Math.tan(THREE.MathUtils.degToRad(camera.fov*.5));
    const rt=v([dir.z,0,-dir.x]).normalize(),vert=dir.clone().cross(rt);
    const corners=points.map(q=>[q.dot(rt),q.dot(vert),q.dot(dir)]);
    function space(d){
      let l=-1e6,r=1e6,t=-1e6,b=1e6;
      for(const [x,y,z] of corners){
        const k=(d-z)/f;
        l=Math.max(l,x-k*(right-ox));r=Math.min(r,x-k*(left-ox));
        t=Math.max(t,y+k*(up-oy));b=Math.min(b,y+k*(bottom-oy));
      }
      return {ok:l<r&&t<b,x:(l+r)/2,y:(t+b)/2};
    }
    let a=minD,b=maxD;
    for(let i=0;i<24;i++){const d=(a+b)/2;if(space(d).ok)b=d;else a=d}
    const d=b*1.012,s=space(d);
    const aim=pivot.clone().addScaledVector(rt,s.x).addScaledVector(vert,s.y);
    const eye=aim.clone().addScaledVector(dir,d);
    aim.addScaledVector(dir,(pivot.y-aim.y)/dir.y);
    return [aim,eye];
  }
  function frame(target,eye,instant=false,subject=current){
    if(closeLens){closeLens=null;composeView()}
    camera.fov=43;camera.updateProjectionMatrix();
    isWhole=false;let T=v(target),E=v(eye);
    const openWidth=host.clientWidth-(mobile()?32:panel.offsetWidth+63);
    const wanted=Math.max(1,1.24*host.clientHeight/Math.max(180,openWidth));
    if(subject?.siteLens){
      const lens=subject.siteLens;
      const field=2*Math.atan(Math.tan(lens.fov*Math.PI/360)*Math.max(1,lens.aspect*host.clientHeight/Math.max(225,openWidth)))*180/Math.PI;
      camera.fov=Math.min(106,field);camera.updateProjectionMatrix();moveTo(T,E,instant||E.y<0||camera.position.y<0);return;
    }
    if(subject?.id==='JK101' && Math.abs(E.x-396.24)<.1){
      camera.fov=Math.min(107,2*Math.atan(Math.tan(70.2*Math.PI/360)*Math.max(1,1.35*host.clientHeight/openWidth))*180/Math.PI);
      camera.updateProjectionMatrix();moveTo(T,E,instant);return;
    }
    // Preserve low-angle framing on the museum and both school entrances.
    if(subject?.id==='JK201-E'&&eye[2]>13 && Math.abs(eye[0]+5)<10){
      const span=245;
      const minRange=span*host.clientHeight/(Math.max(195,openWidth)*2*Math.tan(THREE.MathUtils.degToRad(43*.5)));
      if(!mobile()){
        const screenWidth=Math.max(320,openWidth-90);
        const vfov=2*Math.atan(span*host.clientHeight/(2*screenWidth*Math.abs(E.z+144)))*180/Math.PI;
        camera.fov=Math.max(43,Math.min(70,vfov));camera.updateProjectionMatrix();
        if(vfov>70){E.z=Math.min(127,Math.max(E.z,minRange*.685-144));E.y=12;}
      }else{E.set(48,91,152);T.set(-5,18,-109);}
    }
    // Low eye-level presets are inside courtyards. Do not fly through the opposite wall.
    if(E.y-T.y<7){
      if(mobile()){
        const ratio=E.distanceTo(T)<26?1.57:1.29;
        E.sub(T).multiplyScalar(ratio).add(T);E.y=Math.max(1.4,E.y);
      }
    }else{
      const max=mobile()?2.4:1.75;
      E.sub(T).multiplyScalar(Math.min(max,wanted)).add(T);
    }
    moveTo(T,E,instant);
  }
  function locate(b,instant=false){
    if(!b?.target||!model)return;
    if(roofHidden&&b.id==='ROOF')setRoof(false);
    if(b.td){tdBar(b);tdGo(0,instant);return}
    if(b.view){frame(...b.view,instant,b);return;}
    let t=v(b.target);
    let dir=v([.50,1.26,.9]).normalize(),dist=b.distance;
    if(b.id.startsWith('C')&&selected==='hangzhou'){
      // Look towards the gallery through the nearest long side of the canopy.
      dir=v([b.target[0]>0?1:-1,.33,.21]).normalize();dist*=.88;
    }
    frame(t.toArray(),t.clone().addScaledVector(dir,dist).toArray(),instant);
  }
  function topView(){
    if(!model||isBusy)return;
    if(closeLens){closeLens=null;composeView()}
    const aim=controls.target.clone();
    let d=camera.position.distanceTo(aim);isWhole=false;
    const subject=names.picked?.b||current||(page==='home'&&previewId?byId(previewId):null);
    if(subject?.bounds&&!names.picked?.short){
      const [x,z,X,Z]=subject.bounds;
      aim.set((x+X)/2,0,(z+Z)/2);
      const W=host.clientWidth-(mobile()?48:viewer.classList.contains('compact')?95:panel.offsetWidth+113);
      const H=host.clientHeight-(mobile()?224:112);
      d=Math.max((X-x)*host.clientHeight/Math.max(W,170),(Z-z)*host.clientHeight/Math.max(H,170),26)*1.46+subject.top;
    }else if(d>radius*1.65){
      aim.copy(center);d=radius*2.76*Math.max(1,host.clientHeight/(host.clientWidth-(mobile()?30:panel.offsetWidth+70)));
    }
    moveTo(aim,aim.clone().add(v([0,d,d*.031])));
  }
  const exhibits=setupArtwork(THREE,OrbitControls,loader,data.artwork,async id=>{
    if(isBusy)return;
    if(id==='SZ')detail(byId('SH-SZ'),'home',true,true);
    else{
      clearOutline();current=null;showPage('home');markHash();frame([93,7,215],[93,246,343],true);
      toast('教学楼群范围。校歌浮雕的具体墙面待核。');
    }
  });
  // Immediately after a pinch, Chromium can deliver a complete touch to a
  // landmark button but suppress its click. Only handle an unmoved tap here.
  // Swipes stay native, as do mouse and keyboard activation.
  const rail=$('landmarks');
  let railTap=null;
  rail.addEventListener('touchstart',e=>{
    const button=e.target.closest('.landmark-view,.landmark-info'),t=e.touches[0];
    railTap=button&&e.touches.length===1?{button,id:t.identifier,x:t.clientX,y:t.clientY,left:rail.scrollLeft,time:e.timeStamp}:null;
  },{passive:true});
  const tapStayed=(a,t)=>t&&t.identifier===a.id&&Math.hypot(t.clientX-a.x,t.clientY-a.y)<8&&Math.abs(rail.scrollLeft-a.left)<2;
  rail.addEventListener('touchmove',e=>{
    if(railTap&&(e.touches.length!==1||!tapStayed(railTap,e.touches[0])))railTap=null;
  },{passive:true});
  rail.addEventListener('touchcancel',()=>{railTap=null},{passive:true});
  rail.addEventListener('touchend',e=>{
    const a=railTap,t=e.changedTouches[0];railTap=null;
    if(!a||!e.cancelable||e.defaultPrevented||e.touches.length||e.timeStamp-a.time>550||!tapStayed(a,t))return;
    if(!a.button.contains(document.elementFromPoint(t.clientX,t.clientY)))return;
    e.preventDefault(); // suppress a second, synthesized click on the next panel
    a.button.click();
  },{passive:false});
  function interfaceFor(c){
    $('open-study').hidden=c!=='shahe';
    const info=data.campuses[c];
    $('campus-title').textContent=info.title;$('campus-description').textContent=info.description;
    $('count').textContent=info.items.length+' 项';$('where').textContent=info.title;
    document.querySelectorAll('[data-campus]').forEach(b=>{
      const active=b.dataset.campus===c;b.classList.toggle('active',active);b.setAttribute('aria-pressed',String(active));
    });
    document.title=info.title+' · 北航三校区 V5 楼名导览';
    $('landmarks').replaceChildren();previewId=null;landmarkReturn=null;
    info.landmarks.forEach((item,i)=>{
      const row=el('div','','landmark-row');
      row.dataset.id=item.id||'';
      const view=el('button','','landmark-view');
      view.type='button';view.setAttribute('aria-pressed','false');
      view.setAttribute('aria-label','定位到'+item.title);view.title='仅移动镜头';
      view.append(el('span',String(i+1).padStart(2,'0'),'number'),el('span',item.title));
      function fly(){
        if(item.id&&byId(item.id)?.td){tdGo(0);return}
        if(item.id==='ROOF'&&roofHidden)setRoof(false);
        frame(item.target,item.eye,false,item.id?byId(item.id):null);
      }
      view.onclick=()=>{
        if(isBusy||!model)return;
        markPreview(item.id);fly();
      };
      row.append(view);
      if(item.id&&byId(item.id)){
        const more=el('button','↗','landmark-info');
        more.type='button';more.title='查看'+item.title+'详情';
        more.setAttribute('aria-label',more.title);more.setAttribute('aria-controls','record');
        more.onclick=()=>{
          if(isBusy||!model)return;
          const same=previewId===item.id;
          landmarkReturn={id:item.id,scroll:panel.scrollTop,left:$('landmarks').scrollLeft,button:more};
          markPreview(item.id);
          detail(byId(item.id),'home',false);
          if(!same)fly();
        };
        row.append(more);
      }
      $('landmarks').append(row);
    });
    $('level').replaceChildren(new Option('全部依据',''));
    if(info.items.some(b=>b.feature))$('level').add(new Option('校内地标 · '+info.items.filter(b=>b.feature).length,'feature'));
    $('marks').hidden=!info.items.some(b=>b.feature);
    for(const [code,text] of Object.entries(data.levels)){
      let n=info.items.filter(b=>b.level===code).length;
      if(n)$('level').add(new Option(text+' · '+n,code));
    }
    $('query').value='';$('level').value='';$('results').replaceChildren();matching=[];
  }
  function norm(text){
    let s=text.normalize('NFKC').toLowerCase().replace(/[\s_·（）()、.\/-]/gu,'');
    const n='零一二三四五六七八九';
    return s.replace(/[一二三四五六七八九]?十[一二三四五六七八九]?|[一二三四五六七八九]/g,t=>{
      if(!t.includes('十'))return String(n.indexOf(t));
      const [a,b]=t.split('十');return String((a?n.indexOf(a):1)*10+(b?n.indexOf(b):0));
    }).replace(/(\d+)号(?=公寓|楼|宿舍|馆)/g,'$1').replace(/第(?=\d)/g,'');
  }
  function refreshResults(){
    const q=norm($('query').value.trim()),level=$('level').value;
    const items=data.campuses[selected].items;
    matching=items.filter(b=>!level||(level==='feature'?b.feature:b.level===level)).map(b=>{
      const a=[b.id,b.name,b.old,b.status,...b.aliases||[]].map(norm);
      if(b.name.includes('公寓'))a.push(norm(b.name.replace('学生','')),norm(b.name.replace('学生','').replace('公寓','宿舍')));
      const rank=!q?0:a[1]===q ? 0.5 :a.includes(q)?1:a.some(x=>x.startsWith(q))?2:a.some(x=>x.includes(q))?3:0;
      return {b,rank};
    }).filter(x=>!q||x.rank).sort((a,b)=>a.rank-b.rank).map(x=>x.b);
    $('result-count').textContent=matching.length+' / '+items.length+' 项';
    const contents=document.createDocumentFragment();
    const wing=q&&data.campuses[selected].names.find(n=>n.short&&[n.title,...n.aliases].some(t=>norm(t)===q));
    for(const b of matching){
      const row=el('button','','result');row.dataset.id=b.id;
      row.append(el('span',b.name),el('small',b.id+' · '+data.levels[b.level]));
      if(b.id===current?.id)row.setAttribute('aria-current','true');
      if(wing&&wing.id===b.id){row.firstChild.textContent=wing.title;row.lastChild.textContent='定位 ↗';row.onclick=()=>names.jump(wing.key)}
      else row.onclick=()=>detail(b,'directory');contents.append(row);
    }
    const studies=exhibits.addLinks(selected,q,level,contents);
    if(studies)$('result-count').textContent=matching.length+' 项 · 另有 '+studies+' 件独立模型';
    if(!matching.length&&!studies)contents.append(el('p','本校区没有匹配项。可换用旧称、编号，或清除筛选。','empty'));
    $('results').replaceChildren(contents);$('results').scrollTop=0;
  }
  $('marks').onclick=()=>{$('query').value='';$('level').value='feature';directory(false);};
  $('find').addEventListener('click',()=>{ if($('level').value==='feature'){$('level').value='';refreshResults();} });
  let listScroll=0;
  function directory(focus=true){
    const before=current;
    clearOutline();showPage('directory');refreshResults();current=null;markHash();
    if(!focus&&before){$('results').scrollTop=listScroll;$('results').querySelector('[aria-current]')?.focus({preventScroll:true});}
    if(focus){$('query').focus({preventScroll:true});$('query').select();}
  }

  // Deep links can select a view beyond the right edge of the phone strip.
  // Scroll the strip alone. Recentring the page would also move the 3D map.
  function chooseNear(button){
    const strip=$('near');
    for(const other of strip.children)other.removeAttribute('aria-current');
    button.setAttribute('aria-current','true');
    const selector=$('near-choice');
    if(selector){
      selector.value='';
      for(let i=1;i<selector.options.length;i++){
        const b=strip.children[i-1];
        selector.options[i].text=(b===button?'当前 · ':'')+b.textContent
      }
    }
    const show=()=>{
      if(!button.isConnected||!button.hasAttribute('aria-current')||strip.scrollWidth<=strip.clientWidth+1)return;
      const frame=strip.getBoundingClientRect(),rect=button.getBoundingClientRect();
      if(rect.left<frame.left+2||rect.right>frame.right-2)
        strip.scrollLeft+=rect.left-frame.left-(frame.width-rect.width)/2;
    };
    show();requestAnimationFrame(show);
  }
  function museumSelector(b,origin){
    if(selected!=='shahe'||!/^SH-AIR\d{2}$/.test(b.id))return;
    const stops=data.campuses.shahe.items.filter(a=>/^SH-AIR\d{2}$/.test(a.id)).sort((a,b)=>a.id.localeCompare(b.id));
    const pick=el('select','');pick.id='museum-stop';
    pick.setAttribute('aria-label','在沙河馆室外展品间切换');
    pick.add(new Option('换展品','',true,true));pick.options[0].disabled=true;
    pick.add(new Option('看整个室外展区','park'));
    for(const s of stops)pick.add(new Option((s.id===b.id?'当前 · ':'')+s.name,s.id));
    pick.onchange=()=>{
      const all=pick.value==='park',item=byId(all?'SH-AIR01':pick.value);
      if(!item)return;
      const lens=all?item.near?.[0]:item.near?.find(n=>n[3]?.code?.startsWith('refine-obs-park-')&&!['refine-obs-park-lawn','refine-obs-park-south'].includes(n[3].code));
      detail(item,origin,!lens);
      if(lens)$('near').children[item.near.indexOf(lens)]?.click();
      $('museum-stop')?.focus({preventScroll:true});
    };
    $('flags').append(pick);
  }
  function detail(b,origin='home',zoom=true,instant=false,fromLabel=''){
    if(!b||!model||isBusy)return;
    if(names.active)names.set(false);
    if(b.id==='ROOF'&&roofHidden)setRoof(false);
    if(page==='directory')listScroll=$('results').scrollTop;
    clearOutline();current=b;sourceLabel=fromLabel;cameFrom=origin;showPage('record');markHash();
    $('return').textContent=origin==='home'?'‹ 重点地标':'‹ 返回列表';
    $('list').textContent=origin==='home'?'查找建筑':'重点地标';
    $('building').textContent=b.name;$('ref-id').textContent=b.id;
    $('flags').replaceChildren(el('span',data.levels[b.level],b.level));
    if(b.status)$('flags').append(el('span',b.status,'caution'));
    museumSelector(b,origin);
    $('go').hidden=$('pin').hidden=!b.target;
    const near=$('near');near.hidden=!b.near?.length;near.replaceChildren();near.scrollLeft=0;
    for(const [text,target,eye,lens] of b.near||[]){
      let button=el('button',text);button.onclick=()=>{
        markHash(lens?.code||text);
        chooseNear(button);
        clearOutline();if(b.id==='ROOF')setRoof(false);
        if(panel.classList.contains('expanded'))setExpanded();
        if(lens){
          if(photo.active&&typeof lens.dry==='boolean')season(lens.dry);
          photo.setSpray(lens.spray);
          closeLens=lens;composeView();
          isWhole=false;moveTo(v(target),v(eye),eye[1]<0||camera.position.y<0);
        }else frame(target,eye);
      };near.append(button);
    }
    if(near.children.length>6&&!$('museum-stop')){
      const pick=el('select','');pick.id='near-choice';
      pick.setAttribute('aria-label','选择近景');
      pick.add(new Option('选近景','',true,true));pick.options[0].disabled=true;
      for(const [i,b] of Array.from(near.children).entries())pick.add(new Option(b.textContent,String(i)));
      pick.onchange=()=>{if(pick.value!=='')near.children[Number(pick.value)]?.click()};
      $('flags').append(pick)
    }
    let body=$('record-body');body.replaceChildren();
    function item(title,info,klass=''){
      if(!info)return;
      const sec=el('section','',klass);sec.append(el('h3',title),el('p',info));body.append(sec);
    }
    if(b.td)item('沿线设施',b.td.poses.slice(2,12).map(s=>s[0].split(' · ')[1]).join(' → '));
    if(!b.target)item('现状待核','没有足够依据确认独立现存楼体。保留记录，不改变当前视角。','uncertain');
    item('怎么找',b.position);
    if(b.entryInfo)item('门厅与入口',b.entryInfo);
    for(const [heading,text] of b.fieldNotes||[])item(heading,text);
    if(b.id==='SH-SZ'){
      const btn=el('button','看雕塑单体与位置依据','study-result');btn.onclick=()=>exhibits.open(0);body.append(btn);
    }
    if(b.mergedInto&&byId(b.mergedInto)){
      const parent=byId(b.mergedInto);
      const link=el('button','查看对应项 · '+parent.name,'back child-link');
      link.onclick=()=>detail(parent,origin);body.append(link);
    }
    item(b.feature?'外形与细节':'可见立面',b.facade);item('屋顶与庭院',b.roof);
    const dims=[b.floors?b.floors+' 层':'', b.height?b.height+' 米':''].filter(Boolean).join('  /  ');
    if(dims)item('资料中的尺寸 · '+dims,b.dimensions||'数字仅对应资料中可见的部分。');
    item('位置与细节说明',b.limits,'uncertain');
    const sources=el('details','');sources.id='sources';sources.append(el('summary','资料出处 · '+b.sourceIds.length+' 条'));
    sources.append(el('p','点标题联网查看。来自同一网页的观察放在一起，全景可按场景名查找。','source-note'));
    const entries=b.sourceIds.map(k=>[k,data.campuses[selected].sources[k]]);
    // Bring a relevant ground or design view into easy reach ahead of generic indexes.
    const general=new Set(['XY.M','XY.S','XY.M0','XY.O','XY.VR','HZ.M','HZ.M2','HZ.S','SH-26','SH-20','SH-WI','SH-08']);
    entries.sort((a,b)=>Number(general.has(a[0]))-Number(general.has(b[0])));
    for(const [k,s] of entries){
      const a=el('a',s.title+' ↗');a.href=s.url;a.target='_blank';a.rel='noopener noreferrer';
      const row=el('div','','source');
      row.append(a,el('small',s.date),el('p',s.observation));
      for(const other of b.sourceNotes?.[k]||[]){
        const note=data.campuses[selected].sources[other];
        const more=[note.title!==s.title?note.title:'',note.date!==s.date?note.date:''].filter(Boolean).join(' · ');
        if(more)row.append(el('small',more));
        if(note.observation!==s.observation)row.append(el('p',note.observation))
      }
      sources.append(row);
    }
    body.append(sources);if(zoom)locate(b,instant);
  }
  function setExpanded(){
    const yes=panel.classList.toggle('expanded');
    $('expand').textContent=yes?'收起记录':'展开记录';$('expand').setAttribute('aria-expanded',String(yes));
    panel.scrollTop=0;
  }
  // Raycasting only on taps. Ignore trees, vehicles, lamp posts and the selection overlay.
  const ray=new THREE.Raycaster(),ndc=new THREE.Vector2();
  function contains(r,x,z){
    let odd=false;
    for(let i=0,j=r.length-1;i<r.length;j=i++){
      let [a,b]=r[i],[u,w]=r[j];
      if((b>z)!==(w>z)&&x<(u-a)*(z-b)/(w-b)+a)odd=!odd;
    }
    return odd;
  }
  function lookup({x,y,z}){
    const info=data.campuses[selected],picks=[];
    for(const b of info.items){
      if(!b.bounds||b.mergedInto)continue;
      const [a,d,A,D]=b.bounds,margin=1.45;
      if(x<a-margin||x>A+margin||z<d-margin||z>D+margin)continue;
      const inside=(u,w)=>b.foot.some(f=>contains(f.shell,u,w)&&!(f.holes||[]).some(r=>contains(r,u,w)));
      let offset=0;
      if(!inside(x,z)){
        if(![[1,0],[-1,0],[0,-1],[0,1]].some(([u,w])=>inside(x+margin*u,z+margin*w)))continue;
        offset=1;
      }
      if(b.id==='ROOF'&&roofHidden)continue;
      if(b.id==='ROOF'&&y>=25.5&&Math.abs(z)<65)return b;
      if(!b.feature&&y<1.6&&b.top>4&&b.id!=='SH-RES-12-17')continue;
      const t=Math.abs(z),sag=t<66.6?t*t:66.6*(2*t-66.6);
      const high=28+17/(66.6*(385-66.6))*sag;
      const hem=Math.max(0,.86*(Math.abs(x)-78)/6,(17*10/318.4+.60)*(t-192.5)/5);
      const maxRoof=b.id==='ROOF'?(high-hem):0;
      const rank=b.groundKind?(b.groundKind==='courtyard'&&y<1.52?-2:2):b.feature&&offset===0?-2:b.id==='ROOF'?(y>maxRoof-1.8?-1:5):offset;
      picks.push({b,rank});
    }
    picks.sort((a,b)=>a.rank-b.rank||a.b.area-b.b.area);
    return picks[0]?.b;
  }
  let lastHit=null;
  function focusSurface(point){
    const offset=camera.position.clone().sub(point);
    const d=offset.length();if(d<.001)return;
    isWhole=false;
    // Use the actual mesh intersection as the next pivot. The orbit stays
    // outside the clicked face on approach, even for a deep building.
    moveTo(point.clone(),point.clone().addScaledVector(offset,Math.max(controls.minDistance,d*.42)/d));
  }
  function pick(e){
    if(!model||isBusy)return;
    if(names.active&&names.hit(e.clientX,e.clientY)){lastHit=null;return}
    const recent=lastHit;lastHit=null;
    if(recent&&recent.request===activeRequest&&recent.type===e.pointerType&&
       e.timeStamp-recent.time<430&&Math.hypot(e.clientX-recent.x,e.clientY-recent.y)<12){
      focusSurface(recent.pt);return;
    }
    const r=renderer.domElement.getBoundingClientRect();
    ndc.set((e.clientX-r.x)*2/r.width-1,1-(e.clientY-r.y)*2/r.height);
    ray.setFromCamera(ndc,camera);
    const opaque=[];model.traverse(o=>{if(o.visible&&o.isMesh&&!o.isInstancedMesh)opaque.push(o)});
    const hit=ray.intersectObjects(opaque,false)[0];
    if(hit)lastHit={pt:hit.point.clone(),time:e.timeStamp,x:e.clientX,y:e.clientY,type:e.pointerType,request:activeRequest};
    const b=hit&&(roofParts.includes(hit.object)?byId('ROOF'):lookup(hit.point));
    if(names.active){
      lastHit=null;
      if(b){
        const {x,z}=hit.point;
        const choices=new Set(b.foot.filter(f=>f.nameKey&&contains(f.shell,x,z)&&
          !(f.holes||[]).some(r=>contains(r,x,z))).map(f=>f.nameKey));
        names.jump(choices.size===1?[...choices][0]:b.id)
      }
      return
    }
    if(b)detail(b,page==='directory'?'directory':'home',false);
    else if(hit&&hit.point.y>2.5)toast('此处没有单独的定位记录，可按名称查找。');
  }
  renderer.domElement.addEventListener('pointerdown',e=>{
    clickStart=e.isPrimary&&e.button===0?{id:e.pointerId,x:e.clientX,y:e.clientY}:null;
  });
  renderer.domElement.addEventListener('pointercancel',()=>clickStart=null);
  renderer.domElement.addEventListener('pointerup',e=>{
    const p=clickStart;clickStart=null;
    if(p&&p.id===e.pointerId&&Math.hypot(e.clientX-p.x,e.clientY-p.y)<5)pick(e);else lastHit=null;
  });
  const pinVector=new THREE.Vector3();
  let beforeNames=false;
  const names=createNavigation({
    viewer,norm,redraw(){renderPending=true;if(!isBusy)syncPlan(selected)},
    project(labels,w,h){
      const points=[];
      const mat=camera.matrixWorldInverse.elements;
      for(const n of labels){
        if(roofHidden&&n.id==='ROOF')continue;
        const [x,y,z]=n.at;
        if(x*mat[2]+y*mat[6]+z*mat[10]+mat[14]>=-camera.near)continue;
        const t=pinVector.set(x,y+.65,z).project(camera);
        if(t.z>=1||t.z< -1)continue;
        points.push({n,x:(1+t.x)*w/2,y:(1-t.y)*h/2})
      }
      return points
    },
    change(on){
      if(on){
        beforeNames=viewer.classList.contains('compact');
        home(false,true);setRoof(false);overview(true)
      }else fold(beforeNames);
      renderPending=true
    },
    go(n){
      if(n.b.td){tdCamera(n.b,0);return}
      if(n.b.groundKind&&n.b.view){frame(...n.b.view,false,n.b);return}
      const t=v(n.at),[x,z,X,Z]=n.b.bounds||[0,0,32,32];
      if(selected==='hangzhou'&&/^(C\d|HZ-C)/.test(n.id))setRoof(true);
      if(n.id==='ROOF')setRoof(false);
      const w=host.clientWidth,h=host.clientHeight;
      const a=n.wing?64:n.short?83:Math.max(49,X-x);
      const b=n.wing?56:n.short?83:Math.max(43,Z-z);
      const d=Math.max(85,1.26*a*h/Math.max(150,w-111),1.29*b*h/Math.max(155,h-188));
      const offset=v([.08,1.65,.86]).normalize().multiplyScalar(d);
      camera.fov=43;camera.updateProjectionMatrix();isWhole=false;
      moveTo(t,t.clone().add(offset))
    },
    details(n,code){
      names.set(false);detail(n.b,'home',false,false,n.key);
      if(code&&current===n.b){
        const i=n.b.near.findIndex(r=>r[3]?.code===code);
        if(i>=0)$('near').children[i]?.click()
      }
    }
  });
  $('names').onclick=()=>{if(!model||isBusy)return;names.set(!names.active)};
  function fullCampus(){
    if(!model||isBusy)return;
    if(names.active)names.clear();
    home(false,names.active||viewer.classList.contains('compact'));
    setRoof(false);overview()
  }
  function returnToCampus(){
    if(!model||isBusy)return;
    if(names.active)names.set(false);
    home(false,true);setRoof(false);arrival();
  }
  // Block-specific views may identify a wing. A shared doorway, such as
  // the north side of the international building, selects the whole group.
  function syncPlan(c,loadingKey){
    const options=data.campuses[c]?.names;if(!options)return;
    let key=loadingKey??(names.active?names.picked?.key:current?.id||(page==='home'?previewId:''));
    if(!loadingKey&&key&&current?.id===key&&!names.active){
      if(selectedView){
        const hits=options.filter(n=>n.id===key&&n.key!==key&&n.doors?.some(v=>v[1]===selectedView));
        if(hits.length===1)key=hits[0].key
      }else if(sourceLabel)key=sourceLabel
    }
    const place=key&&options.some(n=>n.key===key)?'/'+encodeURIComponent(key):'';
    const href='map.html#'+c+place;
    for(const id of ['plan-link','plan-now']){
      const a=$(id);if(a.getAttribute('href')!==href)a.href=href
    }
  }
  function link(){
    const [hash,options='']=location.hash.slice(1).split('?');
    const [c,...tail]=hash.split('/');
    let i='';try{i=decodeURIComponent(tail.join('/'))}catch{}
    const key=Object.hasOwn(data.campuses,c)?c:'xueyuan';
    if(i){const found=data.campuses[key].items.find(b=>b.id===i||norm(b.name)===norm(i)||(b.aliases||[]).some(n=>norm(n)===norm(i)));if(found)i=found.id;}
    return [key,i,new URLSearchParams(options).get('view')||''];
  }
  function linkedLens(code,photoId=''){
    if(!current?.near||!(code||(selected==='shahe'&&photoId===current.id)))return '';
    const ix=current.near.findIndex(a=>code?(a[3]?.code||a[0])===code:a[0].includes('实拍机位'));
    if(ix<0)return '';
    const [,t,e,lens]=current.near[ix];
    if(!lens){
      frame(t,e,true);
      chooseNear($('near').children[ix]);
      return current.near[ix][0];
    }
    if(photo.active&&typeof lens.dry==='boolean')season(lens.dry);
    photo.setSpray(lens.spray);
    chooseNear($('near').children[ix]);
    closeLens=lens;composeView();
    clearOutline();isWhole=false;moveTo(v(t),v(e),true);
    return lens.code||current.near[ix][0]
  }
  async function loadCampus(campus,building='',refCamera='',refPhoto=''){
    const request=++activeRequest;abort?.abort();abort=new AbortController();cameraTween=null;isBusy=true;
    controls.autoRotate=false;$('auto-rotate').setAttribute('aria-pressed','false');
    stopMotion();
    syncPlan(campus,building||(!lastCampus?new URLSearchParams(location.search).get('names'):'')||'');
    if(building&&names.active)names.set(false);
    {clearOutline();current=null;selected=campus;interfaceFor(campus);showPage('home',true);beforeNames=true;names.load(data.campuses[campus]);}
    selected=campus;
    window.campusViewer={selected:campus,quality:'lite',loaded:false};
    loading('正在载入'+data.campuses[campus].title,'正在准备三维地图…');
    const asset=data.campuses[campus].model;
    let warming;
    try{
      if(!model)warming=preparePrograms(THREE,renderer,scene,camera,photo,campus,abort.signal,glazing,metalDaylight);
      const buffer=await downloadModel(campus,asset,request,abort.signal,warming);if(request!==activeRequest)return;
      if(buffer.byteLength!==asset.rawBytes)throw new Error('模型长度与记录不符');
      const gltf=await loader.parseAsync(buffer,'./assets/models/');
      if(request!==activeRequest){disposeModel(gltf.scene);return;}
      disposeModel(model);model=gltf.scene;model.name=campus;performance.mark('campus-parsed');
      const planting=buildPlanting(THREE);
      const waters=[];let meshCount=0,triangles=0;roofParts=[];photo.begin(campus);
      model.traverse(o=>{if(o.isMesh){
        if(o.material.userData?.layer==='glass')glazing(o.material,campus);
        triangles+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3*(o.isInstancedMesh?o.count:1);
        planting.grow(o);photo.decorate(o);
        if(['metal','bronze'].includes(o.material.userData?.layer))metalDaylight(o.material);
        if(['pool','runoff','site-shahelake','site-lotuswater','site-gardenwater','site-marble'].includes(o.material.userData?.layer))waters.push(o);
        if(o.material.userData?.layer==='canopy'||o.material.name.startsWith('Central_Canopy_'))roofParts.push(o);
        o.castShadow=!o.material.transparent&&o.material.userData?.layer!=='pool';o.receiveShadow=true;meshCount++;
      }});
      model.userData.planting=planting.report;
      installWater(waters);
      scene.add(model);setRoof(false);season(campus==='shahe'&&lastCampus==='shahe'&&photo.drained);renderer.shadowMap.needsUpdate=true;
      const box=new THREE.Box3().setFromObject(model);box.getCenter(center);
      const size=box.getSize(new THREE.Vector3());baseSize=size.clone();
      radius=Math.max(size.x,size.z)*.57;center.y=Math.min(18,size.y*.12);
      camera.far=Math.max(10000,radius*12);camera.updateProjectionMatrix();controls.maxDistance=radius*11;
      isBusy=false;
      if(building&&byId(building)){overview(true);detail(byId(building),'home',true,true)}
      else if(names.active)overview(true);
      else arrival();
      const opened=building?linkedLens(refCamera,refPhoto):'';
      photo.refine();renderer.render(scene,camera);$('progress').value=100;$('loading-percent').textContent='100%';
      $('loading').hidden=true;performance.mark('campus-ready');markHash(opened);lastCampus=campus;
      window.campusViewer={selected:campus,quality:'lite',meshCount,triangles,loaded:true};
      renderPending=true;
    }catch(error){
      if(request!==activeRequest||error.name==='AbortError')return;
      isBusy=false;$('loading-title').textContent='未能载入模型';
      $('loading-detail').textContent='当前网络或设备未能打开三维地图。可重试或先用平面图查楼。';$('retry').hidden=false;
      document.querySelector('.loader-mark').hidden=true;$('loading-percent').textContent='加载中断';console.error(error);
      window.campusViewer={selected:campus,quality:'lite',loaded:false,error:error.message};
      $('retry').onclick=()=>{if(lastCampus!==campus){disposeModel(model);model=null;}loadCampus(campus,building,refCamera,refPhoto)};
    }finally{warming?.release()}
  }

  $('find').onclick=()=>directory();$('query').oninput=$('level').onchange=refreshResults;
  $('query').addEventListener('keydown',e=>{
    if(e.isComposing)return;
    if(e.key==='Enter'&&matching.length){e.preventDefault();$('results').querySelector('button')?.click();}
    if(e.key==='Enter'&&!matching.length)$('results').querySelector('button')?.click();
    if(e.key==='ArrowDown'){$('results').querySelector('button')?.focus();e.preventDefault();}
  });
  $('return').onclick=()=>cameFrom==='directory'?directory(false):home(true);
  $('list').onclick=()=>cameFrom==='directory'?home():directory();
  document.querySelector('.home-link').onclick=home;
  $('hide-panel').onclick=()=>{
    if(names.active){names.set(false);fold(false)}else fold(!viewer.classList.contains('compact'));
    if(model&&!isBusy&&isWhole&&page==='home')overview(true);
  };
  $('expand').onclick=setExpanded;
  $('go').onclick=()=>{
    if(panel.classList.contains('expanded'))setExpanded();
    for(const button of $('near').children)button.removeAttribute('aria-current');
    photo.setSpray(false);closeLens=null;composeView();markHash();clearOutline();locate(current);
  };
  $('refs').onclick=()=>{
    if(mobile()&&!panel.classList.contains('expanded'))setExpanded();
    const sources=$('sources');sources.open=true;
    requestAnimationFrame(()=>{panel.scrollTop=sources.offsetTop-(mobile()?61:17);});
  };
  $('pin').onclick=()=>{if(showOutline)clearOutline();else{if(selected==='hangzhou'&&current.id!=='ROOF'&&/^(C\d|HZ-C)/.test(current.id))setRoof(true);plotOutline();topView()}};
  $('top').onclick=topView;$('reset').onclick=fullCampus;
  document.querySelectorAll('[data-campus]').forEach(b=>b.onclick=()=>{
    if(selected!==b.dataset.campus||!model||isBusy)loadCampus(b.dataset.campus);
    else returnToCampus()
  });
  document.querySelector('.brand').onclick=e=>{e.preventDefault();if(selected==='xueyuan'&&model&&!isBusy){returnToCampus()}else loadCampus('xueyuan')};
  // Wheel notches and the +/- buttons use the same reversible distance
  // scale. Near a detail, a notch covers a larger fraction of the view.
  function zoom(step,event){
    if(isBusy||!model)return;
    lastHit=null;atArrival=false;followTD=false;isWhole=false;stopMotion();
    const delta=camera.position.clone().sub(controls.target),d=delta.length();
    // Match wheel travel across the optical close-up transition.
    const u=Math.log(d/18),edge=Math.log(macroStart/18);
    const t=(u>0?u*1.38:u<edge?edge+(u-edge)*1.35:u)+step;
    const logRadius=t>0?t/1.38:t<edge?edge+(t-edge)/1.35:t;
    const next=THREE.MathUtils.clamp(18*Math.exp(logRadius),controls.minDistance,controls.maxDistance);
    if(Math.abs(next-d)<1e-8)return;
    if(event){
      // Anchor the wheel on the orbit plane beneath the cursor, respecting
      // the asymmetric viewport when the left information panel is open.
      const box=renderer.domElement.getBoundingClientRect();
      ndc.set(2*(event.clientX-box.left)/box.width-1,1-2*(event.clientY-box.top)/box.height);
      camera.updateMatrixWorld(true);ray.setFromCamera(ndc,camera);
      const direction=ray.ray.direction;
      const reach= -d*d/direction.dot(delta);
      const cursor=delta.clone().addScaledVector(direction,reach);
      controls.target.addScaledVector(cursor,1-next*lensAt(d)/(d*lensAt(next)));
    }
    camera.position.copy(controls.target).addScaledVector(delta,next/d);
    controls.update();tuneCamera();renderPending=true;
  }
  // Handle only the wheel here. Touch and middle-button dolly still use
  // OrbitControls, with a gentler pinch curve than discrete wheel clicks.
  renderer.domElement.addEventListener('wheel',e=>{
    if(!controls.enabled||!controls.enableZoom||!model||isBusy||!e.deltaY)return;
    e.preventDefault();e.stopImmediatePropagation();
    const amount=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?100:e.ctrlKey?6:1);
    zoom(THREE.MathUtils.clamp(amount*.0025,-.68,.68),e);
  },{capture:true,passive:false});
  function zoomStep(sign){
    zoom(sign*.40);
  }
  $('zoom-in').onclick=()=>zoomStep(-1);$('zoom-out').onclick=()=>zoomStep(1);
  $('auto-rotate').onclick=()=>{if(!model)return;atArrival=false;isWhole=false;followTD=false;cameraTween=null;controls.autoRotate=!controls.autoRotate;$('auto-rotate').setAttribute('aria-pressed',String(controls.autoRotate));};
  controls.addEventListener('start',()=>{atArrival=false;followTD=false;isWhole=false;cameraTween=null;controls.autoRotate=false;$('auto-rotate').setAttribute('aria-pressed','false')});
  controls.addEventListener('change',()=>{tuneCamera();renderPending=true});
  const about=$('about-dialog');
  $('about-button').onclick=()=>about.showModal();
  about.addEventListener('click',e=>{
    if(e.target===about){const r=about.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)about.close()}
  });
  document.addEventListener('keydown',e=>{
    if(about.open||$('study').open||e.isComposing||isBusy||e.ctrlKey||e.altKey||e.metaKey)return;
    if(e.key==='Escape'){
      e.preventDefault();
      if(names.active)names.set(false);
      else if(viewer.classList.contains('compact'))return;
      else if(page==='record')$('return').click();else if(page==='directory')home();else fold(true);
    }
    if(e.key==='/'&&e.target.tagName!=='INPUT'){e.preventDefault();if(names.active)$('name-query').focus();else directory();}
  });
  renderer.domElement.addEventListener('webglcontextlost',e=>{
    e.preventDefault();abort?.abort();loading('图形资源暂时不足','请关闭其他占用图形资源的页面，再重新载入。');$('retry').hidden=false;$('retry').onclick=()=>location.reload();
  });
  document.addEventListener('visibilitychange',()=>{if(document.hidden)controls.autoRotate=false;else renderPending=true;$('auto-rotate').setAttribute('aria-pressed',String(controls.autoRotate));});
  window.addEventListener('hashchange',()=>{
    const [c,i,view]=link(),old=new URLSearchParams(location.search);
    // Following another building link with the same legacy ?detail= value
    // can be a same-document navigation, so handle it on hash changes too.
    const code=view||old.get('detail')||'',photoId=old.get('photo')||'';
    if(c!==selected||isBusy||!model)loadCampus(c,i,code,photoId);
    else if(byId(i)){detail(byId(i));if(code||photoId)markHash(linkedLens(code,photoId))}else fullCampus()
  });
  function tick(time){
    requestAnimationFrame(tick);if(document.hidden)return;
    if(cameraTween){
      const p=Math.min(1,Math.max(0,(time-cameraTween.start)/490)),t=p*p*(3-2*p);
      camera.position.lerpVectors(cameraTween.from,cameraTween.to,t);controls.target.lerpVectors(cameraTween.targetFrom,cameraTween.targetTo,t);
      if(p===1){controls.maxPolarAngle=cameraTween.maxPolar;cameraTween=null}renderPending=true;
    }
    controls.update();
    const p=camera.position;
    let grade=0;
    if(p.y<1)for(const [x,z,X,Z,floor] of data.campuses[selected].subgrade||[]){
      if(p.x>x&&p.x<X&&p.z>z&&p.z<Z){grade=floor;break}
    }
    const floorY=grade+Math.min(.732,controls.getDistance()*.14);
    if(camera.position.y<floorY){
      controls.target.y+=floorY-camera.position.y;camera.position.y=floorY;renderPending=true;
    }
    if(renderPending||controls.autoRotate){
      if(!window.__cinemaLive)photo.refine();renderer.render(scene,camera);
      const angle=Math.atan2(camera.position.x-controls.target.x,camera.position.z-controls.target.z);
      // The registered north vector in the local XZ plane is (sin α, -cos α).
      const azimuth=angle+THREE.MathUtils.degToRad(data.campuses[selected].north);
      if(names.active&&!isBusy)names.draw();
      $('compass-arrow').style.transform='rotate('+azimuth+'rad)';renderPending=false;
    }
  }
  if(new URLSearchParams(location.search).has('inspect')){
    window.inspectSeason=(flag,spray=false)=>{season(flag);photo.setSpray(spray)};
    window.inspectShare=()=>current?locationLink():null;
    window.inspectWater=()=>({spray:photo.spraying,dry:photo.drained,active:waterCache?.active||'',frames:waterCache?.frames||0,targets:waterCache?.buffer?1:0});
    window.inspectPlanting=()=>model?.userData?.planting;
    window.inspectLens=()=>({zoom:camera.zoom,near:camera.near,minDistance:controls.minDistance,panSpeed:controls.panSpeed,rotateSpeed:controls.rotateSpeed});
    window.inspectPose=(target,eye,fov=43)=>{isWhole=false;cameraTween=null;controls.autoRotate=false;camera.fov=fov;camera.clearViewOffset();camera.updateProjectionMatrix();moveTo(v(target),v(eye),true);controls.update();photo.refine();renderer.render(scene,camera);renderPending=true;};
    window.getPose=()=>[controls.target.toArray(),camera.position.toArray()];
    window.poseReady=()=>!cameraTween&&!isBusy;
    window.projectPoint=(xyz)=>{camera.updateMatrixWorld();let p=v(xyz).project(camera);let r=renderer.domElement.getBoundingClientRect();return [r.left+r.width*(p.x+1)/2,r.top+r.height*(1-p.y)/2,p.z]};
    window.checkPlan=()=>data.campuses[selected].items.map(b=>({id:b.id,foot:b.foot.length,locatable:!!b.target,seen:b.foot.some(p=>p.shell.some((q,j)=>{let a=p.shell[(j+1)%p.shell.length];return lookup({x:(q[0]+a[0])/2,y:b.top,z:(q[1]+a[1])/2})?.id===(b.mergedInto||b.id)}))}));
  }
  new ResizeObserver(()=>{
    if(!model||isBusy)return;
    if(atArrival&&!names.active)arrival();
    else if(isWhole&&!current&&page==='home')overview(true);
    else if(followTD&&tdPlace&&!names.active&&!controls.autoRotate)tdCamera(tdPlace,tdAt,true);
  }).observe(host);
  requestAnimationFrame(tick);
  const [c,i,view]=link(), startParams=new URLSearchParams(location.search),study=startParams.get('study');
  loadCampus(c,i,view||startParams.get('detail')||'',startParams.get('photo')||'').then(()=>{
    // A study has no presumed campus position. Keep the navigation hash on
    // the whole campus and never use the spacecraft's lawn as a placeholder.
    const params=new URLSearchParams(location.search);
    if(tdPlace&&params.has('td')){
      const value=params.get('td'),slot=({entry:1,down:12,exit:13})[value]||(/^(?:[1-9]|10)$/.test(value)?Number(value)+1:0);
      tdGo(slot,true)
    }
    if(!study&&!i&&selected===c&&model&&!isBusy&&params.has('names')){names.set(true);const key=params.get('names');if(key&&key!=='1')names.jump(key)}
    if(!study||i||c!=='shahe'||selected!==c||isBusy||!model)return;
    const ix=data.artwork.findIndex(a=>a.id===study);
    if(ix>=0)exhibits.open(ix);
  });
}
