"""Vision Garden. The tilted garden theatre, red ring and wooden forecourt.

Local layout derives from the ground plan and two independent viewpoints:
the roof of the New Main Building and the plaza panorama. Dimensions use
the previous circle as a scale anchor, not a survey of the real campus.
"""
from math import atan2,cos,sin,pi,tau,sqrt
import numpy as np
from shapely.geometry import Polygon,Point,LineString,box
import shapely as sh
from sitekit import ROOT,read,smooth,parts
from sight_garden import bush,tree

X,Z=289.04,264.84
RED=(296.52,283.49)
WOOD=(282.84,287.23)
GROUND=.267
RADIUS=9.96
# Centreline of the red footpath, outside the grass ridge and the parcel hall.
WEST=[(283.,288.5),(285.8,293.8),(289.6,298.5),(295.16,304.44),(301.1,312.65),
      (309.83,316.1),(319.,318.2),(328.4,317.4),(334.1,315.6)]
EAST=[(296.8,283.94),(301.51,290.7),(309.37,294.35),(325.471,298.41),
      (332.499,303.99),(334.95,311.522),(344.,312.46),(350.541,309.65),
      (354.16,303.914),(354.44,295.75),(359.,289.),(365.,285.33),(374.2,286.88),
      (383.74,289.94),(393.26,288.266),(404.65,283.84),(414.11,280.23),(424,279.13)]

def paths(rows,sites):
    # Original, well-supported southern loop and footpaths are left unchanged.
    # Avoid a path across the parcel counter, and a second path through the H paving.
    out=[]
    for row in rows:
        title=row['name']
        if title in ('西北圆场至中段','西侧环路','北部东西向主径','北中小路','北区短支','东侧靠近圆点'):continue
        if title=='南部环园主径':
            row=dict(row,points=[[334.119,310.23],[336.517,315.12],*row['points'][5:]])
        if title=='东侧小环':
            row=dict(row,points=[[409.29,282.472],[415,287],[417,294],[415,301],[410,310],[411,321]])
        if title=='中部弧径':
            row=dict(row,points=[[335,323],[342,321],[352,319],[365,321.6],[375.14,320.85],
                                 [386.26,320.634],[395,319.2],[400,322],[406,322]])
        out.append(row)
    out.extend([dict(name='唯实园西支',width=3.32,points=[(279.07,289.5),(279.62,305),(278.96,322.98),
                  (277.34,335.28),(271.41,347.734),(267.1,365.7)]),
                dict(name='连往双圆台阶',width=1.744,points=[(378.34,287.21),(378.855,296.26)]),
                dict(name='南侧穿林',width=2.206,points=[(373.49,315.45),(374.086,320.65)])])
    return out,[p for p in sites if 'outerR' not in p]

def retire(site):
    def cover(mat,t,lo,hi,mid):
        # Two superposed sketches remained above the continuous garden paths.
        if mat==8:return ((lo[:,0]>351.7)&(hi[:,0]<360.9)&(lo[:,2]>258.1)&(hi[:,2]<275.21)&
                          (lo[:,1]>.177)&(hi[:,1]<.269))
        return ((lo[:,0]>266)&(hi[:,0]<434.41)&(lo[:,2]>230)&(hi[:,2]<406)&(lo[:,1]>.24)&(hi[:,1]<.44))
    p=len(site.strip)
    site.edit({8,59},cover,'Weishi | superseded zigzags and short blind apron')
    assert {q['mat']:q['removed'] for q in site.strip[p:]}=={8:70,59:180},site.strip[p:]

def slab(g,loop,y,bottom,mat):
    g.poly(loop,y,mat,y-bottom)

def step_pt(u,v,y):
    # Seated visitors look southwest. Positive v points up the stairs.
    return (X+.81734*u+.57615*v, y, Z+.57615*u-.81734*v)

def stage(site):
    g=site.static
    g.begin('Vision Garden | inclined oval, seat planks and retaining cheek')
    r=RADIUS
    # Step edges are straight chords of the ellipse. The retaining lip
    # rises continuously from both ends rather than following a staircase.
    r2=8.631
    y=GROUND+.055
    def edge(v):return r*sqrt(max(0.,1-(v/r2)**2))
    def surface(v):return (.316+min(2.272,max(0.,v+4.69)*.283))
    def row(a,b,h,tint):
        ring=[step_pt(sign*edge(v),v,h)[::2]for sign,P in [(1,np.linspace(a,b,14)),(-1,np.linspace(b,a,14))]for v in P]
        slab(g,Polygon(ring),h,.229,'stone:'+tint)
    # Flat front deck. Boards end on the curved edge. Each block terminates
    # against a single concrete cheek, so its ends have no exposed voids.
    front=-3.17
    row(-r2,front,y,'#ad8b6a')
    for k,u in enumerate(np.arange(-r,r,.159)):
        v0=-r2*sqrt(max(0.,1-(u/r)**2))
        if front-v0<.18:continue
        g.beam(step_pt(u,v0+.085,y+.004),step_pt(u,front-.006,y+.004),.012,.007,'#705647')
    for i in range(6):
        a=front+i*1.097;b=a+1.097
        Y=y+(i+1)*.291
        row(a,b,Y,'#75553d' if i%2 else '#825e43')
        for j in range(7):
            v=a+.0775+j*.15635
            L=edge(v)-.014
            c=('#ae8562','#997254','#b68e6d','#a88062')[(j+i*2)%4]
            g.beam(step_pt(-L,v,Y+.013),step_pt(L,v,Y+.013),.152,.029,'stone:'+c)
            for t in [-.668,-.216,.205,.677]:
                u=t*L+.19*((j+i)%2)
                g.beam(step_pt(u,v-.074,Y+.029),step_pt(u,v+.074,Y+.029),.014,.006,'#5f4838')
        # A narrow upper nosing and the dark joint below it.
        for H,dh,col in [(Y-.031,.069,'#a88469'),(Y-.081,.017,'#493830')]:
            L=edge(a)
            g.beam(step_pt(-L,a-.012,H),step_pt(L,a-.012,H),.041,dh,'stone:'+col)
    back=front+6*1.097
    level=y+1.733
    row(back,r2,level,'#647340')
    for j,v in enumerate(np.arange(back+.427,r2-.136,.574)):
        for k,u in enumerate(np.arange(-edge(v)+.627,edge(v)-.423,.618)):
            x,_,z=step_pt(u,v,0.)
            bush(site,x,z,.737+.298*abs(cos(j*2+k)),j%2,level-.036)
    for i in range(108):
        a,b=tau*i/108,tau*(i+1)/108
        def point(t,side,h):
            return step_pt((r+side)*cos(t),(r2+side)*sin(t),h)
        def lip(t):
            return surface(r2*sin(t))
        if max(lip(a),lip(b))<.326:continue
        # Sloping stone shell and a pale curved coping.
        for inner,outer,lo,hi,c in [(.244,.244,-.176,0.,'#dedbcf'),(1.465,.244,None,-.176,'#c8c7c3'),
                                   (.01,.01,None,0.,'#c2c3bb')]:
            def low(t):return GROUND+.005 if lo is None else max(GROUND+.007,lip(t)+lo)
            mat='stone:'+c
            g.quad(point(a,inner,low(a)),point(b,inner,low(b)),
                   point(b,outer,max(GROUND+.007,lip(b)+hi)),point(a,outer,max(GROUND+.007,lip(a)+hi)),mat)
        g.quad(point(a,.007,lip(a)),point(a,.244,lip(a)),point(b,.244,lip(b)),point(b,.007,lip(b)),'stone:#f4eddd')
    for j,a in enumerate(np.arange(-.812,pi+.391,.0531)):
        x,_,z=step_pt((r+1.67)*cos(a),(r2+1.715)*sin(a),0)
        bush(site,x,z,.772+.185*sin(j),j%2,GROUND-.011)

def rings(site):
    g=site.static
    g.begin('Vision Garden | paired circles at plaza edge')
    x,z=RED
    g.disk(x,z,3.715,GROUND+.012,'#4e5150',80)
    g.disk(x,z,2.193,GROUND+.024,'#bcad9d',80)
    start=.058;end=2*pi-.442
    # An opening facing the east fork. Sloped outside face on a darker base.
    cross=[(2.17,.021),(2.19,.461),(2.226,.486),(2.842,.486),
           (2.886,.45),(2.831,.107),(2.763,.021)]
    for i in range(85):
        a,b=start+(end-start)*i/85,start+(end-start)*(i+1)/85
        def p(t,q):return [x+q[0]*cos(t),GROUND+q[1],z+q[0]*sin(t)]
        C=['#8a122a','#af1c40','#b72744','#ae203f','#9a1832','#671023','#64102b']
        for j,q in enumerate(cross):
            h=cross[(j+1)%len(cross)]
            g.quad(p(a,q),p(b,q),p(b,h),p(a,h),'stone:'+C[j])
        if i in (0,84):
            g.raw([p(a if not i else b,q)for q in cross],[(0,j-1,j)for j in range(2,len(cross))],'stone:#89122c')
    x,z=WOOD
    g.disk(x,z,6.284,GROUND+.01,'#554e49',98)
    g.disk(x,z,4.847,GROUND+.018,'#806b59',98)
    for j in range(-32,33):
        offset=j*.15
        L=sqrt(max(0.,4.84**2-(abs(offset)+.075)**2))
        if L<.061:continue
        c=('#ba9c7d','#a58a6e','#b6997e','#b39a86')[j%4]
        g.box(x+offset,GROUND+.028,z,.143,.019,L*2.,'stone:'+c)
        for dz in np.arange(-L+1.211+.613*(j%3),L-.17,2.719):
            g.box(x+offset,GROUND+.04,z+dz,.141,.007,.016,'#6c6052')
    g.arc(x,z,4.881,GROUND+.018,.074,'#877e72',n=104)
    g.arc(x,z,6.215,GROUND+.017,.056,'#8f8777',n=104)
    for j in range(126):
        t=j*tau/126
        g.stroke(x+4.932*cos(t),z+4.932*sin(t),x+6.174*cos(t),z+6.174*sin(t),
                 GROUND+.015,.014,'#454341')
    x,z,r=274.432,275.585,3.344
    g.disk(x,z,r,GROUND+.009,'stone:#c3b09b',54)
    for k in range(5):g.arc(x,z,r*(k+1)/5,GROUND+.014,.021,'#88765e',n=56)
    # Paving joint from the red ring towards the theatre.
    g.stroke(294.946,280.057,293.12,276.445,GROUND+.01,.36,'#646358')

def spring_edge(site):
    g=site.static
    g.begin('Vision Garden | raised grass crescent')
    wall=Polygon([(305.2,296.63),(315.916,298.473),(323.484,300.771),(328.545,304.659),
           (330.192,309.3),(328.28,312.656),(322.13,313.354),(314.948,311.789),
           (309.048,308.24),(303.15,303.266),(298.03,298.694),(298.64,296.277)]).buffer(2.11,quad_segs=5).buffer(-1.614,quad_segs=5)
    # Cap the retaining wall with a gently rising grassy surface.
    soil=wall.buffer(-.273)
    g.poly(wall,.899,'rockface:#c3ab8e',1.043)
    g.poly(soil,.935,'lawn:#8fac64',.046)
    for p in np.arange(.24,wall.exterior.length,.692):
        a=wall.exterior.interpolate(p);b=wall.exterior.interpolate(p+.32)
        theta=atan2(b.y-a.y,b.x-a.x)
        for j in range(3):
            X=a.x+j*.049*cos(theta);Z=a.y+j*.049*sin(theta)
            l=.327+.009*sin(p*3.75+j)
            X+=.069*cos(p*7.88+j)*sin(theta)
            Z-=.069*cos(p*7.88+j)*cos(theta)
            u=l*cos(theta);v=l*sin(theta)
            g.beam((X-u,.306+.211*j,Z-v),(X+u,.306+.211*j,Z+v),.294,.206,
                   'rockface:'+['#b89f83','#c1ae97','#c9b198','#a8927a'][int(7.2*p+j)%4])
    for j,(x,z)in enumerate([(307.09,302.14),(317.456,304.65),(325.51,307.638)]):
        site.place('Dwarf maple',x,.875,z,1.81*j,1.31 if j==1 else .939)
    for j in range(23):bush(site,311.+j*.718,304.112+.21*j,1.15+.322*cos(j),j%2,.873)
    site.protect(wall,'Vision Garden raised lawn',.18)

def plaza(site):
    g=site.static
    g.begin('Vision Garden | new plaza and continuous red loop')
    front=sh.union_all([Point(X,Z).buffer(14.84,quad_segs=25),box(271.834,266.02,299.823,290.1),
        Point(*WOOD).buffer(6.709,quad_segs=21),Point(*RED).buffer(4.608,quad_segs=20),
        box(266.451,259.815,280.911,276.641),box(267.,272.6,291.71,286.617)])
    # Rounded shoulders protect the old access from Science Park Road.
    front=front.buffer(-1.173).buffer(3.201).buffer(-2.028)
    slab(g,front,GROUND,-.152,'tile:#cfc3af')
    site.protect(front,'Vision Garden | plaza perimeter',.37)
    east,west=[LineString(smooth(p,3))for p in [EAST,WEST]]
    walk=sh.union_all([east.buffer(2.099),west.buffer(2.351)])
    path=walk.difference(front.buffer(-.139))
    slab(g,path,.244,-.139,'walk:#b67164')
    inside=path.buffer(-.025)
    g.poly(sh.union_all([east.buffer(.036),west.buffer(.036)]).intersection(inside),.252,'#e0ccab')
    site.protect(walk,'Vision Garden | main east and west walk',.295)
    # Both paths sit on a shallow embankment. The grass falls away outside
    # their verges instead of leaving the former raised strip in free space.
    turf=walk.buffer(1.653,quad_segs=3).difference(front.buffer(-.04))
    g.poly(turf,.194,'lawn:#85a358',.331)
    g.poly(front.buffer(.966,quad_segs=3),.178,'lawn:#7c9855',.324)
    stage(site)
    rings(site)
    spring_edge(site)
    for i,(x,z,v) in enumerate([(305.183,270.923,.97),(308.28,283.74,.86),(315.5,286.773,.717),
                              (327.46,291.745,1.04),(341.92,299.58,.89),(321.3,279.44,1.013)]):
        tree(site,x,z,i*1.47,v,i%3,.076)
    for i in range(43):
        t=i/42
        bush(site,301.15+t*24.,280.672+10.71*t*t,.868+.153*sin(i),i%2,.021)
    for i in range(16):
        t=i/15
        bush(site,303.23+t*8.,286.41+1.46*t,.821+.168*cos(i),i%2,.023)
    g.tile((303.185,284.83,304.477,286.36),.172,'tile:#afa68e')
    g.box(303.832,.024,285.595,1.292,.284,1.53,'#bdb49c')
    site.place('Twin bins',303.83,.117,285.628,1.625,1.074)
    for x,z in [(301.,280.217),(291.952,295.687),(323.32,295.434),
                (341.255,307.041),(369.602,282.4),(395.619,292.84)]:
        site.place('Garden disc lights',x,.085,z,0,1.085)

def build(site):
    retire(site)
    plaza(site)
    return views()

def catalog(byid,add,ref,pose):
    b=byid['XY-WEISHI']
    b['aliases']=list(dict.fromkeys(b['aliases']+['唯实园红圈','唯实园圆形广场','唯实园阶梯看台','木台','环形座椅']))
    b['facade']='新主楼南面有一圈向一侧抬高的石边，里面是六级木台。木台对面是红色环座和一块圆木铺地，树下的红色小路从两侧绕过草坡。'
    b['limits']='铺地按屋顶俯拍和现场全景估计。坐凳开口、石边弧度、阶数、坡度和林下支路均未实测。'
    b['stage']='景观'
    b['geometryUpdated']=True

def views():
    doc=read(ROOT/'evidence/sight-weishi.json')
    return [dict(id=v['id'], code='refine-obs-sightweishi-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
