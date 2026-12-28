"""Cycle shelters and parking edges. See the campus facilities notice (2025).
Bay and cycle counts are representative only. No power or occupancy data."""
from sitekit import *
NOTICE='https://zwb.buaa.edu.cn/info/1192/5052.htm'
# id, place, x, z, clear pavement level, local heading, length, width,
# material type and an outside camera. Local X is the eave direction.
ROWS={
 'xueyuan':[
  ('XY-CYCLE-DY','大运村4公寓北侧',-342.892,318.273,.191,0,34.62,7.493,'light',[-361.9,3.447,299.285]),
  ('XY-CYCLE-GYM','体育馆西南门',151.17,160.284,.224,0,19.21,3.224,'light',[138.97,2.911,173.416]),
  ('XY-CYCLE-E','新东门西侧',466.483,10.714,.213,0,22.74,3.263,'light',[482.74,2.64,20.21])],
 'shahe':[
  ('SH-CYCLE-W','西区学生5公寓西侧',-470.474,-388.434,.179,pi/2,38.433,3.88,'light',[-477.89,2.41,-411.51]),
  ('SH-CYCLE-E','东区食堂东侧',488.189,-89.192,.173,pi/2,30.28,4.8,'dark',[480.3,2.113,-109.31])]}
def wheel(g,x,r,depth,tyre,body,e):
 # Rim and tyre have physical thickness. The spoke web is at the hub plane.
 n=16;rr=r-tyre
 def circ(t,u):return (x+u*cos(t),r+u*sin(t),0.)
 for radius,w,c in [(rr,tyre,'#252c2e'),(rr-tyre-.009,.012,body)]:
  v=[];f=[]
  for k in range(n):
   a=tau*k/n
   for j in range(4):
    b=j*pi*.5;off=cos(b)*w;v.append((x+(radius+off)*cos(a),r+(radius+off)*sin(a),sin(b)*depth*.5))
    i=k*4+j;m=k*4+(j+1)%4;j0=(i+4)%(n*4);j1=(m+4)%(n*4)
    f.extend([(i,j0,j1),(i,j1,m)])
  g.raw(v,f,c)
 for j in range(5 if e else 8):
  t=j*pi/(5 if e else 8);R=rr-tyre
  g.quad(circ(t-.024,R),circ(t+.024,R),circ(t+pi-.024,R),circ(t+pi+.024,R),'#879295')
 R=.093 if e else .054
 g.pipe([x,r,-depth*.55],[x,r,depth*.55],R,'#666f70',7)
tau=2*pi
def cycle(g,color,e):
 rubber='#22282a';grey='#89999b';cream='#d0d2cb'
 r=.233 if e else .333
 for x in (-.53,.53):wheel(g,x,r,.101 if e else .044,.041 if e else .024,grey,e)
 # Twin forks and a rigid handlebar.
 for sign in [-1,1]:
  g.pipe((.529,r,sign*.064),(.417,.691,sign*.053),.023,color,5)
  g.pipe((-.531,r,.071*sign),(-.178,.676,.031*sign),.017,grey,4)
  g.pipe((-.531,r,.071*sign),(-.094,.286,.043*sign),.022,color,4)
 g.pipe((.443,.621,0),(.365,1.023,0),.022,grey,6)
 g.pipe((.358,1.031,-.289),(.358,1.031,.286),.018,grey,5)
 for sign in [-1,1]:
  g.pipe((.357,1.033,sign*.261),(.232,1.045,sign*.294),.024,rubber,5)
 if e:
  g.box(.141,.253,0,.538,.084,.286,rubber)
  g.box(-.293,.443,0,.56,.314,.281,color)
  g.orb(-.31,.597,0,.331,.098,.185,color,7,3)
  g.orb(-.318,.723,0,.377,.081,.19,rubber,8,3)
  g.beam((.367,.262,0),(.468,.771,0),.296,.104,color)
  g.orb(.491,.777,0,.107,.074,.159,color,7,3)
  g.orb(.572,.787,0,.048,.049,.092,'#e1e1cd',6,3)
  g.box(-.595,.573,0,.042,.082,.197,'#9b3625')
  g.box(-.606,.474,0,.044,.111,.194,'#657f9d')
  for sign in (-1,1):
   g.pipe((.374,1.03,sign*.19),(.372,1.214,sign*.295),.011,grey,4)
   g.orb(.375,1.241,sign*.305,.026,.044,.062,rubber,6,3)
 else:
  g.pipe((-.109,.29,0),(.435,.618,0),.036,color,6)
  g.pipe((-.151,.465,0),(.417,.7,0),.027,color,5)
  g.pipe((-.113,.28,0),(-.216,.821,0),.027,color,6)
  g.orb(-.206,.851,0,.134,.039,.092,rubber,7,3)
  g.pipe((-.103,.291,-.072),(-.103,.291,.072),.087,'#465456',8)
  g.beam((-.534,r,.081),(-.106,.296,.081),.025,.048,grey)
  for i in [-1,1]:
   g.pipe((-.103,.291,.077*i),(-.078,.291+.117*i,.088*i),.011,grey,4)
   g.box(-.078,.291+.117*i,i*.118,.067,.029,.078,rubber)
 # Slatted basket and a two-footed stand.
 g.box(.605,.697,0,.255,.024,.288,'#404b4e')
 for sign in [-1,1]:
  g.box(.619,.895,.157*sign,.316,.019,.017,'#414c4e')
  g.box(.619+sign*.153,.895,0,.019,.018,.312,'#414c4e')
  for x in [.475,.57,.65,.754]:g.beam((.604+(x-.604)*.84,.707,.14*sign),(x,.89,.156*sign),.012,.012,'#43494b')
  g.pipe((-.19,.29,0),(-.286,-.012,sign*.119),.015,'#42484a',4)
def kit(s):
 for key,color,e in [('Charcoal scooter','#404d56',True),('Pearl scooter','#c4c4ad',True),('Cycle blue','#2573a1',False),('Cycle gold','#d19f34',False)]:
  s.kit(key,lambda t:cycle(t,color,e))
def parked(s,x,z,n,heading=0,base=.187,pitch=.749,style=False,skip=()):
 R=np.random.default_rng(abs(int(x*107+z*83)))
 for i in range(n):
  if i in skip:continue
  variant=['Charcoal scooter','Cycle blue','Pearl scooter','Cycle gold','Cycle blue','Charcoal scooter'][(i+int(style))%6]
  if style==2:variant=['Cycle blue','Cycle gold'][i%2]
  u=(i-(n-1)/2)*pitch;v=float(R.uniform(-.17,.17));a=heading
  X=x+u*cos(a)-v*sin(a);Z=z+u*sin(a)+v*cos(a)
  s.place(variant,X,base,Z,a+pi/2+R.uniform(-.154,.111),.936+R.random()*.085)
def shelter(s,row):
 key,name,x,z,base,a,L,B,clad,eye=row
 g=s.static;g.begin(key+' | canopy and charging rails')
 along=np.array([cos(a),0,sin(a)]);across=np.array([-sin(a),0,cos(a)]);origin=np.array([x,base,z])
 def p(u,v,w):return origin+u*along+v*np.array([0.,1.,0.])+w*across
 def box(u,v,w,l,h,b,c):
  X,Y,Z=p(u,v,w)
  g.box(X,Y,Z,*((l,h,b) if a==0 else (b,h,l)),c)
 double=B>5.;light=clad=='light'
 frame='#d4d4c7' if light else '#59636b';roof='#c7c7bc' if light else '#518795'
 box(0,-.181,0,L+.633,.358,B+.884,'tile:#aeb2a8')
 box(0,2.872,0,L,.155,B,roof)
 box(0,2.758,0,L-.028,.081,B-.075,'#bbbfb8' if light else '#374851')
 for k in np.arange(-.5*L+.206,.5*L,.935):box(k,2.963,0,.047,.041,B-.019,'#a4adb0' if light else '#8badb0')
 for d in [-1,1]:box(0,2.801,(B*.5-.008)*d,L+.086,.312,.069,frame)
 wallz=0. if double else (-B*.5+.243)
 for v in (.271,1.041,1.813):box(0,v,wallz,L-.417,.063,.083,frame)
 bays=round(L/3.04);width=(L-.54)/bays
 for k,t in enumerate(np.linspace(-L/2+.27,L/2-.27,bays+1)):
  box(t,1.358,wallz,.138,2.731,.145,frame)
  box(t,.141,wallz,.265,.264,.247,'#999f96')
  box(t,2.682,0,.141,.128,B-.076,frame)
  for direction in ([1,-1] if double else [1]):
   g.beam(p(t,1.753,wallz),p(t,2.68,wallz+direction*1.075),.084,.093,frame)
  if k>0 and k<bays and k%3==0:
   # Sheet dividers as in the facilities photographs, not counted outlets.
   box(t,1.08,0,.071,2.166,B-.51,frame)
   for u in np.arange(-B*.5+.337,B*.5-.31,.228):
    box(t,1.139,u,.091,1.974,.036,'#abaea9')
  if k==bays:continue
  u=t+width*.5
  for direction in ([1,-1] if double else [1]):
   w=wallz+.082*direction
   for unit in (-.45,.45):
    box(u+unit,1.249,w,.215,.291,.183,'#e7e5da')
    box(u+unit,1.29,w+direction*.094,.15,.147,.028,'#36565b')
    box(u+unit,1.298,w+direction*.115,.081,.032,.018,'#70a59f')
   box(u,.849,w,.923,.177,.187,'#cbc8b8')
   for n in (-.311,-.1,.11,.31):box(u+n,.854,w+direction*.105,.119,.096,.041,'#585f61')
   for d in (-1,1):
    u0=u+d*.321
    g.beam(p(u0,.829,w),p(u0+.103*d,.41,w+direction*.225),.017,.017,'#394044')
    g.beam(p(u0+.103*d,.41,w+direction*.225),p(u0+.223*d,.76,w+direction*.184),.017,.017,'#394044')
   r=wallz+(1.427 if not double else 1.419)*direction
   if (k+(1 if direction>0 else 0))%4!=0:
    pt=p(u,0,r)
    parked(s,pt[0],pt[2],3,a+(pi if direction<0 else 0),base,.787,k%2,skip=[0] if k%5==1 else [])
   for u0 in np.linspace(t+.067,t+width-.063,4):
    box(u0,.007,r,.046,.014,2.11,'#e5c557')
  box(u,2.656,0,.884,.046,.129,'#efe8d4')
  if (k%2==0):
   g.pipe(p(u,2.671,.239),p(u,2.417,.239),.012,'#8b8069',4)
   xx,yy,zz=p(u,2.375,.239)
   g.orb(xx,yy,zz,.136,.083,.126,'#9e3529',7,3)
 w,d=((L+.59)*.5,(B+.83)*.5)if a==0 else ((B+.83)*.5,(L+.59)*.5)
 s.protect(rect(x-w,z-d,x+w,z+d),'e-bike shelters',.57)


def build(s):
 if s.key not in ROWS:return []
 kit(s);g=s.static
 for row in ROWS[s.key]:shelter(s,row)
 g.begin('Cycle racks | street edge')
 if s.key=='xueyuan':
  # Photographed cycle bays. Keep a clear landing in front of the two doors.
  for x,z,n,base in [(-179.525,-416.754,8,.201),(-210.963,-416.677,7,.203),(16.175,-34.854,5,.157)]:
   parked(s,x,z,n,0,base,.803,0,skip=[2] if n>6 else [])
  for x,z,n,base in [(66.237,-55.164,19,.173),(-223.181,-139.989,9,.156)]:
   parked(s,x,z,n,pi/2,base,.735,1,skip=[2,5,8,13])
  for x in [500.163,505.823]:
   parked(s,x,9.524,6,0,.218,.816,2,skip=[3])
  # Crosswalks and planted verges behind the stone entrance. Their bands
  # are kept outside the barrier lines and outside the main building.
  for z in [13.831,31.589]:
   for x in np.arange(482.675,508.883,7.32):
    g.box(x,.127,z,4.693,.251,1.782,'#afb0a6')
    g.flat(x,z,4.517,1.639,.269,'lawn:#7b9456')
    s.place('Way tree',x,.246,z,x,.943+.199*sin(x+z))
    for i in range(6):s.place('Privet',x-1.967+.767*i,.265,z+.36*sin(x+i),i,.891)
  for t in (461.72,488.08):
   for n in np.arange(17.322,28.74,1.117):g.flat(t,n,2.814,.416,.147,'#e8e4d8')
  # Connection to the northern side of the curved apartment row.
  g.poly(rect(-363.47,311.877,-319.48,314.107),.164,'walk:#bcbbad',.26)
  g.poly(rect(129.52,155.236,179.823,165.64),.177,'tile:#aeaea1',.393)
  g.poly(rect(132.481,141.831,139.68,167.391),.184,'tile:#a6ada4',.28)
  g.poly(rect(451.67,6.378,488.469,16.618),.164,'tile:#b6b6ae',.336)
  g.poly(rect(-365.532,298.84,-320.013,311.872),.127,'walk:#a6a395',.327)
  g.poly(rect(-369.666,310.263,-363.418,326.017),.177,'tile:#bcbeb4',.311)
  g.poly(rect(-319.568,302.718,-315.92,326.563),.181,'tile:#a9aba0',.314)
  g.poly(rect(-357.726,322.34,-318.884,325.85),.151,'walk:#a1a299',.307)
 if s.key=='shahe':
  # Twelve disconnected .07 m caps survived the old perimeter-road rebuild.
  # Their centre axes coincide with roadways. Each one is a single box:
  # 12 faces, no vertical member or wall underneath in the published source.
  # Keep unrelated V2/V4 components and the street surface byte-identical.
  def stale(m,t,l,h,c):
   return (l[:,1]>1.124)&(h[:,1]<1.211)&((abs(c[:,0])>425)|(c[:,2]<-420)|(c[:,2]>398))
  s.edit({10},stale,'unsupported former road caps')
  assert s.strip[-1]['tag']=='unsupported former road caps' and s.strip[-1]['removed']==144
  g.poly(rect(484.12,-104.474,485.637,-73.58),.15,'tile:#b0b4ab',.31)
  g.poly(rect(-469.68,-412.816,-467.055,-367.147),.132,'tile:#b0b4ab',.29)
  g.poly(rect(-475.982,-409.46,-472.071,-367.155),.114,'walk:#c3beaf',.241)
  for x,z,w,d in [(-484.813,-411.97,.167,8.36),(-467.643,-388.434,.182,38.278)]:
   g.box(x,.231,z,w,.324,d,'#c1bbaa')
 s.notes.append(dict(section='Cycle facilities',count=len(ROWS[s.key]),source=NOTICE,
  limits='按校方分布图定位到楼侧，逐棚开间与停放车辆为场景示意，不代表实际容量、收费或设备运行情况。'))
 return []
def catalog(key,add,ref,pose,mapref):
 if key not in ROWS:return
 ref('BIKES','总务部 · 两校区电动自行车充电设施','https://zwb.buaa.edu.cn/info/1192/5052.htm',
     '上下两张分布图标明两校区共五处设施。西区学生公寓一带可见白色横梁、支撑和分隔板。','2025')
 for code,name,x,z,b,a,L,B,clad,e in ROWS[key]:
  w,d=(L/2,B/2) if a==0 else (B/2,L/2)
  t=[x,1.479,z]
  at=[x+12.1*cos(a)-.911*sin(a),1.236,z+12.121*sin(a)+.939*cos(a)]
  near=[x-4.107*cos(a)-3.366*sin(a),1.618,z-4.107*sin(a)+3.366*cos(a)]
  word='大运村4公寓北侧的车棚在通知中列为约260平方米。' if 'DY' in code else ''
  if code=='XY-CYCLE-E':at,near=[465.01,1.28,10.649],[479.12,1.69,15.724]
  if code=='SH-CYCLE-W':at,near=[-471.531,1.326,-382.292],[-475.44,1.614,-396.972]
  if code=='SH-CYCLE-E':at,near=[487.311,1.337,-81.195],[483.71,1.737,-95.656]
  add(code,name+'充电车棚',[x-w,z-d,x+w,z+d],t,e,55,name+'，按总务部发布的充电设施分布图近似定位。',word+'棚内设充电设备、停车线和分隔挡板。',
      ['BIKES',mapref],['电动自行车充电','电动自行车充电桩','充电车棚','充电棚','自行车棚',name+'充电桩','电动车充电'],
      [pose('棚下与车位',at,near,58,1.18,'refine-'+code.lower())],kind='parking',
      limits='约略位置，仅作找楼参考。棚型参考两校区实拍，分隔数量和车辆为示意。使用条件请看现场标识。',top=3.217)
