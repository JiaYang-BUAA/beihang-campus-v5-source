"""Shahe laboratory courtyards. Public campus map, winter imagery and a
campus panorama seen from the road to the west garden. No interior routes.
"""
from sitekit import *
from site_dining import Face
from site_entrance_paths import tile,bed
from site_southwest import Face as Plane,ac
PHOTO='https://www.720yun.com/vr/b9ejzgwnvv6?s=15110358'
MAP='https://www.buaa.edu.cn/images/sh20261013.jpg'
AIR='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=116.26202274%2C40.14902709%2C116.26540747%2C40.15161423&bboxSR=4326&imageSR=3857&size=960%2C960&format=jpg&f=image'
WHITE='#c9cfcc'; STEEL='#7b8789';BASE='#adaea6'
# These are external appendages, not a partition of the occupied floors.
PIECES={
 'JK208':[[-162.373,282.185,-155.62,287.941],[-150.946,291.91,-146.617,295.102]],
 'JK207':[[-87.624,281.781,-76.391,283.922]]}
def western_two(s):
 g=s.static;g.begin('JK208 | south-west corner porch and four rows of windows')
 # Strip only local window paint and machinery on the one measured side.
 # Leave the original load-bearing envelope and upper edge untouched.
 def face(m,t,l,h,c):
  return (l[:,0]>-161.12)&(h[:,0]<=-159.978)&(l[:,0]<-160.021)&(l[:,2]>253.96)&(h[:,2]<287.06)&(h[:,1]<20.182)
 s.edit({53,54},face,'JK208 western window lines')
 f=Face(g,-160.001,268.616,'west')
 f.box(0,10.472,.125,29.388,20.761,.304,WHITE)
 for y in (5.327,10.351,15.375,20.399):
  f.box(0,y,.211,29.344,.369,.274,'#d9dbd3')
  f.box(0,y-.209,.282,29.431,.08,.162,'#90989b')
 for j in range(4):
  y=2.742+j*5.024
  for i in range(5):
   u=-11.696+5.623*i
   f.box(u,y,.295,5.342,3.218,.226,'#b1b4b4')
   f.box(u,y+.05,.431,5.046,2.689,.159,'pane:#476171')
   f.box(u+.912,y+.024,.557,1.376,2.753,.121,'#777f80')
   for t in (-2.432,-1.203,.139,1.676,2.433):
    f.box(u+t,y,.572,.066,2.761,.139,'#5e6a71')
   f.box(u,y+.754,.581,5.024,.079,.144,STEEL)
   f.box(u,y-1.407,.631,5.503,.107,.27,WHITE)
   f.box(u-2.815,y,.435,.396,4.704,.504,'#d4d2ca')
   if i in (1,3) and j<3:
    f.box(u+.384,y-.589,.478,1.242,.517,.225,'#808f92')
    for v in (-.708,-.596,-.483):
     f.box(u+.441,y+v,.611,1.088,.044,.073,'#9da5a6')
 for i in (0,1,2,3,4):
  z=257.24+i*5.704
  f.box(z-268.616,.823,.616,1.324,1.031,.796,'#b8b8b2')
  for t in (-.422,.425):f.box(z-268.616+t,.827,.988,.289,.944,.141,'#7e8788')
  g.pipe((-161.047,.811,z),(-161.106,.811,z),.396,'#818b8a',10)
  for h in range(6):
   f.box(z-268.616,.544+.115*h,1.122,.637,.033,.04,'#adb2b2')
 for z in (254.51,282.717):g.box(-160.361,10.533,z,.568,20.731,.682,'#d2d5cd')
 # Stepped return: a blank ceramic end panel, a narrow vertical line of
 # windows and the silver core. The canopy folds into an L-shaped sidewall.
 f=Face(g,-155.919,287.063,'south')
 f.box(.063,11.672,.119,8.25,18.104,.338,'#c2c5c2')
 for u in np.linspace(-3.942,4.063,9):
  f.box(u,12.806,.305,.034,15.716,.039,'#969f9f')
 for y in np.arange(5.627,20.404,1.113):f.box(.035,y,.311,8.126,.031,.038,'#9aa2a2')
 q=Face(g,-152.064,290.959,'west')
 q.box(0,10.743,.134,7.786,20.438,.236,'#bec5c7')
 for u in np.arange(-2.32,3.818,.964):q.box(u,10.664,.257,.039,20.296,.044,'#8d9493')
 for h in np.arange(1.028,20.66,1.419):q.box(.652,h,.267,6.269,.036,.049,'#939996')
 for h in (7.115,11.956,16.797,20.47):
  q.box(-3.078,h,.301,1.661,1.744,.262,'#60717b')
  q.box(-3.083,h,.456,1.491,1.518,.065,'pane:#445867')
  q.box(-3.061,h+.276,.503,1.532,.079,.097,'#849098')
 g.box(-148.782,10.531,293.479,4.327,20.884,3.246,'#bac1c1')
 g.box(-148.747,21.059,293.526,4.681,.173,3.338,WHITE)
 r=Face(g,-150.945,293.496,'west')
 for k in range(5):r.box(0,2.399+4.39*k,.13,2.072,2.051,.124,'pane:#516979')
 f.box(-2.984,4.536,-.291,6.938,1.235,2.287,WHITE)
 f.box(-2.94,4.453,.727,7.026,1.037,.576,'#c2c7c6')
 f.box(-6.019,4.533,-1.898,.934,1.227,4.348,'#d3d6ce')
 f.box(-.126,2.144,.767,.444,3.992,1.233,'#c0c5c1')
 f.box(-2.281,4.493,1.037,.033,1.001,.054,'#9ba19c')
 f.box(-4.644,4.493,1.037,.033,1.001,.054,'#9ba19c')
 f.box(-2.123,2.061,.434,4.235,3.893,.335,'#b6b6b2')
 f.door(-2.625,3.758,b=.616,h=3.201,d=.578,n=4,frame='#859495')
 f.box(-2.616,.387,.884,5.411,.494,1.398,'#aaa89f')
 for j in range(3):
  h=.645-j*.148
  f.box(-2.962,(h+.147)*.5,1.819+.391*j,6.349,h-.147,.404,'#abaea6')
  f.box(-2.962,h-.015,1.872+.391*j,6.381,.038,.354,'#c3c3b9')
 # The opaque right shoulder on the road view is paved in a visible grid.
 face=Face(g,-143.718,292.054,'south')
 face.box(-.099,10.349,.253,16.752,20.493,.585,'#c5cac9')
 for i in range(12):face.box(-8.262+1.493*i,10.469,.571,.037,20.532,.039,'#929c9e')
 for y in np.arange(.72,20.306,1.783):face.box(-.104,y,.578,16.671,.039,.044,'#9aa8ad')
 face.box(-.098,.589,.373,16.789,.958,.649,'#929a9a')
 tile(g,(-168.76,254.77,-160.56,282.189),.167,'#b3b3ac',2.154,2.832)
 tile(g,(-173.316,282.175,-151.904,295.413),.178,'#b6b4ad',2.391,2.215)
 g.poly(rect(-170.261,295.397,-71.439,298.77),.139,'walk:#babcb1',.311)
 g.poly(rect(-152.25,291.941,-102.526,295.422),.135,'walk:#adb0aa',.272)
 # Only the relative direction to laboratories 4–7 is legible in the wide
 # scene. Exclude the small second line rather than guessing its typeface.
 f=Face(g,-174.142,287.309,'east')
 f.box(-.18,1.18,.022,.118,2.019,.121,'#8d999d')
 f.box(1.572,1.711,.064,3.638,.624,.102,'#245889')
 f.label('实验楼 4,5,6,7',1.385,1.745,.137,2.746,'#f3f0d9')
 for ss in (-1,1):
  g.beam(f.point(2.863,1.751+.126*ss,.157),f.point(3.042,1.751,.157),.048,.042,'#eeeeda')
 g.beam(f.point(2.774,1.751,.157),f.point(3.061,1.751,.157),.039,.036,'#eeeeda')
 for z in [256.2,263.97,270.73,278.45]:
  g.box(-166.83,.2,z,2.411,.147,2.378,'#909789')
  g.disk(-166.83,z,.84,.287,'#6b604e',9)
  s.place('Way tree',-166.83,.251,z,z-.645,.81+.087*sin(z))
 s.protect(rect(-168.582,254.16,-159.885,287.45),'JK208 west passage')
 s.protect(rect(-170.406,281.88,-149.716,296.48),'JK208 west entrance')


def one_three(s):
 g=s.static;g.begin('JK207, JK208, JK209 | shared courtyard')
 # School map shows a green rectangle with a lighter edge. No path through the walls.
 courtyard=rect(-136.029,245.893,-95.988,276.02)
 border=courtyard.difference(rect(-131.513,249.534,-100.585,272.437))
 g.poly(border,.166,'tile:#b3b4a8',.225)
 for a,b,X,Z in [(-131.672,249.317,-100.427,249.61),(-131.713,272.287,-100.412,272.646),
                  (-131.649,249.53,-131.427,272.291),(-100.652,249.39,-100.421,272.37)]:
  g.poly(rect(a,b,X,Z),.275,'#c3c3b9',.302)
 for x in [-131.432,-128.251,-124.808,-121.139,-117.021,-113.331,-108.469,-104.053,-100.524]:
  g.flat(x,247.882,.045,3.131,.177,'#838682')
  g.flat(x,274.38,.046,3.212,.177,'#858783')
 for xx in (-127.212,-105.213):
  for zz in (254.421,267.971):
   s.place('Way tree',xx,.087,zz,zz,.901)
   for k in range(10):g.orb(xx+1.775*cos(k*.614),.321,zz+1.872*sin(k*.614),.644,.406,.647,'#677e40',7,3)
 s.protect(border,'courtyard border')
 # The southeast nib and landing are distinct on the school plan.
 g.box(-82.007,1.771,282.803,10.432,3.421,1.861,'#9fa9a6')
 f=Face(g,-82.161,283.831,'south')
 f.door(0,6.284,h=2.972,b=.446,d=.12,n=6,frame='#9da6aa')
 f.box(0,3.671,-.216,11.569,.557,3.114,'#c0c9c7')
 f.box(0,3.671,1.353,11.533,.269,.129,'#9aa3a1')
 for u in (-4.976,4.976):
  f.box(u,1.787,.53,.416,3.498,.567,'#cbd0ca')
  f.box(u,.465,.51,.512,.557,.64,'#949d9c')
 for j in range(3):f.box(0,.306-j*.062,.71+j*.367,10.19+j*.205,.288-j*.105,1.453,'#b3b5ab')
 tile(g,(-102.734,287.014,-74.324,295.459),.15,'#b3b4ab',2.894,2.251)
 tile(g,(-89.951,282.02,-72.981,287.021),.175,'#b9baad')
 tile(g,(-73.058,246.004,-66.257,286.993),.154,'#b4b6ad')
 g.poly(rect(-77.98,246.006,-72.78,252.98),.163,'tile:#b3b5ae',.263)
 g.poly(rect(-73.604,285.422,-65.995,298.782),.132,'walk:#b8baad',.3)
 s.protect(rect(-90.152,282.019,-66.429,298.56),'JK207 apron')
 s.protect(rect(-85.545,297.63,-79.213,309.427),'JK207 street glimpse')
 s.protect(rect(-74.46,246.1,-66.02,284.497),'JK207 east walk')
 # East door of No.3 already exists. Cut the approach around its canopy.
 tile(g,(-56.087,229.426,-44.382,246.058),.165,'#b8b7b0',2.72,2.15)
 g.poly(rect(-51.823,217.006,-46.672,229.487),.135,'walk:#b4b8ac',.29)
 g.poly(rect(-66.654,242.16,-55.998,247.611),.133,'tile:#b4b6ab',.287)
 s.protect(rect(-56.715,228.346,-44.179,246.538),'JK209 east landing')
 s.protect(rect(-52.343,216.73,-46.431,229.705),'JK209 access')

def north_group(s):
 g=s.static;g.begin('JK210 to JK213 | bridges, steps and roof strips')
 # Align paths with the pale inner edges of the green strips. The narrow
 # crossways remain continuous beneath both sets of existing bridge piers.
 for z,Z,x,X,w in [(116.03,139.04,-137.021,-86.052,3.629),(158.974,181.087,-162.03,-93.119,3.711)]:
  shell=rect(x,z,X,Z);ring=shell.difference(rect(x+w,z+w,X-w,Z-w))
  if z>130:ring=ring.union(rect(-113.442,171.33,-92.948,181.05))
  g.poly(ring,.169,'tile:#b3b4ac',.309)
  for u in np.arange(x+1.96,X-.56,2.173):
   for v in (z+1.873,Z-1.901):g.flat(u,v,.04,3.579,.177,'#8d9697')
  s.protect(ring,'northern laboratory courtyards')
 for b in [(-169.05,93.04,-161.995,158.946),(-162.24,158.2,-157.86,162.287),
           (-167.556,162.145,-160.302,180.705),(-96.682,104.331,-82.293,119.168),
           (-91.169,139.026,-85.707,159.88),(-91.816,179.886,-82.17,201.818)]:
  g.poly(rect(*b),.151,'walk:#b4b6ac',.326)
 # Dark slot wrapped by a pale aluminium lining on the right edge of the
 # No.4 roof. It is a surface recess, not a modelled opening to the interior.
 for x,t,w,h in [(-110.91,184.433,6.758,1.915),(-113.125,191.243,15.589,2.194)]:
  g.box(x,21.213,t,w,.495,h,'#b7bdb5')
  g.box(x,21.482,t,w-.246,.069,h-.266,'#7b9296')
  for u in np.arange(x-w*.5+.179,x+w*.5-.09,.762):
   g.box(u,21.537,t,.061,.151,h-.063,'#c9d1cb')
 # A continuous light band is present on the west part of 5, with a
 # darker transverse shoulder next to the end roof of 6.
 for z in np.arange(140.74,158.,1.952):
  g.box(-151.084,21.31,z,20.58,.143,.071,'#a5aeac')
 for x in (-151.935,-149.117):
  g.box(x,21.398,117.246,.326,.377,41.715,'#abb4b0')
  for z in np.arange(97.659,137.376,3.259):
   g.box(x,21.572,z,.513,.132,.157,'#ced0cd')
 # Bands across the first roof are interrupted near the south edge.
 for z in (257.461,261.273,267.551,275.182):
  g.box(-83.113,21.075,z,16.921,.253,.263,'#b4bab8')
 for z in [254.32,259.77,265.13]:
  g.box(-146.491,21.766,z,16.706,.29,.275,'#bebcb2')
  for i in range(8):
   g.box(-153.238+i*1.942,21.923,z,.286,.221,1.759,'#adafa9')
 # Where the roof rails turn south they meet two darker setbacks.
 for z in (277.651,285.731):
  g.box(-146.687,21.437,z,8.573,.362,.294,'#919c9d')
 # A west landing reaches the existing door without blocking its hardstand.
 g.poly(rect(-177.63,192.686,-173.568,202.328),.142,'walk:#b1b3af',.288)
 g.poly(rect(-92.122,176.824,-82.537,180.128),.141,'walk:#b7b6a7',.305)
 # A narrow spine and a small bay run north to the road. Keep its tip
 # outside the carriageway.
 g.poly(rect(-127.653,60.28,-121.86,94.201),.138,'road:#818886',.249)
 g.poly(rect(-129.968,60.55,-127.632,94.012),.166,'walk:#bfbfaf',.31)
 s.protect(rect(-130.163,62.03,-121.06,94.63),'north approach to laboratory 7')
def build(s):
 if s.key!='shahe':return []
 western_two(s);one_three(s);north_group(s)
 return [
  dict(id='JK208',title='西南转角雨棚',target=[-158.911,7.186,280.932],eye=[-171.422,2.551,297.71],
       fov=53,code='refine-sh-lab2-southwest',description='沿西边花园东侧看，入口雨棚绕过转角，浅色墙面之间有一列竖向窄窗。西面可辨四排窗带。',url=PHOTO,sourceTitle='北航招生公开全景 · 实验楼和西边花园'),
  dict(id='JK207',title='实验楼南侧短翼',target=[-81.486,7.596,282.8],eye=[-82.155,4.171,301.044],
       fov=52,code='refine-sh-lab1',description='南面两次转折后接到院落西翼。校图上这一角有一处突出，低层门组和上盖是按轮廓推定的。',url=MAP,sourceTitle='北航校图 · 沙河校区'),
  dict(id='JK209',title='一至三号楼的内院',target=[-118,5.762,259.735],eye=[-94.471,53.284,274.751],
       fov=51,code='refine-sh-lab123',description='北面是三号楼，东、西两侧分别是一号和二号。屋面的浅色条带在南侧更为密集。',url=AIR,sourceTitle='沙河 · 实验组团卫星影像'),
  dict(id='JK210',title='四号实验楼西侧',target=[-174.45,5.236,197.013],eye=[-187.141,1.813,204.756],
       fov=51,code='refine-sh-lab4',description='沿西边花园旁的南北路看，西端台阶贴近硬化场地，北侧是四号楼和五号楼之间的院子。',url=MAP),
  dict(id='JK211',title='五号楼南侧廊下',target=[-139.619,4.919,163.173],eye=[-120.487,2.693,167.281],
       fov=58,code='refine-sh-lab5',description='四、五号楼之间有两处连接体。西侧窄廊向南延伸，下面留有矮柱与步行空间。',url=MAP),
  dict(id='JK212',title='六、七号楼与院落',target=[-127.71,12.485,125.597],eye=[-88.613,55.39,171.558],
       fov=55,code='refine-sh-lab6',description='六号楼沿西侧道路南北延伸，七号楼在最北一排。院内可见浅色铺装和一排树。',url=AIR)]
