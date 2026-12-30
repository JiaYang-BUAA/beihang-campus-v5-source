"""Validate site geometry, retained TD and building primitives, openings and the search index."""
from sitekit import *
import base64,zlib
def get(path):return read(ROOT/path)
def glb(k,tail):
 raw=gzip.decompress((ROOT/'src/assets/models'/(k+'-'+tail+'.glb.gz')).read_bytes())
 magic,ver,total,n,fmt=struct.unpack_from('<4sIII4s',raw)
 assert (magic,ver,total,fmt)==(b'glTF',2,len(raw),b'JSON')
 size,tag=struct.unpack_from('<I4s',raw,20+n);assert tag==b'BIN\0' and total==size+n+28
 return json.loads(raw[20:n+20]),memoryview(raw)[n+28:],digest(raw)
def validate(campus):
 report=get('evidence/site-built-'+campus+'.json');s=data[campus]
 old,b0,h0=glb(campus,'lite');d,b,h=glb(campus,'site');m=s['assets']['lite']
 assert h0==report['base'] and h==m['sha256']==report['model']['sha256']==get('build/geometry.json')[campus]['sha256']
 assert h==next(r['sha256'] for r in get('qa/lossless.json')if r['c']==campus)
 # Audit the shipping order, then replay the original index-based checks
 # on a byte-identical reconstruction of the pre-optimization buffer.
 from vertex_order import verified_original
 b=verified_original(d,b,campus,report['vertexOrder'])
 assert d['nodes'][:len(old['nodes'])]==old['nodes']
 assert d['meshes'][1:len(old['meshes'])]==old['meshes'][1:]
 assert d['materials'][:len(old['materials'])]==old['materials']
 assert d['images'][:len(old.get('images',[]))]==old.get('images',[])
 # Check every retained row, including normals, UVs, colours, TD and accessories.
 # Mapping is independently validated against the original pre-edit survey indices.
 skip=set();removed=Counter()
 for r in report['removed']:
  item=old['meshes'][0]['primitives'][r['primitive']]
  assert item['material']==r['mat']
  skip.add(item['indices']);removed[item['indices']]+=r['removed']
 expected=defaultdict(list)
 for t in report['moved']:expected[t['node']].append(t)
 for no,changes in expected.items():
  ai=old['nodes'][no]['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION']
  poses=array(old,b0,ai).copy()
  for t in changes:
   assert np.allclose(poses[t['index']],t['before']);poses[t['index']]=t['after']
  assert np.array_equal(poses,array(d,b,ai))
  skip.add(ai)
 restored={}
 # A single change to original vertex positions was already present in the
 # TD-compatible version: a rigid shelter shift, before compacting unused rows.
 if campus=='xueyuan':
  shelter=next(q for q in report['notes'] if q.get('section')=='407 shelter')
  ai=next(p['attributes']['POSITION'] for p in old['meshes'][0]['primitives'] if p['material']==59)
  assert shelter['accessor']==ai and shelter['displacement']==[0.,0.,5.591]
  p=array(old,b0,ai).copy();x,y,z=p.T
  sel=(x>=-322.64)&(x<=-275.02)&(z>=115.16)&(z<=121.3)&(y>=.16)&(y<=3.78)
  assert int(sel.sum())==22528
  p[sel,2]+=np.float32(5.591)
  restored[ai]=p
  # The ten young trees in front of Building 7 and the auditorium share
  # original meshes. Replay precisely the two changes of scale, check their
  # location, and still compare *every* instance row and accessor field.
  if any(r.get('code')=='refine-obs-walkarts-street' for r in report['entries']):
   for no,ratio in ((3,(.396,.477,.396)),(4,(.352,.636,.352))):
    attrs=old['nodes'][no]['extensions']['EXT_mesh_gpu_instancing']['attributes']
    ai=attrs['SCALE']
    original=array(old,b0,ai)
    pts=array(old,b0,attrs['TRANSLATION'])[:,[0,2]]
    sel=(pts[:,0]>90)&(pts[:,0]<199)&(pts[:,1]>-353)&(pts[:,1]<-351)
    assert np.array_equal(np.flatnonzero(sel),np.arange(889,899))
    target=original.copy()
    target[sel]*=np.array(ratio,dtype='f')
    assert np.array_equal(target,array(d,b,ai)),('street-tree dimensions',no)
    assert d['accessors'][ai]==dict(old['accessors'][ai],min=target.min(0).tolist(),max=target.max(0).tolist())
    skip.add(ai)
 masks={}
 trim=report.get('compaction',{'sets':[],'pruned':0})
 byindex={q['indices']:q for q in old['meshes'][0]['primitives']}
 for mask in trim['sets']:
  idx=mask['index'];assert idx in byindex and idx not in masks
  orig=byindex[idx];n=old['accessors'][orig['attributes']['POSITION']]['count']
  live=np.unpackbits(np.frombuffer(zlib.decompress(base64.b64decode(mask['mask'])),dtype='u1'),count=n).astype(bool)
  assert mask['total']==n and 0<live.sum()==mask['kept']<n
  masks[idx]=np.flatnonzero(live)
  outix=array(d,b,idx)
  assert outix.max()<len(masks[idx]) and np.bincount(outix.ravel(),minlength=len(masks[idx])).min()>0
  skip.add(idx)
  for name,i in orig['attributes'].items():
   reference=restored.get(i,array(old,b0,i))
   actual=array(d,b,i);assert actual.dtype==reference.dtype
   assert np.array_equal(reference[live].view('u1'),actual.view('u1')),(campus,idx,name,'attribute mismatch')
   assert d['accessors'][i]['componentType']==old['accessors'][i]['componentType']
   skip.add(i)
 assert sum(r['total']-r['kept']for r in trim['sets'])==trim['pruned']
 for i,v in restored.items():
  if i not in skip:
   assert np.array_equal(array(d,b,i),v)
   skip.add(i)
 for i,a in enumerate(old['accessors']):
  if i in skip:continue
  assert d['accessors'][i]==a and np.array_equal(array(old,b0,i),array(d,b,i)),('changed base',campus,i)
 existing={p['indices']:p for p in d['meshes'][0]['primitives']}
 for obj in old['meshes'][0]['primitives']:
  i=obj['indices'];count=old['accessors'][i]['count']//3
  if i not in existing:assert count==removed[i];continue
  assert obj==existing[i] and count-removed[i]==d['accessors'][i]['count']//3
  if i in skip:
   # The filtered faces remain an ordered subset of the original.
   a=array(old,b0,i).reshape(-1,3);kept=array(d,b,i).reshape(-1,3)
   if i in masks:kept=masks[i][kept].astype(a.dtype)
   x=np.ascontiguousarray(a).view('V'+str(a.itemsize*3)).ravel()
   y=np.ascontiguousarray(kept).view('V'+str(kept.itemsize*3)).ravel()
   # Two-pointer subsequence proof including order and repeated triangles.
   # The common fast path advances whole equal runs on the two arrays.
   A=B=0
   while B<len(y):
    length=min(16384,len(y)-B)
    assert len(x)-A>=len(y)-B,(campus,i,'removed live triangle')
    block=x[A:A+length]!=y[B:B+length]
    if not block.any():
     A+=length;B+=length;continue
    mismatch=int(np.argmax(block));A+=mismatch;B+=mismatch
    # At least one missing triangle. Advance to the next matching row.
    offset=1
    while True:
     stop=min(A+offset+512,len(x)-(len(y)-B)+1)
     match=np.flatnonzero(x[A+offset:stop]==y[B])
     if len(match):A+=offset+int(match[0]);break
     assert stop<len(x)-(len(y)-B)+1,(campus,i,'modified/reordered survey indices')
     offset=stop-A
 tri=0;new=0;draws=0;bad=[];alltri=[];tiny=0
 for i,node in enumerate(d['nodes']):
  if 'mesh'not in node:continue
  ins=node.get('extensions',{}).get('EXT_mesh_gpu_instancing',{}).get('attributes',{})
  n=1
  if ins:
   n=len(array(d,b,ins['TRANSLATION']))
   assert all(d['accessors'][j]['count']==n for j in ins.values())
   if 'ROTATION' in ins:assert np.allclose(np.linalg.norm(array(d,b,ins['ROTATION']),axis=1),1,atol=1e-4)
  for p in d['meshes'][node['mesh']]['primitives']:
   abc=array(d,b,p['indices']).reshape(-1,3);pos=array(d,b,p['attributes']['POSITION'])
   tri+=len(abc)*n;draws+=1
   assert np.isfinite(pos).all() and abc.max()<len(pos)
   if i<len(old['nodes']):continue
   new+=n*len(abc)
   # Blender validates each polygon once irrespective of the winding.
   # A repeated face on the very same three vertex IDs would disappear.
   ids=np.sort(abc,axis=1)
   keys=np.ascontiguousarray(ids).view(np.dtype((np.void,3*ids.itemsize))).ravel()
   assert len(np.unique(keys))==len(abc),(campus,i,p['material'],'duplicate triangle')
   for k,j in p['attributes'].items():
    u=array(d,b,j);assert len(u)==len(pos) and np.isfinite(u).all()
    if k=='NORMAL':assert np.allclose(np.linalg.norm(u,axis=1),1,atol=2e-4)
   a=pos[abc];v=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)
   if v.min()<1e-9:bad.append((i,np.sum(v<1e-9).item(),a[v.argmin()].mean(axis=0).tolist()))
   tiny+=np.count_nonzero(v<1e-7)
   if not ins:alltri.append(a)
 assert tri==m['triangles'] and draws==m['drawCalls']
 assert new==sum(t['modelTriangles']*t['count'] for t in report['newMeshes'])
 scoped={}
 for p in report['entries']:
  assert math.dist(p['eye'],p['target'])>1
  building=next(i for i in s['items'] if i['id']==p['id'])
  assert any(v[0]==p['title'] for v in building['near'])
  used=[k for k in building['sourceIds'] if s['sources'][k]['url']==p['url']]
  assert used,(campus,p['id'],p['title'],'missing photo source')
  for code in used:
   if code.startswith(('SITE.','VIEW.')):
    assert scoped.setdefault(code,p['id'])==p['id'],(campus,p['id'],code,'source attached to another building')
 for building in s['items']:
  near=building.get('near') or []
  routes=[(v[3].get('code') if len(v)>3 and v[3] else None)or v[0] for v in near]
  assert len(routes)==len(set(routes)),(campus,building['id'],'ambiguous share action')
 ids=[i['id']for i in s['items']]
 assert len(ids)==len(set(ids)) and all(n['id']in ids for n in s['names'])
 for i in s['items']:assert all(k in s['sources'] for k in i['sourceIds'])
 labels=len(s['names']);assert labels==get('qa/names.json')[campus]['labels']
 fields=Counter(t[0]for t in report['fields']);assert fields['pitch']==1
 basketball=sum(v for name,v in fields.items()if 'basket'in name)
 assert basketball=={'xueyuan':18,'shahe':18,'hangzhou':12}[campus]
 if campus=='xueyuan':
  assert fields['basket']==15
  assert (fields['school-volley'],fields['school-basket'],fields['school-soccer'])==(3,3,1)
 # Sample both sides of the court and the entire gallery at head level.
 voids=[]
 if campus!='hangzhou':
  masks={'xueyuan':[[-83,-419],[-77,-415],[-85,-434],[-70,-427]],'shahe':[[-402,-392],[-401,-342],[-405,-288],[-403,-231]]}[campus]
  tests=np.array(masks);hits=[[]for p in masks];hitSide=[]
  for i in [0,len(old['nodes'])]:
   for p in d['meshes'][d['nodes'][i]['mesh']]['primitives']:
    ix=array(d,b,p['indices']).reshape(-1,3);v=array(d,b,p['attributes']['POSITION'])
    for a in range(0,len(ix),90000):
     sub=ix[a:a+90000];y=v[:,1][sub];q=v[sub[(y.max(1)>-3.76)&(y.min(1)<5)]]
     if not len(q):continue
     low=q.min(1);high=q.max(1)
     for no,(x,z)in enumerate(masks):
      choice=(low[:,0]<=x)&(low[:,2]<=z)&(high[:,0]>=x)&(high[:,2]>=z)
      part=q[choice]
      if not len(part):continue
      mask=sh.intersects_xy(sh.polygons(part[:,:,[0,2]]),x,z)
      if mask.any():hits[no].extend(part[mask][:,:,1].max(1).tolist())
     if campus=='shahe':
      for X in [-433.11,-370.51]:
       cross=(low[:,0]<=X)&(high[:,0]>=X)&(low[:,1]<=-1.657)&(high[:,1]>=-1.657)&(low[:,2]>-401.32)&(high[:,2]<-224.81)
       q2=q[cross]
       if len(q2):
        hit=sh.intersects_xy(sh.polygons(q2[:,:,[0,1]]),X,-1.657)
        hitSide.extend(q2[hit].mean(1)[:,2].tolist())
  voids=[round(max(row),3)if row else 999 for row in hits]
  print(campus,'garden elevations',voids,'covered corridors blocked',len(hitSide),'bad faces',bad[:4],flush=True)
  assert not hitSide and max(voids)<-1.52
 assert not bad,(campus,bad)
 return dict(geometry=h,base=h0,unusedVerticesPruned=trim['pruned'],rawBytesSaved=trim.get('bytesSaved',0),triangles=tri,draws=draws,additions=new,removed=sum(removed.values()),fields=dict(fields),basketball=basketball,labels=labels,terraces=voids,entryPresets=len(report['entries']),tiny=int(tiny),movedInstances=len(report['moved']),passChecks=True)
data=get('src/assets/campuses.json')['campuses']
out={k:validate(k)for k in KEYS}
print([(k,d['triangles'],d['entryPresets'],d['labels'])for k,d in out.items()])
write(ROOT/'qa/site-geometry.json',out)
