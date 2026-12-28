"""Student north precinct. The 2026 campus plan locates the express station
and property office. An August closure sketch identifies the east garage edge.
The underground route and the garage interior are not part of the survey."""
from sitekit import *
from site_courts import excavate
from site_dining import Face
EAST='https://news.buaa.edu.cn/info/1010/69594.htm'
TRIAL='https://news.buaa.edu.cn/info/1010/50143.htm'
def entrance(s):
 g=s.static;g.begin('North garage | mouth, retaining walls and canopy')
 # East approach from campus east road. Show only one exposed, sloping
 # section, stopping behind the ribbed cover well before an internal junction.
 z=-479.632;half=3.682;low=-3.192;top=.161
 hole=rect(16.733,z-half,56.89,z+half)
 excavate(s,hole,'north garage visible ramp')
 def grade(x):
  u=max(0,min(1,(x-18.117)/37.888))
  return low+(top-low)*u
 for a,b in [(16.731,18.117),(18.117,56.005),(56.005,62.31)]:
  ha=grade(a);hb=grade(b)
  def ribbon(k,w,y,col):
   g.quad([a,ha+y,z+k-w/2],[a,ha+y,z+k+w/2],
          [b,hb+y,z+k+w/2],[b,hb+y,z+k-w/2],col)
  ribbon(0,2*half+.08,0,'road:#666b69')
  ribbon(0,.103,.014,'#e2bf57')
  for sign in [-1,1]:
   ribbon(sign*3.132,.089,.013,'#eee5d1')
   ribbon(sign*3.486,.461,.162,'#b4b4a9')
   zz=z+sign*3.269
   g.quad([a,ha-.024,zz],[b,hb-.024,zz],[b,hb+.162,zz],[a,ha+.162,zz],'#8e918f')
 for i in range(52):
  x=20.315+i*.637
  g.quad((x,grade(x)+.005,z-3.016),(x,grade(x)+.005,z+3.016),
         (x+.089,grade(x+.089)+.005,z+3.016),(x+.089,grade(x+.089)+.005,z-3.016),'#787d79')
 g.box(16.764,-1.548,z,.21,3.704,7.427,'#414c50')
 g.box(16.98,-1.665,z,.296,2.959,6.55,'#2e3a40')
 g.box(17.23,-.007,z,.86,.399,7.73,'#9da4a0')
 for sign in (-1,1):
  zz=z+sign*(half+.098)
  g.box(36.92,-1.48,zz,40.513,3.994,.311,'lining:#acaea8')
  g.box(36.96,.545,zz,40.663,.136,.467,'#bcbcb4')
  for x in np.arange(17.391,55.95,2.322):
   g.box(x,.878,zz,.059,.795,.059,'#687577')
  for y in [.965,1.281]:g.box(36.33,y,zz,38.13,.048,.063,'#787f7c')
 # The long translucent band follows the dark roof strip north of the
 # property office. No vehicle instructions or live restrictions are implied.
 for j in range(13):
  x=17.034+2.454*j
  h=2.063+.036*(x-17.)
  for sign in [-1,1]:
   zz=z+3.661*sign
   g.post(x,zz,.25,h,.052,'#75828a',6)
   g.beam((x,h,zz),(x,h+.311,z),.082,.109,'#81919a')
   if j<12:
    g.beam((x,h,zz),(x+2.454,h+.089,zz),.107,.141,'#9fabad')
    g.quad((x,h+.059,zz),(x+2.454,h+.147,zz),(x+2.454,h+.452,z),(x,h+.363,z),'cover:#7f969c')
 g.box(46.602,3.082,z,.162,.332,7.695,'#707d83')
 g.box(51.466,1.211,z+4.021,.152,2.387,.136,'#626c6e')
 g.box(51.473,2.212,z+4.021,.164,.948,.912,'#225078')
 g.label('P',(51.567,2.219,z+4.025),.431,'#f4f1db','east')
 g.box(56.68,.116,z,.221,.112,7.366,'#565d60')
 for k in np.arange(-3.437,3.475,.143):g.flat(56.711,z+k,.157,.051,.178,'#8c9290')
 g.poly(rect(56.887,z-4.07,68.795,z+4.09),.149,'road:#767b79',.314)
 for k in np.arange(-3.24,3.71,1.14):
  if abs(k)<.29:continue
  g.post(59.81,z+k,.135,.21,.056,'#abadad',5)
 s.rooms.append([16.733,z-half,56.89,z+half,low])
 s.protect(rect(15.17,-485.24,68.54,-474.685),'garage approach')
def kiosk(s):
 g=s.static;g.begin('North residences | express kiosks and paved service lane')
 # Approximate canopy limits from the two pale strips at the north margin,
 # just west of the north gate. Only the station's area is labelled by BUAA.
 g.poly(rect(-21.224,-527.627,66.21,-516.384),.126,'walk:#b9b8aa',.293)
 g.poly(rect(-21.223,-516.392,66.214,-492.91),.147,'tile:#b9b9af',.307)
 for i,(z,side) in enumerate([(-521.17,1),(-506.55,-1)]):
  cx=28.08 if i==0 else 26.451;w=43.49 if i==0 else 40.527
  g.box(cx,1.618,z,w,2.955,3.528,'lining:#adc0c0')
  g.box(cx,3.169,z,w+.238,.271,4.179,'#cccfcb')
  g.box(cx,3.197,z+side*2.737,w+.18,.105,1.431,'cover:#a5b9ba')
  g.box(cx,3.132,z+side*3.398,w+.244,.172,.106,'#8b9998')
  for x in np.arange(cx-w/2+.531,cx+w*.5-.024,1.61):g.box(x,3.322,z,.047,.055,4.087,'#afb4b1')
  f=Face(g,cx,z+1.774*side,'south' if side==1 else 'north')
  for k in range(11):
   u=(k-5)*w/11
   if k in (2,5,8):
    f.door(u,2.995,h=2.398,b=.188,d=.107,n=3)
    continue
   f.box(u,1.39,.119,w/11-.173,2.292,.249,'#728583')
   for v in (-1.264,-.424,.424,1.264):
    f.box(u+v,1.411,.282,.784,2.068,.141,'#bdc7bd' if k%4 else '#7896a0')
   for r in (.652,1.017,1.383,1.762,2.094):
    f.box(u,r,.359,3.377,.027,.039,'#7b8b89')
  for u in np.linspace(-w/2+.191,w/2-.191,12):f.box(u,1.644,.807,.082,2.893,.069,'#8b9492')
  f.box(0,2.827,.311,w,.466,.235,'#537682')
  if i==0:f.label('智能快递服务站',0,2.814,.465,3.395,'#edf0eb')
 # Paved lane and detached walk to the east entrance. Preserve the older
 # property office envelope, adding roof trim and mullions to its outer face.
 g.poly(rect(-22.71,-492.907,68.513,-486.11),.156,'road:#72787a',.374)
 g.poly(rect(-23.84,-496.23,-15.243,-408.413),.19,'road:#717879',.328)
 g.poly(rect(-17.518,-457.996,67.93,-454.19),.174,'tile:#b5b8aa',.334)
 g.poly(rect(-10.854,-476.775,0.106,-457.986),.124,'walk:#b6baaf',.312)
 g.poly(rect(47.027,-474.928,63.81,-457.994),.151,'tile:#b0afa5',.348)
 for z in [-478.471,-490.172,-457.217]:
  for x in np.arange(59.748,67.493,1.09):g.flat(x,z,.494,2.408,.222,'#dddfd2')
 for x in np.arange(-11.7,64.4,4.528):g.flat(x,-489.496,2.014,.087,.165,'#e6dfcd')
 for z in np.arange(-488.73,-408.79,4.221):g.flat(-19.629,z,.089,2.317,.203,'#e4dec9')
 # Screen strips on both ends of the property office. Match existing gray
 # glass height, adding a light stone base and perimeter fascia.
 for x,sense in [(-.08,-1),(47.081,1)]:
  f=Face(g,x,-467.5,'east'if sense>0 else 'west')
  f.box(0,.344,.118,15.16,.534,.268,'#8a9191')
  f.box(0,6.972,.043,15.27,.249,.47,'#a6ada9')
  for u in (-5.16,-2.91,-.52,1.74,4.23,6.22):
   f.box(u,3.667,.097,.071,6.537,.109,'#bac3bd')
  f.door(-1.917,3.054,h=2.774,b=.169,d=.394,n=3)
 for x in np.arange(1.62,46.61,2.011):
  g.box(x,3.648,-459.827,.072,6.432,.107,'#a8b5b4')
 for h in (.69,3.582,6.98):g.box(23.5,h,-459.821,47.128,.096,.156,'#b2b6b0')
 for i in range(3):
  g.box(10.944+i*12.452,7.526,-467.697,8.843,.256,6.218,'#adb2ab')
  for j in np.arange(-3.84,4.3,1.461):
   g.box(10.944+i*12.452+j,7.687,-467.697,.057,.071,6.202,'#c3c6be')
 for x in np.arange(-10.371,64.23,7.592):
  if 4<x<53:continue
  s.place('Way tree',x,.135,-498.81,x,.757+.162*cos(x))
 for x in [-8.44,5.04,30.06,54.26]:s.place('Street standard',x,.154,-493.617,pi*.5,.924)
 s.protect(rect(-23.84,-495.97,-14.81,-408.141),'North garage west lane')
 s.protect(rect(-22.717,-493.524,68.897,-485.81),'express lane')
 s.protect(rect(3.31,-525.117,52.865,-501.117),'station')
def build(s):
 if s.key!='xueyuan':return []
 entrance(s);kiosk(s)
 return []
def catalog(key,add,ref,pose,mapref):
 if key!='xueyuan':return
 ref('GARAGE.26','北航 · 北区地库东出入口及周边道路施工示意',EAST,'红线图给出东出入口与快递站、物业用房和校园东路的位置关系。旧围挡不作为当前状态。','2026-08')
 ref('GARAGE.19','北航 · 北区地下车库进出路线图',TRIAL,'核对东出入口方位与所在校区。','2019-10')
 add('XY-GARAGE-E','北区地下车库东出入口',[16.64,-483.43,57.09,-475.883],[41.313,1.017,-479.632],[65.308,18.97,-494.943],52,
     '学生16公寓以北、校园东路西侧，邻近物业用房和智能快递服务站。','半透明顶盖下是带路缘的坡道。只表现从地面能看到的这一段。',
     ['GARAGE.26','GARAGE.19',mapref,'XY.S'],['北区地库','新北地库','北区车库东口','北区停车场','新北地下车库'],
     [pose('坡道和顶盖',[38.2,1.32,-479.609],[65.88,2.476,-477.474],49,1.18,'refine-xy-ramp')],kind='parking',top=3.683,
     limits='校图可定位到入口一带。顶盖、开口宽度和坡度按航片及模型地形推定，不表示实际车行路线、限高或开放状态。')
 add('XY-PARCEL-N','北区智能快递服务站',[6.196,-523.14,50.11,-504.34],[27.711,.912,-512.127],[58.23,29.38,-490.931],53,
     '北门西侧，北区地库东出入口以北。','校图标有智能快递服务站。两道平行顶盖和中间的硬化场地依照航片表现。',
     [mapref,'GARAGE.26','XY.S'],['北区快递','快递站','快递服务站','北区快递点','北门快递','快递柜','新北快递'],
     [pose('快递站位置',[27,2.34,-514.98],[51.243,3.556,-512.793],52,1.26,'refine-xy-parcel')],kind='service',top=3.581,
     limits='站点按校图定位。服务窗口、柜列与门头为示意，请以现场标牌为准。')
