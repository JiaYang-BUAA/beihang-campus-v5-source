"""Check exterior rendering at grade. No navigability or access claim.
Use actual model triangles, never infer a passing result from a proposed shape.
"""
from sitekit import *
from site_bridges import LINKS
def scene(c):
 d,b,_=glb_parts((ROOT/'src/assets/models'/(c+'-site.glb.gz')).read_bytes())
 for node in d['nodes']:
  if 'mesh'not in node:continue
  inst=node.get('extensions',{}).get('EXT_mesh_gpu_instancing',{}).get('attributes',{})
  poses=array(d,b,inst['TRANSLATION']) if inst else None
  for p in d['meshes'][node['mesh']]['primitives']:
   a=array(d,b,p['attributes']['POSITION']);f=array(d,b,p['indices']).reshape(-1,3)
   yield d['materials'][p['material']]['name'],a,f,poses
def projected_floor(t,points,minimum=-.066,maximum=1.5):
 # A regular spatial bin prevents testing every point against an entire city.
 t=t[(t[:,:,1].min(1)>=minimum)&(t[:,:,1].max(1)<=maximum)]
 out=np.full(len(points),-np.inf);lo=t.min(1);hi=t.max(1)
 p=np.asarray(points,dtype='d')
 for cell in np.unique(np.floor(p/10),axis=0):
  x,z=cell*10
  ids=np.where((p[:,0]>=x)&(p[:,0]<x+10)&(p[:,1]>=z)&(p[:,1]<z+10))[0]
  f=t[(lo[:,0]<=x+10)&(lo[:,2]<=z+10)&(hi[:,0]>=x)&(hi[:,2]>=z)].astype('d')
  if not len(f):continue
  a=f[:,0];u=f[:,1]-a;v=f[:,2]-a
  det=u[:,0]*v[:,2]-v[:,0]*u[:,2]
  keep=abs(det)>1e-9
  if not keep.any():continue
  a,u,v,det=a[keep],u[keep],v[keep],det[keep]
  dx=p[ids,0:1]-a[:,0];dz=p[ids,1:2]-a[:,2]
  lam=(dx*v[:,2]-dz*v[:,0])/det;mu=(dz*u[:,0]-dx*u[:,2])/det
  inside=(lam>=-1e-6)&(mu>=-1e-6)&(lam+mu<=1.000001)
  y=a[:,1]+lam*u[:,1]+mu*v[:,1]
  out[ids]=np.max(np.where(inside,y,-np.inf),axis=1)
 return out
def approaches():
 # Independent samples run through the actual mesh, including old lawns and
 # previous V4 finishes. Test the new paving, the garage excavation and crest.
 paths=[
  ('new north',[(x,-479.632+d) for d in (-2.28,-.462,1.778) for x in np.linspace(18.49,59.332,271)],-3.6),
  ('G109',[(x,z) for x in (242.515,244.305,246.064) for z in np.linspace(-28.05,14.39,268)],.102),
  ('JK111',[(x,z) for z in (-121.226,-124.655,-129.452) for x in np.linspace(61.37,68.741,49)],.12),
  ('L108',[(x,z) for x in (179.117,180.755,182.536) for z in np.linspace(-7.057,13.845,139)],.11)]
 mesh=[];report=[]
 for n,v,f,poses in scene('xueyuan'):
  if poses is not None:continue
  a=v[f];y=a[:,:,1];mask=(y.min(1)>-5.8)&(y.max(1)<1.589)
  mask&= (a[:,:,2].min(1)<16)&(a[:,:,0].max(1)>16.4)&(a[:,:,0].min(1)<250)
  if mask.any():mesh.append(a[mask])
 mesh=np.vstack(mesh)
 for id,pts,low in paths:
  y=projected_floor(mesh,pts,-5.8,1.59).reshape(3,-1)
  assert np.isfinite(y).all() and y.min()>low,(id,'missing paving',y.min())
  jump=float(abs(np.diff(y,axis=1)).max())
  if id=='new north':
   assert y[:,0].max() < -3.1 and y[:,-1].min()>.13
   assert jump<.061 and np.min(np.diff(y,axis=1))>-.047,(id,'ramp crest',jump)
   assert np.max(np.ptp(y,axis=0))<.062,(id,'ramp section')
  else:
   assert jump<.186,(id,'edge too high',jump)
  report.append(dict(id=id,points=len(pts),yMin=float(y.min()),yMax=float(y.max()),step=jump))
 return report
def main():
 data=read(ROOT/'src/assets/campuses.json')['campuses']
 points=[];ids=[]
 for key,axis,loc,a,b,c,d,w,*_ in LINKS:
  for side in (-.309,.033,.322):
   cols=np.arange(a+.083,b-.014,.227)
   starts=len(points)
   points.extend([(loc+side*w,u) if axis else (u,loc+side*w)for u in cols])
   ids.append((key,side,slice(starts,len(points))))
 t1=[];t2=[];trees=[];planter={};primary=[]
 for n,v,ix,poses in scene('hangzhou'):
  if poses is not None:
   if n=='Tree bark' or n.startswith('Broadleaf avenue') or n.startswith(('Way tree','Braced sapling')):
    trees.extend(poses[:,[0,2]])
   if n.startswith('Street standard'):primary.extend(poses[:,[0,2]])
   continue
  if n=='Reflective water':t2.extend(v[ix])
  if n in ('Site | road','Site | tile'):t1.extend(v[ix])
 q=np.asarray(points);t2=np.asarray(t2)
 deck=projected_floor(np.array(t1),q,-.8,1.593)
 water=projected_floor(t2,q)
 report=[];stems=projected_floor(t2,trees)
 for key,side,ix in ids:
  assert np.isfinite(deck[ix]).all(),(key,'missing surface',side,q[ix][~np.isfinite(deck[ix])][:4])
  valid=np.isfinite(water[ix]);n=int(valid.sum())
  assert n>8,(key,side,'water sampling',n)
  gap=(deck[ix]-water[ix])[valid]
  rise=float(np.max(np.abs(np.diff(deck[ix]))))
  assert gap.min()>.028,(key,side,gap.min())
  assert rise<.09,(key,side,rise)
  report.append(dict(id=key,section=side,stations=len(gap) if n==len(deck[ix])else len(deck[ix]),water=n,minSeparation=float(gap.min()),step=rise))
 # Check every tree instance on the original perimeter canal surface.
 pond=int(np.isfinite(stems).sum())
 assert pond==0,('tree in canal',np.array(trees)[np.isfinite(stems)][:5])
 assert len(primary)>15 and all(hypot(x-193.7,z-246.324)>.3 and hypot(x-76.3,z+235.392)>.3 for x,z in primary)
 # All map labels and URL camera codes must address real catalogue entries.
 check={}
 for key,d in data.items():
  codes=[];gates=[];near=0;search=[]
  for b in d['items']:
   views=b.get('near')or[]
   probe=[(q[3] or {}).get('code') if len(q)>3 else ''for q in views]
   probe=[a or v[0]for a,v in zip(probe,views)]
   assert len(probe)==len(set(probe)),(key,b['id'],probe)
   near+=len(probe)
   for k in [q for q in probe if q.startswith('refine-')]:
    codes.append(k)
   if b.get('groundKind')=='gate':
    gates.append(b['id']);search+=b['aliases']
    assert any(n['id']==b['id']for n in d['names'])
  assert len(gates)=={'xueyuan':9,'shahe':6,'hangzhou':6}[key]
  if key!='shahe':assert '西二门'in search and '西二号门'in search
  check[key]=dict(near=near,keys=len(set(codes)),mappedGateIDs=gates,labels=len(d['names']),geometry=d['assets']['lite']['sha256'])
 out=dict(passChecks=True,models=check,approaches=approaches(),bridges=report,stations=len(points),numTrees=len(trees),treeWaterErrors=pond,streetLamps=len(primary))
 write(ROOT/'qa/crossings.json',out)
 print('PASS',len(LINKS),'bridges;',len(points),'samples;',round(min(b['minSeparation'] for b in report),3),'m clearance;',len(trees),'tree stems.',flush=True)
if __name__=='__main__':main()
