"""Xueyuan dining buildings. Match observed features to the registered outlines.
The courtyard wall, routes and roof equipment are visual models only."""
from sitekit import *
from site_courts import glassrail
from site_residence import AL,TRIM,CREAM
PANO='https://www.720yun.com/vr/b9ejzgwnvv6?s=15110279'
ARCH='https://timecampus.asia/'
DINING='https://www.buaa.edu.cn/info/1065/1757.htm'
BAKERY='https://bhhq.buaa.edu.cn/info/1015/3350.htm'
SKY='pane:#47616f'; SHADOW='#384651'
class Face:
 # Reading from the public side; u grows from left to right on the photograph.
 def __init__(self,g,x,z,n):
  self.g=g;self.x=x;self.z=z;self.n=n
  self.nx,self.nz={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}[n]
 def point(self,u,y,d):
  return [self.x+self.nz*u+self.nx*d,y,self.z-self.nx*u+self.nz*d]
 def box(self,u,y,d,w,h,t,c):
  x,y,z=self.point(u,y,d);self.g.box(x,y,z,w if self.nz else t,h,t if self.nz else w,c)
 def label(self,name,u,y,d,w,col):
  self.g.label(name,self.point(u,y,d),w,col,self.n)
 def handrail(self,lo,hi,h,d):
  for y,w in [(h+.07,.047),(h+.53,.034),(h+1.023,.064)]:self.box((lo+hi)/2,y,d,hi-lo,w,w,TRIM)
  for k in np.linspace(lo,hi,1+max(1,round((hi-lo)/.147))):
   self.box(k,h+.495,d,.027,1.017,.035,'#808a8b')
 def door(self,u,w,h=3.3,b=.202,d=.251,n=4,frame='#a3b1b3',shade=SKY):
  self.box(u,b+h/2,d,w+.135,h,.097,SHADOW)
  dh=min(2.46,h*.789)
  for k in range(n):
   t=u+w*((k+.5)/n-.5)
   self.box(t,b+.5*dh,d+.058,w/n-.054,dh-.076,.04,shade)
   self.box(t,b+(dh+h)*.5,d+.059,w/n-.039,h-dh-.067,.048,'pane:#5c737b')
   if k>=n//2-1 and k<=n//2:
    self.box(t,b+1.13,d+.106,w/n-.015,.073,.033,'#9aa49f')
    self.box(t+(.5*w/n-.113)*(1 if k==n//2-1 else -1),b+1.19,d+.167,.039,.831,.064,'#bec1b8')
  for j in range(n+1):self.box(u+w*(j/n-.5),b+h*.5,d+.097,.054,h+.013,.081,frame)
  for y in (.057,dh,h-.017):self.box(u,b+y,d+.146,w,.067,.049,frame)
def climbing(g):
 # Raked shell, non-parallel folds, visible climbing holds pinned to the
 # surface by barycentric interpolation. Local u goes north on the east side.
 wall=Face(g,-162.58,-441.18,'east')
 g.begin('North canteen | folded bouldering wall and independent grips')
 blue='#1b4f99';indigo='#193976';light='#b8bec9';mist='#a5b1cc'
 uv=[
 [(-7.53,.31),(-5.5,.49),(-3.1,.36),(-.32,.51),(2.67,.42),(4.53,.35),(6.14,.41),(7.49,.52)],
 [(-7.53,.67),(-5.11,.97),(-2.6,1.31),(-1.28,.91),(1.98,.73),(4.71,.62),(5.06,.59),(7.49,.696)],
 [(-7.53,.92),(-6.27,1.31),(-3.93,1.663),(.17,1.55),(2.41,2.02),(3.64,1.975),(5.72,1.33),(7.49,1.23)],
 [(-7.53,1.024),(-6.55,1.245),(-3.81,1.855),(.54,2.702),(2.94,3.012),(4.34,2.487),(6.18,2.035),(7.49,1.742)],
 [(-7.53,.891),(-5.93,1.25),(-3.67,1.623),(-.56,2.185),(1.75,3.584),(4.25,3.196),(6.99,1.731),(7.49,1.595)],
 [(-7.53,1.151),(-5.16,1.639),(-3.39,1.884),(-2.07,2.473),(.165,2.434),(3.71,2.503),(7.04,1.64),(7.49,1.73)]]
 y=[.182,2.678,5.186,7.628,10.117,12.92]
 pal=[[light,light,mist,indigo,'#3b9aad',light,light],
      [light,light,indigo,blue,'#3996ab',mist,light],
      [blue,blue,indigo,indigo,'#3d9ab1',light,mist],
      [blue,'#1b53a2',blue,'#2e579d',light,'#589ebd',light],
      [blue,'#1a4d88','#28589e',mist,light,mist,light]]
 rn=np.random.default_rng(531)
 def P(i,k):
  u,d=uv[i][k];return np.array(wall.point(u,y[i],d))
 def panel(a,b,c,col):
  g.raw([a,b,c],[[0,1,2]],col)
  area=.5*np.linalg.norm(np.cross(b-a,c-a))
  for j in range(round(area*1.12)):
   t=rn.uniform(.06,.9);u=(1-t)*rn.uniform(.1,.9)
   p=a*t+b*u+c*(1-t-u)
   col=['#ddbf3e','#dc773e','#bd3d62','#b9bab3','#70488d','#254b64','#384037'][int(rn.integers(7))]
   rad=.067+.052*rn.random()
   g.orb(p[0]+.025,p[1],p[2],rad*.756,rad*.874,rad*1.24,col,5,3)
 for i in range(5):
  for k in range(7):
   a,b,c,d=P(i,k),P(i,k+1),P(i+1,k+1),P(i+1,k)
   color=pal[i][k]
   panel(a,b,c,color)
   panel(a,c,d,{(1,2):light,(1,3):indigo,(2,0):light,(2,1):'#2c58ad',(2,4):indigo,(3,2):'#235797',(3,3):light,(3,5):'#3590b1',(4,3):blue}.get((i,k),color))
  for k in (0,7):
   g.quad(P(i,k),P(i+1,k),wall.point(uv[i+1][k][0],y[i+1],.024),wall.point(uv[i][k][0],y[i],.024),'#747d8c')
 for k in range(7):
  g.quad(P(5,k),P(5,k+1),wall.point(uv[-1][k+1][0],y[-1],.024),wall.point(uv[-1][k][0],y[-1],.024),'#8f93a0')
 for i,k,u,v,c in [(2,0,.4,.36,'#e9bf33'),(1,2,.58,.52,'#bf2858'),(1,4,.2,.61,'#d26f35'),(3,1,.43,.39,'#e0e1da')]:
  v=min(v,1-u)
  a,b,q=P(i,k),P(i,k+1),P(i+1,k+1)
  p=a*(1-u-v)+b*u+q*v
  g.orb(p[0]+.087,p[1],p[2],.25,.398,.408,c,5,3)
 # Independent guard along the side of the sunken training edge.
 g.box(-158.83,.216,-441.18,7.386,.051,16.52,'#8591a0')
 for a,b in [((-155.13,-449.46),(-155.13,-432.9)),((-155.13,-449.46),(-162.42,-449.46)),((-155.13,-432.9),(-159.52,-432.9))]:
  glassrail(g,a,b,.24,1.473,1.08)
def north(s):
 g=s.static
 def prior(m,t,l,h,c):
  q=(l[:,0]>-226)&(h[:,0]<-152)&(l[:,2]>-480)&(h[:,2]<-411)
  if m==1:return q&((h[:,0]>-162.57)|(h[:,2]>-419.159)|(l[:,0]<-222.012)|(l[:,2]<-475.01))
  if m==18:return q&(l[:,2]>-419.39)&(h[:,2]>-418.77)
  return q
 s.edit({1,18,59},prior,'north-canteen old outer glazing and flush wall')
 g.begin('North canteen | fluted metal, corner entrance and clear apron')
 # Faces are registered at x -222 / -162.58 and z -475 / -419.16. The
 # southern and eastern cheeks have slender windows, the west wall deep blades.
 for name,x,z,w,bays,narrow in [('south',-192.29,-419.16,59.42,25,True),('east',-162.58,-447.08,55.84,24,True),
                           ('west',-222,-447.08,55.84,28,False),('north',-192.29,-475,59.42,26,False)]:
  f=Face(g,x,z,name);dx=(w-1.01)/bays
  f.box(0,13.175,.172,w,.756,.366,AL)
  f.box(0,4.04,.426,w,.559,.857,CREAM)
  f.box(0,3.781,.398,w-.109,.081,.914,TRIM)
  for k in range(bays):
   u=dx*(k+.5-bays*.5);gap=.417 if narrow else dx-.116
   if name=='east' and -13.65<u<1.7:continue
   f.box(u,8.67,.048,gap,8.575,.135,SKY if narrow else 'pane:#536a71')
   if narrow:
    for d in (-1,1):
     f.box(u+d*(gap/2+.038),8.68,.115,.109,8.609,.202,AL)
    for y in (5.64,8.34,11.12):f.box(u,y,.121,gap,.054,.049,TRIM)
   else:
    f.box(u-.5*dx,8.649,.357,.12,8.667,.756,CREAM)
    for y in (5.98,8.75,11.5):f.box(u,y,.138,gap,.087,.064,'#87969b')
  for sign in [-1,1]:
   f.box(sign*(w/2-.197),8.849,.171,.449,9.236,.348,AL)
  # Dark glazed shopfront under a shallow projecting roof with split doors.
  end=w/2-3.32
  f.box(0,2.01,.022,w,3.83,.106,AL)
  for j in range(8):
   u=end*((j+.5)/4-1)
   if name=='east' and (-20.6<u<2.44 or u>21.1):continue
   if name=='south' and j in (1,2,5,6):continue
   f.door(u,end/4-.169,h=3.426,d=.123,n=5,frame='#697777',shade='pane:#3f5962')
  f.box(0,.385,.115,w,.352,.24,'#9d9e98')
  if name in ('south','west'):
   for u in [-end*.5,end*.5]:
    if name=='south':f.door(u,end*.5-.071,h=3.428,d=.146,n=9)
    f.box(u,3.793,1.318,end*.5+.71,.163,2.627,'lining:#a8afac')
    for t in (-1,1):
     f.box(u+t*(end*.25+.17),1.98,2.135,.177,3.623,.245,TRIM)
  if name=='east':
   f.door(-17.13,4.26,h=3.337,d=.489,n=4)
   f.box(-17.13,3.723,1.239,4.881,.211,2.526,TRIM)
   f.box(-17.13,3.584,1.305,4.307,.073,1.934,'cover:#a8bdc2')
   for k in [-1,1]:f.box(-17.13+k*2.17,1.946,1.651,.115,3.593,.112,'#6b787b')
 g.poly(rect(-208.3,-463.73,-176.4,-430.31),.202,'#a5a7a1',.372)
 g.poly(sh.union_all([rect(-225.3,-419.44,-140.29,-414.93),rect(-162.98,-480.14,-140.35,-419.41),rect(-227,-480.23,-162.52,-474.89),rect(-226.82,-475.02,-221.77,-418.97)]),.199,'tile:#babbb3',.378)
 climbing(g)


def roof_unit(g,x,z,w,d,h,base,clad='lining:#c3bfb5'):
 g.box(x,base+h/2-.032,z,w,h+.076,d,clad)
 g.box(x,base+h+.048,z,w+.16,.112,d+.15,'#d4d0c8')
def register_roofs(s):
 g=s.static;g.begin('North residence | aerial equipment rows')
 # Three long east-west rows are also on the shallow south wing. Images
 # establish the direction and extent. No technical solar specification.
 def bank(x0,x1,z0,n,step,floor=25.69):
  width=x1-x0
  for r in range(n):
   z=z0+r*step
   # The two streams of water tanks/hatches already on axis are retained.
   holes=[-82.945] if (x0<-86 and x1>-79 and (z<-470.2 or -389.33<z<-383.6)) else []
   segments=[(x0,x1)] if not holes else [(x0,-84.99),(-80.92,x1)]
   for l,u in segments:
    for x in [l+.133,u-.133]:
     g.box(x,floor+.307,z,.095,.636,.103,'#777b78')
    cnt=round((u-l)/2.246)
    if not cnt:continue
    for j in range(cnt):
     xx=l+(j+.5)*(u-l)/cnt;w=(u-l)/cnt-.037
     g.beam((xx,floor+.806,z-.805),(xx,floor+.147,z+.770),w,.091,'#7e8c91')
     for d in [-.5,.5]:
      g.beam((xx+w*d,floor+.863,z-.806),(xx+w*d,floor+.204,z+.77),.041,.042,'#cbd2d3')
     if j%3==1:g.box(xx,floor+.307,z-.467,.081,.673,.086,'#89908e')
    g.box((l+u)*.5,floor+.847,z-.819,u-l,.11,.094,'#c3c4bd')
    g.box((l+u)*.5,floor+.105,z+.775,u-l,.095,.11,'#c6c6ba')
 bank(-112.34,-53.52,-473.988,5,2.46)
 bank(-138.78,-126.41,-448.64,3,2.462)
 bank(-39.54,-27.06,-448.64,3,2.462)
 bank(-112.21,-53.71,-388.73,2,2.56)
 bank(-138.69,-27.24,-381.54,3,2.712)
 for x,z in [(-125.52,-460.23),(-40.37,-460.23),(-125.97,-389.49),(-40.13,-389.49)]:
  # Keep roof bulkheads clear of the courtyard edge.
  x+=-3.416 if x<-80 else 3.42
  roof_unit(g,x,z,7.24,5.92,1.361,25.54)
  g.box(x,26.42,z+2.995,1.798,1.097,.081,'#898d8c')
  for l in range(5):g.box(x,26.01+.183*l,z+3.037,1.854,.055,.042,'#a9ada7')
 for k in range(6):
  for q in range(2):roof_unit(g,-37.94+1.632*k,-402.28+2.28*q,1.11,1.63,.627,25.516)
 g.begin('North canteen | illuminated central court and rooftop bands')
 for x in [-217.26,-167.32]:
  for z in [-470.42,-425.33]:
   roof_unit(g,x,z,7.01,5.51,1.973,13.663)
   g.box(x,14.625,z+2.779,3.09,.713,.084,'#7f8280')
  if x>-180:
   for z in np.arange(-465.82,-431.161,1.87):
    g.box(x,14.022,z,7.72,.349,1.116,'#a9aca9')
    for tt in (-.35,.0,.35):g.box(x,14.223,z+tt,7.68,.074,.097,'#cbcdc4')
 # Inside the perimeter there is a lower, visibly busy horizontal zone
 # with roof grilles, not a lawn extending through the body of the canteen.
 g.box(-192.21,2.335,-447.068,31.81,4.241,33.36,'lining:#b7b6ad')
 g.box(-192.21,4.511,-447.068,31.87,.138,33.38,'#bdbeba')
 for x,z,w,d,h in [(-186.67,-451.55,17.56,8.93,2.37),(-203.1,-458.03,7.33,7.98,1.18),(-201.24,-437.52,11.77,6.64,1.32),(-188.24,-441.3,9.41,4.72,1.714)]:
  roof_unit(g,x,z,w,d,h,4.573)
 for x in np.arange(-203,-181,3.21):
  g.box(x,6.413,-435.74,2.786,.174,6.744,'pane:#849199')
  for u in [-1.443,0,1.443]:g.box(x+u,6.54,-435.74,.071,.131,6.92,TRIM)
 for k in range(8):
  z=-458.13+2.277*k;roof_unit(g,-179.08,z,2.51,1.96,2.591,4.583,'#bdbeb8')
  for off in [-.49,.61]:g.post(-179.08+off,z,7.245,7.304,.478,'#626966',10)
def precinct(s):
 g=s.static;g.begin('North dining | entry pavement and east walk')
 # Cross section estimated from the campus panorama with the 15 sign.
 # The lane stays between the steps of 15 and the climbing apron.
 def local_lane(x,z,X,Z,level):
  g.tile([x,z,X,Z],level,'road:#6b7174')
  for j in [x,X]:g.box(j,level-.016,(z+Z)/2,.174,.313,Z-z,'#b8b8af')
 local_lane(-151.5,-484.2,-144.46,-411.93,.229)
 g.poly(rect(-239.18,-414.94,-140.107,-407.66),.206,'road:#73797c',.364)
 g.poly(rect(-239.43,-407.662,-140.267,-405.911),.26,'tile:#adae9e',.428)
 g.poly(rect(-232.69,-475.237,-226.746,-414.719),.146,'walk:#aaab9e',.331)
 g.poly(rect(-151.64,-514.11,-144.39,-480.04),.174,'road:#797b7e',.341)
 for z0,z1 in [(-479,-461.1),(-458.41,-450.39)]:
  g.box(-153.11,.153,(z0+z1)*.5,2.601,.354,z1-z0,'#b5bbb1')
  g.tile([-154.316,z0+.124,-151.91,z1-.134],.331,'lawn:#627b41')
  for k in range(round((z1-z0)/6.13)):
   z=z0+2.88+6.119*k
   s.place('Way tree',-153.174,.322,z,z,.799)
 for x in np.arange(-231.45,-164.9,6.567):
  g.box(x,.111,-405.51,4.629,.333,1.896,'#b9bbaf')
  g.tile([x-2.184,-406.41,x+2.19,-404.71],.281,'lawn:#87974c')
  s.place('Way tree',x,.287,-405.53,x,1.139+.162*cos(x))
  for j in (-1,1):s.place('Privet',x+j*1.048,.291,-405.54,x+j,.902)
 for xx in [-227.26,-157.58]:
  for k in range(6):g.flat(xx,-414.29+1.142*k,2.813,.416,.219,'#eae9df')
 for sg in [-1,1]:
  z=-418.26+sg*.337
  g.box(-192.68,.177,z,57.12,.104,.134,'#aeab97')
 for t in range(8):g.flat(-147.934,-472.62+t*.532,6.37,.189,.241,'#d1ab42' if t%2 else '#353a39')
 for k in range(11):
  x=-214.89+4.76*k
  if 'Low path light' in s.models:s.place('Low path light',x,.205,-415.77,0,.85)
 for z in [-476.52,-456.37,-425.43,-416.42]:
  g.box(-143.67,.037,z,1.509,.398,2.47,'tile:#b7b8b2')
  if 'Street standard' in s.models:s.place('Street standard',-143.69,.233,z,pi,.955)
 s.protect(rect(-156.68,-485.03,-142.64,-411.9),'north east lane')
 s.protect(rect(-229.21,-418.73,-154.32,-407.46),'north south lane')
 # A ramp and rows of windows border the pavement. The glazed canopy sits
 # to the left of the climbing wall, with a narrow area for parked cycles.
 for k in range(5):
  x=-202.15+k*2.37
  g.box(x,.322,-416.9,2.21,.327,1.306,'#adaea1')
  for v in [-.593,0,.593]:s.place('Privet',x+v,.446,-416.89,k,.921)
 for z in [-464.36,-467.81]:
  for x in [-159.56,-155.89]:
   g.box(x,.33,z,3.07,.252,2.44,'#bdbcb1')
   g.box(x,.468,z,2.851,.057,2.219,'#70864d')
   s.place('Braced sapling',x,.49,z,z,.943)
def build(s):
 if s.key!='xueyuan':return []
 north(s);register_roofs(s);precinct(s)
 return [*east(s),*heyi(s),
  dict(id='ST101',code='refine-north-climb',title='攀岩墙与东入口',target=[-162,6.4,-438.2],eye=[-147.84,3.51,-414.8],fov=49,
    description='面向新北公寓一侧有蓝灰相间的攀岩墙，墙面向外折起，左侧为玻璃门。折面与岩点按全景近似。',url=PANO),
  dict(id='SS115',code='refine-xy-15',title='15 公寓端墙与楼号',target=[-132.13,6.18,-442.21],eye=[-122.093,2.57,-421.08],fov=49,
    description='校园路口可以看到银灰板上的蓝色 15 和楼名。横档、窗台和成组格栅按北区特写补充。',url=PANO),
  dict(id='SS113',code='refine-xy-13',title='庭院里的窗和雨篷',target=[-92.508,5.15,-389.876],eye=[-100.204,2.09,-396.081],fov=54,
    description='下几层窗的上方有横档，窗边有窄开启扇，门口雨篷下为玻璃门。窗格和挑出距离按公开照片估计。',url='https://zwb.buaa.edu.cn/info/1308/3500.htm')]


def east(s):
 g=s.static;g.begin('Xueer | main arched glazing and door bays')
 f=Face(g,60,-54,'east')
 # Existing five arches and the round end windows are retained. Follow
 # the thick white radial reveals and fine rectangular transom profiles.
 for k in range(-2,3):
  u=k*5.
  for du in [-2.285,2.285]:
   f.box(u+du,5.764,.443,.177,10.93,.267,'lining:#c4c7bd')
  for v in [-1.37,1.37]:
   f.box(u+v,5.746,.457,.057,10.773,.062,TRIM)
  for y in (.951,3.215,5.49,7.61,9.91):
   f.box(u,y,.461,4.427,.071,.097,'#a3aeb4')
  for y in (.547,3.79,6.04,8.31,10.56):f.box(u,y,.487,4.513,.064,.092,'#cdd2c7')
  for j in range(16):
   def w(v):
    a=v*pi/16;return f.point(u+2.351*cos(a),11.18+2.351*sin(a),.428)
   g.beam(w(j),w(j+1),.227,.166,'#d0cfc5')
 for sign in (-1,1):
  f.door(sign*14.29,3.113,h=3.416,b=.271,d=.32,n=4)
  f.box(sign*14.29,3.74,1.063,4.26,.174,2.18,'#b6b7b1')
  for i in range(12):
   def pt(t):
    a=t*pi/6;return f.point(sign*15+1.291*cos(a),13.0+1.291*sin(a),.266)
   g.beam(pt(i),pt(i+1),.155,.146,'#d6d4c8')
 for k in range(2):
  f.box(0,15.488+k*.911,.342+k*.237,35.23,.16,.841+k*.422,'#b9b7ac'if not k else'#825d50')
 g.poly(rect(59.97,-72.39,68.37,-36.35),.169,'tile:#b9b5a8',.297)
 g.poly(rect(62.117,-71.78,65.22,-36.82),.177,'walk:#b0a996',.074)
 # Low hedge by the eastern arches. Cut it away from the entrance pads.
 g.box(61.57,.291,-54,1.04,.245,21.556,'#b5b7a7')
 g.box(61.57,.519,-54,.87,.283,21.284,'hedge:#567334')
 for z in np.arange(-64.227,-43.54,.685):s.place('Privet',61.584,.316,z,z,.961)
 g.begin('Xueer | west return and south facade')
 west=Face(g,13,-54.5,'west')
 # The west back was featureless. The layout follows the side bays with
 # a blank service band; exact rear fenestration is an approximation.
 for j in range(3):
  u=(j-1)*10.
  west.box(u,8.436,.076,9.69,15.908,.179,'tilewall:#cecec7')
  if j==1:west.door(u,4.53,h=3.263,b=.244,d=.333)
  if j==0:
   for off in [-3.1,-.19,2.74]:
    west.box(u+off,2.44,.213,2.47,1.79,.14,'#727c80')
    for l in range(8):west.box(u+off,1.733+l*.196,.32,2.41,.071,.11,TRIM)
  for off in (-2.81,.033,2.875):
   for y in (6.3,10.172,14.123):
    w=2.014 if j!=1 else 1.593
    west.box(u+off,y,.202,w,2.395,.155,'pane:#718287')
    west.box(u+off,y-.988,.316,w+.104,.112,.265,CREAM)
    west.box(u+off,y+.491,.304,w,.069,.076,AL)
    west.box(u+off+.252,y,.291,.063,2.311,.069,AL)
 for sign in [-1,1]:
  wall=Face(g,36.5,-37 if sign==1 else -72,'south' if sign==1 else 'north')
  for u in np.arange(-19.5,20.1,3.9):
   for y in np.linspace(2.39,14.1,4):
    if sign==1 and u<-11.54 and y<3.12:continue
    wall.box(u,y,.135,.079,1.99,.068,CREAM)
    wall.box(u,y+.431,.144,2.65,.078,.067,CREAM)
    wall.box(u,y-1.024,.136,2.913,.108,.22,AL)
  for u in [-8.62,6.82,19.717]:
   wall.box(u,7.407,.085,.121,14.674,.117,'#969e9e')
   for y in np.arange(.77,14.23,2.35):wall.box(u,y,.117,.204,.056,.128,TRIM)
 g.begin('Xueer | Hangwei Xingyu storefront')
 # BUAA dining page image 10: vertical timber fins, four risers, glass
 # vestibule to the right of a deep display window. South-facing return
 # inferred from the SW corner position and the housing block at frame left.
 wall=Face(g,13.,-37.,'south')
 wall.box(5.784,2.141,.232,11.561,4.281,.331,'tilewall:#d2cec4')
 wall.box(5.781,3.873,.688,11.718,.135,1.466,'#dad7cb')
 wall.box(5.781,3.394,.509,11.419,.721,.273,'#343e39')
 for t in np.arange(.16,11.466,.115):
  wall.box(t,3.375,.664,.043,.614,.067,'#54564a')
 for y in [3.003,3.746]:wall.box(5.81,y,.684,11.544,.051,.102,'#4c5653')
 # Individual sign characters have uneven spacing in the photograph.
 for t,ch in enumerate('航味星语'):wall.label(ch,2.416+t*.929,3.395,.745,.475,'#ebd3a1')
 wall.label('烘焙坊',6.389,3.381,.743,1.459,'#f4dcad')
 for k,txt in enumerate(['蛋糕','饮品','茶歇']):wall.label(txt,7.977+.826*k,3.325,.741,.506,'#e8d0a0')
 wall.box(3.374,1.891,.45,5.513,2.18,.166,'pane:#557079')
 for y in [.781,2.025,2.985]:wall.box(3.374,y,.574,5.561,.063,.096,'#dcdfd9')
 for x in np.linspace(.666,6.074,7):
  wall.box(x,1.877,.571,.063,2.164,.089,'#d2dada')
 wall.box(3.395,.449,.463,5.611,.631,.124,'tilewall:#d5d4ce')
 wall.door(8.413,2.223,h=2.306,b=.679,d=.481,n=4,frame='#b0b6b3',shade='pane:#465762')
 wall.box(10.817,1.918,.432,1.15,1.594,.08,'pane:#7e898a')
 wall.box(10.817,2.338,.496,1.156,.048,.064,'#d2d8ce')
 wall.box(8.481,.414,1.159,3.13,.531,1.263,'#c8c3b7')
 wall.box(8.421,.693,1.113,1.47,.021,.661,'#923b30')
 for k in range(4):
  rise=.128*(4-k)
  wall.box(8.481,.163+rise*.5,1.928+.337*k,3.13,rise,.337,'#c3beb5')
  wall.box(8.481,.165+rise,2.031+.337*k,.417,.021,.108,'#554937'if k!=1 else'#e6b555')
 for sign in [-1,1]:
  wall.box(8.481+sign*1.588,.464,1.917,.143,.641,2.485,'#d5d4cb')
  # Freestanding temporary menu boards with their own feet.
  u=8.49+sign*1.752
  wall.box(u,1.155,1.322,.451,.765,.074,'#365569'if sign<0 else'#812d48')
  wall.box(u,1.204,1.369,.391,.58,.026,'#dce0ce')
  for d in (-1,1):wall.box(u+.16*d,.508,1.345,.031,.764,.043,TRIM)
 for u in [.886,1.953,3.571,4.656,6.015]:
  p=wall.point(u,0,1.17)
  g.post(p[0],p[2],.147,.569,.186,'#e5e2d6')
  s.place('Privet',p[0],.548,p[2],u,.716)
 # The west side entry apron joins the corridor between 5 and 6.
 g.poly(sh.union_all([rect(9.19,-72.288,13.01,-37.1),rect(9.19,-37.1,60.18,-33.11)]),.156,'walk:#bdb6ac',.301)
 s.protect(rect(13.13,-37.54,25.09,-33.15),'bakery front')
 s.protect(rect(60,-71,68,-37),'eastern dining plaza')
 g.begin('Xueer | rooftop cap, light wells and screened plant')
 roof_unit(g,41.48,-54.6,30.846,12.93,.674,17.101,'#aca090')
 g.box(41.44,17.973,-54.62,30.963,.271,13.195,'#99948a')
 for k in range(12):
  g.box(26.466+2.741*k,18.117,-54.597,.046,.044,13.09,'#b1aca2')
 for i in range(4):
  roof_unit(g,16.292+i*3.574,-67.626,3.06,3.327,.663,17.121)
  for j in [-.766,.766]:
   g.post(16.292+i*3.574+j,-67.626,17.801,18.038,.596,'#646963',10)
 for j in range(4):
  g.box(17.54,17.66,-61.96+j*4.033,4.681,1.168,3.456,'#a49d90')
  g.box(17.54,18.34,-61.96+j*4.033,4.398,.273,2.99,'#8b8b80')
 g.box(37.702,17.536,-44.324,39.17,.817,1.739,'#985534')
 g.box(37.702,17.979,-44.324,39.419,.076,1.891,'#c08354')
 return [
   dict(id='ST103',title='航味星语烘焙坊',target=[18.815,2.293,-36.23],eye=[18.03,1.99,-26.513],fov=51,code='refine-xy-bakery',
    description='烘焙坊位于学二食堂楼一层西南角。横招牌下是大玻璃橱窗和右侧台阶。根据校方照片推定门朝向，沿街窗数有估计。',url='https://www.buaa.edu.cn/info/1065/1756.htm'),
   dict(id='ST103',title='面向九号楼的拱窗',target=[60.29,6.72,-53.822],eye=[79.64,4.19,-43.16],fov=62,code='refine-xy-dining-arch',
    description='东侧的拱形窗面向九号楼。照片中原来跨街的高架连廊已经拆除，路边保留带状绿篱。',url='https://zwb.buaa.edu.cn/info/1488/4972.htm')]


def heyi(s):
 g=s.static;g.begin('Heyi | west entrance court and inset ground floor')
 # Archive ST102 shows paired external bays; the west forecourt in BUAA
 # event photographs anchors the projected tower side. On the 2026 image the
 # two small rectangular projections are west at z ~ -111 m and -79 m.
 def old(m,t,l,h,c):
  return (l[:,0]>-222)&(l[:,2]>-148)&(h[:,0]<-173)&(h[:,2]<-35)
 s.edit({59},old,'Heyi old east-facing schematic')
 assert s.strip[-1]['tag']=='Heyi old east-facing schematic' and s.strip[-1]['removed']==1248
 sand='lining:#b2a58e';warm='lining:#968a79';dark='lining:#625a56'
 f=Face(g,-217,-92.50,'west')
 g.box(-199.5,1.817,-92.5,29.05,3.714,104.36,'#555c5d')
 g.box(-199.5,9.612,-92.5,35,11.971,107,warm)
 g.box(-199.5,3.585,-92.5,35.21,.211,107.193,'#b5b0a2')
 for face in [Face(g,-214.025,-92.5,'west'),Face(g,-184.975,-92.5,'east')]:
  for k in range(-8,9):
   center=k*6.034
   face.door(center,5.876,h=3.093,b=.285,d=.067,n=5,frame='#596165',shade='pane:#40515d' if k%3 else 'pane:#5d696d')
   face.box(center,3.291,.281,5.9,.226,.235,'#514f48')
   if -3<k<3:continue
   face.box(center-3.017,1.869,1.378,.49,3.497,.544,'lining:#83786a')
   face.box(center-3.017,.497,1.378,.539,.672,.581,'#706e65')
 for sign in (-1,1):
  u=sign*34.5
  f.box(u,10.544,.743,18.947,13.829,1.693,CREAM)
  f.box(u,17.495,.784,19.189,.151,1.901,'#d9d5c9')
  for y,h,n in [(6.678,3.329,3),(10.672,3.642,3),(14.5,2.844,2)]:
   f.box(u,y,1.609,16.047,h,.134,'pane:#697a80')
   for j in np.linspace(-8.04,8.04,10):
    f.box(u+j,y,1.712,.079,h+.094,.093,'#747c7a')
   for j in np.linspace(y-h/2,y+h/2,n+1):f.box(u,j,1.742,16.128,.061,.106,'#7d8581')
  # Exposed corner balconies visible next to each projecting curtain wall.
  for i in (-1,1):
   uc=u+i*10.635
   f.box(uc,10.578,.061,2.361,13.729,.15,'#5a5a58')
   for y in (3.642,8.002,12.245):
    f.box(uc,y,1.037,2.399,.244,2.22,'#b8b4a9')
    f.box(uc,y+1.435,.183,1.329,2.724,.128,'pane:#516068')
    f.handrail(uc-1.174,uc+1.174,y+.122,2.103)
    f.box(uc,y+.476,.942,.938,.674,.57,'#c4c5bc')
    f.box(uc,y+.476,1.236,.637,.503,.023,'#787c78')
   f.box(uc,17.195,1.097,2.465,.192,2.351,AL)
  # Physical stairs read as a pair of pairs in each window group, not one
  # dark horizontal stripe. Use paired landings and a short concrete cap.
  v=-18.72 if sign<0 else 15.95
  f.box(v,8.991,2.135,7.14,18.112,4.494,'lining:#c8bca3')
  f.box(v,18.124,2.23,7.435,.191,4.611,'#d9cdb9')
  for k in range(4):
   y=5.124+k*3.53
   for x in [-2.211,2.211]:
    for dy in (-.614,.614):
     f.box(v+x,y+dy,4.411,1.014,.777,.088,'pane:#384756')
     f.box(v+x,y+dy-.406,4.449,1.129,.083,.236,'#a69e90')
  f.door(v,4.718,h=2.903,b=.718,d=4.379,n=4)
  f.box(v,3.633,5.681,7.301,.182,2.733,'#8e8a7c')
  for j in range(4):
   y=.157+(4-j)*.139
   f.box(v,y*.5,5.224+.327*j,7.552,y,1.723 if j==0 else .351,'#b7b2a6')
  for off in (-3.619,3.619):
   g.beam(f.point(v+off,1.763,5.104),f.point(v+off,1.221,7.196),.049,.055,TRIM)
   for dep in [5.126,6.234,7.181]:
    f.box(v+off,1.193-(dep-5.1)*.241,dep,.048,1.219,.049,TRIM)
 for u in [-49,-47.95,-46.9,46.9,47.95,49]:
  f.box(u,9.929,.124,.634,12.601,.102,'pane:#5e7075')
  for y in (5.74,9.586,13.749):f.box(u,y,.193,.627,.056,.079,TRIM)
 for u in [-47.95,47.95]:f.box(u,16.262,.229,3.478,.136,.51,CREAM)
 # The central, darker window group sits between the two stair projections.
 for z in (-10.94,-5.979,-.839,4.263,9.113):
  for y in (6.085,10.184,14.187):
   f.box(z,y,.139,3.998,2.435,.139,'pane:#525e64')
   for dx in (-1.09,0,1.09):f.box(z+dx,y,.244,.063,2.443,.124,'#474e4e')
   f.box(z,y+.496,.241,4.004,.067,.071,'#444c50')
   for k in (0,1,2,3):f.box(z+1.504,y+.766+k*.124,.231,.713,.056,.084,TRIM)
 f.box(-1.38,3.897,2.221,14.281,.293,4.554,'#564e47')
 f.box(-1.38,3.743,4.543,14.41,.111,.183,AL)
 f.box(-1.38,4.113,4.216,7.111,.696,.155,'#554f46')
 f.label('合一楼',-1.38,4.127,4.318,2.244,'#e2dac3')
 for d in (-5.1,2.36):
  f.box(d,1.94,3.881,.233,3.643,.248,'#837d73')
 # Side stairwell with tall divided windows.
 for end,z in [('north',-146),('south',-39)]:
  t=Face(g,-199.5,z,end)
  t.box(0,10.542,.095,35,13.859,.264,dark)
  t.box(0,1.814,-.671,29.003,3.356,1.602,dark)
  t.door(-8.541,4.935,d=.186,h=3.118,b=.256)
  for u in [-13.72,-10.44,-7.16,1.09,4.421,7.745]:
   t.box(u,9.91,.308,2.682,12.267,.108,'pane:#435160')
   t.box(u,9.91,.399,.057,12.329,.091,TRIM)
   for h in (5.293,7.954,10.115,12.147,15.303):t.box(u,h,.399,2.692,.072,.109,TRIM)
  for u in (-10.44,4.421):t.box(u,16.173,.464,10.442,.105,.684,'#b7b4a5')
  for y in (3.703,8.014,12.342):
   t.box(-3.072,y,.869,3.663,.267,1.658,'#b7aea0')
   t.handrail(-4.901,-1.247,y+.122,1.607)
 # The rear has no comparable recent street photograph. Keep its long
 # window groups; the front projections are not mirrored on the back.
 eastwall=Face(g,-182,-92.5,'east')
 for k in range(21):
  u=(k-10)*4.937
  for yy in [6.185,10.286,14.113]:
   eastwall.box(u,yy,.067,3.84,2.63,.15,'pane:#51636b')
   eastwall.box(u,yy,.182,.064,2.661,.094,TRIM)
   eastwall.box(u,yy+.51,.182,3.869,.065,.094,TRIM)
   eastwall.box(u,yy-1.341,.164,4.001,.117,.374,AL)
 for v in (-21.,21.):eastwall.box(v,3.65,1.431,6.626,.175,3.108,TRIM)
 g.begin('Heyi | stepped roof and central skylight')
 for z,Z in [(-146,-119.78),(-68.62,-39)]:
  roof_unit(g,-199.5,(z+Z)*.5,34.243,Z-z-.44,2.048,15.478,'#918674')
  g.border(-199.5,(z+Z)*.5,33.777,Z-z-.652,17.655,.28,'#bbb8aa')
  for j in np.arange(z+1.7,Z,.971):g.flat(-199.5,j,33.12,.038,17.653,'#ada89d')
 for x in [-215.91,-182.83]:g.box(x,16.575,-94.22,.23,2.121,51.667,'#a9a49a')
 for z,dep in [(-111.04,6.761),(-79.262,7.23)]:
  roof_unit(g,-204.664,z,21.78,dep,1.817,15.512)
  for x in [-210.274,-199.086]:g.box(x,17.474,z,9.028,.074,4.875,'#777b73')
 for zz in [-101.941,-86.027]:roof_unit(g,-199.27,zz,11.712,6.579,1.953,15.554)
 for x in [-216.214,-194.681,-189.514]:
  for k in range(5):
   z=-114.66+8.824*k;roof_unit(g,x+2.417,z,4.02,4.23,1.021,15.603)
   g.post(x+2.417,z,16.704,16.887,1.381,'#68695f',12)
 for k in range(6):
  x=-205.43+1.947*k
  g.beam([x,17.49,-98.43],[x,18.369,-94.56],1.951,.164,'pane:#9aaeb4')
  g.beam([x,18.369,-94.56],[x,17.47,-90.81],1.951,.167,'pane:#97aeb5')
  g.box(x-.946,16.532,-94.49,.09,2.121,7.644,TRIM)
 g.begin('Heyi | paved slope to the west plaza')
 g.poly(rect(-239.29,-148.17,-213.29,-37.16),.153,'tile:#afa89c',.336)
 g.poly(rect(-217.81,-149.284,-176.24,-145.728),.157,'tile:#aea99f',.317)
 g.poly(rect(-185.061,-147.131,-173.88,-36.416),.207,'tile:#b8b3ab',.352)
 g.poly(rect(-217.83,-39.03,-175.98,-36.217),.184,'tile:#b6b4aa',.369)
 # Recessed front steps and stainless rails reproduced from the 2025 BUAA event.
 for k in range(4):
  f.box(-1.49,.204+.066*k,6.824-.329*k,23.71,.1+.132*k,.332,'#c2bdb2')
 f.box(-1.49,.348,2.155,23.71,.697,6.423,'#b0a999')
 for off in [-13.14,-3.692,10.16]:
  for b in (.47,1.036):
   g.beam(f.point(off,.693+b,5.411),f.point(off,.204+b,6.983),.057,.058,'#abb6b5')
  for u in [5.419,6.109,6.933]:f.box(off,1.191-(u-5.419)*.332,u,.057,1.114,.064,'#909997')
 for z in np.arange(-143,-41,5.975):
  if -120<z<-66:continue
  g.flat(-236.461,z,.082,5.341,.173,'#e0dfcf')
  g.flat(-233.37,z+.011,6.181,.071,.181,'#e0ded0')
 s.protect(rect(-238.44,-147.68,-214,-37.31),'Heyi apron')
 return [dict(id='ST102',code='refine-heyi-door',title='入口与广场',target=[-219.51,5.023,-94.814],eye=[-234.9,2.914,-98.34],fov=58,url='https://news.buaa.edu.cn/info/1002/66110.htm',description='台阶与扶手正对广场，窗间板和楼梯外侧有成对的小窗。门扇和雨篷按外部照片近似。'),
  dict(id='ST102',code='refine-heyi',title='广场看西立面',target=[-217.79,7.51,-106.85],eye=[-238.07,3.03,-151.31],fov=54,url='https://news.buaa.edu.cn/info/1002/66110.htm',
   description='西侧广场上能看到两处凸出的楼梯体、入口台阶和上方的分格窗。侧立面参考旧照，近期装修和屋顶设备按可见轮廓估计。')]
