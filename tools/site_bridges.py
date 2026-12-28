"""Hangzhou campus crossings. Model levels follow actual mesh intersections."""
from sitekit import *
# id, travel direction, fixed coordinate, first/last ramp edges, main deck,
# width in the V5 coordinates, ground ends and target height.
LINKS=[
 ('HZ-W1',0,252.30,-378.2,-282.3,-352.24,-302.44,9.12,.171,.223,.772),
 ('HZ-S2',1,102.90,435.21,488.431,447.22,474.139,9.84,.274,.194,.781),
 ('HZ-E1',0,-229.20,266.85,319.72,270.01,311.114,11.28,.118,.128,.714),
 ('HZ-N1',1,-96.86,-515.17,-458.87,-511.12,-462.27,10.68,.136,.128,.709),
 ('HZ-W2',0,53.125,-368.43,-272.029,-352.17,-288.49,7.23,.162,.152,.862),
 ('HZ-W3',0,-45.414,-366.719,-272.048,-342.11,-291.42,7.013,.15,.136,.86)]
def link(g,key,axis,loc,a,b,c,d,w,h1,h2,deck):
 foot=key in ('HZ-W3','HZ-W2')
 older=key in ('HZ-W1','HZ-S2')
 walk=1.91 if older else (0 if foot else (4.37 if axis==0 else 6.294))
 def point(p,y,k):return (loc+k,y,p) if axis else (p,y,loc+k)
 def span(x,X,k,K,y,Y,col):
  g.quad(point(x,y,k),point(x,y,K),point(X,Y,K),point(X,Y,k),col)
 def upright(x,X,k,y,Y,t,T,col):g.quad(point(x,y,k),point(X,Y,k),point(X,T,k),point(x,t,k),col)
 def roadheight(u):
  if u<c:return h1+(deck-h1)*(u-a)/(c-a)
  if u>d:return h2+(deck-h2)*(b-u)/(b-d)
  return deck
 def row(u,r0,r1,col,z0=.013):
  F=roadheight(u);A=roadheight(u+r1)
  span(u,u+r1,r0-.05,r0+.05,F+z0,A+z0,col)
 # Make a raised structural web, including solid ramps with the same slope
 # as the road and side bands, not a coloured floating strip.
 for x,X in [(a,c),(c,d),(d,b)]:
  y,Y=roadheight(x),roadheight(X)
  span(x,X,-w/2,w/2,y,Y,'tile:#c8c6ba' if foot else 'road:#656c6c')
  depth=.299 if x==c else .397
  span(x,X,-w/2,w/2,y-depth,Y-depth,'#848886')
  for i in (-1,1):
   edge=i*w*.5
   upright(x,X,edge,y,Y,y-depth,Y-depth,'#777f7d')
   if not foot:
    span(x,X,edge,i*(w*.5+walk),y+.088,Y+.088,'tile:#b3b2a7')
    upright(x,X,edge,y+.088,Y+.088,y-.06,Y-.06,'#dad8c9')
    outer=i*(w*.5+walk)
    upright(x,X,outer,y+.088,Y+.088,y-depth,Y-depth,'#8f9691')
    span(x,X,edge-i*.207,edge-i*.109,y+.009,Y+.009,'#eee6d9')
    span(x,X,edge+i*.141,edge+i*.352,y+.095,Y+.095,'#d1d1c4')
   else:
    span(x,X,edge-i*.331,edge-i*.06,y+.012,Y+.012,'#a8ada8')
   if not older:
    # The visible vertical rails follow the measured long edges.
    off=i*(w*.5+walk-.133)
    for level,h in [(.168,.118),(.625,.054),(1.138,.076)]:
     g.beam(point(x,y+level,off),point(X,Y+level,off),.081,h,'#8b989c'if level<1 else '#c5ced0')
    count=math.ceil((X-x)/1.837)
    for u in np.linspace(x,X,count+1)[:-1]:
     q=roadheight(u)
     g.beam(point(u,q+.019,off),point(u,q+1.164,off),.07,.071,'#87979b')
  if not foot:
   span(x,X,-.076,.076,y+.013,Y+.013,'#cfad58')
   for m in np.arange(x+.419,X-1.47,4.108):
    for sign in [-1,1]:row(m,sign*(w*.271),1.57,'#e8e4db')
  else:
   for u in np.arange(x+.33,X-.244,2.465):span(u,u+.036,-w/2+.31,w/2-.31,roadheight(u)+.007,roadheight(u+.036)+.007,'#929a99')
 if not foot:
  for pos in (c+4.127,d-3.864):
   for k in (1,-1):
    x=pos-.918*k
    # Double offset chevrons in the direction of the lane.
    center=(w*.237*k)*(1 if axis==0 else -1)
    if axis==0:center*=1
    span(x,x+1.946*k,center-.091,center+.091,deck+.017,deck+.017,'#e9e6da')
    g.raw([point(x+k*1.794,deck+.022,center-.491),point(x+k*1.794,deck+.022,center+.491),point(x+k*2.857,deck+.022,center)],[[0,1,2]],'#e9e7db')
 else:
  # The two pedestrian bridges terminate in small paved landings before
  # the public verge, with short turns along the river.
  g.box(a+2.91,.042,loc,9.176,.227,12.345,'tile:#c1bbae')
  for k in (-1,0,1):g.post(a+1.82,loc+k*2.133,.157,.854,.097,'#7b8381',7)
 for u in (c+2.5,d-2.5):
  for off in (-.301,.301):
   p=point(u,.16,w*off)
   g.post(p[0],p[2],-.417,deck-.121,.362,'#90928e',10)
def build(s):
 if s.key!='hangzhou':return []
 g=s.static;g.begin('HIC | west bank, north and east crossings')
 # Two short former footbridge pads ended in open water. Remove their
 # surface, posts and handrail. Do not disturb R1/R2 or the wetland bridges.
 ids={i for i,m in enumerate(s.d['materials']) if m['name']in ('Dark anodized frames','Road paint','Pale limestone')}
 def stubs(m,t,l,h,c):
  same=(l[:,0]>-325.324)&(h[:,0]<-273.912)&(h[:,1]<1.36)&(h[:,1]>.47)
  return same&(((l[:,2]>-52.23)&(h[:,2]<-38.7))|((l[:,2]>46.34)&(h[:,2]<59.96)))
 s.edit(ids,stubs,'HZ west footbridge stubs')
 # Long footbridges and both vehicle approaches meet the existing streets.
 for row in LINKS:
  link(g,*row)
  name,ax,u,a,b,c,d,w,*_=row
  clip=rect(u-w*.5-1,a,u+w*.5+1,b)if ax else rect(a,u-w*.5-1,b,u+w*.5+1)
  s.protect(clip,name,.176)
 # Move procedurally placed trees on open water back to the nearest bank.
 # Avoid false positives on vegetated islands in the separate campus pond.
 water=next(p for p in s.d['meshes'][0]['primitives'] if s.d['materials'][p['material']]['name']=='Reflective water')
 V=array(s.d,s.b,water['attributes']['POSITION']);triangles=V[array(s.d,s.b,water['indices']).reshape(-1,3)]
 river=sh.union_all([Polygon(v[:,[0,2]])for v in triangles if np.ptp(v[:,1])<.01 and Polygon(v[:,[0,2]]).area>1.])
 s.protect(river,'outer canals',.077)
 g.begin('HIC | west canal footpath')
 route=LineString(smooth([(-355.411,-102),(-350.34,-61.672),(-352.05,-41.44),(-349.14,-11.41),(-363.86,21.21),(-363.41,54.796),(-353.46,112.526),(-358.86,166.01),(-349.91,249.211)],2))
 walk=route.buffer(1.491,quad_segs=3).difference(river)
 g.poly(walk,.151,'walk:#b3af94',.299)
 s.protect(walk,'West bank walk',.14)
 s.notes.append(dict(section='Hangzhou exterior bridges',crossings=LINKS,heights='桥面与引坡按本模型地表和河面修正，未做实地标高测量。'))
 return []
