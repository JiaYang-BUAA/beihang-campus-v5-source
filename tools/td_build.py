"""Two surveyed TD exercise corridors with ten photo-based stations each."""
from td_mesh import *
import mapbox_earcut as earcut
from collections import OrderedDict
TITLES=['连跳矮墙','肋木屏障','组合双杠','V 型坡沟','组合云梯','独木桥和梅花桩','跳跃水池','翻越板墙','鱼跃龙门','登上攀下台']
# Distances are estimated stations in a reference span of 180 m, scaled to each site.
STATIONS=[27.6,41.8,54,72.4,85,102,124,140,149,161]
RED='#b95847'; WHITE='#e1e5df'; ALU='#a7b6bd'; DARK='#354e55'
def layout(g):
 g.rail='#279ccd' if g.xy else '#4da6d1'
 g.wire='#19513e' if g.xy else '#748e97'
 g.wall='#eeb46a' if g.xy else '#6cb9dc'
 g.m=g.L/180
 g.begin('surface')
 # Recessed pools sit between the track slabs, not on a duplicate overlay.
 bays=[(49.8,58.2),(81,89),(96.5,107.5),(119.6,121.1),(123.8,125.5),(128.3,130.2)]
 last=0.
 for lo,hi in bays+[(180,180)]:
  g.box((lo+last)*g.m/2,-.117,0,(lo-last)*g.m,.234,7.94,RED if g.xy else '#b45443')
  if hi>lo:
   x=(hi+lo)*.5*g.m;l=(hi-lo)*g.m
   g.box(x,-.183,0,l,.092,7.94,'#768b87')
   for side in (-1,1):g.box(x,-.074,side*3.815,l,.148,.31,'#a09080')
   # Use a separate water finish. Campus seasonal controls only apply to the reservoir.
   g.quad((x-l/2,-.074,-3.66),(x-l/2,-.074,3.66),(x+l/2,-.074,3.66),(x+l/2,-.074,-3.66),'water:#567f92')
  last=hi
 for side in (-1,1):
  z=side*4.03
  g.box(g.L/2,-.111,z,g.L,.275,.12,'#b3a598')
  # Continuous rails and modular chain link.
  count=round(g.L/3.15)
  for i in range(count+1):
   u=.06+(g.L-.12)*i/count
   g.post(u,z,.015,3.04,.046,g.wire)
   g.post(u,z,.01,.135,.074,'#7c8986')
  for h in [.113,2.985]:g.pipe((0,h,z),(g.L,h,z),.035,g.wire)
  g.mesh(.04,z,g.L-.04,z,.125,2.98)
 # A flush apron connects the turnstiles to the surrounding paths.
 for end,length in [(0,12.75 if g.xy else 11.1),(g.L,9.8 if g.xy else 6.2)]:
  sign=1 if end==g.L else -1
  shade='#c9987b' if g.xy else '#b8a798'
  g.box(end+sign*length/2,-.206,0,length,.128,8.30,shade)
  # Shallow incline into the gate, with closed sides.
  ex=end+sign*1.55
  g.quad([end,.001,-4.15],[end,.001,4.15],[ex,-.14,4.15],[ex,-.14,-4.15],shade)
  for v in [-4.15,4.15]:
   g.raw([[ex,-.141,v],[end,-.141,v],[end,0,v]],[[0,1,2]],shade)
  for i in range(2,int(length)+1):
   g.box(end+sign*i,-.138,0,.016,.01,8.27,'#a38e7c')
  for v in [-3,-1.5,0,1.5,3]:
   g.box(end+sign*(1.55+length)/2,-.14,v,length-1.55,.008,.014,'#ab9481')
 if g.xy:
  # The strip visible between the stadium and court fences is paved.
  for z in [-5.46,5.46]:
   g.box(g.L/2,-.195,z,g.L,.106,2.70,'#c9baa7')
   for v in [-1,1]:g.box(g.L/2,-.131,z+v*1.298,g.L,.038,.101,'#aaa497')
 # Wall-side light standards as seen on both campuses.
 g.begin('lighting')
 for i in range(9):
  u=(7.8+i*20.8)*g.m;z=(4.39 if g.xy else 4.12)
  g.post(u,z,-.225,5.65,.057,'#788789')
  g.post(u,z,-.22,.32,.14,'#83918b',10)
  g.beam([u,5.18,z],[u,5.44,z-.86],.057,.074,'#637572')
  g.box(u,5.428,z-.93,.206,.10,.55,'#687776')
  g.box(u,5.367,z-.93,.165,.035,.48,'#eae5c5')
 for is_entry in (True,False):arch(g,is_entry)
 if not g.xy:
  g.box(g.L-2.42,.49,-4.54,.81,1.42,.62,'#a9b9ae')
  g.box(g.L-2.42,1.22,-4.54,.89,.07,.69,'#75827b')
  for j in range(4):g.box(g.L-2.42,.175+j*.055,-4.221,.58,.024,.02,'#59736e')
def arch(g,entry):
 g.begin('entrance' if entry else 'exit')
 x=(lambda s:s if entry else g.L-s)
 c='#428fbb' if g.xy else '#aac0cc'
 r='#46778a' if g.xy else '#566a76'
 f=g.wire
 for s in (-1,1):
  for u in [1.22,5.2]:
   g.post(x(u),3.42*s,.01,2.93,.135,c,14)
   g.post(x(u),3.42*s,.01,.3,.18,'#7c9aaf',12)
   g.beam((x(u),2.21,s*3.43),(x(u),3.11,s*2.59),.08,.094,r)
   g.beam((x(u),2.4,s*3.42),(x(2.8),2.9,s*3.42),.052,.052,r)
  g.beam((x(.83),2.9,s*3.42),(x(5.6),2.9,s*3.42),.118,.14,r)
 # Shallow barrel vault, ribs, fascia and translucent panels.
 def elev(z):return 3.56-.046*z*z
 spans=np.linspace(-3.91,3.91,25)
 for a,b in zip(spans,spans[1:]):
  for u in (.83,3.17,5.58):
   g.beam((x(u),elev(a),a),(x(u),elev(b),b),.088,.135,r)
  g.quad([x(.835),elev(a)+.021,a],[x(5.58),elev(a)+.021,a],[x(5.58),elev(b)+.021,b],[x(.835),elev(b)+.021,b],'cover:#359ad3' if g.xy else 'cover:#9cc8d9')
 for z in spans[::4]:
  g.beam([x(.88),elev(z),z],[x(5.55),elev(z),z],.059,.085,r)
 # Site photographs show this inscription across the curved *entrance* fascia.
 if entry:
  for k,ch in enumerate('北航体能锻炼走廊'):
   z=(k-3.5)*.902;y=elev(z)
   g.box(x(.724),y+.1,z,.06,.33,.037,'#815b32')
   g.text(ch,(x(.663),y+.24,z),.64,'#80572c')
   g.text(ch,(x(.638),y+.256,z),.627,'#ebbb5e')
 # Partial sliding gate leaves on both sides, open at the centre.
 for side in [-1,1]:
  for z in (1.93,3.96):g.post(x(.15),side*z,0,2.61,.053,f)
  for y in (.13,2.48):g.pipe((x(.15),y,side*1.95),(x(.15),y,side*3.98),.038,f)
  g.mesh(x(.15),side*1.95,x(.15),side*3.96,.14,2.45)
 g.beam([x(.15),2.53,-3.98],[x(.15),2.53,3.98],.082,.12,f)
 # Gates, stainless barriers and dark card readers.
 for z in np.linspace(-2.68,2.68,7):
  g.box(x(3.09),.498,z,.48,.995,.159,'#99a6a7')
  g.box(x(3.09),1.022,z,.52,.073,.184,'#405960')
  g.box(x(3.05),1.070,z,.154,.029,.118,'#1a9295')
  g.box(x(2.844),.928,z,.024,.047,.112,'#79d6ad')
  g.box(x(3.09),.072,z,.55,.14,.215,'#57656c')
  if z<2.67:
   for j in range(3):
    a=math.pi*2*j/3
    g.pipe([x(3.08),.735,z+.08],[x(3.08+.38*math.sin(a)),.735+.38*math.cos(a),z+.54],.017,'#757f7c',6)
 for side in (-1,1):
  for z in (side*2.93,side*3.67):
   g.post(x(1.4),z,0,.984,.033,ALU)
   g.post(x(4.7),z,0,.984,.033,ALU)
   for y in [.53,.97]:g.beam([x(1.4),y,z],[x(4.7),y,z],.044,.044,ALU)
 if entry:
  g.box(.11,2.126,1.48,.11,.55,1.03,'#197ca1')
  g.text('安全提示',(.043,2.216,1.48),.69,WHITE)
  for y in [1.999,2.059,2.119]:g.box(.048,y,1.48,.012,.016,.80,WHITE)
  g.box(.082,2.19,3.16,.124,.406,1.14,'#36322b')
  g.text('注意安全',(.006,2.19,3.16),.928,'#ee6240')
 else:
  g.box(x(.882),2.47,0,.10,.37,1.25,'#146751')
  g.text('出口',(x(.948),2.47,0),.56,WHITE)
def mural(g,u,k):
 # Interpret the subjects of the 2015 Shahe aviation paintings with original
 # simple, solid-colour silhouettes. No photographs are used as textures.
 def face(points,col,depth=0):
  v=np.array(points,dtype='f')
  f=earcut.triangulate_float32(v,np.array([len(v)],dtype='u4')).reshape(-1,3)
  g.raw([[u-.107-.0025*depth,y,z]for z,y in points],f,col)
 def disc(z,y,rx,ry,col,layer):
  face([(z+rx*math.cos(a),y+ry*math.sin(a)) for a in np.arange(20)*math.pi/10],col,layer)
 if k==0:
  face([(-3.9,.34),(-3.25,.41),(-2.4,.29),(-1.75,.17),(-1.08,.25),(-.52,.15),(.43,.24),(1.36,.19),(2.05,.32),(2.52,.47),(3.14,.31),(3.9,.45),(3.9,.006),(-3.9,.006)],'#288552')
  for z in [-3,-1.85,.61,1.11,2.28]:disc(z,.523,.193,.036,'#bce2e7',1)
  face([(-1.02,.295),(-.51,.372),(-.28,.567),(-.222,.57),(-.28,.373),(.257,.393),(.32,.424),(.481,.422),(.364,.34),(-.264,.29),(-.061,.073),(-.183,.073),(-.541,.274)],'#ef6d40',3)
  for z in [1.88,2.81]:
   for a in [-.16,0,.16]:g.beam((u-.122,.18,z+a),(u-.122,.50,z+a+.081),.015,.019,'#c18d5c')
  for y in [.201,.498]:g.box(u-.128,y,2.33,.021,.043,1.66,'#faedca')
  disc(2.34,.31,.44,.075,'#f8f2de',6)
  disc(2.39,.305,.094,.112,'#6f4a39',7)
  disc(2.39,.305,.039,.044,'#d6d5aa',8)
 elif k==1:
  for z in [-2.93,0,2.93]:
   disc(z,.252,.165,.183,'#f2ba44' if z==0 else '#167a92',1)
   face([(z-.083,.104),(z+.083,.104),(z+.032,.035),(z-.032,.035)],'#b07144',2)
  g.text('BUAA',(u-.134,.43,-1.72),.88,'#f8efd8');g.text('UAV',(u-.134,.18,-1.72),.42,'#f8efd8')
  for z in [.7,1.64]:face([(z-.7,.01),(z,.325),(z+.9,.01)],'#358763',1)
 elif k==2:
  for s in (-1,1):
   face([(0,.252),(s*1.18,.329),(s*3.57,.536),(s*3.03,.353),(s*1.93,.254),(0,.17)],WHITE,2)
   disc(s*1.055,.193,.145,.128,WHITE,3);disc(s*1.055,.193,.102,.092,'#283969',4)
  disc(0,.267,.282,.251,'#eef3f5',5);disc(0,.366,.19,.064,'#447498',6)
  face([(-.071,.381),(0,.657),(.071,.381)],WHITE,4)
 elif k==3:
  for a in range(36):disc(3.73*math.sin(37*a),.066+.52*(a%7)/7,.013,.014,'#f1e2b4',1)
  disc(-2.44,.367,.25,.24,'#f5b046',3);disc(.414,.315,.29,.279,'#327bc5',2)
  face([(.12,.331),(.363,.52),(.57,.44),(.399,.24),(.335,.15),(.23,.28)],'#65b972',3)
  face([(1.56,.12),(2.25,.29),(2.6,.592),(2.94,.25),(3.4,.091),(2.58,.167)],'#d6e9f5',3)
 else:
  for i in range(11):
   z=i*.68-3.4;y=.32+.061*math.sin(i)
   face([(z-.23,y),(z,y+.206),(z+.234,y),(z,y-.224)],['#ed7345','#eabd23','#f9e6b7'][i%3],2)
   g.beam([u-.129,y-.13,z],[u-.129,y+.16,z],.01,.012,'#244c67')


def obstacle_wall(g,u,h,hole=False):
 if not hole:
  g.box(u,h*.5,0,.219,h,7.89,g.wall)
  # The two narrow side steps are separate from the broad central panel.
  for s in (-1,1):
   for i in range(3):
    rise=.32*(3-i)
    for sign in [-1,1]:g.box(u+sign*(.30+.35*i),rise/2,3.47*s,.353,rise,.823,g.wall)
  return
 # Front and rear faces triangulated around *real* openings plus the reveal.
 contour=np.array([[-3.94,0.],[3.94,0.],[3.94,h],[-3.94,h]])
 rings=[contour]
 for z in [-3.08,-1.55,0,1.55,3.08]:
  rings.append(np.array([(z+.427*math.cos(a),.745+.427*math.sin(a)) for a in np.arange(28)*math.pi/14]))
 vs=np.vstack(rings).astype('f')
 fs=earcut.triangulate_float32(vs,np.cumsum([len(r)for r in rings],dtype='u4')).reshape(-1,3)
 for d in [-1,1]:g.raw([[u+.095*d,y,z]for z,y in vs],fs,g.wall)
 for j,ring in enumerate(rings):
  for (z,y),(w,h) in zip(ring,np.roll(ring,-1,axis=0)):
   g.quad([u-.095,y,z],[u+.095,y,z],[u+.095,h,w],[u-.095,h,w],g.wall if not j else ('#d49958'if g.xy else '#6e9cb9'))
def obstacles(g):
 blue=g.rail;k=g.m
 g.begin('01')
 for i in range(6 if g.xy else 5):
  u=((21.6+2.52*i) if g.xy else (19.3+3.58*i))*k
  c=g.wall if g.xy else ['#248bc3','#78bed6','#35448c','#30334d','#4f91bb'][i]
  g.box(u,.332,0,.206,.664,7.849,c)
  g.box(u,.673,0,.214,.02,7.86,'#dfb480' if g.xy else '#79b8d0')
  if not g.xy:mural(g,u,i)
 g.begin('02')
 for u in [40.2*k,43.12*k]:
  for z in [-3.78,-1.91,0,1.91,3.78]:
   g.post(u,z,-.01,2.025,.055,blue,10)
   g.post(u,z,0,.104,.08,DARK)
  for i in range(6):
   h=.39+i*.317
   g.pipe([u,h,-3.80],[u,h,3.80],.039 if i!=5 else .06,blue,10)
 g.begin('03')
 for z in np.linspace(-3.14,3.14,6):
  for d in [-1,1]:
   v=z+d*.297
   for x in [49.52,53.97,58.48]:
    g.post(x*k,v,-.131,1.152,.036,blue)
    g.post(x*k,v,-.126 if x==53.97 else -.015,.06,.058,DARK)
   g.pipe([49.52*k,1.152,v],[58.48*k,1.152,v],.039,blue,10)
 g.begin('04')
 for z in [-3,-1.5,0,1.5,3]:
  lo=68.45*k;hi=76.35*k
  # Five ridges, with foot strips on both sloping sides.
  for side in (-1,1):
   g.quad([lo,0,z+side*.669],[hi,0,z+side*.669],[hi,.774,z],[lo,.774,z],'#bed5dc')
   for n in range(1,5):
    y=n*.15;v=z+side*(.67-y*.863)
    g.box((hi+lo)/2,y,v,hi-lo,.014,.025,'#95b0be')
  for u in [lo,hi]:g.raw([[u,0,z-.669],[u,0,z+.669],[u,.774,z]],[[0,1,2]],'#b3cbd9')
  g.beam([lo,.781,z],[hi,.781,z],.037,.016,WHITE)
 g.begin('05')
 for z in [-3.03,-1.52,0,1.52,3.03]:
  for s in [-1,1]:
   v=z+s*.443
   for x in [80.79,89.19]:
    g.post(x*k,v,0,2.333,.057,blue)
    g.post(x*k,v,0,.086,.083,DARK)
   for y in [2.289,.23]:g.pipe([80.79*k,y,v],[89.19*k,y,v],.052,blue)
  for u in np.linspace(80.79*k,89.19*k,22):
   g.pipe([u,2.29,z-.45],[u,2.29,z+.45],.024,blue,8)
   if z==-3.03 and g.xy:g.pipe([u,.23,z-.45],[u,.23,z+.45],.028,blue,8)
 for s in [-1,1]:
  for h in [.346,.65,.958,1.256]:
   g.pipe((80.8*k,h,3.52*s),(80.8*k,h,3.911*s),.028,blue)
 g.begin('06')
 for z in [-1.71,1.71]:
  for i,u in enumerate(np.linspace(97.02,106.98,13)):
   for t in [-1,1]:
    a=z+.734*t+.263*(1 if i%2 else -1)
    g.post(u*k,a,-.111,.184,.173,blue,12)
    g.post(u*k,a,.18,.201,.174,'#a14b37',12)
 for j in [-1,0,1]:
  g.box(102*k,.02,3.26*j,11.1*k,.299,.175,blue)
  g.box(102*k,.179,3.26*j,11.11*k,.019,.19,'#b65b43')
 g.begin('07')
 for a,b in [(119.6,121.1),(123.8,125.5),(128.3,130.2)]:
  for p in (a*k-.046,b*k+.046):g.box(p,.007,0,.085,.016,7.31,'#d1bb9f')
  for z in [-3.67,3.67]:
   for u in (a-.14,b+.14):g.post(u*k,z,0,1.077,.027,blue)
   g.pipe([(a-.14)*k,1.077,z],[(b+.14)*k,1.077,z],.029,blue)
 g.begin('08')
 for x,y in [(140,1.48)]:obstacle_wall(g,x*k,y)
 g.begin('09')
 for x in [149]:obstacle_wall(g,x*k,1.56,True)
 g.begin('10')
 a,b,d=155*k,160*k,162.2*k;h=2.73
 g.box((b+d)/2,h*.5,0,d-b,h,7.63,g.wall)
 for z in (-2.48,2.48):
  g.raw([[a,0,z],[b,0,z],[b,h,z]],[[0,1,2]],'#95bacf')
 g.quad([a,0,-2.48],[a,0,2.48],[b,h,2.48],[b,h,-2.48],'#9abdd2')
 for u in np.linspace(a+.055,b-.054,62):
  y=(u-a)*h/(b-a)
  g.box(u,y+.014,0,.047,.043,4.966,'#cedeeb')
 for i in range(6):
  for s in (-1,1):
   y=h*(i+1)/6;w=(b-a)/6
   g.box(a+(i+.5)*w,y/2,3.15*s,w+.002,y,1.27,'#9bbcd5')
   g.box(a+(i+.5)*w,y+.014,3.15*s,w,.027,1.28,'#dae3e5')
 for s in [-1,1]:
  g.post(a,s*3.822,0,h+1.18,.052,blue)
  g.pipe([a,h+1.18,s*3.822],[d+.147,h+1.18,s*3.822],.049,blue)
  for i in range(1,9):g.pipe([a,.403*i,s*3.822],[a+.617,.403*i,s*3.822],.028,blue)
  g.post(a+.604,s*3.822,.02,h+1.18,.038,blue)
 for z in [-3.81,-3.11,-2.09,-1.06,-.335,.725,1.756,2.41,3.809]:
  g.post(d+.148,z,0,h+1.18,.045,blue,10)
  g.post(d+.148,z,0,.115,.069,DARK)
 for z in [-3.81,-1.06,1.756]:
  for i in range(1,11):
   g.pipe([d+.148,i*.33,z],[d+.148,i*.33,z+.686],.029,blue)
 g.pipe([d+.148,h+1.18,-3.86],[d+.148,h+1.18,3.86],.053,blue,10)
 g.box(d+1.48,.045,0,2.223,.09,7.61,'#ac493b')


def glb_parts(encoded):
 raw=gzip.decompress(encoded)
 magic,v,total,l,tag=struct.unpack_from('<4sIII4s',raw)
 size,typ=struct.unpack_from('<I4s',raw,l+20)
 assert (magic,v,total,tag,typ)==(b'glTF',2,len(raw),b'JSON',b'BIN\0') and l+28+size==total
 return json.loads(raw[20:l+20]),bytearray(raw[l+28:]),digest(raw)
def array(doc,buf,i):
 attr=doc['accessors'][i];view=doc['bufferViews'][attr['bufferView']]
 assert attr['type']=='VEC3' and attr['componentType']==5126 and 'byteStride' not in view
 return np.frombuffer(buf,dtype='<f4',offset=view['byteOffset'],count=attr['count']*3).reshape(-1,3)
def adjust_trees(key,doc,buf):
 # Move only the superseded trunk/crown pairs into two gaps on the same tree row.
 changed=[]
 if key=='xueyuan':
  for ni in [3,4]:
   fields=doc['nodes'][ni]['extensions']['EXT_mesh_gpu_instancing']['attributes']
   tr=array(doc,buf,fields['TRANSLATION'])
   assert len(tr)==1813
   i=1124;a=tr[i].copy()
   assert np.linalg.norm(a[[0,2]]-[-52.8,35.83])<.1
   tr[i,0]=-58.14
   changed.append({'node':ni,'index':i,'from':a.tolist(),'to':tr[i].tolist()})
  return changed
 for ni in [1,2]:
  fields=doc['nodes'][ni]['extensions']['EXT_mesh_gpu_instancing']['attributes']
  tr=array(doc,buf,fields['TRANSLATION'])
  assert len(tr)==1467
  for i,x,z,tx,tz in [(1305,316.732,115.593,320.17,123.0),(1335,344.44,115.809,346.24,123.14)]:
   a=tr[i].copy();assert np.linalg.norm(a[[0,2]]-[x,z])<.02
   tr[i,[0,2]]=[tx,tz]
   changed.append({'node':ni,'index':i,'from':a.tolist(),'to':tr[i].tolist()})
  entry=doc['accessors'][fields['TRANSLATION']]
  if 'min' in entry:entry.update(min=tr.min(0).tolist(),max=tr.max(0).tolist())
 return changed
def path_info(g):
 # Express shots in the same local axes as the geometry. Browser selects framing for aspect ratio.
 L=g.L
 def w(x,y,z):return g.world([x*g.m,y,z])
 def shot(title,t,e):return [title,w(*t),w(*e)]
 poses=[shot('全线俯瞰',(90,.96,0),(-18,81,34)),shot('入口 · 刷卡棚',(1.5,1.84,0),(-9.65,2.15,1.26))]
 coords=[
  ((24,.57,0),(15.4,2.25,-.04)) if g.xy else ((21.6,.80,0),(12.12,1.84,.02)),((42,1.18,-.12),(35.73,2.20,1.43)),
  ((53.7,.75,0),(45.85,3.10,-1.06)),((72,.51,0),(63.35,2.6,1.08)),
  ((84.6,1.22,-.31),(77.73,2.32,-.03)),((101,.3,0),(92.37,2.89,.04)),
  ((124,.01,0),(115.5,3.43,1.82)),((140,.96,-.02),(132.05,2.48,-.24)),
  ((149,.91,0),(142.12,1.85,.03)),((159,1.75,0),(150.7,3.08,-.68))]
 poses.extend(shot(str(i+1).zfill(2)+' · '+TITLES[i],a,b) for i,(a,b)in enumerate(coords))
 poses.extend([shot('终点 · 滑杆与扶梯',(162.5,1.65,0),(171.35,2.36,-.65)),shot('出口 · 刷卡棚',(176.21,1.52,0),(165.9,1.85,-.38))])
 return {'poses':poses,'axis':[g.world([0,0,0]),g.world([L,0,0])],'stops':[g.world([s*g.m,.43,0])for s in STATIONS]}
def item(g):
 xy=g.xy
 id='XY-TD' if xy else 'SH-TD'
 axis=path_info(g);L=g.L
 shell=[g.world([u,0,z])[::2] for u,z in [(0,-4.12),(L,-4.12),(L,4.12),(0,4.12)]]
 v=np.array(shell)
 a,c=v.min(0);b,d=v.max(0)
 _,t,e=axis['poses'][0]
 pos='学院路校区田径场东侧与球场西侧之间，沿南北方向布置。入口暂按北端定位。' if xy else '沙河校区东门内，飞机展区南侧、篮球场和排球场北侧。走廊沿球场北缘延伸，入口暂按西端定位。'
 return dict(id=id,name='体能锻炼走廊（TD线）',level='direct',old='',status='位置近似',stage='地标',op='新增',feature=True,aliases=['TD','跑TD','刷TD','TD 线','体育锻炼走廊','体锻','体锻线','体能训练走廊','体能走廊','障碍跑','体能锻炼','连跳矮墙','鱼跃龙门','梅花桩','云梯','北航体能锻炼走廊']+TITLES,
  sourceIds=[],position=pos,facade=('蓝色拱棚下设刷卡闸机，沿线是深绿围网、浅黄色板墙和蓝色器械。' if xy else '灰蓝网架围合红色地面。入口后的矮墙以飞机、星球和风筝等图案表现沙河校区的航空航天主题涂绘。')+'用下方的关卡菜单查看十处设施。',roof='',
  limits='按北航公开照片和校图建模。走廊约长 180 米、宽 8 米，站位间距、设施尺寸和两端位置为估计值。入口方向按实景背景推定，请以现场标志为准。',height=None,floors=None,dimensions='',foot=[{'shell':shell}],area=round(8.24*L,2),bounds=[a,c,b,d],top=round(g.floor+5.65,3),target=g.world([L*.5,1.18,0]),distance=186,view=[t,e],near=[],td=axis)
def generate(key):
 baseline=read(ROOT/'evidence'/'base.json')['campuses'][key]['assets']['lite']
 filename=key+'-lite.glb.gz';encoded=(ROOT/'evidence'/'td-base'/filename).read_bytes()
 doc,binbuf,sha=glb_parts(encoded);assert sha==baseline['sha256']
 route=read(ROOT/'evidence'/('td-'+key+'.json'))
 g=Course(key,route)
 assert 158<=g.L<=207
 layout(g);obstacles(g)
 source_len=len(binbuf)
 changed=adjust_trees(key,doc,binbuf)
 counts=g.emit(doc,binbuf)
 doc['buffers'][0]['byteLength']=len(binbuf)
 binbuf.extend(b'\0'*(-len(binbuf)%4))
 js=json.dumps(doc,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8');js+=b' '*(-len(js)%4)
 data=struct.pack('<4sIII4s',b'glTF',2,len(js)+28+len(binbuf),len(js),b'JSON')+js+struct.pack('<I4s',len(binbuf),b'BIN\0')+binbuf
 compressed=gzip.compress(data,compresslevel=4,mtime=0)
 target=ROOT/'src/assets/models'/filename
 prev=ROOT/'evidence'/('td-built-'+key+'.json')
 known={baseline['gzipSha256'],digest(compressed)}
 if prev.is_file():known.add(read(prev)['model']['gzipSha256'])
 if target.exists():assert digest(target.read_bytes()) in known,'Unexpected model change'
 meta={**baseline,'bytes':len(compressed),'rawBytes':len(data),'sha256':digest(data),'gzipSha256':digest(compressed),'triangles':baseline['triangles']+sum(counts.values()),'drawCalls':baseline['drawCalls']+len(counts)}
 report=dict(campus=key,baseline=sha,length=round(g.L,3),newGeometryBytes=len(binbuf)-source_len,sections=g.stats,triangles=counts,treeChanges=changed,model=meta,record=item(g))
 assert set(g.stats)>={str(i).zfill(2) for i in range(1,11)}
 assert all(n>0 for n in g.stats.values())
 target.with_suffix('.next').write_bytes(compressed);target.with_suffix('.next').replace(target)
 write(ROOT/'evidence'/('td-built-'+key+'.json'),report)
 print(key,'new triangles',counts,'size',meta['bytes'],'length',g.L,'trees',len(changed))
if __name__=='__main__':
 import sys
 for c in sys.argv[1:]or ['xueyuan','shahe']:generate(c)
