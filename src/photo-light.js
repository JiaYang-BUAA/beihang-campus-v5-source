// Local site materials. No photographs, billboards or remote assets.
// Each finish is attached to a distinct mesh in the GLB and remains movable in 3D.
export function createPhotoLighting(THREE,renderer,scene,camera,sun,hemi,fill,sky){
 const dry={value:0},canopy={value:1};
 const saved={sky:sky.material.fragmentShader};
 const common=[
 'varying vec3 vSite;',
 'uniform float uAutumn;',
 'float siteHash(vec2 p){vec3 h=fract(p.xyx*vec3(.1031,.1030,.0973));h+=dot(h,h.yzx+33.33);return fract((h.x+h.y)*h.z);}',
 'float grain(vec2 p){vec2 a=floor(p),t=fract(p);t=t*t*(3.-2.*t);return mix(mix(siteHash(a),siteHash(a+vec2(1.,0.)),t.x),mix(siteHash(a+vec2(0.,1.)),siteHash(a+1.),t.x),t.y);}',
 'float siteGrid(vec2 p,float w){vec2 aa=max(fwidth(p),vec2(.0001));vec2 d=abs(fract(p-.5)-.5);vec2 g=clamp((w+aa*.5-d)/aa,0.,1.)*min(vec2(1.),w*2./aa);return max(g.x,g.y);}'
 ].join('\n')+'\n';
 const finishes={
 'site-granite':[
 'vec2 p=vec2(vSite.x+vSite.z*.491,vSite.y-vSite.z*.347);',
 'float d=length(fwidth(p));',
 'float rough=(grain(p*5.91)-.5)*.17;',
 'rough+=(1.-smoothstep(.015,.067,d))*(grain(p*23.8)-.5)*.26;',
 'rough+=(1.-smoothstep(.002,.019,d))*(grain(p*95.7)-.5)*.49;',
 'diffuseColor.rgb*=vec3(1.+rough,1.+rough*.97,1.+rough*.94);'
 ].join('\n'),
 fronds:[
 'float wood=1.-step(.032,vMapUv.x);',
 'float spot=grain(vSite.xz*.22+vSite.yy*.19);',
 'float warmth=.63+.50*spot;',
 'vec3 skin=diffuseColor.rgb*(.87+.25*grain(vSite.xz*7.+vSite.yy*.15));',
 'vec3 green=diffuseColor.rgb*vec3(.724,.832,1.23)*warmth;',
 'vec3 gold=vec3(1.14,.42,.084)*diffuseColor.g*1.82*(.65+.8*spot);',
 'diffuseColor.rgb=mix(mix(green,gold,uAutumn),skin,wood);'
 ].join('\n'),
 swale:[
 'diffuseColor.rgb*=vec3(.982,1.035,1.39)*(.78+.36*grain(vSite.xz*.89));',
 'diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.79,.958,.65),uAutumn*.85);'
 ].join('\n'),
 bark:[
 'vec2 line=vec2(vSite.x*.697+vSite.z*.717,vSite.y*.303);',
 'float width=length(fwidth(line));',
 'float band=grain(line*vec2(18.,4.))-.5;',
 'float lines=grain(line*vec2(61.,13.))-.5;',
 'float barkSpot=grain(vSite.zy*2.+vSite.xx*.98);',
 'vec3 bark=mix(vec3(.099,.073,.047),vec3(.251,.205,.148),barkSpot);',
 'vec3 paint=mix(bark,vec3(.49,.477,.411),.76);',
 'float heel=1.-smoothstep(1.178,1.24,vSite.y-.096*barkSpot);',
 'diffuseColor.rgb=mix(bark,paint,heel)*(.93+.49*band+(1.-smoothstep(.017,.12,width))*.51*lines);'
 ].join('\n'),
 stonewall:[
 'vec3 N=abs(inverseTransformDirection(normalize(vNormal),viewMatrix));',
 'vec2 uv=N.y>.8?vSite.xz:(N.x>N.z?vSite.zy:vSite.xy);',
 'float fade=1.-smoothstep(.025,.29,length(fwidth(uv)));',
 'float shade=(grain(uv*vec2(.59,1.72))-.5)*.087+fade*(grain(uv*vec2(4.,15.))-.5)*.119;',
 'shade+=fade*(grain(uv*27.)-.5)*.107+(grain(uv*3.7)-.5)*.054;',
 'shade+=(siteHash(floor(uv*vec2(1.3,.87)))-.5)*.043;',
 'diffuseColor.rgb*=1.+shade;'
 ].join('\n'),
 asphalt:[
 'vec2 uv=vSite.xz;float fog=1.-smoothstep(.016,.11,length(fwidth(uv)));',
 'float grit=siteHash(floor(uv*177.))-.5;float h=grain(uv*7.59)-.5;',
 'diffuseColor.rgb*=1.+fog*(.46*grit+.24*(grain(uv*57.)-.5))+.12*h+.117*(grain(uv*.75)-.5);'
 ].join('\n'),
 pavement:[
 'vec2 uv=vSite.xz;float d=length(fwidth(uv));',
 'vec2 q=uv*vec2(.84,1.35);q.x+=.5*mod(floor(q.y),2.);',
 'float j=siteGrid(q,.005);float val=(siteHash(floor(q))-.5)*.092;',
 'val+=.084*(grain(uv*57.)-.5)*(1.-smoothstep(.013,.14,d));',
 'diffuseColor.rgb*=(1.+val-.44*j);'
 ].join('\n'),
 'site-walk':[
  'vec2 uv=vSite.xz;float d=length(fwidth(uv));',
  'float coarse=(grain(uv*.89)-.5)*.083;',
  'float stone=(grain(uv*28.)-.5)*.21*(1.-smoothstep(.014,.134,d));',
  'float grit=(siteHash(floor(uv*126.))-.5)*.199*(1.-smoothstep(.005,.049,d));',
  'diffuseColor.rgb*=.973+coarse+stone+grit;'
 ].join('\n'),
 'site-hedge':[
  'vec2 uv=vSite.xz+vSite.yy*vec2(.638,1.324);',
  'float unit=length(fwidth(uv));',
  'float foliage=grain(uv*5.6)*.35+grain(uv*37.)*.65;',
  'diffuseColor.rgb*=.942+.335*(grain(uv*1.84)-.5)+1.34*(foliage-.5)*(1.-smoothstep(.044,.3,unit));'
 ].join('\n'),
 'site-shaw':[
  // Narrow aluminium panel scores imitate the old brick finish. Integrate
  // each line over its pixel footprint so an orbit does not cause moiré.
  'vec3 n=abs(inverseTransformDirection(normalize(vNormal),viewMatrix));',
  'vec2 uv=vec2(n.x>n.z?vSite.z:vSite.x,vSite.y);',
  'vec2 t=uv*vec2(2.811,6.137);',
  'float edge=siteGrid(t,.023);',
  'float fade=1.-smoothstep(.21,.88,max(fwidth(t.x),fwidth(t.y)));',
  'float fleck=siteHash(floor(t))-.5;',
  'diffuseColor.rgb*=1.+fade*(.073*fleck-.419*edge)+.039*(grain(uv*.76)-.5);'
 ].join('\n'),
 'site-greybrick':[
  // Continuous, staggered mortar filtered in screen space. Thin geometric
  // seams previously produced moving bands across a far-away brick face.
  'vec3 unitN=abs(inverseTransformDirection(normalize(vNormal),viewMatrix));',
  'vec2 grid=vec2(unitN.x>unitN.z?vSite.z:vSite.x,vSite.y)*vec2(3.39,9.91);',
  'vec2 span=max(fwidth(grid),vec2(.0001));',
  'vec2 stagger=grid+vec2(.5*mod(floor(grid.y),2.),0.);',
  'vec2 rim=abs(fract(stagger-.5)-.5);',
  'vec2 joint=1.-smoothstep(vec2(.014,.042)-span*.58,vec2(.014,.042)+span*.58,rim);',
  'float fadeBrick=1.-smoothstep(.29,.96,max(span.x,span.y));',
  'float shadeBrick=siteHash(floor(stagger))-.5;',
  'float clay=grain(grid*.31)-.5;',
  'float worn=fadeBrick*(.142*shadeBrick+.127*max(joint.x,joint.y));',
  'diffuseColor.rgb*=1.+worn+.081*clay*(1.-smoothstep(.31,3.,max(span.x,span.y)));'
 ].join('\n'),
 tileWall:[
 'vec3 northAxis=abs(inverseTransformDirection(normalize(vNormal),viewMatrix));',
 'vec2 uv=northAxis.x>northAxis.z?vSite.zy:vSite.xy;',
 'float band=siteGrid(uv*vec2(13.,4.13),.028);',
 'float chip=siteHash(floor(uv*vec2(13.,4.13)));',
 'float fine=1.-smoothstep(.02,.119,length(fwidth(uv)));',
 'diffuseColor.rgb*=1.+fine*((chip-.5)*.072-.41*band);'
 ].join('\n'),
 road:[
 'vec2 uv=vSite.xz;float nearSkid=1.-smoothstep(.018,.16,length(fwidth(uv)));',
 'float grit=siteHash(floor(uv*131.))-.5;float h=grain(uv*4.1)-.5;',
 'diffuseColor.rgb*=.756+nearSkid*(.245*grit+.27*(grain(uv*35.)-.5))+.128*h+.135*(grain(uv*.44)-.5);'
 ].join('\n'),
 facadeTile:[
 'vec3 nw=abs(inverseTransformDirection(normalize(vNormal),viewMatrix));',
 'vec2 uv=nw.y>.79?vSite.xz:(nw.x>nw.z?vSite.zy:vSite.xy);',
 'vec2 tile=uv*vec2(.77,.8333333);',
 'float j=siteGrid(tile,.008);float val=(siteHash(floor(tile))-.5)*.062;',
 'diffuseColor.rgb*=(1.+val-.44*j);'
 ].join('\n'),
 grass:[
 'vec2 uv=vSite.xz;float sm=length(fwidth(uv));',
 'float m=grain(uv*.126)-.5;float clump=grain(uv*1.5)-.5;',
 'float flecks=(grain(uv*8.49)-.5)*(1.-smoothstep(.066,.411,sm));',
 'float blade=(grain(vec2(uv.x+uv.y*.4,uv.y)*vec2(67.,26.))-.5)*(1.-smoothstep(.008,.099,sm));',
 'vec3 grassColour=mix(diffuseColor.rgb,vec3(.132,.258,.068),.332);',
 'vec3 dryTip=grassColour*vec3(1.+m*.47+clump*.23,1.+m*.22,1.-m*.29);',
 'diffuseColor.rgb=dryTip*(.906+.28*clump+.52*flecks+.74*blade);',
 'diffuseColor.rgb*=mix(vec3(.964,1.,.93),vec3(1.58,.876,.593),uAutumn*.81);'
 ].join('\n'),
 basin:[
 // Unequal rounded pebbles in world coordinates. Elliptical lighting, a small contact shadow
 // and a second scale of roughness keep the bed continuous at eye height and in overhead views.
 'vec2 uv=vSite.xz*vec2(6.26,6.88);mat2 turn=mat2(.972,.235,-.235,.972);uv=turn*uv;',
 'vec2 b=floor(uv),f=fract(uv),best=vec2(0.);float d0=30.,d1=30.,value=.0;',
 'for(int k=-1;k<=1;k++){ for(int l=-1;l<=1;l++){',
 'vec2 s=vec2(float(k),float(l));vec2 c=b+s;vec2 dd=f-s-vec2(.13)-.74*vec2(siteHash(c),siteHash(c+57.));',
 'float h=dot(dd,dd);if(h<d0){d1=d0;d0=h;best=dd;value=siteHash(c+333.);}else d1=min(d1,h);}}',
 'float proximity=smoothstep(.004,.218,d1-d0);float r=clamp(sqrt(d0)*1.81,0.,1.);',
 'float shine=max(0.,dot(normalize(vec3(best*1.85,sqrt(max(.01,1.-r*r)))),normalize(vec3(-.68,.48,.78))));',
 'float lit=(.56+1.05*shine+.18*(1.-r))*(.59+.41*proximity)*(.68+.91*value);',
 'vec3 hue=mix(vec3(.69,.61,.59),vec3(1.39,1.1,.925),siteHash(floor(uv-best)+122.));',
 'float fade=1.-smoothstep(1.4,6.65,length(fwidth(uv)));',
 'diffuseColor.rgb*=mix(vec3(.87),hue*lit*vec3(1.42,1.31,1.32),fade);'
 ].join('\n'),
 trees:[
 'float branch=step(diffuseColor.g,diffuseColor.r*1.08);',
 'float v=grain(vSite.xz*.42+vSite.yy*.142)*.55+grain(vSite.xy*1.41)*.28+siteHash(floor(vSite.zx*4.))*.17;',
 'float m=clamp((v-.162)*1.53,0.,1.);',
 'vec3 leaf=mix(vec3(.072,.007,.003),vec3(.91,.315,.024),m)*clamp(.57+diffuseColor.g*2.15,.51,1.24);',
 'vec3 bark=mix(diffuseColor.rgb,vec3(.6,.527,.41),1.-smoothstep(1.72,2.14,vSite.y));',
 'vec3 green=diffuseColor.rgb*vec3(1.26,1.14,1.24);',
 'float dapple=grain(vSite.xy*10.4+vSite.zz*7.2)*.86+grain(vSite.zy*23.)*.42; diffuseColor.rgb=mix(mix(green,leaf,uAutumn)*(.54+.63*dapple),bark,branch);'
 ].join('\n'),
 survey:[
 // Very subtle material variation for the unclassified solid stone and paving batch.
 'vec3 N=abs(inverseTransformDirection(normalize(vNormal),viewMatrix));',
 'vec2 uv=N.y>.75?vSite.xz:(N.x>N.z?vSite.zy:vSite.xy);',
 'float bright=smoothstep(.16,.34,diffuseColor.r);',
 'float tame=1.-smoothstep(.055,.43,length(fwidth(uv)));',
 'diffuseColor.rgb*=1.+bright*tame*(.058*(grain(uv*12.9)-.5)+.055*(grain(uv*vec2(1.35,3.57))-.5));'
 ].join('\n')
 };
 let linkedGlass=[],jets=[];
 let panes=null,pass=null,rails=[],wet=[],campus='',current=false,modeDry=false,drawFacade=null;
 const mirrorUniforms={uBuff:{value:null},uFMat:{value:new THREE.Matrix4()},uFace:{value:0}};
 sky.material.uniforms.uAutumn=dry;
 sky.material.fragmentShader='uniform float uAutumn;\n'+saved.sky.replace('float g=pow(',[
  'float alt=clamp(d.y*1.49+.172,0.,1.);',
  'vec3 frost=mix(vec3(.158,.407,.943),vec3(.022,.109,.507),pow(alt,.856));',
  'col=mix(col,frost,uAutumn);',
  'float g=pow('].join('\n'));
 sky.material.needsUpdate=true;
 function define(mat,tag,edit,light=''){
   mat.onBeforeCompile=s=>{
    s.uniforms.uAutumn=dry;
    if(tag==='site-courtglass')s.uniforms.uCanopy=canopy;
    if(tag==='mirrorpanel'||tag==='site-porch')Object.assign(s.uniforms,mirrorUniforms);
    if(tag==='returnGlass')Object.assign(s.uniforms,court);
    s.vertexShader='varying vec3 vSite;\n'+s.vertexShader.replace('#include <project_vertex>',[
     '#include <project_vertex>','vec4 site=vec4(transformed,1.);',
     '#ifdef USE_INSTANCING','site=instanceMatrix*site;','#endif','vSite=(modelMatrix*site).xyz;'].join('\n'));
    const vary=tag==='site-courtglass'?'uniform float uCanopy;\n':tag==='returnGlass'?returnVars:(tag==='mirrorpanel'||tag==='site-porch')?'uniform sampler2D uBuff;uniform mat4 uFMat;uniform float uFace;\n':'';
    s.fragmentShader=common+vary+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+edit)
     .replace('#include <opaque_fragment>',light+'\n#include <opaque_fragment>');
   };
   mat.customProgramCacheKey=()=>'campus-surface-5-'+campus+'-'+tag;
 }
 // Two narrow return walls on the upper D court face each other. Their
 // reflection planes are perpendicular to the main curtain wall. Build only
 // near D, sample the actual opposite wall through the cut, and dispose by campus.
 let courtEnabled=false,returns=[];
 const court={uWear:{value:0},uWest:{value:null},uEast:{value:null},uWMatrix:{value:new THREE.Matrix4()},uEMatrix:{value:new THREE.Matrix4()}};
 const returnVars='uniform sampler2D uWest;uniform sampler2D uEast;uniform float uWear;uniform mat4 uWMatrix;uniform mat4 uEMatrix;\n';
 function setupD(mat){
  const daylight=mat.onBeforeCompile;
  define(mat,'returnGlass','',[
   'if(abs(vSite.x-387.5)<112.&&vSite.z>50.0&&vSite.z<229.){',
   ' float lumaD=dot(outgoingLight,vec3(.26,.62,.12));',
   ' outgoingLight=mix(outgoingLight,vec3(lumaD),.34);',
   ' if(uWear>.001&&abs(abs(vSite.x-387.5)-12.124)<.003&&vSite.z>196.22&&vSite.z<209.2&&vSite.y>13.){',
   '  bool westD=vSite.x<387.5;',
   '  vec4 dd=(westD?uWMatrix:uEMatrix)*vec4(vSite,1.);',
   '  vec2 st=dd.xy/max(.00001,dd.w)*.5+.5;',
   '  float trim=min(min(st.x,1.-st.x),min(st.y,1.-st.y));',
   '  float wobble=(siteHash(floor(vSite.zy*vec2(.76,.88)))-.5)*.00094;',
   '  vec2 ct=clamp(st+vec2(wobble,wobble*.45),.001,.999);',
   '  vec3 mD=westD?texture2D(uWest,ct).rgb:texture2D(uEast,ct).rgb;',
   '  float fD=.36+.17*pow(1.-abs(normalize(cameraPosition-vSite).x),2.);',
   '  vec3 glazing=mD*vec3(.57,.62,.65)+diffuseColor.rgb*.25;',
   '  outgoingLight=mix(outgoingLight,glazing,uWear*smoothstep(.0,.024,trim)*(.48+fD));',
   ' }',
   '}'
  ].join('\n'));
  const reflected=mat.onBeforeCompile;
  mat.onBeforeCompile=(s,r)=>{daylight.call(mat,s,r);reflected.call(mat,s,r)}
 }
 function reflectCourt(){
  if(!courtEnabled)return;
  const p=camera.position;
  court.uWear.value=0;
  if(p.y<11||p.y>55||p.z<166||p.z>212||p.x<375.45||p.x>399.55)return;
  if(!returns.length){
   const w=Math.min(1152,Math.max(512,hostWidth()));
   returns=[[375.376,1,court.uWMatrix],[399.624,-1,court.uEMatrix]].map(([x,n,m])=>({
     x,m,clip:[new THREE.Plane(new THREE.Vector3(n,0,0),-n*x-.143)],
     rc:new THREE.PerspectiveCamera(),tex:new THREE.WebGLRenderTarget(w,Math.round(w*.71),{depthBuffer:true,generateMipmaps:false})
   }));
  }
  const fr=new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
  if(!returns.some(o=>fr.intersectsBox(new THREE.Box3(new THREE.Vector3(o.x,13.,196.25),new THREE.Vector3(o.x,45.7,209.12)))))return;
  const old=renderer.getRenderTarget(),planes=renderer.clippingPlanes,need=renderer.shadowMap.needsUpdate;
  court.uWest.value=court.uEast.value=null;
  const dl=camera.getWorldDirection(new THREE.Vector3());dl.x*=-1;
  try{
   renderer.shadowMap.needsUpdate=false;
   for(const {x,m,clip,rc,tex} of returns){
    rc.position.copy(p);rc.position.x=2*x-p.x;
    rc.up.set(0,1,0).applyQuaternion(camera.quaternion);rc.up.x*=-1;
    rc.lookAt(rc.position.clone().add(dl));rc.near=camera.near;rc.far=camera.far;
    rc.projectionMatrix.copy(camera.projectionMatrix);rc.projectionMatrixInverse.copy(camera.projectionMatrixInverse);rc.updateMatrixWorld();
    m.value.multiplyMatrices(rc.projectionMatrix,rc.matrixWorldInverse);
    renderer.clippingPlanes=clip;renderer.setRenderTarget(tex);renderer.clear();renderer.render(scene,rc)
   }
  }finally{renderer.setRenderTarget(old);renderer.clippingPlanes=planes;renderer.shadowMap.needsUpdate=need}
  court.uWest.value=returns[0].tex.texture;court.uEast.value=returns[1].tex.texture;
  court.uWear.value=THREE.MathUtils.smoothstep(p.z,166,189)*THREE.MathUtils.smoothstep(p.y,11,21);
 }
 function installFacade(mesh){
   const width=Math.min(1536,Math.max(864,hostWidth()));
   const tex=new THREE.WebGLRenderTarget(width,Math.round(width*.67),{depthBuffer:true,type:THREE.UnsignedByteType,
     minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,generateMipmaps:false});
   const rc=new THREE.PerspectiveCamera(),eye=new THREE.Vector3(),look=new THREE.Vector3(),up=new THREE.Vector3();
   const north=campus==='xueyuan',faceDir=north?-1:1;
   const z=north?204.257:-144.19,clip=[new THREE.Plane(new THREE.Vector3(0,0,faceDir),-faceDir*z-.53)];
   meshFocus.set(...(north?[387.5,22,204.257]:[-5,25,-144]));
   mirrorUniforms.uBuff.value=tex.texture;
   panes=mesh;pass=tex;
   define(mesh.material,'mirrorpanel','',[
    'vec4 ndc=uFMat*vec4(vSite,1.); vec2 uv=ndc.xy/max(ndc.w,.0001)*.5+.5;',
    'float b=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));',
    'float w=uFace*smoothstep(.0,.037,b);',
    'float offset=(siteHash(floor(vSite.xy*vec2(1.37,.92)))-.5)*.00165;',
    'vec3 r=texture2D(uBuff,clamp(uv+vec2(offset,offset*.3),.001,.999)).rgb;',
    'float panelMask=1.-step(15.59,abs(vSite.x+5.));',
    'vec3 base=diffuseColor.rgb*vec3(.891,.98,1.03);',
    'vec3 skyTint=vec3(.245,.605,1.18)*(.75+base.g);',
    'vec3 reflectColour=r*vec3(.62,.84,1.10)+skyTint*clamp(r.b*.379,.001,.58);',
    'float strength=mix(.46,.29,panelMask);',
    // Convert display-referred pane medians to the renderer light domain. Reflections
    // remain a live contribution and grow towards glancing views and summer mode.
    'mat3 ai=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777);',
    'mat3 ao=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);',
    'vec3 q=clamp(inverse(ao)*diffuseColor.rgb,vec3(.001),vec3(.935));',
    'vec3 vA=1.-.983729*q;vec3 vB=.0245786-.432951*q;vec3 vC=-.000090537-.238081*q;',
    'vec3 linearChip=clamp(inverse(ai)*((sqrt(max(vec3(.0),vB*vB-4.*vA*vC))-vB)/(2.*vA))*.525,vec3(.003),vec3(2.3));',
    'float grazing=1.-abs(normalize(cameraPosition-vSite).z);',
    'float weight=clamp(.64+.28*uAutumn-.77*pow(grazing,1.43),.11,.94);',
    'vec3 plate=mix(base*mix(.38,.535,panelMask)+reflectColour*strength,linearChip,weight);',
    north?'outgoingLight=mix(outgoingLight,base*vec3(.25,.43,.64)+r*vec3(.316,.475,.69),w);':
    'outgoingLight=mix(outgoingLight,plate,w);'
   ].join('\n'));
   drawFacade=(r,sc,cam)=>{
    if(cam!==camera||!mesh.visible)return;
    const a=THREE.MathUtils.clamp(((cam.position.z-z)*faceDir-2)/9,0,1)*THREE.MathUtils.clamp((210-cam.position.y)/73,0,1)*THREE.MathUtils.clamp((465-cam.position.distanceTo(meshFocus))/156,0,1);
    mirrorUniforms.uFace.value=a;if(a<.002)return;
    eye.copy(cam.position);eye.z=2*z-cam.position.z;
    cam.getWorldDirection(look);look.z=-look.z;look.add(eye);
    up.set(0,1,0).applyQuaternion(cam.quaternion);up.z=-up.z;
    rc.position.copy(eye);rc.up.copy(up);rc.lookAt(look);rc.near=cam.near;rc.far=cam.far;
    rc.projectionMatrix.copy(cam.projectionMatrix);rc.projectionMatrixInverse.copy(cam.projectionMatrixInverse);rc.updateMatrixWorld();
    mirrorUniforms.uFMat.value.multiplyMatrices(rc.projectionMatrix,rc.matrixWorldInverse);
    const old=r.getRenderTarget(),planes=r.clippingPlanes,need=r.shadowMap.needsUpdate;
    for(const glass of linkedGlass)glass.visible=false;
    mesh.visible=false;r.clippingPlanes=clip;r.shadowMap.needsUpdate=false;
    try{r.setRenderTarget(tex);r.clear();r.render(sc,rc)}
    finally{r.setRenderTarget(old);r.clippingPlanes=planes;r.shadowMap.needsUpdate=need;mesh.visible=true;for(const glass of linkedGlass)glass.visible=true}
   };
 }
 function hostWidth(){return renderer.domElement.clientWidth||window.innerWidth}
 const meshFocus=new THREE.Vector3(-5,25,-144);
 function defaults(){
   const active=current&&campus==='shahe',m=active&&modeDry;
   dry.value=m?1:0;
   for(const f of rails)f.visible=m;
   for(const f of wet)f.visible=!m;
   sun.target.position.set(0,0,0);
   if(current){
    sun.position.set(...(campus==='shahe'?[-604,688,492]:campus==='xueyuan'?[545,721,-445]:[570,864,578]));
    sun.intensity=m?4.01:(campus==='shahe'?3.32:2.83);sun.color.set(m?0xfff0df:0xfff2db);
    hemi.intensity=m?.89:1.51;fill.intensity=m?.31:.51;
    fill.position.set(...(campus==='xueyuan'?[-490,304,159]:[481,396,235]));
    renderer.toneMappingExposure=m?1.143:1.049;
   }else{
    sun.position.set(570,920,510);sun.color.set(0xfff1d8);sun.intensity=2.52;
    fill.intensity=.50;fill.position.set(500,450,-500);hemi.intensity=1.60;
    renderer.toneMappingExposure=.99;
   }
   renderer.shadowMap.needsUpdate=true;prior='';
 }
 let prior='';
 function refine(){
   // Refocus the shadow map on the part visible at walking distance. No animated shader loop.
   const p=camera.position;let key='',ft=[0,0,0],extent=873;
   if(current&&p.y<111){
    if(campus==='xueyuan'&&p.x>209&&p.x<267&&p.z>-68&&p.z<19&&p.y<68){
     key='history';ft=[239,9,-43];extent=53;
    }else if(campus==='xueyuan'&&p.x>120&&p.x<476&&p.z<-418&&p.y<98){
     key='north-towers';ft=[278,21,-482];extent=212;
    }else if(campus==='shahe'&&p.x>218&&p.x<436&&p.z>=38&&p.z<107&&p.y<63){
     key='outdoor-museum';ft=[327,6,74];extent=126;
    }else if(campus==='shahe'&&p.z>64&&p.z<144&&p.x>-48&&p.x<70&&p.y<48){
     key='south-lake';ft=[4,5,102];extent=76;
    }else if(campus==='xueyuan'&&p.x>-77&&p.x<-29&&p.z>20&&p.z<237&&p.y<49){
     key='td-xy';ft=[-51.5,1.5,128];extent=112;
    }else if(campus==='shahe'&&p.x>205&&p.x<425&&p.z>100&&p.z<128&&p.y<49){
     key='td-sh';ft=[318,1.5,117];extent=112;
    }else if(campus==='shahe'&&p.x<-345&&p.z<-185&&p.y<52){
     key='courts';ft=[-401,8,-314];extent=126;
    }else if(campus==='shahe'&&p.x<-170&&p.z>229&&p.y<88){
     key='southwest';ft=[-313,8,335];extent=191;
    }else if(campus==='shahe'&&p.x<-175&&p.z>61&&p.z<231&&p.y<56){
     key='garden';ft=[-248,10,174];extent=138;
    }else if(campus==='shahe'&&p.x>=212&&p.z>=123&&p.y<67){
     key='courts-east';ft=[357,6,246];extent=204;
    }else if(campus==='xueyuan'&&p.x<25&&p.x>-173&&p.z<-370&&p.y<60){
     key='north-dorm';ft=[-83,8,-426];extent=99;
    }else if(campus==='xueyuan'&&p.x>-245&&p.x<81&&p.z<-185&&p.y<56){
     key='green';ft=[-91,4,-278];extent=185;
    }else if(campus==='xueyuan'&&p.x>-192&&p.x<98&&p.z>23&&p.z<235&&p.y<70){
     key='court';ft=[-52,5,134];extent=159;
    }else if(campus==='xueyuan'&&p.x>217&&p.x<420&&p.z<-140&&p.z>-398&&p.y<55){
     key='entrances';ft=[337,5,-275];extent=158;
    }else if(campus==='hangzhou'&&p.z<-238&&p.y<61){
     key='hangzhou-north';ft=[-41,5,-329];extent=173;
    }else if(campus==='shahe'&&p.z<60&&p.z>-212&&Math.abs(p.x)<156){
     key='north';ft=[-7,14,-82];extent=181;
    }else if(campus==='shahe'&&p.x>81.5&&p.x<103.7&&p.z>286&&p.z<318&&p.y<21){
     // The ground photo shows a diagonal return shadow across the rear wall.
     // Use a local light volume so the wings and engraved plate cast short shadows.
     key='ship';ft=[92.5,8.5,280.3];extent=30.5;
    }else if(campus==='shahe'&&p.z>=61&&p.z<338&&p.x>-96&&p.x<271){
     key='classes';ft=[54,10,224];extent=181;
    }else if(campus==='shahe'&&p.z>337&&Math.abs(p.x)<126){
     key='south';ft=[-3.4,4,409];extent=107;
    }else if(campus==='xueyuan'&&p.x>411&&p.z<-191&&p.z>-381){
     key='oldgate';ft=[494,4,-280];extent=117;
    }else if(campus==='xueyuan'&&p.x>234&&p.z>-109&&p.z<285){
     key='hall';ft=[387,11,115];extent=206;
    }else if(campus==='hangzhou'&&Math.abs(p.x)<160&&p.z>228){
     key='gate';ft=[0,18,343];extent=212;
    }else if(campus==='hangzhou'&&p.z>-246&&p.z<228&&Math.abs(p.x)<312){
     key='roof';ft=[0,9,0];extent=386;
    }
   }
   if(prior===key+':'+current)return;prior=key+':'+current;
   const sh=sun.shadow.camera;
   sun.target.position.set(...ft);
   const dir=!current?[570,920,510]:campus==='xueyuan'?[545,721,-445]:campus==='shahe'?(key==='ship'?[-438,706,658]:key==='classes'?[-759,401,-232]:modeDry&&key==='north'?[-272,194,936]:[-604,688,492]):[570,864,578];
   sun.position.set(...dir.map((v,i)=>v+ft[i]));
   sun.target.updateMatrixWorld();sun.updateMatrixWorld();sun.shadow.normalBias=key==='ship'?.009:current&&key?(extent>300?.105:.048):.29;
   // Match the sample footprint on the receiver. At grazing sun angles the
   // four PCF taps otherwise form bands across flat courts on small screens.
   const footprint=2*extent/sun.shadow.mapSize.width;
   const slope=Math.hypot(dir[0],dir[2])/dir[1];
   const bias=footprint*(.94+.54*slope)/2435;
   const priorBias=key==='ship'?.000013:current&&key?(extent>300?.00011:.000052):.00019;
   sun.shadow.bias=-Math.max(priorBias,bias);
   Object.assign(sh,{left:-extent,right:extent,top:extent,bottom:-extent,near:25,far:2460});
   sh.updateProjectionMatrix();renderer.shadowMap.needsUpdate=true;
 }
 function begin(c){
  campus=c;current=true;courtEnabled=c==='xueyuan';rails=[];wet=[];linkedGlass=[];jets=[];
 }
 function decorate(o){
  if(!current)return;
  const mat=o.material,layer=({'site-gravel':'basin','site-road':'road','site-lawn':'grass','site-tile':'pavement','site-lining':'facadeTile','site-tilewall':'tileWall','site-pier':'stonewall'}[mat.userData?.layer])||mat.userData?.layer||(
    /^(Tree bark|V2 bark)$/.test(mat.name)?'bark':
    /^(Lawn|Lighter formal lawn|V2 landscaped lawn|V2 rich grass)$/.test(mat.name)?'grass':
    mat.name==='Warm grey asphalt'?'road':
    /^(Sandstone paving|Fine pale paving|V[234] .* paving)$/.test(mat.name)?'pavement':
    mat.name==='V3 Northern dorm blue reflective glazing'?'residence':
    mat.name==='V2 Northern dorm pale grey aluminium'?'facadeTile':
    mat.name==='Blue grey glazing'?'coolPane':null);
  if(layer==='winterrail'||layer==='winterdetail'||layer==='runoff')rails.push(o);
  if(layer==='pool')wet.push(o);
  if(layer==='waterglass'){mat.roughness=.84;mat.metalness=.09}
  if(layer==='site-rockface'){
   mat.roughness=.92;
   define(mat,layer,[
    'vec2 st=vSite.xz+vSite.yy*vec2(.582,-.649);',
    'float detail=1.-smoothstep(.026,.145,length(fwidth(st)));',
    'float stone=grain(st*4.2)*.34+grain(st*18.4)*.4+grain(st*67.)*.26;',
    'float line=grain(vec2(vSite.x+vSite.z*.87,vSite.y*12.+.61*stone)*2.79);',
    'float base=smoothstep(.183,.52,vSite.y);',
    'float color=grain(st*1.94);',
    'diffuseColor.rgb*=(.64+.32*base)*(.78+.379*color+(.785*(stone-.5)+.42*(line-.5))*detail);'
   ].join('\n'));
  }else if(layer==='site-rapids'){
   mat.roughness=.31;mat.metalness=.14;
   define(mat,layer,[
    'vec2 s=vec2(vSite.x+.38*vSite.z,vSite.y);',
    'float detail=1.-smoothstep(.009,.057,length(fwidth(s)));',
    'float ripple=grain(s*vec2(55.,7.))*.72+grain(s*vec2(95.,16.))*.28;',
    'diffuseColor.rgb*=.93+1.17*detail*(ripple-.5);'
   ].join('\n'),'outgoingLight+=diffuseColor.rgb*.122;');
  }else if(layer==='site-courtglass'){
   // The C5 and C7 panels see the 4.12 m blades of the suspended roof.
   // Intersect a reflected ray with the measured curved underside and
   // filter the lines by their screen footprint. No additional camera.
   mat.roughness=.218;mat.metalness=.138;
   define(mat,layer,'',[
    'vec3 I=normalize(vSite-cameraPosition);',
    'vec3 N=inverseTransformDirection(normalize(normal),viewMatrix);',
    'vec3 R=reflect(I,N);',
    'float angle=1.-clamp(abs(dot(I,N)),.0,1.);',
    'float expo=1.-step(27.,max(abs(vSite.x),abs(vSite.z)));',
    'float h=max(R.y,.035);',
    'float travel=(27.06-vSite.y)/h;',
    'vec3 p=vSite+R*travel;',
    'for(int j=0;j<2;++j){',
    ' float z2=min(p.z*p.z,4489.);',
    ' travel=(27.06+.0008017*z2-vSite.y)/h;p=vSite+R*travel;',
    '}',
    'float over=(1.-smoothstep(76.5,78.,abs(p.x)))*(1.-smoothstep(67.,68.,abs(p.z)))*smoothstep(.015,.086,R.y);',
    'float thickness=.74+smoothstep(11.,67.,abs(p.z))*1.273;',
    'float zoff=abs(mod(p.z+2.06,4.12)-2.06);',
    'float aa=clamp(.77*fwidth(p.z),.018,2.5);',
    'float blade=1.-smoothstep(thickness*.5-aa,thickness*.5+aa,zoff);',
    'float pair=abs(abs(mod(p.x,8.4)-4.2)-.2);',
    'float wa=clamp(.65*fwidth(p.x),.023,1.);',
    'float wire=(1.-smoothstep(.012,.054+wa,pair))*min(1.,.083/wa);',
    'vec3 covered=mix(vec3(.445,.58,.676),vec3(.127,.145,.163),max(blade,wire*.62));',
    'float veg=(1.-smoothstep(-.035,.147,R.y))*(.28+.72*grain(R.xz*9.1+vSite.xz*.096));',
    'vec3 sky=mix(vec3(.064,.084,.085),vec3(.25,.363,.482),smoothstep(-.095,.259,R.y));',
    'sky=mix(sky,vec3(.039,.071,.034),veg);',
    'float vertical=abs(N.x)>.65?vSite.z:vSite.x;',
    'float marker=floor((vertical+23.4)/2.75294);',
    'float band=grain(vec2(marker*.918,floor(vSite.y*.325)));',
    'vec3 base=diffuseColor.rgb*(.346+.32*band)+outgoingLight*.218;',
    'vec3 reflection=mix(sky,covered,over*uCanopy);',
    'outgoingLight=base+reflection*(.306+pow(angle,2.35)*.52-expo*.024)*(.82+.18*band);'
   ].join('\n'));
  }else if(layer==='site-porch'){
   // One reflected scene for both depths of the A/B facade. The upper
   // door glass is 17.9 metres behind the main plane; translate its
   // virtual eye by twice that difference for the distant reflection.
   linkedGlass.push(o);
   mat.roughness=.26;mat.metalness=.127;
   define(mat,'site-porch','',[
    'float deep=1.-step(-149.,vSite.z);',
    'vec3 samplePos=vec3(vSite.xy,-288.38-vSite.z);',
    'vec4 ndc=uFMat*vec4(samplePos,1.);',
    'vec2 uv=.5+.5*ndc.xy/max(ndc.w,.001);',
    'float edge=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));',
    'float valid=uFace*smoothstep(.0,.055,edge);',
    'float pane=siteHash(floor(vSite.xy*vec2(.64,.41)));',
    'uv+=vec2(pane-.5,.5-pane)*vec2(.0011,.0009);',
    'vec3 r=texture2D(uBuff,clamp(uv,.002,.998)).rgb;',
    'vec3 view=normalize(cameraPosition-vSite);',
    'float graz=1.-abs(view.z);',
    'vec3 sky=mix(vec3(.063,.107,.145),vec3(.29,.51,.66),smoothstep(-.01,.31,-view.y));',
    'vec3 base=diffuseColor.rgb*(.096+.125*pane);',
    'vec3 seen=mix(sky*.35,r*vec3(.36,.432,.47),valid);',
    'seen*=mix(.94,1.052,pane)*(.77+graz*.43);',
    'float trim=mix(1.,smoothstep(6.62,7.2,vSite.y),deep);',
    'outgoingLight=base+seen*(.73+.27*trim);'
   ].join('\n'));
  }else if(layer==='site-jet'){
   // This is a still view. A shared instance mesh carries the actual
   // geometry. A fine, world-anchored variation breaks up the water.
   jets.push(o);o.visible=false;o.frustumCulled=true;
   mat.transparent=true;mat.depthWrite=false;mat.forceSinglePass=true;
   mat.roughness=.19;mat.metalness=.025;
   define(mat,'site-jet','',[
    'float order=diffuseColor.r;',
    'vec2 uv=vec2(vSite.x-vSite.z*.74,vSite.y+vSite.z*.42);',
    'float fine=1.-smoothstep(.014,.185,length(fwidth(uv)));',
    'float white=grain(uv*vec2(16.7,36.8));',
    'float shine=grain(uv*vec2(39.7,99.3));',
    'float mask=mix(.77,.235+white*.77+shine*.64,fine);',
    'float foam=1.-smoothstep(.62,.868,vSite.y);',
    'diffuseColor.a=clamp((.133+order*.67)*mask*(1.+.31*foam),.031,.835);',
    'outgoingLight=vec3(.81,1.,1.09)*(.56+.51*white)+vec3(.69)*max(.0,shine-.59);'
   ].join('\n'));
  }else if(layer==='facadeTile'){
   mat.roughness=.43;mat.metalness=.042;
   define(mat,layer,finishes[layer],'outgoingLight+=diffuseColor.rgb*.059;');
  }else if(layer==='residence'||layer==='coolPane'||layer==='site-pane'){
   const north=layer==='residence';
   mat.roughness=.26;mat.metalness=.206;
   define(mat,layer,'',[
    'vec3 R=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);',
    'vec3 N=abs(inverseTransformDirection(normalize(vNormal),viewMatrix));',
    'float t=clamp(R.y*.81+.091,.0,1.);',
    'float viewFres=pow(1.-clamp(abs(dot(normalize(vViewPosition),normal)),0.,1.),2.73);',
    'float paneNoise=grain(vSite.xz*.45+vSite.yy*.174);',
    'float edge=grain(R.xz*7.34+vSite.xz*.133);',
    'float trees=smoothstep(.053,.179,edge*.18-R.y);',
    'vec3 wall=vec3(.132,.175,.204)*(.76+.37*paneNoise);',
    'vec3 lightSky=mix(vec3(.64,.76,.88),vec3(.21,.47,.76),pow(t,.73));',
    'vec3 environment=mix(mix(wall,vec3(.073,.118,.055),trees*.354),lightSky,smoothstep(-.055,.133,R.y));',
    'float high=smoothstep(1.,15.,vSite.y);',
    north?'float gloss=.266+.274*viewFres+.175*high;':'float gloss=.144+.288*viewFres+.045*high;',
    'outgoingLight=outgoingLight*.768+environment*gloss*(.788+.282*paneNoise);'
   ].join('\n'));
  }else if(/^(?:Green Garden lotus leaf|Peltate pad) \d+ \| skin$/.test(mat.name)){
   mat.metalness=0;mat.roughness=.79;
   define(mat,'lotus-leaf',[
    'vec2 local = vSite.xz+vSite.yy*vec2(.877,.617);',
    'float d=length(fwidth(local));',
    'float mottled=(grain(local*6.7)-.51)*.29;',
    'mottled+=(grain(local*47.1)-.5)*.16*(1.-smoothstep(.004,.04,d));',
    'diffuseColor.rgb*=vec3(1.07+mottled,1.05+mottled,1.126+mottled);'
   ].join('\n'),'outgoingLight+=diffuseColor.rgb*.133;');
  }else if(layer==='site-shaw'){
   mat.roughness=.46;mat.metalness=.082;
   define(mat,layer,finishes[layer],'outgoingLight+=diffuseColor.rgb*.142;');
  }else if(layer==='site-hall'){
   mat.roughness=.82;mat.metalness=.026;
   define(mat,layer,'',[
    'vec3 n=inverseTransformDirection(normal,viewMatrix);',
    'float skylight=.48+.385*max(0.,dot(n,normalize(vec3(-.421,.771,.535))));',
    'float vertical=clamp((vSite.y-2.)/17.,0.,1.);',
    'float bounce=skylight+.197*vertical;',
    'outgoingLight=outgoingLight*.54+diffuseColor.rgb*bounce;'
   ].join('\n'));
  }else if(layer==='site-lamp'){
   define(mat,layer,'','outgoingLight=vec3(1.61,1.52,1.34);')
  }else if(layer==='site-marble'){
   mat.roughness=.24;mat.metalness=.094;
   define(mat,layer,[
    'vec2 uv=vSite.xz;',
    'float line=siteGrid(uv*vec2(.91,.97),.006);',
    'float cloud=grain(uv*3.2)*.068+grain(uv*11.)*.042;',
    'diffuseColor.rgb*=1.-line*.219+cloud;'
   ].join('\n'),[
    'outgoingLight+=diffuseColor.rgb*.318;'
   ].join('\n'));
  }else if(layer==='site-museumglass'||layer==='site-skylight'){
   const roof=layer==='site-skylight';
   mat.transparent=true;mat.depthWrite=false;mat.opacity=roof?.74:.76;
   mat.roughness=.27;mat.metalness=.14;mat.forceSinglePass=true;
   define(mat,layer,'',[
    'vec3 n=inverseTransformDirection(normalize(normal),viewMatrix);',
    'vec3 r=reflect(normalize(vSite-cameraPosition),n);',
    'float graze=pow(1.-abs(dot(normalize(vSite-cameraPosition),n)),3.);',
    'float shimmer=grain(r.xz*11.+vSite.xz*.091);',
    'float crown=grain(vec2(7.4*r.x+2.31*r.z,r.y*13.1)+vSite.xz*.164);',
    'float leafy=1.-smoothstep(.051,.251,r.y+.314*crown-.165);',
    'float flecks=(.71+.41*grain(vSite.xy*.99+r.zx*39.1))*leafy;',
    'vec3 sky=mix(vec3(.008,.037,.064),vec3(.146,.41,.541),smoothstep(-.14,.411,r.y+.083*shimmer));',
    'sky=mix(sky,vec3(.029,.063,.035)*flecks,leafy*smoothstep(-.66,-.06,r.y));',
    roof?'outgoingLight=outgoingLight*.55+sky*.327+vec3(.19,.24,.28);':'outgoingLight=outgoingLight*.365+sky*(.351+.84*graze);',
    'diffuseColor.a=min(.935,diffuseColor.a+.242*graze);'
   ].join('\n'));
  }else if(layer==='site-carved'){
   mat.roughness=.94;mat.metalness=.012;
   define(mat,layer,[
    'float d=length(fwidth(vSite));',
    'float broad=(grain(vSite.xz*9.8)+grain(vSite.xy*10.3)+grain(vSite.yz*9.1)-1.5)*.075;',
    'float fine=(grain(vSite.xz*128.)+grain(vSite.xy*139.)+grain(vSite.yz*144.)-1.5)*.235;',
    'float flake=grain((vSite.xz+vSite.yy*.591)*202.)-.51;',
    'diffuseColor.rgb*=1.+broad+fine*(1.-smoothstep(.002,.018,d))+flake*.397*(1.-smoothstep(.0015,.009,d));'
   ].join('\n'));
  }else if(layer==='site-patina'){
   mat.roughness=.49;mat.metalness=.27;
   define(mat,layer,[
    'vec2 surface=vSite.xy+vSite.zz*vec2(.77,-.271);',
    'float marbling=grain(surface*3.7)*.6+grain(surface*18.3)*.4;',
    'diffuseColor.rgb*=.82+marbling*.39;'
   ].join('\n'),[
    'float rim=pow(1.-clamp(dot(normalize(vViewPosition),normal),0.,1.),3.54);',
    'outgoingLight+=diffuseColor.rgb*.244+vec3(.03,.033,.021)*rim;'
   ].join('\n'));
  }else if(layer==='site-glint'){
   // Model the soft ground, trees, glazing and sky as reflection bands.
   // One directional sample per shaded pixel, no environment captures.
   mat.roughness=.254;mat.metalness=.69;
   define(mat,layer,'',[
    'vec3 R=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);',
    'vec2 bands=R.xz*4.93+vSite.xz*.059;',
    'float stand=grain(bands);',
    'float terraces=grain(floor(bands*1.87))*.15;',
    'float row=1.-smoothstep(.09+terraces,.24+terraces,R.y);',
    'float edge=smoothstep(-.18,.013,R.y);',
    'vec3 tint=mix(vec3(.026,.047,.062),vec3(.29,.31,.29),smoothstep(.4,.59,stand));',
    'vec3 ground=mix(vec3(.213,.175,.143),vec3(.353,.324,.257),stand);',
    'vec3 sky=mix(vec3(.827,.855,.855),vec3(.363,.497,.684),clamp(R.y,0.,1.));',
    'vec3 glint=mix(ground,mix(sky,tint,row),edge);',
    'float streak=dot(R,normalize(vec3(-.451,.55,-.673)));',
    'glint+=vec3(.995,.932,.862)*pow(max(.001,streak),34.);',
    'outgoingLight=outgoingLight*.58+glint*(.218+1.13*diffuseColor.rgb);'
   ].join('\n'));
  }else if(layer==='site-pavers'){
   // Small permeable pavers with ground visible in each opening. Blur the
   // pattern to its mean colour when subpixel to avoid aliasing while zooming.
   define(mat,layer,[
    'vec2 cell=vSite.xz*4.23; cell.x+=.5*mod(floor(cell.y),2.);',
    'float scale=length(fwidth(vSite.xz*4.23)); float nearEye=1.-smoothstep(.23,.98,scale);',
    'float d=length(fract(cell)-.5); float seam=siteGrid(cell,.026);',
    'float grass=1.-smoothstep(.126,.18+scale*.3,d);',
    'float t=grain(vSite.xz*8.43); vec3 soil=mix(vec3(.094,.104,.036),vec3(.19,.266,.075),t);',
    'vec3 clean=diffuseColor.rgb*(.91+.16*t-.19*seam);',
    'diffuseColor.rgb=mix(diffuseColor.rgb*.932,mix(clean,soil,grass),nearEye);'
   ].join('\n'));
  }else if(layer==='fronds'||layer==='swale'){
   define(mat,layer,finishes[layer],layer==='fronds'?
    'outgoingLight+=diffuseColor.rgb*(1.-wood)*.084;':'outgoingLight+=diffuseColor.rgb*.14;');
   // The normals are the local, rounded tree envelope. The same shoot is
   // lit identically on either side when the eye crosses its tangent plane.
   const patch=mat.onBeforeCompile;
   mat.onBeforeCompile=s=>{patch(s);s.fragmentShader=s.fragmentShader.replace(
    '#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal*=faceDirection;'
   )};
  }else if(layer==='mirrorpanel')installFacade(o);
  else if(layer==='glass'&&campus==='xueyuan'){
   mat.roughness=.32;mat.metalness=.24;
   if(courtEnabled)setupD(mat);
  }else if(layer==='site-caseglass'){
   mat.transparent=true;mat.depthWrite=false;mat.opacity=.184;mat.roughness=.22;mat.metalness=.163;mat.forceSinglePass=true;
  }else if(layer==='lobby'){
   mat.transparent=true;mat.depthWrite=false;mat.opacity=.58;mat.roughness=.46;mat.metalness=.06;mat.forceSinglePass=true;
   define(mat,'lobby','',[
    'float gleam=.2+.43*abs(normalize(cameraPosition-vSite).y);',
    'vec3 tone=vec3(.043,.070,.108)*(.91+.045*grain(vSite.zy*.35));',
    'outgoingLight=mix(min(outgoingLight,vec3(.118,.166,.217)),tone,gleam);'
   ].join('\n'));
  }else if(layer==='asphalt'||layer==='basin'||layer==='winterrail'){
    const tweak=layer==='basin'?'outgoingLight+=diffuseColor.rgb*.47;':layer==='asphalt'?'outgoingLight+=diffuseColor.rgb*.176;':'outgoingLight+=diffuseColor.rgb*.275;';
    define(mat,layer,finishes[layer]||'',tweak);
  }else if(Object.hasOwn(finishes,layer))define(mat,layer,finishes[layer]);
 }
 // Contact shade at recesses and along the edges of horizontal surfaces. Resolve
 // from the actual logarithmic camera depth. A single pass, no accumulation and
 // no animation when the user is idle. Use the standard path on smaller GPUs.
 let frame=null,post=null,quad=null,screen=null;
 const dims=new THREE.Vector2();
 const fx={uSource:{value:null},uZ:{value:null},uInv:{value:new THREE.Vector2()},uProj:{value:new THREE.Vector4()},uFar:{value:1}};
 function closeFrame(){
  if(frame){frame.dispose();frame=null}
  if(quad){quad.material.dispose();quad.geometry.dispose();quad=null;post=null;screen=null}
 }
 function drawMain(baseRender){
  if(!current||renderer.getRenderTarget()||hostWidth()<700||!renderer.extensions.has('EXT_color_buffer_float'))return false;
  renderer.getDrawingBufferSize(dims);
  if(dims.x<48||dims.y<48||dims.x*dims.y>16000000)return false;
  if(!post){
   post=new THREE.Scene();screen=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
   const mat=new THREE.ShaderMaterial({
    uniforms:fx,depthTest:false,depthWrite:false,
    vertexShader:'varying vec2 vTex;void main(){vTex=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:[
     'varying vec2 vTex; uniform sampler2D uSource,uZ;uniform vec2 uInv;uniform vec4 uProj;uniform float uFar;',
     'vec3 worldAt(vec2 uv){float d=exp2(texture2D(uZ,uv).r*uFar)-1.;return vec3((2.*uv-1.+uProj.zw)*uProj.xy*d,-d);}',
     'float roughShade(vec3 pos){',
     'vec2 dx=vec2(uInv.x,0.),dy=vec2(0.,uInv.y);',
     'vec3 r=worldAt(vTex+dx)-pos,l=pos-worldAt(vTex-dx),u=worldAt(vTex+dy)-pos,d=pos-worldAt(vTex-dy);',
     'vec3 n=cross(abs(r.z)<abs(l.z)?r:l,abs(u.z)<abs(d.z)?u:d);',
     'if(dot(n,n)<1.e-15)return 1.;n=normalize(n);',
     'float dep=-pos.z;float reg=clamp(dep*.038,.43,2.42);',
     'float pixel=dep*uProj.y*2.*uInv.y;',
     'float extent=clamp(reg/max(.0001,pixel),4.,62.);',
     'float noise=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));',
     'float az=noise*6.2831853;vec2 v=vec2(cos(az),sin(az));',
     'mat2 spin=mat2(-.737369,.67549,-.67549,-.737369);float shade=.0;',
     'for(int j=0;j<18;j++){float t=(float(j)+.53)/18.;',
     'vec2 w=vTex+v*uInv*(1.2+extent*t*t);v=spin*v;',
     'vec3 q=worldAt(w)-pos;float h=max(.0001,length(q));',
     'float occ=clamp((dot(q,n)-max(.004,pixel*.255))/h-.085,0.,1.);',
     'shade+=occ*(1.-smoothstep(reg*.27,reg*1.22,h));}',
     'float fall=1.-smoothstep(210.,455.,dep);return 1.-fall*min(.49,shade*.124);}',
     'void main(){vec3 col=texture2D(uSource,vTex).rgb;vec3 p=worldAt(vTex);',
     'bool exposed=texture2D(uZ,vTex).r>.999999;',
     'if(!exposed && -p.z<455.)col*=roughShade(p);gl_FragColor=vec4(col,1.);',
     'if(!exposed){',
     '#include <tonemapping_fragment>',
     '}',
     '#include <colorspace_fragment>',
     '}'].join('\n')
   });
   quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),mat);quad.frustumCulled=false;post.add(quad);
  }
  if(!frame||frame.width!==dims.x||frame.height!==dims.y){
   if(frame)frame.dispose();
   frame=new THREE.WebGLRenderTarget(dims.x,dims.y,{type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,
     samples:dims.x>3000?2:4,depthBuffer:true,depthTexture:new THREE.DepthTexture(dims.x,dims.y,THREE.UnsignedIntType)});
   fx.uSource.value=frame.texture;fx.uZ.value=frame.depthTexture;
   fx.uInv.value.set(1/dims.x,1/dims.y);
  }
  const m=camera.projectionMatrix.elements;
  fx.uProj.value.set(1/m[0],1/m[5],m[8],m[9]);fx.uFar.value=Math.log2(camera.far+1);
  renderer.setRenderTarget(frame);
  try{baseRender(scene,camera)}finally{renderer.setRenderTarget(null)}
  baseRender(post,screen);return true;
 }

 function end(){
   closeFrame();
   drawFacade=null;
   for(const a of returns)a.tex.dispose();
   returns=[];courtEnabled=false;court.uWest.value=court.uEast.value=null;court.uWear.value=0;
   if(pass)pass.dispose();pass=null;panes=null;mirrorUniforms.uBuff.value=null;mirrorUniforms.uFace.value=0;
   wet=[];rails=[];linkedGlass=[];jets=[];
 }
 function setSpray(show){
   for(const jet of jets)jet.visible=Boolean(show)&&!modeDry;
 }
 function setSeason(flag){modeDry=Boolean(flag);defaults();refine();setSpray(false)}
 return {begin,decorate,defaults,refine,end,drawMain,setSeason,setSpray,setCanopy(visible){canopy.value=visible?1:0},paintFacade(){if(drawFacade)drawFacade(renderer,scene,camera);reflectCourt()},get spraying(){return jets.some(jet=>jet.visible)},get drained(){return modeDry},get active(){return current&&campus==='shahe'&&wet.length>0}};
}
