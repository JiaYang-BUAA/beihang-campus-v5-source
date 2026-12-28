"""Former training centre, Shahe No.8. East-facing placement inferred.
The 2018 and 2020 reproductions of the same frame count as a single view.
A campus panorama provides the wider view of the return and street trees.
"""
from sitekit import *
from site_dining import Face as Outside
from site_entrance_paths import bed,tile
PHOTO='https://m.thepaper.cn/newsDetail_forward_2522543'
WIDE='https://www.720yun.com/vr/b9ejzgwnvv6?s=15110358'
STONE='#c8cec8'
TRIM='#ccd1cf'
BRICK='#858681'
METAL='#7c898b'

def brick(f,u,v,d,w,h,t):
 # Local derivative-filtered bricks; opaque stone remains a real 3D surface.
 f.box(u,v,d,w,h,t,'greybrick:'+BRICK)

def front(g,S):
 # Looking west from the eastern lane, screen-left corresponds to +z.
 # The beam at the north-east corner is carried by a sequence of masonry
 # piers. Between them is shaded glass recessed from the upper brickwork.
 g.begin('JK214 | eastern portal, stair light, sheltered glass')
 f=Outside(g,-196.43,342.065,'east')
 for u in [-7.242,7.228]:
  f.box(u,11.904,.343,1.593,13.623,.742,STONE)
  f.box(u,12.116,.727,.061,12.834,.092,'#acb8b5')
  for y in (6.816,8.364,10.564,13.367,15.377,17.369):
   f.box(u,y,.749,1.581,.029,.027,'#a5adab')
 f.box(0,18.229,.347,16.27,1.371,.757,'#d1d7d5')
 f.box(0,17.344,.225,13.261,.457,.433,'#9fa8a6')
 f.box(-7.224,2.73,.378,1.509,5.372,.796,STONE)
 f.box(-7.221,2.715,.781,1.541,.059,.064,'#8e9b9e')
 brick(f,.051,11.299,.148,12.959,11.876,.298)
 # The archive shows a stair light left of the centre, and a vertical
 # row of short narrow windows at right.
 f.box(-5.285,12.09,.379,2.186,9.955,.116,'#374550')
 for j in range(9):
  for u in (-5.727,-4.768):
   f.box(u,7.681+j*1.087,.461,.864,1.012,.072,'pane:#556d7d'if j%3 else'pane:#4f616b')
  f.box(-5.261,7.166+j*1.087,.5,1.986,.046,.053,METAL)
 f.box(-5.256,12.163,.524,.059,9.767,.12,'#4c5e68')
 for y in np.linspace(7.306,16.127,7):
  f.box(5.891,y,.375,1.272,.614,.124,'#303e45')
  f.box(5.891,y-.091,.443,1.114,.351,.044,'pane:#546974')
  f.box(5.89,y-.317,.462,1.359,.103,.208,'#a1a9a5')
 # No historic department lettering on this present-day visitor model.
 for s in (-1,1):f.box(s*6.483,11.232,.382,.069,11.847,.252,'#687479')
 f.box(-.017,5.352,-3.437,15.008,.411,8.126,'#c2c0ad')
 for y in (.271,.41):
  f.box(0,y-.11,-2.252,16.47+(y<.4)*.77,.218,11.742+(y<.4)*.794,'#a1a49d')
 for u in (-5.216,-.06,5.105):
  for d in (-1.128,-4.971):
   f.box(u,5.111,d,.51,.052,.209,'#e7e0bb')
 for u in (-2.748,2.619):f.box(u,5.087,-3.408,.081,.095,7.648,'#9b9281')
 for x in (-196.497,-200.434,-204.12):
  q=Outside(g,x,335.159,'east')
  brick(q,0,2.838,-.018,1.147,4.989,1.184)
  q.box(.0,.539,.023,1.202,.318,1.315,'#757e7d')
 # The return has a red lining with a small clerestory just below the lintel.
 back=Outside(g,-203.71,342.56,'east')
 back.box(0,2.61,.094,14.935,4.998,.244,'#7c453d')
 back.box(-6.828,2.651,3.47,.462,4.962,6.887,'#8a514a')
 back.box(5.397,2.616,1.415,3.471,4.738,2.809,'#744438')
 back.door(-1.024,7.553,h=3.687,b=.411,d=.286,n=6,frame='#82776c',shade='pane:#314553')
 back.box(-1.124,4.391,.791,8.252,.235,1.274,'#967266')
 # North return on the right side of the historical photograph.
 q=S(g,0,334.,'n')
 for x0,x1 in [(-211.081,-206.672),(-206.412,-201.839),(-201.578,-197.291)]:
  q.glass(x0,x1,6.161,17.517,3,6,'#455b64','#abb5b5',.378)
  q.box(x0,11.867,.639,.292,12.273,1.067,TRIM)
 for y in (5.596,9.812,13.902,17.914):
  q.line(-211.246,-196.422,y,.312,'#d5d9cf',.747)
 q.box(-197.973,11.859,.577,2.889,12.419,.809,STONE)
 q.glass(-199.09,-197.72,6.141,6.763,2,1,'#405762',METAL,1.009)
 # Slim rust-coloured pergola across the north walkway.
 q.glass(-212.314,-204.554,.573,4.433,6,2,'#4c6772',METAL,.529)
 for x in np.arange(-208.743,-196.701,1.903):
  q.box(x,4.856,1.853,.129,.224,3.789,'#874d3d')
 for d in [1.177,2.383,3.63]:q.box(-202.891,4.919,d,12.076,.141,.108,'#7b493c')

def link(g,S):
 # The daylight windows and bays face north. Their east edge projects
 # across the rear of the view from the road. See portal_register.py.
 g.begin('JK214 | south wing north-facing grid and steps')
 f=Outside(g,-191.49,372.69,'north')
 f.box(-.296,9.464,.118,31.58,18.771,.337,'#c7ccc3')
 f.box(-5.44,1.551,.321,19.35,2.652,.421,'#6d7976')
 for j in range(5):
  u=-13.376+j*3.91
  f.box(u,1.434,.611,3.419,2.148,.175,'#3c484d')
  for t in [-.998,0,.998]:f.box(u+t,1.454,.744,.077,2.176,.118,'#6f7f7e')
  for k in range(3):
   y=5.722+4.746*k
   f.box(u,y,.295,3.812,4.554,.17,'#7e776d')
   f.box(u,y+.079,.413,2.951,3.172,.09,'pane:#4d6067')
   for t in (-.793,0,.793):f.box(u+t,y+.078,.471,.071,3.221,.078,METAL)
   for h in (-1.063,.883):f.box(u,y+h,.557,2.979,.086,.177,'#96a0a0')
   # Balcony rail and small metal reveals inside the bay.
   f.box(u,y-.562,1.197,3.652,.084,.083,'#525d63')
   for t in (-1.297,-.716,-.171,.298,.794,1.221):f.box(u+t,y-1.217,1.196,.034,1.274,.045,'#727672')
  for v in [-1.939,1.935]:
   if v>0 and j!=4:continue
   f.box(u+v,9.901,.734,.347,16.212,1.17,TRIM)
  for h in (3.361,8.044,12.794,17.562):
   f.box(u,h,.766,3.833,.297,1.274,'#c5cbc7')
 f.box(0,18.191,.742,32.283,1.016,1.122,STONE)
 f.box(-5.66,2.901,.744,19.55,.523,1.332,'#ced0cb')
 for j in range(5):
  u=5.446+2.197*j
  for y in (10.271,15.192):
   f.box(u,y,.352,.952,2.701,.239,'#77878d')
   f.box(u,y,.481,.825,2.473,.055,'pane:#425561')
   f.box(u,y+.61,.53,.865,.082,.081,'#283d4a')
 for u in [5.481,9.204,12.664]:
  f.box(u,5.744,.468,3.103,3.789,.434,'#42555e')
  for t in [-.749,.034,.785]:f.box(u+t,5.798,.715,.094,3.768,.144,'#617179')
 # Stair from the ground windows to the lower glazed bay.
 for k in range(17):
  h=3.247-.1769*k
  f.box(5.95,(h+.139)*.5,2.204+k*.365,5.131,h-.139,.381,'#b7b8b4')
  f.box(5.95,h-.024,2.387+k*.365,5.157,.059,.054,'#7f8c8b')
 f.box(8.911,1.702,.961,11.181,3.061,2.151,'#b7b8b3')
 for u in (3.468,8.446):
  for k in range(0,17,2):f.box(u,3.711-.1769*k,2.226+k*.365,.061,.998,.062,'#728085')
  for h in (3.762,4.242):
   g.beam(f.point(u,h,2.184),f.point(u,h-2.831,8.024),.056,.063,'#67787f')
 # The narrow connector facing east is almost fully glazed.
 link=S(g,-208.01,0,'e')
 link.glass(350.41,372.383,.493,15.976,15,6,'#476673','#94a3a1',.232)
 for z in np.linspace(350.511,372.41,8):
  link.box(z,8.286,.574,.267,15.851,.964,TRIM)
 for y in (3.383,7.487,11.623,15.792):
  link.line(350.39,372.32,y,.201,TRIM,.725)
 l=Outside(g,-208.01,362.67,'east')
 l.door(0,7.732,b=.335,h=2.898,d=1.025,n=6,frame='#91a1a5')
 l.box(0,.251,1.164,8.304,.116,2.507,'#b6b9b7')
 for y in (3.438,7.813):
  l.box(.076,y,1.673,12.126,.252,3.115,'#743e34')
  for t in range(9):l.box(-5.493+1.427*t,y+.173,1.635,.103,.148,3.441,'#96574c')
 # Recessed double-height bay visible through trees beside the brick return.
 q=Outside(g,-201.631,350.136,'south')
 for i in range(7):
  q.box((i-3)*1.64,10.422,.485,.212,14.062,.644,STONE)
 q.box(.013,6.991,.764,10.232,.293,.872,'#894d43')
 q.box(.043,3.614,1.182,11.068,.214,2.033,'#8b4b3b')
 for y in (8.941,13.531,17.212):q.box(-.23,y,.488,10.791,.14,.644,'#c7cec7')
 q.door(0,6.761,h=3.028,b=.291,d=.643,n=6)


def grounds(s):
 g=s.static;g.begin('JK214 | east approach and road')
 tile(g,(-207.783,350.427,-173.01,372.586),.21,'#babab4',3.186,2.649)
 tile(g,(-196.427,333.801,-172.64,350.442),.185,'#c4c1b5',3.346,2.606)
 g.poly(rect(-196.105,328.452,-172.478,333.808),.166,'walk:#b0b1a7',.318)
 g.poly(rect(-174.61,326.782,-172.536,391.608),.192,'tile:#bab7ad',.273)
 for v in (332.138,337.52,349.08,359.32,362.779,370.368):
  g.flat(-183.14,v,16.65,.142,.223,'#9c9b92')
 for i,(z,Z) in enumerate([(329.86,335.874),(352.64,356.238),(366.818,372.039)]):
  bed(s,(-189.326,z,-186.208,Z))
  bed(s,(-181.241,z,-178.038,Z))
  for x in (-187.68,-179.685):
   if i==2:s.place('Way tree',x,.21,z+.764,x*.172+z,.837+.06*cos(z+x))
 for z in (337.78,349.189,355.107,366.616):
  g.post(-175.682,z,.18,.827,.123,'#988f83',9)
  g.post(-175.682,z,.612,.704,.13,'#c4c3b2',9)
 for x in [-182.66,-179.817]:
  g.flat(x,343.18,.133,11.05,.208,'#959b9a')
 for z in (325.163,369.714):s.place('Street standard',-180.762,.173,z,pi,.936)
 s.protect(rect(-208.028,331.767,-170.331,373.28),'east portico')
 s.protect(rect(-278.014,389.63,-256.788,404.75),'southern low hall')

def views():
 return [
 dict(id='JK214',title='东院望向灰砖门廊',target=[-195.7,8.218,345.41],
      eye=[-172.09,2.012,328.142],fov=52,code='refine-sh-east-portal',
      description='由东院看北翼，门廊上部的灰砖墙左边是竖向楼梯窗，右边是一列短窗。照片左后方有一排白框格窗。门廊朝向按这几处相对位置推定。',
      url=PHOTO,sourceTitle='北航 · 沙河校园历史图集'),
 dict(id='JK214',title='从路边看 8 号楼',target=[-201.903,6.748,349.026],
      eye=[-164.431,2.81,345.626],fov=55,code='refine-sh-east-yard',
      description='从路边望过去，右侧是挑出的楼体与深色门厅，左侧台阶抬高到南翼窗带旁。树位和台阶按实景近似。',
      url=WIDE,sourceTitle='北航 · 实验楼全景'),
 dict(id='JK214',title='南翼格窗和台阶',target=[-195.139,7.058,371.236],eye=[-181.631,2.128,340.858],fov=51,code='refine-sh-east-stairs',
      description='白色框架分隔深色窗组，下方有一排低窗。右侧有窄窗和台阶，转角处接玻璃连体。格窗归属按照片和楼间遮挡关系推定。',
      url=PHOTO,sourceTitle='北航 · 沙河实验楼图集')]
