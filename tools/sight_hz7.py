"""Hangzhou south square. White circular seat, lawn terraces and central wedge."""
from math import pi,cos,sin
from collections import Counter
import numpy as np
from sitekit import Point,LineString,Polygon,rect,sh,parts
from sight_hz import shots,_curve,_clean
from sight_hz6 import _slab,_cluster,closed

FILE='evidence/sight-hz7.json'
X,Z=75.8,321.8
COURSE=((95.5,275.52),(83.186,276.917),(68.07,282.986),(60.047,286.983),
        (55.821,295.931),(53.148,305.53),(51.65,317.037),(51.902,328.411),
        (58.464,341.844),(70.193,352.283),(74.477,367.834))
RINGS=(10.18,11.34,12.52)
WELLS=((63.3508,315.1674),(63.634,329.8344))
STONE='#deddd3'
PAVEMENT='#adafa8'


def _retire(s):
    # Keep the original tree and its three braces even though their feet
    # occupy the same bounding box as the old circular seat.
    keys=Counter()
    def old(m,t,lo,hi,c):
        x,y,z=lo.T
        U,Y,V=hi.T
        q=(x>62.94)&(U<83.059)&(z>311.9)&(V<331.961)&(y>.424)&(Y<1.142)
        if q.any():
            r=np.linalg.norm(t[q][:,:,[0,2]]-[X,Z],axis=2)
            q[q]=r.min(1)>5.46
        groups={'seat':q,'curve':(x>45.)&(U<89.)&(z>271.)&(V<359.)&(abs(y-.422)<.0001)&(abs(Y-.422)<.0001),
                'side':(x>83.06)&(U<86.94)&(z>257.99)&(V<431.1)&(y>.46)&(Y<.56),
                'wedge':(x>-13.)&(U<13.)&(z>317.8)&(V<348.1)&(y>.34)&(Y<.49)}
        hit=np.zeros(len(t),bool)
        for key,p in groups.items():
            keys[key]+=int(p.sum())
            hit|=p
        return hit
    s.edit({70},old,'South lawn | previous floating rings, east walk and central wedge')
    if keys!=dict(seat=6092,curve=190,side=12,wedge=32):raise ValueError(('South lawn',keys))
    return sum(keys.values())


def sector(ri,ro,a,b,n=44):
    angles=np.linspace(a,b,n+1)
    def arc(r):return np.c_[X+r*np.cos(angles),Z+r*np.sin(angles)]
    return Polygon(np.vstack([arc(ro),arc(ri)[::-1]]))


def _tree(g):
    g.begin('hz-south-round-tree')
    core=Point(X,Z)
    # The retained old trunk starts 24 cm above the grade outside the seat.
    # Bring the central planting soil right up to it and its brace feet.
    g.poly(core.buffer(5.56,quad_segs=22),.552,'lawn:#819e48',.285)
    g.poly(core.buffer(2.178,quad_segs=12),.583,'#876e4b',.049)
    g.arc(X,Z,2.161,.589,.067,'#776545',n=48)
    def band(r,R):
        return core.buffer(R,quad_segs=22).difference(core.buffer(r,quad_segs=22))
    # White cap around one tree. A fine shadow line separates the seat
    # from the narrower lower plinth on the grass.
    for a,b,h,d,col in ((5.549,7.148,.452,.187,'#938f7f'),(5.518,7.196,.692,.25,'#d0d0c6'),
                        (5.474,7.241,.754,.074,'#e5e4d8')):
        g.poly(band(a,b),h,col,d)
    for r in (5.591,7.129):
        g.arc(X,Z,r,.76,.051,'#c5c6bf',n=88)
    for a in np.linspace(0.,2*pi,36,endpoint=False):
        g.arc(X,Z,6.355,.765,1.744,'#b3b8b1',a-.0017,a+.0017,1)


def _steps(g):
    g.begin('hz-south-grass-tiers')
    # Three differently curved pale edges, with a grass tread behind
    # each one. Use the actual former radii as plan controls. Heights
    # are estimates, and are not assertions about access or use.
    for i,r in enumerate(RINGS):
        a=pi-(.731+i*.036)
        b=pi+(.795+i*.029)
        top=.573+.165*i
        shoulder=sector(r-.298,r+(.431 if i==2 else .894),a,b)
        g.poly(shoulder,top-.038,'lawn:#799641',top-.285)
        board=sector(r-.351,r+.17,a+.011,b-.012)
        g.poly(board,top-.042,'#a8ad9e',top-.274)
        cap=sector(r-.377,r+.192,a+.007,b-.008)
        g.poly(cap,top,STONE,.061)
        for u in np.linspace(a+.066,b-.052,11+i):
            g.arc(X,Z,r-.091,top+.006,.556,'#b8b6aa',u-.0009,u+.0009,1)
    # A graded strip outside the highest tier is broader in the middle
    # and pinches back into the narrower outer paths on both ends.
    rim=sector(12.961,18.313,pi-.92,pi+.98,64)
    wells=sh.union_all([Point(*p).buffer(.932,quad_segs=9)for p in WELLS])
    edge=sector(12.994,18.272,pi-.914,pi+.974,64)
    for x,z in WELLS:
        g.poly(Point(x,z).buffer(.987,quad_segs=9),.579,'#735d47',.294)
        g.arc(x,z,.899,.589,.105,'#b1aba0',n=36)
    def h(x,z):
        return .846-.403*np.clip((np.hypot(x-X,z-Z)-13.077)/5.186,0.,1.)
    _slab(g,rim.difference(wells),lambda x,z:h(x,z)-.014,.607,'#898a81')
    _slab(g,edge.difference(wells),h,0,'walk:#b4b1a9')
    # Elongated pale bands following the water-free court behind the seat.
    # Each is tessellated to the same rays as the adjacent curved surface.
    for j in range(6):
        r=13.407+.742*j
        area=sector(r,r+.211,pi-.901,pi+.961,64)
        _slab(g,area.difference(wells),lambda x,z:h(x,z)+.012,0,'#c7c8bd')
    for u in np.linspace(pi-.889,pi+.947,21):
        seam=sector(13.014,18.213,u-.00094,u+.00094,1)
        _slab(g,seam.difference(wells),lambda x,z:h(x,z)+.018,0,'#979a95')
    return rim,wells


def _walk(g):
    g.begin('hz-south-east-paths')
    # Join the east garden path to the outside of the tiered lawn, retaining
    # the two older stone branches, lights and the finished reading bench.
    pieces=[_curve(COURSE).buffer(.98,quad_segs=5)]
    for route in ([(95.87,303.661),(86.55,301.941),(78.828,301.968),
                   (68.695,304.639),(57.871,310.128),(53.011,314.368)],
                  [(95.62,343.851),(83.761,342.774),(76.541,341.939),
                   (68.144,338.67),(61.817,333.748),(53.75,332.163)]):
        pieces.append(_curve(route).buffer(.905,quad_segs=5))
    pieces.append(_curve([(53.876,310.03),(57.66,315.772),(57.647,325.662),
                          (54.08,333.759)]).buffer(1.064,quad_segs=5))
    # Close the short north/south branches to the actual sidewalk. Avoid
    # the existing group of trees beside the retained reading seat.
    pieces.extend([_curve([(87.37,293.531),(91.94,296.219),(95.659,298.063)]).buffer(.812,quad_segs=5),
                   _curve([(87.951,343.115),(95.86,344.838)]).buffer(.781,quad_segs=5)])
    patch=sh.union_all(pieces).buffer(.318,quad_segs=3).buffer(-.318,quad_segs=3)
    elbow=Point(55.9946,302.132)
    patch=patch.difference(elbow.buffer(.637,quad_segs=7))
    floor=_clean(patch)
    def rise(x,z):return .471-.102*np.clip((x-91.42)/3.26,0,1)
    rim=floor.buffer(.088,quad_segs=3)
    for section in (rim,floor):
        for lo,hi in ((42.,91.42),(91.42,94.68),(94.68,97.831)):
            patch=section.intersection(rect(lo,264.,hi,390.))
            if section is rim:_slab(g,patch,lambda x,z:rise(x,z)-.02,0,'#9f9b8b')
            else:_slab(g,patch,rise,0,'walk:#c1bbae')
    for q in parts(rim):
        for ring in (q.exterior,*q.interiors):
            pts=np.asarray(ring.coords)
            v=np.c_[pts[:,0],rise(pts[:,0],pts[:,1])-.02,pts[:,1]]
            for a,b in zip(v,v[1:]):g.quad(a,b,b-[0,.263,0],a-[0,.263,0],'#968e7f')
    route=_curve(COURSE)
    for u in np.arange(2.383,108.,1.593):
        if u>route.length-.25:break
        p,q=route.interpolate(u-.06),route.interpolate(u+.06)
        d=np.array([p.y-q.y,q.x-p.x]);d/=np.linalg.norm(d)
        a=np.array(route.interpolate(u).coords[0])
        if a[0]>90.34 or np.linalg.norm(a-[55.9946,302.132])<1.588:continue
        g.stroke(*(a-.956*d),*(a+.956*d),.478,.026,'#a5a093')
    # The campus road is at x=97.90. Keep the new pavement clear of it
    # and of the existing south footbridge at z=414.84.
    x=97.894
    g.poly(rect(88.839,268.974,94.872,414.802),.303,'lawn:#829d50',.385)
    g.poly(rect(94.881,260.046,x,414.813),.362,'walk:#bbbcb6',.434)
    g.tile((97.671,260.051,97.888,414.807),.376,'#d2d0c7')
    for z in np.arange(261.512,414.52,1.823):
        g.flat(96.287,z,2.73,.024,.368,'#9b9d93')
    for i,z in enumerate(np.arange(275.12,408.723,13.378)):
        if floor.distance(Point(95.864,z))<1.094:continue
        g.flat(96.731,z,1.121,1.278,.379,'#80684e')
        g.border(96.731,z,1.216,1.376,.391,.11,'#d1cec3')
    return floor


def _wedge(g):
    g.begin('hz-south-central-wedge')
    # Looking north, the two diagonal walks diverge to the right. The
    # lighter parallel strips in the wedge meet the diagonal routes.
    points=[(-12.146,333.013),(12.423,318.875),(12.423,347.127)]
    area=Polygon(points)
    edge=LineString([points[1],points[0],points[2]]).buffer(1.226,join_style=3)
    edge=edge.intersection(rect(-12.356,317.111,12.395,348.6))
    dividers=sh.union_all([rect(x-.369,318.,x+.369,348.)for x in (-4.,0.,4.,8.)]).intersection(area)
    paving=dividers.union(edge)
    g.poly(paving,.464,'walk:#d4d1c2',.178)
    garden=area.difference(paving)
    g.poly(garden,.391,'lawn:#86a451')
    for x in (-4.,0.,4.,8.):
        for z in np.arange(321.214,345.,1.224):
            if area.boundary.distance(Point(x,z))>1.346 and area.contains(Point(x,z)):
                g.flat(x,z,.709,.019,.47,'#b7b6ae')
    for k in (0,1):
        a=points[0]; b=points[k+1]
        u,v=np.subtract(b,a);L=np.hypot(u,v)
        u,v=u/L,v/L
        for d in np.arange(2.41,L-1.31,1.604):
            x,z=np.array(a)+d*np.array([u,v])
            g.stroke(x-v*1.206,z+u*1.206,x+v*1.206,z-u*1.206,.473+k*.002,.024,'#b8b8b0')
    for x,z in ((-1.817,333.117),(2.182,329.728),(6.01,335.887),(10.213,331.519)):
        g.disk(x,z,.791,.412,'#856d56',18)
    return garden



def _planting(s,floor):
    g=s.static
    g.begin('hz-south-east-grass')
    # Move the three pairs of low foliage crossing the new branches.
    # No tree is moved here. Preserve the original continuous hedge.
    for i,x,z in ((553,92.042,293.516),(556,92.092,305.397),(575,92.153,340.719)):
        a,b,c=s.inst[3][i]
        assert abs(a-90.)<.01 and b<.61 and floor.distance(Point(a,c))<.402
        matches=[(n,j)for n in (4,5,6)for j,(u,_,v) in enumerate(s.inst[n])
                 if abs(u-a)<.0004 and abs(v-c)<.0004]
        assert len(matches)==1,(i,matches)
        for n,j in [(3,i),*matches]:s.inst[n][j,[0,2]]=[x,z]
    for i,z in enumerate(np.arange(275.12,408.723,13.378)):
        if floor.distance(Point(95.864,z))<1.094:continue
        s.place('Braced sapling',96.731,.381,z,i*.366,1.071+.12*cos(i))
    # Soft planted ends either side of the paved crescent and a mixture
    # of low red and yellow-green foliage in the south aerial view.
    beds=(
       [(28.418,263.187),(51.38,264.627),(63.322,270.91),(57.111,280.935),
        (46.118,295.395),(38.442,304.866),(33.271,297.801)],
       [(69.484,287.218),(75.614,280.216),(82.438,279.931),(87.062,290.286),
        (83.26,291.797),(79.23,288.114),(70.117,289.278)],
       [(31.418,321.664),(41.076,326.892),(54.623,343.354),(61.214,355.913),
        (74.289,359.427),(81.68,362.356),(79.943,368.219),(64.241,365.687),
        (51.228,358.266),(38.028,345.409),(32.427,333.218)],
       [(78.52,354.313),(85.34,351.638),(89.617,358.718),(87.281,370.81),
        (80.125,365.611),(78.438,359.086)])
    obstacles=floor.buffer(.437).union(Point(X,Z).buffer(18.619))
    diagonal=LineString([(21.,335.),(87.,375.625)]).buffer(2.16)
    obstacles=obstacles.union(diagonal)
    for j,ctrl in enumerate(beds):
        bed=closed(ctrl).difference(obstacles)
        for p in parts(bed):
            if p.area<11.:continue
            _cluster(g,p,j)
            rng=np.random.default_rng(88347+j)
            core=p.buffer(-1.848)
            if core.is_empty:continue
            for _ in range(18):
                x,z=rng.uniform(core.bounds[:2],core.bounds[2:])
                if sh.contains_xy(core,x,z):s.place('Privet',x,.537,z,z,.954+rng.uniform(.14,.642))
    for x,z in ((-1.817,333.117),(2.182,329.728),(6.01,335.887),(10.213,331.519)):
        s.place('Braced sapling',x,.412,z,z*.317,1.08)
    # Keep the inherited branch lights supported at the edge of the walk.
    for key,i in (('Low path light',40),('Low path light',41),('Garden disc lights',2)):
        x,y,z,a,k=s.places[key][i]
        assert 60.<x<83. and 289.<z<347.
        s.places[key][i]=(x,.301,z,a,k)


def build(s):
    if s.key!='hangzhou':return []
    n=_retire(s)
    g=s.static
    _tree(g)
    _steps(g)
    path=_walk(g)
    _wedge(g)
    _planting(s,path)
    s.notes.append(dict(section='Hangzhou | east seating lawn',evidence=FILE,retired=n,
        shrubIndices=[553,556,575],note='保留东庭原树与支撑，按实景补树下圆座、三道弧阶、树池与弯路，校核中轴三角形种植区。'))
    return shots(FILE,[
        ('HZ-PLAZA','tree',[74.92,1.977,321.827],[91.671,17.915,354.823],50,1.63),
        ('HZ-PLAZA','seats',[65.472,1.42,321.617],[77.141,4.545,335.867],43,1.62),
        ('HZ-PLAZA','curve',[59.981,1.611,319.923],[48.828,3.158,346.767],53,1.65),
        ('HZ-PLAZA','court',[72.665,.714,321.927],[80.121,57.26,321.004],50,1.55),
        ('HZ-PLAZA','wedge',[.162,1.152,333.917],[-2.319,17.382,292.536],47,1.57),
        ('HZ-PLAZA','axis',[.142,3.242,320.048],[.269,11.78,398.281],43,1.58)])


def catalog(byid,add,ref,pose):
    b=byid['HZ-PLAZA']
    text='东庭的树下圆座与三道弧阶分开，弧阶后方铺地加宽。中轴的斜路围出一块有树的三角形草地。'
    b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
        facade='两排林荫步道之间是长草坪，斜路在中间围出一块三角形种植地。东庭有树下圆座和三道弧阶，西庭白色曲边围住草地和两株树。',
        limits=b.get('limits','')+'弧阶、树座与步道的相对位置按实景确认，各自高程、植栽和铺装分缝按图估计。')
    b['aliases']=list(dict.fromkeys(['南广场东庭','三道弧阶','树下圆座','南广场三角草坪','南广场林荫道',*b.get('aliases',[])]))
