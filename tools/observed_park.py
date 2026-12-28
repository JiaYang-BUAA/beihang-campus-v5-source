"""Shahe museum outdoor park. Unpowered exhibits for visual orientation.

The positions are the existing 2026 survey anchors. Contours in the local
model frame are artistic estimates of the outside as displayed, not aircraft
specifications. Only the public-facing appearance of the exhibits is drawn.
"""
from observed_mesh import *
CAMPUS='https://news.buaa.edu.cn/info/1002/64648.htm'
CLASS='https://news.buaa.edu.cn/info/1004/65397.htm'
PHOTO='https://finance.sina.com.cn/jjxw/2025-05-09/doc-inevxvrw7630006.shtml'
OLD='https://ltx.buaa.edu.cn/info/1090/13028.htm'
AERIAL='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=116.26701185%2C40.15133207%2C116.26973852%2C40.15341616&bboxSR=4326&imageSR=3857&size=773%2C773&format=jpg&f=image'
SITES=[(397.12,69.21,178,1.),(351.64,78.06,178,1.),(244.5,91.,-9,.98),
       (258.42,82.31,-6,1.129),(269.29,70.01,2,1.075),(305.83,60.16,41,.959),
       (340.26,56.83,135,1.087),(286.41,96.18,-21,1.36),(306.11,93.04,-39,1.17),
       (319.32,97.23,-86,1.034),(335.73,96.74,170,.86),(350.17,100.43,-145,.906)]
# Survey face intervals include the park but exclude the adjacent motto stone.
START,COUNT=779414,91048
FINGERPRINT='ea5a071c8c0fbe0107c6a24a103bb9c4f07165d32a8f297580d6618aaf087a44'
ARCS={1:(379.761,50.24,414.531,88.064),2:(333.871,61.292,368.994,94.237),
      3:(238.433,84.064,249.495,98.048),4:(251.02,73.447,264.877,91.125),
      5:(260.003,61.72,277.723,78.31),6:(299.911,54.301,310.548,65.534),
      7:(334.035,50.162,346.928,63.055),10:(311.755,91.047,326.844,103.855),
      12:(345.603,96.197,355.038,105.131)}
WHITE='#e1e0d7'
RED='#b63c30'
BLUE='#263e69'
SMOKE='#344e5e'
GREY='#9fa9a9'
DARK='#34393b'
OLIVE='#465949'
GLASS='pane:#395367'
WHEEL='#2d3236'
YELLOW='#e3b13c'

def archive(s):
 # Some of the aircraft bounding boxes overlap in plan, including parts
 # of the display labels and the decorative round path. Compare original
 # flat vertex colours as well as the complete triangle and the face hash.
 prim=next(i for i,r in enumerate(s.d['meshes'][0]['primitives'])if r['material']==53)
 if prim not in s.cache:s.edit({53},lambda *args:None,'museum survey')
 data,index,keep=s.cache[prim];cut=slice(START,START+COUNT)
 sub=index[cut];v=data[sub]
 assert digest(v.tobytes())==FINGERPRINT and keep[cut].all()
 p=s.d['meshes'][0]['primitives'][prim]
 c=array(s.d,s.b,p['attributes']['COLOR_0'])[sub[:,0],:3]
 low,high=v.min(1),v.max(1)
 def tone(seq):
  result=np.zeros(COUNT,bool)
  for name in seq.split():
   a=np.frombuffer(bytes.fromhex(name),dtype=np.uint8)/255
   rgb=np.rint(255*np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92))
   result|=(c==rgb).all(axis=1)
  return result
 def group(i):
  x,z,X,Z=ARCS[i]
  return within(low,high,(x-.003,z-.003,X+.003,Z+.003))
 lawn=tone('89955b 7e904d c7b698 85984e c1b596')
 cards=tone('c7cbca d1d1c8 dadbd9 e2e5e2 7785a1 858988')
 assert lawn.sum()==1972 and cards.sum()==1728
 rebuild=np.logical_or.reduce([group(i) for i in (3,4,5,6,7,10,12)])
 # Keep #1, #2 except the cockpit and nose glazing and the Y-8 flag, propellers
 # and thin stripe. The portholes, livery and wing shapes stay in the archive.
 a=group(1)&(tone('e1b45f')|(tone('ac4436')&(low[:,1]>8.6))|tone('817f72 aa5142 a4aeb0 355578 516570 b8c1c3') |
             (tone('223849')&(high[:,0]<389.1)))
 b=group(2)&(tone('4f6366 223849 e0e0d5')|(tone('b8c1c3')&(high[:,0]<342.31)))
 removed=lawn|cards|rebuild|a|b
 assert np.sum(a)==4452 and np.sum(b)==4588,(a.sum(),b.sum())
 # No changes to either of the two separate historical display cradles.
 protected=within(low,high,(247.46,54.94,266.61,59.58))|within(low,high,(261.307,46.06,267.836,52.6))
 assert not np.any(removed&protected&~lawn)
 keep[cut][removed]=False
 s.strip.append(dict(tag='Museum lawn, signs and surveyed airframe replacements',mat=53,
                     removed=int(removed.sum()),primitive=prim))
 s.notes.append(dict(section='Outdoor aviation museum',source='evidence/observed-park.json',
                     lawn=int(lawn.sum()),signs=int(cards.sum()),retained=int(COUNT-removed.sum()),
                     archiveSha256=FINGERPRINT,centres=[list(i[:2]) for i in SITES]))

def rotation(a):
 t=math.radians(a)
 return np.array([[cos(t),0.,sin(t)],[0.,1.,0.],[-sin(t),0.,cos(t)]])
def orient(k,p,y0=0):
 x,z,a,scale=SITES[k-1]
 return (np.array(p)*scale@rotation(a)+[x,y0,z]).round(4).tolist()
def exhibit(s,k,func,bottom):
 src=Geometry('shahe');src.begin('exhibit')
 func(src)
 g=s.static;g.begin('Museum | SH-AIR%02d'%k)
 x,z,a,scale=SITES[k-1]
 n=0;lo=np.full(3,np.inf);hi=-lo
 for col,values in src.parts.items():
  v=np.concatenate(values)
  v=(v*scale@rotation(a)+[x,bottom,z]).astype('f')
  lo=np.minimum(lo,v.min((0,1)));hi=np.maximum(hi,v.max((0,1)))
  g.parts[col].append(v);n+=len(v)
 g.stats[g.section]+=n
 s.notes.append(dict(section=g.section,bottom=bottom,bounds=[lo.round(4).tolist(),hi.round(4).tolist()]))
 assert lo[1]>-.01 and hi[1]<15,(k,lo,hi)

def shell(g,profile,col,n=20,z=0,lower=None):
 # Each ring is a traced silhouette section in the display model.
 v=[];cross=np.arange(n)*2*pi/n
 for x,y,w,h in profile:
  v.extend(np.c_[np.full(n,x),y+h*np.sin(cross),z+w*np.cos(cross)])
 for side in (0,1):
  f=[]
  for k in range(len(profile)-1):
   for j in range(side*n//2,(side+1)*n//2):
    a=k*n+j;b=k*n+(j+1)%n
    f.extend(((a,b,b+n),(a,b+n,a+n)))
  g.raw(v,f,'skin:'+(col if side==0 else (lower or col)))
 for row in (0,len(profile)-1):
  g.raw(v,[[row*n,row*n+i,row*n+i+1]for i in range(1,n-1)],col)

def side(profile,x,y,sign,offset=.014):
 X,Y,W,H=np.asarray(profile).T
 a=np.interp(x,X,Y);w=np.interp(x,X,W);h=np.interp(x,X,H)
 return (x,y,sign*(offset+w*np.sqrt(max(.02,1-((y-a)/h)**2))))
def stripe(g,profile,pts,depth,col,offset=.019):
 for sig in (-1,1):
  def p(u,j):return side(profile,u[0],u[1]+j*depth*.5,sig,offset)
  for a,b in zip(pts,pts[1:]):g.quad(p(a,-1),p(b,-1),p(b,1),p(a,1),col)

def porthole(g,profile,x,y,rx,ry,round=False):
 for sig in (-1,1):
  for r,off,c in [(1.106,.033,'#808c8a'),(1.,.049,'#253a47')]:
   if round:
    v=[side(profile,x+r*rx*cos(a),y+r*ry*sin(a),sig,off)for a in np.linspace(0,2*pi,13)[:-1]]
   else:
    v=[side(profile,x+r*rx*u,y+r*ry*w,sig,off) for u,w in [(-1,-1),(-1,1),(1,1),(1,-1)]]
   g.raw(v,[[0,i,i+1]for i in range(1,len(v)-1)],c)
def canopy(g,rows,rim='#afbdc3',color=GLASS,join=False):
 # Non-circular cockpit facets; keep highlights narrow along the frames.
 for j,(a,b)in enumerate(zip(rows,rows[1:])):
  for k,(u,v)in enumerate(zip(a,a[1:])):g.quad(u,v,b[k+1],b[k],color if k%2 else 'pane:#365368')
 for row in (rows[:-1] if join else rows):
  for u,v in zip(row,row[1:]):g.pipe(u,v,.031,rim,5)
 for col in zip(*rows):
  for u,v in zip(col,col[1:]):g.pipe(u,v,.033,rim,5)

def aerofoil(g,seq,col,lower=None):
 for sign in [-1,1]:
  # Rounded tips with a softly crowned upper surface instead of flat plates.
  rings=[]
  for w,x,X,y,t in seq:
   a=np.arange(12)*pi/6
   rings.append(np.c_[x+(X-x)*(.5+.5*np.cos(a)),y+t*np.sin(a)*(.42+.112*np.cos(a)),np.full(12,w*sign)])
  for i in (0,1):
   f=[]
   for k in range(len(rings)-1):
    for j in range(i*6,i*6+6):
     a=12*k+j;b=12*k+(j+1)%12
     f.extend(((a,a+12,b+12),(a,b+12,b)))
   g.raw(np.vstack(rings),f,'skin:'+(col if i==0 else (lower or col)))
  g.raw(rings[-1],[[0,i,i+1]for i in range(1,11)],col)
def plate(g,points,z,t,col):
 p=Polygon(points);assert p.is_valid
 v,f=tri(p)
 for sign in (-1,1):g.raw(np.c_[v,np.full(len(v),z+sign*t/2)],f,col)
 for (x,y),(X,Y) in zip(points,points[1:]+[points[0]]):
  g.quad((x,y,z-t/2),(X,Y,z-t/2),(X,Y,z+t/2),(x,y,z+t/2),col)

def screw(g,x,y,z,r,count,deg,metal=BLUE,ends=YELLOW,hub=RED):
 # Stopped blades, each with a swept edge and a separate painted tip.
 for i in range(count):
  a=math.radians(deg)+i*2*pi/count
  def point(l,w,p=0.):return (x+r*(.093*w+p),y+r*(l*cos(a)-w*sin(a)),z+r*(l*sin(a)+w*cos(a)))
  stations=[(.093,.022,-.033),(.266,.068,-.058),(.638,.099,-.039),(.923,.085,.004),(.991,.071,.026)]
  for j,(a0,b)in enumerate(zip(stations,stations[1:])):
   c=metal if j!=3 else ends
   def p(a,k,d):return point(a[0],a[k],d)
   for d in (-.014,.014):g.quad(p(a0,1,d),p(a0,2,d),p(b,2,d),p(b,1,d),c)
   for k in (1,2):g.quad(p(a0,k,-.014),p(a0,k,.014),p(b,k,.014),p(b,k,-.014),c)
  g.quad(point(.991,.071,-.014),point(.991,.026,-.014),point(.991,.026,.014),point(.991,.071,.014),ends)
 g.pipe((x-.082*r,y,z),(x+.014*r,y,z),.145*r,'#b8c1c2',12)
 g.orb(x+.086*r,y,z,.149*r,.108*r,.108*r,hub,14,6)

def wheel(g,x,z,r,anchor,col='#697274',chock=True,shoe=False):
 # Flatten at the ground. All wheel pads are visible above the grass.
 lift=.041 if shoe else .012
 if shoe:g.box(x,.012,z,r*3.71,.058,2.983*r,'#af9581')
 y=lift+r*.981;depth=.393*r
 g.pipe((x,y,z-depth),(x,y,z+depth),r,WHEEL,18)
 for sign in (-1,1):
  for ratio,dist,c in [(.617,.409,'#444a47'),(.462,.443,col),(.213,.479,'#272e30')]:
   g.pipe((x,y,z+sign*r*(dist-.038)),(x,y,z+sign*r*dist),r*ratio,c,12)
 g.pipe((x,y,z),anchor,max(.031,.123*r),col,7)
 if chock:
  for sig in (-1,1):
   plate(g,[(x+sig*r*.508,lift),(x+sig*r*1.33,lift),(x+sig*r*1.09,lift+r*.55)],z,r*.98,'#c5a149')
def pennant(g,x,y,z,w):
 # Five pointed yellow stars on a red 3:2 panel. The emblem on the two
 # faces is read in the local direction of each photographed display.
 h=w*2/3
 sign=1 if z>0 else -1
 g.box(x,y,z,w,h,.022,'#be332b')
 for i,(u,v,r) in enumerate([(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]):
  cx=x+sign*(u-15)*w/30;cy=y+(10-v)*w/30
  t=pi/2 if i==0 else math.atan2(v-5,sign*(5-u))
  vertices=[(cx,cy,z+.013*sign)]
  for k in range(10):
   a=t+k*pi/5;d=w/30*r*(.382 if k%2 else 1.)
   vertices.append((cx+d*cos(a),cy+d*sin(a),z+.013*sign))
  g.raw(vertices,[[0,k+1,(k+1)%10+1]for k in range(10)],'#f9d054')

def blister(g,profile,ribs,body,glaze,lower=False):
 # Segmented museum glazing follows the end of the original silhouette.
 n=32
 def ring(stage,t):
  x,y,w,h=stage;return (x,y+h*sin(t),w*cos(t))
 for i,(u,w) in enumerate(zip(profile,profile[1:])):
  for j in range(n):
   a=j*2*pi/n;b=(j+1)*2*pi/n
   color=glaze if (j//4+i)%2 else 'pane:#51717e'
   g.quad(ring(u,a),ring(u,b),ring(w,b),ring(w,a),color)
  if i>0:
   for j in range(n):
    g.pipe(ring(u,2*pi*j/n),ring(u,2*pi*(j+1)/n),.024,body,5)
  for j in range(ribs):
   a=j*2*pi/ribs
   if lower and .17<sin(a) and i==0:continue
   g.pipe(ring(u,a),ring(w,a),.023,body,5)
 end=profile[-1]
 g.raw([ring(end,j*2*pi/n) for j in range(n)],[[0,i,i+1]for i in range(1,n-1)],glaze)

def flightdeck(g,profile,x0,x1,x2,rise,rim):
 X,Y,W,H=np.asarray(profile).T
 def row(x,d):
  width=np.interp(x,X,W);height=np.interp(x,X,H);c=np.interp(x,X,Y)
  return [(x+dx*rise,c+v*height+rise*d,w*width) for dx,v,w in
          [(-.16,.397,-.968),(-.05,.895,-.653),(.035,1.,0),(-.05,.895,.653),(-.16,.397,.968)]]
 rows=[row(x0,.042),row(x0+.256*(x1-x0),.379),row(x1,.587),row(x1+(x2-x1)*.512,.451),row(x2,-.024)]
 canopy(g,rows,rim)
 # A narrow solid roof between the side glazing.
 for a,b in zip(rows[:2],rows[1:3]):
  for k in (1,2):
   def up(p):return (p[0],p[1]+.018,p[2])
   g.quad(up(a[k]),up(a[k+1]),up(b[k+1]),up(b[k]),rim)

def big(g):
 # The retainable part of the archived fuselage is left in place.
 f=[(-17.2,5.7,.18,.24),(-16.06,5.64,.58,.68),(-12.78,5.11,1.01,1.15),
    (-7.8,3.89,1.69,1.73),(-4.5,3.59,1.932,2.06),(8.41,3.59,1.945,2.06),
    (11.43,3.65,1.766,1.96),(14.2,3.69,1.326,1.35),(16.69,3.57,.73,.79),(17.22,3.58,.239,.34)]
 for d,y in [(.173,.0),(.044,-.167)]:
  stripe(g,f,[(-15.132,5.44+y),(-12.78,4.848+y),(-7.8,3.65+y),(-4.5,3.302+y),
             (7.82,3.302+y),(9.514,3.35+y),(8.368,4.183+y),(11.43,4.146+y),
             (14.2,4.08+y),(15.54,3.99+y),(16.309,3.941+y)],d,BLUE,.045)
 stripe(g,f,[(9.226,3.934),(11.43,3.883),(14.2,3.836),(16.119,3.79)],.057,BLUE,.044)
 flightdeck(g,f,10.611,12.636,14.074,.736,'#d6d6cf')
 blister(g,[(15.934,3.53,1.004,1.05),(16.567,3.53,.947,.961),
            (17.045,3.562,.779,.791),(17.423,3.576,.421,.451),
            (17.537,3.587,.079,.128)],8,'#dbd8c9','#40535e')
 g.orb(12.685,1.983,.0,1.277,.52,1.051,'#d8d7ce',16,6)
 for i,sign in enumerate((-1,1)):
  for j,(z,x)in enumerate([(5.84,4.76),(11.39,3.73)]):
   screw(g,x+.122,4.68,z*sign,2.224,4,[29,47,23,38][i*2+j],'#839297','#d8b758','#bdc6c7')
  # One continuous canvas cover per wheel bogie, with folded corners.
  g.box(-2.597,.601,1.43*sign,2.397,.932,1.009,'#27704e')
  for xx in (-3.337,-2.28):
   g.box(xx,.638,1.966*sign,.051,1.112,.046,'#407f58')
  g.box(-2.579,.021,1.416*sign,2.753,.032,1.361,'#55704e')
  g.box(-3.101,.053,1.382*sign,1.67,.085,1.226,'#31573e')
  # The tail marking is visible in the reverse-angle museum photograph.
  g.label('2020147',(-13.301,8.303,.137*sign),1.813,'#96382d','south' if sign>0 else 'north')
 g.box(-13.752,11.141,.0,2.067,.13,.198,BLUE)
 for sig in (-1,1):pennant(g,-13.479,9.313,.104*sig,1.837)
 g.box(11.004,.45,0,1.198,.802,.826,'#2b7156')
 for sign in (-1,1):
  g.box(10.898,.072,sign*.433,1.22,.097,.072,'#386345')

def silver(g):
 f=[(.31,3.43,1.46,1.50),(10.88,3.43,1.51,1.54),(14.93,3.43,1.247,1.29),(16.79,3.39,.771,.91),(17.46,3.36,.359,.422)]
 flightdeck(g,f,11.029,13.113,14.821,.829,'#a6aba5')
 blister(g,[(15.86,3.25,1.102,1.226),(16.667,3.33,.97,1.137),(17.296,3.329,.872,.978),
            (17.736,3.376,.729,.742),(17.811,3.421,.512,.581)],10,'#aeb2a7','#3b4449')
 g.orb(12.774,2.046,0,1.852,.476,.958,'#b6bbb4',20,6)
 for sig in (-1,1):
  # The three dark bands between cockpit windows and the front display panel.
  if sig<0:
   for j in range(3):
    x=14.799+.319*j
    porthole(g,f,x,3.713,.094,.194)
  g.box(11.701,.048,.014+sig*.369,.964,.113,.081,'#555956')
  for x in (-3.378,-2.709):
   g.pipe((x,.451,sig*4.967),(x+.115,3.391,sig*4.68),.064,'#626f74',6)
   g.pipe((x,.484,sig*4.756),(x,.484,sig*5.176),.441,'#333638',16)
   g.pipe((x,.484,sig*5.166),(x,.484,sig*5.194),.215,'#747972',11)
 g.box(-12.4,7.55,.117,2.613,.043,.022,'#83857a')
def vintage(g):
 c='#b4bec1'
 p=[(-6.583,.816,.187,.199),(-5.25,.983,.351,.374),(-2.318,1.472,.683,.697),
    (.52,1.928,.915,.902),(2.762,2.271,.858,.874),(3.889,2.413,.765,.734),
    (5.173,2.462,.397,.419),(5.587,2.417,.091,.114)]
 shell(g,p,c,24,lower='#909c9d')
 aerofoil(g,[(0,-1.727,2.11,1.34,.442),(2.52,-1.357,2.04,1.473,.375),
    (6.42,-.975,.94,1.898,.201),(7.43,-.786,.285,2.08,.063)],'#b9c2c3','#929da1')
 aerofoil(g,[(0,-6.22,-4.039,1.046,.139),(2.132,-6.532,-5.029,1.211,.08),(2.379,-6.357,-5.649,1.32,.059)],c)
 wing=[(-6.487,.914),(-6.085,2.475),(-5.689,3.064),(-5.27,3.328),(-4.61,3.321),
       (-4.184,3.09),(-3.909,2.52),(-3.632,1.552),(-3.403,1.302)]
 plate(g,wing,0,.147,c)
 for sig in (-1,1):
  z=.077*sig
  g.quad((-6.069,2.412,z),(-6.109,2.251,z),(-3.934,2.38,z),(-4.019,2.69,z),'#d69c41')
  g.beam((-5.661,3.035,z),(-5.698,1.13,z),.021,.018,'#757d79')
  zz=2.285*sig
  shell(g,[(-.116,1.484,.316,.347),(.919,1.561,.537,.54),(2.289,1.776,.533,.551),(2.88,1.915,.459,.497)],c,20,zz)
  shell(g,[(2.478,1.822,.543,.571),(2.604,1.859,.515,.548)],'#c99138',18,zz)
  screw(g,2.966,1.937,zz,1.277,3,33 if sig<0 else 8,'#3e474b','#d5b856','#b0b4af')
  wheel(g,1.487,zz,.368,(1.36,1.45,zz),col='#495752',chock=False)
  g.pipe((1.446,.366,zz),(.21,1.361,zz),.047,'#6e766f',6)
 wheel(g,-5.649,0,.196,(-5.397,.851,0),chock=False)
 for i in range(4):porthole(g,p,2.216-i*.913,2.462-.137*i,.173,.176)
 flightdeck(g,p,3.118,3.941,4.935,.342,'#b3babb')

def teal(g):
 blue='#318094';green='#387f73';under='#357490'
 p=[(-6.354,1.032,.183,.159),(-4.877,1.158,.46,.473),(-1.797,1.594,.669,.629),
    (.236,2.206,.838,.81),(2.739,2.592,.837,.893),(4.216,2.663,.741,.765),
    (5.284,2.621,.458,.493),(5.562,2.637,.224,.272)]
 shell(g,p,blue,24,lower=under)
 aerofoil(g,[(0,-1.482,2.316,2.286,.427),(3.127,-1.34,2.102,2.419,.403),
               (7.349,-.897,.948,2.369,.192),(8.304,-.419,.439,2.357,.088)],green,under)
 aerofoil(g,[(0,-6.364,-4.351,1.178,.216),(2.834,-6.463,-4.729,1.292,.107)],green,under)
 flightdeck(g,p,.827,2.648,3.604,.542,'#608b86')
 blister(g,[(4.241,2.661,.824,.856),(4.943,2.612,.771,.818),(5.445,2.606,.565,.693),
            (5.755,2.59,.427,.51),(5.943,2.564,.155,.219)],8,'#88a29c','pane:#668f9d',True)
 for i,side0 in enumerate((-1,1)):
  zz=2.858*side0
  plate(g,[(-6.483,.487),(-6.822,1.557),(-6.759,2.36),(-6.518,2.901),(-6.21,3.062),
        (-5.9,2.989),(-5.706,2.587),(-5.291,1.339),(-5.381,.745),(-5.896,.462)],zz,.165,'#256355')
  g.pipe((-6.263,2.94,zz+.092),(-6.146,.614,zz+.092),.018,'#254e45',5)
  x=3.759
  shell(g,[(-1.137,1.933,.267,.362),(.093,2.057,.529,.684),(1.448,2.256,.659,.762),
           (2.889,2.391,.643,.726),(3.568,2.465,.552,.589)],blue,22,zz,under)
  g.pipe((3.435,2.462,zz),(3.648,2.462,zz),.521,'#2b4a53',16)
  g.pipe((3.615,2.462,zz),(3.686,2.462,zz),.441,'#252f36',18)
  wheel(g,1.19,zz,.428,(1.27,1.883,zz),col='#536060',shoe=True)
  for dx in [-.405,.405]:g.pipe((1.183,.443,zz+dx*.352),(1.71,1.744,zz+dx),.046,'#7a8b83',6)
  screw(g,x,2.461,zz,1.934,4,39 if i==0 else -14,'#253862','#e0b641','#bc3129')
 for u in [2.591,2.053,1.574]:porthole(g,p,u,2.847,.132,.183)
 wheel(g,-5.478,0,.224,(-5.097,.789,0),chock=False)


def heli(g):
 c='#47594a';dark='#374439';high='#556650'
 p=[(-8.05,3.297,.144,.224),(-6.961,3.236,.301,.363),(-4.017,2.99,.462,.5),
    (-2.216,2.695,.672,.867),(-1.628,2.364,.972,1.25),(-.95,2.217,1.17,1.376),
    (1.25,2.258,1.253,1.412),(2.39,2.252,1.19,1.389),(3.571,2.156,1.037,1.052),
    (4.315,2.023,.667,.702),(4.491,2.051,.19,.223)]
 shell(g,p,c,24,lower=dark)
 shell(g,[(-.997,3.173,.71,.311),(.513,3.501,1.022,.591),(1.38,3.593,1.085,.831),
          (2.387,3.579,.945,.741),(3.258,3.337,.717,.414)],high,16)
 for sig in (-1,1):
  if sig<0:
   for x in (.856,.048,-.722):porthole(g,p,x,2.382,.143,.155,True)
  for x in (-1.756,2.821):
   z=(1.592 if x<0 else .781)*sig
   wheel(g,x,z,.289,(x-.122,1.336,.59*z),col='#778378',chock=False,shoe=True)
   g.pipe((x,.32,z),(x+(-.689 if x>0 else .91),1.247,z*.453),.048,'#838e85',7)
  g.orb(1.784,1.818,sig*1.341,.585,.296,.213,dark,12,6)
  g.orb(2.167,2.359,sig*1.195,.265,.281,.133,'#2c352e',10,4)
  for i in range(4):
   a=pi/2*i+pi/4
   g.pipe((2.12+.323*cos(a),2.44+.369*sin(a),1.252*sig),(2.21+.31*cos(a),2.41+.367*sin(a),1.301*sig),.035,'#6b766e',6)
  # Painted roundel and pale strip on the visible side of the static exhibit.
  stripe0=[(-4.34,3.031),(-3.587,2.954),(-2.777,2.812),(-2.319,2.744)]
  if sig<0:stripe(g,p,stripe0,.163,'#ad4530',.048)
  g.orb(-3.337,2.921,sig*.589,.273,.214,.031,'#b04328',11,5)
  g.orb(-3.337,2.921,sig*.622,.112,.123,.019,'#edbf4a',9,4)
 # The windows of this cockpit stand above a rounded, louvred nose.
 for side0 in (-1,1):
  rows=[]
  for x,y,h,w in [(1.28,4.166,3.185,1.127),(2.278,4.244,3.137,1.132),
                   (2.892,4.129,3.072,.906),(3.348,4.017,3.086,.422),(3.402,4.016,3.062,.0)]:
   rows.append([(x,y,w*side0*.785),(x+.102,h+.567,w*side0*.99),(x+.164,h,w*side0*1.046)])
  canopy(g,rows,high,'pane:#2f4242',join=side0>0)
 g.box(4.393,2.293,0,.229,.537,.588,'#27352e')
 for u in np.arange(-.229,.263,.109):g.box(4.523,2.301,u,.062,.538,.034,'#536255')
 plate(g,[(-8.29,3.182),(-8.704,4.596),(-8.319,4.739),(-7.2,3.324)],0,.133,high)
 g.pipe((-8.169,3.739,-.431),(-8.169,3.739,.242),.115,'#4f5d55')
 for i in range(3):
  angle=i*2*pi/3+.57
  g.beam((-8.169,3.739,-.406),(-8.169+1.178*cos(angle),3.739+1.178*sin(angle),-.406),.061,.12,'#495248')
 g.post(.182,0,3.527,4.726,.177,'#71766a',12)
 for y,r in [(4.384,.354),(4.678,.322),(4.798,.185)]:g.post(.182,0,y,y+.124,r,'#4a5656',14)
 for i in range(4):
  a=i*pi*.5+.371
  def q(r,w=0.):return (.182+cos(a)*r-sin(a)*w,4.723+.083*min(1,r)-.992*(r/8.967)**2,sin(a)*r+cos(a)*w)
  g.pipe(q(.037),q(1.188),.083,'#6e756f',7)
  g.pipe(q(.43),(.18,4.249,0),.053,'#829084',6)
  for k in range(10):
   t=.841+k*.806;u=t+.806
   w=.22 if k else .121
   g.quad(q(t,w),q(t,-w),q(u,-.225),q(u,.225),'#50594f')
   g.beam(q(t,-w),q(u,-.225),.044,.061,'#404e44')
  g.quad(q(8.901,.225),q(8.901,-.225),q(9.274,-.204),q(9.274,.212),YELLOW)

def beijing(g):
 c='#dedfd8';red='#bd3a2d'
 profile=[(-6.56,2.581,.113,.15),(-5.283,2.313,.406,.469),(-3.894,2.144,.56,.609),
    (-1.918,2.107,.795,.826),(.279,2.142,.916,.942),(2.314,2.103,.88,.887),
    (3.553,2.018,.756,.747),(4.389,1.888,.651,.562),(5.368,1.838,.427,.366),(5.793,1.812,.142,.117),(5.887,1.807,.041,.048)]
 shell(g,profile,c,26,lower='#c3c8c2')
 aerofoil(g,[(.08,-1.511,1.521,1.445,.336),(2.692,-1.571,1.64,1.515,.379),
              (7.29,-1.427,.444,1.941,.151),(7.637,-.885,.196,2.043,.098),(7.711,-.577,.049,2.083,.053)],'#e3e1d8','#c4c9c7')
 aerofoil(g,[(.0,-6.794,-4.172,2.483,.21),(2.636,-6.522,-5.482,2.647,.103)],c)
 plate(g,[(-6.429,2.516),(-6.342,3.64),(-6.132,4.087),(-5.773,4.366),(-5.258,4.437),
     (-4.94,4.301),(-4.581,3.76),(-3.991,2.222)],0,.106,c)
 for sig in (-1,1):
  pennant(g,-5.52,3.639,sig*.072,.777)
  z=2.735*sig
  shell(g,[(-1.506,1.593,.242,.24),(.076,1.62,.534,.529),(1.677,1.735,.569,.569),
           (2.199,1.779,.587,.601)],'#d8d9cf',20,z)
  shell(g,[(1.91,1.77,.594,.603),(2.327,1.774,.614,.598),(2.711,1.784,.49,.51)],red,22,z)
  g.pipe((2.678,1.785,z),(2.747,1.785,z),.427,'#323736',18)
  screw(g,2.859,1.791,z,1.402,2,1.9 if sig>0 else -1.5,'#232e38','#ddac27',GREY)
  wheel(g,.106,z,.303,(-.01,1.319,z),col='#8b9292')
  g.pipe((.082,.296,z),(-.482,1.426,z),.044,'#8a928f',6)
 wheel(g,3.969,0,.231,(3.958,1.607,0),col='#858d89')
 g.pipe((3.911,.226,.048),(3.468,1.372,.048),.031,'#707976',6)
 # Red lightning belt, independent thin return and the campus name lettering.
 stripe(g,profile,[(-5.148,2.316),(-3.89,2.299),(-1.931,2.322),(.28,2.305),
        (1.42,2.33),(1.854,2.348)],.311,red,.035)
 stripe(g,profile,[(1.82,2.421),(1.185,1.838),(2.261,1.837)],.081,red,.059)
 for h in (1.804,1.932):
  stripe(g,profile,[(3.621,h+.059),(4.387,h+.044),(5.318,h+.013),(5.778,1.841)],.043,red,.039)
  stripe(g,profile,[(1.7,h),(2.248,h)],.048,red,.043)
 for i in range(4):
  x=.604-1.061*i
  porthole(g,profile,x,2.304,.177,.155)
 # Conform lettering to the nose rather than placing it on a floating sign.
 for sig in [-1,1]:
  class Decals:
   def raw(self,v,f,c):
    g.raw([side(profile,x,y,sig,.052)for x,y,z in v],f,c)
  td_signs.text(Decals(),'北京-1',(2.991,1.972,0),1.381,red,'south'if sig>0 else 'north')
  g.pipe(side(profile,2.43,1.697,sig,.052),side(profile,3.542,1.696,sig,.052),.015,red,5)
 flightdeck(g,profile,1.756,2.628,3.534,.226,'#c6ccca')
 g.pipe((1.683,3.062,0),(1.572,3.352,0),.022,'#969d98',5)
 g.pipe((1.579,3.321,0),(1.973,3.34,0),.028,'#a6ada2',6)

def biplane(g):
 olive='#485640';edge='#66705a'
 p=[(-5.73,.715,.16,.174),(-4.46,.978,.268,.337),(-1.995,1.546,.571,.635),(.527,2.243,.78,.882),
     (2.43,2.551,.793,.932),(3.594,2.641,.701,.777),(4.569,2.861,.651,.676)]
 shell(g,p,olive,22,lower='#3b4536')
 g.pipe((4.395,2.867,0),(4.708,2.897,0),.686,'#3e4c36',22)
 g.pipe((4.676,2.893,0),(4.723,2.903,0),.531,'#202c26',17)
 screw(g,4.905,2.955,0,1.797,4,19,'#515959','#dfb235','#c5bfab')
 for h,w,offset in [(3.219,8.092,.0),(1.412,6.387,-.39)]:
  aerofoil(g,[(0,-.787+offset,2.225+offset,h,.36),(w*.824,-.78+offset,2.161+offset,h+.046,.265),
     (.946*w,-.682+offset,1.774+offset,h+.086,.214),(.993*w,-.175+offset,1.525+offset,h+.109,.161),
     (w,.371+offset,.983+offset,h+.101,.117)],olive,edge)
 aerofoil(g,[(.0,-5.744,-3.776,.879,.269),(2.376,-5.881,-4.617,1.218,.178)],olive)
 plate(g,[(-5.773,.71),(-5.899,2.336),(-5.741,2.641),(-5.201,2.68),(-4.78,2.468),(-3.976,1.021)],0,.101,olive)
 for sig in (-1,1):
  for u in [0.01,1.451]:
   g.pipe((u-.463,1.43,4.843*sig),(u+.011,3.294,5.341*sig),.062,edge,7)
   for side0 in (-1,1):
    g.pipe((u,3.129 if side0<0 else 1.609,.773*sig),(u,1.571 if side0<0 else 3.162,4.878*sig),.009,'#8c927f',4)
  z=1.516*sig
  wheel(g,1.71,z,.351,(.89,1.781,.622*sig),col='#b9b59f')
  g.pipe((1.71,.38,z),(2.676,1.923,.246*sig),.059,olive,6)
  g.pipe((1.76,.39,z),(.926,1.278,2.7*sig),.049,olive,6)
  g.orb(-3.75,1.639,.377*sig,.256,.142,.024,'#a64829',10,5)
 wheel(g,-4.837,0,.186,(-4.604,.838,0),chock=True)
 for x in (-1.287,-.625,.047):porthole(g,p,x,2.011+.223*x,.123,.117,True)
 flightdeck(g,p,1.984,2.963,3.719,.437,'#5c6c5b')


def light_plane(g,short=False):
 # The lawn photographs resolve colours and windows more reliably than type.
 c=WHITE
 if short:
  p=[(-4.622,1.111,.153,.22),(-3.707,1.16,.294,.322),(-1.67,1.294,.519,.638),
     (.473,1.377,.737,.786),(1.507,1.411,.706,.799),(2.821,1.223,.576,.557),(3.743,1.194,.278,.316)]
  shell(g,p,c,20,lower='#497a69')
  aerofoil(g,[(0,-.861,1.594,2.067,.193),(5.167,-.825,1.402,2.176,.123),
             (5.627,-.313,1.09,2.244,.083)],'#d4ded4','#adc6b9')
  aerofoil(g,[(0,-4.71,-2.96,1.091,.117),(2.471,-4.513,-3.797,1.183,.067)],WHITE)
  plate(g,[(-4.636,1.179),(-4.663,2.68),(-4.436,2.962),(-3.71,2.993),(-2.941,1.389)],0,.121,WHITE)
  stripe(g,p,[(-4.106,1.178),(-3.61,1.261),(-1.653,1.301),(.4,1.252),(1.48,1.315),(2.426,1.245)],.104,'#396f63')
  for x in (-1.223,-.582,.106,.83):porthole(g,p,x,1.662,.21,.191)
  for sig in [-1,1]:
   g.pipe((.022,.866,.52*sig),(.399,2.166,3.976*sig),.042,'#b7bdbc',5)
   wheel(g,-.231,1.164*sig,.227,(-.247,.901,sig*.68),chock=False)
  wheel(g,2.586,0,.198,(2.582,1.056,0),chock=False)
  screw(g,3.867,1.216,0,1.043,2,2,'#4d514b','#cdab57',GREY)
  flightdeck(g,p,.862,1.448,2.441,.094,'#c3cbc6')
 else:
  p=[(-5.437,1.959,.116,.177),(-4.112,1.847,.38,.428),(-1.96,1.756,.511,.549),
     (1.571,1.658,.681,.625),(3.116,1.683,.623,.591),(4.162,1.624,.444,.465)]
  shell(g,p,c,20,lower='#c3c6c2')
  aerofoil(g,[(0,-1.072,1.366,1.937,.241),(7.317,-.982,1.117,2.022,.166),
             (7.756,-.774,.986,2.029,.101)],c)
  aerofoil(g,[(0,-5.391,-3.71,1.951,.162),(2.574,-5.44,-4.031,1.98,.097)],c)
  plate(g,[(-5.261,2.017),(-5.261,3.526),(-4.754,3.554),(-3.672,2.151)],0,.131,c)
  stripe(g,p,[(-5.113,1.884),(-2.323,1.617),(1.57,1.483),(3.216,1.498)],.101,'#9d4c37')
  for sig in (-1,1):
   g.pipe((1.008,1.331,sig*.48),(.176,1.974,sig*4.143),.04,'#a6aca3',6)
   wheel(g,-.701,1.344*sig,.276,(-.778,1.441,.596*sig),chock=False)
  wheel(g,3.144,0,.217,(3.256,1.339,0),chock=False)
  flightdeck(g,p,.786,1.977,3.122,.463,'#b8c1bd')
  screw(g,4.276,1.619,0,1.31,2,14,'#464c4f',GREY,GREY)
  for x in (-.619,-1.393,-2.121):porthole(g,p,x,1.791,.193,.142)
def marker(g):
 # White folded museum placard, small side vent and a blue diagonal field.
 g.box(0,.038,-.129,.94,.061,.796,'#d8dbd5')
 for d in (-1,1):
  g.box(d*.418,.525,.241,.073,.987,.117,'#c9cbc8')
  g.beam((d*.416,.136,.206),(d*.416,.943,-.026),.041,.056,'#b3bdbd')
 g.box(0,.763,.245,.873,.453,.081,'#d8dedb')
 g.quad((-.431,.534,.286),(.44,.534,.286),(.44,.089,.286),(-.431,.438,.286),'#d8dedb')
 g.raw([[-.441,.073,.269],[.438,.073,.269],[.438,.421,.269]],[[0,1,2]],'#345e91')
 g.raw([[-.43,.096,.275],[.43,.363,.275],[.43,.438,.275]],[[0,1,2]],'#4a89a3')
 def p(u,y,d=0.):return (u,1.006+.65*y+d*.75,.28-.756*y+d*.66)
 def r(x,y,X,Y,d,col):g.quad(p(x,y,d),p(X,y,d),p(X,Y,d),p(x,Y,d),col)
 r(-.463,-.043,.463,.781,0.,'#e4e7e2')
 r(-.421,.037,.421,.742,.009,'#bcccd1')
 r(-.42,.651,.419,.735,.015,'#3a607f')
 for j in range(8):r(-.343,.133+j*.062,.166+(j%3)*.061,.144+j*.062,.024,'#7c898b')
 for sign in (-1,1):g.beam(p(.45*sign,-.022),p(.45*sign,.787),.047,.046,'#dcded9')
 g.beam(p(-.46,.771),p(.46,.771),.042,.052,'#bfc8c9')
 g.arc(0,-.185,.082,.073,.026,'#668589',n=15)
def spot(g):
 g.box(0,.052,0,.263,.077,.194,'#343938')
 for sig in (-1,1):g.box(.107*sig,.166,0,.022,.221,.036,'#454c4b')
 g.pipe((0,.185,-.074),(0,.265,.064),.116,'#353b37',9)
 g.pipe((0,.258,.062),(0,.278,.094),.099,'#7e897f',9)
 g.pipe((0,.278,.093),(0,.281,.098),.063,'#dcdcc3',9)

def grounds(s):
 g=s.static;g.begin('Museum | grass display, interlocking paver bays, lamps and footpaths')
 s.kit('Museum placard',marker);s.kit('Museum ground spot',spot)
 grass=rect(227.45,47.556,421.25,109.876)
 g.poly(grass,.081,'lawn:#8ca453',.172)
 # The white four-engine display alone has the circular elevated turf.
 center=Point(397.02,69.192)
 display=center.buffer(17.525,quad_segs=24)
 ring=center.buffer(19.351,quad_segs=24).difference(display)
 g.poly(display,.219,'lawn:#729d46',.141)
 g.poly(ring,.216,'tile:#c9bfa7',.145)
 for i in range(42):
  a=i*pi/21
  g.stroke(397.02+17.56*cos(a),69.192+17.56*sin(a),397.02+19.315*cos(a),69.192+19.315*sin(a),.223,.037,'#b49a7c')
 # A clear grass apron is visible at the neighbouring silver display.
 # Follow the old support heights, blending the five-centimetre shoulder.
 mound=Point(351.64,78.06).buffer(16.97,quad_segs=20)
 for i in range(96):
  def grade(j,d,y):
   a=pi*j/48;return (351.64+d*cos(a),y,78.06+d*sin(a))
  g.quad(grade(i,14.62,.228),grade(i+1,14.62,.228),grade(i+1,16.97,.082),
         grade(i,16.97,.082),'lawn:#8ca453')
 g.disk(351.64,78.06,14.62,.228,'lawn:#8ca453',96)
 pads=[]
 for i,r in [(6,6.238),(7,6.423)]:
  x,z,_,_=SITES[i-1];shape=Point(x,z).buffer(r,quad_segs=15)
  g.poly(shape,.146,'pavers:#cbc6b5',.081)
  g.arc(x,z,r-.069,.158,.141,'#d5d1c7',n=60)
  pads.append(shape)
 # Intersections have one continuous paved surface. The branches wrap around
 # the aircraft; no duplicate slabs or fictitious second round platform.
 trails=[
  [(230.7,104.885),(239.874,103.82),(261.34,94.42),(277.7,85.66),(294.133,78.106),(316.331,73.22),
   (324.993,71.6),(332.93,67.2),(345.37,57.694),(369.448,55.871),(385.922,59.692)],
  [(230.153,48.351),(230.451,69.484),(230.442,78.745),(244.031,73.185),(254.34,72.585),(262.546,75.813),(267.558,79.07),(272.728,82.721),(277.7,85.66)],
  [(232.926,46.582),(248.844,48.49),(270.993,52.471),(306.33,66.112),(331.271,53.316),(339.98,52.901)],
  [(277.7,85.66),(280.916,75.288),(300.258,65.266),(305.73,61.473)],
  [(305.83,60.16),(317.528,57.248),(320.089,47.091)],
  [(231.641,104.61),(252.414,106.716),(282.241,106.561),(306.988,103.687),(322.527,105.63),
   (363.54,104.581),(378.716,97.329),(398.411,87.425)],
  [(365.341,104.143),(366.292,97.222),(371.602,85.065),(382.423,77.571)],
  [(395.217,50.541),(395.773,46.773)],[(397.055,87.127),(410.571,96.28),(420.689,96.843)]]
 paths=sh.union_all([LineString(smooth(x,2)).buffer(.972,quad_segs=4)for x in trails])
 # The brick walk meets both ends of the widened stone terrace.
 paths=paths.difference(rect(315.515,45.616,324.225,52.74)).difference(
      sh.union_all([center.buffer(19.334),mound.buffer(-.006),*pads,Point(264.57,49.33).buffer(3.28)]))
 core=paths.buffer(-.141,quad_segs=3)
 g.poly(paths.difference(core),.137,'#bfa68a',.066)
 g.poly(core,.137,'tile:#c7c3ad',.066)
 # Narrow brick borders finish against the turf.
 lights=[(238.22,100.84),(249.426,97.441),(252.11,94.641),(259.09,92.14),(263.834,88.681),
   (270.443,86.271),(281.807,91.509),(286.13,79.202),(315.91,67.341),(310.624,54.991),
   (335.93,62.325),(345.912,62.834),(360.113,65.883),(361.162,97.495),(377.534,95.741)]
 for x,z in lights:
  if mound.intersects(Point(x,z)):continue
  s.place('Museum ground spot',x,.135 if paths.intersects(Point(x,z))else .081,z,math.atan2(-(270-x),76-z))
 for i in range(17):
  a=(i+.25)*2*pi/17
  s.place('Museum ground spot',397.02+16.771*cos(a),.221,69.192+16.771*sin(a),a+pi*.5)
 for x,z in [(357.547,86.17),(351.254,90.583),(340.854,88.065),(337.86,77.723),(349.91,67.493)]:
  s.place('Museum ground spot',x,.228,z,math.atan2(x-351.64,78.06-z))
 cards=[(386.356,.219,63.731,.446),(337.85,.228,73.107,.194),(251.692,.081,91.684,.32),
    (265.023,.081,77.743,1.042),(274.49,.081,63.442,-.842),(311.02,.081,65.966,-.759),
    (334.442,.081,62.756,.413),(292.176,.081,88.74,.35),(307.23,.081,85.217,.85),
    (313.318,.081,90.088,-.465),(331.621,.081,102.362,.253),(346.518,.081,96.896,.005),
    (263.225,.081,61.338,-.95),(268.197,.081,52.271,-.173)]
 for i,(x,y,z,t) in enumerate(cards):
  if paths.intersects(Point(x,z)):y=.135
  if mound.intersects(Point(x,z)):y=max(.088,.228-.146*max(0,math.hypot(x-351.64,z-78.06)-14.62)/2.35)
  s.place('Museum placard',x,y,z,t,1.137 if i<=1 else 1.)
 # Context from the upstairs photograph: a sparse line along the north path
 # and isolated groups between the two large exhibits and the smaller planes.
 trees=[(234.95,52.66),(237.32,56.619),(242.74,51.115),(249.65,64.319),(253.827,51.886),
       (269.67,50.953),(283.769,52.414),(293.385,52.62),(309.692,49.891),(325.036,55.615),
       (330.497,50.202),(352.014,52.381),(357.129,50.774),(361.82,55.489),(369.128,49.443),
       (369.482,65.515),(372.216,72.125),(375.874,78.97),(415.462,48.893),(417.9,87.18),
       (303.243,80.661),(314.198,79.427),(320.757,76.592),(326.572,80.523),
       (324.044,64.674),(308.282,79.415),(313.276,58.151),(291.221,66.295),(232.875,91.351)]
 for k,(x,z)in enumerate(trees):
  if paths.distance(Point(x,z))<.48 or Point(x,z).distance(display)<1.37:continue
  if np.min(np.sum((s.treeXY-[x,z])**2,axis=1))<3.07**2:continue
  s.place('Way tree',x,.064,z,k*1.712,.897+.121*(k%3))
  if not k%3:
   for i in range(7):
    a=2.3941*i
    s.place('Tuft',x+1.557*cos(a),.081,z+1.63*sin(a),a+i,.812+.403*sin(k))
 for x,z in [(236.782,78.261),(300.719,69.981),(329.24,68.396),(407.314,85.497)]:
  s.place('Garden disc lights',x,.092,z,0,1.017)
 s.protect(sh.union_all([grass,ring]),'Museum exhibit clearance')


def build(s):
 if s.key!='shahe':return []
 archive(s);grounds(s)
 for idx,func,y in [(1,big,.229),(2,silver,.229),(3,vintage,.092),(4,teal,.091),
              (5,heli,.091),(6,beijing,.153),(7,biplane,.155),(10,light_plane,.091),
              (12,lambda g:light_plane(g,True),.091)]:exhibit(s,idx,func,y)
 titles={CAMPUS:'北航新闻网 · 沙河馆室外展区',CLASS:'航空科学与工程学院 · “北京一号”主题活动',
         PHOTO:'新浪转载图集 · 走进北京航空航天博物馆沙河馆',OLD:'北航离退休工作处 · 沙河馆现场备课',
         AERIAL:'Esri World Imagery · 沙河馆局部影像'}
 records=[]
 def view(i,name,k,at,eye,angle,url,note,aspect=1.32):
  records.append(dict(id='SH-AIR%02d'%i,title=name,code='refine-obs-park-'+k,
    target=at,eye=eye,fov=angle,aspect=aspect,description=note,sourceTitle=titles[url],url=url))
 view(1,'从北侧看两架大型展机','lawn',[369.31,3.366,76.481],[361.51,31.449,3.72],43,CAMPUS,
    '从北向南看，左侧运八外有一圈浅色铺地，右侧的银色展机停在草坪上。远处是球场与TD线。',1.52)
 view(1,'运八的蓝色折线','eight',orient(1,[4.987,3.875,-1.381]),orient(1,[25.432,2.446,16.891]),46,CAMPUS,
    '机头下方是分格的玻璃，舷窗下的深蓝色带向上折回。主轮上有绿色罩布，环路内侧可见矮射灯。')
 view(1,'从翼尖看尾部','tail',orient(1,[-11.716,6.771,-.112]),orient(1,[-24.861,4.362,13.538]),45,PHOTO,
    '垂尾顶端有蓝边，红色标志的下方可以看到一组编号。草地中央保留了原有的高翼轮廓。')
 view(2,'草地上的银色展机','silver',orient(2,[8.416,3.72,0]),orient(2,[26.324,1.64,-11.516]),46,PHOTO,
    '低角度能看见机头分窗、细框、前支撑和银色表面在树影下的变化。场地边界依据两张远景对照。')
 view(3,'银色机身与黄尾纹','silver-side',orient(3,[.822,1.996,0]),orient(3,[-6.211,2.112,13.47]),42,CAMPUS,
    '较低的机尾落在小尾轮上，机头向上。机身侧面有四个小窗，尾翼上有一条黄色饰带。')
 view(4,'双尾展机的机头玻璃','teal',orient(4,[2.142,2.203,.229]),orient(4,[16.273,1.881,-.985]),47,CAMPUS,
    '蓝绿色展机前部有分格玻璃，两侧各有四片桨叶，红色桨毂和黄色桨尖朝向不同。两个主轮下各有方垫。')
 view(5,'草坪上的直升机','rotor',orient(5,[.337,2.63,0]),orient(5,[10.934,2.119,12.352]),44,OLD,
    '从侧前方看，深绿色机头上方是高起的驾驶舱，舱侧一排圆窗，四片长桨叶的末端略向下垂。')
 view(6,'北京一号的红色闪电纹','beijing-one',orient(6,[.664,1.928,0]),orient(6,[7.998,1.877,11.827]),45,CLASS,
    '机头侧面保留“北京-1”字样。红色窗带向下折出闪电形，发动机前端有红色罩环。')
 view(6,'从草坪望向北京一号','red-nose',orient(6,[2.774,1.833,0]),orient(6,[13.11,1.568,5.86]),49,PHOTO,
    '浅色植草砖铺到机翼下方，两侧双叶桨接近竖直，三个轮子旁可以看到黄色轮挡。')
 view(7,'北京五号的双层机翼','beijing-five',orient(7,[.653,2.083,-.098]),orient(7,[12.621,1.791,9.442]),42,PHOTO,
    '上层机翼比下层更长，外侧能看到支撑杆和细拉线。展机以两只大轮和后方小尾轮着地，机头略向上。')
 view(10,'沿南排展机看步道','south', [315.96,2.14,97.621],[346.21,13.521,111.411],46,AERIAL,
    '南排小型展品面朝不同方向，弯路从展机与TD线之间经过。展位参照冬季影像，树荫遮挡处为近似。')
 view(12,'高翼小型展机','high-wing',orient(12,[-.232,1.504,0]),orient(12,[7.714,1.635,-8.864]),41,CAMPUS,
    '从北面看，白色小型展机有高置机翼和绿色下腹。翼端受遮挡，外形按远景推定，现场铭牌尚未核到。')
 return records

def catalog(byid,add,ref,pose):
 # Generic titles and the existing share identifiers remain searchable.
 for i,(x,z,a,scale) in enumerate(SITES,1):
  b=byid['SH-AIR%02d'%i]
  if i in (6,7):
   num='一' if i==6 else '五'
   b['aliases']+= [b['name'],'北京'+num+'号','北京1号' if i==6 else '北京5号',
     '北京-'+('1' if i==6 else '5'),'北京'+('1' if i==6 else '5')]
   b.update(name='北京'+num+'号',level='direct',status='展位近似',
      limits='名称依据校方报道和实拍图注。展位由宿舍、球场和邻近展品的相对关系确定，未测量精确坐标。')
   if i==6:b['aliases']+=['北京1号旅客机','旅客机']
   else:b['aliases']+=['双翼机','双翼展机']
  if i==4:b['aliases']+=['双尾飞机','双尾展机','蓝绿色飞机']
  if i==5:b['aliases']+=['直升飞机','直升机展品']
  if i==3:b['aliases']+=['银色双发展机','黄尾展机']
  if i==1:b['aliases']+=['运八','室外飞机','停机坪环路']
  if i in (1,2,3,4,5,6,7,10,12):
   b['top']={1:11.436,2:10.29,3:3.394,4:5.006,5:5.383,6:4.408,7:5.181,10:3.766,12:2.804}[i]
   b['geometryUpdated']=True
   text={1:'白色机身有蓝色折线、圆舷窗和透明分格机头，展位周边有一圈浅色步道。',
     2:'银灰色机头分窗清晰，展机位于运八西侧草坪上。',
     3:'四个小窗沿着机身向后降低，浅黄色尾饰和较小的尾轮可见。',
     4:'机头有多格玻璃，蓝绿色双尾之间为水平尾翼，两侧桨叶的角度各不相同。',
     5:'深绿外壳上可见圆舷窗、高起的前窗和带黄色桨尖的长旋翼。',
     6:'北排白色双发旅客机。机头标有“北京-1”，窗带和发动机罩是红色，停在浅色植草砖上。',
     7:'深绿色机身，上下两层机翼之间有撑杆。双轮在前，机尾较低。',
     10:'南排白色高翼展机。翼展长，尾面较直，机头大致朝北。',
     12:'白色小型高翼展机，机身下部带有绿色。'}[i]
   b.update(facade=text,latestChange=text)
   b['aliases']=list(dict.fromkeys(b['aliases']))
   if i in (3,4,5,6,7,10,12):
    # A tight fuselage pick area avoids stealing taps from neighbouring exhibits.
    left,right,width={3:(-6.38,5.48,1.31),4:(-6.34,5.793,1.36),5:(-7.72,4.52,1.53),6:(-6.37,5.879,1.273),
               7:(-5.73,4.944,1.293),10:(-5.38,4.24,1.262),12:(-4.598,3.86,1.111)}[i]
    xy=np.asarray([orient(i,[a0,0,b0])[::2]for a0,b0 in [(left,-width),(right,-width),(right,width),(left,width)]])
    b['foot']=[dict(shell=xy.tolist())];b['bounds']=[*xy.min(0).tolist(),*xy.max(0).tolist()]
    b['area']=round(Polygon(xy).area,2);b['target']=[x,round(.497*b['top'],3),z]
