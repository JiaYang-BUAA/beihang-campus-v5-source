"""Exterior recessed gardens. Model coordinates follow the visible edges, not a route survey."""
from sitekit import *
STONE='#c2bfb8';IVORY='#d3d0c9';STEEL='#657276';GLASS='cover:#9dbac4';SHADOW='#536366'
def excavate(s,outline,tag):
 # Remove only the old ground within the excavation. Keep every exterior
 # fragment of a slab triangle, including the very large campus base faces.
 x,z,X,Z=outline.bounds;xy=s.key=='xueyuan';g=s.static
 sh.prepare(outline)
 def select(mat,t,l,h,c):
  nearby=(l[:,0]<X)&(l[:,2]<Z)&(h[:,0]>x)&(h[:,2]>z)&(l[:,1]<.69)&(h[:,1]>=-3.28)
  if not xy:nearby&=(h[:,1]>-.081)&(h[:,1]<.44)
  else:nearby&=(h[:,1]<.72)
  if not nearby.any():return nearby
  out=np.zeros(len(t),bool)
  for k in np.flatnonzero(nearby):
   target=t[k];height=float(h[k,1])
   planar=Polygon(target[:,[0,2]])
   if planar.area<.00001:
    line=LineString(target[:,[0,2]]).convex_hull
    if outline.intersects(line) and (line.length<200 or outline.contains(line.centroid)):out[k]=True
    continue
   if not outline.intersects(planar) or planar.intersection(outline).area<.0000001:continue
   out[k]=True
   if not outline.contains(planar) and h[k,1]-l[k,1]<.002:
    remain=planar.difference(outline)
    rgb=s.d['materials'][mat]['pbrMetallicRoughness'].get('baseColorFactor',[.45,.46,.40,1])
    srgb='#'+''.join('%02x'%int(round(255*(u*12.92 if u<=.0031308 else 1.055*u**(1/2.4)-.055))) for u in rgb[:3])
    if mat==53:srgb='#b9b5a9'
    g.poly(remain,height,srgb)
  return out
 s.edit({0,8,11,12} if xy else {0,1,2,6,53},select,tag)
def disc_light(g):
 g.box(0,-.188,0,.316,.389,.316,'#858986')
 g.box(0,.063,0,.293,.126,.293,'#374040')
 for lo,hi,r,col in [(0,.62,.105,'#3d484d'),(.61,2.857,.061,'#3a4548'),(.644,.697,.116,'#ab9d7c'),(2.843,2.953,.102,'#716955'),(2.948,2.998,.212,'#e2ce9d'),(2.995,3.05,.32,'#fbefd0'),(3.05,3.112,.341,'#354346')]:g.post(0,0,lo,hi,r,col,14)
def asset_plants(s):
 s.kit('Garden disc lights',disc_light)
 def shrub(g):
  for i,(x,z)in enumerate([(0,0),(.27,.18),(-.23,.14),(-.09,-.25),(.21,-.18)]):
   g.orb(x,.241,z,.278,.27+.05*sin(2*i),.223,['#5f7e3a','#69873b','#5e772f','#759243','#769442'][i],5,3)
 s.kit('Privet',shrub)
 s.kit('Yellow privet',shrub)
 def maple(g):
  g.post(0,0,-.036,1.28,.062,'#594c3e',6)
  for i in range(5):
   a=2.399*i;g.orb(.611*cos(a),1.77+.15*i,.618*sin(a),.73,.78,.86,['#a24730','#883c29','#b85443'][i%3],6,3)
 s.kit('Dwarf maple',maple)
 def sapling(g):
  g.post(0,0,-.115,2.12,.063,'#71624a',7)
  for i,(x,z)in enumerate([(.34,.19),(-.36,.13),(-.02,-.4),(0,.08)]):
   g.pipe((.0,1.21,0),(x,2.45,z),.036,'#635143',5)
   g.orb(x*1.73,2.42+.71*(i==3)+.21*sin(i),z*1.73,.714,.849,.715,['#718b3d','#819b49','#526f30','#87a14c'][i],6,4)
  for i in range(3):
   a=i*2*pi/3
   for side in [-1,1]:
    g.pipe((.063*cos(a),1.247,.063*sin(a)),(.67*cos(a+.355*side),-.111,.67*sin(a+.355*side)),.015,'#866445',5)
   g.pipe((.44*cos(a-1.1),.435,.44*sin(a-1.1)),(.44*cos(a+1.1),.435,.44*sin(a+1.1)),.009,'#916f4e',4)
  g.post(0,0,1.084,1.18,.102,'#a48a63')
 s.kit('Braced sapling',sapling)
 def grass(g):
  for i in range(11):
   a=i*2.399;t=.042*math.sqrt(i);x,z=t*cos(a),t*sin(a);height=.209+.201*abs(sin(i*.83))
   g.raw([(x-.072*sin(a),-.012,z+.072*cos(a)),(x+.072*sin(a),-.012,z-.072*cos(a)),(x+.13*cos(a),height,z+.13*sin(a))],[[0,1,2]],['#75903d','#909e42','#a8ae4c'][i%3])
 s.kit('Tuft',grass)
def glassrail(g,a,b,level,step=1.68,height=1.111):
 u=np.array(a);v=np.array(b);L=np.linalg.norm(v-u)
 if L<.20:return
 n=max(1,round(L/step));P=np.linspace(u,v,n+1)
 A=level+.145;B=level+height
 for y,w,h,col in [(level+.056,.206,.119,'#a7a89e'),(A,.048,.059,'#848e92'),(B,.064,.067,'#697677')]:
  g.beam((u[0],y,u[1]),(v[0],y,v[1]),w,h,col)
 for x,z in P:g.box(x,level+.594,z,.047,1.019,.065,'#808c8d')
 g.quad((u[0],A,u[1]),(u[0],B,u[1]),(v[0],B,v[1]),(v[0],A,v[1]),GLASS)
def facade(g,a,b,floor,top,inward,painted=False):
 a=np.array(a,dtype='d');u=np.array(b)-a;ln=np.linalg.norm(u);u/=ln;N=np.array(inward)
 count=max(1,round(ln/(2.82 if painted else 3.61)));dx=ln/count
 def plate(k,depth,width,thick,y,h,c):
  p=a+k*u+depth*N
  w,d=(width,thick) if abs(u[0])>.5 else (thick,width)
  g.box(p[0],y,p[1],w,h,d,c)
 h=top-floor
 plate(ln/2,0,ln,.178,floor+h/2,h,IVORY if not painted else '#a88766')
 plate(ln/2,.109,ln,.087,floor+.163,.315,'#716f68')
 for j in range(count):
  x=(j+.5)*dx;w=dx-.44
  c='#38515a' if j%4 else '#435f68'
  plate(x,.116,w,.082,floor+h*.486,h-.597,'pane:'+c)
  if painted:
   plate(x-dx*.50,.063,.348,.144,floor+h*.495,h-.101,'lining:#bc9166')
   plate(x-dx*.50,.152,.269,.057,floor+h*.495,h-.315,'#c09765')
   plate(x,.157,w,.021,top-.525,.284,'pane:#728583')
  for k in [-.5,0,.5]:plate(x+w*k,.159,.064,.056,floor+h*.483,h-.489,'#475557')
  for y in (floor+.22,floor+2.182,top-.28):plate(x,.174,w,.035,y,.060,STEEL)
  if j%5==2:
   for side in (-1,1):plate(x+side*.127,.237,.033,.056,floor+1.22,.544,'#bfbeb4')
   plate(x,.20,w,.036,floor+1.458,.076,'#688594')
  elif painted:plate(x,.182,w,.036,floor+.544,.067,'#b5b6ac')
def stairs(g,p,ux,uz,width,top,floor,count=21,tread=.32):
 # p is the upper nosing. Rails follow the stair and do not cap its landing.
 x,z=p;run=tread*count;rise=(top-floor)/count
 for j in range(count):
  y=top-j*rise;u=tread*(j+.5)
  X,Z=x+u*ux,z+u*uz
  W,D=(tread,width) if ux else (width,tread)
  g.box(X,(y+floor)*.5-.029,Z,W,y-floor+.058,D,'#c3c0b8' if j%2 else '#d0cbc2')
  g.flat(X-ux*tread*.37,Z-uz*tread*.37,.031 if ux else W-.032,D-.032 if ux else .031,y+.006,'#9a9a94')
 for side in [-1,1]:
  A=x+side*(width/2-.064)*uz;B=z-side*(width/2-.064)*ux
  for h in (.5,1.02):
   g.beam([A,top+h,B],[A+ux*run,floor+h,B+uz*run],.052,.06,STEEL)
  for i in np.linspace(0,run,6):
   h=top-(top-floor)*i/run
   g.post(A+i*ux,B+i*uz,h-.1,h+1.019,.033,STEEL,6)
  g.beam((A-.527*ux,top+1.02,B-.527*uz),(A,top+1.02,B),.065,.065,STEEL)
def slab(g,p,y,t=.369):
 g.poly(p,y,'lining:'+STONE,t)
 g.poly(p,y-t,'lining:#b6b9b4')
def paving(g,bounds,floor,step=1.2):
 x,z,X,Z=bounds
 for i in np.arange(x+.21,X,.0+step):g.flat(i,(z+Z)/2,.018,Z-z,floor+.008,'#989c97')
 for i in np.arange(z+.275,Z,step):g.flat((x+X)/2,i,X-x,.017,floor+.011,'#999e99')
def columns(g,points,floor,top,r=.258):
 for x,z in points:
  g.post(x,z,floor-.023,top,r,'pier:#b7b9b2' if r>.27 else 'pier:#c6c6c0',18)
  g.post(x,z,floor,floor+.145,r+.035,'#858785',12)
  g.post(x,z,top-.11,top,r+.017,'#a2a49b',12)
def drain(g,a,b,floor):
 a=np.array(a);b=np.array(b);length=np.linalg.norm(b-a)
 g.beam([a[0],floor+.017,a[1]],[b[0],floor+.017,b[1]],.269,.012,'#787d79')
 for x,z in np.linspace(a,b,max(2,round(length/.215))):
  g.flat(x,z,.044 if a[0]!=b[0] else .233,.044 if a[1]!=b[1] else .233,floor+.029,'#424b4b')
def north(s):
 g=s.static;p=s.srcMeta['newNorth']['proposed'];bottom=p['lowerFloorY'];top=.219
 asset_plants(s);g.begin('XY north | remove former fill')
 # Only V4's terrace and superposed decks. The dormitory walls remain.
 s.edit({59},lambda m,t,l,h,c:boxmask(c,[-138,-443.29,-28,-402.98])&(h[:,1]<5.41)&(l[:,0]>-137.9)&(h[:,0]<-28.3)&(l[:,2]>-443.01)&(h[:,2]<-402.99),'north-old-deck')
 edge=sh.union_all([rect(-122.945,-458.85,-43.075,-390.19),rect(-139.94,-441.932,-26.073,-405.133)])
 # Leave a new floor well below grade. Cut original ground triangles before
 # adding walkways so no continuous grass face masks the lower colonnade.
 excavate(s,edge.buffer(.085,join_style=2),'north-cut')
 s.protect(edge,'north');g.begin('XY north | lower level')
 g.poly(edge.buffer(.1,join_style=2),bottom,'tile:#aeb3b0',.16)
 outer=rect(-115.15,-452.19,-50.84,-396.76)
 lightwells=[rect(*v)for v in [(-133,-430,-120,-422),(-46,-430,-33,-422)]]
 deck=edge.difference(sh.union_all([outer,*lightwells]))
 slab(g,deck,top,.379)
 # Joint lines return onto the fascia, with paired glazed lobbies at courtyard level.
 for u,v in [((-122.95,-458.74),(-43.05,-458.74)),((-123.01,-390.229),(-43,-390.229))]:facade(g,u,v,bottom,top-.38,[0,1 if u[1]<-430 else -1])
 for x,n in [(-139.81,1),(-26.21,-1)]:
  facade(g,(x,-441.97),(x,-405.064),bottom,top-.39,[n,0])
 for x,n in [(-122.84,1),(-43.17,-1)]:
  for z,Z in [(-458.86,-441.92),(-405.3,-390.19)]:facade(g,(x,z),(x,Z),bottom,top-.379,[n,0])
 for z0,sgn in [(-441.82,1),(-405.22,-1)]:
  for x,X in [(-139.94,-122.80),(-43.21,-26.05)]:facade(g,(x,z0),(X,z0),bottom,top-.379,[0,sgn])
 for u in [-116.13,-49.87]:
  columns(g,[(u,z) for z in np.linspace(-451.64,-397.36,11)],bottom,top-.37,.31)
 for v in [-453.06,-395.88]:
  columns(g,[(x,v)for x in np.linspace(-112.67,-53.36,11)],bottom,top-.37,.31)
 for x in [-134.5,-31.5]:
  columns(g,[(x,z) for z in [-438.17,-431.91,-420.18,-414.20,-407.8]],bottom,top-.37,.284)
 for v in [-452.19,-396.76]:
  glassrail(g,(-115.15,v),(-50.84,v),top)
  for x in np.arange(-114.47,-50.89,1.36):g.flat(x,v+(-2.95 if v<-420 else 3.1),.017,5.64,top+.012,'#8f9792')
  for u in [-108,-96,-84,-72,-60]:s.place('Garden disc lights',u,top,v+(-.55 if v<-420 else .55))
 for x,sign in [(-115.15,1),(-50.84,-1)]:
  for a,b in [(-452.19,-449.95),(-447.04,-402.1),(-399.19,-396.76)]:
   glassrail(g,(x,a),(x,b),top)
  for z in (-448.495,-400.645):
   stairs(g,(x,z),sign,0,2.90,top,bottom)
  for z in [-441,-431,-421,-411,-404]:s.place('Garden disc lights',x-.62*sign,top,z)
 for well in lightwells:
  x,z,X,Z=well.bounds;middle=(x+X)/2
  for zz in (z,Z):glassrail(g,(x,zz),(X,zz),top)
  glassrail(g,(x,z),(x,Z),top);glassrail(g,(X,z),(X,Z),top)
  # The side openings are skylights. No unsupported parking ramp or exits.
  for k in [x+.75,X-.75]:g.post(k,(z+Z)/2,bottom,bottom+.54,.71,'#8e9290',18)
  for k in range(4):g.box(middle,bottom+.064,(z+Z)/2+.38*k-1.76,5.6,.088,.27,'#8c9089')
 g.begin('XY north | mounded garden and stepping stones')
 paving(g,[-139.68,-441.7,-26.32,-405.3],bottom,1.66)
 for x,z,X,Z in [(-122.6,-458.54,-43.43,-441.78),(-122.7,-405.29,-43.41,-390.51)]:paving(g,(x,z,X,Z),bottom,1.66)
 for x in [-110.97,-55.11]:drain(g,(x,-445.93),(x,-404.38),bottom)
 for z in [-445.96,-404.37]:drain(g,(-110.88,z),(-55.13,z),bottom)
 x0,z0,x1,z1=(-110.78,-445.75,-55.31,-404.57)
 def level(x,z):
  # Mounds are a continuous low-relief surface that returns to the lawn edges.
  u=min(1,max(0,(x-x0)/(x1-x0)));v=min(1,max(0,(z-z0)/(z1-z0)))
  return bottom+.078+max(0,sin(pi*u)*sin(pi*v))*(.84+.28*sin(x*.221+z*.124)+.14*sin(z*.38))
 P=[];F=[];nx,nz=42,32
 for i,x in enumerate(np.linspace(x0,x1,nx+1)):
  for j,z in enumerate(np.linspace(z0,z1,nz+1)):
   a=len(P);P.append([x,level(x,z),z])
   if i*j:F.extend([[a-nz-2,a-nz-1,a],[a-nz-2,a,a-1]])
 g.raw(P,F,'lawn:#719146')
 for path in p['innerGardenPaths']:
  pts=[[max(x0+.6,min(x1-.6,x)),max(z0+.63,min(z1-.65,z))]for x,z in path]
  line=LineString(smooth(pts))
  for t in np.arange(.1,line.length,.986):
   a=line.interpolate(t);b=line.interpolate(min(t+.60,line.length))
   if a.distance(b)<.239:continue
   g.beam((a.x,level(a.x,a.y)+.046,a.y),(b.x,level(b.x,b.y)+.046,b.y),1.05,.068,'#c1beb3')
 for j,(x,z) in enumerate([(-105,-436),(-106,-420),(-101,-416),(-94,-439),(-90,-427),(-76,-433),(-63,-437),(-67,-411),(-72,-419),(-91,-412),(-81,-409)]):
  s.place('Braced sapling',x,level(x,z),z,j*.67,.89+(j%5)*.118)
  # A shallow watering basin follows the underlying slope.
  for m in range(14):
   a=m*pi/7;b=(m+1)*pi/7
   def edging(t,r,off):
    u=x+r*cos(t);v=z+r*sin(t)
    return u,level(u,v)+off,v
   g.raw([(x,level(x,z)+.024,z),edging(a,.462,.036),edging(b,.462,.036)],[[0,2,1]],'#8f7550')
   g.quad(edging(a,.462,.036),edging(a,.496,.061),edging(b,.496,.061),edging(b,.462,.036),'#726140')
   g.quad(edging(a,.496,.061),edging(a,.533,-.035),edging(b,.533,-.035),edging(b,.496,.061),'#775d39')
 for zz in [-441,-425,-407]:
  for xx in [-110.18,-55.83]:
   y=level(xx,zz);g.post(xx,zz,y-.073,y+.518,.071,'#545b57');g.post(xx,zz,y+.518,y+.568,.084,'#ddd9bd')
 for i in range(90):
  x=-109.12+(i%30)*1.73;z=-445.17 if i<30 else (-405.13 if i<60 else -443.9)
  if abs(x+101)<3 or abs(x+62)<3:continue
  s.place('Tuft',x,level(x,z),z,i*2.571,1.54)
 s.rooms.append([-140,-459,-26,-390,bottom])
def reinforce(g,a,b,level):
 ln=math.dist(a,b);n=max(2,round(ln/1.62))
 for x,z in np.linspace(a,b,n+1):
  g.box(x,level-.201,z,.027 if a[0]!=b[0] else .03,.35,.03,'#888b85')
def west(s):
 d=s.srcMeta['westRes'];g=s.static;asset_plants(s)
 floor=-3.293;top=.18
 areas=d['courts'];border=rect(-435.49,-405.03,-367.77,-220.33)
 g.begin('West residence | four openings')
 # Remove superseded schematic paths and the isolated southern court only.
 # Dormitory windows, south portal and all occupied floors are retained.
 def stale(m,t,l,h,c):
  inside=boxmask(c,[-431.92,-241.16,-373.76,-223.4])&(l[:,0]>-432.12)&(h[:,0]<-373.5)&(l[:,2]>-241.36)&(h[:,2]<-223.27)&(h[:,1]<1.62)
  path=((abs(h[:,1]-.333)<.002)|(abs(h[:,1]-.247)<.002))&(l[:,1]>.19)&boxmask(c,[-458,-414,-359,-269])
  return inside|path
 s.edit({53,54},stale,'west-former-well')
 # Only the grade plane is removed between the four openings. This lets
 # the two through galleries run continuously beneath the original buildings.
 excavate(s,border,'west-courts-cut')
 s.protect(border,'west-terrace')
 holes=[]
 for row in areas:
  x,z,X,Z=row['rect'];p=rect(x+1.18,z+1.18,X-1.18,Z-1.18).buffer(1.18,quad_segs=6);holes.append(p)
 roof=border.difference(sh.union_all(holes));slab(g,roof,top,.389)
 g.poly(border.buffer(.09,join_style=2),floor,'tile:#a5aaa7',.138)
 # Clear passage over B1 with recessed lights and a row of low glazing.
 for x,sgn in [(-435.41,1),(-367.84,-1)]:
  facade(g,(x,-404.98),(x,-220.39),floor,top-.401,[sgn,0],True)
  for z in np.arange(-403.49,-220.87,4.5):
   g.box(x+2.06*sgn,top-.423,z,.217,.035,1.25,'#f5efd2')
   g.flat(x+1.92*sgn,z,3.64,.031,floor+.017,'#656d6c')
 for z,sign in [(-404.94,1),(-220.387,-1)]:
  facade(g,(-435.4,z),(-367.79,z),floor,top-.40,[0,sign],True)
 for i,(r,p)in enumerate(zip(areas,holes)):
  g.begin('West residence | court '+str(i+1))
  x,z,X,Z=r['rect'];cx=(x+X)/2;cz=(z+Z)/2
  # Perimeter rail with a real gap for each descending stair.
  for a,b in zip(p.exterior.coords,list(p.exterior.coords)[1:]):
   L=math.dist(a,b)
   if L>36 and i==3 and a[1]<cz:
    glassrail(g,(x+1.18,z),(cx-2.43,z),top);glassrail(g,(cx+3.85,z),(X-1.18,z),top)
   elif L>12 and L<22 and i<3:
    xx=a[0];gap=cz+(-3.32 if xx<cx else 3.32)
    glassrail(g,(xx,z+1.18),(xx,gap-1.538),top);glassrail(g,(xx,gap+1.538),(xx,Z-1.18),top)
   elif L>.28:glassrail(g,a,b,top)
   if L>1:reinforce(g,a,b,top)
  if i==3:stairs(g,(cx+.71,z),0,1,6.28,top,floor,20,.338)
  else:
   stairs(g,(x,cz-3.32),1,0,3.068,top,floor)
   stairs(g,(X,cz+3.32),-1,0,3.068,top,floor)
  for xx in (x-.56,X+.56):
   columns(g,[(xx,k)for k in np.linspace(z+1.46,Z-1.46,4)],floor,top-.367)
   for k in [z+2.34,Z-2.34]:s.place('Garden disc lights',xx,top,k,0,.93)
  for zz in (z-.61,Z+.61):
   columns(g,[(j,zz)for j in np.linspace(x+2.1,X-2.1,10)],floor,top-.37)
   for j in (x+6.35,X-6.35):
    if i==3 and zz<z and abs(j-cx)<4:continue
    s.place('Garden disc lights',j,top,zz,0,.97)
  g.begin('West residence | garden '+str(i+1))
  path=LineString(smooth(r['path'],2)).buffer(.91,cap_style=2,join_style=1)
  planting=rect(x+3.13,z+2.13,X-3.13,Z-2.13).buffer(-1.22).buffer(1.22,quad_segs=4)
  for b in ([rect(cx-2.68,z-.01,cx+4.09,cz+.81)]if i==3 else [rect(x-.15,cz-5.39,x+9.1,cz-1.11),rect(X-9.1,cz+1.11,X+.15,cz+5.38)]):
   planting=planting.difference(b.buffer(.54))
  planting=planting.difference(path).buffer(-.31,quad_segs=3).buffer(.31,quad_segs=3)
  if i==0:planting=planting.difference(LineString([(-402,-397),(-397,-392),(-399,-381)]).buffer(.835))
  elif i==2:planting=planting.difference(LineString([(-407,-278),(-405,-285),(-408,-292)]).buffer(.88))
  g.poly(planting,floor+.092,'lawn:'+['#668942','#71884a','#638743','#628942'][i],.097)
  g.poly(planting.buffer(.128,quad_segs=3).difference(planting),floor+.066,'#c9c6b7',.063)
  g.poly(path.intersection(p.buffer(-.23)),floor+.037,'#bdbab0')
  for zz in (z+1.17,Z-1.17):drain(g,(x+.31,zz),(X-.32,zz),floor)
  sh.prepare(planting)
  for m in range(5):
   xx=x+7.73+m*9.923;zz=cz+2.892*math.sin(1.783*m+i)
   if planting.contains(Point(xx,zz).buffer(.579)):s.place('Braced sapling',xx,floor+.091,zz,.43*m,1.08+.25*sin(i+m))
  import site_residence
  site_residence.west_garden(s,planting,path,(x,z,X,Z),floor+.092,i)
  for m in range(72):
   xx=x+3.1+((m*1.173)%(X-x-6.24));zz=z+2.45+((m*7.221)%(Z-z-4.93))
   if planting.contains(Point(xx,zz).buffer(.24)):
    if abs(zz-cz)>4.193 and m%2:s.place('Privet',xx,floor+.093,zz,m,.96)
    else:s.place('Tuft',xx,floor+.091,zz,m,1.28)
  # Glazed front between adjoining gardens. The opaque store rooms stop
  # before either perimeter corridor. Side aisles stay physically open.
  if i+1<len(holes):
   u=Z+3.03;U=areas[i+1]['rect'][1]-3.03
   if U>u:
    x0,X0=-429.72,-373.76
    g.box((x0+X0)/2,(floor+top-.388)/2,(u+U)/2,X0-x0,top-.388-floor,U-u,'#847764')
    for zz,sgn in [(u,-1),(U,1)]:facade(g,(x0,zz),(X0,zz),floor,top-.41,[0,sgn],True)
    for xx,sgn in [(x0,-1),(X0,1)]:facade(g,(xx,u),(xx,U),floor,top-.41,[sgn,0],True)
    for xx in [-432.5,-370.9]:
     for zz in np.arange(u+.72,U,4.8):g.box(xx,top-.431,zz,.194,.045,1.368,'#faefd1')
    for xx in [-432.83,-370.83]:
     for zz in np.arange(u+.31,U,.98):g.flat(xx,zz,5.34,.025,floor+.006,'#767d78')
    for zz in [u+.6,U-.6]:
     for xx in [x+1.2,X-1.2]:
      for kk in range(8):s.place('Privet',xx+kk*.676*(1 if xx<cx else -1),top+.01,zz,kk,.86)
  # Paver joints at the high-level perimeter.
  for xx in np.arange(x+.42,X-.19,1.318):
   for zz in (z-.925,Z+.924):g.flat(xx,zz,.017,1.83,top+.007,'#979d98')
  for zz in np.arange(z+.46,Z-.22,1.28):
   g.flat(x-1.811,zz,3.614,.019,top+.013,'#979d98')
   g.flat(X+2.866,zz,5.696,.019,top+.013,'#979d98')
 s.rooms.extend([[-435.49,-405.03,-367.77,-220.33,floor],[39.01,139.05,79.67,198.4,-3.385],[-287.73,-390.11,-240.21,-352.97,-3.36]])
def build(s):
 if s.key=='xueyuan':north(s)
 if s.key=='shahe':west(s)
