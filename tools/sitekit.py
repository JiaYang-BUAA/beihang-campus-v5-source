"""Tools for georeferenced ground details in the three V5 scenes. Units: metres."""
import re,sys,math,struct,gzip,json,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from math import cos,sin,pi,hypot
import numpy as np,shapely as sh,mapbox_earcut as earcut
from shapely.geometry import box as rect,LineString,Point,Polygon
from td_mesh import Course,ROOT,digest,read,write
import td_signs
from td_build import glb_parts
KEYS=('xueyuan','shahe','hangzhou')
SHORT=dict(zip(KEYS,['xy','sh','hz']))
def array(d,b,i):
 a=d['accessors'][i];u=d['bufferViews'][a['bufferView']]
 assert 'byteStride' not in u and not a.get('byteOffset')
 return np.frombuffer(b,offset=u.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]).reshape(a['count'],-1)
def add_vector(d,b,rows):
 a=np.ascontiguousarray(rows,dtype='<f4');assert np.isfinite(a).all()
 b.extend(b'\0'*(-len(b)%4))
 v=dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes,target=34962)
 b.extend(a.tobytes());d['bufferViews'].append(v)
 d['accessors'].append(dict(bufferView=len(d['bufferViews'])-1,componentType=5126,type='VEC'+str(a.shape[1]),count=len(a),min=a.min(0).tolist(),max=a.max(0).tolist()))
 return len(d['accessors'])-1
def pack(d,b):
 d['buffers'][0]['byteLength']=len(b);b.extend(b'\0'*(-len(b)%4))
 js=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8');js+=b' '*(-len(js)%4)
 return struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(b),len(js),b'JSON')+js+struct.pack('<I4s',len(b),b'BIN\0')+b
def parts(poly):
 if poly.is_empty:return
 if poly.geom_type=='Polygon':
  if poly.area>.000005:yield poly
 elif hasattr(poly,'geoms'):
  for p in poly.geoms:yield from parts(p)
def rings(p):
 return [np.array(r.coords,dtype='d')[:-1]for r in (p.exterior,*p.interiors)]
def tri(p):
 a=rings(p);v=np.ascontiguousarray(np.vstack(a),dtype='f8')
 f=earcut.triangulate_float64(v,np.cumsum([len(k) for k in a],dtype='u4')).reshape(-1,3)
 return v,f
def smooth(points,steps=2):
 P=np.asarray(points,dtype='d')
 if len(P)<3:return P
 for _ in range(steps):
  P=np.vstack([P[0],np.stack([.78*P[:-1]+.22*P[1:],.22*P[:-1]+.78*P[1:]],axis=1).reshape(-1,2),P[-1]])
 return P
class Geometry(Course):
 def __init__(self,key):
  super().__init__(key,{'points':[[0,0],[1,0]],'modelBaseY':-.22})
  self.origin=np.zeros(3)
 def begin(self,k):
  self.section=k;self.stats.setdefault(k,0)
 def flat(self,x,z,w,h,y,c):
  assert min(w,h)>0
  self.quad((x-w/2,y,z-h/2),(x-w/2,y,z+h/2),(x+w/2,y,z+h/2),(x+w/2,y,z-h/2),c)
 def tile(self,bounds,y,c):
  x,z,X,Z=bounds;self.flat((x+X)/2,(z+Z)/2,X-x,Z-z,y,c)
 def poly(self,p,y,c,thick=0):
  for face in parts(p):
   v,f=tri(face)
   if not len(f):continue
   self.raw(np.c_[v[:,0],np.full(len(v),y),v[:,1]],f[:,::-1],c)
   if thick:
    for ring in rings(face):
     for (x,z),(X,Z)in zip(ring,np.roll(ring,-1,axis=0)):
      self.quad((x,y,z),(X,y,Z),(X,y-thick,Z),(x,y-thick,z),c)
 def disk(self,x,z,r,y,col,n=32):
  theta=np.arange(n)*2*pi/n
  q=np.vstack([np.c_[np.cos(theta)*r+x,np.full(n,y),np.sin(theta)*r+z],[x,y,z]])
  self.raw(q,[[n,(i+1)%n,i] for i in range(n)],col)
 def arc(self,x,z,r,y,w,col,a=0,b=2*pi,n=44):
  u=np.linspace(a,b,n+1)
  ring=lambda R:np.c_[x+R*np.cos(u),np.full(len(u),y),z+R*np.sin(u)]
  v=np.vstack([ring(r-w/2),ring(r+w/2)])
  f=np.arange(n)[:,None]+[0,1,n+2,0,n+2,n+1]
  self.raw(v,f.reshape(-1,3),col)
 def stroke(self,x,z,X,Z,y,w,col):
  dx=X-x;dz=Z-z;s=w/2/hypot(dx,dz);u=-dz*s;v=dx*s
  self.quad((x+u,y,z+v),(X+u,y,Z+v),(X-u,y,Z-v),(x-u,y,z-v),col)
 def border(self,x,z,w,h,y,t,col):
  for s in (-1,1):
   self.flat(x+s*w/2,z,t,h-t,y,col)
   self.flat(x,z+s*h/2,w+t,t,y,col)
 def face(self,a,b,c,d,color):self.quad(a,b,c,d,color)
 def orb(self,x,y,z,sx,sy,sz,c,n=7,m=4):
  t=np.arange(n)*2*pi/n
  v=[[x,y-sy,z],[x,y+sy,z]];f=[]
  for k in range(1,m):
   a=k*pi/m-pi/2
   for angle in t:v.append([x+sx*cos(angle)*cos(a),y+sy*sin(a),z+sz*sin(angle)*cos(a)])
  for i in range(n):
   i0=2+i;i1=2+(i+1)%n
   f.extend([[0,i0,i1],[1,i1+n*(m-2),i0+n*(m-2)]])
   for k in range(m-2):
    a=i0+n*k;b=i1+n*k;f.extend([[a,a+n,b+n],[a,b+n,b]])
  self.raw(v,f,c)
 def label(self,name,point,width,color,direction):
  td_signs.text(self,name,point,width,color,direction)
class Site:
 def __init__(self,key):
  self.key=key;self.short=SHORT[key];self.src=ROOT/'src/assets/models'/(key+'-lite.glb.gz')
  self.d,self.b,self.base=glb_parts(self.src.read_bytes())
  self.initialLength=len(self.b);self.static=Geometry(key);self.models={};self.places=defaultdict(list)
  self.originals=len(self.d['nodes']);self.inst={};self.changes=[];self.strip=[];self.rooms=[]
  self.walks=[];self.notes=[];self.entries=[];self.masks=[];self.field=[];self.counts=Counter();self.srcMeta=read(ROOT/'evidence'/('site-'+self.short+'.json'))
  self.computed=[];self.rng=np.random.default_rng(9175)
  for ni,node in enumerate(self.d['nodes']):
   inst=node.get('extensions',{}).get('EXT_mesh_gpu_instancing',{}).get('attributes',{})
   if inst:self.inst[ni]=array(self.d,self.b,inst['TRANSLATION']).copy()
  self.cache={};self.color={}
 def kit(self,name,callback):
  if name not in self.models:
   obj=self.models[name]=Geometry(self.key);obj.begin(name);callback(obj)
  return name
 def place(self,name,x,y,z,angle=0,scale=1):
  assert name in self.models,name
  self.places[name].append((float(x),float(y),float(z),float(angle),float(scale)));self.counts[name]+=1
 def protect(self,gap,name,buffer=0):
  if buffer:gap=gap.buffer(buffer)
  if not gap.is_empty:self.masks.append((gap,name))
 def edit(self,materials,fn,tag):
  # Work on index subsets only. No unrelated faces are resampled.
  for i,p in enumerate(self.d['meshes'][0]['primitives']):
   mat=p['material']
   if mat not in materials:continue
   if i not in self.cache:
    data=array(self.d,self.b,p['attributes']['POSITION']);index=array(self.d,self.b,p['indices']).reshape(-1,3)
    self.cache[i]=(data,index,np.ones(len(index),dtype=bool))
   data,index,keep=self.cache[i]
   n=0
   for a in range(0,len(index),130000):
    active=keep[a:a+130000];idx=np.nonzero(active)[0]
    if not len(idx):continue
    verts=data[index[a:a+130000][idx]]
    low=verts.min(1);high=verts.max(1);mid=(low+high)*.5
    remove=fn(mat,verts,low,high,mid)
    if remove is None:continue
    assert remove.shape==idx.shape
    active[idx[remove]]=False;n+=int(remove.sum())
   if n:self.strip.append(dict(tag=tag,mat=int(mat),removed=n,primitive=i))
 def flush(self):
  d=self.d
  for i,(data,index,keep) in self.cache.items():
   if keep.all():continue
   p=d['meshes'][0]['primitives'][i];a=d['accessors'][p['indices']];u=d['bufferViews'][a['bufferView']]
   x=index[keep].copy();assert len(x) or keep.size>0
   if not len(x):p['empty']=True;continue
   index[:len(x)]=x;index[len(x):]=0
   a['count']=x.size;u['byteLength']=x.nbytes
   if 'min'in a:a['min']=[int(x.min())];a['max']=[int(x.max())]
  d['meshes'][0]['primitives']=[p for p in d['meshes'][0]['primitives'] if 'empty'not in p]
  self.cache={}
  for ni,poses in self.inst.items():
   idx=d['nodes'][ni]['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION']
   a=array(d,self.b,idx)
   if not np.array_equal(a,poses):
    for i in np.flatnonzero(np.any(a!=poses,axis=1)):
     self.changes.append(dict(node=ni,index=int(i),before=a[i].tolist(),after=poses[i].tolist()))
    a[:]=poses
    d['accessors'][idx].update(min=a.min(0).tolist(),max=a.max(0).tolist())
  del a
 def finish(self):
  self.flush();doc=self.d
  from site_compact import compact
  self.b,trimmed=compact(doc,self.b)
  for title,obj in [('Site',self.static),*self.models.items()]:
   rows=self.places.get(title)
   if title!='Site' and not rows:continue
   if not obj.parts:continue
   counts=obj.emit(doc,self.b,name=title,feature='site',nodeinfo={'feature':'site','kind':title})
   node=doc['nodes'][-1]
   if rows:
    tr=np.array(rows);c=np.cos(tr[:,3]*-.5);s=np.sin(tr[:,3]*-.5)
    attrs={'TRANSLATION':add_vector(doc,self.b,tr[:,:3])}
    if np.any(s):attrs['ROTATION']=add_vector(doc,self.b,np.c_[s*0,s,s*0,c])
    if np.any(tr[:,4]!=1):attrs['SCALE']=add_vector(doc,self.b,np.tile(tr[:,4:5],(1,3)))
    node['extensions']={'EXT_mesh_gpu_instancing':{'attributes':attrs}}
   self.computed.append(dict(name=title,count=len(rows or [0]),modelTriangles=sum(counts.values()),draws=len(counts)))
  from vertex_order import optimize
  layout=optimize(doc,self.b,self.key)
  out=pack(doc,self.b);integrity=digest(out);stored=gzip.compress(out,compresslevel=4,mtime=0)
  target=ROOT/'src/assets/models'/(self.key+'-site.glb.gz')
  directory=ROOT/'evidence'
  prev=directory/('site-built-'+self.key+'.json')
  if target.exists() and digest(target.read_bytes())!=digest(stored):
   assert prev.is_file() and read(prev)['model']['gzipSha256']==digest(target.read_bytes()),'Untracked change in '+str(target)
  target.with_suffix('.tmp').write_bytes(stored);target.with_suffix('.tmp').replace(target)
  faces=draws=instances=0
  for node in doc['nodes']:
   if 'mesh' not in node:continue
   i=node.get('extensions',{}).get('EXT_mesh_gpu_instancing',{}).get('attributes',{}).get('TRANSLATION')
   n=doc['accessors'][i]['count'] if i is not None else 1
   if i is not None:instances+=n
   for part in doc['meshes'][node['mesh']]['primitives']:
    faces+=n*doc['accessors'][part['indices']]['count']//3;draws+=1
  m={'bytes':len(stored),'rawBytes':len(out),'sha256':integrity,'triangles':faces,'drawCalls':draws,'instances':instances,'parts':['./assets/models/'+target.name],'gzipSha256':digest(stored)}
  report=dict(key=self.key,base=self.base,model=m,compaction=trimmed,vertexOrder=layout,newMeshes=self.computed,detailSections=self.static.stats,removed=self.strip,moved=self.changes,entries=self.entries,walks=self.walks,notes=self.notes,fields=self.field,subgrade=self.rooms)
  write(prev,report)
  print(self.key,'triangles',faces,'draws',draws,'raw',len(out),'additions',len(self.computed),'trees/objects moved',len(self.changes),flush=True)
  return report
def boxmask(mid,b):
 x,z,X,Z=b
 return (mid[:,0]>x)&(mid[:,0]<X)&(mid[:,2]>z)&(mid[:,2]<Z)
def ground_mask(site):
 return sh.union_all([q for q,n in site.masks])
def clear_trees(s):
 # Keep the original number of plant instances and move trunk and canopy together.
 nodes={'xueyuan':[3,4,8,9,11,12],'shahe':[1,2,10,11,12,13],'hangzhou':[3,4,5,6,7]}[s.key]
 groups=defaultdict(list);invalid=ground_mask(s)
 if invalid.is_empty:return
 for i in nodes:
  for j,(x,y,z) in enumerate(s.inst[i]):groups[round(float(x),3),round(float(z),3)].append((i,j))
 sh.prepare(invalid)
 from shapely.strtree import STRtree
 inventory=read(ROOT/'evidence/base.json')['campuses'][s.key]['items']
 footprints=[Polygon(part['shell']) for b in inventory if b.get('target') and not b.get('feature') for part in b['foot'] if len(part['shell'])>2]
 safe=sh.union_all([p.buffer(1) for p in footprints if p.area>2 and p.area<30000])
 sh.prepare(safe)
 occupied=set(groups)
 for (x,z),ids in sorted(groups.items()):
  if not sh.intersects_xy(invalid,x,z):continue
  pts=sh.get_parts(sh.boundary(invalid));point=Point(x,z)
  near=min(pts,key=lambda p:p.distance(point));l=near.project(point);best=[]
  for h in (0,.56,-.56,2.9,-2.9,5,-5,8,-8,12,-12,17,-17,24,-24,30,-30,38,-38,48,-48):
   p=near.interpolate((l+h)%near.length)
   for radius in (1.08,1.82,2.86,4.3):
    for a in np.arange(8)*pi/4:
     X=round(p.x+radius*cos(a),3);Z=round(p.y+radius*sin(a),3)
     if sh.intersects_xy(invalid,X,Z) or sh.intersects_xy(safe,X,Z) or sh.dwithin(point,Point(X,Z),.24):continue
     if min([hypot(X-u,Z-v)for u,v in occupied if abs(X-u)<3 and abs(Z-v)<3]+[10])<2.45:continue
     if sh.distance(Point(X,Z),invalid)<.47:continue
     best.append((hypot(X-x,Z-z)+.1*abs(h),X,Z))
    if best:break
   if best:break
  if not best:raise ValueError(('no suitable neighbouring verge',s.key,x,z))
  _,X,Z=min(best);occupied.remove((x,z));occupied.add((X,Z))
  for ni,idx in ids:s.inst[ni][idx,[0,2]]=[X,Z]
