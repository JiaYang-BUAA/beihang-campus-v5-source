"""Xueyuan sculpture court, library path and sports forecourt.
Heights use the model's local datums. Only the recorded views and the supplied
campus descriptions constrain shape. Details at the back are approximations.
"""
from sitekit import *
from scipy.interpolate import CubicSpline,PchipInterpolator
from shapely import affinity
from functools import lru_cache

XCB='https://xcb.buaa.edu.cn/info/1032/'
SINA='https://k.sina.com.cn/article_3160452480_pbc60ad80001009bmx.html'
PAPER='https://www.thepaper.cn/newsDetail_forward_2540993'
CREDITS={'MING':XCB+'1284.htm','FIT':XCB+'1302.htm','WHEEL':XCB+'1303.htm',
 'BELL':XCB+'1283.htm','POD':SINA,'ORBIT':SINA,'GLOBE':SINA}
NAMES={'MING':'载人航天精神雕塑《铭》','FIT':'花岗岩雕塑《契合》','WHEEL':'时代轮',
       'BELL':'世纪之声','POD':'神舟返回舱模型','ORBIT':'星轨雕塑','GLOBE':'托球雕塑'}
FRAMES={'MING':(117.65,.05,-185.93,0.),'WHEEL':(437.97,.368,180.34,2.71),
 'FIT':(437.49,.368,104.47,.23),'ORBIT':(165.73,.686,57.55,pi),
 'GLOBE':(206.,.686,57.56,pi),'POD':(399.44,5.264,121.18,pi),'BELL':(374.32,5.27,121.88,pi)}
# Filter by triangle bounds, in the immutable pre-site model. Keep the shared
# paving, landscape, original black plinths and all unmodified surroundings.
BANDS={
 'MING':(2.581,.89,-.09,4.63,{59:678,65:138}),
 'WHEEL':(1.51,1.251,.324,2.94,{59:1304,64:1760,65:2208}),
 'FIT':(1.182,1.148,.324,2.82,{59:5340}),
 'ORBIT':(1.705,1.081,.648,5.22,{64:3800}),
 'GLOBE':(1.699,1.08,.677,5.35,{64:3780})
}
def retire(site):
 def inspect(im,t,lo,hi,mid):
  drop=np.zeros(len(t),bool)
  for k,(dx,dz,y,Y,mats) in BANDS.items():
   if im not in mats:continue
   x,_,z,_=FRAMES[k]
   ok=(lo[:,0]>=x-dx)&(hi[:,0]<=x+dx)&(lo[:,2]>=z-dz)&(hi[:,2]<=z+dz)&(lo[:,1]>=y)&(hi[:,1]<=Y)
   if ok.any():
    counts[k][im]+=int(ok.sum());drop|=ok
  return drop
 counts={k:Counter() for k in BANDS}
 site.edit({59,64,65},inspect,'XY artworks | replaced isolated bronze, stone, steel and plinths')
 for k,c in counts.items():
  assert dict(c)==BANDS[k][-1],(k,dict(c),BANDS[k][-1],counts)
 return {k:sum(c.values()) for k,c in counts.items()}

def unit(a):
 a=np.asarray(a,dtype='d');return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def orient(yaw):
 c,t=cos(yaw),sin(yaw)
 return np.array([[c,0,t],[0,1.,0],[-t,0,c]])

class Studio(Geometry):
 def __init__(self,g,key):
  super().__init__('xueyuan')
  self.host=g;self.tag=key
  x,y,z,yaw=FRAMES[key]
  self.point=np.array([x,y,z]);self.axes=orient(yaw)
  g.begin('Xueyuan | '+NAMES[key])
 def xyz(self,v):
  return np.asarray(v,dtype='d')@self.axes+self.point
 def raw(self,v,f,mat):
  self.host.raw(self.xyz(v),f,mat)
 def surface(self,grid,mat,loop=False,invert=False):
  q=np.asarray(grid,'d');n,m,k=q.shape
  assert k==3
  ix=np.arange((n-1)*m).reshape(-1,m)
  j=np.roll(ix,-1,axis=1)
  if not loop:ix=ix[:,:-1];j=j[:,:-1]
  f=np.stack([ix,j,j+m,ix,j+m,ix+m],axis=-1).reshape(-1,3)
  self.raw(q.reshape(-1,3),f[:,::-1] if invert else f,mat)
 def relief(self,shape,z,depth,front,side=None):
  for p in parts(shape):
   v,f=tri(p)
   if not len(f):continue
   edge=np.c_[v,np.full(len(v),z)]
   self.raw(edge,f,front)
   if not depth:continue
   self.raw(edge-[0,0,depth],f[:,::-1],front)
   for r in rings(p):
    a=np.c_[r,np.full(len(r),z)]
    self.surface([a,a-[0,0,depth]],side or front,True)
 def round(self,p,r,c,n=22,m=13):
  self.orb(*p,*r,c,n,m)
 def tour(self,code,title,target,eye,fov,note,aspect=1.29):
  return dict(id='XY-'+self.tag,title=title,code='refine-obs-art-'+code,
              target=self.xyz(target).round(4).tolist(),eye=self.xyz(eye).round(4).tolist(),
              fov=fov,aspect=aspect,description=note,url=CREDITS[self.tag])
 def band(self,points,rx,ry,col,depth=(0.,0.,1.),sides=14):
  p=np.asarray(points,'d')
  v=unit(np.gradient(p,axis=0))
  a=unit(np.cross(v,depth));b=unit(np.cross(a,v))
  u=np.arange(sides)[None,:,None]*2*pi/sides
  grid=p[:,None,:]+a[:,None,:]*np.asarray(rx).reshape(-1,1,1)*np.cos(u)+b[:,None,:]*np.asarray(ry).reshape(-1,1,1)*np.sin(u)
  self.surface(grid,col,True)
  for i in [0,-1]:
   f=np.stack([np.zeros(sides-2),np.arange(1,sides-1),np.arange(2,sides)],axis=1)
   self.raw(grid[i],f if i==0 else f[:,::-1],col)

def label(g,string,origin,w,col,direction='south'):
 td_signs.text(g,string,origin,w,col,direction)

def _ming(g):
 # Photographs show the curved strip spanning an uninterrupted pedestrian
 # path. The pillar sits beside it, on a rebated granite plinth.
 ST='granite:#c5b9a4';LIGHT='granite:#d4c9b6';DARK='granite:#ab9e87'
 BW='patina:#644936'
 for y,ht,w,d,col in [(-.068,.241,1.426,1.302,DARK),(.084,.067,1.409,1.291,LIGHT),
   (.154,.079,1.312,1.211,ST),(.538,.716,1.225,1.119,ST),(.913,.053,1.319,1.208,LIGHT),
   (.961,.066,1.367,1.252,LIGHT),(1.023,.065,1.254,1.151,DARK),(2.082,2.084,1.157,1.064,ST),
   (3.136,.062,1.177,1.083,LIGHT)]:
  g.box(1.52,y,0,w,ht,d,col)
 g.box(1.52,2.673,0,1.162,.017,1.069,DARK)
 # The plaque is on the inner reveal. Deliberately no made-up alumni list.
 g.box(.929,2.064,0,.052,.99,.756,'patina:#514139')
 g.box(.892,2.064,0,.027,.93,.703,'patina:#98754c')
 for z in [-.325,.325]:
  for y in [1.636,2.493]:g.round([.873,y,z],[.013,.016,.016],'#d0af7b',9,5)
 label(g,'飞天梦圆',(.875,2.294,0),.533,'#47382a','west')
 label(g,'立铭以志',(.875,2.117,0),.509,'#513d28','west')
 for i in range(5):g.box(.875,1.951-.058*i,0,.009,.013,.46 if i<4 else .27,'#634d35')
 # A bronze harp with a broad heel and a returning, upwards flared tail.
 spine=np.array([[-1.628,-.183],[-1.595,.66],[-1.587,1.575],[-1.56,2.32],[-1.56,3.21],
   [-1.45,3.787],[-1.202,4.08],[-.875,4.226],[-.44,4.193],[.086,3.96],[.644,3.54],
   [1.104,3.316],[1.53,3.318],[1.924,3.579]])
 ts=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(spine,axis=0),axis=1))]
 curve=CubicSpline(ts,spine,bc_type='natural')
 step=np.linspace(0,ts[-1],91);cap=curve(step);dir=unit(curve(step,1))
 w=PchipInterpolator(ts,[.463,.443,.397,.376,.337,.307,.255,.226,.195,.157,.123,.112,.122,.216])(step)
 # The main faces are nearly flat so the recessed seals can sit flush on both.
 side=np.c_[-dir[:,1],dir[:,0]]*w[:,None]
 outline=Polygon(np.vstack((cap+side,(cap-side)[::-1])))
 assert outline.is_valid
 g.relief(outline,.371,.742,BW,'patina:#60422e')
 for face in (-1,1):
  for j,(word,x,y) in enumerate([('吃苦',-1.575,3.231),('战斗',-1.557,2.511),('攻关',-1.569,1.687),('奉献',-1.622,.839)]):
   pad=.221 if j>0 else .197;span=pad*1.23
   p=rect(x-pad+.056,y-span+.056,x+pad-.056,y+span-.056).buffer(.056,quad_segs=4)
   if j in (0,3):p=affinity.scale(Point(x,y).buffer(pad,quad_segs=13),1.,1.24)
   edge='patina:#997452' if j%2 else 'patina:#3c3024'
   g.relief(p.difference(p.buffer(-.019)),face*.391,.022*face,edge)
   g.relief(p.buffer(-.022),face*.377,.01*face,'patina:#463423' if j%2 else 'patina:#775839')
   for k,ch in enumerate(word):
    label(g,ch,(x,y+.109-.218*k,face*.386),.203 if j else .196,edge,'south' if face>0 else 'north')
 # Continuous pavers on shallow bedding, ending at the actual pavement.
 curve=CubicSpline([0,1,2,3,4,5],[[-.11,-2.21],[-.15,-1.31],[-.17,.25],[-.418,2.437],[-1.762,4.513],[-4.73,6.784]],axis=0,bc_type='natural')
 p=curve(np.linspace(0,5,121));arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 def at(u):return np.array([np.interp(u,arc,p[:,i])for i in (0,1)])
 def cross(u):
  t=at(u+.03)-at(u-.03);return unit([t[1],-t[0]])*.809
 line=LineString(p)
 g.poly(line.buffer(.823,cap_style='flat'),-.043,'walk:#827466',.163)
 for i,u in enumerate(np.linspace(0.,arc[-1],16)[:-1]):
  end=u+arc[-1]/15;gap=.062
  l=at(u);r=at(end-gap);n=cross(u);m=cross(end-gap)
  slab=Polygon([l-n,l+n,r+m,r-m])
  g.poly(slab,-.003,'walk:'+['#998f84','#928677','#aa9f91','#918b84'][i%4],.056)
  if i<14:
   for j in range(13):
    c=at(end-gap*.5)+m*(j-6)/6.6
    g.round((c[0],-.038,c[1]),(.048,.021,.026),['#d5c3af','#a6a497','#b5a384'][j%3],5,3)
 # The flat photographic light posts stand back from the walking line.
 for x,z in ((-3.34,-.73),(3.07,1.98)):
  g.box(x,.201,z,.108,.677,.11,'#394047')
  g.box(x,.451,z,.126,.114,.129,'#d7d6c9')
  g.box(x,.525,z,.134,.039,.137,'#494842')
 return [
  g.tour('ming','穿过《铭》的弯曲石径',[0.,2.,0.],[3.819,2.084,6.618],41,
   '从石径南侧看，弧形铜带位于左手，右边是花岗岩柱。四方印中的字按校方释文重排，原作印篆和柱上名单未逐字复刻。'),
  g.tour('seals','铜带两面的四方印',[-1.486,2.054,.174],[-3.082,2.071,3.494],51,
   '铜带正反两面各有四方印，印文分别为吃苦、战斗、攻关、奉献。手边这排浅石块从铜带与石柱之间穿过。'),
  g.tour('tablet','石柱内侧的铜牌',[1.025,1.989,-.032],[-.739,2.067,1.319],48,
   '石柱靠石径的一面嵌着铜牌，记载参与载人航天工程的北航校友。题名按常用字形简示，姓名未补写。')]


def _wheel(g):
 # A tilted lens with a through bore. Separate dark radial ribs support the
 # raised digits. The irregular sheet boundaries follow the reference photo.
 g.box(0,.212,0,.915,.449,.684,'#833f32')
 g.box(0,.459,0,.934,.073,.702,'patina:#915242')
 g.box(0,.222,.352,.389,.213,.032,'patina:#765132')
 g.box(0,.223,.375,.347,.178,.018,'#b0955d')
 label(g,'时代轮',(0,.228,.389),.272,'#4b351f')
 V='glint:#afaead';W='glint:#b9bab5';I='patina:#493227';R='patina:#83523a'
 T='#c6bda0'
 # Polar dimensions. Angle is viewed from the digit face of the sculpture.
 h=1.47;lean=.087
 def uv(t,r,depth):
  t=np.radians(t);x=np.cos(t)*r;y=np.sin(t)*r
  return np.stack((x,y*cos(lean)-depth*sin(lean)+h,y*sin(lean)+depth*cos(lean)),axis=-1)
 def face(r):return .073+.234*np.sqrt(np.maximum(0,1-r*r))
 def ring(a,b,r,m):
  angles=np.linspace(0.,360.,65)
  g.surface([uv(angles,r,q)for q in (a,b)],m)
 ring(-.307,.307,.123,'#413a33')
 ring(-.041,.041,.983,I)
 for sign in (1,-1):
  a=np.linspace(0.,360.,65)
  g.surface([uv(a,r,sign*y)for r,y in ((.123,.307),(.134,.313),(.166,.31),(.173,.289))],W)
  g.surface([uv(a,r,sign*y)for r,y in ((.125,.259),(.211,.257),(.469,.186),(.78,.112),(.985,.032))],I)
  # Sheets have distinct jagged edges, folded over the recessed back plate.
  sheets=[
   ([-166,-166,-168,-165,-165,-165,-177,-171,-177,-174,-178,-171,-182,-176],
    [-85,-98,-101,-95,-100,-95,-97,-88,-97,-95,-95,-94,-100,-95]),
   ([133,118,117,124,122,127,119,123,119,126,124,130,126,128],
    [192,190,188,191,185,187,178,183,177,181,177,184,174,182]),
   ([34,43,30,51,55,49,62,56,62,56,57,47,52,55],
    [72,76,70,73,79,71,71,75,73,76,75,77,73,77]),
   ([8,4,6,12,9,18,14,12,15,23,18,17,19,14],
    [51,42,25,30,33,26,25,31,30,24,35,38,32,39]),
   ([-59,-69,-60,-64,-54,-53,-48,-46,-58,-49,-53,-46,-54,-58],
    [-41,-47,-39,-38,-44,-37,-33,-29,-38,-28,-28,-27,-25,-20]),
   ([-90,-87,-79,-82,-73,-79,-73,-67,-76,-78,-69,-71,-69,-70],
    [-68,-57,-69,-56,-62,-65,-59,-52,-64,-56,-61,-58,-54,-61])]
  # Ensure neighbouring sectors never cross even for the hidden inner edges.
  radii=np.array([.16,.205,.284,.37,.469,.566,.621,.701,.754,.828,.879,.923,.957,.999])
  pairs=np.array(sheets,dtype='d')
  pairs[0]+=360;pairs=pairs[[1,0,5,4,3,2]]
  pairs[2:5]+=360;pairs[-1]+=360
  for idx in range(len(pairs)):
   end=pairs[idx,1];nxt=pairs[(idx+1)%len(pairs),0]+(360 if idx==len(pairs)-1 else 0)
   bad=np.maximum(0.,end-nxt+1.15)*.5
   end-=bad;pairs[(idx+1)%len(pairs),0]+=bad
  for idx,(l,t) in enumerate(pairs):
   assert (t-l>0.).all(),(idx,t-l)
   steps=max(4,int(max(t-l)/4.37))
   theta=l[:,None]+(t-l)[:,None]*np.linspace(0,1,steps+1)
   r=radii[:,None]
   y=face(r)+.004*np.sin(np.radians(theta*7)+r*2.37)+.0018*np.cos(np.radians(theta*20)+r*11)
   grid=uv(theta,r,y*sign)
   g.surface(grid,V if idx%2 else W,invert=sign>0)
   low=uv(theta,r,(y-.063)*sign)
   for a,b in ((grid[:,0],low[:,0]),(grid[:,-1],low[:,-1]),(grid[0],low[0]),(grid[-1],low[-1])):
    g.surface([a,b],'glint:#75716b')
   for ang in np.arange(135,266,17):
    k=(l<ang-1)&(t>ang+1)
    if k.sum()<3:continue
    for rr in np.split(radii[k],np.where(np.diff(np.flatnonzero(k))>1)[0]+1):
     if len(rr)>2:g.surface([uv(ang+q,rr,(face(rr)+.007)*sign) for q in [-.19,.19]],'#746858')
  # In the image the sheet overlaps the *ends* of several channels. Keep the
  # digits below that surface and visible only where a channel remains open.
  for j,ang in enumerate((82.,90.,98.,106.,114.,63.,49.,38.,8.,-3.,-14.,-24.,-43.,-58.,-68.,-79.,-88.)):
   width=2.43 if 78<ang<119 else 3.14
   depth=.026+.013*(j%3)
   rr=np.linspace(.159,.976,13)
   u=np.where(rr<.28,1.22,1.)*width
   for v in (-1,1):
    theta=ang+v*u
    g.surface([uv(theta,rr,(face(rr)-k)*sign) for k in (depth,depth+.053)],I)
   g.surface([uv(ang+v*u,rr,(face(rr)-depth)*sign) for v in (-1,1)],R if j%3 else '#504741')
   for j2,rad in enumerate((.231,.323,.428,.545,.682,.813,.924)):
    # Each numeral lies on the bowed local face, tangent to the radial rib.
    hh=.043*rad+.016;ww=min(hh*.57,rad*math.radians(width)*.82)
    def vertex(dx,dy):
     rd=rad+dy*hh;t=ang+sign*dx*ww/rad*180/pi
     return uv(t,rd,(face(rd)-depth+.012)*sign)
    if (j*7+j2+sign)%3==0:
     g.quad(vertex(-.23,-1),vertex(.24,-1),vertex(.24,1),vertex(-.23,1),T)
     g.quad(vertex(-.23,.53),vertex(-.77,.19),vertex(-.77,.56),vertex(-.23,1.),T)
    else:
     loop=[(-.54,1.),(.54,1.),(1.,.68),(1.,-.68),(.54,-1.),(-.54,-1.),(-1.,-.68),(-1.,.68)]
     g.surface([[vertex(x*k,y*v) for x,y in loop] for k,v in [(1,1),(.49,.675)]],T,True)
 # Narrow exposed outer joint between both skins.
 ring(-.083,.083,.998,V)
 return [
  g.tour('wheel','时代轮 · 弧面与缺口',[0,1.414,0],[-.312,1.865,3.715],44,
   '轮体直径按校方记载取两米。外层钢板微凸，缺口处能看到深浅不同的铜铁条和数字。中央留有贯通的圆孔，板缝按照片近似。'),
  g.tour('binary','数字与放射状肋条',[.192,1.835,.23],[1.378,2.15,1.677],47,
   '数字顺着弧面向圆心收小。轮面有微小倾角，背面的分块方式和朝向按正面照片推测。')]


def _fit(g):
 # Fit the shoulder, crown and two elliptical recesses to the two available
 # front elevations. The unobserved back is deliberately kept continuous.
 from scipy.spatial import cKDTree
 def groove(x,y,points):
  pts=np.array(points,'d')
  t=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
  spl=CubicSpline(t,pts,bc_type='natural')
  sample=np.linspace(0,t[-1],310)
  return cKDTree(spl(sample)).query(np.c_[x.ravel(),y.ravel()],workers=1)[0].reshape(x.shape)
 g.box(0,.104,0,1.36,.219,1.13,'granite:#b9ada0')
 g.box(0,.217,0,1.29,.017,1.06,'granite:#c5bcb1')
 z0=.225
 y=np.linspace(0.,2.2,77)
 table=np.array([
  [0.,-.343,.394,.334],[.042,-.39,.437,.368],[.26,-.469,.486,.421],
  [.552,-.525,.547,.504],[.856,-.57,.567,.535],[1.043,-.558,.521,.479],
  [1.235,-.551,.511,.455],[1.424,-.49,.459,.419],[1.535,-.437,.451,.377],
  [1.665,-.328,.39,.364],[1.803,-.214,.362,.344],[1.984,-.222,.341,.335],
  [2.141,-.248,.331,.305],[2.19,-.231,.314,.287],[2.2,-.218,.301,.268]])
 l,r,d=PchipInterpolator(table[:,0],table[:,1:],axis=0)(y).T
 a=(np.arange(96)/96*2*pi)[None,:]
 rx=np.sin(a);rz=np.cos(a)
 xx=((l+r)*.5)[:,None]+((r-l)*.5)[:,None]*rx
 yy=y[:,None]+np.zeros_like(xx)
 zz=d[:,None]*rz
 upper=np.clip((yy-1.474)/.676,0.,1.)
 yy+=upper**2*(.164*xx-.048)
 # Photo survey frame, scaled from the catalogue's 2.20 m overall height.
 x=xx*218+259;v=594-yy*218
 face=np.clip(rz*2.35,0.,1.)
 cut=np.zeros_like(x)
 for u,w,rad,deep in [
   (304.,195.,32.,.139),(202.,245.,19.,.078),(200.,405.,24.,.106),
   (252.,448.,39.,.088),(366.,301.,34.,.092)]:
  q=((x-u)/rad)**2+((v-w)/(rad*.98))**2
  cut+=deep*np.maximum(0.,1-q)**.78
 for p,width,depth in [
  ([(199,232),(215,273),(248,301),(290,289),(317,250),(327,216)],9.7,.105),
  ([(275,204),(301,211),(329,214)],7.,.087),
  ([(188,316),(213,350),(221,378),(210,405),(193,425),(213,448),(254,476),(280,451),(304,419),(308,461)],10.,.087),
  ([(339,244),(332,281),(349,312),(379,319)],8.,.071),
  ([(219,174),(246,221),(234,267)],15.,.137)]:
  height=groove(x,v,p)
  cut+=np.exp(-(height/(width*1.19))**2)*depth
  cut-=np.exp(-((height-1.96*width)/width)**2)*.012
 zz+=face*(.081*np.exp(-((x-256)/64)**2-((v-365)/72)**2)-np.minimum(cut,.234))
 # Roll the crown slightly into the rear and ease the outer edge.
 zz-=upper**1.7*.077
 grid=np.stack((xx,yy+z0,zz),axis=2)
 g.surface(grid,'carved:#cbc3b3',True)
 for end in (0,-1):
  cap=grid[end];ct=np.mean(cap,axis=0)
  g.raw(np.vstack([ct,cap]),[[0,i+1,(i+1)%len(cap)+1]for i in range(len(cap))],'carved:#cbc3b3')
 # A compact ground lamp and grass edging are visible behind the stone.
 g.box(.98,.172,-.89,.15,.367,.172,'#41453f')
 g.box(.98,.351,-.864,.167,.092,.164,'#585d58')
 g.box(.98,.358,-.775,.118,.037,.02,'#ebead6')
 return [
  g.tour('fit','契合 · 花岗岩的弧面',[0,1.267,.026],[-.369,1.454,3.347],46,
  '雕塑位于新主楼东北侧花园。依两张实景图核对石身外缘与凹面，主体高度取 2.2 米。背侧起伏和凹槽深度为估计。'),
  g.tour('fit-crown','凹面和石材纹理',[.046,1.701,.189],[1.36,1.895,2.28],37,
  '上部石唇嵌在弧面里，边缘向下绕回。按照片可见的轮廓和明暗推定凿痕，背面细节待核。')]

def _bell(g):
 # The primary (north) inscription is already present. The south face in
 # the archived model has no glyphs. Fit a second relief to its true profile.
 scale=3.1/6.134
 class Relief:
  def raw(self,v,f,col):
   x,y=np.asarray(v)[:,:2].T
   t=np.clip((y-.62)/2.79,0,1);rx=1.-.19*t;rz=.88-.132*t
   z=rz*np.sqrt(np.maximum(.016,1-((x-.17-.01*t)/rx)**2))
   pts=np.c_[x,y,-z-.032]*scale
   g.raw(pts,f[:,::-1],col)
   edges=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
   _,ix,count=np.unique(np.sort(edges,axis=1),axis=0,return_index=True,return_counts=True)
   u,v=edges[ix[count==1]].T
   back=pts+[0,0,.026]
   m=np.stack((pts[u],back[u],back[v],pts[v]),axis=1)
   g.raw(m.reshape(-1,3),(np.arange(len(m))[:,None]*4+[0,1,2,0,2,3]).reshape(-1,3),'#573825')
 # Coordinates in the original bell casting, looking at the south from the
 # garden. The text direction here is reversed by the local yaw of pi.
 for cx,chars in ((-.10,'德才兼备'),(.413,'知行合一')):
  for i,ch in enumerate(chars):label(Relief(),ch,(cx,3.057-.593*i,0),.421,'patina:#ad835b','north')
 for y in (.12,.619):
  angles=np.linspace(-1.52,1.53,36)
  r=1.118-.093*y
  p=np.c_[.19+r*np.sin(angles),np.full(len(angles),y),.003-(r-.128)*np.cos(angles)]*scale
  for a,b in zip(p,p[1:]):g.pipe(a,b,.009,'#765643',6)
 for j in range(19):
  def point(a,y):
   r=1.123-.093*y;return np.array([.19+r*sin(a),y,.003-(r-.125)*cos(a)])*scale
  a=-1.381+.153*j
  for angle in (a,a+.065):
   pts=[point(angle-.038,.247),point(angle+.027,.362),point(angle-.038,.494)]
   for p,q in zip(pts,pts[1:]):g.pipe(p,q,.0073,'patina:#8d6748',5)
 g.post(.072,0,-.063,.026,.483,'patina:#574132',32)
 for x in (-.93,.91):g.box(x,-.025,.114,.289,.074,.299,'#4b372a')
 for x,z in ((-1.6,.976),(1.61,.931)):
  g.box(x,.173,z,.156,.461,.116,'#4d514f')
  g.box(x,.382,z,.172,.077,.136,'#444943')
  g.box(x,.335,z+.064,.12,.053,.022,'#dcd9be')
 return [
  g.tour('bell','世纪之声 · 校训一侧',[0,1.479,0],[1.177,1.71,-4.913],43,
    '钟壁两侧分别呈现校训和办学理念。南面补齐校训与下缘纹饰，以常用字形示意大篆铭文。'),
  g.tour('cloud','锻铜钟的镂空云纹',[0,2.35,.047],[1.186,2.546,2.86],37,
    '会议中心上方的大平台上，锻铜钟的顶端有镂空云纹，钟体高约 3.1 米。近旁草地嵌着石径和庭灯。')]

def _pod(g):
 for a in np.linspace(0,2*pi,6,endpoint=False):
  g.post(1.3*cos(a),1.3*sin(a),-.054,.022,.081,'#525553',10)
 g.box(0,-.024,1.42,.724,.064,.093,'patina:#6c522e')
 # The metallic can has small perimeter fasteners, a raised octagonal collar
 # at the upper joint, and paired narrow vents on the lower right.
 for j in range(30):
  a=j*2*pi/30
  for y,r in ((.635,1.24),(2.414,.626)):
   g.round((r*cos(a),y,r*sin(a)),(.011,.011,.012),'#6c716a',6,4)
 for angle in np.linspace(0,2*pi,7,endpoint=False):
  p=(.192*cos(angle),1.68+.191*sin(angle),1.118-.035*sin(angle))
  g.round(p,(.010,.01,.011),'#606662',7,4)
 g.box(1.416,.145,1.076,.154,.387,.155,'#565854')
 g.box(1.416,.35,1.076,.175,.093,.168,'#3e4443')
 g.box(1.416,.334,1.166,.118,.041,.018,'#eae7cf')
 return [g.tour('pod','返回舱的舷窗与支腿',[0,1.306,.103],[.446,1.577,4.986],42,
   '新主楼平台上能看到返回舱模型。小圆舷窗下方是金色星形标志，舱身下端有小孔，旁边是矮庭灯和低绿篱。')]


def _strip(g,pts,w,d,c,n=48,sides=16):
 p=np.asarray(pts,dtype='d')
 dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 t=np.linspace(0.,dist[-1],n)
 q=CubicSpline(dist,p,axis=0,bc_type='natural')(t)
 def extent(v):
  return PchipInterpolator(dist,v)(t) if len(np.atleast_1d(v))>1 else v
 g.band(q,extent(w),extent(d),c,sides=sides)

def _globe(g):
 # In the reference the ball is suspended on a thin post, within a wide
 # steel palm. Four fingers fan out above the swept heel. There is a real
 # gap between the thumb, the sphere and the lower face of the hand.
 P='glint:#b6b9b4';D='glint:#737774';page='glint:#999c99'
 g.post(0,0,-.015,.164,.753,D,36)
 for j,angle in enumerate((-.158,.243,-.304)):
  base=.166+j*.209
  M=orient(angle)
  for y,t,w,d,col in [(0,.029,1.78,1.052,D),(.187,.032,1.78,1.052,P),(.094,.161,1.692,.975,page)]:
   g.raw(np.array([[x*w,y+base+u*t,z*d]for x in (-.5,.5)for u in(-.5,.5)for z in (-.5,.5)])@M,
         [[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]],col)
  for y in [base+.044,base+.079,base+.116,base+.151]:
   for z in (-.493,.493):g.beam(np.array([-.803,y,z])@M,np.array([.803,y,z])@M,.012,.011,'#535958')
  g.pipe(np.array([-.845,base+.094,-.507])@M,np.array([-.845,base+.094,.507])@M,.098,P,14)
 g.post(0.,0.,.754,.861,.486,D,30)
 g.post(0.,0.,.858,.96,.337,P,30)
 _strip(g,[(-.12,.88,0),(-.4,1.333,-.023),(-.644,1.935,-.069),(-.661,2.453,-.093),
           (-.51,2.89,-.05),(-.244,3.197,.002),(.069,3.438,.083),(.331,3.691,.166)],
   [.239,.211,.162,.128,.149,.251,.386,.431],[.213,.229,.19,.158,.174,.214,.22,.19],P,48,18)
 _strip(g,[(-.113,.907,.028),(.131,1.196,.067),(.519,1.449,.093),(.806,1.834,.14),(.93,2.237,.21),(1.146,2.491,.217),(1.335,2.544,.167)],
  [.273,.268,.208,.15,.108,.097,.024],[.271,.263,.18,.148,.115,.102,.041],P,36,16)
 for i,xx in enumerate((-.084,.136,.349,.57)):
  h=[4.36,4.528,4.611,4.659][i]
  _strip(g,[(xx-.055,3.542,.156),(xx+.031,3.831,.194),(xx+.067,4.212,.208),(xx+.068+.04*(i-1.7),h,.245)],
   [.15,.124,.105,.094],[.154,.118,.105,.069],P,11,14)
 g.post(.225,.073,1.248,2.208,.031,D,10)
 g.round([.213,2.496,.073],[.384]*3,P,34,24)
 return [g.tour('globe','叠书上的金属托球',[.109,2.18,0.],[-1.66,2.481,7.64],41,
  '体育馆前东侧。金属球下有一根细杆，掌面朝上伸展开。底座的几本书错开叠放，书页侧边能看到层次。')]

def _orbit(g):
 P='glint:#b0b1ac';D='glint:#787c7a'
 g.post(0,0,-.018,.184,.761,D,42)
 g.post(0,0,.179,.241,.679,P,42)
 for j in range(3):
  # The ribbon loops are staggered in depth. Each open end tapers to a
  # sharp point; its companion edge turns back down to the lower support.
  c=-.626+.597*j;z=-.408+.413*j
  u=np.linspace(.31,pi*1.959,68)
  rx=.847+.129*j;ry=1.17+.032*j;a=-.432
  x=np.cos(u)*rx;y=np.sin(u)*ry
  grid=np.c_[x*cos(a)-y*sin(a)+c,y*cos(a)+x*sin(a)+2.547-.337*j,z+.272*np.sin(u-.7)]
  widths=.169*(.429+.537*np.sin(u*.48)**2)
  widths[:7]*=np.linspace(.115,1.,7)
  widths[-8:]*=np.linspace(1.,.121,8)
  g.band(grid,widths,widths*1.37,D if j==1 else P,sides=14)
 _strip(g,[[.047,.187,-.156],[-.287,.613,-.161],[-.478,.788,-.2],[-.69,1.129,-.21],[-.79,1.426,-.32]],
        [.268,.177,.155,.155,.097],.14,D,24,16)
 _strip(g,[[-.164,.184,.093],[.207,.372,.178],[.623,.74,.262],[.741,.856,.283]],.137,.139,P,19,14)
 # Faceted four-point steel stars with a raised central ridge on both sides.
 def star(x,y,z,w,h):
  a=np.arange(8)*pi/4
  s=np.where(np.arange(8)%2,.388,1.)
  q=np.c_[w*np.cos(a)*s,h*np.sin(a)*s,0*a]
  pts=np.vstack((q,[0,0,.103],[0,0,-.103]))+[x,y,z]
  for i in range(8):
   g.raw(pts,[[8,i,(i+1)%8],[9,(i+1)%8,i]],P if i%2 else D)
 for a in [(-1.222,1.549,-.278,.165,.263),(-.089,3.706,.035,.197,.286),
           (.797,3.275,.501,.122,.192),(.263,1.042,.439,.179,.259),(-.032,.83,.427,.14,.199)]:star(*a)
 # The arrow is bent along a crease. Both stainless faces have thickness.
 u=[-1.552,2.599,-.375];a=[-1.333,3.893,-.399];b=[-.569,4.505,-.426];v=[-.58,4.022,-.41];m=[-.979,3.549,-.316]
 front=np.array([u,a,b,v,m]);back=front-[0,0,.083]
 g.raw(front,[[0,1,4],[1,2,4],[4,2,3],[4,3,0]],P)
 g.raw(back,[[0,4,1],[1,4,2],[4,3,2],[4,0,3]],D)
 g.surface([front[:4],back[:4]],D,True)
 return [g.tour('orbit','三道星轨与折面箭头',[.009,2.076,0.],[-1.497,2.371,7.639],41,
  '体育馆前西侧。三道环带前后错开，边缘从中部往两端收细。照片中能看到四角星的凸棱和朝斜上方的折面箭头。')]


def landscaping(s):
 g=s.static;g.begin('Xueyuan | new main lawns and hedgerows')
 # Keep each triangle of the original surveyed courtyard outline, replacing
 # only its uniform olive paint with the grass finish used elsewhere.
 def to_grass(mat,t,lo,hi,mid):
  ok=(lo[:,0]>313)&(hi[:,0]<456)&(lo[:,2]>74)&(hi[:,2]<205)&(lo[:,1]>.3675)&(hi[:,1]<.3685)
  if ok.any():
   q=t[ok];g.raw(q.reshape(-1,3),np.arange(len(q)*3).reshape(-1,3),'lawn:#98b469')
  return ok
 s.edit({59},to_grass,'XY new main | lawn finish only')
 def foliage(mat,t,lo,hi,mid):
  ok=np.zeros(len(t),dtype=bool)
  for xx in (370.57,404.43):
   for zz in (117.205,125.235,133.265,141.295,149.325):
    ok|=((lo[:,0]>xx-9.31)&(hi[:,0]<xx+9.31)&(lo[:,2]>zz-.754)&(hi[:,2]<zz+.754)&
         (lo[:,1]>=5.173)&(hi[:,1]<=5.787)&(hi[:,0]-lo[:,0]+hi[:,2]-lo[:,2]>1.32)&
         ((hi[:,1]>5.784)|(lo[:,1]<5.176)))
  if ok.any():
   q=t[ok];g.raw(q.reshape(-1,3),np.arange(len(q)*3).reshape(-1,3),'hedge:#6a843c')
  return ok
 s.edit({59},foliage,'XY new main | terrace hedges')
 # Break up the four near hedge crests, without widening their planted bed.
 for xc in (370.57,404.43):
  for zc in (117.205,125.235):
   for i in range(30):
    xx=xc-8.68+.596*i
    zz=zc+.336*sin(i*1.719)
    s.place('Privet',xx,5.395+.026*cos(i*4.8),zz,2.399*i,.72+.09*sin(i*1.66))
 # A thin naturalistic fringe below the two works in the new main gardens.
 for key in ('WHEEL','FIT'):
  x,y,z,_=FRAMES[key]
  for j in range(25):
   t=2.399*j;R=.949+.327*(j%6)
   u=x+R*cos(t);v=z+R*sin(t)
   if key=='WHEEL' and v<z-1.7:continue
   if key=='FIT' and u<x-.92 and v>z+.77:continue
   if abs(u-x)<.953 and abs(v-z)<.954:continue
   s.place('Tuft',u,.362,v,t,.46+.162*sin(3*t))
 # Thin joints on the elevated path and low asymmetric planting at the stone.
 for x,z,n in ((441.793,104.993,6),(440.786,100.137,6),(439.622,184.361,4),(443.7,179.33,6)):
  for i in range(n):s.place('Privet',x+.629*cos(2.399*i),.36,z+.617*sin(2.399*i),2.399*i,.842+.17*cos(i))
 for u in (434.1,434.61,435.12,435.63):
  for zz in [105.894,106.361,106.828]:
   g.box(u,.393,zz,.437,.064,.384,'walk:#b7b09e')
 for z in (104.97,106.758):
  s.place('Tuft',438.88,.36,z,z*.87,.87)

def build(s):
 if s.key!='xueyuan':return []
 counts=retire(s);g=s.static
 entries=[]
 for key,fn in [('MING',_ming),('FIT',_fit),('WHEEL',_wheel),('GLOBE',_globe),('ORBIT',_orbit),('BELL',_bell),('POD',_pod)]:
  entries.extend(fn(Studio(g,key)))
 landscaping(s)
 s.notes.append(dict(section='Xueyuan | art survey',evidence='evidence/observed-art.json',removed=counts,
   heights={'bell':3.1,'fit':2.2,'wheelDiameter':2.0},closeViews=len(entries)))
 return entries

def catalog(byid,add,ref,pose):
 descriptions={
  'MING':('图书馆广场西侧草地。弧形铜带和花岗岩柱分列石径两侧。','铜带两面各有四方印，石柱内侧嵌着铜牌。',4.54),
  'FIT':('新主楼东北角花园。','2.2 米高的花岗岩石身，上端与中部的弧形凹面相互嵌合。',2.8),
  'WHEEL':('新主楼东南角花园。','圆轮直径 2 米，表面微微鼓起。中央圆孔向外伸出带数字的铜铁条。',2.85),
  'GLOBE':('体育馆门前东侧。','几本错开叠放的书托起弧形手掌，金属球落在细杆上方。',5.37),
  'ORBIT':('体育馆门前西侧。','三道回转的金属环带之间有四角星，斜上方伸出一道折面箭头。',5.22),
  'BELL':('新主楼会议中心上方平台西侧的草坪。','锻铜钟体高 3.1 米，顶部有镂空云纹，钟壁两侧分别是校训与办学理念。',8.37),
  'POD':('新主楼会议中心上方平台东侧的草坪。','银白色舱体上有圆舷窗，底部能看到支腿与展示牌。',7.92)}
 for k,(where,appearance,top) in descriptions.items():
  b=byid['XY-'+k];b.update(position=where,facade=appearance,top=top)
  b['limits']='位置及背面细节按照片和周边环境估计。'+('字形仅作示意。' if k in ('MING','BELL') else '')
  b['aliases']=list(dict.fromkeys(b.get('aliases',[])+[NAMES[k]]))
  if k=='MING':b['aliases']+=['载人航天精神','铭雕塑','飞天梦圆']
  if k=='WHEEL':b['aliases']+=['时代轮雕塑','二进制雕塑']
  if k=='FIT':b['aliases']+=['契合雕塑']
  if k in FRAMES:
   b['target']=[FRAMES[k][0],round((top+FRAMES[k][1])*.5,2),FRAMES[k][2]]
