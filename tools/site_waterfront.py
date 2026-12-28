"""Hangzhou north bank and two canteen approaches.
Registered against the 2025 image pair; elevations and concealed details estimated.
"""
from sitekit import *
from site_courts import glassrail
from site_dining import Face
PHOTO='https://h3i.buaa.edu.cn/__local/7/BA/B1/437EC07A994F07327DE4D3AD66C_3F2205D8_4E8634.jpg'
def gates(s):
 g=s.static;g.begin('North bank | plant building')
 # No evidence for the rear door count. A low plinth, a drip, return seams
 # and the parapet are extended around the wall, leaving the unobserved face solid.
 for f,w in [(Face(g,-223,-423,'south'),74),(Face(g,-260,-433.5,'west'),21)]:
  f.box(0,.411,.063,w,.682,.138,'#aeb3ad')
  f.box(0,6.917,.066,w,.124,.27,'#8c999b')
  f.box(0,7.223,.109,w+.18,.239,.319,'#d8dbd4')
  for y in (1.218,4.811):f.box(0,y,.013,w,.038,.051,'#a6aaa5')
  for x in np.arange(-w/2+1.16,w/2-.3,2.946):f.box(x,3.833,.027,.038,6.192,.048,'#b5b8b4')
  for x in np.linspace(-w/2+1.148,w/2-1.148,round(w/16.)+2):
   f.box(x,3.55,.122,.114,6.788,.154,'#b9c2bf')
   for y in (.71,3.24,5.77):f.box(x,y,.129,.176,.071,.184,'#90999a')
 # Repeat the door reveals and crash guards visible on the north apron.
 front=Face(g,-223,-444,'north')
 for k in (-1.5,-.5,.5,1.5):
  u=k*8.79+.035
  for d in (-1,1):
   x=u+2.864*d
   front.box(x,2.981,.189,.172,5.427,.253,'#9aa4aa')
   p=front.point(x,0,.812)
   g.post(p[0],p[2],.27,1.211,.084,'#4f5350',7)
   for y in (.585,.915):g.post(p[0],p[2],y,y+.096,.09,'#e1b743',7)
  front.box(u,5.771,.48,6.077,.091,.69,'#919da3')
  front.box(u,5.546,.301,1.71,.084,.498,'#e7dfca')
 for xx in (-258.21,-242.81,-203.467,-187.634):
  g.post(xx,-444.354,.295,6.934,.071,'#9fa7a7',8)
 for z in [-449.3,-447.866]:
  g.box(-223,.34,z,73.181,.047,.113,'#afb5af')
 # A narrow basement grille strip separates the white rear wall from the paving.
 g.poly(rect(-260.17,-423.096,-185.83,-420.789),.246,'tile:#b9bcb3',.382)
 for x in np.arange(-258.83,-186.782,3.36):
  g.flat(x,-420.967,1.12,.25,.25,'#717d7a')
  for k in range(8):g.flat(x-.481+k*.133,-420.965,.042,.243,.257,'#a7ada8')
def paths(s):
 g=s.static;g.begin('North bank | paved courts and planted strips')
 zones=[]
 # Straight lengths and doglegs appear in the calibrated 2025 aerial.
 for w,a in [
 (4.91,[(-270.6,-447.97),(-269.44,-412.6),(-249,-412.36),(-213.43,-412.05),(-206.41,-406.97),(-175.54,-405.28)]),
 (4.26,[(-176.32,-459.12),(-176.246,-390.81),(-176.279,-354.35),(-176.34,-290.44)]),
 (3.43,[(-192.45,-421.18),(-192.27,-406.127)]),(3.31,[(-254.39,-422.11),(-254.71,-411.369)]),
 (5.71,[(-127.71,-357.12),(-191.27,-357.12),(-191.27,-381.75),(-232.45,-381.79),(-232.41,-339.08)]),
 (4.835,[(-224.66,-413.218),(-225.04,-376.25),(-202.46,-376.25)]),
 (4.648,[(-176.87,-336.799),(-236.07,-336.799),(-236.07,-363.5),(-197.685,-363.5),(-176.54,-363.38)]),
 (3.39,[(-182.73,-439.006),(-182.68,-419.48),(-170.,-419.48)]),
 (3.831,[(-256.1,-448.42),(-269.93,-449.67),(-274.49,-453.11)])]:
  zones.append(LineString(smooth(a,1)).buffer(w*.5,join_style=2,quad_segs=4))
 for b in [(-243.846,-381.66,-228.43,-366.232),(-232.73,-379.442,-196.466,-368.79),
           (-241.128,-374.862,-216.29,-365.828),(-237.196,-402.06,-210.799,-378.16),
           (-205.82,-362.66,-174.814,-354.016),(-226.523,-341.142,-177.21,-336.983),
           (-232.72,-360.179,-194.62,-355.94),(-265.428,-419.394,-258.41,-409.99),
           (-214.311,-421.113,-205.4,-409.428)]:zones.append(rect(*b))
 p=sh.union_all(zones).buffer(.142,quad_segs=2).buffer(-.142,quad_segs=2)
 p=p.difference(rect(-260.56,-445.,-185.82,-420.758)).difference(rect(-264,-457.11,-183.51,-444.007))
 p=p.difference(s.buildings.buffer(.13)).simplify(.047)
 g.poly(p,.185,'tile:#c5bca8',.346)
 g.poly(p.buffer(.141,quad_segs=2).difference(p),.211,'#bdbbb0',.316)
 s.protect(p,'NW pedestrian strips',.381)
 s.walks.append(dict(zone='HZ-NW',paths=10,area=round(p.area,2),length=round(sum(k.length*.5 for k in zones[:10]),2)))
 # Dark inset borders in the photo sit on the sides of light paving.
 for x,z,X,Z in [(-243.3,-381.82,-207.11,-380.97),(-218.41,-365.82,-197.72,-364.909),(-229.261,-341.597,-190.171,-340.801),
                 (-209.07,-393.68,-190.486,-392.79),(-223.809,-354.707,-202.862,-353.882)]:
  g.poly(rect(x,z,X,Z),.334,'#4b5959',.469)
  g.poly(rect(x-.05,z-.067,X+.05,Z+.068),.376,'#667273',.096)
 trees=[]
 def island(pts,k):
  outline=Polygon(pts).difference(p.buffer(.793,quad_segs=2)).buffer(-.841).buffer(.841,quad_segs=4)
  if outline.is_empty:return
  g.poly(outline,.104,'lawn:#83975f',.258)
  g.poly(outline.buffer(.128,quad_segs=3).difference(outline),.137,'#aaa99e',.212)
  for b in parts(outline):
   if b.area<6.:continue
   x,z,X,Z=b.bounds
   for u in np.arange(x+2.47,X-.67,6.228):
    for v in np.arange(z+2.253,Z-.2,5.941):
     uu=u+.72*cos(v*k);vv=v+.605*sin(u*k)
     if not b.contains(Point(uu,vv).buffer(.968)):continue
     trees.append((uu,vv));s.place('Braced sapling',uu,.096,vv,vv*.124,.865+.291*abs(cos(u-v)))
     if (k+round(uu+vv))%4==0:
      for a in np.arange(3)*1.87:s.place('Privet',uu+.71*cos(a),.093,vv+.73*sin(a),u,.964)
 for i,b in enumerate([(-249.44,-420.417,-214.631,-414.469),(-202.27,-421.296,-184.92,-411.88),
                     (-266.41,-408.949,-238.05,-385.79),(-214.75,-403.51,-180.25,-381.95),
                     (-266.64,-358.94,-242.65,-341.224),(-226.62,-353.37,-192.31,-340.93),
                     (-223.45,-366.13,-206.61,-362.28)]):island(list(rect(*b).exterior.coords),i+1)
 for x,z in [(-264.816,-406.79),(-240.52,-401.667),(-219.397,-408.967),(-218.83,-382.17),(-209.4,-366.749),
             (-194.589,-360.739),(-188.616,-337.89),(-241.177,-366.87)]:
  s.place('Low path light',x,.135,z,0)
 s.notes.append(dict(section='HZ North reserve',areas=len(zones),saplings=len(trees),
    limits='参照校方北岸斜俯图与两期底图。铺地、低边石和树带按照片估计，预留区不补楼号或未证实的用途。'))


def quay(s):
 # Recessed path halfway down the north bank, straight flight to east end.
 # Shape calibrated to the river in the old GLB, without expanding the site.
 g=s.static;g.begin('North bank | stone embankment and access flights')
 crest=LineString([(-269.3,-475.32),(-246.4,-475.96),(-231.26,-476.327),(-203.7,-476.183),(-183.57,-476.391),(-128.17,-476.54)])
 g.poly(crest.buffer(.916,cap_style=2),1.135,'tile:#abae9f',1.222)
 for u in np.arange(.48,crest.length-.82,3.348):
  p=crest.interpolate(u)
  g.box(p.x,.565,p.y-.937,.047,1.121,.072,'#7b8380')
 path=LineString([(-257.77,-476.06),(-251.91,-479.91),(-238.771,-479.99),(-232.52,-483.16),(-211.45,-483.123),(-205.69,-480.111),(-201.4,-476.088)])
 border=path.buffer(1.107,quad_segs=3,cap_style=2)
 g.poly(border,.423,'tile:#b9bca9',.563)
 g.poly(border.buffer(.226,quad_segs=3).difference(border),.514,'#bfc3bb',.451)
 for x in [-251.83,-204.42]:
  zz=-475.31
  for j in range(6):
   g.box(x,.624-.058*j,zz-.304*(j+.48),3.105,1.032-.116*j,.313,'#c2c2b7')
 for x in [-260.44,-251.832,-204.422,-189.167,-151.933]:
  for j in range(7):
   h=.105+.149*(7-j);z=-474.46+j*.321
   g.box(x,(h-.132)*.5,z,2.84,h+.132,.326,'#b8b8aa')
 # Low quay, two grass slopes and a continuous rail above the water line.
 g.poly(Polygon([(-264.14,-476.599),(-254.58,-479.377),(-235.16,-479.446),(-225.6,-482.926),(-211.3,-482.026),(-197.36,-477.064)]).buffer(0).difference(border),.294,'lawn:#829159',.282)
 for i in range(5):
  a=crest.coords[i];b=crest.coords[i+1]
  p=np.array([a[0],1.997,a[1]-.852]);q=np.array([b[0],1.997,b[1]-.852])
  g.beam(p,q,.061,.074,'#878e87')
  for u in np.linspace(0,.952,round(math.dist(a,b)/2.057)):
   t=p*(1-u)+q*u
   g.post(t[0],t[2],1.103,2.021,.036,'#737f7d',6)
 for zz in [-462.691,-458.531]:
  g.box(-223,.08,zz,75.27,.241,3.15,'tile:#b5ad9b')
 for x in np.arange(-260,-185,2.88):
  for zz in (-462.691,-458.531):g.flat(x,zz,.056,3.146,.206,'#736d63')
 # Keep the photographed service apron free, with scattered trees at the ends.
 s.protect(rect(-262.2,-481.31,-183.53,-443.83),'north apron')
def dining(s):
 g=s.static
 g.begin('Food halls | southern promenade and kerb')
 # Campus South Rd tapers into a pedestrian promenade beyond the central
 # crossroad, as seen on the aerial image. Remove the obsolete centre dashes.
 def strip(m,t,l,h,c):
  return (c[:,0]>106.97)&(abs(c[:,2]-252.341)<.19)&(h[:,1]<.14)
 s.edit({11},strip,'South promenade old centre paint')
 # Full-width asphalt becomes a setback and narrow light pavers. Build
 # slightly above the former slab, but below the stair landings at 0.29.
 zone=rect(107.941,247.308,277.732,257.381)
 g.poly(zone,.128,'lawn:#708a40',.18)
 g.poly(rect(107.953,253.054,277.741,256.726),.151,'walk:#c6c2b3',.099)
 g.poly(rect(187.125,241.799,209.911,253.524),.176,'tile:#c5b9ab',.261)
 g.poly(rect(122.24,246.963,186.931,253.871),.143,'tile:#c5bdb1',.21)
 for j in np.arange(110,272.3,2.37):g.flat(j,254.862,.037,3.527,.157,'#a39c91')
 for v in np.arange(242.6,253.24,1.955):
  g.flat(198.51,v,22.69,.167,.182,'#aaa296')
 # Short edges to both sides of the southern promenade and north lobby.
 for z in (252.916,256.849):
  for x,X in [(108.25,185.16),(211.226,263.716)]:
   g.box((x+X)/2,.111,z,X-x,.188,.169,'#b5b3a6')
 for x in np.arange(213.263,266.092,6.513):
  g.box(x,.099,251.121,2.941,.168,1.093,'#a8a499')
  for k in range(4):s.place('Privet',x-.999+.668*k,.182,251.087,x+k,1.25)
 g.poly(rect(19.72,-235.616,91.79,-232.397),.139,'tile:#bdb9b0',.222)
 g.box(55.787,.137,-232.312,72.139,.195,.155,'#b9baad')
 # Leave 8.1 m of north roadway. No pole, markings or raised bed on the
 # three approach strips, which were photo-aligned by the building pass.
 for x in np.arange(30.41,67.,.868):g.flat(x,-233.925,.042,2.739,.148,'#a0a195')
 s.protect(rect(108,253.001,271.05,256.774),'south promenade')
def build(s):
 if s.key!='hangzhou':return []
 gates(s);paths(s);quay(s);dining(s);bank_trees(s);residence_approach(s)
 return [dict(id='HZ-LAB-NW',title='北岸雨篷与四道宽门',target=[-222.95,3.311,-444.28],eye=[-218.03,8.26,-477.39],fov=56,code='refine-hz-quay',
            description='从北岸望向白色附楼，宽门上方有一道水平雨篷，两头排列着较窄的门。校图没有单列楼号，背面的开口缺少实拍。',url=PHOTO),
   dict(id='L6',title='西侧步道与河岸',target=[-210.41,1.4,-377.59],eye=[-253.78,47.4,-407.57],fov=62,code='refine-hz-reserve',
        description='实验六号楼西侧有长条绿岛、深色压边和转折铺地。道路宽度和岸边高差按航片估计，施工以现场为准。',url=PHOTO)]


def bank_trees(s):
 # Move only the unverified procedural row sitting in the apron or in the
 # water. Keep each trunk's matrix paired to its own crown. Larger trees
 # return to the western belt and the green islands seen on the oblique.
 rows=[(x,z) for z,xs in [
  (-418.183,[-249.31,-242.98,-236.41,-229.63,-220.74,-200.44,-195.61]),
  (-401.481,[-258.17,-251.171,-244.897,-211.37,-204.17,-197.48,-189.71]),
  (-391.27,[-262.9,-253.62,-246.33,-204.77,-198.59,-191.42]),
  (-350.89,[-260.21,-253.76,-247.36,-222.34,-208.72,-202.31,-196.11]) ] for x in xs]
 stems=s.inst[3];taken=[]
 invalid=ground_mask(s);sh.prepare(invalid)
 for no,(x,y,z) in enumerate(stems.copy()):
  if not (-268<x<-176 and z<-442.4):continue
  match=[]
  for node in [4,5,6]:
   a=s.inst[node];near=np.where((abs(a[:,0]-x)<.004)&(abs(a[:,2]-z)<.004))[0]
   match.extend((node,j)for j in near)
  assert len(match)==1,(x,z,match)
  a,b=min(rows,key=lambda p:math.dist(p,(x,z)))
  rows.remove((a,b))
  for drift in [0.,.471,-.42,1.27,-1.34,2.68,-2.716]:
   if not sh.intersects_xy(invalid,a,b+drift):
    b+=drift;break
  stems[no,[0,2]]=[a,b]
  for ni,idx in match:s.inst[ni][idx,[0,2]]=[a,b]
  taken.append((a,b))
 for kind in ('Braced sapling','Privet'):
  s.places[kind]=[(x,y,z,a,R)for x,y,z,a,R in s.places[kind] if all(hypot(u-x,v-z)>(2.286 if kind=='Braced sapling' else .883)for u,v in taken)]
 s.notes.append(dict(section='North apron trees',count=len(taken),mode='原行道树队列在北岸站坪及水边与校方航片不符，整体移入西侧绿地。树位及树种均为近似。'))
def residence_approach(s):
 g=s.static;g.begin('North residences | west landing paths')
 # The west stair ends face the playing fields and the rectangular lawn.
 # Tie each landing to the edge walk without covering the painted court.
 clear=[]
 for i,x,z,side in [(9,15.,-311.,1),(11,15.429,-375.293,-1),(13,15.429,-443.84,-1)]:
  turn=z+side*4.159
  front=rect(x-3.271,z-5.769,x-.2,z+5.769)
  length=LineString([(x-1.599,turn),(10.36,turn)]).buffer(1.077,cap_style=2)
  edge=rect(9.31,z-12.12,11.501,z+11.173)
  clear.extend([front,length,edge])
 for z,Z in [(-433.1,-387.22),(-364.19,-322.71),(-300.11,-291.19)]:
  clear.append(rect(9.312,z-1.39,11.496,Z+.843))
 for z in (-401.3,-340.16,-288.944):
  clear.append(rect(10.22,z-1.148,17.44,z+1.148))
 path=sh.union_all(clear).simplify(.017)
 g.poly(path,.113,'tile:#bdbab0',.23)
 g.poly(path.buffer(.096,quad_segs=3).difference(path),.146,'#c6c9bc',.241)
 s.protect(path,'north halls west steps',.367)
