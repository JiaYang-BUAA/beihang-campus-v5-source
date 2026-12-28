"""Pedestrian links from the official diagrams, matched to V5 ground surfaces."""
from sitekit import *
from site_courts import asset_plants,disc_light,glassrail
def lamp(g,c):
 grey='#818e90';body='#3c4950'if c=='hangzhou'else '#9ba7a7'
 g.box(0,-.189,0,.411,.433,.411,'#858884')
 g.box(0,.12,0,.344,.276,.344,'#707b77')
 g.post(0,0,.181,1.25,.123,'#275278' if c=='xueyuan' else grey,8)
 g.post(0,0,1.24,5.818,.070,body,8)
 g.post(0,0,1.26,1.389,.096,'#55696c')
 if c=='xueyuan':
  bend=[(0,5.78),(.043,6.22),(.218,6.54),(.46,6.765),(.775,6.96),(1.204,7.065),(1.87,7.08)]
  for (x,y),(X,Y) in zip(bend,bend[1:]):g.pipe((x,y,0),(X,Y,0),.057,body,6)
  g.orb(1.954,7.059,0,.374,.107,.153,'#a8adad',8)
  g.orb(1.946,7.006,0,.355,.072,.141,'#f2f1dc',8)
 elif c=='shahe':
  g.pipe((0,5.77,0),(1.604,6.342,0),.066,body)
  g.pipe((0,5.289,0),(.814,6.071,0),.037,grey,6)
  g.box(1.679,6.324,0,.79,.15,.291,grey);g.box(1.731,6.237,0,.581,.047,.243,'#fff7de')
 else:
  g.post(0,0,5.768,6.32,.061,body)
  g.box(.685,6.37,0,1.558,.134,.253,body);g.box(1.119,6.293,0,.584,.032,.218,'#f4efd4')
def flag(g):
 for y in (3.178,4.952):g.box(0,y,0,1.46,.035,.042,'#a5ada9')
 for u in [-.376,.376]:
  g.box(u,4.065,0,.544,1.761,.022,'#77b6d1')
  g.box(u,3.614,0,.552,.893,.025,'#a6cbd8')
  g.box(u,3.306,0,.559,.237,.029,'#f4edd8')
  for k in range(3):g.box(u,4.802-.067*k,0,.231+.096*k,.027,.031,'#dcf1f2')
def seat(g):
 for x in [-.732,.732]:
  g.box(x,.263,0,.106,.512,.51,'#585f5a')
  g.beam((x,.29,-.135),(x,.859,-.29),.064,.057,'#59615d')
 for z in [-.187,-.063,.063,.187]:g.box(0,.508,z,1.93,.069,.106,'#997253')
 for y in [.645,.79]:g.box(0,y,-.248-(y-.64)*.21,1.926,.119,.055,'#a97e53')
def litter(g):
 g.box(0,-.189,0,.985,.485,.513,'#93948c')
 for x,s in [(-.219,'#56836c'),(.219,'#4e7088')]:
  g.box(x,.429,0,.392,.803,.442,'#555f5b')
  for v in [-.166,-.11,-.055,0,.055,.11,.166]:g.box(x+v,.397,.223,.034,.68,.026,'#a58a69')
  g.box(x,.776,.227,.378,.075,.017,s);g.box(x,.739,0,.389,.088,.484,'#283c3a')
 g.box(0,.898,0,.993,.064,.536,'#384647')
def lowlight(g):
 g.box(0,-.316,0,.184,.699,.182,'#535e5c')
 g.box(0,.243,0,.137,.445,.139,'#485453');g.box(0,.498,0,.151,.079,.152,'#f1e8cc');g.box(0,.565,0,.164,.052,.16,'#55615e')
def rowtree(g):
 g.post(0,0,-.37,-.048,.181,'#6b5845',8)
 g.post(0,0,-.079,3.721,.162,'#635846',8)
 for i,a in enumerate(np.arange(6)*2.399963):
  x=1.144*cos(a);z=1.144*sin(a);y=3.314+.59*(i%3)
  g.pipe((0,2.15+.242*i,0),(x,y,z),.087,'#685744',6)
  for k in (-1,1):
   u=x*1.33+.50*k;v=z*1.32-.39*k
   g.pipe((x,y,z),(u,y+1.19,v),.046,'#625946',5)
   g.orb(u,y+1.06+.37*k,v,1.28,1.64,1.21,['#668047','#5e783d','#7e954f','#548044','#758a48','#6e884d'][i],5,3)
 g.orb(.15,5.68,.16,1.611,1.79,1.622,'#748e49',7,4)
def kit(s):
 asset_plants(s)
 s.kit('Street standard',lambda a:lamp(a,s.key))
 s.kit('Reading seat',seat);s.kit('Twin bins',litter);s.kit('Low path light',lowlight);s.kit('Way tree',rowtree)
 s.positions=[];s.lamps=[];s.locations=[]
 nodes={'xueyuan':[3,8,11,12],'shahe':[1,10,11,12,13],'hangzhou':[3,7]}[s.key]
 s.treeXY=np.concatenate([s.inst[i][:,[0,2]]for i in nodes])
 b=read(ROOT/'evidence/base.json')['campuses'][s.key]['items'];shapes=[]
 for r in b:
  if not r.get('target') or r.get('mergedInto') or r.get('feature'):continue
  for part in r['foot']:
   q=Polygon(part['shell']).buffer(0)
   if q.area>2 and q.area<36000:shapes.append(q)
 s.buildings=sh.union_all(shapes);sh.prepare(s.buildings)
def free(s,x,z,r=.7,road=False):
 if s.buildings.intersects(Point(x,z).buffer(r+.27,quad_segs=3)):return False
 if np.min(np.sum((s.treeXY-[x,z])**2,axis=1))<(r+.37)**2:return False
 if any(hypot(x-u,z-v)<r+w for u,v,w in s.positions):return False
 if not road and any(sh.intersects_xy(p,x,z) for p,_ in s.masks):return False
 return True
def roadside(s,line,width,spacing=31,offset=1.23,side=1):
 track=LineString(line);L=track.length
 for j,d in enumerate(np.arange(14,L-7,spacing)):
  sign=side if side else (-1 if j%2 else 1)
  for shift in [0,1.26,-1.26,3.17,-3.17,6.1,-6.1]:
   p=track.interpolate(d+shift);q=track.interpolate(d+shift+.7)
   a=math.atan2(q.y-p.y,q.x-p.x)
   x=p.x-sin(a)*sign*(width/2+offset);z=p.y+cos(a)*sign*(width/2+offset)
   if not free(s,x,z,1.06):continue
   if any(poly.contains(Point(x,z))for poly in s.roadLines):continue
   if any(hypot(x-u,z-v)<12 for u,v in s.lamps):continue
   if s.key=='hangzhou':
    # No poles through the broad stair in front of the basketball hall.
    if -187.25<x<-102.4 and 428.0<z<444.41:continue
    # Keep both dining landings free. The original asphalt already covers
    # z 247.337...257.337 and z -234.203...-224.203, so use the outer kerb.
    if hypot(x-193.7,z-246.324)<.21:x,z=190.25,246.84
    if hypot(x-76.3,z+235.392)<.21:x,z,sign=76.3,-223.19,1
   s.place('Street standard',x,.086,z,a-sign*pi*.5)
   s.positions.append((x,z,.42));s.lamps.append((x,z));break
def pathside(s,line,width,spacing,y,poly,tag,phase):
 if line.length<4.73:return
 for i,d in enumerate(np.arange(min(line.length*.39,5.742),line.length-1,spacing)):
  p=line.interpolate(d);q=line.interpolate(d+.41);a=math.atan2(q.y-p.y,q.x-p.x)
  sign=-1 if (i+phase)%2 else 1
  for side in (sign,-sign):
   k=(phase*3+i)%8;room=1.21 if k in (1,4) else .59
   x=p.x-side*(width/2+room)*sin(a);z=p.y+side*(width/2+room)*cos(a)
   if not free(s,x,z,room):continue
   if not poly.is_empty and sh.dwithin(Point(x,z),poly,.26):continue
   if k in (1,4):name='Reading seat'
   elif k==5:name='Twin bins'
   else:name='Garden disc lights'if tag not in ('hz','sw')and k in (0,6) else 'Low path light'
   s.place(name,x,y,z,a+(pi if side==1 else 0),1)
   s.positions.append((x,z,room*.83))
   if name=='Reading seat':
    g=s.static;ux=cos(a);uz=sin(a)
    g.beam((x-ux*1.282,y-.264,z-uz*1.282),(x+ux*1.282,y-.264,z+uz*1.282),2.09,.526,'tile:#c4bbae')
    g.beam((x-ux*1.211,y-.004,z-uz*1.211),(x+ux*1.211,y-.004,z+uz*1.211),1.98,.023,'tile:#c1c0b5')
   break
def walks(s,key,rows,y,color,objects=(),exclude=None,extra=(),widthScale=1):
 g=s.static;g.begin(key+' | paths')
 bodies=[];lines=[];accents=[]
 for i,row in enumerate(rows):
  p=smooth(row['points']);width=row['width']*widthScale
  l=LineString(p).simplify(.079)
  if l.length<.2:continue
  r=l.buffer(width/2,quad_segs=4,join_style='round')
  bodies.append(r);lines.append((l,width))
  if row.get('color','') in ['#6b879a','#7894a4','#738fa2','#6c899c']:accents.append(r)
 for p in objects:
  if 'center'in p and 'outerR'in p:
   F=Point(p['center']).buffer(p['outerR'],quad_segs=13);bodies.append(F)
  elif 'bounds'in p and '池'not in p['name']:bodies.append(rect(*p['bounds']))
  elif 'shell'in p:bodies.append(Polygon(p['shell']).difference(sh.union_all([rect(*a)for a in p.get('islands',[])])))
  elif 'ringWidth'in p:
   q=Point(p['center']);bodies.append(q.buffer(p['r']+p['ringWidth']*.5,quad_segs=16).difference(q.buffer(p['r']-p['ringWidth']*.5,quad_segs=16)))
 bodies.extend(extra)
 pavement=sh.union_all(bodies).difference(s.buildings.buffer(.063,quad_segs=2)).simplify(.036)
 if exclude is not None:pavement=pavement.difference(exclude)
 pavement=pavement.buffer(.014,quad_segs=2).buffer(-.014,quad_segs=2).simplify(.021)
 rim=pavement.buffer(.137,quad_segs=2).difference(pavement).simplify(.021)
 g.poly(pavement,y,'walk:'+color,max(.28,y+.119));g.poly(rim,y+.033,'#cdc6b8',max(.303,y+.15))
 if accents:g.poly(sh.union_all(accents).intersection(pavement),y+.021,'#6087a2')
 s.walks.append(dict(zone=key,paths=len(lines),area=round(pavement.area,2),length=round(sum(l.length for l,r in lines),2)))
 # Centerlines and open plazas remain walkable. Clip the water edge rather than
 # letting a straight segment bridge a pond.
 s.protect(pavement,key,.234)
 for i,(l,width) in enumerate(lines):
  pathside(s,l,width,18.83 if key!='hz'else 15.53,y,pavement,key,i)
  if width<2.4 or key=='sw':continue
  for j,t in enumerate(np.arange(1.9,l.length-1,2.3)):
   u=l.interpolate(t);v=l.interpolate(t+.35);a=math.atan2(v.y-u.y,v.x-u.x);h=.43*width
   x0=u.x-sin(a)*h;z0=u.y+cos(a)*h;x1=u.x+sin(a)*h;z1=u.y-cos(a)*h
   if not pavement.contains(LineString([(x0,z0),(x1,z1)])):continue
   g.stroke(x0,z0,x1,z1,y+.014,.023,'#afa492')
 return pavement
def verge(s,center,r,plane,n,phase=0):
 for j in range(n):
  a=j*2*pi/n+phase;x=center[0]+r*cos(a);z=center[1]+r*sin(a)
  if free(s,x,z,.48):
   s.place('Privet',x,plane,z,j*.68,.86+.25*cos(a))
   s.positions.append((x,z,.15))
def streets(s,rows):
 s.roadLines=[LineString(coords).buffer(width*.5,quad_segs=2)for coords,width,step,offset,side in rows]
 for coords,width,step,offset,side in rows:roadside(s,coords,width,step,offset,side)
def xueyuan(s):
 d=s.srcMeta['gardens'];g=s.static
 # Keep each paired crown and trunk beside the steps, clear of the road and glazing.
 for i,x,z in [(536,265.73,-369.11),(546,388.26,-370.16),(858,264.19,-366.83),(859,290.41,-370.37)]:
  for ni in [3,4]:s.inst[ni][i,[0,2]]=[x,z]
 def old(i,t,l,h,c):
  if i==21:return boxmask(c,[217,-353,260,-204])&(h[:,1]<.42)
  rect1=boxmask(c,[-237,-355,66,-202])&(l[:,0]>=-240.)&(h[:,0]<68)&(h[:,2]<-198)&(l[:,2]>-360)
  rect2=boxmask(c,[271,247,413,401])&(l[:,0]>264)&(h[:,0]<420)&(l[:,2]>245)&(h[:,2]<410)
  return (rect1|rect2)&(h[:,1]<.254)&(l[:,1]>-.06)
 s.edit({8,21},old,'garden-old-path')
 lake=Polygon(d['green']['lakeEdge']).buffer(0)
 lakeside=lake.buffer(4.47,quad_segs=3).difference(lake.buffer(.677,quad_segs=3))
 grass=Point(-86.4,-279.6).buffer(5.69)
 s.protect(lake,'green pond',.75)
 greens=d['green'];crossway=rect(-237,-281.38,-99.64,-277.82)
 centerWalk=rect(-73.22,-281.38,11.53,-277.82)
 walks(s,'Green Garden',greens['paths'],.231,greens['color'],greens['features'],lake.buffer(.34).union(grass),[lakeside,crossway,centerWalk])
 for p in d['green']['features'][:2]:
  x,z=p['center'];r=p['outerR']
  for delta in [0,-.53]:g.arc(x,z,r+delta,.248,.14,'#a78e70',n=69)
  if p.get('innerR'):
   g.disk(x,z,5.65,.2,'#688341');g.arc(x,z,5.743,.302,.228,'#b4aa95',n=45)
   verge(s,(x,z),4.98,.191,33)
   for a in [0,pi/2,pi,pi*1.5]:g.arc(x,z,6.25,.288,.143,'#c59e62',a,a+1.355,21)
 for p in np.arange(.43,lake.exterior.length,2.62):
  q=lake.exterior.interpolate(p);v=lake.exterior.interpolate(p+.3)
  x,z=q.x,q.y
  s.place('Tuft',x,.141,z,p*.19,1.23+.405*abs(cos(p*.66)))
  if p%14<5:
   a=math.atan2(v.y-z,v.x-x)
   for k in [1,2,3]:s.place('Tuft',x+.32*k*cos(a),.158,z+.32*k*sin(a),p+k,1.2+.24*k)
 for a0,a1 in [(2.5,19),(70,87),(127,144),(188,211)]:
  if a1>lake.exterior.length:continue
  pts=[lake.exterior.interpolate(t) for t in np.arange(a0,a1,1.78)]
  for i,(a,b)in enumerate(zip(pts,pts[1:])):
   g.post(a.x,a.y,.026,1.067,.058,'#6d6453')
   for y in [.68,1.018]:g.beam((a.x,y,a.y),(b.x,y,b.y),.061,.059,'#7a634b')
 dawn=d['dawn'];walks(s,'Reading Garden',dawn['paths'],.348,dawn['color'],dawn['features'])
 south=d['south'];small=Polygon(south['features'][1]['polygon']).buffer(0)
 small=small.difference(s.buildings.buffer(.5));s.protect(small,'Weishi pond',.21)
 walks(s,'Weishi Garden',south['paths'],.228,south['color'],south['features'],small.buffer(.4))
 g.poly(small,.175,'water:#567e79')
 g.poly(small.buffer(.303,join_style=2).difference(small),.286,'#c3b9a5',.248)
 # Broad approach outside each four-column teaching entrance.
 g.begin('Xueyuan | entrance forecourts')
 for x,z0,z1,y in [(404,-191.13,-183.45,.197),(277,-191.13,-183.45,.197),(402.6,-375.56,-365.89,.204),(277,-375.05,-365.89,.204)]:
  xx=11.96
  g.box(x,y-.16,(z0+z1)/2,xx*2,.32,z1-z0,'#bdbaa9')
  for j in range(-9,10):g.flat(x+1.247*j,(z0+z1)/2,.021,z1-z0,y+.009,'#8d8a7e')
  for v in np.arange(z0+.72,z1,.91):g.flat(x,v,xx*2,.021,y+.013,'#959280')
  s.protect(rect(x-11,z0,x+11,z1),'teaching entrance',.06)
  for side in [-1,1]:
   g.box(x+side*11.688,y+.182,(z1+z0)/2,.407,.375,z1-z0,'#b7b2a4')
   s.place('Low path light',x+side*10.67,y,(z1+z0)/2)
 s.lamps.extend(tuple(p) for p in s.srcMeta['lighting']['existingLampPositions'])
 rows=[]
 for x,z0,z1,w0 in [(74.4,-529,525,12),(-243.6,-511,237,9),(259.2,-133.6,523,10),(-152.4,251,519,6),(-425.5,-355,-200,5),(-323.93,-342,-216,5)]:
  rows.append(([(x,z0),(x,z1)],w0,27.7,.99,0))
 for z,x0,x1,W in [(-361.2,-437,493,9.6),(-195.6,-476,489,10.1),(22.8,-519,505,12),(236.4,-248,509,10)]:
  rows.append(([(x0,z),(x1,z)],W,30.1,1.096,0))
 for z in [-116,-77,-30]:rows.append(([(-162,z),(61,z)],4.64,25,1.12,-1))
 streets(s,rows)

def build(s):
 kit(s)
 if s.key=='xueyuan':xueyuan(s)
 elif s.key=='shahe':shahe(s)
 else:hangzhou(s)
 s.notes.append(dict(standardLampPositions=[[round(x,2),round(z,2)]for x,z in s.lamps]))

def shahe(s):
 g=s.static;park=s.srcMeta['garden']
 # Keep the north garden grade changes and paved relief. Only the previous
 # diagonal blue line inside the west park conflicts with the photographed loop.
 s.edit({7},lambda m,t,l,h,c:boxmask(c,[-311,63,-171,291])&(h[:,1]<.38),'west-park')
 foot=walks(s,'sw',park['paths'],.183,'#c9b99e',park['features'])
 g.begin('Shahe | crescent lawn')
 x,z=park['features'][0]['center'];r=park['features'][0]['r']
 for i,(u,v)in enumerate([(-1.18,-.227),(.08,.902),(2.92,3.75)]):
  for k in range(2):
   h=.441+k*.227
   g.arc(x,z,r+1.67+.57*k,h,.613,'#d5cebc',u,v,n=24)
   for j in range(24):
    a,b=u+(v-u)*j/24,u+(v-u)*(j+1)/24
    R=r+1.37+.57*k;xx=x+R*cos(a);X=x+R*cos(b);zz=z+R*sin(a);Z=z+R*sin(b)
    g.quad([xx,.092,zz],[xx,h,zz],[X,h,Z],[X,.092,Z],'#b4ad9f')
  for a in np.linspace(u+.05,v-.05,6):
   xx=x+19.11*cos(a);zz=z+19.11*sin(a)
   if free(s,xx,zz,.49):s.place('Privet',xx,.07,zz,a,1.353)
 for b in park['features'][1]['islands']:
  x,z,X,Z=b
  g.tile(b,.215,'#819052')
  g.border((x+X)/2,(z+Z)/2,X-x,Z-z,.251,.24,'#dfd7ca')
  for u in np.arange(x+.95,X,.83):
   for v in (z+.574,Z-.563):s.place('Privet',u,.194,v,u*.392)
  if free(s,(x+X)/2,(z+Z)/2,1.43):s.place('Braced sapling',(x+X)/2,.213,(z+Z)/2,0,1.48)
 g.begin('Shahe | road verge')
 rows=[
 ([(207.39,-434),(207.39,407)],13.6,29,1.18,0),
 ([(214,31.53),(480,31.53)],13.6,31,.93,1),
 ([(-151,316.15),(195,316.15)],11.9,26,1.34,0),
 ([(-443,277.1),(-306,277.1)],6.0,28,1.21,-1),
 ([(-460,275),(-448,325),(-448,405)],8.6,26,1.1,-1),
 ([(-446,410.4),(476,410.4)],15.3,29,1.14,0),
 ([(-147.5,-432),(-147.5,-264)],11.1,27,.91,0),
 ([(-470,-183.6),(-277,-183.6)],6,23,1.14,1),
 ([(-334.90,-436.90),(-337.92,-330.),(-339.34,-183.60)],6.8,24,1.03,0),
 ([(-472.2,-433.1),(-472.2,-194.5)],9.3,31,1.34,1),
 ([(-464.4,64.87),(-315.28,64.87),(-85.2,45.85),(196.1,45.85)],14.45,28,1.17,0),
 ([(-335,-79),(-335,42)],7,29,1.32,0),
 ([(-317.1,73.55),(-317.1,148),(-306.5,216.2),(-273.02,259.3),(-214.2,296.46),(-155,316)],10.53,24,1.13,1),
 ([(-459,71),(-459,261)],11.9,27,1.34,-1),
 ([(68.5,-227.52),(151,-223.21),(477,-223.21)],10.6,32,1.29,0),
 ([(-482,-438.6),(-158,-438.6),(149,-438.6)],8.5,31,1.22,-1)]
 streets(s,rows)
 # The deciduous belt across the western boundary is visible in the oblique.
 for k,(a,b) in enumerate([((-437.51,290),(-437.51,392)),((-430.31,399.47),(-177.36,399.47)),((-312.61,314.24),(-312.61,378.37)),((-395,311.88),(-392.21,353.44)),((-364.98,312.28),(-365.72,333.91))]):
  line=LineString([a,b])
  for j in np.arange(0,line.length,6.11):
   p=line.interpolate(j);x=p.x+1.03*sin(j*3.17+k);z=p.y+.81*cos(j+k*.43)
   if free(s,x,z,1.48):
    s.place('Way tree',x,.056,z,j,.914+.207*sin(k*21+j*2.79));s.positions.append((x,z,1.47))

 # Complete the pedestrian edge at the eastern sports fields. Keep a clear
 # drive between the aviation lawn, the western mast line and the court fence.
 for x,z,X,Z in [(216,126.9,469,132.23),(216,132.23,227.2,231.43),(228,228.09,351.2,231.46),(306,188,369.1,189.64),(379.7,176.2,462.5,178.04),(378.23,132.23,379.39,185)]:
  g.tile([x,z,X,Z],.158,'#b8b7a4' if x!=216 or z<130 else '#abae9e')
 for u in np.arange(218,468,2.47):g.flat(u,129.56,.023,5.19,.168,'#98998e')
 for z in [131.98,229.55]:
  for t in range(14):g.flat(201.21+t*.95,z,.44,3.31,.189,'#e8e6d9')
 s.protect(rect(216.01,133,226.47,227.9),'east athletics approach')
 for x,z in [(222.6,156),(222.6,192),(222.6,219),(304.99,128.1),(331.2,230.15)]:
  if free(s,x,z,.5,road=True):s.place('Twin bins',x,.154,z,1.571)
 # Existing fully modelled north garden footpath, with low bollards at its edges.
 a=s.srcMeta['nationalGarden']['paths'][0]
 trace=LineString(smooth(a['points']))
 for j in np.arange(0,trace.length,13.144):
  p=trace.interpolate(j);q=trace.interpolate(j+.3);alpha=math.atan2(q.y-p.y,q.x-p.x)
  x=p.x+sin(alpha)*1.611;z=p.y-cos(alpha)*1.611
  if not (-17.2<x<5.3 and -218.17<z<-189.63) and free(s,x,z,.385):s.place('Low path light',x,.252,z,alpha)
 s.rooms.append([-14.33,-213.08,2.88,-192.54,-3.16])
def hangzhou(s):
 d=s.srcMeta;g=s.static;g.begin('Hangzhou | missing road sections')
 for pair in d['roads']['treePairs']:
  for kind in ['stem','crown']:
   ni,j=pair[kind];v=s.inst[ni][j];assert np.linalg.norm(v[[0,2]]-pair['oldXZ'])<.09
   v[[0,2]]=pair['newXZ']
 for road in d['roads']['missing']:
  (x,z),(_,Z)=road['points'];w=road['width'];y=road['surfaceY'];L=Z-z
  g.box(x,y-.1,(z+Z)/2,w,.20,L,'#828789')
  for side in [-1,1]:
   u=x+(w*.5+.082)*side
   g.box(u,y+.003,(z+Z)/2,.186,.376,L,'#c1c1b8')
   g.flat(u-.366*side,(z+Z)/2,.091,L,.126,'#e9e6d9')
   for t in np.arange(z+2,Z-2,2.443):g.flat(u,t,.181,.032,y+.198,'#797b77')
   for t in np.arange(z+14,Z-4,24):
    g.flat(u-.423*side,t,.473,.851,.133,'#515657')
    for n in range(7):g.flat(u-.421*side,t-.334+.101*n,.454,.037,.139,'#989d9b')
  for a in np.arange(z+5,Z-5,5.97):g.flat(x,a,.118,2.851,.126,'#e6be59')
  for q in (z+3.1,Z-3.1):
   for n in range(6):g.flat(x,q-1.3+n*.52,w-.49,.297,.145,'#edebe6')
  for z0 in ([z+13.45,Z-8.11] if z<0 else [z+10.15,Z-16.87]):
   for n in range(14):g.box((x-w*.46)+.92*w*(n+.5)/14,y+.041,z0,w*.92/14,.083,.341,'#d5ac34' if n%2 else '#454b46')
  s.protect(rect(x-w/2,z,x+w/2,Z),'West road',.3)
 s.kit('Campus banners',flag)
 for i,(x,z,S) in enumerate(d['roads']['mainStreetLights']['positionsXZS']):
  s.place('Street standard',x,.163,z,0 if S>0 else pi)
  s.lamps.append((x,z));s.positions.append((x,z,.36))
  if i%3!=1:s.place('Campus banners',x,.163,z)
 rows=[([(-272.4,252.34),(263.4,252.34)],10,30.14,1.016,0),([(-271,-229.26),(261,-229.26)],10,30.3,1.132,0),([(-276.3,-455),(-279.41,-238)],10,31.81,1.224,-1),([(-285.89,262),(-285.89,420)],8,30.1,1.16,-1),([(-266.8,-469.1),(267.6,-469.1)],8,30.19,1.09,1),([(-274.5,442.5),(271.1,442.5)],8,31.11,1.312,-1)]
 streets(s,rows)
 for zone in d['landscape']:
  if 'suggestedLinks'in zone:
   paths=[{'points':p,'width':zone['width']} for p in zone['suggestedLinks']]
   key=zone['id'];walks(s,key,paths,zone['suggestedY'],'#c8c7b6')
  if zone['id']=='HZ-IMPRESSION':
   for i,(x,z)in enumerate(zone['edgeReedsXZ']):
    for n in range(8):
     a=n*1.859;u=x+.666*cos(a);v=z+.65*sin(a)
     s.place('Tuft',u,.327,v,n,1.55+.61*sin(n*3.113))
     g.disk(u+.391,v+.427,.121,.353+.0012*n,'#628347',7)
  if zone['id']=='HZ-WET':
   for x,z,r in zone['decks']:
    g.arc(x,z,r-.118,.831,.124,'#977659',n=53)
   for path in zone['walks']:
    l=LineString(smooth(path))
    for i in np.arange(4,l.length,13.38):
     p=l.interpolate(i);q=l.interpolate(i+.63);a=math.atan2(q.y-p.y,q.x-p.x)
     X=p.x+1.66*sin(a);Z=p.y-1.66*cos(a)
     if free(s,X,Z,.36):s.place('Low path light',X,.548,Z)
