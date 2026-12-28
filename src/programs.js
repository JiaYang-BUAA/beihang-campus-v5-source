// Compile the common materials while the first model downloads or decodes.
// A cache hit still needs the same shaders. Keep the batches small and stop
// at the end of decoding or on campus change. The meshes are never drawn.
export function preparePrograms(T,renderer,scene,camera,photo,campus,signal,glazing,metalDaylight){
  const idle={stop(){},release(){}};
  if(location.protocol==='file:'||document.hidden||signal.aborted||
     !renderer.extensions.has('KHR_parallel_shader_compile'))return idle;
  const map=new T.Texture(),geometries=new Map(),materials=[];
  let timer,started=false,closed=false;
  function stop(){clearTimeout(timer)}
  function release(){
    if(closed)return;
    closed=true;stop();
    signal.removeEventListener('abort',release);
    for(const m of materials)m.dispose();
    for(const g of geometries.values())g.dispose();
    map.dispose()
  }
  // The program key depends on colour lanes, instancing and texture usage.
  // Exclude reflection and water passes, which need the live viewer state.
  const keys=[
    ...['Warm grey asphalt','Sandstone paving','Tree bark','Lawn','Blue grey glazing','White masonry'].map(name=>[name,false,0]),
    ...['survey','glass','metal','site-walk','site-pane','site-road'].map(name=>[name]),
    ['Tree bark',true,0],['Solid paint',true,0],['site-paint',true],['trees',true],
    ['site-fence',true,4,true],['fronds',true,3,true],['swale',true,3],
    ['site-cover',false,4,false,true],['site-cover',true,4,false,true]
  ];
  const local={
    xueyuan:['site-tilewall','site-hedge','site-patina','site-granite','site-glint','site-greybrick','site-lining','stonewall','pavement','grass','site-shaw','site-hall','waterglass'],
    shahe:['stonewall','asphalt','basin','grass','pavement','site-hedge','site-lining','waterglass'],
    hangzhou:['site-lawn','site-tile']
  };
  for(const layer of local[campus])keys.push([layer]);
  if(campus==='xueyuan')keys.push(['site-pane',true],['td-fence',false,4,true]);
  function surface(layer,instanced=false,n=4,texture=false,transparent=false){
    const key=layer.includes(' ')?'':layer;
    if(!geometries.has(n)){
      const g=new T.BufferGeometry();
      if(n)g.setAttribute('color',new T.BufferAttribute(new Uint8Array(n),n,true));
      geometries.set(n,g)
    }
    const g=geometries.get(n);
    const mat=new T.MeshStandardMaterial({name:layer,side:T.DoubleSide,vertexColors:!!n,
      transparent,map:texture?map:null,alphaTest:texture?(layer==='fronds'?.283:.4):0});
    materials.push(mat);
    mat.userData.layer=key;
    const item=instanced?new T.InstancedMesh(g,mat,0):new T.Mesh(g,mat);
    if(key==='glass')glazing(mat,campus);
    photo.decorate(item);
    if(key==='metal')metalDaylight(mat);
    return item
  }
  function batch(){
    if(document.hidden||closed||signal.aborted)return;
    try{
      if(!started){
        started=true;
        performance.mark('campus-precompile-start');
        photo.begin(campus)
      }
      const group=new T.Group();
      for(const flags of keys.splice(0,6))group.add(surface(...flags));
      renderer.compile(group,camera,scene);
      group.clear();
      if(keys.length)timer=setTimeout(batch,15);
      else performance.mark('campus-precompile-done')
    }catch{
      // Precompilation is optional. Draw with the normal renderer on failure.
      release()
    }
  }
  timer=setTimeout(batch,30);
  signal.addEventListener('abort',release,{once:true});
  return {stop,release}
}
