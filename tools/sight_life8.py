"""G103, the south front. Replace only the former south finish and porch.

The official south-east view fixes the door under arch two counting from
the low wing. A closed pair of timber leaves follows the 2022 front view.
The three original views, roof terrace, fountain and west doors stay in place.
"""
from math import pi,sin,cos,hypot
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from sitekit import ROOT, read, parts, tri
from refine_xy import Face
from walk_life import views
from sight_life import refs

FILE='evidence/sight-life8.json'
DATA=read(ROOT/FILE)
WALL=-508.
X0=321.528
STEP=5.784
DOOR=X0+1.5*STEP
BASE=.178
LAND=.505
EDGE='#b8ab98'
CREAM='#ede2cf'
LIME='#f3ebdc'
DARK='#997e68'
PALE='#d1c3ae'
WOOD='#6f3933'
WOOD2='#86483b'
RED='#ac5142'
STRIP='#a3483c'
TRIM='#c5ae91'
GLASS=('pane:#385560','pane:#3e5b6d','pane:#345768','pane:#4c6374')
MARK='#c3903c'
WHITE='#ccd6d7'
METAL='#909b99'


def _remove(t):
    a,b=t.min(1),t.max(1)
    main=((a[:,0]>319.071)&(b[:,0]<350.941)&(b[:,0]>319.194)&
          (a[:,2]>-508.198)&(b[:,2]<-502.663)&(a[:,1]>.021)&(b[:,1]<19.49))
    low=((a[:,0]>305.977)&(b[:,0]<319.484)&(a[:,2]>-509.171)&
         (b[:,2]<-508.068)&(a[:,1]>.012)&(b[:,1]<7.966))
    return main|low


def _retire(g):
    # observed_north already transferred the original colour batches into
    # Site. Do not delete an entire material or edit the now-empty V4 rows.
    removed=0
    for color,rows in list(g.parts.items()):
        keep=[]
        for t in rows:
            if len(t)==0:
                keep.append(t)
                continue
            if len(t)<=12:
                x,y,z=t[0,0]
                if x<305.97 or x>350.942 or z<-509.172 or z>-502.662 or y>19.49:
                    keep.append(t)
                    continue
            out=_remove(t)
            removed+=int(out.sum())
            if not out.all():keep.append(t[~out] if out.any() else t)
        if keep:g.parts[color]=keep
        else:del g.parts[color]
    assert removed==8798,removed
    g.stats['North | Alumni House, step down to terrace']-=removed
    return removed


def _plate(f,p,d,col,depth=0.,side='#bfb29f'):
    for q in parts(p):
        v,ix=tri(q)
        f.g.raw([f.p(u,y,d) for u,y in v],ix,col)
        if depth:
            for ring in [q.exterior,*q.interiors]:
                a=list(ring.coords)
                for x,z in zip(a,a[1:]):
                    f.g.quad(f.p(*x,d),f.p(*z,d),f.p(*z,d-depth),f.p(*x,d-depth),side)


def _lined(f,x,y,d,w,h,c,margin=.047):
    for s in (-1,1):
        f.pane(x+s*(w-margin)/2,y,d,margin,h,c)
        f.pane(x,y+s*(h-margin)/2,d,w-2*margin,margin,c)


def _chevrons(f,x,y,d,w=.484):
    # Three chevrons and the separate diamond directly below.
    for k in range(4):
        m=y+.256*k
        for side in (-1,1):
            f.beam((x,m,d),(x+side*w/2,m-.192,d),.077,.084,LIME)
            if not k:f.beam((x+side*w/2,m-.192,d),(x,m-.372,d),.077,.084,LIME)


def _lantern(f,u,y,d):
    f.box(u,y,d,.285,1.057,.144,'#4e4d44')
    f.box(u,y,d+.073,.236,.956,.079,'#f4e8cd')
    for side in (-1,1):
        f.pane(u+side*.122,y,d+.12,.016,.996,'#544f47')
        f.pane(u,y+side*.449,d+.125,.245,.02,'#62584c')
        for off in (-.068,.004,.074):
            f.pane(u+off,y+side*.479,d+.129,.021,.055,'#6c6254')


def _shaft(f,x,top,front,w,base=.177,head=True):
    # The shafts have fluted edges, not a single dark trim down the middle.
    f.box(x,(top+base)/2,front-.281,w,top-base,.585,CREAM)
    for side in (-1,1):
        f.box(x+side*w*.462,(top+1.23)/2,front+.011,w*.082,top-1.23,.102,'#e6d9c4')
    for y in np.arange(2.258,top-.462,1.214):
        f.pane(x,y,front+.025,w*.846,.017,'#bbaf9c')
    f.box(x,(base+1.549)/2,front-.232,w+.119,1.559-base,.692,PALE)
    f.box(x,1.508,front-.201,w+.241,.157,.817,CREAM)
    f.box(x,1.641,front-.203,w+.144,.139,.724,LIME)
    f.box(x,1.738,front-.202,w+.095,.089,.688,'#e2d4c0')
    if head:
        f.box(x,top-.103,front-.147,w+.197,.206,.707,PALE)
        f.box(x,top+.053,front-.103,w+.367,.144,.842,CREAM)
        f.box(x,top+.179,front-.058,w+.523,.108,1.015,LIME)
        _chevrons(f,x,top-1.121,front+.049,min(w*.51,.491))
    _lantern(f,x,3.451,front+.087)


def _tile_strip(f,x,a,b,d,w,deep=.13):
    f.box(x,(a+b)/2,d-deep/2,w,b-a,deep,STRIP)
    for i,v in enumerate(np.arange(a+.122,b-.026,.132)):
        f.pane(x,v,d+.007,w,.012,'#bd7868' if i%4 else '#cf8a71')
    for u in np.linspace(-w/2,w/2,5)[1:-1]:
        f.pane(x+u,(a+b)/2,d+.01,.012,b-a,'#c6816b')


def _screen(f,x,d):
    # The three actual narrow, blue-white fret panels each have a hollow
    # central diamond, split stem and opposed lower fork.
    y=5.923
    for i in (-1,0,1):
        u=x+i*.794
        f.pane(u,y,d+.027,.659,1.861,'#273e48')
        f.pane(u,y,d+.039,.561,1.779,'pane:#334856')
        _lined(f,u,y,d+.081,.647,1.858,WHITE,.059)
        for sign in (-1,1):
            a=(u,y+sign*.298,d+.087)
            b=(u,y+sign*.624,d+.087)
            f.box(u,y+sign*.609,d+.074,.073,.629,.054,WHITE)
            for k in (-1,1):
                f.beam(a,(u+k*.269,y,d+.087),.063,.064,WHITE)
                f.beam(b,(u+k*.275,y+sign*.365,d+.087),.059,.064,WHITE)


def _lower(f,x,d,w,idx):
    body=w
    f.box(x,3.791,d-.196,body,7.267,.485,CREAM)
    light=min(body-.34,2.591)
    f.pane(x,2.019,d+.051,light,3.437,WOOD)
    for i,(a,b) in enumerate(((-.5,-.255),(-.255,.255),(.255,.5))):
        u=x+light*(a+b)*.5
        l=light*(b-a)-.062
        f.pane(u,2.446,d+.068,l,2.393,GLASS[(i+idx)%4])
        f.pane(u,.799,d+.067,l,.841,WOOD2)
        if i!=1:
            f.pane(u,3.084,d+.094,l,.067,WOOD2)
            f.pane(u,2.339,d+.076,l-.068,1.321,GLASS[(idx+1)%4])
    f.pane(x,1.235,d+.113,light,.078,'#965644')
    f.box(x,3.761,d+.024,light+.192,.162,.281,PALE)
    f.pane(x,4.33,d+.054,light+.203,1.024,'#e7ddce')
    _lined(f,x,4.332,d+.08,light-.038,.884,'#bdae9d',.035)
    for side in (-1,1):
        for k in (-1,1):
            u=x+side*(light/2-.103)
            f.pane(u,4.326+k*.38,d+.101,.144,.147,LIME)
            f.pane(u,4.326+k*.38,d+.111,.074,.078,EDGE)
            f.pane(u,4.326+k*.38,d+.118,.046,.048,LIME)
    f.box(x,4.913,d+.053,light+.312,.106,.198,CREAM)
    _screen(f,x,d+.054)
    f.box(x,6.925,d+.037,light+.203,.118,.278,'#e3d6bf')
    for s in (-1,1):
        u=x+s*(light/2+.134)
        f.box(u,3.823,d+.013,.149,6.38,.171,LIME)


def _fan(f,u,y,d):
    # The open light is hinged along the top and stops well above the sill.
    a=u-.359
    b=u+.359
    lo=y-.192
    hi=y+.643
    f.g.quad(f.p(a,lo,d+.368),f.p(b,lo,d+.368),
             f.p(b,hi,d),f.p(a,hi,d),'pane:#638193')
    for h,v in ((lo,d+.372),(hi,d+.012)):
        f.box(u,h,v,.762,.056,.043,WOOD2)
    for x in (a,b):f.beam((x,hi,d),(x,lo,d+.372),.048,.051,WOOD)


def _upper(f,x,j):
    _tile_strip(f,x,7.819,15.972,.654,1.028,.495)
    for m,row in enumerate((8.871,11.636,14.366)):
        for side in (-1,1):
            u=x+side*1.351
            f.pane(u,row,.212,1.744,1.855,WOOD)
            for k in (-1,1):
                f.pane(u+k*.406,row,.247,.767,1.689,GLASS[(j+k+side+2*m)%4])
            f.pane(u,row-.137,.267,1.667,.066,WOOD2)
            f.pane(u,row,.286,.068,1.713,WOOD)
            if m==0 and (j,side) in ((2,1),(3,-1),(4,-1)):
                _fan(f,u-.406*side,row,.306)
            f.box(u,row-.923,.303,1.763,.092,.384,PALE)
            f.box(u,row-.84,.324,1.769,.081,.452,LIME)
            if m:
                f.box(u,row-1.347,.309,1.632,.739,.151,CREAM)
                _lined(f,u,row-1.345,.402,1.417,.581,EDGE,.038)
                for k in (-1,1):
                    f.box(u+k*.493,row-1.016,.403,.167,.13,.149,'#d4c5ad')
            # The uppermost lights sit back under a dark head reveal.
            if m==2:
                f.box(u,15.506,.362,1.743,.236,.485,'#c6b49d')
                f.blade(u,15.369,.16,.676,1.747,'#746457')
                f.pane(u,15.363,.687,1.741,.068,WOOD)


def _ring(f,u,y,rx,ry,d,w,thick,col,full=False):
    # Raised stone ribs extruded normal to the facade, not flat lines.
    n=32 if full else 24
    arc=np.linspace(0,2*pi if full else pi,n+1)
    def p(a,r,z):return f.p(u+(rx-r)*cos(a),y+(ry-r)*sin(a),z)
    for a,b in zip(arc,arc[1:]):
        f.g.quad(p(a,0,d),p(b,0,d),p(b,w,d),p(a,w,d),col)
        if thick:
            for r in (0,w):f.g.quad(p(a,r,d),p(a,r,d-thick),p(b,r,d-thick),p(b,r,d),'#cebea8')


def _arch(f,u):
    y=16.291
    # The inner half-disc leaves a glazed lunette crossed by radial bars.
    poly=Polygon([(u+2.411*cos(a),y+2.137*sin(a)) for a in np.linspace(0,pi,29)])
    _plate(f,poly,.222,'pane:#3b5e72')
    for a in np.linspace(0,pi,7)[1:-1]:
        f.beam((u+.93*cos(a),y+.842*sin(a),.27),(u+2.376*cos(a),y+2.086*sin(a),.27),.076,.073,WOOD)
    for rx,ry,d,w,h,col in (
        (2.435,2.153,.326,.127,.091,WOOD),(2.571,2.283,.539,.147,.272,CREAM),
        (2.668,2.384,.604,.077,.096,LIME),(2.731,2.471,.517,.054,.218,PALE)):
        _ring(f,u,y,rx,ry,d,w,h,col)
    f.box(u,16.112,.367,STEP-.944,.262,.684,'#d9cab6')
    f.box(u,16.243,.512,STEP-.927,.123,.772,CREAM)
    base=Polygon([(u+.955*cos(a),y+.913*sin(a)) for a in np.linspace(0,pi,21)])
    _plate(f,base,.744,CREAM,.531)
    _ring(f,u,y,.992,.962,.811,.144,.108,LIME)
    for b,c,r,color in ((.724,.922,.537,'#d5cab5'),(.921,.967,.393,'#e7dbc5')):
        f.bar((u,y+.255,b),(u,y+.255,c),r,color,24)
    _ring(f,u,y+.255,.559,.559,.986,.103,.101,LIME,True)
    _ring(f,u,y+.255,.433,.433,.977,.045,.039,'#c9b79f',True)
    key=Polygon([(u-.271,18.411),(u+.271,18.411),(u+.468,19.127),(u-.468,19.127)])
    _plate(f,key,.771,'#e5d5ba',.548)
    _plate(f,key.buffer(-.085),.81,LIME,.052)


def _fascia(f,a,b,y,d):
    w=b-a
    u=(a+b)/2
    for yy,dd,h,t,col in ((y-.192,d-.301,.26,.745,'#eee3d2'),
                           (y+.007,d-.182,.09,.827,'#cbbda5'),
                           (y+.117,d-.141,.133,.92,'#ebdccc')):
        f.box(u,yy,dd,w,h,t,col)
    # Round front to the moulding. Side faces are closed on the exposed ends.
    f.bar((a,y+.285,d+.092),(b,y+.285,d+.092),.212,'#eee3d0',14)

def _panel(f,c):
    # Chamfered corners on the recessed frieze have a small concave radius.
    rect=box(c-1.907,5.431,c+1.907,7.392)
    notches=unary_union([Point(x,y).buffer(.173,quad_segs=4)
                         for x in (c-1.907,c+1.907) for y in (5.431,7.392)])
    p=rect.difference(notches)
    _plate(f,p,2.622,'#efe9de',.117)
    _plate(f,p.difference(p.buffer(-.071,join_style=2)),2.668,'#f7f2e9',.054)
    # The four tall seal-style forms 校友之家 are drawn from the frontage
    # photograph. Coordinates describe strokes only. No image is embedded.
    paths=[
        [(81,76),(81,106),(85,117),(96,121),(112,116),(125,104),(126,73)],
        [(106,66),(103,131),(103,266)],
        [(74,248),(75,194),(80,172),(92,156),(103,145),(122,155),(128,174),(128,248)],
        [(147,107),(159,97),(181,87),(187,74),(188,59)],
        [(183,77),(194,88),(224,107)],
        [(185,87),(181,109),(165,119),(156,129),(157,144),(171,156),(189,150),(204,138),(203,121),(190,112),(181,109)],
        [(145,267),(150,217),(157,190),(171,169),(188,152)],
        [(175,154),(194,175),(202,192),(206,225),(206,268)],
        [(367,61),(388,54),(428,54),(456,62),(466,73),(467,92),(457,105),(437,112),(367,118)],
        [(366,93),(385,86),(427,86),(452,95),(471,114),(479,131)],
        [(365,148),(395,138),(437,139),(459,151),(465,165),(459,180),(436,191),(389,198),(359,199)],
        [(352,177),(372,170),(414,165),(441,169),(456,181),(466,199),(471,225),(472,276)],
        [(642,73),(638,99),(638,148),(642,187),(653,208),(670,217),(681,217)],
        [(684,57),(683,215),(678,223),(681,245)],
        [(726,75),(725,162),(721,183),(709,193),(684,200)],
        [(627,254),(687,250),(748,250)],
        [(893,264),(898,206),(895,130),(896,106),(901,94),(912,84),(940,79),(951,68),(953,56)],
        [(952,67),(965,76),(997,79),(1010,87),(1017,111),(1019,190),(1024,232),(1031,264)],
        [(925,111),(955,107),(994,108)],[(957,108),(961,122),(955,133),(945,141),(920,151)],
        [(956,133),(962,153),(966,184),(965,221),(960,254),(953,272)],
        [(916,206),(926,183),(939,169),(959,155)],
        [(925,253),(935,223),(951,197),(967,184),(991,165)],
        [(995,181),(996,224),(992,251),(985,273)]
    ]
    def point(a):return (c+(a[0]-552)*.00304,6.397+(166-a[1])*.004085)
    ink=unary_union([LineString([point(a) for a in path]).buffer(
        .0208,quad_segs=2,join_style=1,cap_style=1) for path in paths]).simplify(.00245)
    _plate(f,ink,2.681,'#d79b28',.062,'#926220')


def _portal(f):
    c=DOOR
    f.box(c,6.537,1.304,5.662,3.018,2.324,'#e9dcc9')
    f.box(c,6.425,2.431,4.158,2.431,.217,'#ded7c9')
    f.box(c,5.089,1.397,4.069,.231,2.238,CREAM)
    for sign in (-1,1):
        x=c+2.459*sign
        f.box(x,4.377,1.198,1.031,7.788,1.993,'#deceba')
        _shaft(f,x,8.114,2.584,1.027,LAND,head=False)
        _chevrons(f,x,7.134,2.647,.512)
        for d0 in (.538,1.292,2.042):
            f.fin(x+sign*.519,.571,7.973,d0,d0+.017,'#bbad9a')
        side=Face(f.g,x+sign*.516,WALL+1.121,sign,0.)
        _lined(side,-.045,6.548,.013,1.629,2.393,'#c1b29e',.047)
        _lantern(side,.0,3.463,.056)
    f.box(c,8.062,1.562,6.173,.271,2.807,'#e6d7c2')
    _fascia(f,c-3.169,c+3.169,8.424,2.684)
    f.box(c,8.508,1.404,6.306,.434,2.738,'#e1d5c0')
    f.box(c,8.799,1.515,6.385,.067,2.707,'#f0e4d4')
    _panel(f,c)
    # A closed exterior glazing plane. The panorama shows open leaves,
    # while the 2022 photo records the lower diagonals and the handles.
    f.box(c,2.812,1.053,3.994,4.734,1.816,'#53413c')
    f.pane(c,2.733,1.976,3.927,4.427,'pane:#324851')
    for x in (-1.823,-1.046,1.046,1.823):
        f.box(c+x,2.763,2.006,.081,4.521,.097,WOOD)
    f.box(c,3.947,2.059,3.811,.12,.152,WOOD)
    f.pane(c,4.469,2.071,1.941,.853,'pane:#578097')
    for s in (-1,1):
        f.pane(c+s*1.394,4.477,2.043,.592,.818,'pane:#617781')
        x=c+s*.507
        f.box(x,2.182,2.069,.994,3.363,.177,'#743b34')
        f.pane(x,2.207,2.169,.789,3.016,'pane:#2e454e')
        _lined(f,x,2.219,2.184,.857,3.123,'#a3634e',.026)
        for a,b in ((.954,1.724),(3.541,2.811)):
            f.beam((x-s*.391,a,2.201),(x+s*.406,b,2.201),.089,.128,'#883f37')
            f.beam((x-s*.39,a+.025,2.251),(x+s*.349,b+.011,2.251),.016,.024,'#a7604c')
        f.pane(c+s*.078,2.164,2.19,.046,3.156,'#9c5847')
        for y in (1.128,3.179):
            f.bar((c+s*.112,y,2.153),(c+s*.112,y,2.286),.019,'#76533a')
        f.bar((c+s*.112,1.065,2.281),(c+s*.112,3.234,2.281),.028,'#9a7e53',8)
        # Freestanding round columns on raised square plinths, tied into
        # the portal soffit rather than terminating above the pavement.
        x=c+1.622*s
        f.box(x,.921,2.286,.54,.853,.569,'#e3d2bc')
        for y,h,r in ((1.341,.071,.305),(1.403,.076,.275),(1.473,.083,.223),
                      (3.182,3.409,.196),(4.886,.169,.207),(4.964,.096,.251)):
            f.bar((x,y-h/2,2.268),(x,y+h/2,2.268),r,LIME,16)
        for y in (2.212,3.867):
            f.bar((x,y,2.268),(x,y+.012,2.268),.199,'#cdbda9',16)


def _approach(s,f):
    g=s.static
    c=DOOR
    # Existing local carriageway begins at z=-501.573. Retain the raised
    # longitudinal kerb, and bring the framed terracotta strips to its edge.
    paving=box(305.828,-508.398,351.707,-502.975)
    g.poly(paving,BASE,'tile:#d6c6af',.33)
    f.box(.5*(351.707+305.828),.124,4.974,45.882,.143,.099,'#c7b9a6')
    for a,b in ((306.03,c-4.382),(c+4.382,351.652)):
        n=round((b-a)/4.399)
        span=(b-a)/n
        for j in range(n):
            x=a+(j+.5)*span
            f.blade(x,.189,2.909,4.794,span-.182,'#af826b')
            for u in np.arange(a+j*span+.344,a+(j+1)*span-.133,.264):
                f.blade(u,.194,2.914,4.789,.012,'#936652')
    for u in np.arange(306.29,351.,1.061):
        f.blade(u,.185,.147,2.814,.013,'#b7ac9e')
    for z in (.728,1.876,2.804):
        f.blade(328.638,.184,z,z+.013,45.738,'#c7bda8')
    # A short flight and a parallel slope on its east side.
    x0=c+3.54
    x1=c+7.513
    g.poly(box(c-3.634,WALL+.019,x0,WALL+3.236),LAND,'#d8c8b7',.371)
    for k in range(2):
        y=LAND-(k+1)*.109
        d=3.236+k*.386
        g.poly(box(c-3.699-.11*k,WALL+d,c+3.699+.11*k,WALL+d+.386),y,'#ccbcaa',y-.146)
        f.blade(c,y+.005,d+.325,d+.38,7.308+.223*k,'#e7dac3')
    f.blade(c,LAND+.005,3.167,3.218,7.102,'#eee2ce')
    z0,z1=WALL+1.162,WALL+2.715
    def y(x):return LAND+(BASE+.01-LAND)*(x-x0)/(x1-x0)
    g.quad((x0,LAND,z0),(x0,LAND,z1),(x1,y(x1),z1),(x1,y(x1),z0),'#c4b7a6')
    for z in (z0,z1):
        g.quad((x0,.142,z),(x1,.142,z),(x1,y(x1),z),(x0,LAND,z),PALE)
        for x in np.linspace(x0,x1,5):
            g.post(x,z,y(x)-.024,y(x)+.876,.028,METAL)
            g.post(x,z,y(x)-.026,y(x)+.033,.051,TRIM)
        for up in (.627,.866):
            g.pipe((x0,LAND+up,z),(x1,y(x1)+up,z),.028,METAL,8)
            g.pipe((x0-.166,LAND+up,z),(x0,LAND+up,z),.026,METAL,8)
            g.pipe((x1,y(x1)+up,z),(x1+.183,y(x1)+up,z),.026,METAL,8)
        for x,a in ((x0-.166,LAND),(x1+.183,y(x1))):
            g.post(x,z,a+.628,a+.864,.027,METAL)
    # The low planted edge is visible in the official south-east photograph.
    for a,b in ((344.879,351.149),(306.317,308.051)):
        g.poly(box(a,-506.976,b,-505.317),.261,'#bcab96',.133)
        g.poly(box(a+.071,-506.904,b-.071,-505.382),.57,'#70833b',.325)
        for k,u in enumerate(np.linspace(a+.138,b-.128,round((b-a)/.39))):
            g.orb(u,.568+.034*sin(k*4),-506.139,.384,.229,.699,
                  ('#658339','#779341','#89994a')[k%3],7,4)
    for x,z,r in ((328.252,-502.647,.312),(325.691,-502.698,.294),
                  (330.628,-501.268,.309),(332.025,-501.192,.304)):
        y0=.155 if z<-501.58 else .112
        g.disk(x,z,r,y0+.01,'#676361',18)
        g.arc(x,z,r*.843,y0+.015,.021,'#7f7b71',n=18)
        g.disk(x,z,r*.219,y0+.014,'#827970',12)
    s.protect(paving,'Third Institute | south portico apron',.066)

def _front(s):
    g=s.static
    f=Face(g,0,WALL,0,1)
    # Preserve the old continuous rear skin and roof. The first shaft is
    # set in from the junction with the terrace by a short plain return.
    f.box(335.07,.171,.081,31.86,.401,.32,PALE)
    f.pane(320.283,9.874,.173,2.235,19.092,CREAM)
    for y in np.arange(1.844,19.098,1.212):
        f.pane(320.283,y,.181,2.194,.017,'#baa888')
    for x in (319.381,320.814,321.231):
        f.pane(x,10.113,.185,.018,18.356,PALE)
    for j in range(6):
        x=X0+j*STEP
        f.box(x,8.137,.265,.922,15.813,.447,PALE)
        _shaft(f,x,16.114,.985,1.064)
        if j==5:
            # Continue the corner stone return onto the east wall, keeping
            # the older single arch on that wall intact.
            east=Face(g,351.,WALL,1,0)
            east.box(.151,8.116,.016,1.343,15.816,.185,CREAM)
            east.pane(.123,1.093,.121,1.454,1.469,PALE)
            for y in np.arange(2.258,15.9,1.214):east.pane(.151,y,.114,1.31,.017,EDGE)
            _chevrons(east,.143,14.93,.143,.489)
            for y in (2.56,5.74,8.912,12.032,15.133):
                u=12.12
                east.pane(u,y,1.349,2.063,.738,'#e3d8c4')
                _lined(east,u,y,1.364,1.949,.6,EDGE,.038)
            continue
        x+=STEP*.5
        f.pane(x,3.941,.172,STEP-.628,7.143,'#d9cbb6')
        if j!=1:
            for side in (-1,1):
                _tile_strip(f,x+side*1.981,1.168,7.187,.267,.707,.099)
            f.box(x,7.159,.244,4.594,.165,.087,STRIP)
            _lower(f,x,.372,3.291,j)
        _upper(f,x,j)
        _arch(f,x)
        _fascia(f,x-2.432,x+2.432,7.585,.471)
    for u in (319.689,320.094):
        f.box(u,.722,.206,.279,.206,.065,'#ae3a30')
        f.pane(u,.722,.245,.109,.097,'#e6d6c3')
    _lantern(f,320.147,3.205,.224)
    # The low southern return under the glass-roof terrace uses the same
    # three narrow lights, adapted to the reduced bay width.
    low=Face(g,0,-508.413,0,1)
    low.box(312.578,.253,.104,13.131,.457,.274,PALE)
    low.pane(312.665,3.912,.051,13.186,7.251,CREAM)
    for x in (306.529,310.529,314.529,318.529):
        _shaft(low,x,7.127,.522,.727)
    for j,x in enumerate((308.529,312.529,316.529)):
        for side in (-1,1):_tile_strip(low,x+side*1.501,.388,7.111,.156,.251,.094)
        _lower(low,x,.239,2.763,j)
    _fascia(low,306.019,319.258,7.519,.317)
    g.begin('Third Institute | gold seal-script plaque and framed door')
    _portal(f)
    g.begin('Third Institute | south paving, side ramp and hedge')
    _approach(s,f)


def build(s):
    assert s.key=='xueyuan'
    n=_retire(s.static)
    s.static.begin('Third Institute | five lunettes and triple fret windows')
    _front(s)
    s.notes.append(dict(section='Third Institute | south loggia',source=FILE,
                        retired=n,porchCentre=DOOR,archPitch=STEP))
    return views(DATA,'sightlife8')


def catalog(byid,add,ref,pose):
    b=byid['G103']
    refs(b,ref,'SIGHTLIFE8',DATA)
    b.update(facade='南墙五组拱券从西向东排列，第二个拱下是有四个篆形金字的门廊。侧窗上方各有三片白色花格，红色竖带隔开成对高窗。东端是单券。西侧门廊朝向友园的叠水喷泉。',
             work='依据正面照片和校方全景，把金字门廊移到西起第二跨，细化五组券窗、菱形花格、门侧圆柱和路边台阶。',
             latestChange='重排面向南侧车道的窗组和门廊，保留西侧门廊、友园喷泉和屋面庭院。',geometryUpdated=True)
    b['limits']+=DATA['limits']
