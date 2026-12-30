"""Dayuncun residential garden. All paving, steps and pergolas are outdoors."""
from math import radians, cos, sin, pi, hypot
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.affinity import scale
from sitekit import ROOT, read, smooth
from walk_life import views
from ground_life import extend_entries

FILE='evidence/ground-life3.json'
DATA=read(ROOT/FILE)
BID='XY-DY-GARDEN'
X,Z=-312.,414.
BASE=.094
R=26.7
OUT=31.88
TOP=BASE+9*.16
BRICK='#b66d5b'
FRONT='#a66051'
PINK='#d6a68c'
SAND='#c9b19a'
LIME='#dfd5b9'
DARK='#665d58'
STEEL='#4b5651'
LIGHT='#f1ebcc'


def _retire(s):
    # Six rows of 36 separate floating boxes. The replacement seating
    # profile closes the sides and is tied to the surrounding paths.
    def old(m,t,a,b,c):
        fan=((a[:,0]>-370)&(b[:,0]<-280)&(a[:,2]>385)&(b[:,2]<433)&
             (a[:,1]>.146)&(b[:,1]<1.042))
        # Eight straight beams (Y=.333 to .354) completed their loop in
        # the middle of Block 6. Keep the narrow eaves on the nearby towers.
        walk=((a[:,0]>-439)&(b[:,0]<-230)&(a[:,2]>358)&(b[:,2]<449)&
              (a[:,1]>.246)&(b[:,1]<.355)&
              ((abs(a[:,1]-.351)>.0001)|(b[:,0]-a[:,0]>20)))
        return fan|walk
    n=len(s.strip)
    s.edit({59},old,'Dayuncun | original stepped strips and eight floating beams')
    count=sum(i['removed'] for i in s.strip[n:])
    assert count==2592+96,count
    return count


def pt(a,r):
    t=radians(a)
    return X+r*sin(t),Z-r*cos(t)


def xyz(a,r,y):
    x,z=pt(a,r)
    return x,y,z


def arc(a,b,r,n):
    return [pt(t,r) for t in np.linspace(a,b,n+1)]


def strip(g,p,q,y,color):
    for (x,z),(u,v),(U,V),(A,B) in zip(p,p[1:],q,q[1:]):
        g.quad((x,y,z),(u,y,v),(A,y,B),(U,y,V),color)


def wall(g,p,lo,hi,col):
    if hi-lo<.001:return
    for (x,z),(u,v) in zip(p,p[1:]):
        g.quad((x,lo,z),(u,lo,v),(u,hi,v),(x,hi,z),col)


def _tiers(g):
    # The grass cuts across both ends of the fan. The inner treads are
    # shorter than those at the top. The curved edge is not a full annulus.
    ranges=[(-48,4),(-65,13),(-75,22),(-83,29),(-89,34),(-94,37),
            (-98,40),(-101,41.5),(-102,42)]
    radii=np.linspace(9.3,R,len(ranges))
    rings=[arc(a,b,r,64) for r,(a,b) in zip(radii,ranges)]
    allp=[]
    for i,(p,q) in enumerate(zip(rings,rings[1:])):
        y=BASE+.16*(i+1)
        strip(g,p,q,y,['#bdb4a8','#c4baaf'][i%2])
        wall(g,p,y-.16 if i else -.14,y,FRONT)
        wall(g,[p[0],q[0]],-.14,y,'#a39888')
        wall(g,[p[-1],q[-1]],-.14,y,'#a39888')
        a,b=ranges[i]
        edge=np.asarray(p)*.94+np.asarray(q)*.06
        strip(g,p,edge,y+.009,BRICK)
        for j in range(4,64,5):
            g.stroke(*edge[j],*q[j],y+.006,.026,'#9e958b')
        for j in range(3,64,4):
            centre=np.asarray(p[j])*.56+np.asarray(q[j])*.44
            g.flat(*centre,.206,.198,y+.006,'#9f9587')
        allp.append(Polygon(p+q[::-1]))
    p=rings[-1]
    q=arc(-102,42,OUT,64)
    strip(g,p,q,TOP,PINK)
    wall(g,p,TOP-.16,TOP,FRONT)
    wall(g,q,-.14,TOP,'#a89880')
    allp.append(Polygon(p+q[::-1]))
    for j in (2,7,12,17,22,27,32,37,42,49,54,59,63):
        for da in (-.186,.186):
            a=-102+j*2.25+da
            g.stroke(*pt(a,R+.04),*pt(a,OUT-.062),TOP+.01,.091,FRONT)
    for lo,hi in [(R+.054,R+.218),(OUT-.315,OUT-.113)]:
        strip(g,arc(-102,42,lo,64),arc(-102,42,hi,64),TOP+.007,SAND)
    # Broad stair flights turn down into the two low level walks.
    for a,step in ((-102,-.713),(42,.713)):
        for j in range(9):
            p0,p1=a+j*step,a+(j+1)*step
            y=TOP-(j+1)*.16
            p=[pt(p0,R),pt(p0,OUT)]
            q=[pt(p1,R),pt(p1,OUT)]
            strip(g,p,q,y,'#b9a391')
            wall(g,p,y,y+.16,'#8b7a6c')
            for j0 in (0,1):
                wall(g,[p[j0],q[j0]],-.14,y,'#9f8d78')
            allp.append(Polygon(p+q[::-1]))
    # Narrower curved seat tiers on the other side of the lower path.
    for i in range(5):
        y=BASE+(i+1)*.14
        p=arc(57,147,19.4+i*.946,38)
        q=arc(57,147,19.4+(i+1)*.946,38)
        wall(g,p,y-.14 if i else -.14,y,'#a2917c')
        strip(g,p,q,y,'#c7b5a0')
        strip(g,p,np.asarray(p)*.90+np.asarray(q)*.1,y+.009,'#b77d63')
        for j in (0,-1):
            wall(g,[p[j],q[j]],-.14,y,'#a0937d')
        if i==4:wall(g,q,-.14,y,'#978b76')
        for j in (10,28):
            g.stroke(*p[j],*q[j],y+.012,.119,'#ad775d')
        allp.append(Polygon(p+q[::-1]))
    return unary_union(allp)


def _arbour(g):
    # Shallow rafters follow the curved walkway. A clear bay aligns with
    # the steps between Blocks 3 and 4. Only the photographed bays on the
    # western side carry a slatted overhead frame.
    for a,b,n in [(-101.,-5.54,12),(5.54,40.5,5)]:
        aa=np.linspace(a,b,n+1)
        cap=a<0
        for j,t in enumerate(aa):
            for r in ([29.21,31.42] if cap else [31.42]):
                x,z=pt(t,r)
                g.box(x,TOP+.132,z,.403,.275,.407,'#746c5f')
                g.box(x,TOP+1.537,z,.244,2.658,.247,LIME)
                g.box(x,TOP+2.786,z,.329,.168,.331,'#d8ceb5')
                g.post(x,z,TOP+2.818,TOP+3.087,.072,STEEL,8)
                g.orb(x,TOP+3.132,z,.16,.16,.16,LIGHT,10,5)
        for j,(u,v) in enumerate(zip(aa,aa[1:])):
            for r in ([29.21,31.42] if cap else [31.42]):
                g.beam(xyz(u,r,TOP+.093),xyz(v,r,TOP+.093),.329,.193,DARK)
                if cap:
                    g.beam(xyz(u,r,TOP+2.572),xyz(v,r,TOP+2.572),.166,.201,'#a39e89')
            if cap:
                for t in np.linspace(u,v,9)[1:-1]:
                    g.beam(xyz(t,28.965,TOP+2.731),xyz(t,31.716,TOP+2.731),.092,.131,'#cfccb9')


def _bank(g):
    # A planted slope ties the high approach back to the low lawn. End
    # before the side flights and leave the entire axial stair open.
    banks=[]
    for a,b in [(-99.,-8.4),(8.4,32.5)]:
        m=round((b-a)/2.)
        edge=np.linspace(a,b,m+1)
        def v(i,k):
            taper=min(1.,.39+i*.31,.39+(m-i)*.31)
            off=(0.,.592,1.81,3.15)[k]*taper
            return xyz(edge[i],OUT-.026+off,(TOP-.186,TOP-.355,.485,-.144)[k])
        for i in range(m):
            for k in range(3):
                g.quad(v(i,k),v(i+1,k),v(i+1,k+1),v(i,k+1),
                       ['#708342','#7e9557','#829e5d'][k])
        for j in [0,m]:
            q=[v(j,k) for k in range(4)]
            q.append((q[0][0],-.144,q[0][2]))
            g.raw(q,[[0,1,2],[0,2,3],[0,3,4]],'#748952')
        banks.append(Polygon(arc(a,b,OUT,m)+arc(a,b,OUT+3.23,m)[::-1]))
    # Coping and stone joint pattern on the exposed retaining wall.
    for a,b in [(-102.,-5.18),(5.18,42.)]:
        for u,v in zip(np.linspace(a,b,46)[:-1],np.linspace(a,b,46)[1:]):
            g.beam(xyz(u,OUT,TOP-.052),xyz(v,OUT,TOP-.052),.186,.11,'#bdaf95')
    for k in (-1,1):
        for y in (.396,.721,1.046,1.371):
            wall(g,arc(5.15*k,8.72*k,OUT+.009,4),y,y+.011,'#8b806f')
        for i in range(4):
            z=378.29+i*.535
            g.box(X+3.074*k,.197+i*.161,z,.449,.67+i*.34,.548,'#ae9f88')
    # Keep the feet of the two planted slopes clear of the flight. The
    # low ground cover follows the planting strip, ending at the hard edge.
    rng=np.random.default_rng(3124)
    for k in (-1,1):
        x=X+4.986*k
        g.box(x,.166,380.979,2.316,.627,1.871,'#53723e')
        for i in range(5):
            for j in range(3):
                h=.327+j*.144+rng.uniform(-.046,.057)
                g.orb(x+(i-2)*.471,h,380.337+j*.628,.478,.405+h*.22,.506,
                      rng.choice(['#507440','#5b793e','#698445']),6,4)
        banks.append(box(x-1.409,379.778,x+1.409,382.127))
    return unary_union(banks)


def _garden_light(g,x,z):
    g.post(x,z,BASE-.02,BASE+.207,.108,'#5e5e51',8)
    g.post(x,z,BASE+.182,BASE+1.786,.051,STEEL,8)
    g.post(x,z,BASE+1.731,BASE+2.094,.142,'#d5cfaa',10)
    g.post(x,z,BASE+1.725,BASE+1.786,.175,DARK,10)
    for u in (-.095,.095):
        for v in (-.095,.095):g.post(x+u,z+v,BASE+1.741,BASE+2.046,.017,STEEL,5)
    g.post(x,z,BASE+2.032,BASE+2.114,.271,STEEL,12)
    g.post(x,z,BASE+2.106,BASE+2.176,.106,DARK,10)


def _plaza(s,raised):
    g=s.static
    # The perimeter follows the inside of the residential blocks. The
    # innermost curved paths meet both ends of the elevated promenade.
    lines=DATA['paths']
    courses=[]
    for key,row in lines.items():
        w={'ring':1.935,'west':1.822,'east':1.718,'arcade':1.64,'bridge':1.61,
           'inner':1.569,'garden':1.469}.get(key,1.216)
        courses.append(LineString(smooth(row)).buffer(w,quad_segs=5))
    court=Polygon([(-319,343),(-316.8,340),(-305.2,340),(-302.9,343),
                   (-299.71,367.03),(-297.17,373.58),(-323.78,373.58),(-322.62,367.85)])
    courses.extend([court,box(-313.41,303.67,-308.39,341),
                    box(-316.1,371.52,-307.9,379.54),
                    LineString([(-339.45,422.997),(-343,424),(-349.4,435.7)]).buffer(2.223),
                    LineString([(-291.2,394.92),(-289.7,391)]).buffer(2.333),
                    LineString(smooth([(-296.23,396.87),(-310.85,409.68),(-318.46,418.42),
                                        (-309.84,426.99),(-296.97,434.59),(-294.8,440.2)] )).buffer(1.95),
                    LineString(smooth([(-335.,419.36),(-322.,424.26),(-312.56,434.59),
                                        (-304.09,441.63),(-294.8,440.2)])).buffer(1.474)])
    # Stairs from the north forecourt terminate in the central opening.
    # Mesh the landing up to the true edge of the outer arc.
    landing=box(-314.82,381.24,-309.18,382.432)
    g.poly(landing.difference(raised),TOP,'#b8a590')
    wall(g,[(-314.82,381.24),(-309.18,381.24)],-.137,TOP,'#93816d')
    for x in (-314.82,-309.18):
        wall(g,[(x,381.24),(x,382.271)],-.137,TOP,'#a79682')
    for i in range(9):
        z=381.24-i*.322
        y=TOP-(i+1)*.16
        g.tile([-314.82,z-.322,-309.18,z],y,'#b9ad9f')
        if i:wall(g,[(-314.82,z),(-309.18,z)],y,y+.16,'#93816d')
        for x in (-314.82,-309.18):
            wall(g,[(x,z-.322),(x,z)],-.137,y,'#a79682')
    for x in (-315.54,-308.46):
        _garden_light(g,x,376.34)
    # Close the small vertical transition to the pre-existing 185 mm lane.
    g.quad((-313.41,.185,300),(-313.41,BASE,303.67),(-308.39,BASE,303.67),
           (-308.39,.185,300),SAND)
    for x in (-313.41,-308.39):
        g.quad((x,-.135,300),(x,-.135,303.67),(x,BASE,303.67),(x,.185,300),'#9f9383')
    oval=scale(Point(-311.,354.116).buffer(1,quad_segs=15),5.969,8.239)
    steps=box(-314.82,378.342,-309.18,381.241)
    paving=unary_union(courses).difference(unary_union([raised,landing,steps,oval]))
    paving=paving.buffer(0).simplify(.001,preserve_topology=True)
    assert paving.is_valid
    g.poly(paving,BASE,SAND,.257)
    edging=paving.difference(paving.buffer(-.126,quad_segs=3)).difference(raised.buffer(.047))
    g.poly(edging,BASE+.008,'#af957b')
    # Regular paver joints clipped to the central apron and the oval border.
    for j,z in enumerate(np.arange(341.,373.2,1.642)):
        section=box(-324,z,-298,z+.022).intersection(court).difference(oval)
        g.poly(section,BASE+.006,'#ac9a86')
    for x in np.arange(-321.,-299.,2.474):
        section=box(x,341,x+.022,373.26).intersection(court).difference(oval)
        g.poly(section,BASE+.009,'#b2a28d')
    # The ring of shrubs is broken by curved green bands in the oval.
    g.poly(oval,BASE+.129,'#958979',.383)
    g.poly(oval.buffer(-.131),BASE+.39,'#7f4554',.297)
    p=unary_union([oval.boundary.buffer(.41,quad_segs=4),
        LineString(smooth([(-317.04,352.),(-312.7,352.8),(-308.2,350.96),(-306.28,348.51)])).buffer(.868),
        LineString(smooth([(-316.,359.11),(-311.52,357.7),(-308.21,354.69),(-305.1,353.729)])).buffer(1.04),
        LineString([(-316.,359.11),(-312.43,361.24),(-308.97,358.44)]).buffer(.698)])
    p=p.intersection(oval.buffer(-.181)).simplify(.051)
    g.poly(p,BASE+.713,'#526f38',.58)
    for i in range(41):
        a=i*2*pi/41
        g.orb(-311.+5.54*cos(a),BASE+.638,354.116+7.802*sin(a),.613,.163,.709,
              ('#648245','#607e3e','#728d48')[i%3],6,3)
    # A hedge along the lower garden path, with two short gaps for cross
    # paths. Its limits follow the grass pockets, not the tread faces.
    low=unary_union([paving,raised])
    for row in [[(-294.6,401),(-301.6,404.6),(-309,409.9),(-314.6,415.)],
                [(-314,419.1),(-311.1,422.1),(-303.,426.3),(-301.,427.91)],
                [(-307.,445.36),(-302.92,441.9),(-300.76,438.16)]]:
        shape=LineString(smooth(row)).buffer(1.237,quad_segs=6).difference(low.buffer(.24))
        for patches in (getattr(shape,'geoms',[shape])):
            if patches.area<1.45:continue
            g.poly(patches,.566,'#476133',.724)
            g.poly(patches.buffer(-.141),.718,'#617f3e',.179)
    s.protect(unary_union([low,landing,steps,oval,box(-313.44,299.9,-308.35,303.7)]),
              'Dayuncun | terraces, pergola and walks',.861)
    return paving


def build(s):
    assert s.key=='xueyuan'
    removed=_retire(s)
    g=s.static
    g.begin('Dayuncun | sunken garden')
    raised=_tiers(g)
    g.begin('Dayuncun | curved pergola and globe lights')
    _arbour(g)
    s.protect(_bank(g),'Dayuncun | stepped garden bank',.231)
    g.begin('Dayuncun | forecourt and paths')
    p=_plaza(s,raised)
    s.notes.append(dict(section='Dayuncun | sunken garden and paths',source=FILE,
                         retired=removed,pavingArea=round(p.area,2),tiersArea=round(raised.area,2)))
    return views(DATA,'groundlife3')


def catalog(byid,add,ref,pose):
    boundary=[[-345.781,374.12],[-328.621,370.146],[-323.81,344.131],
              [-317.494,337.634],[-303.527,337.634],[-295.997,371.267],
              [-272.177,378.852],[-267.77,396.92],[-284.092,430.167],
              [-300.478,444.812],[-331.46,435.441],[-351.31,422.47]]
    p=Polygon(boundary)
    assert p.is_valid
    b=add(BID,'大运村下沉广场',list(p.bounds),[-311.9,1.48,400.87],[-339.97,59.74,448.71],54,
        '大运村公寓围合的庭院中，三、四公寓之间的椭圆花坛以南。',
        '宽弧形台阶从花架步道向广场中间下降。另一侧有一组较窄的台阶，弯曲的小路穿过两组台阶之间的草地。',
        ['XY.M'],aliases=['大运村广场','大运村花架','大运村庭院','下沉广场'],
        areas=[boundary],limits=DATA['limits'],level='direct',top=4.84)
    b['area']=round(p.area,2)

    extend_entries(byid,ref,pose,DATA,'groundlife3','GROUNDLIFE3',BID)
    b['geometryUpdated']=True
    b['latestChange']='校正庭院环路、弧形台阶、柱架、球灯和椭圆绿篱。'
