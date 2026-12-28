"""Hangzhou sports hall. Sizes fitted to the public SW and night aerials.
The glass on the two end elevations is deliberately different. Raw images
are not bundled with the site. See evidence/site-extra.json for the limits.
"""
from sitekit import *
from site_dining import Face
AERIAL='https://h3i.buaa.edu.cn/__local/B/2B/E0/7CF18E140D1FC588CCCC032E7E7_D4659B76_825FCF.jpg'
BANDS='https://h3i.buaa.edu.cn/__local/1/C7/D7/CD55AD420997B2C00C349EA86FA_85B24B5E_6E4EFD.jpg'
SILVER='#bdc7c9'
PANEL='#bdbfba'
SMOKE='pane:#4a606c'
FRAME='#8e9a9f'
def canopy(s):
 g=s.static
 # The stair faces the canal. The glass canopy projects asymmetrically from
 # the east half of the portal. Two splayed side ribs meet the fascia.
 g.begin('HZ S2 | offset south glass canopy')
 c=-132.56;z=424.642
 def point(u,v):
  # Slightly swept leading edge and drop toward the bank.
  return [c+u*(11.064-1.638*v),7.418-2.367*v+.072*(1.-u*u),z+v*13.283]
 for k in range(10):
  u=k*.2-1;U=u+.2
  for j in range(7):
   v=j/7;V=(j+1)/7
   a,b,d,e=point(u,v),point(u,V),point(U,V),point(U,v)
   g.quad(a,b,d,e,'cover:#9fbec0')
   g.beam(a,b,.339 if k==0 else .083,.42 if k==0 else .134,SILVER)
   g.beam(a,e,.097,.107,'#aebabc')
   if j==6:g.beam(b,d,.197,.287,SILVER)
   if k==9:g.beam(e,d,.341,.418,'#c9d1d0')
 for side in [-1,1]:
  a=point(side,0);b=point(side,1)
  g.beam((a[0],a[1]-.167,a[2]),(b[0],b[1]-.149,b[2]),.244,.48,'#d3d9d8')
  g.beam((a[0],6.395,a[2]),(b[0],4.86,b[2]),.194,.225,'#8e9fa5')
  for j in range(1,7):
   x,y,Z=point(side,j/7)
   g.box(x,y-.559+.045*j,Z,.081,.926-.096*j,.095,'#a2aeb3')
 g.box(c,7.203,424.377,22.571,.417,1.579,'#aebdc0')
 # Dark recessed arch: transoms divide the old single black wall into
 # differently lit bays. Ends are clipped against the existing roof spring.
 c0=-145.285
 f=Face(g,c0,423.76,'south')
 # Interpolate the actual 57 upper glass knots of the retained glTF wall.
 # Subdivide each new bay at those knots so the rim has no stair stepping.
 p=next(p for p in s.d['meshes'][0]['primitives'] if s.d['materials'][p['material']]['name']=='V3 recessed dark window')
 v=array(s.d,s.b,p['attributes']['POSITION'])
 curve=np.unique(v[(abs(v[:,0]-c0)<33.6)&(v[:,1]>19)&(abs(v[:,2]-423.76)<.02),:2],axis=0)
 assert curve.shape==(57,2)
 def rim(x):return np.interp(x,curve[:,0],curve[:,1])-.131
 for i in range(16):
  u=(i-7.5)*4.143
  h=rim(c0+u-2.072)
  shade=['#547281','#536e7b','#587282','#4f697a','#536979'][i%5]
  floor=2.713
  for j in range(4):
   hi=(6.962,10.919,14.76,18.71)[j]
   f.box(u,(hi+floor)*.5,.239,4.082,hi-floor-.063,.057,'pane:'+shade)
   f.box(u,hi,.399,4.116,.081,.205,'#536773')
   floor=hi
  x0=c0+u-2.046;x1=c0+u+2.046
  knots=[x0,*[float(x) for x in curve[:,0] if x0+.026<x<x1-.026],x1]
  for l,r in zip(knots,knots[1:]):
   a=rim(l);b=rim(r)
   g.quad((l,18.732,424.031),(r,18.732,424.031),(r,b,424.031),(l,a,424.031),'pane:'+shade)
   g.beam((l,a,424.053),(r,b,424.053),.152,.159,'#67777c')
  f.box(u-2.072,(h+2.701)*.5,.331,.098,h-2.703,.219,'#65767b')
  f.box(u,4.771,.331,.066,4.121,.165,'#7b8e99')
  f.box(u,8.96,.303,.057,3.866,.083,'#6d7f86')
  if i%2==0:f.box(u,12.811,.296,.058,3.743,.062,'#6d7f86')
 f.box(0,7.006,.549,66.26,.292,.527,'#acb4b6')
 f.box(0,3.056,.356,66.35,.523,.222,'#717c7d')
 for u in (-24.838,-12.434,6.215,12.429,18.646):
  f.door(u,5.283,h=3.537,b=2.709,d=.631,n=6,frame='#a8b4b9',shade='pane:#344d59')
  f.box(u,6.424,.714,5.593,.285,.33,'#667981')
 for k in (-178.25,-112.08):g.box(k,19.116,427.648,.094,.139,7.519,'#48555d')
 for i in range(15):
  y=2.66-.168*i
  z=432.82+(i+.5)*(10/15)
  for x in np.arange(-182.98,-106.336,3.597):
   g.flat(x,z,.924,.596,y+.0235,'#9ea5a4')
 # Shorter, clear walking strip with alternating pale and dark ribs.
 for z in [426.19,428.12,430.051,431.981]:g.flat(c0,z,75.483,.062,2.683,'#9b9f9e')
 for x in np.arange(-182.148,-106.751,3.583):g.flat(x,428.487,.644,8.504,2.707,'#aeb5b3')

def bank(s):
 g=s.static;g.begin('HZ S2 | faceted edge of the stepped canal plaza')
 # Only an exterior stone bench and edge walk. No arrows to the water.
 corners=[(-186.804,444.036),(-104.405,444.036),(-100.914,445.743),(-99.791,447.857),(-99.964,450.152),(-102.275,451.87),(-107.451,452.16),(-149.227,452.16),(-156.73,448.927),(-185.69,448.927),(-186.824,447.273)]
 stone=Polygon(corners)
 g.poly(stone,.304,'walk:#a58475',.697)
 g.poly(stone.buffer(-.183,join_style=2),.326,'walk:#a88d81',.135)
 rim=LineString(corners[4:])
 for v in np.arange(.634,rim.length-.254,2.926):
  u=rim.interpolate(v)
  g.post(u.x,u.y,.275,1.409,.048,'#73858d',6)
 for q,r in zip(corners[4:],corners[5:]):
  for y in (.65,1.073,1.379):
   g.beam([q[0],y,q[1]],[r[0],y,r[1]],.053,.067,FRAME)
 for j in range(3):
  z=445.729+.782*j
  x=-149.004-.821*j;X=-103.546
  g.box((x+X)*.5,.516-j*.046,z,X-x,.403-j*.085,.783,'#b4b8b2')
  g.flat((x+X)*.5,z+.324,X-x,.092,.728-j*.089,'#d6d7cb')
  for u in np.arange(x+.96,X-.35,1.219):g.flat(u,z,.024,.646,.722-j*.089,'#919794')
 # Preserve grade access between the broad treads and the riverside walk.
 g.poly(rect(-185.61,444.17,-102.913,445.347),.336,'tile:#a5aaa8',.278)
 g.poly(rect(-186.795,429.086,-185.482,444.31),.166,'tile:#b9beba',.314)
 g.poly(rect(-105.101,430.96,-101.885,444.073),.169,'tile:#b9beba',.338)
 s.protect(stone.buffer(.61),'S2 canal side')
 for x in (-188.238,-99.255):s.place('Street standard',x,.145,440.25,pi*.5 if x<-150 else -pi*.5,.893)


def side(s):
 g=s.static;g.begin('HZ S3 S4 | track apron and garden side')
 # The running track is completely independent of these strips.
 g.poly(rect(-193.341,267.729,-183.717,430.939),.145,'tile:#b6b8ad',.266)
 g.poly(rect(-194.444,304.87,-193.332,404.425),.122,'walk:#525b5c',.278)
 for x in (-192.886,-191.563,-190.892,-189.387,-185.289):
  g.flat(x,349.325,.408,162.974,.152,'#929b9b')
 for z in np.arange(268.76,430.69,4.03):
  g.flat(-188.26,z,8.814,.034,.155,'#889293')
 # White pathway and two green islands at the track entrances.
 for z0,z1 in [(273.737,301.119),(389.713,424.233)]:
  g.poly(rect(-193.02,z0,-188.375,z1),.193,'lawn:#788e4c',.106)
  for x in (-192.839,-188.498):g.box(x,.198,(z0+z1)/2,.17,.204,z1-z0,'#c2c7bc')
  for z in (z0,z1):g.box(-190.713,.197,z,4.527,.191,.183,'#c9c9c5')
 f=Face(g,-183.979,349.499,'west')
 for side in (-1,1):
  Q=Face(g,-183.975 if side<0 else -106.639,349.79,'west'if side<0 else'east')
  for i in range(-20,21):
   u=4.002*i
   if (side==-1 and -9<u<9):continue
   if -80.26<u<80.26:
    Q.box(u,3.618,.104,3.971,.081,.147,'#98a6ab')
    Q.box(u,1.852,.095,.078,3.495,.123,'#8a9a9e')
    Q.box(u,4.746,.092,.076,2.263,.103,'#98a1a8')
    Q.box(u,5.871,.151,4.002,.139,.372,'#ced5d2')
    if abs(i)%4==1:Q.box(u,2.943,.209,.282,5.746,.313,'#9dadb2')
    for k in (-1,1):Q.box(u+k*.956,1.116,.096,1.915,.041,.048,'#97a4aa')
  for u in ([-46.227,27.577,51.688] if side==-1 else [-50.167,-10.38,4.089,43.931,65.653]):
   Q.door(u,4.009,h=3.475,b=.186,d=.286,frame='#a0b1b2',n=4,shade='pane:#40606a')
   Q.box(u,3.816,.505,4.58,.17,1.122,'#93a0a2')
   Q.box(u,.179,.719,4.789,.086,1.578,'#acb6b6')
 # Avoid covering the original doors in the centre of the training hall.
 f.box(.01,4.21,.489,13.294,.236,1.434,'#aebbbf')
 f.box(.01,3.977,.524,12.636,.162,1.264,'#7d8a8f')
 for k in (-4.799,-1.599,1.601,4.801):
  f.box(k,1.344,.331,.08,2.477,.123,'#94a6aa')
  f.box(k,2.796,.317,3.016,.137,.189,'#9eaeb3')
  for v in [-.107,.107]:f.box(k+v,1.603,.421,.052,.901,.067,'#b6c2c4')
 f.box(0,.204,.432,13.167,.103,1.775,'#b3b8b7')
 f.box(0,.189,1.747,13.182,.084,.961,'#9ca3a6')
 g.poly(rect(-106.896,268.184,-102.511,431.81),.161,'tile:#b8bbb7',.284)
 for x in (-106.13,-105.144,-104.12,-103.118):g.flat(x,349.942,.181,163.131,.173,'#9ea6a4')
 for z in np.arange(269.093,431.19,2.883):
  g.flat(-104.685,z,4.307,.027,.17,'#8c9693')
 s.protect(rect(-193.27,268.99,-183.64,433.386),'western sports apron')
 s.protect(rect(-106.975,269.05,-102.502,431.84),'eastern sports apron')
def build(s):
 if s.key!='hangzhou':return []
 canopy(s);side(s);bank(s)
 return [
  dict(id='S2',title='篮球馆南面 · 临水大台阶',code='refine-hz-arena',
       target=[-139.,10.435,426.],eye=[-159.,14.,474.],fov=53,
       description='南侧弧顶下是内退的深色玻璃幕墙，偏东一段浅色玻璃雨棚向水边挑出。大台阶一直落到河岸平台。',
       url=AERIAL,sourceTitle='北航杭州国际校园 · 体育馆西南航拍'),
  dict(id='S2',title='河岸回望体育馆',code='refine-hz-water-stair',
       target=[-142.831,4.873,430.38],eye=[-183.32,22.463,459.907],fov=51,
       description='宽窄相间的铺装条带顺着台阶延伸。沿岸步道转过折角，雨棚的两根斜梁落向台阶。',
       url=AERIAL,sourceTitle='北航杭州国际校园 · 体育馆西南航拍'),
  dict(id='S3',title='训练馆 · 跑道一侧',code='refine-hz-training-track',
       target=[-179.33,7.61,337.182],eye=[-202.33,4.227,363.771],fov=55,
       description='由跑道边向东看，馆外几道深浅铺装平行延伸，入口上方的银色横带向屋顶弯起。',
       url=AERIAL,sourceTitle='北航杭州国际校园 · 体育场和训练馆'),
  dict(id='S3',title='运动馆东面的曲面',code='refine-hz-ribbons',
       target=[-109.529,10.531,342.229],eye=[-55.33,18.455,292.241],fov=47,
       description='沿花园一侧看，底层玻璃窗上方的五道折带向两端弯转，和西面连成一个大屋顶。',
       url=BANDS,sourceTitle='北航杭州国际校园 · 体育馆东面全景')]
