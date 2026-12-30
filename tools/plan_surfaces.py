"""Build 2D silhouettes from the actual model in the local x,z plane.

Only horizontal geometry with a known surface material is used. A street
silhouette does not imply a public right of way. The client gets tiny, static
SVG paths at 10 units / m, never the 3D buffers or a routing graph.
"""
from collections import defaultdict
from pathlib import Path
import hashlib, json, math
import numpy as np
import shapely as sh
from shapely.geometry import LineString
from sitekit import ROOT, array, glb_parts, parts
from site_bridges import LINKS
from observed_gardens import BRIDGES
from observed_xy import GARDEN

SURFACES = {
 'road': ('Warm grey asphalt','V4 | asphalt finishes','Site | road'),
 'walk': ('Sandstone paving','Fine pale paving','V2 pale paving','V2 granite paving',
          'V4 limestone paving','V4 | pavement finishes','Site | tile','Site | walk',
          'V4 | grey brick sidewalk','V3 pale entry paving','Site | pavers'),
 'water': ('Reflective water','V4 | pool finishes','Site | gardenwater',
           'Site | lotuswater','Site | shahelake')
}
MATERIALS = {label:kind for kind,labels in SURFACES.items() for label in labels}

def bridge_lines(key):
 if key=='hangzhou':
  for name,axis,loc,a,b,_,_,width,*_ in LINKS:
   yield ([(loc,a),(loc,b)] if axis else [(a,loc),(b,loc)]),width
  for a,b,width in BRIDGES:
   yield [a,b],width
  from ground_hz3 import BRIDGE
  yield BRIDGE
 if key=='xueyuan':
  x,z=GARDEN
  yield [(x+t*math.sin(.27),z+t*math.cos(.27)) for t in (-7.08,7.08)],2.85

def flight_groups(tris,areas):
 """Flights are identified by multiple contiguous, rising horizontal treads.
 Remove the unused underside of each solid step by keeping the highest face.
 """
 runs=[]
 if not tris:return runs
 t=np.concatenate(tris)
 size=np.ptp(t,axis=1)
 ok=(size[:,1]<.0003)&(np.minimum(size[:,0],size[:,2])>.18)&(np.minimum(size[:,0],size[:,2])<.52)&(np.maximum(size[:,0],size[:,2])>1.08)
 q=t[ok]
 bounds=np.c_[q.min(1),q.max(1)[:,[0,2]]].round(2)
 for name,x,z,X,Z in areas:
  pad=.37
  rows=bounds[(bounds[:,0]>x-pad)&(bounds[:,2]>z-.3)&(bounds[:,3]<X+pad)&(bounds[:,4]<Z+.3)]
  groups=defaultdict(dict)
  for w,y,n,e,s in rows:
   axis=int(e-w>s-n)
   a,b,c,d=(n,s,w,e) if axis else (w,e,n,s)
   heights=groups[axis,c,d]
   heights[a,b]=max(heights.get((a,b),-10),y)
  for (axis,c,d),HH in groups.items():
   run=[]
   def save():
    if len(run)>=5 and abs(run[-1][2]-run[0][2])>.5:
     runs.append([name,axis,float(c),float(d),float(run[0][0]),float(run[-1][1]),len(run),int(run[-1][2]<run[0][2])])
   for (a,b),y in sorted(HH.items()):
    if run and (abs(a-run[-1][1])>.08 or not (.08<abs(y-run[-1][2])<.26)):
     save();run=[]
    run.append((a,b,y))
   save()
 return runs

def read_faces(blob,areas):
 d,b,_=glb_parts(blob)
 layers=defaultdict(list);treads=[]
 for n in d['nodes']:
  if 'mesh' not in n or n.get('extensions',{}).get('EXT_mesh_gpu_instancing'):continue
  for p in d['meshes'][n['mesh']]['primitives']:
   label=d['materials'][p['material']]['name']
   kind=MATERIALS.get(label)
   survey=areas and label in ('Site | paint','Site | stone','Site | tile','Site | walk','Site | lawn')
   if not(kind or survey):continue
   assert not any(k in n for k in ('translation','rotation','scale','matrix')),n['name']
   vert=array(d,b,p['attributes']['POSITION'])
   f=array(d,b,p['indices']).reshape(-1,3)
   if survey:
    lower=(vert[:,1]>-3.5)&(vert[:,1]<.49)
    steps=vert[f[lower[f].all(1)]].astype('d')
    if label=='Site | lawn':
     inbeds=(np.ptp(steps[:,:,1],axis=1)<.012)&(steps[:,0,1]<-.69)
     if inbeds.any():layers['bed'].append(steps[inbeds][:,:,[0,2]])
    else:treads.append(steps)
   if not kind:continue
   floor=(vert[:,1]>=-.08)&(vert[:,1]<.78)
   tri=vert[f[floor[f].all(1)]].astype('d')
   tri=tri[np.ptp(tri[:,:,1],axis=1)<.036]
   area=np.abs(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,1]*.5)
   if not len(tri):continue
   layers[kind].append(tri[area>.014][:,:,[0,2]])
 return layers,flight_groups(treads,areas)

def outline(shape,eps):
 # Keep islands and courtyard holes. A decimetre grid avoids cumulative drift
 # over successive deltas and keeps the paths short on the wire.
 reduced=sh.set_precision(shape.simplify(eps),.1)
 lines=[]; count=0
 for p in sorted(parts(reduced),key=lambda q:-q.area):
  if p.area<1.2:continue
  for ring in (p.exterior,*p.interiors):
   if len(ring.coords)<4:continue
   a=np.rint(np.array(ring.coords)[:-1]*10).astype(int)
   if abs(sh.Polygon(a).area)<75:continue
   lines.append('M%d %dl'%(a[0,0],a[0,1])+' '.join(map(str,np.diff(a,axis=0).flatten().tolist())).replace(' -','-')+'z')
   count+=len(a)
 return ''.join(lines),count

def extract(key,blob,areas):
 layers,flights=read_faces(blob,areas)
 result={};stats={}
 for kind,arrays in layers.items():
  faces=sh.polygons(np.concatenate(arrays))
  geom=sh.union_all(faces,grid_size=.03)
  if key=='xueyuan' and kind=='water':
   # The raised reed bed sits above an uninterrupted reflection plane.
   from sight_islet import island
   geom=geom.difference(island())
  if kind!='water':
   geom=geom.buffer(.096,quad_segs=1,join_style='mitre',mitre_limit=1.7).buffer(-.096,quad_segs=1,join_style='mitre',mitre_limit=1.7)
  result[kind],size=outline(geom,{'walk':.26,'road':.21,'water':.16,'bed':.14}[kind])
  stats[kind]={'area':round(geom.area,1),'vertices':size,'triangles':len(faces)}
 bridges=[LineString(line).buffer(width/2,cap_style='flat') for line,width in bridge_lines(key)]
 if bridges:
  result['bridge'],size=outline(sh.union_all(bridges),.02)
  stats['bridge']={'count':len(bridges),'vertices':size}
 assert all(stats[k]['vertices']>50 and stats[k]['area']>0 and result[k] for k in SURFACES),stats
 return {'paths':result,'stats':stats,'flights':flights}

def plan_data():
 data=json.loads((ROOT/'evidence/plan.json').read_text('utf8'))
 rev=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
 stats={}
 for key,c in data.items():
  blob=(ROOT/'src/assets/models'/(key+'-site.glb.gz')).read_bytes()
  model=hashlib.sha256(blob).hexdigest()
  areas=[(b['id'],*sh.Polygon(f['shell']).bounds) for b in c['items'] if b.get('groundKind')=='courtyard' for f in b['foot']]
  crossings=hashlib.sha256(repr([areas,list(bridge_lines(key))]).encode()).hexdigest()
  cache=ROOT/'build'/('plan-'+key+'.json')
  stamp=[rev,model,crossings]
  record=json.loads(cache.read_bytes()) if cache.exists() else {}
  if record.get('stamp')!=stamp:
   record=dict(stamp=stamp,**extract(key,blob,areas))
   cache.write_text(json.dumps(record,separators=(',',':')),'utf8')
  c['paths']=record['paths']
  c['flights']=record['flights']
  n=sum(len(p) for p in c['paths'].values())
  stats[key]=dict(model=model,bytes=n,flights=c['flights'],**record['stats'])
  print('plan',key,n,record['stats'])
 dest=ROOT/'qa/observed';dest.mkdir(exist_ok=True,parents=True)
 (dest/'plan-geometry.json').write_text(json.dumps(stats,indent=2),'utf8')
 return json.dumps(data,ensure_ascii=False,separators=(',',':'))
