"""Independent validation of TD positions, original binary buffers and ten views."""
import numpy as np
import json,gzip,struct,hashlib,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(s):return json.loads((root/s).read_text('utf-8-sig'))
def unpack(p):
 blob=gzip.decompress((root/p).read_bytes())
 head=struct.unpack_from('<4sIII4s',blob); n=head[3]
 assert head[:3]==(b'glTF',2,len(blob))
 doc=json.loads(blob[20:n+20]);return doc,memoryview(blob)[28+n:],hashlib.sha256(blob).hexdigest()
def arr(d,b,i):
 a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
 dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
 cols={'VEC3':3,'VEC4':4,'SCALAR':1,'VEC2':2}[a['type']]
 vals=np.frombuffer(b,dtype=dtype,offset=v.get('byteOffset',0),count=cols*a['count']).reshape(-1,cols)
 assert vals.nbytes==v['byteLength'] and np.isfinite(vals).all()
 return vals
data=read('src/assets/campuses.json')['campuses']
reports={}
for key,tag in [('xueyuan','XY-TD'),('shahe','SH-TD')]:
 info=read(f'evidence/td-built-{key}.json');base=read(f'evidence/td-{key}.json')
 d0,b0,h0=unpack(f'evidence/td-base/{key}-lite.glb.gz');d,b,h=unpack(f'src/assets/models/{key}-lite.glb.gz')
 assert info['baseline']==h0==read('evidence/base.json')['campuses'][key]['assets']['lite']['sha256']
 site=read(f'evidence/site-built-{key}.json')
 assert info['model']['sha256']==h==site['base'] and site['model']['sha256']==data[key]['assets']['lite']['sha256']
 assert d['meshes'][:-1]==d0['meshes'] and d['nodes'][:-1]==d0['nodes']
 assert d['materials'][:len(d0['materials'])]==d0['materials']
 allowed=bytearray(b[:len(b0)])
 for t in info['treeChanges']:
  node=d['nodes'][t['node']];tag0=node['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION']
  a=arr(d,allowed,tag0);assert np.allclose(a[t['index']],t['to']);a[t['index']]=t['from']
 assert allowed==b0
 a,e=np.array(base['points'])[[0,-1]];forward=(e-a)/np.linalg.norm(e-a)
 width=np.array([-forward[1],forward[0]]);length=np.linalg.norm(e-a)
 if key=='xueyuan':assert forward[1]>.99
 else:assert forward[0]>.99
 nearest=9999;insiders=[]
 for no,node in enumerate(d['nodes'][1:-1],1):
  ij=node['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION']
  pts=arr(d,b,ij)[:,[0,2]]-a
  along=pts@forward;cross=np.abs(pts@width);interior=(along>0)&(along<length)
  if interior.any():nearest=min(nearest,np.min(cross[interior]))
  bad=np.flatnonzero(interior&(cross<4.12))
  if len(bad):insiders.extend([[no,int(i)]for i in bad])
 assert not insiders,insiders
 mesh=d['meshes'][-1];assert mesh['name'].startswith('TD | ')
 counts={};positions=[]
 for primitive in mesh['primitives']:
  at=primitive['attributes'];P=arr(d,b,at['POSITION']);normal=arr(d,b,at['NORMAL'])
  assert np.isfinite(P).all() and np.allclose(np.linalg.norm(normal,axis=1),1,atol=1e-4)
  assert np.allclose(P.min(axis=0),d['accessors'][at['POSITION']]['min'])
  F=arr(d,b,primitive['indices']).reshape(-1,3);assert F.max()<len(P)
  A,B,C=P[F].transpose(1,0,2);sizes=np.linalg.norm(np.cross(B-A,C-A),axis=1)
  assert sizes.min()>1e-8,(key,'degenerate triangles',np.sum(sizes<=1e-8))
  layer=d['materials'][primitive['material']]['extras']['layer'];counts[layer]=len(F)
  if layer=='td-fence':assert len(arr(d,b,at['TEXCOORD_0']))==len(P)
  positions.append(P)
 count=sum(counts.values())
 assert count==info['model']['triangles']-read('evidence/base.json')['campuses'][key]['assets']['lite']['triangles']
 rec=next(i for i in data[key]['items'] if i['id']==tag)
 mark=next(i for i in data[key]['landmarks'] if i['id']==tag)
 assert all(s in data[key]['sources']for s in rec['sourceIds'])
 assert mark['target']==rec['view'][0]
 stops=np.array(rec['td']['stops'])[:,[0,2]]-a
 assert len(stops)==10 and np.all(np.diff(stops@forward)>0) and abs(stops@width).max()<.01
 names=[r[0] for r in rec['td']['poses']];assert len(names)==14
 assert all(info['sections'][str(i).zfill(2)]>35 for i in range(1,11))
 assert len(np.array(rec['foot'][0]['shell']))==4
 assert sum(1 for n in data[key]['names'] if n['id']==tag)==1
 assert read('build/geometry.json')[key]['sha256']==site['model']['sha256']
 reports[key]=dict(length=round(float(length),2),width=8,baseline=h0,geometry=h,triangles=count,parts=counts,closestTreeOrFixtureAxisDistance=round(float(nearest),3),otherGeometryUnchanged=True,shiftedTrees=len(info['treeChanges'])//2,stations=names,modelBytes=read('build/geometry.json')[key]['bytes'],updatedGeometry=site['model']['sha256'])
 print(key,round(float(length),3),len(names),nearest,counts)
assert read('evidence/site-built-hangzhou.json')['base']==read('evidence/base.json')['campuses']['hangzhou']['assets']['lite']['sha256']
(root/'qa/td-geometry.json').write_text(json.dumps(reports,indent=2,ensure_ascii=False),'utf8')
