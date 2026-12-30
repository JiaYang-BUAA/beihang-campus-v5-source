"""Display model of the Shenzhou return capsule on the New Main terrace.

The silver shoulder, off-centre top fittings, yellow glass and flag use
the campus pictures in ground-pod.json. This is a visual study of a
campus exhibit. No spacecraft specifications are used.
"""
from math import sin,cos,pi,atan2
import numpy as np
from scipy.interpolate import PchipInterpolator
from shapely.geometry import Polygon,LineString,box
from sitekit import ROOT,read,tri,parts,Geometry
from observed_art import Studio
from field_venue import _subset
from walk_street import views
from shapely.ops import unary_union

DATA=read(ROOT/'evidence/ground-pod.json')
X,Z=399.44,121.18
GRADE=5.224
BYPASS=[(397.744,122.31),(397.999,122.31),(398.58,122.819),(399.072,123.042),
        (399.824,123.04),(400.269,122.809),(400.951,122.31),(401.251,122.31)]
SILVER='patina:#bcbdb8'
RIM='steel:#a5a69f'
DULL='patina:#a3a7a5'
WHITE='skin:#c4c4bd'
INK='#494944'
PROFILE=PchipInterpolator([.511,.624,.824,1.173,1.454,1.647,1.816,1.949,2.101,2.256,2.373,2.452,2.506],
                          [1.253,1.246,1.22,1.179,1.15,1.124,1.089,1.044,.967,.845,.709,.563,.427])
# Coordinates below are in the unwrapped azimuth, height plane.
PORTS=[(0.,1.634,.166,.18),(.586,.773,.041,.042),(.584,.907,.041,.042)]
GOLD='patina:#cc9a42'


def _remove(s):
    counts={59:0,64:0}
    def cut(m,t,l,h,c):
        ok=_subset(l,h,397.9,400.98,5.25,8.01,119.50,122.8)
        counts[m]+=int(ok.sum())
        return ok
    s.edit({59,64},cut,'Shenzhou exhibit | isolated shell, name plate and legs')
    assert counts=={59:2948,64:8532},counts
    return counts


def skin(a,y,dr=.0):
    r=PROFILE(y)+dr
    return np.stack([r*np.sin(a),np.broadcast_to(y,np.shape(r*np.sin(a))),r*np.cos(a)],axis=-1)


def oval(a,y,w,h,n=36):
    t=np.arange(n)*2*pi/n
    return np.stack([a+w*np.cos(t),y+h*np.sin(t)],axis=-1)


def relief(g,poly,dr,mat):
    for body in parts(poly):
        a,f=tri(body)
        if len(f):g.raw(skin(a[:,0],a[:,1],dr),f,mat)


def _shell(g):
    g.host.begin('Shenzhou | rounded shoulder and three open apertures')
    holes=unary_union([Polygon(oval(*p))for p in PORTS])
    # Use a regular panel field except at the three apertures. Preserve
    # separate steel collars around the openings and a recessed glass disc.
    y=np.unique(np.r_[np.linspace(.511,1.673,18),np.linspace(1.673,2.506,18)])
    t=np.linspace(-pi,pi,85)
    q=skin(t[None,:],y[:,None])
    q[:,-1]=q[:,0]
    for j,(Y,H) in enumerate(zip(y,y[1:])):
        for i,(u,v) in enumerate(zip(t,t[1:])):
            if u<.652 and v>-.193 and H>.695 and Y<1.866:
                b=box(u,Y,v,H)
                if b.intersects(holes):
                    relief(g,b.difference(holes),0,SILVER);continue
            g.quad(q[j,i],q[j,i+1],q[j+1,i+1],q[j+1,i],SILVER)
    angles=np.arange(72)*pi/36
    g.surface([[(r*sin(a),h,r*cos(a))for a in angles]for h,r in
               [(.318,.648),(.346,.835),(.394,1.016),(.466,1.209),(.509,1.254)]],'patina:#3b3e38',True)
    g.disk(0,0,.652,.318,'#313531',48)
    g.surface([[(r*sin(a),y,r*cos(a))for a in angles]for y,r in
               [(.487,1.237),(.505,1.255),(.523,1.256)]],DULL,True)
    for k,(a,y,w,h)in enumerate(PORTS):
        rings=[skin(*oval(a,y,w*u,h*u).T,r)for r,u in (
            [(.002,1.103),(.021,1.085),(.03,1.027),(.033,.983),(.018,.949),(-.025,.915)]if k==0
            else [(.002,1.257),(.008,1.126),(.007,.954),(-.024,.938),(-.078,.919)])]
        g.surface(rings[:4 if k==0 else 3],RIM,True)
        g.surface(rings[3 if k==0 else 2:],'#555854'if k==0 else '#383a3d',True)
        centre=skin(a,y,-.022 if k==0 else -.077)
        if k==0:
            rim=rings[-1]
            rings2=[centre+(rim-centre)*f+[0,0,.0069*(1-f*f)] for f in (.001,.29,.62,.881,1)]
            g.surface(rings2,'skin:#dab860',True)
        else:
            n=len(rings[-1]);disc=np.vstack([rings[-1],centre])
            g.raw(disc,[[n,i,(i+1)%n]for i in range(n)],'#202428')
        if k==0:
            for j in range(12):
                t=pi*j/6
                g.round(skin(a+w*1.052*cos(t),y+h*1.052*sin(t),.027),
                        (.0061,.0062,.0059),'steel:#858a88',6,4)
    # Three upper patches and side rings against the silver shoulder.
    for a,y,w,h in [(0,2.189,.168,.094),(.473,2.318,.167,.068),
                    (1.341,.882,.138,.145), (1.328,1.397,.153,.141)]:
        step=.029 if a>1 else .012
        g.surface([skin(*oval(a,y,w*s,h*s).T,r)for s,r in
                  ((1.03,.002),(1,step),(.955,step))],DULL,True)
        if a>1:
            g.surface([skin(*oval(a,y,w*s,h*s).T,r)for s,r in
                       ((.955,step),(.86,.068),(.81,.076))],WHITE,True)
            relief(g,Polygon(oval(a,y,w*.81,h*.81)),.076,DULL)
    g.round(skin(.427,2.34,.021),(.047,.026,.036),'#494c49',11,5)
    # Offset collar. A vertical blade to the left and a canted box on the
    # right distinguish the school exhibit from a symmetric round cap.
    ring=lambda r,y:[(r*sin(a)-.047,y,r*cos(a)-.042)for a in angles]
    g.surface([ring(r,y)for r,y in ((.527,2.423),(.514,2.667),(.501,2.688))],
              SILVER,True)
    g.disk(-.047,-.042,.503,2.687,DULL,64)
    g.arc(-.047,-.042,.463,2.694,.053,'#959891',n=57)
    g.box(-.59,2.467,.061,.064,.384,.427,RIM)
    g.box(-.559,2.656,.063,.124,.037,.448,WHITE)
    g.beam((.558,2.488,.011),(.928,2.203,.011),.443,.116,SILVER)
    g.beam((.579,2.556,.011),(.945,2.274,.011),.469,.029,WHITE)
    # A dark lip and quiet panel seams, not thick hoops.
    for a in (.813,-1.122,2.471,-2.513):
        band=np.linspace(.525,2.355,35)
        g.surface([skin(a-.003,band,.0027),skin(a+.003,band,.0027)],'patina:#a5a69c')
    for j in range(36):
        a=j*pi/18
        g.round(skin(a,.575,.002),(.0064,.0065,.0064),'steel:#8c8e88',6,4)


def _flag(g):
    # The red field is curved onto the skin. Build it as narrow ruled
    # panels so that no outer corners disappear through the round body.
    g.host.begin('Shenzhou | curved flag and weathered silver panels')
    def uv(u,v):return ((u-15)*.01379,1.191-v*.01656)
    for k in range(30):
        a,b=uv(k,0),uv(k,20)
        g.quad(skin(*a,.007),skin(*b,.007),skin(*uv(k+1,20),.007),skin(*uv(k+1,0),.007),
               '#b62e33')
    for x,y,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        angle=-pi/2 if r==3 else atan2(5-y,5-x)
        pts=[uv(x+r*(.382 if j%2 else 1)*cos(angle+j*pi/5),
                y+r*(.382 if j%2 else 1)*sin(angle+j*pi/5))for j in range(10)]
        relief(g,Polygon(pts),.014,'#e4b855')
    # Small areas of worn paint are visible in the two 2022 photographs.
    # Use deterministic islands on the surface, not a photograph texture.
    rng=np.random.default_rng(20220523)
    for j in range(137):
        u=rng.uniform(-1.469,1.532);y=rng.uniform(.598,2.395)
        if abs(u)<.26 and .785<y<1.89:continue
        if any(((u-x)/w)**2+((y-Y)/h)**2<2.15 for x,Y,w,h in PORTS):continue
        r=rng.uniform(.009,.031)
        for _ in range(1+j%4):
            a=u+r*rng.uniform(-.8,.8);b=y+r*rng.uniform(-1.1,1.1)
            r1=r*rng.uniform(.27,.89)
            ring=[]
            for i in range(9):
                t=2*pi*i/9;h=r1*rng.uniform(.47,1.29)
                ring.append((a+cos(t)*h,b+sin(t)*h*1.237))
            mat=('patina:#afb2ab','patina:#d0cfc6','patina:#c8c9c1','patina:#b7b5ad')[j%4]
            relief(g,Polygon(ring),.0032+.00067*_,mat)


def _stand(g):
    g.host.begin('Shenzhou | feet, inclined metal inscription and low garden light')
    for k in range(6):
        a=-.273+k*pi/3
        r=1.31
        # Forward and aft legs splay toward the sides. They meet the
        # actual lawn, 40 mm below the old marker datum.
        x,z=sin(a)*r,cos(a)*r
        g.pipe((x,-.024,z),(.976*sin(a+.133),.519,.976*cos(a+.133)),.0221,RIM,9)
        g.post(x,z,-.021,.023,.04,'steel:#7a7b73',9)
    # Two lifting eyes and a pair of triangular supports behind the plate.
    for sign in (-1,1):
        x=sign*.258
        g.pipe((x,.015,1.497),(x,.399,1.36),.011,'steel:#817d68',6)
        g.pipe((x,.023,1.197),(x,.411,1.351),.013,'steel:#817d68',6)
        g.pipe((sign*.118,.421,1.34),(0,.493,1.329),.008,'steel:#656555',6)
    g.beam((-.337,.217,1.419),(.337,.217,1.419),.019,.028,INK)
    def p(u,y,d=.002):return u,y,1.536-.394*y+d
    g.quad(p(-.337,.004),p(.337,.004),p(.337,.433),p(-.337,.433),'glint:#ba9449')
    for j in range(2):
        y=(.012,.428)[j]
        g.beam(p(-.338,y),p(.338,y),.028,.009,GOLD)
    for u in (-.334,.334):g.beam(p(u,.009),p(u,.432),.016,.016,GOLD)
    # Only reproduce legible fragments. The date is obscured by reflections.
    for y,text,w in ((.343,'中国人的“飞天梦”',.437),(.148,'北京航空航天大学',.257),(.089,'材料科学与工程学院八五级',.416)):
        plate=Geometry('xueyuan')
        plate.label(text,(0,y,0),w,'#5b4026','south')
        for c,patch in plate.parts.items():
            pts=np.concatenate(patch).reshape(-1,3)
            g.raw([p(x,v,.01)for x,v,_ in pts],np.arange(len(pts)).reshape(-1,3),c)
    for x in (-.291,.291):
        for y in (.043,.394):g.round(p(x,y,.008),(.007,.007,.009),'#926d34',6,4)
    g.box(1.627,.058,1.088,.297,.159,.271,'stone:#978e75')
    g.box(1.627,.333,1.088,.212,.526,.175,'#62615a')
    g.box(1.627,.581,1.088,.252,.056,.248,'#555653')
    g.box(1.627,.463,1.191,.176,.136,.061,'#373a36')
    g.box(1.627,.493,1.218,.155,.049,.048,'#d5cfb6')
    g.box(1.627,.521,1.233,.207,.035,.093,'#454847')


def _garden(s):
    g=s.static
    g.begin('Shenzhou | lawn paths, paved strip and low hedge')
    # Return to the paths retained from the aerial plan. Keep grass beneath
    # the feet and the forecourt plate. The straight path is on the left when
    # facing the capsule from the north, with setts turning across the front.
    g.poly(box(401.212,118.783,401.976,122.544),5.279,'walk:#c0b8a9',.066)
    for k in range(7):
        g.flat(401.594,118.896+k*.552,.749,.017,5.287,'#8c8577')
    for x in (401.433,401.762):
        for z in np.arange(118.91,122.525,.179):
            g.disk(x,z,.017,5.294,'#8e826e',6)
    # Continuity behind the capsule. This changes the arc of the path. Its previous
    # straight chord ran under the feet. The new inner edge clears them.
    bypass=LineString(BYPASS).buffer(.284,cap_style='flat',quad_segs=5)
    g.poly(bypass,5.271,'walk:#c1b9a9',.074)
    band=box(395.001,118.805,401.214,119.489)
    g.poly(band,5.274,'walk:#998e78',.075)
    for z in (118.809,119.476):
        g.flat(398.11,z,6.206,.066,5.289,'#ad9c85')
    rng=np.random.default_rng(20220902)
    for i in range(5):
        for j in range(45):
            x=395.089+.1348*j+.057*(i%2)+rng.uniform(-.014,.014)
            z=118.901+i*.119+rng.uniform(-.012,.012)
            g.orb(x,5.27,z,.061,.029,.05,
                 ['carved:#b7a795','carved:#7d8077','carved:#a69581','carved:#81715e'][(i*5+j*j+j//3)%4],6,3)
    # The lawn also has a clipped hedge on the lamp's far side.
    g.box(397.09,5.51,120.754,.703,.612,2.397,'hedge:#657f3c')
    for j in range(12):
        s.place('Privet',397.102+sin(2.33*j)*.107,5.452,119.871+j*.16,j*.493,.914+.065*sin(j))
    for j in range(20):
        a=j*2.39996;r=1.417+.364*cos(a*2.712)
        x=X+r*cos(a);z=Z+r*sin(a)
        if z<119.714 or (abs(x-X)<.725 and z<120.1) or z>122.24:continue
        s.place('Tuft',x,GRADE,z,a,.266+.089*sin(2*j+.573))


def build(s):
    assert s.key=='xueyuan'
    retired=_remove(s)
    g=Studio(s.static,'POD')
    g.point[1]=GRADE
    _shell(g);_flag(g);_stand(g);_garden(s)
    s.notes.append(dict(section='Shenzhou | garden exhibit on the conference roof',
          retired=retired,lawn=GRADE,rim=2.688,source='evidence/ground-pod.json'))
    return views(DATA,'groundpod')


def catalog(byid,add,ref,pose):
    b=byid['XY-POD']
    desc='新主楼平台上的神舟返回舱模型。圆肩上方有偏置的顶环和斜盖，金色舷窗下有红底五星标志。右侧两个小圆孔，下方是斜放的金色赠牌。'
    limit='模型与绿篱位置按平台和图集配准。标志样式按 2022 年照片。后侧、斑驳程度、支腿、铭牌节选与石径尺寸为估计。'
    b.update(facade=desc,roof='顶环一侧竖起窄片，另一侧斜装方盖。',top=7.92,work=desc,
             latestChange='补国旗、舷窗凹口、双孔、斜牌和卵石带。',geometryUpdated=True,
             limits=limit,review=desc+limit)
    b['aliases']=list(dict.fromkeys([*b['aliases'],'神舟飞船返回舱','返回舱模型','材料学院八五级赠']))
    for ident in ('XY-POD','JK112','XY-BELL'):
        entry=byid[ident]
        codes=[]
        for key,src in DATA['sources'].items():
            if ident!='XY-POD'and key!='terrace':continue
            code='GROUND.POD.'+key.upper()
            ref(code,src['title'],src['url'],src['note'],src['date'])
            codes.append(code)
        entry['sourceIds']=list(dict.fromkeys([*codes,*(i for i in entry['sourceIds']if not i.startswith('SITE.XY.OBS-GROUNDPOD-'))]))
