"""Append a Beihang TD corridor to a reviewed glTF, retaining the original geometry.
Local axes are station distance, elevation from track surface, right of travel.
"""
from pathlib import Path
import numpy as np
from collections import defaultdict
import gzip, json, math, struct, zlib, hashlib
import td_signs
ROOT=Path(__file__).resolve().parents[1]
def digest(x):return hashlib.sha256(x).hexdigest()
def read(obj):return json.loads(Path(obj).read_text('utf-8-sig'))
def write(obj,data):Path(obj).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
sides=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]],dtype='i')
unit=np.array([[(1 if i&4 else -1)*.5,(1 if i&2 else -1)*.5,(1 if i&1 else -1)*.5] for i in range(8)])
def make_net():
 # Repeating, alpha-tested diamond chain link. No external texture requests.
 def block(k,x):return struct.pack('>I',len(x))+k+x+struct.pack('>I',zlib.crc32(k+x))
 n=64
 y,x=np.indices((n,n))
 edge=np.minimum(abs((x+y+n/2)%n-n/2),abs((x-y+n/2)%n-n/2))
 rgba=np.full((n,n,4),255,'u1')
 rgba[:,:,3]=np.clip((2.55-edge)*255,0,255).astype('u1')
 line=b''.join(b'\0'+row.tobytes() for row in rgba)
 return b'\x89PNG\r\n\x1a\n'+block(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+block(b'IDAT',zlib.compress(line,9))+block(b'IEND',b'')
class Course:
 def __init__(self,key,route):
  self.key=key;self.xy=key=='xueyuan';self.route=route
  a,b=np.array(route['points'],float)[[0,-1]]
  self.L=float(np.linalg.norm(b-a));dx,dz=(b-a)/self.L
  self.centre=a;self.axis=np.array([dx,dz]);self.perp=np.array([-dz,dx])
  self.base=route['modelBaseY'];self.floor=self.base+.22
  self.rot=np.array([[dx,0,dz],[0,1.,0],[-dz,0,dx]])
  self.origin=np.array([a[0],self.floor,a[1]])
  self.parts=defaultdict(list);self.net=[];self.stats={};self.section='site';self.m=1
 def world(self,v,n=3):return (np.array(v)@self.rot+self.origin).round(n).tolist()
 def begin(self,k):self.section=k;self.stats[k]=0
 def raw(self,v,f,mat):
  t=np.asarray(v,dtype='f')[np.array(f,dtype='i')].reshape(-1,3,3)
  if not len(t):return
  self.parts[mat].append(t)
  self.stats[self.section]=self.stats.get(self.section,0)+len(t)
 def quad(self,a,b,c,d,mat):self.raw([a,b,c,d],[[0,1,2],[0,2,3]],mat)
 def box(self,x,y,z,l,h,w,mat):
  assert min(l,h,w)>0
  self.raw(unit*[l,h,w]+[x,y,z],sides,mat)
 def beam(self,a,b,width,thick,mat):
  a=np.asarray(a);b=np.asarray(b);u=b-a;L=np.linalg.norm(u)
  assert L>1e-5
  w=np.cross(u,[0,1,0]);w=w/np.linalg.norm(w) if abs(u[1])<L*.999999 else np.array([0,0,1])
  v=np.cross(w,u)/L
  self.raw(unit@np.array([u,v*thick,w*width])+(a+b)/2,sides,mat)
 def pipe(self,a,b,r,col,n=8):
  a=np.array(a);b=np.array(b);u=b-a;u=u/np.linalg.norm(u)
  w=np.cross([0,1,0] if abs(u[1])<.95 else [0,0,1],u);w=w/np.linalg.norm(w)
  v=np.cross(u,w);q=(np.arange(n)*2*math.pi/n).reshape(-1,1)
  t=r*(np.cos(q)*w+np.sin(q)*v);p=np.vstack([a+t,b+t])
  f=[]
  for i in range(n):
   j=(i+1)%n;f+=[[i,j,j+n],[i,j+n,i+n]]
  for i in range(1,n-1):f+=[[0,i+1,i],[n,n+i,n+i+1]]
  self.raw(p,f,col)
 def post(self,x,z,y0,y1,r,col,n=8):self.pipe([x,y0,z],[x,y1,z],r,col,n)
 def mesh(self,x0,z0,x1,z1,b,h):
  self.net.append(([[x0,b,z0],[x1,b,z1],[x1,h,z1],[x0,h,z0]],math.hypot(x0-x1,z0-z1),h-b))
 def text(self,string,p,w,col,back=False):td_signs.text(self,string,p,w,col,'east' if back else 'west')
 def emit(self,doc,out,*,name='TD',feature='TD',nodeinfo=None):
  doc.setdefault('images',[]);doc.setdefault('textures',[]);doc.setdefault('samplers',[])
  def add_view(b,target=None):
   out.extend(b'\0'*(-len(out)%4));v=dict(buffer=0,byteOffset=len(out),byteLength=len(b))
   if target:v['target']=target
   doc['bufferViews'].append(v);out.extend(b);return len(doc['bufferViews'])-1
  def data(arr,typ,kind=5126):
   x=np.ascontiguousarray(arr,dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[kind])
   assert np.isfinite(x).all() and len(x)
   a=dict(bufferView=add_view(x.tobytes(),34963 if typ=='SCALAR' else 34962),count=len(x),type=typ,componentType=kind)
   if typ=='VEC3':a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
   if kind==5121:a['normalized']=True
   doc['accessors'].append(a);return len(doc['accessors'])-1
  title=name;result=[];counts={}
  def emit_layer(layer,v,f,n,c,uv=None):
   if feature=='site' and len(f)>1:
    # Shared rail endpoints can emit the same face twice. Compare only
    # welded vertex IDs in one finish. Cyclic rotations have the same
    # winding. Preserve distinct normals, seams, colours and back faces.
    anchor=f.argmin(axis=1)
    cycle=np.take_along_axis(f,(anchor[:,None]+np.arange(3))%3,axis=1)
    keys=np.ascontiguousarray(cycle).view(np.dtype((np.void,3*f.itemsize))).ravel()
    first=np.unique(keys,return_index=True)[1]
    if len(first)<len(f):f=f[np.sort(first)]
    if layer=='paint' and (title=='Site' or 'volley' in title.lower()):
     from sight_faces import opposite_caps
     v,f,n,c=opposite_caps(v,f,n,c)
   pbr=dict(baseColorFactor=[1,1,1,1],roughnessFactor=.72,metallicFactor=.035)
   mat=dict(name=title+' | '+layer,extras={'layer':feature.lower()+'-'+layer},doubleSided=True,pbrMetallicRoughness=pbr)
   if layer=='stone':pbr.update(roughnessFactor=.96,metallicFactor=0)
   if layer=='skin':pbr.update(roughnessFactor=.54,metallicFactor=.109)
   if layer=='glint':pbr.update(roughnessFactor=.237,metallicFactor=.714)
   if layer=='carved':pbr.update(roughnessFactor=.915,metallicFactor=.014)
   if layer=='patina':pbr.update(roughnessFactor=.485,metallicFactor=.368)
   if layer=='steel':pbr.update(roughnessFactor=.42,metallicFactor=.53)
   if layer=='water':pbr.update(roughnessFactor=.19,metallicFactor=.24)
   if layer=='caseglass':
    pbr.update(roughnessFactor=.22,metallicFactor=.16);pbr['baseColorFactor'][3]=.184;mat['alphaMode']='BLEND'
   if layer=='cover':
    pbr['baseColorFactor'][3]=.78;pbr['roughnessFactor']=.33;mat['alphaMode']='BLEND'
   if uv is not None:
    doc['images'].append(dict(name=title+' diamond net',bufferView=add_view(make_net()),mimeType='image/png'))
    doc['samplers'].append(dict(wrapS=10497,wrapT=10497,minFilter=9987,magFilter=9729))
    doc['textures'].append(dict(sampler=len(doc['samplers'])-1,source=len(doc['images'])-1))
    pbr['baseColorTexture']=dict(index=len(doc['textures'])-1)
    mat.update(alphaMode='MASK',alphaCutoff=.4)
   idx=len(doc['materials']);doc['materials'].append(mat)
   attrs=dict(POSITION=data(v@self.rot+self.origin,'VEC3'),NORMAL=data(n@self.rot,'VEC3'),COLOR_0=data(c,'VEC4',5121))
   if uv is not None:attrs['TEXCOORD_0']=data(uv,'VEC2')
   result.append(dict(attributes=attrs,indices=data(f.reshape(-1),'SCALAR',5125 if len(v)>65535 else 5123),material=idx))
   counts[layer]=len(f)
  tables=defaultdict(list)
  def rgb(code):
   a=np.frombuffer(bytes.fromhex(code[1:]),'u1')/255
   return np.r_[np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4),1]*255
  for name,items in self.parts.items():
   layer,color=name.split(':') if ':' in name else ('paint',name)
   tri=np.concatenate(items);n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
   norm=np.linalg.norm(n,axis=1);ok=norm>1e-8;tri=tri[ok];n=n[ok]/norm[ok,None]
   v=tri.reshape(-1,3);nn=np.repeat(n,3,axis=0)
   if layer in ('skin','glint','carved','patina'):
    # Average the normals of smooth curved patches, retaining creases above
    # 50 degrees. The vertex positions and the joint between colours stay put.
    coords=np.ascontiguousarray(v).view('V12').ravel()
    _,group=np.unique(coords,return_inverse=True)
    group=group.reshape(-1)
    summed=np.zeros((len(tri)*3,3))
    np.add.at(summed,group,nn)
    length=np.linalg.norm(summed,axis=1)
    avg=summed/np.maximum(length,1e-8)[:,None]
    aligned=np.einsum('ij,ij->i',avg[group],nn)>.643
    nn[aligned]=avg[group[aligned]]
   # Weld only vertices sharing a normal and finish.
   q=np.c_[v.round(5),nn.round(5)];q[q==0]=0
   _,first,inv=np.unique(np.ascontiguousarray(q).view('V24').ravel(),return_index=True,return_inverse=True)
   tables[layer].append((v[first],inv.reshape(-1,3),nn[first],np.tile(np.rint(rgb(color)),(len(first),1))))
  for layer,entries in tables.items():
   vv=[];ff=[];nn=[];cc=[];start=0
   for v,f,n,c in entries:
    vv.append(v);nn.append(n);cc.append(c);ff.append(f+start);start+=len(v)
   emit_layer(layer,*[np.concatenate(v) for v in (vv,ff,nn,cc)])
  verts=[];uv=[];idx=[];nn=[]
  for vs,length,high in self.net:
   a,b,c,d=map(np.array,vs);n=np.cross(b-a,c-a);n=n/np.linalg.norm(n)
   i=len(verts);verts.extend(vs);idx.extend([[i,i+1,i+2],[i,i+2,i+3]]);nn.extend([n]*4)
   uv.extend([[0,0],[length/.128,0],[length/.128,high/.154],[0,high/.154]])
  if verts:emit_layer('fence',np.array(verts),np.array(idx),np.array(nn),np.tile(np.rint(rgb('#315f50' if self.xy else '#607882')),(len(verts),1)),uv)
  mesh=len(doc['meshes']);node=len(doc['nodes'])
  doc['meshes'].append(dict(primitives=result,name=title+' | '+self.key+(' | ten stations' if feature=='TD' else '')))
  doc['nodes'].append(dict(mesh=mesh,name=title+' | '+self.key,extras=nodeinfo if nodeinfo is not None else dict(feature='TD',stations=10)))
  doc['scenes'][doc.get('scene',0)]['nodes'].append(node)
  return counts
