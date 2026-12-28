"""Xueyuan No. 9, rebuilt from the 2024 completion and 2025 occupancy photos,
and the entrance of Siyuan. No bridge to the dining hall after the retrofit."""
from sitekit import *
from site_dining import Face
from site_southwest import wall,Face as Plane
from site_entrance_paths import tile,bed
PAGE='https://zwb.buaa.edu.cn/info/1488/4972.htm'
DAY='https://news.buaa.edu.cn/info/1002/64668.htm'
EVENT='https://ltx.buaa.edu.cn/info/1027/11615.htm'
COOL='#c7cdd0';WARM='#d1d5d4';BLUE='pane:#436173';BLUE2='pane:#374d60'
SOFFIT='#9da5a5';TRIM='#95a2a7';MULLION='#a2abad'
def opening(f,c,y,w=1.373,h=1.471,d=.058,shade=BLUE,n=2):
 f.box(c,y,d,w+.103,h+.096,.065,'#7f8c94')
 f.box(c,y,d+.038,w-.049,h-.032,.069,shade)
 for t in np.linspace(-.5,.5,n+1):
  f.box(c+t*w,y,d+.108,.054,h+.018,.109,'#b0babe')
 f.box(c,y+h*.253,d+.123,w,.056,.114,MULLION)
 f.box(c,y-h*.509,d+.14,w+.14,.075,.239,'#adb6b7')
def sheets(f,c,w,lo,hi,d=.027,du=1.497,dh=1.562):
 # Small but physical relief around the larger aluminium sheets. This grid
 # is coarser than the brick finish and remains continuous on the corners.
 for u in np.linspace(c-.5*w+.063,c+.5*w-.063,round(w/du)+1):
  f.box(u,(lo+hi)/2,d,.028,hi-lo,.029,'#99a5aa')
 for y in np.arange(lo+.064,hi-.041,dh):
  f.box(c,y,d-.005,w-.06,.029,.027,'#a2adb3')
def louver(f,c,b,t,w=.972,d=.133):
 f.box(c,(t+b)*.5,d,w,t-b,.226,'#535e63')
 for s in (-1,1):f.box(c+s*w*.5,(t+b)*.5,d+.133,.091,t-b+.169,.291,'#b8bcc0')
 for k,y in enumerate(np.arange(b+.132,t,.21)):
  f.box(c,y,d+.211,w-.068,.075,.127,'#8c9393' if k%8 else'#b5babe')
 for y in np.arange(b+.145,t,3.068):f.box(c,y,d+.298,w+.069,.095,.13,'#b7bcbe')
def high_light(f,c,y,w,h,d,n,shade=BLUE):
 f.box(c,y,d,w,h,.081,shade)
 for u in np.linspace(c-w/2,c+w/2,n+1):f.box(u,y,d+.061,.06,h+.047,.12,'#93a5af')
 f.box(c,y+.239*h,d+.091,w,.072,.112,'#94a3a4')
def ninth_west(g):
 # In the night photo taken from the street, the heights step down
 # between the stair towers. The narrower opening at left has a short hood.
 g.begin('PT106 | west stair strip, outer and inner wings')
 f=Face(g,87.1,0,'west')
 for a,b,h in [(-48.5,-40.43,24.298),(-40.43,-23.073,21.879),(-23.073,-7.7,27.61)]:
  sheets(f,(a+b)/2,b-a,0.071,h,du=1.369,dh=1.534)
 f.box(-43.72,11.35,.12,4.007,19.892,.359,'#7d898b')
 for k in range(6):
  high_light(f,-43.71,4.679+3.069*k,3.028,2.997,.349,2,BLUE2 if k%2 else 'pane:#36566a')
 f.box(-43.633,1.682,.362,5.672,3.288,.754,'#829092')
 f.door(-43.647,3.114,h=2.736,b=.302,d=.809,n=4)
 f.box(-43.682,3.125,1.01,4.574,.176,2.377,'#708388')
 for z in (-45.586,-41.775):
  g.beam((85.327,3.203,z),(86.739,4.685,z),.048,.079,'#6c787e')
 for z in (-37.233,-34.12,-31.007,-27.893,-24.781):
  for j in range(6):opening(f,z,2.261+3.096*j,1.333,1.445)
 for z in (-35.656,-29.451,-23.456):louver(f,z,.383,18.812,.824)
 for z in (-21.037,-17.624,-14.616,-10.651):
  for j in range(8):opening(f,z,2.255+3.097*j,1.263,1.344,.089)
 f.box(-15.613,12.745,.066,4.493,24.968,.16,'#b8c0c4')
 for j in range(8):
  y=2.236+3.092*j
  high_light(f,-14.671,y,1.127,2.976,.361,2,BLUE2 if j%2 else BLUE)
 f.box(-11.816,25.343,.476,8.54,4.657,.819,'#c4cbcf')
 sheets(f,-11.816,8.494,23.032,27.576,.915,1.479,1.468)
 f.box(-41.461,22.726,.449,7.133,3.169,.784,'#bec8cc')
 sheets(f,-41.461,7.041,21.171,24.238,.856)
def ninth_south(g):
 g.begin('PT106 | south lobby, grilles and recessed glazing')
 f=Face(g,0,-7.7,'south')
 sheets(f,111.3,48.351,.199,25.333,du=1.438,dh=1.553)
 for x in [90.724,93.723,96.721,99.72,102.72,105.71,108.71,111.71,114.71,117.71,120.71,123.71,126.71,129.71]:
  for j in range(7):
   opening(f,x,5.536+j*3.104,1.395,1.564,.067,BLUE if (j+int(x))%4 else BLUE2)
  if x<104:opening(f,x,2.222,1.414,1.68)
 for i,x in enumerate([94.988,100.997,106.996,112.974,118.995,124.99,130.995]):
  t=24.88 if i in (2,3,4) else 21.738 if i in (5,6) else 24.773
  louver(f,x,.337 if i<2 else 4.133,t,1.07,.213)
 f.box(127.203,23.558,.544,16.49,3.916,.462,'#cbd0d2')
 sheets(f,127.203,16.31,21.624,25.487,.791,1.53,1.759)
 for x in (120.71,123.71,126.71,129.71):opening(f,x,24.102,1.413,1.537,.836)
 f.box(134.41,10.802,.498,2.184,21.588,.96,'#c9ced2')
 sheets(f,134.41,2.133,.153,21.556,1.007,1.16,1.615)
 # Higher centre, with one long dark window bank shifted to the east.
 f.box(112.46,26.84,.251,17.952,3.084,.534,'#ccd3d5')
 sheets(f,112.46,17.81,25.325,28.382,.548)
 high_light(f,116.676,26.74,8.956,1.702,.615,6,'pane:#3e5d6d')
 f.box(116.683,27.668,.834,9.062,.101,.588,'#839299')
 for a,b in [(103.98,117.04),(127.78,133.29)]:
  f.box((a+b)/2,2.104,.691,b-a,3.914,1.192,'#afb9ba')
  high_light(f,(a+b)/2,1.923,b-a-.165,2.825,1.353,round((b-a)/1.328),'pane:#3a5460')
  f.box((a+b)/2,1.475,1.469,b-a,.048,.082,'#a5b1b6')
  f.box((a+b)/2,3.771,1.462,b-a,.93,.28,COOL)
  for x in np.arange(a+.451,b-.02,1.19):f.box(x,3.805,1.61,.029,.869,.051,'#9fa7a6')
 for x in (104.1,111.174,117.059,132.92):f.box(x,1.884,1.43,.27,3.462,.347,'#a5adaf')
 # Portal projecting farther than the two low glazed bays and to one side
 # of the high centre. Do not add a second bridge to the east canteen.
 f.box(122.202,2.163,.311,10.316,4.111,.594,'#414a50')
 f.door(121.535,5.672,b=.562,d=.688,h=3.481,n=6,shade='pane:#334755')
 f.box(122.599,4.589,2.281,11.571,1.085,4.531,'#909b9c')
 f.box(122.591,4.618,4.573,11.643,.954,.162,'#a6adaf')
 for x in np.linspace(117.004,128.087,8):f.box(x,4.606,4.667,.028,.962,.022,'#7d888f')
 f.box(126.162,2.32,2.352,3.023,4.484,4.381,'#8c9697')
 sheets(f,126.168,3.024,.2,4.517,4.568,1.58,1.312)
 for h in (1.169,2.678,3.856):g.box(124.623,h,-5.451,.064,.041,4.437,'#717b84')
 for x in (118.1,120.86,123.12):
  for d in (1.29,3.393):f.box(x,4.026,d,.231,.029,.163,'#e6d7b1')
 f.box(120.905,.356,2.531,7.354,.425,4.376,'#acaea5')
 for i in range(3):
  y=.568-.128*i
  f.box(120.905,(y+.1)*.5,4.853+.379*i,7.56+i*.129,y-.10,.414,'#a3a59e')
  f.box(120.905,y,4.872+.379*i,7.595+i*.128,.038,.376,'#b7bbb6')
 # Side ramp and safety rails continue from the stone pier to the forecourt.
 for i in range(7):
  x=127.647+i*.819;y=.577-.055*i
  g.box(x,y*.5,-5.46,.869,y,2.636,'#b7b7b0')
  for z in (-4.127,-6.806):g.post(x,z,y-.016,y+.935,.029,'#9da8a9',6)
 for z in (-4.127,-6.806):
  for y in (.586,.985):g.beam((127.631,y+.548,z),(132.738,y+.224,z),.063,.052,'#848b8b')


def ninth_east(g):
 g.begin('PT106 | east end profile and side returns')
 f=Face(g,135.5,0,'east')
 sheets(f,14.353,13.218,.116,25.56,d=.014,du=1.493,dh=1.409)
 f.box(9.591,14.147,.646,3.354,22.279,1.219,COOL)
 f.box(12.34,12.824,.177,2.335,24.715,.426,'#99a7af')
 f.box(20.435,13.151,.165,.889,24.362,.298,'#9aa3a5')
 for i in range(8):
  y=2.271+3.092*i
  opening(f,12.344,y,2.185,1.571,.454,BLUE2,3)
  if i>0:
   opening(f,9.442,y,2.554,1.484,1.278,BLUE2,3)
   opening(f,20.223,y,.791,1.449,.407,'pane:#485762',1)
 q=Plane(g,0,-21.,'n')
 for k in range(7):
  y=3.024+k*3.292
  for u in (111.156,114.573,117.871,121.253,124.558,127.818,131.174,134.31):
   q.glass(u-.78,u+.78,y-.796,y+.796,2,1,'#455d69',TRIM)
 for r in (112.868,119.401,125.901,132.621):q.box(r,12.53,.171,.576,23.317,.371,'#7d9098')
 q=Plane(g,0,-34.3,'s')
 for k in range(6):
  y=2.327+k*3.166
  for x in np.arange(112.348,135.224,3.244):q.glass(x-.84,x+.84,y-.845,y+.845,2,1,'#4b6674',TRIM)
 f=Face(g,109.,0,'east')
 high_light(f,27.563,10.194,6.21,19.385,.188,4,'#4b6870')
 for y in np.arange(3.528,20.334,3.17):f.box(27.563,y,.327,6.549,.304,.244,COOL)
 for y in np.arange(1.91,20.583,3.31):opening(f,32,y,1.433,2.113,.133)
 f.door(27.504,4.641,h=3.107,b=.367,d=.452)
 f.box(27.556,3.644,1.151,5.792,.236,2.436,'#9da7a6')
 f.box(27.523,.239,1.139,6.021,.235,2.49,'#b3b7ae')
 f=Face(g,136.003,0,'east')
 sheets(f,41.421,14.132,.129,21.908,.021)
 for u in (36.124,40.555,44.823):
  for k in range(6):opening(f,u,2.351+3.071*k,1.566,1.819,.069)
 for u in (38.06,42.679):louver(f,u,.778,19.516,.754,.074)
 f=Face(g,0,-48.5,'north')
 sheets(f,-111.54,48.873,.109,21.986,.028)
 for k in range(14):
  for v in range(6):opening(f,-89.677-3.292*k,2.32+3.099*v,1.473,1.546)
 for u in (-128.491,-118.567,-108.762,-98.843):louver(f,u,.772,19.621,.957)
def nine(s):
 def patch(m,t,l,h,c):
  M=(l[:,0]>84.052)&(h[:,0]<141.801)&(l[:,2]>-51.61)&(h[:,2]<.411)
  if m==8:return (l[:,0]>118.10)&(h[:,0]<140.51)&(l[:,2]>-31.1)&(h[:,2]<15.073)&(h[:,1]<.683)
  if m in [0,2,25,27,28,31,32,33,59]:return M
  return np.zeros(len(l),bool)
 s.edit({0,2,8,25,27,28,31,32,33,59},patch,'No. 9 | retired east-facing pre-renovation lobby and mixed wings')
 g=s.static;g.begin('PT106 | C-shaped footprint and stair enclosures')
 # Both wings flank the open eastern court. Keep each joint inside the
 # masonry and stop the parapets at the neighbouring higher part.
 wall(g,(87.1,-48.5,136,-34.3),21.907,'#c9cfd1','#acb4b5')
 wall(g,(87.1,-34.294,109.,-21.011),21.872,'#c9cfd1','#a5acad')
 wall(g,(87.1,-21.,135.5,-7.7),25.553,'#cbd1d1','#a8afaf')
 wall(g,(87.118,-48.474,95.335,-40.331),24.075,'#c5cace','#adb3af',21.86,.19)
 wall(g,(87.145,-23.073,103.524,-20.922),25.54,'#c3c9ca','#b9bcba',21.823,.176)
 wall(g,(87.133,-16.432,95.743,-7.731),27.392,'#c9cfd2','#abb3b4',25.55,.214)
 wall(g,(103.489,-21.339,121.413,-7.786),28.118,'#cdd2d2','#aab2b1',25.545,.177)
 for x,z,X,Z,h in [(86.962,-48.4,136.022,-34.368,21.971),(87.25,-34.1,108.873,-21.289,21.957),
                    (87.311,-20.965,135.25,-7.935,25.64),(103.947,-21.131,121.104,-8.371,28.173)]:
  for u in np.arange(x+.57,X-.33,2.637):
   if h==21.971 and u<95.37:continue
   g.box(u,h,(z+Z)*.5,.049,.051,Z-z,'#99a6a8')
 for x,z,a,b,h in [(111.18,-42.355,8.391,11.409,1.94),(133.41,-45.764,4.33,5.056,1.716),(129.393,-17.407,3.619,6.961,.576)]:
  y=21.934 if z<-30 else 25.566
  wall(g,(x-a/2,z-b/2,x+a/2,z+b/2),y+h,'#b6bfc1','#868d8b',y-.037,.109)
  for xx in np.arange(x-a*.5+.33,x+a*.5,.822):g.box(xx,y+h+.042,z,.043,.066,b-.03,'#a8b2af')
 for u,v in [(87.066,-36),(87.066,-27.111),(97.667,-48.573),(117.041,-48.573)]:
  g.box(u,10.686,v,.133,21.316,.126,'#a1afb2')
 ninth_west(g);ninth_south(g);ninth_east(g)
 g.begin('PT106 | lobby apron and planted return')
 tile(g,(86.484,-7.714,136.925,14.918),.164,'#b8b8ad',2.011,2.043)
 tile(g,(109.033,-34.306,145.71,-21.),.19,'#b4b4ac',1.911,1.761)
 g.poly(rect(135.524,-21.033,145.681,14.57),.146,'walk:#bcb9ac',.294)
 g.poly(rect(136.021,-48.716,145.68,-34.25),.148,'walk:#bcb9ac',.294)
 g.poly(rect(80.761,-49.17,87.15,-7.678),.171,'tile:#b7b6ac',.311)
 g.poly(rect(81.01,-53.47,145.719,-48.604),.148,'walk:#b3b5a8',.317)
 g.poly(rect(80.664,-7.782,86.508,14.144),.157,'walk:#b9b9af',.295)
 for x in np.arange(104.336,135.753,2.971):
  g.orb(x,.422,13.673,.345,.326,.345,'#9b9c94',10,6)
 for x in [91.16,100.7,130.69]:
  g.box(x,.233,7.717,2.251,.178,2.234,'#989994')
  g.disk(x,7.717,1.042,.335,'#6e6554',13)
 bed(s,(130.819,3.942,135.785,5.128))
 for u in [96.282,128.998]:
  g.post(u,7.762,.144,6.43,.067,'#5f6b70',8)
  for y in [3.682,6.415]:g.box(u, y,7.762,1.997,.057,.063,'#9aadaf')
  for t in [-.499,.499]:g.box(u+t,5.063,7.762,.754,2.544,.054,'#799c5c')
 # Two trees are currently on the doorway axis. Preserve both at a verge.
 for i,x,z in [(1081,97.841,-52.357),(1082,131.476,-52.43)]:
  for node in (3,4):
   assert abs(s.inst[node][i,2]-7.74)<.1
   s.inst[node][i,[0,2]]=[x,z]
  g.box(x,.173,z,1.651,.156,1.693,'#928d81')
  g.disk(x,z,.72,.266,'#614e41',12)
 s.protect(rect(104.092,-8.356,129.263,12.241),'No. 9 lobby')
 s.protect(rect(109.,-34.496,145.27,-20.836),'No. 9 inner court')
 s.protect(rect(80.439,-47.977,87.692,-40.308),'No. 9 side door')
 s.protect(rect(87.084,-48.58,135.518,-7.71),'No. 9 exterior',.36)


def build(s):
 if s.key!='xueyuan':return []
 nine(s)
 return [
 dict(id='PT106',code='refine-nine-south',title='九号楼南门',target=[118.171,11.692,-7.641],eye=[115.941,3.94,31.27],fov=54,
  description='主入口偏向南立面东侧。深色门框、顶层的长窗和竖向格栅按 2025 年新址照片重建。',url=DAY,sourceTitle='北航 · 部分文科学院迁入九号楼'),
 dict(id='PT106',code='refine-nine-door',title='南门檐下的入口',target=[118,4.161,-7.783],eye=[107.872,3.15,5.663],fov=48,
  description='玻璃窗横向延伸，在檐下转为入口。入口前方有一段短台阶，右手边是较厚的灰色门框。',url=PAGE),
 dict(id='PT106',code='refine-nine-west',title='九号楼西入口',target=[87.033,5.619,-42.084],eye=[72.928,2.799,-36.812],fov=54,
  description='从校园东路看，窄门上方有一列蓝灰色玻璃。原培训中心通往餐厅的跨街连廊已拆除。',url=PAGE),
 dict(id='PT106',code='refine-nine-east',title='东端窄窗与玻璃门厅',target=[128.32,9.328,-7.75],eye=[145.52,2.82,7.213],fov=58,
  description='转角有偏出的竖向窗带，下方门厅的通窗和坡道彼此相连。内院侧窗数和局部屋面高度仍为估计。',url=PAGE)]
