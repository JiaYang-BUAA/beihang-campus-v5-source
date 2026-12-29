"""Outdoor courts north of Hangzhou's main academic buildings.

Surveyed building coordinates and the original sports kits provide the reference
frame. The three volleyball centre lines are recalibrated to the narrower blue
rectangle in the north-bank aerial. See evidence/exterior-hz3.json.
"""
from math import ceil, hypot, acos, pi
import numpy as np
from sitekit import ROOT, read, Geometry, Polygon, rect
from site_sports import racket

FILE = 'evidence/exterior-hz3.json'
REF = read(ROOT / FILE)['sources']
BLUE = '#398bbf'
TURQUOISE = '#42b3a0'
NAVY = '#4571ab'
COURT = '#428ec3'
GREEN = '#166550'
LIGHT = '#d6deda'
DARK = '#27524b'
FRAME = '#e0e8df'
VB_COLS = (-32.45,-20.60,-8.75)
VB_ROWS = (-275.,-250.)
BASKET_OUTLINE = [(-91.204,-425.006),(-1.21,-425.006),(-1.21,-330.042),
                  (-37.35,-330.042),(-37.35,-362.139),(-91.204,-362.139)]
TENNIS = (-38.95,-327.672,7.59,-289.542)
VOLLEY = (-38.61,-287.281,-2.712,-238.791)
PITCH = (-91.02,-361.719,-40.60,-239.714)


def _retire(s):
    """Keep game paint, goals and tennis nets. Remove only the court overlay."""
    def region(m,t,l,h,c):
        local=((l[:,0]>-91.22)&(h[:,0]<8.15)&(l[:,2]>-426.151)&
               (h[:,2]<-238.33)&(l[:,1]>.017)&(h[:,1]<8.752))
        if m in (15,20):
            # Board panels and the markings of six courts with revised spacing.
            shallow = ((m==20)&(l[:,0]>-79.1)&(h[:,0]<-52.90)&(l[:,2]>-361.9)&
                       (abs(c[:,2]+332.)>19.9)&(abs(c[:,2]+270.)>19.9))
            return local & (shallow | ((l[:,0]>-37.39)&(l[:,2]>-287.48)) |
                            ((l[:,1]>2.91)&(h[:,2]<-331.)&(m==15)))
        if m==23:
            # Slender vertical net strands centred on z=-308 belong to tennis.
            net = ((abs(c[:,2]+308.)<.133)&(h[:,1]<1.399)&
                   (l[:,0]>-37.56)&(h[:,0]<6.16))
            return local & ~net
        return local
    start=len(s.strip)
    s.edit({15,20,23,27,28,29,30,31,70},region,
           'HZ north courts | replace raised pads, older loose fence spans and volleyball marks')
    return {str(t['mat']):t['removed'] for t in s.strip[start:]}


def _boards(s):
    # Keep the existing target rectangles, rings, diagonal braces and open nets.
    # Move each foot beyond the baseline and bring its angled return to the
    # old upper arm at z=13.6 instead of a single black post inside the court.
    g=s.models['hz-basketball']
    g.begin('hz-paired-green-hoops')
    for end in (-1,1):
        def box(x,y,z,l,h,w,c):
            g.box(x,y,z*end,l,h,w,c)
        def bar(x,y,z,X,Y,Z,w,h,c):
            g.beam((x,y,z*end),(X,Y,Z*end),w,h,c)
        # The yard walk ends at -425.008. Keep the rear of the shoe at
        # -424.71 or farther inside, clear of both the walk and the wire.
        box(0,.044,14.45,.646,.121,.519,'#abb5b1')
        box(0,.924,14.45,.291,1.691,.31,'#14745e')
        box(0,1.726,14.451,.326,.104,.342,DARK)
        bar(0,1.702,14.452,0,3.12,13.62,.167,.236,GREEN)
        bar(0,2.191,14.159,0,2.42,13.61,.117,.133,GREEN)
        bar(0,2.364,13.621,0,3.154,13.621,.131,.131,GREEN)
        for x in (-.244,.244):
            bar(x,.176,14.464,x*.197,1.391,14.45,.049,.051,'#61947d')
        g.quad((-.883,2.749,12.8*end),(.883,2.749,12.8*end),
               (.883,3.786,12.8*end),(-.883,3.786,12.8*end),'caseglass:#b5d7d8')
        for x in (-.889,.889):
            box(x,3.269,12.8,.044,1.111,.08,FRAME)
        for y in (2.73,3.812):
            box(0,y,12.8,1.831,.047,.081,FRAME)
        box(0,2.697,12.8,1.85,.103,.106,DARK)


def _volleyball(s):
    """Re-emit only the three by two blue court kit and synchronise its metadata."""
    key='hz-volleyball'
    old=s.places[key]
    if len(old)!=len(VB_COLS)*len(VB_ROWS):
        raise ValueError('Hangzhou volleyball kit must have six court instances')
    kit=Geometry(s.key)
    kit.begin(key)
    racket(kit,9.,18.,NAVY,volley=True)
    coords=[(x,z) for z in VB_ROWS for x in VB_COLS]
    s.models[key]=kit
    s.places[key]=[(x,.283,z,0.,1.) for x,z in coords]
    fields=[row for row in s.field if row[0]==key]
    if len(fields)!=len(coords):
        raise ValueError('North volleyball court metadata does not match the six placements')
    for row,(x,z) in zip(fields,coords):
        row[1:3]=[x,z]
        s.protect(rect(x-4.717,z-9.206,x+4.717,z+9.206),key)


def _penalty_areas(s):
    # The north-bank aerial shows an inner goal area and the arc of the
    # penalty area on both pitches. Keep the current sidelines and circles.
    g=s.models['hz-soccer']
    g.begin('hz-north-pitch-boxes')
    white='#f0f1de'
    for side in (-1,1):
        for width,depth in ((25.92,13.32),(13.65,5.48)):
            g.flat(0,side*(28.5-depth),width+.111,.111,.012,white)
            for x in (-width/2,width/2):
                g.flat(x,side*(28.5-depth/2),.111,depth,.012,white)
        centre=side*(28.5-9.80)
        a=-side*pi/2
        spread=acos((13.32-9.8)/5.95)
        g.disk(0,centre,.136,.014,white,n=12)
        g.arc(0,centre,5.95,.013,.113,white,a-spread,a+spread,n=22)


def _surfaces(s):
    """The receiving slabs extend down into the grass, including the run-offs."""
    g=s.static
    g.begin('hz-north-shared-court-bases')
    g.poly(Polygon(BASKET_OUTLINE),.272,BLUE,.36)
    g.poly(rect(*TENNIS),.278,'#43a9d0',.36)
    g.poly(rect(*VOLLEY),.278,'#458ac2',.36)
    g.poly(rect(*PITCH),.27,'#357839',.36)
    grass=['#2c7236','#61a23e']
    for name,x,z,w,h in s.field:
        if name=='hz-basketball':
            g.flat(x,z,w,h,.284,TURQUOISE)
        elif name=='hz-tennis':
            g.flat(x,z,w,h,.282,COURT)
        elif name=='hz-soccer':
            # Preserve the field kit and goal coordinates. Carry the alternating
            # cuts all the way to the perimeter net, including the three-metre
            # former grass gap between the two rectangles.
            a,b=(-361.626,-301.) if z<-301 else (-301.,-239.812)
            for j in range(12):
                g.tile((-90.922,a+(b-a)*j/12,-40.696,a+(b-a)*(j+1)/12),.279,grass[j%2])
    # Turquoise and buff aprons are visible between the north sports cages,
    # narrower at the shared football sideline and wider east of volleyball.
    g.poly(rect(-38.992,-330.04,7.604,-327.673),.253,'#5fae9d',.335)
    g.poly(rect(-38.947,-289.538,7.602,-287.285),.259,'#55aa99',.341)
    g.poly(rect(-2.709,-287.281,7.599,-264.07),.237,'#67b49a',.32)
    g.poly(rect(-40.596,-331.71,-38.998,-239.731),.235,'#71ab85',.32)
    g.poly(rect(-40.585,-361.727,-37.357,-331.713),.201,'tile:#beac86',.282)
    g.poly(rect(-91.02,-362.13,-40.594,-361.731),.218,'#599788',.307)
    g.poly(rect(-38.994,-331.706,-37.354,-330.048),.217,'#65a389',.297)
    # Low transition strips at gates leave the field centres undisturbed.
    for x,z,dx,dz in [(7.594,-308.,9.311,-308.),(7.595,-288.401,10.225,-288.94),
                      (-1.206,-392.15,9.23,-392.15),(-1.206,-345.,9.23,-345.)]:
        g.quad((x,.268,z-1.07),(x,.268,z+1.07),
               (dx,.114,dz+1.07),(dx,.114,dz-1.07),'tile:#bbbcb3')
        for v in (-1.06,1.06):
            g.quad((x,-.07,z+v),(dx,-.07,dz+v),(dx,.113,dz+v),(x,.267,z+v),'#909a95')


def _enclosures(s):
    """Shared poles, green rails and continuous wire mesh, divided by gates."""
    g=s.static
    g.begin('hz-north-ball-fences')
    def pole(kit):
        kit.box(0,.086,0,.175,.202,.175,'#808e87')
        kit.box(0,1.969,0,.085,3.864,.085,DARK)
        kit.box(0,3.929,0,.115,.066,.115,GREEN)
    name=s.kit('HZ north ball fence post',pole)
    planted=set()
    def post(x,z):
        k=(round(x,3),round(z,3))
        if k not in planted:
            planted.add(k)
            s.place(name,x,.205,z)
    def wire(a,b,gaps=()):
        x,z=a
        X,Z=b
        L=hypot(X-x,Z-z)
        ax,az=(X-x)/L,(Z-z)/L
        def pt(t):
            return x+ax*t,z+az*t
        intervals=[]
        last=0.
        for mid in sorted(gaps):
            v=max(last,mid-1.06)
            if v-last>.075:
                intervals.append((last,v))
            last=mid+1.06
        if last<L-.075:
            intervals.append((last,L))
        for a0,b0 in intervals:
            p,q=pt(a0),pt(b0)
            n=ceil((b0-a0)/3.69)
            for k in range(n+1):
                post(*pt(a0+(b0-a0)*k/n))
            g.mesh(*p,*q,.391,4.078)
            for h in (.372,2.298,4.095):
                g.beam((p[0],h,p[1]),(q[0],h,q[1]),.052,.058,GREEN)
        for mid in gaps:
            p,q=pt(mid-1.06),pt(mid+1.06)
            for h in (2.764,4.095):
                g.beam((p[0],h,p[1]),(q[0],h,q[1]),.078,.086,GREEN)
            g.mesh(*p,*q,2.794,4.048)
    # Basketball perimeter follows the L. No divider through the shared field.
    B=BASKET_OUTLINE
    for a,b,gaps in ((B[0],B[1],(45.11,)),(B[1],B[2],(33.67,80.82)),
                     (B[2],B[3],(18.13,)),(B[3],B[4],()),(B[4],B[5],()),
                     (B[5],B[0],(31.89,))):
        wire(a,b,gaps)
    # Football, including the cross-net behind the two opposing goal frames.
    x,z,X,Z=PITCH
    wire((x,z),(x,Z),(29.72,91.8))
    wire((X,z),(X,Z),(30.64,92.01))
    wire((x,-301.),(X,-301.))
    wire((x,Z),(X,Z))
    # Keep the north football boundary on the shared basketball edge.
    for court in (TENNIS,VOLLEY):
        x,z,X,Z=court
        wire((x,z),(X,z))
        wire((x,Z),(X,Z))
        wire((x,z),(x,Z),((Z-z)*.5,))
        wire((X,z),(X,Z),(-308.-z,) if court==TENNIS else (-282.47-z,-250.18-z))
    return len(planted)


def _lights(s):
    # Two luminaires on a short head. The new posts anchor to the outside of
    # the enclosure rather than piercing the playing surfaces.
    def fitting(g):
        g.box(0,.198,0,.266,.511,.266,'#849289')
        g.post(0,0,.184,8.42,.069,'#647d81',n=7)
        g.box(0,8.319,0,.182,.112,1.477,'#728289')
        for end in (-1,1):
            z=.418*end
            g.box(0,8.472,z,.448,.286,.527,'#798688')
            for x in (-.228,.228):
                g.box(x,8.47,z,.024,.197,.428,LIGHT)
            g.box(0,8.667,z,.405,.095,.473,'#65777a')
    key=s.kit('HZ north twin court lamp',fitting)
    for x in (-91.585,-40.143):
        for z in (-352.,-310.,-269.5):
            s.place(key,x,-.038 if x<-90 or z<-331.7 else .216,z)
    for x,z in ((7.94,-319.17),(7.93,-296.78),(-.754,-415.152),(-.761,-375.423)):
        s.place(key,x,-.033,z)


def build(s):
    if s.key!='hangzhou':
        return []
    before=_retire(s)
    _volleyball(s)
    _boards(s)
    _penalty_areas(s)
    _surfaces(s)
    poles=_enclosures(s)
    _lights(s)
    s.notes.append(dict(section='Hangzhou | north outdoor courts',evidence=FILE,
                        retired=before,fencePosts=poles,volleyballColumns=list(VB_COLS),
                        note='篮球场共用连续折角场坪。排球区的三列中心向内收，网球和足球区补组间横网。'))
    views=[
        ('北区球场的折角','north',[-43.7,.4,-377.11],[-44.1,59.31,-495.22],36,1.55,
         'air','靠北两排各有五片篮球场，靠宿舍的两片向南伸出，连成一块带折角的蓝绿色场坪。'),
        ('网球与排球场之间','racket',[-24.52,2.36,-288.57],[-26.1,19.75,-339.84],52,1.48,
         'field','三块网球场南侧是两排排球场，排球区较窄，靠宿舍一侧留出一片绿色空地。'),
        ('足球场中间的隔网','pitch',[-66.15,2.57,-301.43],[-50.39,5.35,-325.67],53,1.49,
         'field','两片条纹足球场首尾相接，中间的围网把背靠背的两个球门分开。'),
        ('绿色支架与透明篮板','board',[-64.337,2.61,-397.14],[-70.07,3.74,-405.05],50,1.44,
         'field','蓝色场边的绿色支架向场内斜伸，透明篮板下能看到橙色篮圈和白色篮网。')
    ]
    return [dict(id='HZ-N-COURTS',title=title,code='refine-obs-exthz3-'+tag,
                 target=target,eye=eye,fov=fov,aspect=aspect,url=REF[src]['url'],
                 sourceTitle=REF[src]['title'],description=note)
            for title,tag,target,eye,fov,aspect,src,note in views]


def catalog(byid,add,ref,pose):
    b=byid['HZ-N-COURTS']
    text='北侧十二片篮球场共用折角场坪。往南，西边是两片条纹足球场，东边是三片网球场和六片排球场。'
    outline=[dict(shell=BASKET_OUTLINE)]
    for x,z,X,Z in (TENNIS,VOLLEY,PITCH):
        outline.append(dict(shell=[[x,z],[X,z],[X,Z],[x,Z]]))
    b.update(geometryUpdated=True,facade=text,review=text,foot=outline,
             latestChange='接齐篮球、网球和排球场的外沿，收窄排球区列距，补围网、灯架、绿色篮球架和足球场禁区弧。',
             work='校正北区球场之间的铺装和隔网，保留各场地数量及原有篮球、网球和足球场的中心位置。',
             bounds=[-91.22,-425.006,7.61,-238.78],
             limits='场坪边缘和排球场间距依据航拍比例估计。围网高度、出入口、篮架及灯具为外观示意，未按比赛标准测绘。')
