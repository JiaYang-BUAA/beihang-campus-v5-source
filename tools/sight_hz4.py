"""Hangzhou athletics. Recover the long home straight and the west stand's lower edge."""
from math import pi,cos,sin
from collections import Counter
import numpy as np
from sitekit import rect,sh,LineString,Polygon
from ground_hz import retire
from sight_hz import shots
from observed_south import NAMES,CENTRE,FRONT,PITCH,BANK,LOWER,UPPER,CROSS,BASE,BACK,LIP
from exterior_hz2 import RED

FILE='evidence/sight-hz4.json'
X,Z=-239.14284,349.15943
R=34.5
W=1.22
NORTH,SOUTH=Z-42,Z+42
START,FINISH=289.861,389.861
EDGE=X-R-W*8
CHALK='#f4eee4'
RUBBER='#b93932'
LEVEL=.075


def _old_track():
    spine=LineString([(X,NORTH),(X,SOUTH)])
    outer=spine.buffer(44.26,quad_segs=24)
    inner=spine.buffer(R,quad_segs=24)
    apron=Polygon([(-290.321,291.09),(-278.421,291.09),(-268.77,302.43),
                   (-268.77,402.8),(-278.31,414.02),(-290.321,414.02)])
    return outer.union(apron).difference(inner)


def _surface(s):
    # Retire the original diamond-section lines, including their lower half.
    # This leaves all unrelated road paint and the pitch lines untouched.
    counts=[0]
    def paint(m,t,l,h,c):
        x,y,z=l.T
        X,Y,T=h.T
        q=(x>-283.44)&(X<-194.84)&(z>262.86)&(T<435.46)&(y>.0549)&(Y<.1251)
        counts[0]+=int(q.sum())
        return q
    s.edit({11},paint,'Hangzhou stadium | former raised oval lines')
    if counts[0]!=7056:raise ValueError(('Track paint changed',counts))
    old=_old_track()
    g=s.static
    def original(g):g.poly(old,.075,RED,.157)
    removed=retire(g,original,'hz-west-stand-red-apron')
    # The only old sports kit is centred on this oval. Reuse its original
    # raised glyph outlines; rescale just their in-plane height and bring
    # all the marks down to the rubber. Retain both infield semicircles.
    kit=s.models['Athletics']
    assert np.allclose(s.places['Athletics'],[[-239.143,.075,349.159,0,1]])
    nums=[]
    old_count=0
    for color in ('#fbf8ec','#e0b338','#dba538','#7c8989','#bec9c7'):
        for t in kit.parts.pop(color):
            if color=='#fbf8ec' and abs(float(t[0,0,1])-.074)<.0001:nums.append(t)
            old_count+=len(t)
    if old_count!=868 or sum(map(len,nums))!=268:raise ValueError(('Track kit changed',old_count))
    kit.stats['Athletics']-=old_count
    kit.parts[RUBBER].extend(kit.parts.pop(RED))
    # Original V5 used two slightly different reds next to one another.
    # Keep the grass and football boundary; harmonise their rubber infill.
    def refill(g):
        for lo,hi in ((-273.643,-271.6),(-206.6,-204.643)):
            g.tile((lo,307.159,hi,391.159),.066,'#ba624e')
    removed+=retire(g,refill,'hz-athletics-sward')
    g.begin('hz-west-stadium-home-straight')
    for lo,hi in ((-273.643,-271.6),(-206.6,-204.643)):
        g.tile((lo,307.159,hi,391.159),.066,RUBBER)
    # The north end of the home straight runs past the curved lanes. The
    # start box is still in front of the floodlight. Do not move that tower.
    extension=Polygon([(-284.299,285.39),(-272.949,285.39),(-266.272,294.237),
                       (-273.698,307.359),(-284.199,307.357),(-284.302,292.153)])
    outer=LineString([(X,NORTH),(X,SOUTH)]).buffer(R+8*W+.129,quad_segs=24)
    inner=LineString([(X,NORTH),(X,SOUTH)]).buffer(R,quad_segs=24)
    surf=old.union(extension).union(outer.difference(inner)).difference(inner)
    surf=surf.simplify(.0006)
    g.poly(surf,LEVEL,RUBBER,.157)
    for line in nums:
        for z in (START-1.264,FINISH+.739):
            a=line.reshape(-1,3).copy()
            a[:,0]+=X
            a[:,1]=LEVEL+.013
            a[:,2]=z+(a[:,2]-36.27)*.927
            g.raw(a,np.arange(len(a)).reshape(-1,3),CHALK)
    return removed+counts[0]+old_count,surf


def _stripes(g):
    g.begin('hz-west-stadium-white-paint')
    y=LEVEL+.008
    for j in range(9):
        r=R+j*W
        for s in (-1,1):
            u=X+s*r
            # A muted narrow edge keeps the white stripe readable at low
            # grazing angles. Each layer occupies a different elevation.
            g.flat(u,Z,.113,84.,y-.004,'#d67c6b')
            g.flat(u,Z,.068,84.,y,CHALK)
            z,a=(NORTH,pi)if s<0 else (SOUTH,0.)
            if s<0:
                # The tangent lines and the oval meet next to the start.
                # Keep the original clear zone behind the eight numerals.
                t=np.linspace(pi,pi*2,97)
                def rim(d):return np.c_[X+d*np.cos(t),z+d*np.sin(t)]
                curve=Polygon(np.vstack([rim(r-.031),rim(r+.031)[::-1]]))
                mask=rect(EDGE-.09,START-2.122,X-R+.091,START-.418)
                g.poly(curve.difference(mask),y,CHALK)
            else:
                g.arc(X,z,r,y,.062,CHALK,a,a+pi,96)
        # North home straight runs tangent into the northern bend.
        g.flat(X-r,(START+NORTH)*.5,.066,NORTH-START,y+.003,CHALK)
    mid=X-R-W*4
    for z,w in ((START,.103),(FINISH,.127),(FINISH+1.485,.057)):
        g.flat(mid,z,W*8+.053,w,y+.006,CHALK)
    # On the real photo the distant amber checks sit on lane edges.
    # At the north and south transitions the dotted separators meet the
    # straight rows obliquely, leaving the numbered boxes unobstructed.
    for j in range(8):
        r=R+(j+.5)*W
        for z in (Z-20.327,Z-5.924,Z+9.811,Z+24.387):
            g.flat(X-r+.602,z+j*.039,.123,.246,y+.008,'#e5af33')
        for z in (NORTH+2.473,NORTH+7.133,SOUTH-9.445):
            g.flat(X-r,z,.758,.038,y+.005,'#a7b0ac')
        d=8.8+j*.08
        for k in range(2):
            offset=k*2.671+j*.466
            g.stroke(X-r-.477,NORTH-d+offset,X-r+.477,NORTH-d+offset+.422,
                     y+.004,.043,'#e5e2d9')
        # Small dashes along the straight continuation at the bend.
        for i in range(4):
            z=NORTH-.538-i*1.278
            g.flat(X-r,z,.052,.612,y+.006,'#e5e3da')
    # Curved transverse starts on the south turn. Control their endpoints
    # in arc coordinates, rather than letting the line continue onto grass.
    for base in (1.476,11.384):
        def point(t,s):
            r=R+t
            u=(base+(1.141*np.sqrt(t)+.102*t))/r
            return (X-r*cos(u+s/r),y+.007,SOUTH+r*sin(u+s/r))
        intervals=np.linspace(.004,8*W-.005,30)
        for a,b in zip(intervals,intervals[1:]):
            g.quad(point(a,-.038),point(a,.038),point(b,.038),point(b,-.038),CHALK)
    for i in range(8):
        for q in (5.531,15.71):
            r=R+i*W
            a=(q+(i+.5)*.762)/(r+W*.5)
            g.stroke(X-(r+.015)*cos(a),SOUTH+(r+.015)*sin(a),
                     X-(r+W-.015)*cos(a),SOUTH+(r+W-.015)*sin(a),y+.005,.052,'#eceadf')
    # Low linear slots along the actual inner grass edge. Nothing projects
    # outside the eight-lane run or crosses the terrace's drainage channel.
    for s in (-1,1):
        x=X+s*(R-.204)
        g.flat(x,Z,.173,83.976,.074,'#833832')
        for z in np.arange(NORTH+.62,SOUTH-.57,.957):
            g.flat(x,z,.096,.302,.078,'#57352f')


def _seats(s):
    # Preserve ALL existing seat transforms, risers, tapered ends and
    # passage widths. The photo has pale short groups in alternating rows,
    # with much lighter cyan below the transverse aisle than above it.
    existing=sorted(p for k in NAMES for p in s.places[k])
    if len(existing)!=1698:raise ValueError(('Stadium seat layout',len(existing)))
    for name in NAMES:s.places[name]=[]
    for item in existing:
        x,y,z,_,_=item
        upper=x<UPPER[0]
        front,h,w,rise=UPPER if upper else LOWER
        row=round((y-h)/rise)-1
        group=round((z-CENTRE)/PITCH)
        index=round((z-CENTRE-group*PITCH)/.506)+13
        assert 0<=row<(7 if upper else 4) and 0<=index<27
        if upper:
            pale=(index+(row%2)*4+(group%2))%9 in (1,2)
            color=2 if pale else 0
        else:
            pale=(index+(row%2)*3+(group%2))%6 in (1,2)
            color=2 if pale else 1
        s.places[NAMES[color]].append(item)
    for name in NAMES:s.counts[name]=len(s.places[name])
    assert sorted(p for k in NAMES for p in s.places[k])==existing
    for name,col in zip(NAMES,('#237baf','#22b5db','#efeee6')):
        g=s.models[name]
        shade=[k for k in g.parts if k!='#647177']
        assert len(shade)==1
        g.parts[col]=g.parts.pop(shade[0])
    return [len(s.places[k])for k in NAMES]


def _room(g):
    g.begin('hz-stand-windows-and-screen')
    # Two windows, a low pale parapet and glass screen in the central gap
    # above the lower bank. The pane height follows the retained parapet.
    for j,z in enumerate((353.44,360.56)):
        for u in (-1.086,0.,1.086):
            g.box(-303.586,6.986,z+u,.067,1.162,.047,'#6f7777')
        g.box(-303.57,7.576,z,.086,.073,2.235,'#8f9490')
        g.box(-303.581,6.462,z,.055,.064,2.089,'#39464c')
        for k in (-1,1):
            g.quad((-303.61,6.714,z+k*.036),(-303.61,7.5,z+k*.036),
                   (-303.61,7.5,z+k*1.061),(-303.61,6.714,z+k*1.061),'#394751')
    # Keep those joints clear of both windows.
    for z in np.linspace(350.123,363.877,13):
        if min(abs(z-u)for u in (353.44,360.56))>1.171:
            g.box(-303.692,6.794,z,.027,2.894,.022,'#b4b3ab')
    for y in (5.487,6.261,7.832):
        g.box(-303.683,y,CENTRE,.037,.023,13.832,'#b0b2a9')
    front=-301.522
    for z in np.linspace(349.976,364.024,9):
        g.box(front,4.817,z,.048,1.123,.046,'#716d65')
    for j in range(8):
        a=349.976+(j+.014)*1.756
        b=a+1.706
        g.quad((front,4.321,a),(front,4.321,b),(front,5.361,b),(front,5.361,a),'caseglass:#c2b9ad')
    for y in (4.331,5.37):
        g.box(front,y,CENTRE,.077,.044,14.125,'#938575')
    for side in (-1,1):
        z=CENTRE+side*7.035
        g.box(-302.59,5.359,z,2.168,.056,.047,'#948577')
        g.box(-303.681,4.865,z,.076,.997,.059,'#817c72')
        g.quad((-303.659,4.365,z),(-301.548,4.365,z),
               (-301.548,5.343,z),(-303.659,5.343,z),'caseglass:#b2a599')
    # Distinct low aisle feet with a concrete nosing sit in front of
    # the eight gangways. All are lower than the first bank.
    for k in range(-4,4):
        z=CENTRE+(k+.5)*PITCH
        g.box(-290.08,.122,z,.763,.124,1.601,'#cccac2')
        g.box(-289.722,.177,z,.071,.042,1.61,'#dcdcd6')
        g.box(-291.493,.224,z,2.463,.107,1.618,'#d4d1c6')
        g.flat(-290.389,z,.072,1.49,.281,'#a6a7a3')
    for k in range(-3,4):
        z=CENTRE+k*PITCH
        # Thin grey transverse seams, visible on the front retaining face.
        for u in np.linspace(-5.88,5.88,8):
            g.flat(-291.782,z+u,1.923,.023,BASE+.007,'#a3aaa6')
        for u in (-5.36,-2.67,2.67,5.36):
            g.box(FRONT+.015,.316,z+u,.037,.093,.239,'#787a70')


def _banks(s):
    g=s.static
    g.begin('hz-stand-sloping-planting')
    half=3.5*PITCH+(PITCH-BANK)/2
    # The two sloping beds are ruled surfaces meeting the existing pale
    # cheek at the aisle. Interpolate the original triangle split to avoid
    # a gap even in the steep back corners.
    for side in (-1,1):
        z=CENTRE+side*half
        for a,b,y,Y in ((FRONT,FRONT-4*LOWER[2],BASE,CROSS),
                        (FRONT-4*LOWER[2],UPPER[0],CROSS,CROSS),
                        (UPPER[0],BACK,CROSS,LIP)):
            def vertex(u,v):
                h=y+.024+(Y-y)*u+(.155-y-.024)*v-(Y-y)*min(u,v)
                return (a+(b-a)*u,h+.036,z+side*(.117+6.063*v))
            for p,q,color in ((.021,.103,'#789639'),(.103,.61,'#617a37'),(.61,.777,'#644731'),(.777,.987,'#81943d')):
                g.quad(vertex(0,p),vertex(p,p),vertex(q,q),vertex(0,q),color)
                g.quad(vertex(p,p),vertex(1,p),vertex(1,q),vertex(q,q),color)
            # Short groups of leaves break the old flat turf band. Use the
            # same analytic slope as the paving instead of a constant y.
            for v in (.162,.337,.51,.841):
                for i in range(round(abs(a-b)/.73)):
                    u=(i+.5)/round(abs(a-b)/.73)
                    x,h,t=vertex(u,v+.018*sin(11.*i))
                    s.place('Tuft',x,h-.026,t,u*7.135,.953+.264*sin(i+v))
            for i in range(round(abs(a-b)/.867)):
                u=(i+.5)/round(abs(a-b)/.867)
                x,h,t=vertex(u,.261+.065*cos(5.*i))
                s.place('Privet',x,h-.036,t,u*6.252,.883+.197*cos(13.*i))
        # The low front rim of each sloped garden closes back to the
        # original pale foot. No new shrubs on the tread or aisle.
        g.box(FRONT+.034,.143,z+side*3.089,.147,.493,6.165,'#d5d4c9')


def build(s):
    if s.key!='hangzhou':return []
    removed,shape=_surface(s)
    _stripes(s.static)
    colors=_seats(s)
    _room(s.static)
    _banks(s)
    s.notes.append(dict(section='Hangzhou | home straight and stand',evidence=FILE,
        retired=removed,rubberArea=round(shape.area,2),seatsByFinish=colors,
        note='恢复看台侧直道的北端延伸段，补起点道次、弯道短线和弧线，校核看台上下排座色及中央栏板。'))
    return shots(FILE,[
        ('HZ-TRACK','start',[-277.661,.13,296.061],[-265.963,15.928,312.94],49,1.61),
        ('HZ-TRACK','finish',[-277.954,.128,394.2],[-262.398,13.341,382.419],46,1.59),
        ('HZ-TRACK','lanes',[-278.465,.811,327.016],[-278.188,3.207,284.202],43,1.59),
        ('HZ-STAND','home',[-296.032,2.017,357.0],[-202.889,22.684,357.0],61,1.71),
        ('HZ-STAND','rows',[-299.441,3.26,349.977],[-281.423,5.435,355.625],46,1.66),
        ('HZ-STAND','box',[-301.973,4.748,356.816],[-288.358,5.868,362.133],42,1.68),
        ('HZ-STAND','side',[-295.681,1.857,405.192],[-275.79,5.31,421.179],47,1.63)])


def catalog(byid,add,ref,pose):
    for key,change,names,limits in (
        ('HZ-TRACK','恢复看台前直道向北伸出的起点区，两端都有道次，弯道边有斜线和白色弧线。',['田径场直道','运动场起点','运动场终点','跑道道次'],'标线位置、宽度和弧度按全景估计，不可作为比赛场地尺寸依据。'),
        ('HZ-STAND','将下层座椅改成亮青色和成组白座，补中央双窗前的玻璃护栏、看台前沿踏步与两端斜花坛。',['看台双窗','西看台座位','看台侧花坛'],'保留原有排数和模型座位位置，配色节奏按照片估计，未核验每个座位。')):
        b=byid[key]
        b.update(geometryUpdated=True,latestChange=change,work=b.get('work','')+change,
                 limits=b.get('limits','')+limits)
        b['aliases']=list(dict.fromkeys([*names,*b.get('aliases',[])]))
