"""Two Shahe landmarks photographed from the pedestrian route.
Retain the Oct 2026 map anchors. Sizing and colours are visual estimates.
"""
from sitekit import *
from observed_mesh import within
SRC=read(ROOT/'evidence/observed-motto.json')['sources']
X,Z=-38.84,112.68
PALE='skin:#806144'
DARK='skin:#513b31'
BRONZE='skin:#6c4f3d'
IRON='skin:#364341'
GROUND=.155
STEP_X=-41.24
LANDING_X=-42.044
WEST_X=-44.247
EAST_X=-30.742
def wpos(pt):
 u,y,d=pt
 return np.array([X+d,y,Z-u])
def line(g,pts,thick,hue=BRONZE,slices=8,n=3,transform=wpos):
 # Cubic centre line and transported cross-section. Local x points to
 # picture right, y up, depth positive towards the east (lake) viewpoint.
 Q=np.array(pts,float)
 P=np.vstack([2*Q[0]-Q[1],Q,2*Q[-1]-Q[-2]])
 t=np.arange(n)[:,None]/n
 a,b,c,d=[P[i:i+len(Q)-1,None]for i in range(4)]
 path=(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(-a+3*b-3*c+d)))).reshape(-1,3)
 path=np.array([transform(p) for p in [*path,Q[-1]]])
 U=np.gradient(path,axis=0);U/=np.linalg.norm(U,axis=1)[:,None]
 A=np.cross(U,np.array([1.,0.,0.] if transform is wpos else [0.,0.,1.]))
 A/=np.linalg.norm(A,axis=1)[:,None];B=np.cross(U,A)
 radii=np.interp(np.linspace(0,1,len(U)),np.linspace(0,1,len(thick)),thick)
 phi=np.arange(slices)*(2*pi/slices)
 v=(path[:,None]+radii[:,None,None]*(A[:,None]*np.cos(phi)[:,None]+B[:,None]*np.sin(phi)[:,None])).reshape(-1,3)
 i=np.arange(len(v)-slices);j=np.where(i%slices==slices-1,i-slices+1,i+1)
 end=len(v)-slices;idx=np.arange(1,slices-1)
 f=np.vstack([np.c_[i,j,i+slices],np.c_[j,j+slices,i+slices],
              np.c_[idx*0,idx+1,idx],np.c_[idx*0,idx,idx+1]+end])
 assert np.isfinite(v).all()
 g.raw(v,f,hue)
def bud(g,p,r,c=PALE):
 g.orb(*wpos(p),r*.966,r,r,c,8,5)
def cloud(g,u,h,z,k,sgn,tone):
 def q(x,y,d=0):return u+sgn*k*x,h+k*y,z+k*d
 # Outward-facing C and the thinner returning curl below it.
 def stroke(pts,weight,mat=tone):
  line(g,[q(*p) for p in pts],np.multiply(weight,k),mat,slices=7,n=3)
 stroke([(-.012,-.126),(.001,-.031),(.047,.043),(.126,.073),(.19,.041),(.213,-.017),(.166,-.059),(.12,-.04)],(.059,.058,.052,.025))
 stroke([(-.025,-.08,.004),(-.097,-.042,.021),(-.14,.02,.03),(-.128,.083,.035),(-.073,.102,.048),(-.024,.069,.036),(-.038,.031,.048)],(.055,.045,.025),BRONZE)
 for i,(x,y,r) in enumerate([(-.149,.075,.046),(-.08,.113,.048),(.023,.109,.045),(.102,.118,.056),(.172,.096,.049),(.213,.063,.037)]):
  bud(g,q(x,y,.006+i*.004),r*k,BRONZE if i%3 else PALE)
 bud(g,q(.056,.071,.02),k*.078,tone)
 bud(g,q(.13,-.028,.025),k*.04,PALE)

def crown(site):
 g=site.static
 # The same cast rosette appears in nineteen places. Keep the different
 # sizes, axis directions and spacing without storing the scroll nineteen times.
 def sprig(q):
  cloud(q,0,0,0,1,1,BRONZE)
  for parts in q.parts.values():
   for a in parts:a-=[X,0,Z]
 site.kit('Shahe bronze cloud sprig',sprig)
 def cast(u,y,d,scale,side):
  site.place('Shahe bronze cloud sprig',X+d,y,Z-u,0 if side>0 else pi,scale)

 g.begin('SH-TREE | polished drum, pierced roots and bronze cloud crown')
 # Taper of the pedestal in photos is perspective. The stone has a
 # smooth face, with a narrow rounded edge, not protruding vertical bars.
 n=60;ang=np.arange(n)*2*pi/n
 levels=[(GROUND-.009,.604),(.169,.643),(.204,.649),(2.485,.649),(2.509,.637),(2.514,.55)]
 v=np.concatenate([np.c_[X+r*np.cos(ang),np.full(n,y),Z+r*np.sin(ang)]for y,r in levels])
 i=np.arange(len(v)-n);j=np.where(i%n==n-1,i-n+1,i+1)
 # Ring normals point away from centre.
 f=np.vstack([np.c_[i,i+n,j],np.c_[j,i+n,j+n]])
 g.raw(v,f,'skin:#614139')
 g.disk(X,Z,.55,2.514,'#52332e',n)
 # Bronze roots are a raised part of the trunk. Preserve the triangular
 # opening above them, visible from both sides without a backing panel.
 def ring(h,rx,rz,off):
  t=np.arange(28)*pi/14
  return np.c_[X+rx*np.sign(np.cos(t))*abs(np.cos(t))**.69,np.full(28,h),Z-off+rz*np.sin(t)]
 mesh=np.concatenate([ring(*a) for a in [(2.51,.37,.524,0),(2.578,.353,.498,.005),(2.73,.300,.456,0),
                     (2.803,.282,.397,.01),(2.828,.261,.305,.004),(2.837,.219,.19,0),(2.841,.147,.132,0)]])
 i=np.arange(len(mesh)-28);j=np.where(i%28==27,i-27,i+1)
 g.raw(mesh,np.vstack([np.c_[i,i+28,j],np.c_[j,i+28,j+28]]),BRONZE)
 base=len(mesh)-28
 g.raw(mesh,[(base,base+i+1,base+i) for i in range(1,27)],DARK)
 for s in [-1,1]:
  line(g,[(s*.26,2.783,0),(s*.222,2.912,0),(s*.173,3.018,-.02),(s*.081,3.111,.012),
          (s*-.026,3.102,-.012)],[.142,.116,.089,.065],DARK,12,5)
  line(g,[(s*.234,2.83,.032),(s*.452,2.92,.045),(s*.521,3.019,.047),(s*.424,3.105,.089),
          (s*.086,3.208,.105),(-s*.177,3.188,.092),(-s*.375,3.212,.081)],
          [.105,.085,.059,.04],BRONZE,10,4)
  line(g,[(s*.34,2.89,-.105),(s*.649,2.91,-.166),(s*.814,2.989,-.139),(s*.772,3.121,-.093),
          (s*.445,3.271,-.073),(s*.301,3.292,-.071)], [.082,.074,.057,.045],BRONZE,9,4)
 # The two lines follow the rounded front closely. No rectangular sign.
 class Letters:
  def raw(self,v,f,c):
   a=np.asarray(v).copy()
   a[:,0]=X+.3854-.259*(a[:,1]-2.51)-.44*(a[:,2]-Z)**2
   g.raw(a,f,c)
 for h,txt in [(2.719,'德才兼备'),(2.611,'知行合一')]:
  td_signs.text(Letters(),txt,[X,h,Z],.409,'#bb9466','east')
 # Uneven horizontal tier, long left-hand branch, small rising right
 # return and the two close rails below the topmost cloud.
 line(g,[(-1.638,3.271,.001),(-1.244,3.272,-.031),(-.883,3.284,.031),(-.521,3.201,.097),
         (-.153,3.287,.076),(.172,3.268,.071),(.581,3.218,.108),(1.046,3.249,.064),
         (1.363,3.221,.013),(1.56,3.255,-.006)],[.024,.05,.074,.066,.065,.032],BRONZE,9,4)
 line(g,[(-1.26,3.26,0),(-1.071,3.31,.044),(-.932,3.247,.094),(-.832,3.23,.126),
         (-.677,3.21,.044),(-.58,3.208,.085)], [.04,.061,.065,.029],DARK)
 # Cloud terminals alternate in front of and behind the main branches.
 branches=[
  ([(-1.055,3.29,-.04),(-1.079,3.412,-.02),(-1.31,3.5,-.04),(-1.414,3.583,-.04)],.86,-1),
  ([(-1.053,3.28,.023),(-1.028,3.507,.047),(-.997,3.676,.025),(-.907,3.718,.06)],.94,-1),
  ([(-1.18,3.287,-.092),(-.79,3.378,-.104),(-.706,3.546,-.102),(-.695,3.66,-.115)],.82,1),
  ([(-.52,3.18,.014),(-.363,3.259,.009),(-.409,3.438,-.042),(-.451,3.525,-.051)],.79,-1),
  ([(-.12,3.226,.049),(-.173,3.306,.101),(-.227,3.374,.132),(-.271,3.394,.135)],.75,-1),
  ([(.064,3.264,-.123),(-.127,3.463,-.13),(-.125,3.767,-.13),(-.103,3.875,-.13)],1,1),
  ([(.362,3.229,-.087),(.487,3.292,-.07),(.481,3.655,-.076),(.523,3.792,-.045)],.95,1),
  ([(.018,3.295,.093),(.237,3.41,.112),(.315,3.511,.149),(.293,3.681,.155)],1,-1),
  ([(.902,3.23,-.101),(.905,3.062,-.155),(.763,3.05,-.161),(.738,3.303,-.235),(.787,3.499,-.207)],.89,1),
  ([(.909,3.238,.042),(1.045,3.102,.051),(1.134,3.137,.03),(1.143,3.419,.035),(1.11,3.539,.04)],.83,-1),
  ([(1.368,3.242,.022),(1.359,3.408,.046),(1.283,3.465,.041)],.86,1),
  ([(-.111,3.672,-.098),(-.107,3.826,-.085),(.232,3.844,-.019),(.254,3.925,.006),(.042,3.973,.012),(.024,4.086,.002)],.87,-1),
  ([(.3,3.642,.082),(.211,3.725,.015),(-.106,3.725,.003),(-.173,3.866,.014),(.25,3.892,.016),(.32,3.952,.01)],.91,1)]
 for i,(points,k,d) in enumerate(branches):
  line(g,points,[.055,.047,.039] if i<11 else [.038,.04,.034],BRONZE)
  cast(*points[-1],k,d)
 for side in [-1,1]:
  for i,(u,h,S,D)in enumerate(((1.385,3.267,.751,.04),(.601,3.326,.614,.16),(1.031,3.313,.531,-.143))):
   cast(u*side,h,D,S,side)
   if i==0:
    line(g,[(side*(u+S*a),h+S*b,D+.007)for a,b in [(0,-.07),(.145,-.092),(.235,-.049),(.337,-.06),(.428,-.022)]],[.042,.031,.016,.006],BRONZE,7)
    bud(g,(side*1.567,3.239,D+.018),.048)
 bud(g,(-.089,4.173,.025),.0505)
 # Small plaque on the lower, lake-opposite side. No invented inscription.
 g.box(X-.651,.672,Z,.018,.203,.239,'#7e634a')
 for z in [Z-.092,Z+.092]:
  for y in [.607,.737]:g.orb(X-.662,y,z,.004,.008,.008,'#c8af7d',6,3)

def bench(g):
 # Local +z is front. Yellow timber slats and cast curved ends, rather
 # than the dark bulk seat used elsewhere in the model.
 for i in range(5):
  g.box(0,.438,-.199+i*.099,1.887,.045,.085,'#b78c48' if i%2==0 else '#c39b55')
 for i in range(4):
  g.box(0,.535+.108*i,-.229-.024*i,1.92,.089,.041,'#bc9145' if i%2 else '#c4a05a')
 for a in [-.855,.855]:
  for s in [-1,1]:
   path=[(s*.295,.001,0),(s*.256,.041,0),(s*.121,.259,0),(s*.134,.347,0),(s*.231,.408,0)]
   line(g,path,[.037,.026,.035,.027],IRON,6,3,lambda p:(a,p[1],p[0]))
   g.box(a,.011,s*.271,.089,.023,.087,'#2e3a35')
  g.box(a,.388,0,.069,.06,.494,'#303b38')
  g.beam((a,.388,-.22),(a,.945,-.352),.044,.04,'#2e3a35')
  g.orb(a,.949,-.352,.041,.045,.051,IRON,7,3)
  line(g,[(.158,.437,0),(.22,.555,0),(.136,.642,0),(-.089,.641,0),(-.24,.628,0)],
       [.031,.034,.029],IRON,7,4,lambda p:(a,p[1],p[0]))
  for i in range(4):
   g.orb(a,.535+.108*i,-.207-.024*i,.012,.012,.007,'#41433a',6,3)
def forecourt(s):
 from observed_sh import water_loop
 g=s.static;g.begin('SH-TREE | paving, cast bench ends, uplights, low steps and west path')
 low=rect(STEP_X,108.99,EAST_X,116.37)
 holes=sh.union_all([Point(x,z).buffer(.093,quad_segs=5)for x in [-39.83,-37.85]for z in [111.245,114.115]])
 board=low.difference(holes)
 trim=board.buffer(-.137,join_style='mitre')
 g.poly(trim,GROUND,'tile:#b5b4af')
 g.poly(board.difference(trim),GROUND,'#9f9f95')
 for p in parts(holes):
  x,z=p.centroid.coords[0]
  g.arc(x,z,.081,GROUND+.001,.028,'steel:#8c9290',n=20)
  g.disk(x,z,.068,GROUND-.001,'#e7e1d3',20)
 for (x,z),(u,v)in zip(low.exterior.coords,low.exterior.coords[1:]):
  g.quad((x,GROUND,z),(u,GROUND,v),(u,-.069,v),(x,-.069,z),'#9a988d')
 # Grade changes are estimates. The two steps can be distinguished
 # behind the trunk, as can the short red inserts in the path.
 for x,xx,y in [(STEP_X-.401,STEP_X,.26),(LANDING_X,STEP_X-.401,.365)]:
  g.poly(rect(x,108.994,xx,116.366),y,'tile:#afa99e',y+.037)
  g.flat(xx-.027,112.68,.039,7.281,y+.004,'#d2d0c9')
 def ramp(z,xz,mat):
  z2=xz
  g.quad((WEST_X,.181,z),(WEST_X,.181,z2),(LANDING_X,.365,z2),(LANDING_X,.365,z),mat)
 for i,(a,b) in enumerate([(108.99,110.66),(110.66,110.853),(110.853,114.489),(114.489,114.682),(114.682,116.37)]):
  ramp(a,b,'tile:#b4aca0' if i%2==0 else '#aa7864')
 for z in [108.99,116.37]:
  g.quad((WEST_X,.181,z),(LANDING_X,.365,z),(LANDING_X,-.046,z),(WEST_X,-.046,z),'#948e82')
 g.quad((WEST_X,.181,108.99),(WEST_X,.181,116.37),(WEST_X,-.02,116.37),(WEST_X,-.02,108.99),'#938f85')
 s.kit('South Lake slatted bench',bench)
 for a,z in [(0,109.391),(pi,115.969)]:
  for x in [-38.109,-34.403]:s.place('South Lake slatted bench',x,GROUND,z,a,.966)
  behind=112.68+(z-112.68)*1.845
  # Side landing at the east edge of the winding trail.
  terrace=rect(-45.56,behind-1.138,-44.435,behind+1.138)
  g.poly(terrace,.198,'tile:#aea999',.203)
  s.place('South Lake slatted bench',-45.044,.198,behind,-pi/2,.952)
  s.protect(terrace,'SH-TREE | bench support')
 s.protect(rect(WEST_X,108.99,EAST_X,116.37),'SH-TREE | forecourt',.26)
 outer=Polygon(water_loop()).buffer(4.62,quad_segs=2)
 assert outer.distance(low)>1.41
 for i,(x,z)in enumerate([(-43.75,106.91),(-36.81,105.95),(-40.819,118.481),(-35.185,120.362)]):
  p=Point(x,z)
  if outer.distance(p)<1.18 or ground_mask(s).distance(p)<.91:continue
  s.place('Way tree',x,.054,z,i*1.564,1.182+.123*sin(4*i))
  s.protect(p.buffer(1.6,quad_segs=4),'SH-TREE | west shore grove')
  for k in range(6):
   ang=k*pi/3
   s.place('Tuft',x+1.03*cos(ang),.03,z+.974*sin(ang),ang*.91,.863)
def road(s):
 g=s.static;g.begin('SH-STONE | north approach, tree surrounds, lamp and road crossing')
 from observed_stone import rebuild
 rebuild(s)
 g.begin('SH-STONE | north approach, tree surrounds, lamp and road crossing')
 # Outer part of the original terrace is at .1085, not .137.
 # Join the north pavement on the same bearing as its outer edge.
 def edge(x):return 38.5672-(x-319.87)*5.1/265.2
 x0,x1=315.515,324.225
 plaza=Polygon([(x0,edge(x0)-.078),(x1,edge(x1)-.078),(x1,48.101),(x0,48.101)])
 tree=(317.70,42.02)
 slot=rect(tree[0]-.65,tree[1]-.65,tree[0]+.65,tree[1]+.65)
 entry=plaza.difference(slot)
 def deck(p,col):
  for geom in parts(p):
   uv,f=tri(geom);level=.109+(48.101-uv[:,1])*.002
   g.raw(np.c_[uv[:,0],level,uv[:,1]],f[:,::-1],col)
 rim=entry.buffer(-.161,join_style='mitre')
 deck(rim,'tile:#c1b6a5');deck(entry.difference(rim),'#b1a38f')
 for path in [*entry.interiors,entry.exterior]:
  for (x,z),(x2,z2) in zip(path.coords,path.coords[1:]):
   g.quad((x,.109+(48.101-z)*.002,z),(x2,.109+(48.101-z2)*.002,z2),
          (x2,-.072,z2),(x,-.072,z),'#a5937e')
 g.poly(slot,.087,'#6b5b49')
 assert min(np.linalg.norm(s.treeXY-tree,axis=1))<.004
 s.protect(entry,'SH-STONE | from sidewalk to monument',.12)
 # Move the existing group, not only the pole mesh. Keep both inventories current.
 old=np.array([321.,39.26]);x,z=314.786,39.245
 P=s.places['Street standard']
 near=[j for j,(a,y,b,*_) in enumerate(P)if np.linalg.norm([a-old[0],b-old[1]])<.02]
 assert len(near)==1,near
 k=near[0];a,y,b,ang,scale=P[k];P[k]=(x,y,z,ang,scale)
 s.lamps=[(x,z) if abs(A-a)+abs(B-b)<.001 else (A,B) for A,B in s.lamps]
 meta=next(n for n in s.notes if 'standardLampPositions' in n)
 meta['standardLampPositions']=[[round(i,2),round(j,2)] for i,j in s.lamps]
 s.protect(Point(x,z).buffer(.49,quad_segs=4),'SH-STONE | side lamp')
 s.place('Twin bins',312.56,.081,38.261,pi-.0192,.879)
 # White stripes on the road, with the same angle as the curb.
 for j in range(11):
  z0=27.418+.677*j
  def q(dx,dz):return (315.75+dx+dz*.01923,.133,z0-.01923*dx+dz)
  g.quad(q(-1.761,0),q(-1.761,.382),q(1.761,.382),q(1.761,0),'#e7e6da')
 for x,z in [(313.311,46.441),(326.33,45.312)]:
  s.place('Way tree',x,.037,z,1.523*(x-311),1.071)
  s.protect(Point(x,z).buffer(1.314),'SH-STONE | edge trees')
  for j in range(6):
   a=.069+j*pi/3;s.place('Tuft',x+.98*cos(a),.027,z+sin(a),a,.812)
 s.notes.append(dict(section='Motto stone',source='evidence/observed-motto.json',
  formerLamp=old.tolist(),lamp=[314.786,39.245],protectedTrunk=list(tree),approachArea=round(entry.area,3)))
def build(s):
 if s.key!='shahe':return []
 tag='SH-TREE | former bare loops, vertical strips, seat blocks and pad'
 s.edit({53,68},lambda i,t,l,h,c:within(l,h,(-42.01,108.88,-35.67,116.47)),tag)
 count={v['mat']:v['removed']for v in s.strip if v['tag']==tag}
 assert count=={53:758,68:17746},count
 forecourt(s);crown(s);road(s)
 s.notes.append(dict(section='Motto Tree',source='evidence/observed-motto.json',heights=[GROUND,2.514,4.223],
                      xz=[X,Z],removed=count))
 shots=[
 ('SH-TREE','树根下的校训','front',[-38.833,2.251,112.678],[-32.72,1.64,112.54],46,'front',
  '从湖边看向西侧，树根中央有透空的小孔，下面是两行校训。深棕色柱面是平滑的。'),
 ('SH-TREE','祥云和果实','curls',[-38.84,3.425,112.71],[-35.86,3.468,111.483],44,'campus',
  '树冠两端低，中间高。转到斜侧面能看到前后两层云头，还有盘绕的小枝。'),
 ('SH-TREE','树后两级台阶','back',[-38.84,2.217,112.68],[-44.811,1.688,112.55],47,'back',
  '从树林一侧朝东看，石柱下方有小铭牌。跨过两级台阶，可以沿着铺地走到湖边。'),
 ('SH-STONE','沙河馆外的校训石','stone',[319.87,1.144,50.42],[321.04,1.586,31.82],40,'stone',
  '石台北面是沙航中街，北侧人行道与广场相接。沿街的树池和路灯在校训石两侧。'),
 ('SH-STONE','从右向左读校训','script',[319.87,1.132,49.929],[319.325,1.41,45.468],36,'day',
  '站在石台北面，从右至左依次读四列。红色嵌板上是“德才兼备，知行合一”，右上角的小字是“北航校训”。'),
 ('SH-STONE','从上方看石台与展区','approach',[319.23,.41,44.622],[328.7,22.41,31.65],53,'stone',
  '石台另一侧是沙河馆的室外展区。斑马线和路灯位置按全景估读，通行请看现场指引。')]
 return [dict(id=id,title=t,code='refine-obs-motto-'+k,target=u,eye=v,fov=f,aspect=1.29,
         url=SRC[url]['url'],sourceTitle=SRC[url]['title'],description=txt)
         for id,t,k,u,v,f,url,txt in shots]
def catalog(byid,add,ref,pose):
 b=byid['SH-TREE']
 b.update(top=4.223,facade='棕色圆柱上方是中间镂空的树根和两行小字。枝干向两侧散开，枝头有卷云和果实。',
          position='南湖西岸，正面朝东。从南侧临湖平台往西北看，在林间的铺地上。',
          limits='位置按校图与两期照片估计。树冠背面、颜色、地灯及台阶高度按图近似，铭牌没有复原文字。')
 a=byid['SH-STONE']
 for k in ('record','carving'):
  code='SH.MOTTO.'+k.upper()
  src=SRC[k];ref(code,src['title'],src['url'],src['observation'],src['view']);a['sourceIds'].append(code)
 a.update(facade='花岗岩顶端有两道起伏，右边略高，下面是整块长方形石台。校训用四列竖排刻在红色嵌板上，从右向左读。',
          limits='校图和全景可辨认相对位置。石纹、字形和落点按照片近似，左下角未辨清的落款省略。树池、路口和斑马线的具体尺寸为估计，通行按现场指引。')
