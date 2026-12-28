"""Residential façades and undercrofts. Measurements from the V5 instance grid,
calibrated against the courtyard, move-in and close-up window photographs.
The flat and gradient colour references are observations, not texture maps.
"""
from sitekit import *
AL='lining:#c7caca'; TRIM='#9da6a7'; CREAM='lining:#d4d4cd'; BRONZE='#8a775b'
def frame(g,w,split):
 # Local Z points outward. Wrap the existing pane on three sides. Keep a
 # shadow gap below the slab edge and a small sill with a projecting nose.
 def face(x,y,z,width,height,col,returning=False):
  a=x-width/2;b=x+width/2;l=y-height/2;h=y+height/2
  g.quad((a,l,z),(b,l,z),(b,h,z),(a,h,z),col)
  if returning:
   for u in (a,b):g.quad((u,l,.001),(u,l,z),(u,h,z),(u,h,.001),TRIM)
 for x in (-w/2,w/2):face(x,0,.061,.067,2.60,CREAM,True)
 face(0,1.244,.057,w,.091,AL);face(0,-1.21,.057,w,.16,AL)
 g.box(0,-1.266,.071,w+.121,.085,.182,AL)
 # A head transom and the narrow opening light are visible in north94/95.
 if split:
  face(0,.548,.052,w,.079,CREAM,True)
  face(.199*w,.003,.063,.064,2.42,AL,True)
  face(.447*w,-.292,.069,.028,1.51,'#e3e1d9')
  face(.249*w,-.258,.076,.021,.19,'#4d5554')
 else:
  face(0,1.028,.055,w,.055,'#a2abad')
  face(0,1.174,.05,w,.172,'#49595e')
def entrance(g,xc,z,ns,width):
 # Covered ground storey visible inside the court. Offset the overhead band
 # out from the back glass without filling the walk under it with a solid.
 def part(x,y,d,w,h,depth,col):g.box(xc+x,y,z+ns*d,w,h,depth,col)
 part(0,1.917,.159,width,3.514,.108,'#526064')
 for i in range(18):
  x=(i-8.5)*(width-.105)/18
  part(x,1.93,.225,(width-.105)/18-.055,3.147,.061,'pane:#4e6169' if i%4 else 'pane:#5a6f71')
  part(x+(width-.105)/36,1.91,.289,.057,3.385,.081,'#555f61')
  part(x,2.839,.296,(width-.105)/18,.067,.079,TRIM)
  if i in (8,9):
   part(x,1.565,.32,(width-.105)/18,.055,.123,TRIM)
   part(x-(i-8.5)*.979,1.326,.445,.031,1.088,.052,TRIM)
 part(0,3.655,1.257,width+.32,.33,2.586,'#abafaf')
 part(0,3.812,2.557,width+.32,.648,.121,AL)
 part(0,3.467,2.518,width+.331,.082,.217,TRIM)
 for x in np.linspace(-width/2,width/2,21):
  part(x,3.79,2.626,.026,.618,.028,'#717875')
  part(x,3.484,1.282,.018,.023,2.421,'#787d7e')
 for x in np.linspace(-width/2+.12,width/2-.12,5):
  g.post(xc+x,z+ns*2.11,.207,3.531,.211,'pier:#bfbbb2',12)
  g.post(xc+x,z+ns*2.11,.205,.38,.248,'#7d8584',12)
 for x in np.linspace(-width/2+.53,width/2-.53,10):
  g.post(xc+x,z+ns*1.29,3.44,3.495,.089,'#eae1be',8)
  g.post(xc+x,z+ns*1.29,3.461,3.494,.115,'#484c4b',8)
 for side in (-1,1):
  part(side*(width/2-.08),1.874,1.128,.249,3.345,2.303,AL)
  part(side*(width/2+.075),1.874,2.315,.348,3.369,.251,CREAM)
def north(s):
 g=s.static;g.begin('New North | aluminium returns, vents and casements')
 # This specific material is unique to SS113 and SS115. Each contiguous set
 # of twelve triangles is a rectangular glass infill. Read its dimensions
 # before positioning frames, rather than laying down an independent grid.
 p=next(p for p in s.d['meshes'][0]['primitives'] if p['material']==24)
 v=array(s.d,s.b,p['attributes']['POSITION']);faces=array(s.d,s.b,p['indices']).reshape(-1,3)
 t=v[faces].reshape(-1,12,3,3);l=t.min((1,2));h=t.max((1,2));C=(l+h)/2;D=h-l
 assert len(t)==1988 and np.allclose(D[:,1],2.58,atol=.004)
 assert np.allclose(abs(t-l[:,None,None,:])*abs(t-h[:,None,None,:]),0.,atol=.00015)
 frameCount=Counter();xc=-82.945
 # A wing abuts the central slab. Omit hidden bays, wall-to-wall junctions
 # and the glazed recessed entrance portions on the two courtyard faces.
 for (x,y,z),(w,ht,d) in zip(C.tolist(),D.tolist()):
  posX=d>w
  if posX:
   ns=1 if x>-30 or -126<x<-120 else -1
   if ns==1 and x<-120 and (z<-461.74 or z>-390.04):continue
   if abs(x+40.80)<.04 and (z<-461.74 or z>-390.04):continue
   angle=-ns*pi/2;cx=x+.018*ns;cz=z
  else:
   if abs(z+461.77)<.014 or abs(z+390.01)<.016:continue
   court=abs(z+461.62)<.019 or abs(z+390.18)<.019
   if court and (x<-124.8 or x>-41.1):continue
   if court and abs(x-xc)<12.17 and y<3.61:continue
   ns=1 if abs(z+461.62)<.019 or abs(z+441.92)<.02 or abs(z+374.18)<.02 else -1
   angle=0 if ns>0 else pi;cx=x;cz=z+.018*ns
  ww=round(max(w,d),2);lower=y<11.
  key='North '+('casement ' if lower else 'transom ')+str(round(ww*100))
  s.kit(key,lambda t:frame(t,ww,lower));s.place(key,cx,y,cz,angle)
  frameCount[key]+=1
 # In the photo the louvres punctuate pairs of windows. Restrict the heavy
 # stripes to alternating bays and cover the former single-window black strip.
 for z,ns,inner in [(-461.697,1,True),(-390.094,-1,True),(-475.766,-1,False),(-374.264,1,False)]:
  for k in range(43):
   xx=-138.353+2.63846*k;u=xx-1.111
   if inner and (u<-124.88 or u>-41.1):continue
   floor=4.161 if inner and abs(u-xc)<12.52 else .232
   high=25.296
   if k%2:
    g.box(u,(high+floor)/2,z+ns*.119,.693,high-floor,.083,AL)
   else:
    g.box(u,(high+floor)/2,z+ns*.117,.474,high-floor,.077,'#626766')
    for dx in [-.201,-.095,.011,.117,.223]:
     g.box(u+dx,(high+floor)/2,z+ns*.174,.033,high-floor,.05,'#828683')
  if inner:
   entrance(g,xc,z,ns,24.70)
 # Recessed roof drip and a modest metal screen at the roof line.
 for z in [-461.46,-390.29]:
  g.box(xc,25.519,z,83.95,.191,.366,AL)
  g.box(xc,25.47,z,83.91,.051,.414,'#6c7476')
 # End walls are almost blank on the two short wings. Give them the
 # restrained pale metal outer skin and the identifier beside the steps.
 g.begin('New North | numbered end screens')
 for z,ns,num,col in [(-442.,1,'15','#164383'),(-405.124,-1,'13','#982434')]:
  for x in [-132.58,-33.30]:
   side=1 if x<-80 else -1
   g.box(x-side*2.077,12.858,z+ns*.224,10.771,25.267,.203,AL)
   g.box(x-side*2.077,25.41,z+ns*.231,10.791,.139,.24,'#9da4a2')
   g.box(x-side*2.077,.608,z+ns*.256,10.79,.773,.216,'#989e9d')
   g.box(x-side*2.077,.998,z+ns*.306,10.801,.039,.184,'#737b79')
   sign=x+side*.281
   fa='south' if ns==1 else 'north'
   g.label(num,(sign-ns*.812,2.456,z+ns*.358),1.047,col,fa)
   g.label('学生公寓',(sign+ns*.822,2.375,z+ns*.359),1.793,col,fa)
   for i in (0,1,2):
    g.box(x+side*(3.46+i*.045),12.85,z+ns*(.24-.044*i),.057,25.192,.061,'#7f8d90')
 # Height and location of doors, as well as windows behind the ends of the
 # galleries, remain approximate even though the window pattern is visible.
 s.notes.append(dict(section='SS113 SS115',windows=sum(frameCount.values()),family=dict(frameCount),reference='north84,86,88,90,93,94,95 / courtyard panorama',
  limits='立面按既有楼宽和层高排窗。两翼端部标号、主廊开间及未正摄的南侧对称部分按实拍比例估算。'))
def build(s):
 if s.key=='xueyuan':north(s)


def west_garden(s,planting,path,bounds,level,i):
 # Low hedges and grass bands follow the cut paths. Each species is a
 # visual approximation; individual plants are not georeferenced.
 g=s.static;x,z,X,Z=bounds;cx,cz=(x+X)*.5,(z+Z)*.5
 g.begin('West residence | planted beds and edge stones')
 inset=planting.buffer(-.13,quad_segs=3)
 random=np.random.default_rng(7613+i)
 ids=[]
 for k,(u,v,rx,rz) in enumerate([
  (x+9,cz+2.97,6.67,3.81),(X-8,cz-3.6,5.77,3.79),
  (cx-4,cz-5.77,6.59,1.62),(cx+12,cz+5.39,7.11,1.74),
  (x+16.3,cz-2.33,2.96,1.18),(X-16,cz+.72,2.74,2.16)]):
  u+=.987*sin(i*3.237+k);v+=.62*cos(i+.51*k)
  if i%2:v=2*cz-v
  rim=Polygon([(u+rx*cos(a)*(1+.135*sin(3*a+i)),v+rz*sin(a))for a in np.arange(21)*2*pi/21])
  cut=inset.intersection(rim).buffer(-.212,quad_segs=3).buffer(.206,quad_segs=3)
  if ids:cut=cut.difference(sh.union_all(ids).buffer(.022,quad_segs=2))
  if cut.area>1.17:ids.append(cut)
 hedges=sh.union_all(ids)
 for k,bed in enumerate(ids):
  g.poly(bed,level+.253+.074*abs(sin(k+i*2.2)),['hedge:#516d2b','hedge:#638535','hedge:#647a2d','hedge:#587933'][k%4],.349)
  for strip in parts(bed.buffer(-.238,quad_segs=3)):
   if strip.area<.44:continue
   for t in np.arange(.317,strip.exterior.length-.195,.748):
    p=strip.exterior.interpolate(t);x1,z1=p.x,p.y
    s.place('Privet' if k%3 else 'Yellow privet',x1,level+.011,z1,t*.476,.718+random.random()*.244)
  if bed.area>6.4:
   locus=bed.representative_point()
   if bed.buffer(-.57).contains(locus):
    kind='Dwarf maple' if (k+5*i)%7==2 else 'Braced sapling'
    s.place(kind,locus.x,level-.005,locus.y,.820*(k+1),.816+random.random()*.369)
 # A strip of taller ornamental grasses behind the drainage edge, with
 # short gaps to leave the crossings and landings completely exposed.
 green=planting.difference(hedges).buffer(-.196,quad_segs=2)
 for k,side in enumerate([z+2.62,Z-2.62]):
  for u in np.arange(x+6.39,X-5.81,.413):
   if sin(.37*u+k*2.46+i*.7)<-.398:continue
   for r in range(2):
    xu=u+random.uniform(-.072,.198)
    zv=side+(1 if k==0 else -1)*(.33*r+random.uniform(-.11,.124)+.208*cos(i+.616*u))
    if green.contains(Point(xu,zv)):s.place('Tuft',xu,level+.004,zv,u+random.random(),.999+random.random()*.581)
 if i in (1,2):
  # Short buff flagstones joining the turf to the principal curved path.
  xx1,zz1=(cx+5.4,cz+1.2)if i==1 else(cx-9.38,cz+.94)
  for m in range(9):
   xp=xx1-.191*m+.17*cos(m*.53);zp=zz1+m*.734
   if green.contains(Point(xp,zp).buffer(.429)):
    g.box(xp,level+.011,zp,.781,.054,.413,'#bcbdb4')
 # The narrow, lighter edge band follows the path curvature. It never
 # crosses the four slabs or the stair openings.
 rim=path.difference(path.buffer(-.145,quad_segs=3)).intersection(rect(x+.15,z+.16,X-.16,Z-.15))
 g.poly(rim,level-.042,'#d3cfc1')
 s.notes.append(dict(section='west planting '+str(i+1),hedgeArea=round(hedges.area,2),lawnArea=round(planting.area,2),evidence='archina-33/36/37/38, westofficial-4',species='按照片表现植物层次，品种和株位未测绘。'))
