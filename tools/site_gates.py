"""Public campus entrances. Only map-level data for an unsurveyed gate.
East gate, new east gate and perimeter passages are distinct destinations."""
from sitekit import *
GATE='https://news.buaa.edu.cn/info/1010/50245.htm'
VR='https://www.720yun.com/vr/b9ejzgwnvv6?s=15110279'
GATE2='https://news.buaa.edu.cn/info/1010/56693.htm'
# code, name, centre, normal toward the street, width, observation.
SITES={
 'xueyuan':[
  ('XY-ENEW','新东门',522,22.8,1,0,35,'从学院路进入校园南路，南侧是新主楼。'),
  ('XY-E3','东3门',516,236.4,1,0,12,'新主楼东南角外侧，科技园路东端。'),
  ('XY-S3','南3门',259.2,537,0,1,13,'知春路一侧，实验学校小学部以东。'),
  ('XY-S1','南门',74.4,537,0,1,13,'知春路一侧，实验学校小学部以西。'),
  ('XY-S2','南2门',-152.4,354.1,0,1,7,'大运村一侧，校图中部偏南的通道。依据校门命名图定位。'),
  ('XY-W1','西门',-526.9,-195.6,-1,0,12,'大运村路东侧，校园中路西端。'),
  ('XY-W2','西2门',-526.9,-361.2,-1,0,12,'大运村路东侧，校园北路西端。'),
  ('XY-N2','北2门',-243.6,-525.1,0,-1,11,'北四环中路南侧，沿校园西路向南可到北区食堂。'),
  ('XY-N1','北门',74.4,-539.45,0,-1,13,'北四环中路南侧，校园东路北端。')],
 'shahe':[
  ('SH-E1','东门',489.43,33.48,1,0,15,'北沙沟中路一侧，沙航中路东端。'),
  ('SH-E2','东2门',487.72,-223.6,1,0,13,'东区学生公寓和食堂北侧，靠近北沙沟中路。'),
  ('SH-S2','南2门',214.19,421.34,0,1,14,'南门以东，靠近东区体育场，位于南侧南北向校道尽头。'),
  ('SH-W1','西门',-486.73,71.02,-1,0,14,'北沙沟三路一侧，沙航中路西端。'),
  ('SH-N1','北门',-159.21,-446.37,0,-1,17,'高教园中街一侧，西区生活区东北方向。'),
  ('SH-N2','北2门',206.65,-441.894,0,-1,13,'高教园中街一侧，东区公寓西侧南北向校道北端。')],
 'hangzhou':[
  ('HZ-N1','北门',-96.86,-488.,0,-1,22,'沿实验六号楼与北区运动场之间的校道向北，跨河到李家港路。'),
  ('HZ-E1','东门',293.22,-229.20,1,0,20,'校园北路东端，教师公寓和科研三号楼之间。'),
  ('HZ-W1','西门',-322.24,252.30,-1,0,14,'校园南路西端，北侧为科研一号楼，南侧为体育场。'),
  ('HZ-W2','西2门',-315.16,53.125,-1,0,7.25,'校园西侧两座较窄的桥中，靠近科研一号楼的南桥。'),
  ('HZ-W3','西3门',-314.91,-45.414,-1,0,7.1,'校园西侧两座较窄的桥中，靠近科研二号楼的北桥。'),
  ('HZ-S2','南2门',102.9,462.74,0,1,16,'位于南门以东，沿实验楼组团西侧道路向南跨河到双红桥街。')]}
def catalog(key,byid,add,ref,pose,mapref):
 if key!='hangzhou':
  ref('GATES','北航 · 学院路和沙河校区校门命名','https://news.buaa.edu.cn/info/1010/50245.htm','按学校命名示意图确定门名和两侧道路的相对位置。','2019')
 if key=='shahe':
  ref('SH.G2','北航 · 沙河校区交通管理及停车安排调整',GATE2,'核对东2门、南2门和北侧校门的名称。历史通行安排不作为当前开放依据。','2022')
 for code,title,x,z,nx,nz,width,where in SITES[key]:
  hz=key=='hangzhou';new=code=='XY-ENEW'
  w,h=(5.91,width*.5) if nx else (width*.5,5.913)
  bounds=[x-w,z-h,x+w,z+h];refs=[mapref]
  alias=['校门',{'xueyuan':'学院路','shahe':'沙河','hangzhou':'杭州'}[key]+title]
  if '2' in title or '3' in title:
   alias.extend([title.replace('2','二').replace('3','三'),title.replace('2','二号').replace('3','三号')])
  if not hz:refs.append('GATES')
  else:refs+=['HZ.M2','HZ.S'];alias.append(title+'桥')
  if key=='shahe':refs.append('SH.G2')
  info='以图中标注和道路交点为定位依据。'
  limit='校门位置近似。通行对象、开放时间和交通管制请以校方最新通知为准。'
  t=[x,1.31,z];dist=50 if hz else 39
  e=[x+nx*dist+nz*18,35 if hz else 26,z+nz*dist-nx*18]
  views=[]
  if hz:
   info='窄桥上有栏杆和铺装，接入校园西侧慢行空间。' if code in ('HZ-W2','HZ-W3') else '桥面中央有分隔线，路缘两侧设栏杆，桥头与岸边道路相接。'
   limit+='桥宽、护栏样式和引坡高度按航片及模型地面估算。'
   views.append(pose('沿桥向校园',[x-nx*12,1.65,z-nz*12],[x+nx*15+nz*2.4,3.73,z+nz*15-nx*2.4],53,1.32,'refine-'+code.lower()))
  if new:
   refs+=['XY.VG','XY.M2'];alias+=['学院路新东门','新主楼东门','校园南路东口']
   info='四根石材门柱上端镂空，南侧内柱上有校名。通道两侧有低护栏，外侧为黄色网格区。'
   limit+='立柱间距、铺装和门亭根据照片比例估计。'
   t=[522,4.664,22.8];e=[552.47,3.27,22.8]
   views+=[pose('校名与门柱',[522,5.12,31.27],[535.8,3.4,27.95],56,1.25,'refine-gate-inscription'),
           pose('学院路看新东门',t,e,56,1.39,'refine-gate-east')]
  elif not hz:limit+='只定位门区与相邻路口，未核实的门楼细节不作补画。'
  b=add(code,title,bounds,t,e,54,where,info,refs,alias,views,'gate',limits=limit,level='direct' if new else 'aerial',top=10.299 if new else 1.88)
  if not views:b.pop('near',None)
  if new:b['status']='柱距为估计'
def pillar(g,z,inner,letters=False):
 x=522.;t=10.303 if inner else 8.724
 half=1.021 if inner else .966;top=t-1.497
 g.box(x,.787,z,2*half+.348,1.387,2*half+.348,'stone:#a49e93')
 g.box(x,1.487,z,2*half+.254,.152,2*half+.254,'#c8c5bd')
 g.box(x,(top+1.554)/2,z,2*half,top-1.544,2*half,'#c0b7b1')
 for y in np.arange(1.6,top,.848):
  g.box(x,y,z,2*half+.026,.022,2*half+.026,'#938e89')
 for k in (-1,1):
  for u in (-.42,.42):
   if not letters or k!=1:g.box(x+k*(half+.016),(top+1.65)*.5,z+u,.047,top-1.65,.051,'#827f7c')
   g.box(x+u,(top+1.65)*.5,z+k*(half+.016),.061,top-1.65,.044,'#928d87')
  for s in (-1,1):g.box(x+k*(half-.103),t-.756,z+s*(half-.103),.211,1.512,.211,'#cbc5bd')
 g.box(x,t-.016,z,2*half+.08,.156,2*half+.08,'#c1b9b0')
 g.box(x,top+.032,z,2*half+.016,.107,2*half+.016,'#aaa29a')
 # Hollow upper cell and a separate gold centre element.
 for i in (-1,1):g.box(x+i*.414,top+.754,z,.091,1.219,.102,'#ae8e53')
 for y in [.176,.386,.632,.895,1.126]:
  g.box(x,top+y,z,.993,.053,.13,'#b7a071')
 g.box(x,top+.707,z,.123,1.209,.623,'#a18753')
 if letters:
  col='metal:#ac8c4f'
  for i,ch in enumerate('北京航空航天大学'):
   g.label(ch,(x+half+.043,7.468-.701*i,z),.55 if ch!='一' else .46,col,'east')
  # Circular setting, no invented text or reproduced emblem artwork.
  for j in range(24):
   pt=lambda k:[x+half+.042,8.262+.35*cos(k*pi/12),z+.35*sin(k*pi/12)]
   g.beam(pt(j),pt(j+1),.039,.057,col)
def newgate(s):
 g=s.static;g.begin('East entrance | portal spacing and pedestrian barriers')
 def old(m,t,l,h,c):
  if m==39:return (l[:,0]>509.88)&(h[:,0]<526.12)&(l[:,2]>13.675)&(h[:,2]<31.963)&(h[:,1]<1.26)
  return (l[:,0]>516)&(h[:,0]<526.5)&(l[:,2]>-5.18)&(h[:,2]<51)&(h[:,1]<10.214)
 s.edit({0,39,40,42},old,'new east portal replaces isolated posts')
 for side in [-1,1]:
  pillar(g,22.8+side*8.829,True,side==1)
  pillar(g,22.8+side*16.602,False)
  for dz in [7.238,10.312,14.971]:
   z=22.8+dz*side
   for y in (.361,1.084):g.box(517.731,y,z,14.33,.064,.062,'#e3e3d9')
   for x in np.arange(510.84,524.95,.412):
    g.box(x,.715,z,.037,.751,.037,'#e0e2d7')
   for x in [511,515.37,519.842,524.444]:
    g.box(x,.632,z,.087,.986,.084,'#9ba7a9')
    g.box(x,.264,z,.382,.177,.403,'#34546c')
  for j in range(4):
   z=22.8+side*(10.533+j*1.41)
   g.box(519.328,.684,z,1.618,1.026,.252,'#98a8ac')
   g.box(519.328,1.237,z,1.666,.112,.283,'#495d63')
   g.box(520.208,1.368,z,.189,.237,.211,'#336362')
   if j<3:g.box(519.246,.678,z+side*.594,.092,.739,.917,'cover:#879d9c')
  if side==-1:
   g.box(516.923,3.672,10.088,4.633,.417,7.819,'#c4bdb5')
   for z in [6.542,13.618]:g.box(515.338,1.821,z,.273,3.276,.243,'#bcb6ac')
  g.box(516.664,1.713,22.8+side*20.704,1.133,3.387,5.923,'#b2ada6')
  g.box(516.662,3.491,22.8+side*20.704,1.279,.169,5.997,'#c1beb8')
  # Short low crowd-control dividers on the traffic island.
  g.box(513.508,.536,22.8+.571*side,9.221,.531,.417,'#b5b7b0')
  for x in np.arange(509.32,518.04,1.326):
   g.post(x,22.8+side*.58,.811,1.253,.059,'#d6d7d2',7)
  g.box(513.483,1.247,22.8+.58*side,8.59,.065,.058,'#d6d7d2')
  for x in (523.92,526.37):
   g.post(x,22.8+side*6.37,.174,.915,.112,'#4c565d',8)
   for y in (.437,.671):g.post(x,22.8+side*6.37,y,y+.097,.114,'#d9ad4f',8)
 g.poly(rect(505.941,4.42,523.274,41.13),.158,'road:#727a7d',.279)
 g.poly(rect(488.26,3.54,514.393,16.472),.215,'tile:#b5b5ac',.348)
 g.poly(rect(488.26,29.117,514.393,42.061),.215,'tile:#b7b8ae',.348)
 s.protect(rect(501,5.274,526.71,42.721),'new east gate')


def build(s):
 # Keep any existing buildings. Join road ends to the mapped campus edge,
 # avoiding the assumption that a gate marker is an always-open route.
 if s.key=='hangzhou':return []
 xy=s.key=='xueyuan';g=s.static
 if xy:newgate(s)
 g.begin('Campus edge | approaches')
 def lane(a,b,w,y,edge=True,north_gap=0):
  x,z=a;X,Z=b;dx=X-x;dz=Z-z;d=hypot(dx,dz)
  u=-dz/d;v=dx/d
  body=LineString([a,b]).buffer(w*.5,cap_style=2)
  g.poly(body,y,'road:#737b7c',.245)
  s.protect(body,'gate access',.084)
  if edge:
   for sign in (-1,1):
    L=sign*(w/2+.139);M=sign*(w/2-.342)
    x0=x+(north_gap if sign==-1 else 0)
    g.beam([x0+L*u,y-.012,z+L*v],[X+L*u,y-.012,Z+L*v],.257,.293,'#b9b8af')
    g.stroke(x0+M*u,z+M*v,X+M*u,Z+M*v,y+.009,.083,'#e1ddce')
  for i in np.arange(.937,d-1.842,4.676):
   g.stroke(x+i*v,z-i*u,x+(i+1.761)*v,z-(i+1.761)*u,y+.008,.104,'#e8dfc6')
 if xy:
  for z,z1 in [(-361.2,-361.2),(-195.6,-195.6)]:
   lane((-540.38,z),(-520.58,z1),9.86,.216)
  lane((503.39,236.4),(535.06,236.4),9.92,.217,north_gap=7.32)
  for x,w in [(74.4,11.83),(259.2,9.913)]:lane((x,530.09),(x,549.224),w,.222)
  for x,w in [(-243.6,8.869),(74.4,11.945)]:lane((x,-547.19),(x,-520.4),w,.205)
  # Kerb-to-step connections on the south of 12 and the approach to 16.
  g.poly(rect(8.846,-372.91,30.949,-366.),.116,'tile:#b5b6af',.212)
  g.poly(rect(-4.197,-368.501,64.079,-366.089),.159,'walk:#c4c1b9',.297)
  apron=sh.union_all([rect(11.241,-418.861,64.514,-415.632), rect(34.254,-416.971,45.836,-405.07),
   rect(-4.91,-413.768,68.252,-408.596),rect(-4.267,-455.701,1.26,-404.877),
   rect(63.62,-446.411,68.115,-393.964)])
  g.poly(apron,.129,'tile:#bdbbb3',.243)
  s.protect(apron,'SS116 apron',.147)
  # Narrow bands of planting between the two south-facing entrances.
  for x,X in [(12.64,31.544),(49.742,62.64)]:
   g.poly(rect(x,-415.481,X,-413.827),.123,'lawn:#789451',.261)
   for u in np.arange(x+.754,X-.52,5.871):
    s.place('Braced sapling',u,.119,-414.64,u,1.21)
    for t in (-.54,.176,.781):s.place('Privet',u+t,.117,-414.31,u,.74)
 else:
  lane((206.656,-463.76),(206.721,-435.73),11.824,.217)
  lane((-161.07,-462.56),(-156.37,-440.88),9.311,.213)
  lane((469.602,-223.44),(514.707,-223.497),10.2,.213)
  lane((213.87,409.871),(214.56,452.648),11.71,.219)
  lane((479.606,33.528),(517.244,33.528),10.154,.196)
 return []
