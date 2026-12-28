"""North campus, Xueyuan Road. Projective comparisons and limits in observed-north.json."""
from observed_mesh import *
B1='https://zhongwan.buaa.edu.cn/info/1017/1166.htm'
B2='https://zhongwan.buaa.edu.cn/info/1017/1176.htm'
BJ='https://www.bangongwang.cn/building/12570.html'
SN='https://www.shiningdasha.cn/'
RD='https://zwb.buaa.edu.cn/info/1290/3245.htm'
AL='https://zwb.buaa.edu.cn/info/1361/3983.htm'
CREAM='#e5dac9'
SEAM='#798990'
RIM='steel:#a7b3b8'
ASPHALT='#737a78'
PAVING='#c5c1b7'
SILL='#c2c3bd'
BLOOM=['#54748a','#517188','#57788e','#597c91','#4e6d82','#57788e','#597b8f']
def lines(points):
 return zip(points,points[1:])

def strip(g,seq,lo,hi,col):
 for a,b in lines(seq):screen(g,a,b,lo,hi,col)

def section(g,p,y,h,col,step=.035):
 for a,b in lines(p):
  g.beam((a[0],y,a[1]),(b[0],y,b[1]),step,h,col)

def wall(g,A,B,y0,y1,width,color):
 a,b=A;u,v=B
 g.beam((a,(y0+y1)*.5,b),(u,(y0+y1)*.5,v),width,y1-y0,color)

def curtain(g,path,start,end,n,*,solar=False,seams=True,light=False):
 # Vertical bars are single strips crossing all floors. Floor bands share edges
 # with glass and have their own colour, without stacked transparent faces.
 s=(end-start)/n
 for i,(a,b) in enumerate(lines(path)):
  dist=math.dist(a,b)
  if dist<.001:continue
  N=max(1,round(dist/(1.42 if not solar else 1.55)))
  for j in range(n):
   y=start+s*j
   span=.364 if solar else .395
   glass=BLOOM[(j*3+int((a[0]+a[1])*3.7))%7]
   sp=('#aeb9be' if solar else '#c8ccca') if not light else '#d1d1cd'
   screen(g,a,b,y,y+s*span,sp)
   screen(g,a,b,y+s*span,y+s,'pane:'+(glass if not light else ('#57717f' if j%5 else '#516978')))
  if seams:
   for t in np.arange(N)/N:
    x,z=np.asarray(a)*(1-t)+np.asarray(b)*t
    g.box(x,(start+end)/2,z,.058,end-start+.012,.064,('#8da0a9' if light else SEAM))

def door(g,x,z,height,front,spread=8.2):
 z0=z+front*.104
 for side in (-1,1):
  u=x+side*(spread*.25+.82)
  g.box(u,1.856,z0,spread*.5-1.78,2.968,.113,'pane:#446171')
  for k in (-1,0,1):g.box(u+k*(spread*.25-.86),1.839,z0+front*.066,.085,3.01,.124,'steel:#b7c0bf')
  for k in (-1,1):g.box(u+.155*k,1.745,z0+front*.177,.034,.756,.038,RIM)
  g.box(u,1.659,z0+front*.149,spread*.5-1.91,.09,.027,'#a9b9b6')
 g.box(x,height-.376,z0,spread,.574,.14,RIM)
 g.box(x,height+.083,z0,spread+.261,.135,.469,'#c9cdca')
 shade(g,x,z+.21*front,.34,height-.047)

def bai_path():
 # At the corners the side windows stop short of the glass wall. Two narrow
 # gaps separate the end fins from the stepped, barrel-topped northern wall.
 p=[(132.2,-476.1),(132.2,-489.48),(134.66,-489.48),(134.66,-492.24)]
 p+=curve(138.2,-492.24,3.54,3.62,pi,1.5*pi,6)[1:]
 p+=[(143.25,-495.86),(143.25,-495.07),(143.94,-495.07),(143.94,-496.58),
     (150.31,-496.58),(150.31,-495.95),(150.79,-495.95),(150.79,-497.7)]
 p+=[(327.94-x,z)for x,z in p[::-1]]
 p+=[(192.65,-476.1),(192.65,-469.32),(186.42,-469.32),(186.42,-471.35),
     (174.55,-471.35),(174.55,-467.35),(153.39,-467.35),(153.39,-471.35),
     (141.52,-471.35),(141.52,-469.32),(135.29,-469.32),(135.29,-476.1)]
 return p

def baiyan(s):
 g=s.static;g.begin('North | Baiyan crown, rounded bays, side blades and foyer')
 p=bai_path()
 strip(g,p+[p[0]],.03,.397,'#626e71')
 strip(g,p+[p[0]],.397,8.14,'pane:#436a79')
 for y,h in ((.416,.16),(3.77,.16),(6.397,.102),(8.077,.215)):
  section(g,p+[p[0]],y,h,RIM,.224)
 for a,b in lines(p+[p[0]]):
  for t in np.arange(1,max(2,round(math.dist(a,b)/1.75)))/max(2,round(math.dist(a,b)/1.75)):
   x,z=np.array(a)*(1-t)+np.asarray(b)*t
   g.box(x,4.345,z,.129,7.52,.134,SEAM)
 curtain(g,p[2:34],8.13,80.27,20,solar=True)
 for u in (132.20,195.74):
  # The light return contains a narrower ribbon ending at a vertical blade.
  side=1 if u<164 else -1
  g.box(u+side*1.22,44.714,-482.77,2.431,73.25,13.397,'#acb4b5')
  curtain(g,[(u-side*.024,-486.441),(u-side*.024,-476.683)],8.13,80.27,20,light=True)
  g.box(u+side*1.21,44.72,-489.46,2.692,73.19,.283,'#7a8b94')
  g.box(u+side*1.383,44.61,-475.862,2.831,73.125,.455,'#8c979c')
  for j in range(1,20):
   g.box(u,8.15+j*3.607,-488.012,.093,.066,2.77,'#728396')
 for index in (1,33):
  screen(g,p[index],p[index+1],8.13,80.32,'#344c5d')
 # Different glass heights at the centre and the intermediate stepped blades.
 for j,width in enumerate([.291,.246,.223,.244,.298]):
  x=[143.561,150.53,163.93,177.41,184.39][j];z=[-496.16,-497.23,-497.82,-497.23,-496.16][j]
  g.box(x,45.02,z,width,70.57,1.374 if j!=2 else .199,'#31465b')
 for j in range(16):
  y=8.13+(3.607*j)
  if 3<j<15:continue
  g.box(164.,y,-497.837,26.46,.074,.078,RIM)
 # Alternating tower returns on the campus side.
 south=p[35:]+[p[0]]
 curtain(g,south,8.13,80.27,20)
 for x,z in [(135.3,-469.21),(141.37,-469.21),(153.36,-467.26),(174.58,-467.26),(186.44,-469.21),(192.67,-469.21)]:
  g.box(x,44.84,z,.522,73.19,.47,'#566975')
 g.poly(Polygon(p),80.31,'#a4aba9',.346)
 # In cross-section only the north side curls up. The crown meets vertical
 # end screens and a short south-facing return, leaving the plant deck open.
 for idx,(x,X,z,h,rz) in enumerate([(132.21,134.68,-489.54,8.03,8.61),(134.68,143.66,-495.34,9.92,11.49),
     (143.66,150.58,-496.56,10.76,11.98),(150.58,177.36,-497.65,11.48,12.22),
     (177.36,184.28,-496.56,10.76,11.98),(184.28,193.26,-495.34,9.92,11.49),
     (193.26,195.73,-489.54,8.03,8.61)]):
  def uv(t,xx):return (xx,80.28+h*sin(t),z+rz*(1-cos(t)))
  for k in range(15):
   t=k*pi/30;T=t+pi/30
   g.quad(uv(t,x),uv(T,x),uv(T,X),uv(t,X),['#738895','#7b8d99','#718594'][idx%3])
   if k in (2,6,10,13):g.beam(uv(T,x),uv(T,X),.066,.086,SEAM)
  # The projecting blades frame separate crest segments.
  for xx in (x,X):
   face=xx+(.012 if xx==x else -.012)
   arc=[uv(t,face) for t in np.linspace(0,pi/2,16)]
   g.raw([*arc,(face,80.27,z+rz)],[[16,i,i+1]for i in range(15)],'#aeb9bd')
   for u,v in lines(arc):g.beam(u,v,.126,.154,RIM)
  screen(g,(x,z+rz),(X,z+rz),80.29,80.28+h,'#84949c')
  g.beam(uv(pi/2,x),uv(pi/2,X),.208,.125,'#a0afb8')
  for j in range(1,int(round((X-x)/1.88))):
   xx=x+j*(X-x)/max(1,int(round((X-x)/1.88)))
   for u,v in lines([uv(t,xx)for t in np.linspace(0,pi/2,16)]):g.beam(u,v,.052,.05,'#697d88')
 # Roof service deck and shadowed louvres, with open ledges at the south.
 g.box(164,82.62,-480.76,44.53,4.675,7.821,'#a5abaa')
 g.box(164,84.98,-480.76,44.91,.251,8.05,'#b7bcb7')
 for x in (147.5,156.8,171.2,180.5):
  g.box(x,82.739,-476.807,7.315,2.75,.092,'#4c6168')
  for y in np.arange(81.54,84.14,.252):g.box(x,y,-476.718,7.319,.066,.133,'#8c999b')
 for x,Z in ((139.,-473.6),(164.,-473.1),(188.94,-473.6)):
  g.box(x,81.29,Z,6.887,1.977,3.461,'#979f9f')
  for xx in (x-1.611,x+1.611):
   g.post(xx,Z,82.24,82.466,1.135,'#495559',15)
   g.arc(xx,Z,.922,82.492,.102,'#94a4a0',n=16)
 section(g,south,80.83,1.071,'#99a6a9',.284)
 # Entrance, two curved risers and a revolving door.
 g.tile([129.92,-501.71,201.37,-460.06],.069,'tile:#b5b6af')
 for k in range(3):
  ring=Point(163.96,-467.77).buffer(6.78-.43*k,quad_segs=14).intersection(rect(156,-467.32,172,-459))
  g.poly(ring,.171+k*.087,'#cfcbc1' if k!=1 else '#b8b9b4',.112)
 door(g,164,-467.3,3.474,1,8.89)
 for x in (153.71,174.26):
  g.box(x,4.21,-467.229,.454,7.738,.51,'steel:#a8b1b3')
 for x in [136.4,143.32,149.23,178.77,184.68,191.61]:
  for k in (-1,1):g.post(x+.47*k,-462.6,.078,.858,.063,'steel:#829091',7)
 for x,z in [(145.83,-465.2),(182.168,-465.2)]:
  g.box(x,.412,z,5.631,.632,2.077,'#a8a89b')
  for i in range(7):s.place('Privet',x+(i-3)*.771,.708,z,2.4*i,1.519)

def sn_path():
 # NW and SE contain two-sided balcony notches. The openings are genuine
 # recessed bays, so the floor lips remain in silhouette at grazing angles.
 north=[(400,-484),(405.99,-484),(405.99,-481.84),(411.04,-481.84),(411.04,-484)]
 east=[(451,-441.05),(448.79,-441.05),(448.79,-435.98),(451,-435.98),(451,-430)]
 south=[(444.71,-430),(444.71,-432.20),(439.16,-432.20),(439.16,-430),(406,-430),(400,-436)]
 west=[(400,-471.44),(402.16,-471.44),(402.16,-476.95),(400,-476.95)]
 return north+curve(431,-464,20,20,-pi/2,0,20)+east+south+west

def guard(g,a,b,y):
 # A dark louvred recess, stone floor edge and a handrail set back from it.
 A=np.asarray(a);B=np.asarray(b);d=(B-A)/np.linalg.norm(B-A)
 off=np.array([-d[1],d[0]])
 wall(g,A+.983*off,B+.983*off,y-.218,y+.131,2.451,'#b6bbb8')
 wall(g,A+.032*off,B+.032*off,y+.858,y+.939,.083,'#a1afb0')
 for t in np.arange(.07,1,.15):
  x,z=A*(1-t)+B*t+.036*off
  g.box(x,y+.481,z,.039,.829,.042,'#7b8987')
 wall(g,A+.36*off,B+.36*off,y+.124,y+.471,.113,'#848e90')
 # A single dark ventilated screen at the back of the bay.
 x,z=.5*(A+B)+off*2.163
 for k in range(5):
  wall(g,A+.31*(B-A)+1.949*off,A+.86*(B-A)+1.949*off,y+.544+k*.147,y+.602+k*.147,.086,'#647279')

def shining(s):
 g=s.static;g.begin('North | Shining Tower corner glazing and sheltered main entrance')
 p=sn_path()
 assert Polygon(p).is_valid
 # At ground level the silver tower hovers over two dark, setback entrance levels.
 smaller=Polygon(p).buffer(-1.268,join_style='mitre')
 assert smaller.geom_type=='Polygon'
 low=list(smaller.exterior.coords)
 strip(g,low,.088,8.34,'#324855')
 g.poly(Polygon(p),8.379,'#85969c',.415)
 for a,b in lines(low):
  m=round(math.dist(a,b)/2.192)
  for i in range(m):
   x,z=np.array(a)+(np.array(b)-a)*i/m
   g.box(x,4.1,z,.142,8.04,.137,'#879397')
  wall(g,a,b,4.86,5.039,.239,'#8a9796')
 for x in np.linspace(402.21,429.3,6):
  g.box(x,4.055,-483.183,.724,8.09,.737,'#939b99')
 for x,z in curve(431,-464,19.17,19.17,-1.44,-.21,5):
  g.post(x,z,.04,8.132,.383,'#8c9ca1',10)
 for z in (-463.13,-456.77,-450.41,-444.05,-437.69,-431.33):
  g.box(450.01,4.1,z,.741,8.082,.751,'#909b9e')
 z0=-482.738
 door(g,418.674,z0,4.24,-1,10.256)
 g.box(418.67,5.619,-484.34,18.178,.597,4.037,'#76878b')
 for j in range(15):
  x=410.634+j*1.147
  g.box(x,5.291,-484.31,.069,.174,4.049,'#566671')
  if not j%3:g.box(x,5.158,-485.37,.194,.043,.217,'#f9efd3')
 for y in (5.547,5.831,6.131):
  g.pipe((409.45,y,-486.376),(427.893,y,-486.376),.047,RIM,7)
 for i in range(3):g.box(418.673,.124+.106*i,-483.315,12.31-.46*i,.114,3.977-.51*i,'#c9c6b8')
 # Directions are clockwise around the building when viewed from above.
 start,end=8.34,79.35;floor=(end-start)/20
 ab=curve(431,-464,20,20,-pi/2,0,20)
 for path in [[(411.04,-484),(431,-484)],[(451,-464),(451,-441.05)],
              [(439.16,-430),(406,-430),(400,-436),(400,-471.44)]]:
  curtain(g,path,start,end,20,light=True)
 # Reflective central strip interrupts the silver floor lines on the rounded corner.
 for k,(a,b) in enumerate(lines(ab)):
  glass=BLOOM[(k//2)%6]
  for j in range(20):
   y=start+j*floor
   plain=(8<=k<12 or j>17)
   screen(g,a,b,y,y+.411*floor,('#6b899d' if not k%2 else '#728da1') if plain else '#b4c0c6')
   screen(g,a,b,y+.411*floor,y+floor,'pane:'+glass)
  g.box(a[0],43.872,a[1],.067,71.04,.071,'#8b9da5')
 for idx in (8,12):
  x,z=ab[idx]
  g.box(x,47.26,z,.138,60.89,.161,'#364c5a')
 for idx in [0,1,18,19]:
  a,b=ab[idx:idx+2]
  for i in range(18):
   y=start+i*floor+floor*.427
   wall(g,a,b,y,y+.076,.061,'#7e909a')
 for a,b in [((400,-484),(405.99,-484)),((451,-435.98),(451,-430)),
             ((451,-430),(444.71,-430)),((400,-476.95),(400,-484))]:
  screen(g,a,b,start,end,'#c0c3c3')
  for j in range(1,20):wall(g,a,b,start+j*floor,start+j*floor+.034,.045,'#a9b1b5')
 recesses=[p[1:5],p[26:30],p[31:35],p[37:41]]
 for bay in recesses:
  assert len(bay)==4 and 4.5<math.dist(bay[0],bay[-1])<5.7, bay
  strip(g,bay,start,end,'#415562')
  for j in range(20):guard(g,bay[0],bay[-1],start+.063+floor*j)
 # Both photographs show the red school name above the dark characters.
 for i,ch in enumerate('北航世宁'):
  color='#9b3b33' if i<2 else '#273d56'
  g.label(ch,(399.91,76.681-i*3.371,-480.56),2.29,color,'west')
  g.label(ch,(447.877,76.681-i*3.371,-429.91),2.31,color,'south')
 g.begin('North | Shining Tower roof recess, parapet and maintenance deck')
 cap=[(400,-484),*ab,(451,-430),(406,-430),(400,-436)]
 out=Polygon(cap)
 patio=Polygon([(406.11,-476.72),(437.39,-476.72),(444.18,-469.71),(444.18,-436.31),(413.66,-436.31),(406.11,-444.4)])
 g.poly(out,79.548,'#838e90',.231)
 g.poly(out.difference(patio),84.624,'#b5bab9',4.991)
 g.poly(out.difference(out.buffer(-.33)),85.117,'#c4caca',.521)
 strip(g,cap+[cap[0]],79.548,79.633,'#677579')
 section(g,cap+[cap[0]],84.794,.087,'#d7d8cf',.157)
 section(g,cap+[cap[0]],79.607,.205,'#7b888b',.154)
 g.box(425.31,81.124,-471.77,31.21,3.192,8.449,'#928f86')
 g.box(425.31,82.816,-471.77,31.58,.219,8.755,'#b2b5b1')
 for x in [415.38,425.38,435.38]:
  g.box(x,83.22,-471.77,8.415,.713,5.67,'#818c8e')
  for j in [-1,1]:
   g.post(x+1.888*j,-471.757,83.563,83.831,1.429,'#536469',16)
   g.arc(x+1.888*j,-471.757,1.216,83.853,.117,'#a4afaf',n=20)
 for i in range(9):
  g.box(420.481+1.573*i,79.861,-445.116,1.061,.612,2.571,'#a5afaf')
 for x in [414.162,436.778]:
  g.pipe((x,80.09,-467.84),(x,80.09,-444.86),.156,'#a4b0af',8)
 g.tile([391.66,-495.481,458.33,-423.26],.064,'#b7b9b1')
 g.tile([407.37,-493.24,430.37,-482.746],.075,'#bcbbb3')
 for i in range(17):g.flat(407.39+1.432*i,-488.07,.044,10.39,.083,'#9ca2a1')
 for x in np.arange(407.52,433.37,1.731):
  g.post(x,-490.874,.07,.729,.064,'#4b555b',6)
  g.post(x,-490.874,.539,.616,.068,'#dfb851',6)
 for x in (404.63,408.59,424.6):
  g.post(x,-492.531,.051,1.234,.192,'#667377',8)
  g.post(x,-492.531,.158,10.91,.069,'#8c999d',8)
  g.orb(x,10.967,-492.531,.117,.117,.117,'#ae9e66')

def alumni(s):
 """The low, three-bay west entrance is visible under a separate paved terrace.
 Preserve all five south arches and the east end, fitting them to the high roof."""
 g=s.static;g.begin('North | Alumni House, step down to terrace')
 for m,n in ((59,10032),(60,488),(61,10)):
  v,col=select(s,m,(301,-541,357,-497),n,'G103 east block refit')
  # The lower windows of the west wall gave way to doors on the terrace.
  hits=(v[:,:,0].max(1)<306.131)&(v[:,:,1].min(1)>7.39)&(v[:,:,1].max(1)<10.33)&(v[:,:,2].max(1)<-508.17)
  v,col=v[~hits],col[~hits]
  x=v[:,:,0]
  v[:,:,0]=np.where(x<351,351+(x-351)*.708,x)
  reuse(g,v,col)
 # A shallow apron, the three west bays, masonry returns and two pitched lights.
 base,high=306.03,319.46
 mid=-519.5;z0=-530.587;z1=-508.413
 g.box((base+high)*.5,3.913,mid,high-base,7.81,z1-z0,'#8b4337')
 g.box(312.721,7.957,mid,13.685,.296,22.31,'#d1c5ae')
 g.box(312.543,8.17,mid,13.782,.183,22.711,CREAM)
 g.box(312.528,8.409,mid,13.841,.283,22.932,'#ede2cc')
 g.box(312.772,8.571,mid,13.315,.055,21.987,'#997c68')
 for dz in (-1,1):
  z=mid+dz*10.831
  for xx in (307.354,311.53,315.72,318.747):
   g.box(xx,3.987,z,.671,7.946,.962,CREAM)
  for x in (309.48,313.58,317.21):
   g.box(x,2.26,z+dz*.327,2.532,3.327,.082,'#532d29')
   for side in (-1,1):
    g.box(x+.606*side,2.32,z+dz*.378,1.049,2.874,.042,'#3e5160')
   g.box(x,4.116,z+dz*.395,2.749,.197,.298,CREAM)
  for y in (.458,7.487):g.box(312.693,y,z+.146*dz,13.416,.426,.819,'#c7b8a7')
 for i in range(4):
  z=mid+(i-1.5)*6.886
  for y,h,d,ww,col in [(.34,.562,.811,1.413,'#b9aa99'),(.916,.643,.719,1.223,'#d1c7af'),
                         (4.518,6.617,.635,1.026,CREAM),(7.65,.245,.799,1.266,'#eae0d1')]:
   g.box(305.97,y,z,d,h,ww,col)
  for k in range(3):
   for sign in (-1,1):
    g.beam((305.638,6.778+.29*k,z+.344*sign),(305.638,6.592+.29*k,z),.071,.102,'#ad9b80')
  for y,h,d,col in [(2.679,.67,.124,'#826b4e'),(2.744,.382,.169,'#f6e5bc'),
                    (2.517,.078,.221,'#735e48'),(3.019,.087,.251,'#70553e')]:
   g.box(305.542,y,z,d,h,.166,col)
 for i in range(3):
  z=mid+(i-1)*6.886
  g.box(305.903,4.103,z,.37,7.145,3.642,'#e4dcca')
  g.box(305.65,2.065,z,.151,3.312,2.682,'#6a3732')
  for side in (-1,1):
   u=z+.62*side
   g.box(305.55,2.047,u,.078,3.024,1.102,'#354959')
   if i==2:
    for direction in (-1,1):
     g.beam((305.48,2.043,u-.517),(305.48,2.052+direction*1.432,u+.519),.102,.083,'#794032')
  for dz in (-.858,0.,.858):
   u=z+dz
   g.box(305.619,6.306,u,.117,1.823,.756,'#365668')
   for side in (-1,1):
    for j in (0,1):
     g.beam((305.553,5.399+j*.894,u+.347*side),(305.553,6.29+j*.894,u-.347*side),.039,.061,'#dfddd2')
  for y,d,h,l,col in [(4.536,.232,1.061,2.986,'#c5b69e'),(4.542,.273,.876,2.818,'#e7dec6'),
                     (5.256,.431,.151,3.666,CREAM),(7.384,.416,.166,3.875,'#d5c7b3')]:
   g.box(305.607,y,z,d,h,l,col)
 g.box(304.7,4.121,mid+6.886,2.61,.205,3.612,'#c8bd9f')
 g.box(304.733,4.267,mid+6.886,2.467,.086,3.434,'#eae2cf')
 for x1 in (304.613,305.203,305.724):
  g.box(x1,.173+.103*(x1>305.15)+.096*(x1>305.5),mid,1.112,.122,21.828,'#d1cabd')
 # Broad glazed terrace doors replace the partly buried first row.
 for z in [-528.26,-524.73,-521.20,-517.67,-514.14,-510.61]:
  g.box(319.059,9.767,z,.194,2.394,2.369,'#8d674e')
  for t in [-1,1]:
   g.box(318.937,9.81,z+.537*t,.061,2.197,.991,'pane:#345665')
   g.box(318.879,9.648,z+.116*t,.075,.251,.035,RIM)
 g.box(319.072,11.081,mid,.686,.172,22.445,CREAM)
 # A glass balustrade runs around the roof garden. The high block stays visible.
 for a,b in lines([(319.018,-530.213),(306.446,-530.213),(306.446,-508.793),(319.013,-508.793)]):
  screen(g,a,b,8.654,9.662,'cover:#73929b')
  wall(g,a,b,9.664,9.741,.078,'steel:#a7b0ac')
  n=math.ceil(math.dist(a,b)/1.434)
  for k in range(n):
   x,z=np.array(a)+(np.asarray(b)-a)*k/n
   g.post(x,z,8.59,9.69,.036,'#75858c',6)
 for i in range(30):g.flat(312.821,-530.076+.728*i,12.525,.016,8.612,'#766455')
 for x,z in [(309.65,-527.1),(309.65,-520.01),(309.65,-512.911),(315.693,-524.182),(315.693,-516.65)]:
  # Cantilever umbrellas with fabric ribs and a raised wind cap.
  g.post(x-1.862,z,8.566,11.22,.045,'#c7c2ad',8)
  g.pipe((x-1.862,11.198,z),(x,11.536,z),.034,'#c6c0ad',6)
  g.box(x-1.862,8.708,z,.615,.215,.658,'#52595a')
  for y,r in ((11.451,1.782),(11.568,.534)):
   for k in range(8):
    a=pi*k/4;A=a+pi/4
    g.raw([(x,y,z),(x+r*cos(a),y-r*.228,z+r*sin(a)),(x+r*cos(A),y-r*.228,z+r*sin(A))],
          [[0,2,1]],'#ddd6bc' if k%2 else '#eee2c3')
  g.post(x,z,8.597,9.3,.068,'#454c4e',8);g.post(x,z,9.276,9.339,.686,'#d5d1bf',14)
  for j in range(3):
   a=.134+j*pi*2/3
   u=x+1.1*cos(a);v=z+1.1*sin(a)
   g.post(u,v,8.6,9.03,.327,'#655b4f',7)
   g.post(u,v,9.013,9.105,.32,'#e3d9bb',9)
   g.box(u+.232*cos(a),9.256,v+.233*sin(a),.247,.554,.378,'#675a4b')
 for i in range(5):
  x=312.663;z=-528.166+i*4.342
  g.box(x,8.902,z,.717,.599,1.397,'#6a5c4c')
  for j in (-1,0,1):s.place('Privet',x,9.175,z+j*.434,angle=1.2*i+j,scale=.814)
 # Limestone bands and red-brown paving align with the three openings.
 g.tile([282.058,-530.633,306,-508.37],.146,'#b39d89')
 for z in np.arange(-529.934,-508.37,3.443):
  g.flat(293.041,z,21.887,.227,.155,'#ded2c1')
 for x in np.arange(283.16,305,3.487):g.flat(x,mid,.247,22.198,.164,'#e1d7c6')
 for sign in (-1,1):
  g.flat(293.769,mid+10.398*sign,22.916,1.095,.171,'#ded7c7')
  for x in np.arange(282.878,304.,.681):
   s.place('Privet',x,.098,mid+10.066*sign,1.44*x+sign,1.41+.037*sin(4.31*x))
  for x in [284.13,300.718]:s.place('Way tree',x,.091,mid+9.347*sign,x+sign,1.318)
 g.begin('North | Youyuan, tiered stone fountain')
 cx=294.31
 g.disk(cx,mid,3.893,.182,'#ccc0a4',46)
 for y,r0,r1,h,col in [
    (.167,2.46,2.491,.195,'#b2a185'),(.359,2.491,2.371,.141,'#ae9d80'),(.488,2.379,2.534,.121,'#d0b994'),
    (.477,.648,.399,.391,'#a88b64'),(.823,.404,.576,.111,'#bea87d'),(.932,.531,.395,.298,'#a0835e'),
    (1.194,.335,1.323,.319,'#baa17c'),(1.502,1.33,1.365,.119,'#d3b788'),
    (1.617,.353,.247,.538,'#a9906e'),(2.146,.227,.818,.191,'#bd9f71'),(2.336,.817,.794,.079,'#dac29d'),
    (2.421,.21,.152,.337,'#a58760'),(2.75,.118,.387,.141,'#c2ab84')]:
  C=curve(cx,mid,r0,r0,0,2*pi,32);D=curve(cx,mid,r1,r1,0,2*pi,32)
  for j in range(32):
   def p(s,Y):return (s[0],Y,s[1])
   g.quad(p(C[j],y),p(C[j+1],y),p(D[j+1],y+h),p(D[j],y+h),col)
  if r1>1.9:
   g.arc(cx,mid,r1-.11,y+h,.221,col,n=36)
   g.arc(cx,mid,r1-.296,y+h-.049,.125,'#9e825f',n=36)
  else:g.disk(cx,mid,r1,y+h,col,34)
 g.disk(cx,mid,2.318,.511,'water:#638682',48)
 g.disk(cx,mid,1.241,1.628,'water:#778c7e',36)
 g.disk(cx,mid,.707,2.426,'water:#879488',26)
 g.orb(cx,3.019,mid,.169,.201,.155,'#c4a477',10,5)
 for i in range(4):
  for j in range(11):
   a=pi/2*i+.191+.119*j
   for r in (3.011,3.604):
    s.place('Privet',cx+r*cos(a),.171,mid+r*sin(a),a*2.359,1.102+.077*cos(j*1.187))
 s.protect(rect(282,-531,319.511,-507.984),'alumni western door and court')

def annex(s):
 g=s.static;g.begin('North | Baiyan east annex and adjoining pitched roofs')
 g.box(222.432,1.693,-461.519,11.151,3.278,54.95,'#d8d1bd')
 g.tile([216.799,-489.02,228.087,-433.988],3.387,'#aea99f')
 g.box(219.046,3.419,-462.117,4.944,.263,46.19,'#ded9c8')
 g.box(216.52,3.548,-462.124,.152,.207,46.216,'#b7b4a9')
 for z in (-437.213,-486.912):
  g.box(216.859,1.821,z,.079,1.683,1.377,'#344751')
  g.box(216.806,1.835,z,.054,1.691,.068,'#a49d8c')
 for side in (-1,1):
  x=224.651+3.68*side
  g.quad((x,3.305,-489.226),(x,3.305,-433.681),(224.651,4.672,-433.681),(224.651,4.672,-489.226),'#abb5b2')
  for zz in (-488.992,-434.003):
   g.raw([(x,3.291,zz),(224.651,3.291,zz),(224.651,4.672,zz)],[[0,1,2]],'#bfbcb0')
  for zz in np.arange(-488.18,-434.845,2.069):
   g.beam((x,3.329,zz),(224.649,4.706,zz),.048,.045,'#8f9d9e')
 g.box(224.65,4.686,-461.5,.174,.126,55.704,'#ccd1c9')
 # The school gives 187 m² for this one annex. The pitched roof behind it
 # belongs to the adjacent low group, and is not part of that area figure.
 g.box(216.848,1.83,-462.125,.12,3.14,45.093,'#eee6d9')
 for z in np.arange(-483.57,-439.38,1.837):
  g.box(216.775,1.887,z,.027,2.958,.023,'#9e9789')
 for y in (.607,2.732):
  g.box(216.757,y,-462.117,.05,.026,45.071,'#908c89')
 for i in range(12):
  z=-482.644+3.674*i-(.331 if i==11 else 0)
  if i==4:
   g.box(216.735,1.552,z,.10,2.804,1.453,'#484e4d')
   for u in (-.35,.35):
    g.box(216.66,1.854,z+u,.087,2.061,.606,'#4d6975')
    g.box(216.612,1.178,z+u*.31,.042,.551,.033,'steel:#bcc0bb')
   continue
  g.box(216.715,1.671,z,.144,2.067,1.619,'#564d4a')
  for u in (-.367,.367):
   g.box(216.635,1.664,z+u,.058,1.871,.662,'pane:#475d5d')
  g.box(216.659,.643,z,.286,.083,1.774,'#c2b6a6')
  g.box(216.646,2.716,z,.34,.047,1.862,'#e3dcd0')
 for z in (-484.325,-469.673,-454.977,-439.776):
  line=[(216.484,.117,z),(216.484,2.91,z),(216.459,3.098,z-.08),
        (216.43,3.112,z-.312),(216.43,3.126,z-.812),(216.43,3.29,z-.963)]
  for a,b in lines(line):g.pipe(a,b,.065,'#e2dbce',8)
  for y in (.828,2.237):g.post(216.485,z,y,y+.052,.079,'#a2a393')
 # Sign at the end of the window sequence, dark blue with two lines.
 g.box(216.661,1.913,-440.76,.159,.837,1.331,'#244660')
 g.label('柏彦大厦',(216.555,2.089,-440.76),.674,'#f0ecdc','west')
 g.label('东附楼',(216.555,1.788,-440.76),.893,'#fff1d8','west')
 # Small windows repeated on the opposite side only as indicative openings.
 for z in np.arange(-486,-435,4.088):
  g.box(228.041,1.883,z,.082,1.533,1.942,'#908d81')
  for side in (-1,1):g.box(228.09,1.861,z+.455*side,.081,1.381,.844,'#526a70')
 for z in (-489.015,-433.968):
  g.box(224.651,3.82,z,.588,.476,.072,'#566463')
  for u in (219.61,222.79,226.267):g.box(u,1.849,z,1.773,1.427,.099,'#4d6164')
 g.tile([211.87,-491.102,217.14,-430.485],.147,'tile:#c8c3b5')
 for z in np.arange(-488.339,-432.13,3.66):
  g.flat(214.401,z,5.055,.172,.157,'#aa7562')
 g.flat(212.11,-461.117,.243,59.481,.17,'#b3826d')
 for z in (-473.16,-453.712,-442.147):g.disk(214.604,z,.304,.184,'#797672',15)
 for z in (-471.331,-444.255):
  g.post(212.409,z,.149,.812,.156,'#262c2a',10)
  for y in (.38,.624):g.post(212.409,z,y,y+.074,.168,'#edc867',10)

def garden_shade(s,x,z):
 g=s.static;g.begin('North | Timber arbour and seat')
 # L-shaped pale screen behind dark timber slats, with an open route in front.
 g.box(x+3.381,1.777,z,.203,3.196,4.676,'#c8c6bd')
 g.box(x+.613,3.241,z,5.891,.283,4.674,'#d7d5ca')
 g.box(x+.103,.482,z+1.907,6.241,.49,.821,'#503829')
 for j in range(6):g.box(x+.109,.752,z+1.561+.135*j,6.26,.071,.118,'#895737')
 for j in range(12):
  u=z-2.148+.389*j
  g.box(x-3.142,1.901,u,.429,3.47,.133,'#7b4a2c'if j%2 else '#8a5831')
  g.box(x-1.201,3.597,u,4.313,.183,.136,'#996337')
  g.box(x+3.262,1.75,u,.036,2.974,.026,'#918e80')
  g.box(x+.803,3.096,u,4.848,.056,.045,'#aea99c')
 g.box(x-1.226,3.614,z-2.225,4.317,.202,.166,'#ab7546')
 for j in range(3):
  g.box(x+3.351,3.102+.109*j,z,.296,.055,4.771,'#e6e3d9')
 g.tile([x-3.568,z-2.6,x+3.712,z+2.5],.206,'tile:#c8c4b9')

def north_path(s):
 g=s.static;g.begin('North | street and three parallel garden belts')
 # An east-west lane runs south of the parking court. The low west annex and
 # the alumni stairs stop short of it. Old and new garden plans are reconciled
 # in the wooded strip, without filling the open reserve south of it.
 g.tile([125.22,-541.01,399.95,-493.203],.042,'lawn:#849959')
 road=sh.union_all([rect(196.61,-501.573,411.06,-495.327),rect(204.165,-505.21,211.698,-411.291),
                    rect(388.44,-501.574,395.9,-419.81)])
 g.poly(road,.109,'road:#696e6e',.136)
 for z in (-501.43,-495.46):
  for a,b in [(206.03,208.12),(211.94,274.021),(281.078,387.93)]:
   g.flat((a+b)*.5,z,b-a,.127,.123,'#e4e0cb')
 for x in np.arange(214.37,392.3,4.42):
  g.flat(x,-498.45,2.17,.097,.13,'#e6c36f')
 for z in np.arange(-492.3,-417.5,4.12):
  for x in (207.928,392.222):g.flat(x,z,.102,2.13,.13,'#ddbe79')
 for x in [213.342,283.344,345.13,385.931]:
  for k in range(7):g.flat(x-.958+.32*k,-498.46,.181,4.968,.142,'#e1decc')
 for x in [223.914,284.483,304.19,347.45,372.29]:
  s.place('Street standard',x,.078,-494.092,pi,.896)
 # 26 bays on each side, grouped in fives/sixes with planted islands.
 zmid=-522.693
 drive=rect(199.241,zmid-3.152,280.891,zmid+3.152)
 g.poly(sh.union_all([drive,rect(199.241,zmid-1,205.571,-501.271),rect(274.382,zmid-1,280.891,-501.271)]),.119,'road:#666966',.123)
 for x in np.arange(203.35,268.151,4.04):
  g.flat(x,zmid,2.186,.104,.126,'#deb757')
 # The return marking appears at the east end of the parking aisle.
 turnx=268.214
 g.arc(turnx,zmid,.927,.136,.145,'#eeeadc',-.5*pi,.5*pi,23)
 for side in (-1,1):g.flat(turnx-.91,zmid+.927*side,1.861,.148,.143,'#eee6cf')
 g.raw([(turnx-2.497,.145,zmid+.927),(turnx-1.658,.145,zmid+.594),(turnx-1.66,.145,zmid+1.264)],[[0,1,2]],'#efe9d7')
 # Lay out individual stalls with light strips and yellow-black wheel stops.
 # The bays project to either side of the central aisle, with two independent
 # returns on the south. Keep the first and last spaces clear of these links.
 x=205.779;rects=[]
 for gi,n in enumerate((5,5,6,5,5)):
  pitch=2.418
  for side in (-1,1):
   edge=zmid+side*3.156;z=edge+side*2.619
   g.flat(x+n*pitch*.5,z,n*pitch,5.238,.121,'tile:#a7aca3')
   for k in range(n+1):
    u=x+pitch*k
    g.flat(u,z,.107,5.211,.134,'#c09679')
    if k==n:continue
    rects.append((u,z-2.619,u+pitch,z+2.619))
    v=z+side*1.901
    for dx in (.54,1.878):
     g.box(u+dx,.199,v,.479,.134,.163,'#3b3d36')
     g.box(u+dx,.27,v,.293,.045,.159,'#dbb84e')
  x+=pitch*n
  if gi==4:break
  for side in (-1,1):
   z=zmid+5.969*side
   g.box(x+.692,.179,z,1.364,.157,5.045,'#aba78f')
   g.box(x+.692,.261,z,1.217,.058,4.856,'#726448')
   s.place('Braced sapling',x+.691,.313,z,1.79*gi,1.47)
   for k in (-2,-1,1,2):s.place('Privet',x+.698,.287,z+k*.921,gi+k,1.213)
  x+=1.385
 assert len(rects)==52 and max(r[2] for r in rects)<274.35
 assert abs(sh.union_all([rect(*r) for r in rects]).area-52*2.418*5.238)<.0001
 s.notes.append(dict(section='North surface parking layout',spaces=len(rects),bounds=rects,source=RD))

 # Shade by the old trees. The north footpath bends at the corners on the aerial.
 northwalk=LineString(smooth([(190.9,-503.41),(200.92,-514.07),(200.62,-535.14),(214.81,-537.13),
                           (231.913,-537.04),(240.89,-535.071),(257.81,-536.49),(269.36,-536.051),
                           (281.244,-532.17),(292.462,-535.493),(317.16,-535.54),(352.38,-533.87),
                           (355.791,-528.58),(355.243,-504.09)],3))
 southwalk=LineString(smooth([(213.06,-495.4),(216.67,-491.562),(227.61,-491.153),(231.68,-487.95),
                           (238.374,-491.49),(244.143,-488.77),(255.69,-488.03),(266.89,-492.06),
                           (272.66,-488.67),(279.39,-489.33),(282.296,-492.44),(288.119,-489.681),
                           (293.222,-490.024),(297.735,-494.24),(302.475,-494.159),(304.3,-495.45)],3))
 walks=sh.union_all([northwalk.buffer(.81,quad_segs=3),southwalk.buffer(.821,quad_segs=3),
       rect(198.31,-502.978,388.33,-501.58),rect(276.914,-520.388,284.05,-518.553),rect(235.05,-488.15,278.454,-487.22)])
 g.poly(walks,.153,'walk:#c8bfaa',.101)
 for k in [217,237.615,261.25,300.33,344.83]:
  s.place('Garden disc lights',k,.074,-504.24,k,.981)
 # Fence against the North Fourth Ring and the shorter one along the southern path.
 for a,b,z in [(197.55,372.05,-540.64),(228.893,303.17,-485.394)]:
  for y in (.283,1.735):g.box((a+b)*.5,y,z,b-a,.082,.065,'#424d4b')
  for j,x in enumerate(np.arange(a,b,.344)):
   if not j%7:g.box(x,.947,z,.105,1.851,.102,'#36413d')
   else:screen(g,(x-.022,z),(x+.022,z),.254,1.829,'#394641')
 for i in range(12):
  x=210.046+5.191*i
  z=-511.481+1.113*cos(i*2.97)
  scale=1.978 if i in [3,7] else 1.257+.312*cos(7.13*i)
  s.place('Way tree',x,.041,z,.61*i,scale)
  for j in range(6):s.place('Privet',x+1.102*cos(j*1.047),.047,z+.961*sin(j*1.047),x+j*.759,1.193+.137*sin(2.074*j))
 for i in range(24):
  x=202.467+3.627*i;z=-534.083+.192*sin(2.79*i)
  if northwalk.distance(Point(x,z))>1.23:
   s.place('Way tree',x,.047,z,i*3.148,1.15+.372*sin(2.03*i))
 for k in range(65):
  x=211.127+k*.948
  s.place('Privet',x,.054,-514.142+.157*sin(k*.48),angle=k*.972,scale=1.363+.287*sin(k*.36))
 for i in range(25):
  x=216.742+i*3.347
  if i%5!=0 and not 240<x<256:s.place('Braced sapling',x,.021,-493.825,i,1.216+.166*sin(i))
  if 246<x<257:continue
  for j in range(3):
   z=-486.03-j*.671
   if southwalk.distance(Point(x,z))>1.186:
    s.place('Privet',x+.19*cos(j),.019,z,i*1.027+j,1.489+.16*cos(i+j))
 for z in np.arange(-536.119,-505.17,1.093):
  for x in (281.63,357.22):
   if -521.716<z<-517:continue
   if walks.distance(Point(x,z))>.63:s.place('Privet',x,.056,z,z*1.48,1.774+.103*cos(6*z))
 for x,z in [(280.69,-510.1),(281.65,-528.312),(353.98,-507.427),(348.66,-535.302),(365.831,-512.609),(370.392,-492.681)]:
  s.place('Way tree',x,.082,z,x+z,1.46)
 for x,z in [(217.572,-532.14),(255.612,-532.12),(273.27,-511.43),(230.647,-486.31),(267.93,-486.35)]:
  s.place('Dwarf maple',x,.075,z,.73*z,1.021)
 garden_shade(s,250.871,-488.163)
 for i in range(3):s.place('Reading seat',243.994+i*12.733,.151,-506.485,pi,.96)
 s.protect(road.union(walks),'North access lane and garden paths',.377)
 s.protect(rect(198.954,-531.342,280.861,-514.244),'North court')

def build(s):
 if s.key!='xueyuan':return []
 for lab,b,n in [('Baiyan',(132,-498,196,-466),1700),('Shining Tower',(399,-485,452,-429),2103),
                   ('Eastern annex',(216,-490,229,-433),140)]:
  s.edit({59},lambda m,v,l,h,c:within(l,h,b),'North rebuild | '+lab)
  assert s.strip[-1]['removed']==n,(lab,s.strip[-1])
 baiyan(s);shining(s);annex(s);alumni(s);north_path(s);apron(s)
 s.notes.append(dict(section='North courtyard',source=AL,refittedG103Faces=10530,
    originalEnvelope=[306,-531,351,-508],fountainCentre=[294.31,-519.50],
    limits='保留原五券与东侧单券，按两块屋面相对宽度压缩高区，西部改低露台。'))
 def view(id,k,title,t,e,fov,src,description,aspect=1.21):
  return dict(id=id,code='refine-obs-north-'+k,title=title,target=t,eye=e,fov=fov,url=src,aspect=aspect,
   description=description,sourceTitle={B1:'中湾智地物业 · 柏彦大厦',B2:'中湾智地物业 · 世宁大厦',
      BJ:'办公网 · 柏彦大厦街景与大堂入口',SN:'世宁大厦 · 项目街景',AL:'北航总务部 · 校友之家与友园',RD:'北航总务部 · 原第三馆及周边环境'}[src])
 return [
  view('KJ101','baiyan','北四环看柏彦大厦',[162,46,-483.52],[104.43,23.8,-582.67],53,BJ,
       '面向北四环的玻璃幕墙分段向上卷起，浅色的端墙上排列着窄横窗。屋面转弯的位置由街景估算。'),
  view('KJ101','crown','柏彦弧形冠部',[151.17,79.93,-489.68],[108.24,100.871,-518.625],49,B1,
       '从侧后方看，弧形冠部与端墙之间有一道深槽，向上逐段错开。屋顶背面的设备按航片估计。'),
  view('KJ101','foyer','旋转门和弧形踏步',[164.,2.32,-466.93],[166.481,2.338,-455.112],46,BJ,
       '金属门框中间嵌着旋转门，两侧各有一扇平开门，弧形踏步沿铺地展开。入口朝向按环境推定。'),
  view('KJ102','shining','世宁大厦的圆弧幕墙',[428.6,40.19,-462.317],[502.541,19.173,-552.691],55,SN,
       '从路口看，浅色横向楼带绕过圆角，转角中段是竖向分格的蓝玻璃。临近顶部可见一整条深色窗带。'),
  view('KJ102','returns','竖排楼名与凹廊',[402.396,65.267,-482.475],[365.17,54.13,-517.7],49,B2,
       '西北转角竖排“北航世宁”，两边各有一列向内收的窄廊。栏板和层高按相片比例估计。'),
  view('KJ102','roof','世宁屋面退台',[427.77,79.187,-456.83],[398.143,133.87,-402.851],51,SN,
       '东北角为弧面，西南角切去一角。高区周边有一道围边，内部高低错落，机房轮廓参考航片。'),
  view('XY-N-BY','annex','柏彦东附楼的浅色檐口',[216.682,1.806,-443.272],[210.496,2.41,-433.296],53,RD,
       '靠近蓝色楼牌的一端，白色落水管沿檐口折下，墙面有连续的竖缝与深色窗框。照片可见的一段在组团中的位置为推定。'),
  view('G103','west','友园喷泉和西侧门廊',[305.73,3.976,-519.63],[281.963,3.526,-519.97],50,AL,
       '友园位于校友之家西边。三组门窗上方是屋面庭院，低矮绿篱环绕着石质叠水池。'),
  view('G103','summer','屋面庭院',[312.062,9.469,-520.439],[299.224,16.626,-509.183],53,AL,
       '西侧低层屋面有伞座、桌椅和花箱。座椅数量与摆法依照片近似，使用情况以现场为准。'),
  view('XY-NORTH-GARDEN','pavilion','木质庭廊',[250.812,1.771,-488.61],[243.092,2.21,-496.4],47,RD,
       '小径旁的庭廊一端由细长的木条围合，另一端接浅色墙。后方有一条木质长凳。'),
  view('XY-NORTH-GARDEN','parking','树荫下的停车区',[228.79,3.184,-522.754],[280.43,4.025,-522.931],42,RD,
       '原第三馆片区改造时新增了52个地面车位。中间车道可见黄色虚线，停车区和南侧车道间有树木和绿篱。'),
  view('XY-NORTH-GARDEN','layout','从柏彦到校友之家',[272.1,4.517,-512.154],[281.873,83.693,-426.56],54,RD,
       '北边是林间小径，南边的路通向校友之家。两侧车位之间穿插树池，车道之间保留绿地。')
 ]

def catalog(byid,add,ref,pose):
 byid['KJ101'].update(foot=[dict(shell=[[round(x,3),round(z,3)]for x,z in bai_path()])],
  facade='北面可以看到蓝灰色玻璃沿弧角转到浅色端墙。中间有深色直缝，首层门前有弧形台阶与旋转门。',
  roof='面向北四环的一侧向上卷起，分段的弧形肋板在端部收低。背面保留设备平台。',
  limits='轮廓取自校图，顶部曲率、窗格、层高及大堂朝向按实景估计。楼层资料不一，未当作实测数据。')
 byid['KJ101']['aliases']+=['柏彥大厦','柏彦','柏彦楼']
 byid['KJ102'].update(foot=[dict(shell=[[round(x,3),round(z,3)]for x,z in sn_path()])],
  facade='横向银灰色带在东北转为圆弧玻璃。西北与东南转角能看到竖排“北航世宁”和两列退入楼体的凹廊。',
  roof='顶端有一圈浅色围边，西南角切角，中央设备区下沉。',
  limits='物业注明地上22层，凹廊的进深、屋顶设备高度和首层入口尺度依据实景与航片近似。',top=85.12)
 byid['KJ102']['aliases']+=['北航世宁','世宁']
 byid['XY-N-BY'].update(name='柏彦大厦东附楼及相邻平房',facade='靠近柏彦大厦的一侧为平直浅檐，蓝底楼牌和沿墙雨水管分列在窄窗旁。',
  roof='低平屋面后方可见相邻的双坡顶。',
  limits='校方注明东附楼为单层、187平方米。地图合并显示相邻的一组平房，具体分界、楼牌所在端与门位为估计。')
 byid['XY-N-BY']['aliases']+=['柏彦东附楼','柏彦大厦东附楼','开标评标室','柏彦大厦东侧低屋组']
 b=byid['G103'];b.update(target=[335.02,8.5,-519.5],top=19.804,
   facade='南面有五组拱券，东端是单券。西侧门廊的三组斜格亮窗面向友园，绿篱围着园中的叠水喷泉。',
   roof='西侧退低为铺木地板的屋面庭院，有玻璃栏杆和遮阳伞。东侧高区保留原有拱顶。',
   limits='屋面高度参照改造前的北配楼。两块屋面的分界、喷泉细部、庭院桌椅位置和绿篱范围依照片估计。')
 b['aliases']+=['友园','友园喷泉','校友之家庭院','校友之家西门','校友之家屋面庭院']
 for v in b.get('near',[]):
  if v[3].get('code')=='xy3alumni':
   v[1:3]=[[335.05,9.124,-507.69],[336.992,12.843,-483.22]]
   v[3].update(fov=57,aspect=1.37)
 area=add('XY-NORTH-GARDEN','原第三馆北侧绿地与停车区',[198.88,-540.8,280.939,-485.246],
   [242,1.21,-516],[243,62.08,-450],52,'柏彦大厦东侧，校友之家和友园以西。',
   '北侧是林间弯路，停车区和东西向道路之间留有树带。道路以南的小径连接一座木质庭廊。',
   ['XY.NorthSide','XY.M','XY.S'],aliases=['北部绿地','第三馆停车场','三馆停车场','木质庭廊','柏彦停车区','原三馆'],
   kind='garden',level='direct',top=1.18,limits='52个车位为校方工程记录，分组、出入口和庭廊在路径上的具体位置为近似。这里不提供停车引导或实时车位信息。')
 area['foot']=[dict(shell=[[199,-541],[281,-541],[281,-486],[229,-486],[229,-493],[214,-493],[214,-502],[199,-502]])]


def apron(s):
 """Principal road edges, tree belts and entrance drives visible all year."""
 g=s.static;g.begin('North | courtyard road edges and terrace planting')
 # Forecourt surfaces are separate from the perimeter road at the edge of the map.
 grass=sh.union_all([rect(130.8,-457.721,202.72,-444.72),rect(397.64,-534.61,476.61,-502.61),
                     rect(231.02,-484.42,301.48,-421.58)])
 g.poly(grass,.051,'lawn:#92a666')
 court=sh.union_all([rect(125.14,-512.19,201.942,-444.567),rect(200.832,-459.141,204.267,-446.219)])
 g.poly(court,.056,'tile:#b9b8ac')
 road=sh.union_all([rect(123.234,-510.6,129.144,-421.093),rect(123.252,-458.36,204.19,-451.84),
                    rect(128.38,-509.42,199.43,-503.14)])
 g.poly(road,.098,'road:#777b77')
 for z in [-457.99,-452.067]:
  g.flat(166.643,z,74.73,.116,.118,'#ebead6')
 for u in range(14):g.flat(132.629+5.148*u,-455.106,2.173,.111,.125,'#ede9d8')
 # A clear passage between the main drop-off and the east-side road.
 for z in [-502.046,-461.503,-448.219]:
  for i in range(6):
   x=132.929+i*12.237
   g.box(x,.137,z,3.157,.174,2.637,'#adaf9d')
   g.disk(x,z,1.186,.236,'#70614e',16)
   s.place('Way tree',x,.193,z,3.017*i+z,.993+.11*cos(4.342*i+z))
 # Pale westward approach and a second court north of the curving glass.
 line=LineString([(387.111,-498.53),(426.32,-498.53),(447.84,-498.53),(458.617,-497.29),
                  (466.28,-493.71),(471.13,-487.508),(473.847,-480.601),(473.847,-437.86),
                  (473.06,-425.74),(468.94,-418.451),(462.423,-414.72),(395.854,-414.72)])
 court=rect(395.468,-503.091,479.78,-411.744)
 g.poly(court,.053,'tile:#b6b9b4')
 surface=line.buffer(3.454,quad_segs=4)
 g.poly(surface,.139,'road:#71726d')
 g.poly(surface.buffer(.17,quad_segs=3).difference(surface),.167,'#ccccc4',.071)
 for i in np.arange(8.31,line.length-1.93,5.48):
  a=line.interpolate(i);b=line.interpolate(i+2.273)
  g.stroke(a.x,a.y,b.x,b.y,.156,.108,'#e0d5a1')
 for x in [405.821,423.87,452.11,469.11]:
  for i in range(6):g.flat(x+.37*i,-498.53,.216,5.361,.162,'#e7deca')
 for x,z in [(396.92,-469.41),(396.941,-459.66),(396.942,-446.3),(449.32,-492.73),
             (436.601,-492.933),(396.703,-491.113),(405.23,-422.426),(414.386,-422.568),
             (423.11,-422.30),(432.92,-422.313),(442.63,-422.29),(451.41,-422.31),
             (465.653,-481.71),(465.721,-470.07),(465.41,-459.58),(465.36,-448.51),
             (465.231,-437.585),(464.962,-429.67)]:
  g.box(x,.151,z,2.991,.181,2.998,'#b8b8a6')
  g.disk(x,z,1.262,.257,'#615441',18)
  s.place('Way tree',x,.151,z,.214*z,1.176+.156*cos(.68*x+.87*z))
  for k in range(4):s.place('Privet',x+.893*cos(k*1.57),.233,z+.881*sin(k*1.57),k+x,1.168)
 # Saw-cut facade joints on the roof deck and low service screens.
 for i in range(6):
  g.flat(426.48,-439.95-i*4.439,31.5,.064,79.562,'#697478')
 for j in range(7):g.flat(414.138+4.237*j,-452.714,.047,21.736,79.57,'#737e7e')
 for x,z in [(143.,-512.71),(193.09,-512.81),(387.13,-503.43),(467.54,-490.83),
             (478.553,-454.1),(450.61,-419.492)]:
  s.place('Street standard',x,.05,z,pi if z<-493 else 0,.987)
 for i in range(37):
  x=111.38+i*10.09;z=-538.064+1.620*cos(3.785*i)
  if 195.<x<374.:continue
  s.place('Way tree',x,.065,z,.364*i,1.267+.319*sin(i))
 for x in [243.88,260.472,277.904,289.793]:
  for i in range(4):
   s.place('Way tree',x+2.416*cos(i*.337+x),.062,-468.414+10.797*i+1.593*sin(x*i),i+x,1.082+.292*sin(x+i))
 # Recessed window uprights, lower doorstep grilles, and stone joints.
 for i in range(7):
  g.flat(160.604+i*1.132,-464.991,.016,3.93,.349,'#a7a99f')
 for r,y in [(6.061,.354),(6.402,.267),(6.674,.181)]:
  g.arc(163.96,-467.77,r,y,.044,'#848b89',.326,pi-.326,42)
 for k in range(12):g.flat(164,-463.128+k*.052,2.441,.031,.358,'#777e80')
 for k in (-1,1):
  for x in [164+1.873*k,164+4.371*k]:
   g.box(x,1.901,-466.961,.061,3.07,.077,'#d2d5d3')
  g.box(164+1.586*k,1.68,-467.105,.106,2.659,.113,'#c2c8c7')
 for y in [3.174,3.419]:
  g.box(164,y,-466.91,8.96,.069,.062,'#d1d2ce')
