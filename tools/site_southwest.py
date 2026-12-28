"""Shahe southern workshops. Compare site-sw-height.json, school map and the
oblique in the 1–4 research buildings completion report. Heights are inferred."""
from sitekit import *
import site_east_portico as portico
IRON='#606e72';EDGE='#d7d6d0';BROWN='#9b877d';LIGHT='#d1d2cb';BLUE='#758889'
OBLIQUE='https://zwb.buaa.edu.cn/__local/D/25/45/AA78DCC2C4246B11CD5F402BCCC_15F0AF79_C2537.jpg'
def wall(g,bounds,h,wall,roof,lo=.13,edge=.27):
 x,z,X,Z=bounds
 g.box((x+X)/2,(h+lo)/2,(z+Z)/2,X-x,h-lo,Z-z,wall)
 g.tile(bounds,h+.021,roof)
 if edge:
  for u in [x+.081,X-.081]:
   g.box(u,h+.116,(z+Z)/2,.162,edge,.009+Z-z,wall)
   g.box(u,h+.13+edge*.5,(z+Z)/2,.232,.061,Z-z+.117,EDGE)
  for v in [z+.081,Z-.081]:
   g.box((x+X)/2,h+.116,v,X-x-.326,edge,.162,wall)
   g.box((x+X)/2,h+.13+edge*.5,v,X-x-.235,.061,.232,EDGE)
class Face:
 def __init__(self,g,x,z,side):
  self.g=g;self.x=x;self.z=z;self.axis=side in 'ns'
  self.s=1 if side in 'se'else -1
 def box(self,u,y,d,w,h,t,c):
  if self.axis:self.g.box(u,y,self.z+self.s*d,w,h,t,c)
  else:self.g.box(self.x+self.s*d,y,u,t,h,w,c)
 def line(self,x,X,y,width=.11,c=EDGE,d=.05):
  self.box((x+X)*.5,y,d,X-x,width,.061,c)
 def glass(self,x,X,y,Y,n,m=1,tint='#48616e',trim='#aeb7b5',depth=.071):
  W=X-x;H=Y-y
  self.box(x+W*.5,y+H*.5,depth,W,H,.08,tint)
  bw=.069 if H<6 else .094
  for j,k in enumerate(np.linspace(x,X,n+1)):
   self.box(k,y+H*.5,depth+.079,.092 if j in [0,n] else bw,H+.124,.105,trim)
  for k in np.linspace(y,Y,m+1):self.box(x+W*.5,k,depth+.091,W,bw,.101,trim)
 def truck(self,u,width=4.2,h=4.15,door='#878883'):
  self.box(u,h/2+.17,.105,width,h,.18,door)
  for j in np.arange(.35,h+.09,.234):self.line(u-width*.497,u+width*.497,j,.027,'#646969',.212)
  for s in (-1,1):self.box(u+s*(width*.5+.074),h/2+.117,.15,.139,h+.056,.336,'#73665d')
  self.box(u,h+.35,.56,width+.67,.197,1.198,'#bab4aa')
  for s in [-1,1]:self.box(u+width*.235*s,h*.675,.243,width*.307,.565,.061,'#465455')
  self.box(u,.215,.972,width+.744,.075,2.104,'#c6bfae')
 def panel(self,x,X,h,spacing=5.42):
  # Seen in the oblique as mostly solid walls with shallow horizontal reveals.
  for v,col,t in [(1.04,'#776e65',.201),(1.44,EDGE,.106),(h-2.58,'#d8ccc0',.148),(h-.37,EDGE,.136)]:
   self.line(x,X,v,t,col)
  for k in np.linspace(x+.4,X-.4,max(2,round((X-x)/spacing)+1)):
   self.box(k,h/2,.044,.03,h-.41,.051,'#827670')
  for k in [x+.455,X-.455]:self.box(k,h*.5,.092,.223,h-.163,.144,'#c7b4a1')
 def bays(self,x,X,h,rows,columns,style=0):
  wid=(X-x)/columns;rise=(h-.82)/rows
  for y in range(rows):
   mid=.29+rise*(y+.534)
   for j in range(columns):
    u=x+(j+.5)*wid
    C=('#526873','#596a72','#4a5f68','#536873')[(y+2*j)%4]
    w=wid*(.66 if style==0 else .817)
    self.glass(u-w/2,u+w/2,mid-rise*.25,mid+rise*.258,3,1,C,'#b8bfbb')
    self.box(u,mid-rise*.277,.169,w+.167,.113,.24,EDGE)
  self.line(x,X,h-.512,.195,'#dadacf')
def hatch(g,x,z,y,w,d):
 g.box(x,y+.225,z,w,.414,d,'#a4aaab')
 g.box(x,y+.48,z,w-.197,.175,d-.225,BLUE)
 for q in (-.5,.5):
  g.box(x+q*w,y+.471,z,.087,.235,d+.1,EDGE);g.box(x,y+.486,z+q*d,w,.228,.083,EDGE)
 g.box(x,y+.556,z,w-.1,.062,.064,'#bfc6c3')
def ac(g,x,z,y,w=1.87):
 g.box(x,y+.61,z,w,1.121,1.27,'#bdc4c4')
 for t in np.arange(.25,1.115,.118):g.box(x,y+t,z+.651,w*.94,.051,.065,'#777e7c')
 for u in [-.23,.23]:
  g.post(x+w*u,z,y+1.17,y+1.238,.34,'#566465',10)
  g.post(x+w*u,z,y+1.236,y+1.29,.138,'#919c9d',7)
def metal_roof(g,x,z,X,Z,y,c='#b0c4ce',drop=1.08):
 mid=(x+X)/2
 for a,u in ((x,-1),(X,1)):
  g.quad((a,y,z),(a,y,Z),(mid,y+drop,Z),(mid,y+drop,z),c)
  for v in np.linspace(z+.25,Z-.25,round((Z-z)/1.882)):
   g.beam((a,y+.034,v),(mid,y+drop+.034,v),.051,.077,'#778c95')
  g.box(a,y,(z+Z)/2,.136,.211,Z-z,'#71848e')
 for v in (z,Z):g.raw([(x,y,v),(mid,y+drop,v),(X,y,v)],[[0,1,2]],'#bcc8c9')
def build8(g):
 # The former training hall and both flat bars have different ceiling heights.
 g.begin('JK214 | north high wing')
 wall(g,[-282.4,334,-196.43,350.13],18.61,'#b6bbba','#929493',5.381)
 g.box(-243.059,2.731,342.065,78.681,5.303,16.13,'#b6bbba')
 wall(g,[-288.37,342.28,-282.42,352.04],15.94,'#c3c9c9','#979a98')
 f=Face(g,0,334,'n')
 # Oblique public photograph: a deep white top rail, two tall dark tiers
 # and a shaded, set-back lower storey. The latter is largely behind trees.
 for j in range(20):
  x=-282.021+3.552*j
  f.box(x,11.58,.494,.246,12.754,1.092,'#d5d9d5')
  for k in range(2):
   a=5.81+k*6.022
   f.glass(x+.145,x+3.406,a,a+5.677,3,2,'#415c65','#8c999a',.108)
   f.line(x+.14,x+3.423,a+2.727,.091,'#afb9b4',.34)
  f.box(x+1.749,11.72,.526,3.481,.271,.98,'#c6c9c5')
  if j<19:
   f.glass(x+.186,x+3.412,.676,4.745,3,2,'#374d59','#818f91',.05)
   f.box(x,2.725,.381,.256,5.369,.847,'#939897')
 f.line(-282.315,-210.823,5.377,.513,'#c4c8c4',.764)
 f.line(-282.315,-210.823,18.016,.842,'#d4d8d4',.584)
 f.line(-282.36,-196.47,17.84,.533)
 for zz in [334.56,349.52]:
  g.box(-239.5,18.81,zz,84.1,.079,.228,'#ced1cc')
 for x in np.linspace(-278.4,-198.3,14):g.box(x,18.65,342,.119,.055,14.59,'#787e7b')
 f=Face(g,-282.40,0,'w')
 f.glass(334.68,341.49,1.123,17.38,5,10,'#6b8690')
 for y in [4.8,9.2,13.59,17.89]:f.line(334,342.24,y,.404)
 f=Face(g,-288.37,0,'w')
 f.bays(342.59,348.01,15.77,4,2)
 f.glass(348.46,351.65,.642,15.53,2,6,'#475563','#74524a')
 portico.front(g,Face)
 f=Face(g,0,350.13,'s')
 for x,X in ((-249.76,-220.98),(-207.05,-196.73)):
  f.glass(x,X,5.379 if x>-210 else .92,17.67,int((X-x)/1.45),8)
  for j in range(4):f.line(x,X,j*4.26+4.355,.26,EDGE,.217)
 for x in (-276.314,-248.44):ac(g,x,344.18,18.658,2.29)
 g.begin('JK214 | skylit hall with southern service doors')
 wall(g,[-280.21,350.131,-249.95,390.18],12.27,'#aeb6ba','#deded1')
 for side,x in [('w',-280.21),('e',-249.95)]:
  f=Face(g,x,0,side)
  f.glass(350.68,389.07,1.069,11.485,23,5,'#647b83','#adbabb')
  for z in np.linspace(350.62,389.34,9):f.box(z,6.119,.34,.323,12.06,.699,EDGE)
  for y in [4.898,8.043,11.89]:f.line(350.14,390.1,y,.247,EDGE,.36)
 for x in [-272.53,-256.89]:
  for z in [361.5,367.5,373.5,379.5,385.5]:
   g.box(x,12.512,z,8.725,.42,1.386,'#b9b8a9')
   g.box(x,12.738,z,8.52,.138,1.221,'#868e8c')
   g.box(x,12.822,z,8.54,.066,.095,EDGE)
  for z in [369.58,375.58,387.58]:
   dx=x+(-2.51 if x<-265 else 2.54)
   g.post(dx,z,12.285,12.859,1.276,'#bfc1b8',14);g.post(dx,z,12.846,12.978,1.041,BLUE,14)
 # The low hall carries two rows of roof lights. The exact south openings
 # remain unobserved; use the hall's transverse bay pitch for the high lights.
 f=Face(g,0,390.18,'s')
 for x in np.linspace(-279.1,-251.16,6):f.box(x,6.273,.178,.351,11.934,.447,EDGE)
 for x in np.linspace(-276.3,-254.03,5):f.glass(x-2.344,x+2.344,7.927,10.551,3,2,'#5c7985','#b7c2c3')
 for y in (.813,5.473,11.772):f.line(-280.136,-249.98,y,.298,EDGE,.139)
 for x in (-270.801,-259.612):f.truck(x,4.413,4.671,'#76878a')
 for x in (-276.294,-254.014):f.glass(x-2.059,x+2.059,2.811,4.721,3,2,'#708995','#c5c9c3')
 g.begin('JK214 | east bar and bridge')
 wall(g,[-242.42,372.69,-175.26,389.28],18.93,'#c2c1bd','#898e8d')
 for u,face in [(372.69,'n'),(389.28,'s')]:
  f=Face(g,0,u,face)
  if face=='s':f.bays(-241.8,-175.97,18.75,4,11,1)
  else:
   f.bays(-241.8,-220.75,18.52,4,4)
 for side,x in [('w',-242.42),('e',-175.26)]:
  f=Face(g,x,0,side);f.bays(373.23,388.85,18.78,4,4)
 for x in [-231.1,-227.8,-216.3,-187.66,-183.77]:ac(g,x,378.41,18.988)
 for x in [-236.2,-179.8]:
  g.box(x,19.35,383.5,4.213,.861,3.067,'#acafad')
 wall(g,[-219.7,350.15,-208.01,372.67],16.29,'#aaada8','#a7a8a1')
 f=Face(g,-219.7,0,'w')
 f.glass(350.51,372.18,3.231,15.614,13,6,'#526b73','#c7cfcc')
 for y in (3.201,7.351,11.497,15.617):f.line(350.3,372.55,y,.27)
 g.box(-213.889,16.628,360.03,.277,.512,15.49,'#bebdb1')
 portico.link(g,Face)

def build9(g):
 g.begin('JK215 | split-height hall')
 # Two different eave heights are visible from the north-west. A narrow
 # monitor runs along the north edge of the southern span.
 wall(g,[-337.702,309.21,-317.072,354.96],10.86,'#98837a','#bfbbaf')
 f=Face(g,0,309.21,'n');f.panel(-337.702,-317.072,10.86)
 f=Face(g,-337.702,0,'w');f.panel(309.21,354.95,10.86)
 f=Face(g,-317.072,0,'e');f.panel(309.21,354.95,10.86);f.truck(319.59,4.25,4.12)
 for i in range(3):
  for x in (-330.76,-323.34):hatch(g,x,335.24+i*7.87,10.87,2.73,3.89)
 for x in (-335.8,-333.42,-328,-321.84,-318.79):g.box(x,10.934,332.23,.044,.051,44.99,'#9b998e')
 wall(g,[-379.14,361.65,-346.19,380.19],15.84,'#9c8577','#9d958b')
 for z,side in [(361.65,'n'),(380.19,'s')]:Face(g,0,z,side).panel(-379.14,-346.19,15.84)
 f=Face(g,-379.14,0,'w');f.panel(361.65,380.19,15.84);f.truck(370.46,4.96,4.059)
 for z in (365.55,375.516):
  for i in range(4):hatch(g,-374.92+i*9.61,z,15.828,2.9,3.66)
 for x in np.linspace(-376.93,-348.5,7):g.box(x,16.046,370.41,.606,.333,1.639,'#655d54')
 # The set-back service strips are lower than the central hall.
 wall(g,[-379.09,354.98,-346.18,361.64],15.77,'#9c8577','#85847d')
 Face(g,-379.09,0,'w').panel(354.98,361.64,15.77)
 wall(g,[-379.09,380.21,-346.18,389.07],8.34,'#c3bdb4','#bdb6ab')
 for z,h,side in [(354.98,15.77,'n'),(389.07,8.34,'s')]:
  f=Face(g,0,z,side);f.panel(-379.06,-346.19,h)
  if side=='s':
   for u in [-373.31,-367.74,-362.12,-356.44,-350.94]:f.glass(u-1.943,u+1.943,5.56,7.19,4)
 f=Face(g,-379.09,0,'w');f.panel(380.24,389.07,8.34);f.truck(384.629,3.144,3.52)
 for x in (-374,-370.42,-366.88,-354.7,-350.4):ac(g,x,385.46,8.386,2.18)
 # The rounded south-east corner follows the plan and the January roof edge.
 arc=[(-324.17+7.11*cos(a),382.061+7.11*sin(a))for a in np.linspace(0,pi/2,10)]
 corner=Polygon([(-346.172,354.98),(-317.06,354.98),*arc,(-346.172,389.171)])
 g.poly(corner,9.435,'#b6b1a6',9.39)
 outer=corner.buffer(-.001)
 g.poly(outer.difference(outer.buffer(-.193,join_style=2)),9.8,EDGE,.384)
 for a,b in zip(arc,arc[1:]):
  for y in (.65,1.36,7.533,9.279):g.beam((a[0],y,a[1]),(b[0],y,b[1]),.154,.108,EDGE)
  g.box(a[0],4.835,a[1],.091,8.88,.091,'#868580')
 f=Face(g,-317.06,0,'e');f.panel(355.04,382.03,9.39)
 f=Face(g,0,389.17,'s');f.panel(-346.13,-324.2,9.39)
 for xx in [-341.3,-332.14,-328.73]:ac(g,xx,359.514,9.47)
 for x in (-336.3,-330.6):g.box(x,9.792,371.758,.159,.657,32.479,'#928578')
 for i in range(8):
  g.box(-343.2,9.69+i*.005,361.26+i*2.28,1.447,.399,1.514,'#92948d')
  g.box(-343.2,9.903+i*.005,361.26+i*2.28,.996,.077,1.2,'#757a76')
 g.begin('JK215 | annexes')
 wall(g,[-362.94,310.12,-355.31,326.74],4.1,'#909599','#698da8')
 wall(g,[-351.46,316.23,-341.02,327.44],3.97,'#858e93','#768e9d')
 metal_roof(g,-362.98,309.98,-355.27,326.87,4.23,'#6e89a3',.579)
 metal_roof(g,-351.51,316.18,-340.99,327.52,4.16,'#778b96',.533)
 for x,z in [(-347.65,343.1),(-352.48,343.186),(-351.66,348.63)]:
  g.post(x,z,.29,5.92,1.207,'#cdcec7',14);g.post(x,z,5.917,6.21,1.064,'#e9e6dd',14)
  for y in (.377,3.67):g.post(x,z,y,y+.094,1.237,'#8c9591')
def build10(g):
 g.begin('JK216 | low plant roofs')
 # Narrow service wings vary in the oblique and orthophoto; no all-over storey grid.
 west=[(284.3,297.65,10.564),(297.66,319.7,8.327),(319.71,343.8,9.318),(343.81,361.55,7.405),(361.56,380.1,8.41)]
 for i,(z,Z,h)in enumerate(west):
  x=-429.88+.47*(i%2)
  wall(g,[x,z,-417.93,Z],h,'#978b80' if i%2==0 else '#a49688','#b6b6ad')
  f=Face(g,x,0,'w');f.panel(z,Z,h)
  if i in [0,3,4]:
   f.glass(z+1.17,min(z+6.15,Z-.8),h-3.24,h-1.36,4,1,'#516471','#7c837e')
  if i==2:f.truck(z+9.67,4.45,4.111)
  for xx in [-426.79,-420.78]:
   if i!=2:ac(g,xx,z+3.33,h+.033,2.016)
 f=Face(g,0,284.3,'n');f.panel(-429.88,-417.93,10.564)
 f.glass(-428.435,-419.03,1.86,4.52,4,2);f.glass(-426.29,-423.31,6.34,8.18,2)
 f.box(-423.3,4.899,.619,11.19,.341,1.295,EDGE)
 for x in [-428.38,-424.26,-420.4,-418.21]:g.box(x,2.421,283.09,.342,4.75,.321,'#d2d0c5')
 for k,(x,z,X,Z,h)in enumerate([(-417.9,284.29,-402.34,297.67,9.71),(-417.9,297.68,-401.16,319.69,10.15),(-417.9,319.71,-404.38,346.27,9.46),(-417.9,346.29,-399.43,356.04,10.34),(-417.9,356.08,-403.19,374.82,7.806),(-414.05,374.85,-405.59,385.05,7.871)]):
  wall(g,[x,z,X,Z],h,'#acaaa1','#a4b0b3',edge=0)
  metal_roof(g,x-.042,z-.035,X+.022,Z+.011,h+.06,'#b4c6cd' if k in (0,1,2) else '#9faeb3',min(1.23,(X-x)*.084))
  f=Face(g,X,0,'e')
  for zz in np.arange(z+.342,Z,.902):f.box(zz,h*.5,.042,.036,h-.42,.067,'#909d9e')
  f.line(z,Z,h-.38,.326,EDGE)
  if k==0:
   n=Face(g,0,z,'n')
   for y in (2.06,6.13):n.glass(x+1.5,X-1.53,y,y+1.65,7)
 for k,(x,z,X,Z,h)in enumerate([(-401.14,286.89,-396.24,295.17,5.455),(-403.96,321.65,-386.662,334.258,7.781),(-403.96,334.28,-392.14,345.81,8.06),(-398.994,345.836,-390.923,355.138,4.640),(-429.65,380.17,-415.51,385.174,5.97)]):
  wall(g,[x,z,X,Z],h,'#96897c','#a7aaa4')
  Face(g,X,0,'e').panel(z,Z,h)
  if k in [1,2]:
   ac(g,X-3.11,z+2.87,h+.06)
   metal_roof(g,x+.29,z+1.24,X-2.86,Z-.75,h+.161,'#83939d',.875)
   Face(g,0,z,'n').truck((X+x)/2,3.52,3.1)
 for u,v,t,w,h in [(-425.44,294.34,10.58,2.09,16.92),(-411.42,309.95,10.58,2.335,17.414),(-423.45,317.661,8.36,1.17,15.72),(-421.634,330.12,9.37,1.44,14.65),(-409.68,346.05,9.62,1.664,15.37),(-412.21,372.233,8.097,1.191,12.435)]:
  g.box(u,(t+h)/2,v,w,h-t,w*.786,'#b6b5ac')
  for s in (-1,1):g.box(u+s*(w/2-.05),(t+h)/2,v,.137,h-t+.243,w*.84,'#a0a6a2')
  g.box(u,h+.053,v,w+.276,.24,w*.888,'#d1d3ce')
  for y in np.arange(h-1.473,h-.15,.227):g.box(u,y,v-w*.408,w-.177,.078,.087,IRON)
 for x,z,h,U in [(-423.52,312,8.802,16.32),(-420.8,318,8.870,14.75),(-420.4,342,9.84,11.84),(-398.8,326.02,8.1,12.6)]:
  g.post(x,z,h-.61,U,.429,BLUE,12)
  for y in np.linspace(h,U,5):g.post(x,z,y,y+.1,.493,'#d3d4cb',12)
  g.post(x,z,U+.116,U+.128,.378,'#465254',12)
 for x,z,X,Z,y in [(-426,296,-419,308,11.32),(-424,315,-419,337,10.56),(-420,332,-419,347,10.7),(-432+36.2,324,-395.73,339,9.71)]:
  for j in (0,.491):g.pipe((x+j,y,z),(X+j,y,Z),.141,'#c0c5c4')
 g.box(-398.996,3.011,359.868,5.76,5.6,7.627,'#919c99')
 metal_roof(g,-402.05,355.911,-396.124,363.795,5.84,'#61839d',.643)

def build(s):
 if s.key!='shahe':return
 def old(m,t,l,h,c):
  # Restrict to complete triangles inside the three former projections.
  chosen=(l[:,0]>-433.4)&(h[:,0]<-383.11)&(l[:,2]>282.34)&(h[:,2]<390.72)
  chosen|=(l[:,0]>-381.3)&(h[:,0]<-314.77)&(l[:,2]>307.1)&(h[:,2]<391.43)
  chosen|=(l[:,0]>-291.71)&(h[:,0]<-172.67)&(l[:,2]>330.92)&(h[:,2]<395.65)
  return chosen&(l[:,1]>-.15)
 s.edit(set(range(53,64)),old,'southwest-labs')
 g=s.static
 build8(g);build9(g);build10(g)
 g.begin('SW labs | shared paths and apron')
 g.tile([-435.61,284.83,-312.78,391.69],.103,'#beb6a5')
 g.tile([-292.86,331.38,-171.26,392.93],.11,'#b8b4a8')
 for x,z,X,Z in [(-437.56,278.9,-433.16,399.66),(-383.76,301.76,-379.58,397.64),(-313.2,294.71,-303,399.8),(-308.4,391.78,-165.3,396.5),(-438.11,391.74,-312,398.11),(-381.18,293.61,-289.56,300.7),(-304.11,323.8,-247.1,330.41),(-172.81,322.57,-167.34,392.01)]:
  g.tile([x,z,X,Z],.152,'#777b78')
  for a,b,c,d in [(x,z,X,z),(X,z,X,Z),(X,Z,x,Z),(x,Z,x,z)]:
   g.beam((a,.155,b),(c,.155,d),.154,.133,'#c2bfb6')
 for x in np.arange(-373.93,-309.4,2.75):
  g.flat(x,305.25,.083,5.76,.12,'#ebebd7')
 g.flat(-342,308.1,65.88,.104,.126,'#eeebdc')
 for x in np.arange(-272.52,-230.65,2.67):g.flat(x,330.86,.089,4.99,.168,'#dcdcd3')
 for z in np.arange(287.78,389.4,4.32):g.flat(-308.12,z,.078,2.31,.168,'#d2b055')
 for z in [314.12,335.18,365.461,378.502]:
  for x in (-299.38,-314.164):
   g.post(x,.0+z,.07,5.394,.071,'#576365')
   g.box(x,5.41,z,.833,.147,.24,'#66706c')
 rectangles=[[-430.87,283.6,-395.91,385.82],[-406.21,319.8,-385.52,355.471],[-379.39,354.56,-316.62,389.58],[-338.14,308.71,-316.552,355.01],[-363.37,309.63,-340.77,327.85],[-289.21,333.58,-196.11,350.67],[-280.67,350.1,-249.144,390.72],[-242.73,372.08,-174.87,389.58],[-220.36,350.49,-207.49,372.87]]
 s.protect(sh.union_all([rect(*r) for r in rectangles]),'SW roofs',.34)
 portico.grounds(s)
 return [
 dict(id='JK214',title='连廊和实习厂房',target=[-235.56,7.2,362.2],eye=[-305.1,61.21,407.18],fov=51,description='北侧和东南侧是较高的横楼，西南厂房较低，屋面有两列采光带。两翼间有一段较窄的连接体。灰砖门廊朝向按旧照与院落关系推定。',url=OBLIQUE),
 dict(id='JK215',title='高低跨与天窗',target=[-348.39,7.63,348.31],eye=[-403.98,47.799,301.602],fov=52,description='北伸东翼有两列三排天窗。南侧大跨屋面高于东翼，八扇天窗分为两排，西侧实墙下有宽门。',url=OBLIQUE),
 dict(id='JK216',title='分段厂房与竖井',target=[-413.37,5.83,335.1],eye=[-487.41,43.6,300.928],fov=56,description='西边是深浅不同的平顶，浅青色轻屋面沿中部向南延伸，东侧附翼错落。竖井的高度和位置按斜照与屋顶影像估算。',url=OBLIQUE),
 dict(id='JK214',title='低跨的两列采光带',target=[-265.63,11.556,369.514],eye=[-281.444,43.37,396.234],fov=57,code='refine-sh-west-skylights',
      description='两列采光带各分五段，南端靠近檐口。第二、三、五对旁可以看到几处较深的圆形构件，种类和高度按轮廓示意。',
      url=read(ROOT/'evidence/site-sw-height.json')['sources']['aerial'],sourceTitle='沙河 · 西南实验楼屋面影像'),
 dict(id='JK214',title='北翼连续窗格',target=[-235,8.437,342.39],eye=[-207,21,287.447],fov=46,code='refine-sh-west-grid',
      description='北侧上部的白色竖框把深色玻璃分成窄格，上下两排由一道浅色横框相接。下方树冠遮挡的区域按相邻窗格近似。',
      url='https://news.buaa.edu.cn/__local/6/97/92/3803C597E33BA0508B3BD99B8C6_51E8CFB7_4C3B6.jpg',
      sourceTitle='北航新闻网 · 科研楼南侧斜俯照片'),*portico.views()]
