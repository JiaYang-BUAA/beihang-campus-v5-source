"""South athletics area, Hangzhou. The frame, seating and track share V5 metres.

Keep observed_south's split seating and central window room. Replace the older
stand membrane and the duplicated road through the red run-off area. The roof
is an exterior visual reconstruction, not structural design or a surveyed plan.
"""
from math import pi, cos, sin, sqrt, hypot
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from sitekit import ROOT, read, array, smooth
from observed_south import CENTRE, PITCH, BASE

FILE = 'evidence/exterior-hz2.json'
SRC = read(ROOT / FILE)['sources']

# The eight supports follow the aisles that divide the seven front blocks.
MASTS = tuple((j-3.5)*PITCH for j in range(8))
R = 66.36
TURN = R-6.65
TOP = '#eeeee8'
STEEL = '#6b777e'
SILVER = '#b9c2c7'
PEARL = '#d6d9d6'
SHADOW = '#45535d'
RED = '#bd503c'


def _retire(s):
    """Select by the source mesh's spatial extents, never by global material."""
    def use(m,t,l,h,c):
        x,y,z = c.T
        if m==70:
            # The first test includes the long posts and the short stays.
            # The second catches only the end caps at height zero.
            old_west_towers = ((l[:,0]>-294.48)&(h[:,0]<-293.52)&
                               (((l[:,2]>289.46)&(h[:,2]<295.37))|
                                ((l[:,2]>417.8)&(h[:,2]<423.68)))&
                               ((h[:,1]<1.45)|(h[:,1]>20.)))
            return old_west_towers | ((l[:,0]>-309.71)&(h[:,0]<-288.87)&
                    (l[:,2]>291.72)&(h[:,2]<422.3)&
                    (((h[:,1]>8.82)&(h[:,1]<16.))|
                     ((h[:,1]<.002)&(h[:,0]<-306.72))))
        if m in (15,22):
            # Four earlier columns survived under the new four floodlights.
            return (((abs(x+283)<1.67)|(abs(x+193)<1.67))&
                    ((abs(z-276)<.32)|(abs(z-421)<.32))&(h[:,1]<23.96))
        if m==12:
            return ((l[:,0]>-290.31)&(h[:,0]<-282.26)&
                    (l[:,2]>254.03)&(h[:,2]<442.58)&(h[:,1]<.108))
        if m==11:
            return ((l[:,0]>-286.365)&(h[:,0]<-286.209)&
                    (l[:,2]>254.03)&(h[:,2]<442.58)&(h[:,1]<.123))
        return ((l[:,0]>-283.5)&(h[:,0]<-194.8)&(l[:,2]>262.8)&
                (h[:,2]<435.5)&(l[:,1]>.072)&(h[:,1]<.078))
    first = len(s.strip)
    s.edit({70,15,22,11,12,10},use,'HZ west stand | old roof, duplicate towers, road and track')
    counts = {str(t['mat']):t['removed'] for t in s.strip[first:]}
    # A later V5 pass added a secondary bottom chord. It has to follow the
    # new curvature, too. Exclude only its three beam finishes and region.
    amount = 0
    for col in ('#637078','#757f84','#929da1'):
        retained = []
        for block in s.static.parts.get(col,[]):
            low,high = block.min((0,1)),block.max((0,1))
            if (len(block)==12 and low[0]>-293.28 and high[0]<-288.98 and
                    low[1]>11.27 and high[1]<12.62 and low[2]>291.88 and high[2]<422.12):
                amount += len(block)
            else:
                retained.append(block)
        if retained:
            s.static.parts[col] = retained
        else:
            s.static.parts.pop(col,None)
    if amount:
        s.static.stats['hz-south-stand-landings'] -= amount
    counts['previousChord'] = amount
    return counts


def _section(q):
    """Straight front edge, bowed rear edge, rounded tips beyond the last bay."""
    t = abs(q)
    if t<=TURN:
        front = -289.54
        back = -309.68 + 6.84*(t/TURN)**2
    else:
        dx = sqrt(max(0.,6.65**2-(t-TURN)**2))
        front,back = -296.19+dx,-296.19-dx
    top = 13.59-6.47*(t/R)**2.13
    return front,back,top


def _point(q,v,drop=0.):
    front,back,y = _section(q)
    w = front-back
    # A shallow camber between the two chords becomes flush at the tips.
    height = y + w*(-.045*v+.009*sin(pi*v))-drop
    return (front-w*v,height,CENTRE+q)


def _spine(q):
    top = _point(q,.812)
    return (top[0],top[1]+3.692,CENTRE+q)


def _arch(g):
    g.begin('hz-west-stand-membrane')
    # Use the same stations for the membrane, box chord and joint lines.
    # The extra polar samples keep the rounded ends smooth when seen from above.
    front = np.linspace(-TURN,TURN,75)
    ends = [TURN+6.65*sin(k*pi/18) for k in range(1,10)]
    q = [-t for t in reversed(ends)]+list(front)+ends
    slices = (0.,.20,.405,.614,.812,1.)
    for j,(a,b) in enumerate(zip(q,q[1:])):
        for t,T in zip(slices,slices[1:]):
            g.quad(_point(a,t),_point(b,t),_point(b,T),_point(a,T), TOP)
        for v in (0.,1.):
            g.beam(_point(a,v,.12),_point(b,v,.12),.204,.23,PEARL)
            g.beam(_point(a,v,.256),_point(b,v,.256),.109,.099,STEEL)
        if abs(a)>=TURN or abs(b)>=TURN:
            continue
        for v in (.405,.812):
            g.beam(_point(a,v,.126),_point(b,v,.126),.123,.168,STEEL)
    # Membrane welded seams, laid across the shallow double curve.
    for d in MASTS:
        for t,T in zip(slices,slices[1:]):
            g.beam(_point(d,t,-.017),_point(d,T,-.017),.055,.04,'#c3c8c8')

    g.begin('hz-west-stand-front-truss')
    # Triangular front truss. The paired web planes alternate between top
    # nodes and the lower chord. Taper the depth at the two rounded ends.
    def joint(t):
        w = min(1., max(0.,(R-abs(t))/5.6))
        x,y,z = _point(t,0.)
        return (x-.024,y-.251,z), (x-.98*w,y-.29,z), (x-.514*w,y-.27-1.024*w,z)
    truss = list(front)
    truss.insert(0,-TURN-3.2)
    truss.append(TURN+3.2)
    for j,(a,b) in enumerate(zip(truss,truss[1:])):
        p,r,low = joint(a)
        P,R0,high = joint(b)
        g.beam(r,R0,.142,.107,STEEL)
        g.beam(low,high,.151,.156,SHADOW)
        if j%2:
            g.beam(low,P,.095,.094,SILVER)
            g.beam(low,R0,.079,.084,STEEL)
        else:
            g.beam(p,high,.092,.091,SILVER)
            g.beam(r,high,.086,.083,STEEL)
            g.beam(p,r,.075,.081,STEEL)
        if j%4==0:
            g.beam(p,low,.069,.064,STEEL)
            g.beam(r,low,.069,.064,STEEL)
    # Paired ties pull the concertina ends back to the rounded rim.
    for side in (-1,1):
        g.beam(joint(side*(TURN+3.2))[2],_point(side*(TURN+5.92),.045,.184),.148,.13,STEEL)

    g.begin('hz-west-stand-uprights-and-stays')
    for k,d in enumerate(MASTS):
        # Columns stand behind most of the seat rows. The terminal posts are
        # aligned with the sloping end cheeks rather than passing through a seat.
        cap = _point(d,.812,.202)
        x,_,z = cap
        top = _spine(d)
        g.pipe((x,-.061,z),cap,.255,STEEL,n=9)
        for h,r in ((cap[1]-.227,.34),(cap[1]-1.625,.29)):
            g.post(x,z,h-.073,h+.087,r,'steel:#828e97',n=9)
        g.pipe(cap,top,.151,'steel:#c1cbcb',n=8)
        g.post(x,z,top[1]-.09,top[1]+.286,.109,STEEL,n=8)
        # Longitudinal cable with a shallow sag and a light crown fitting.
        if k:
            prev = _spine(MASTS[k-1])
            m = tuple((t+T)/2 for t,T in zip(prev,top))
            m = (m[0],m[1]-.087,m[2])
            g.beam(prev,m,.127,.108,SILVER)
            g.beam(m,top,.127,.108,SILVER)
        for f in (.014,.985):
            g.beam(top,_point(d,f,-.012),.108,.103,SILVER)
        if k in (0,len(MASTS)-1):
            e = -1 if k==0 else 1
            for q0,v in ((TURN+2.53,.082),(R,.5),(TURN+3.47,.955)):
                g.beam(top,_point(e*q0,v),.113,.11,SILVER)
        # The open transverse girders are visible from the stepped aisle.
        def node(v,base):
            return _point(d,v,.266+base*(.876+.493*v))
        for j in range(7):
            v,V = j/7,(j+1)/7
            g.beam(node(v,0),node(V,0),.139,.14,STEEL)
            g.beam(node(v,1),node(V,1),.201,.165,STEEL)
            g.beam(node(v,j%2),node(V,1-j%2),.089,.093,'#89949b')
            if j%2==0:
                g.beam(node(v,0),node(v,1),.083,.087,STEEL)
        g.beam(node(1,0),node(1,1),.089,.093,STEEL)
        g.beam((x,cap[1]-2.067,z),node(.413,1),.183,.169,'#74828a')
    # Dark suspended speaker clusters can be seen on both sides of the
    # two-window room. A simple bracket, hinge and a sloped row of cabinets.
    for u in (-9.87,9.87):
        x,y,z = _point(u,.405,1.23)
        for dz in (-.27,.27):
            g.box(x,y+.49,z+dz,.067,1.16,.057,SHADOW)
        g.box(x,y-.077,z,.362,.157,.876,'#313b43')
        for j in range(3):
            h = y-.32-.346*j
            a = x+.042*j*j
            g.box(a,h,z,.524,.328,.793,'#323e45')
            g.box(a+.264,h,z,.043,.247,.68,'#202a32')


def _red_surface(s):
    g=s.static
    g.begin('hz-west-stand-red-apron')
    # Keep the existing eight-lane paint and the Athletics kit. The original
    # glTF uses 48 chords at the bends. Match that radius without touching the
    # painted lines, turf or the separate goal instances.
    spine = LineString([(-239.14284,307.15943),(-239.14284,391.15943)])
    outer = spine.buffer(44.26,quad_segs=24)
    inner = spine.buffer(34.5,quad_segs=24)
    apron = Polygon([(-290.321,291.09),(-278.421,291.09),(-268.77,302.43),
                     (-268.77,402.8),(-278.31,414.02),(-290.321,414.02)])
    g.poly(outer.union(apron).difference(inner),.075,RED,.157)
    # Use the same rubber on the infield semicircles as on the lane surface.
    a=s.models['Athletics']
    if '#ba624e' in a.parts:
        a.parts[RED].extend(a.parts.pop('#ba624e'))
    # Drainage at the edge of the terrace. One discontinuous seam between
    # the lighter front slab and the track, without markings for motor traffic.
    g.tile((-290.542,301.83,-290.306,412.17),BASE+.015,'#777e7f')
    for v in np.arange(302.06,412.11,1.27):
        g.flat(-290.421,v,.183,.061,BASE+.031,'#b2bab9')
    # Thin pitched transition at the apron edge. The original terrace lip
    # sits about 10 cm above the rubber field.
    g.quad((-290.311,BASE+.011,301.83),(-290.311,BASE+.011,412.17),
           (-290.092,.076,412.17),(-290.092,.076,301.83),'#949d99')


def _riverside(s):
    """Fit the outer bank to the same river mesh, keeping its west edge."""
    g = s.static
    g.begin('hz-west-stand-bank-and-walk')
    # The aerial shows a curved walk and a narrow green strip between the rear
    # support line and the water. Cut the new water exactly at the original
    # bank. This leaves the water by the campus gates and road crossings alone.
    bank=smooth([(-321.77,260.83),(-307.82,265.4),(-310.11,280.2),
                 (-315.62,303.42),(-317.47,332.7),(-318.41,357.5),
                 (-317.62,381.92),(-315.9,404.32),(-312.26,415.68),
                 (-306.78,422.73),(-295.42,431.8),(-296.51,436.3),(-311.2,437.28)],2)
    water=[]
    for p in s.d['meshes'][0]['primitives']:
        if p['material']!=13:
            continue
        vertices = array(s.d,s.b,p['attributes']['POSITION'])
        faces = vertices[array(s.d,s.b,p['indices']).reshape(-1,3)]
        for t in faces:
            if t[:,0].min()<-290 and t[:,2].max()>243:
                water.append(Polygon(t[:,[0,2]]))
    if not water:
        raise ValueError('Hangzhou SW bank not present in base mesh')
    margin=Polygon([*bank,(-343.2,430.32),(-343.2,325.11),(-333.27,271.04)])
    new_water=margin.difference(unary_union(water))
    # Match the original low-roughness channel under the site's daylight shader.
    g.poly(new_water,.203,'water:#3b5c55')
    # Tapered bank from the water lip down to the canopy-side verge.
    for j,((x,z),(X,Z)) in enumerate(zip(bank,bank[1:])):
        w = min(1.,j/5,(len(bank)-j-2)/6)
        y = .225+.096*w
        if Z-z<.038:
            continue
        g.quad((x-.04,.203,z),(X-.04,.203,Z),(X+.361,y,Z),(x+.361,y,z),'#a6a28e')
        g.quad((x+.361,y,z),(X+.361,y,Z),(X+2.11,-.06,Z),(x+2.11,-.06,z),'#7d9850')
    route=smooth([(-286.39,256.48),(-290.05,265.2),(-299.52,279.07),
                  (-305.67,290.13),(-310.18,302.48),(-311.08,320.1),
                  (-311.67,353.54),(-311.3,381.14),(-310.51,405.35),
                  (-309.13,413.47),(-299.32,421.57),(-284.75,432.82),(-282.13,438.75)],2)
    walk=LineString(route)
    g.poly(walk.buffer(1.851,quad_segs=2),.071,'tile:#dddcd3',.16)
    g.poly(walk.buffer(1.691,quad_segs=2),.088,'tile:#aeb3b1')
    for d in np.arange(2,walk.length-1,4.87):
        e,fn=walk.interpolate(d),walk.interpolate(d+.97)
        dd=hypot(fn.x-e.x,fn.y-e.y)
        u,v=(fn.y-e.y)/dd*1.666,(e.x-fn.x)/dd*1.666
        g.stroke(e.x+u,e.y+v,e.x-u,e.y-v,.102,.04,'#909697')
    # White apron at the rear openings tucks into the river path.
    g.poly(Polygon([(-311.36,301.87),(-306.23,301.87),(-306.23,412.11),
                    (-311.47,412.11)]).difference(walk.buffer(1.74)),.114,'tile:#c1c3bd',.197)
    for side in (-1,1):
        end= CENTRE + side*61.57
        toe= CENTRE + side*55.86
        entry=LineString(smooth([(-306.44,end),(-298.61,end+.19*side),
                                (-292.84,end+.21*side),(-291.64,end-1.13*side),
                                (-291.54,toe)],2))
        g.poly(entry.buffer(.93,cap_style='round',quad_segs=5),.115,'tile:#cccec7',.203)
        g.poly(entry.buffer(.842,cap_style='round',quad_segs=5),.134,'tile:#b7bcb9')
    return round(new_water.area,1)


def _towers(g):
    # The older west floodlight coordinates were inside the corner of the
    # membrane. The aerial places each tower beyond the rounded end, on grass.
    g.begin('hz-west-stand-light-towers')
    x=-286.63
    for z in (285.43,428.52):
        g.post(x,z,-.106,1.372,.422,'#a7b1b2',n=10)
        g.post(x,z,1.347,25.565,.267,'#d2d6d5',n=10)
        g.post(x,z,1.265,1.414,.453,'#8d9698',n=10)
        for u in (z-2.571,z,z+2.571):
            g.box(x-.182,25.73,u,.11,2.377,.088,'#899499')
        for d in (-1,1):
            g.beam((x-.185,24.42,z),(x-.186,26.95,z+2.58*d),.068,.066,STEEL)
        for row in range(3):
            y=24.94+.81*row
            g.box(x-.085,y,z,.169,.117,5.71,'#73838b')
            for j in range(-3,4):
                t=z+.836*j
                g.box(x+.092,y,t,.347,.605,.611,'#718087')
                g.box(x+.29,y,t,.079,.497,.491,'#dde1df')
        for y in (24.52,26.978):
            g.box(x-.125,y,z,.105,.109,5.79,STEEL)


def _rear(g):
    """Shaded bays and white piers below the membrane, facing the river."""
    g.begin('hz-west-stand-river-elevation')
    for i,d in enumerate(MASTS):
        z=CENTRE+d
        x=-309.414+1.637*(d/MASTS[-1])**2
        g.box(x+.14,2.31,z,.473,4.42,.684,'#c6c9c6')
        g.box(x+.14,.26,z,.561,.297,.859,'#adb1b0')
        if i==len(MASTS)-1:
            continue
        Z=CENTRE+MASTS[i+1]
        X=-309.414+1.637*(MASTS[i+1]/MASTS[-1])**2
        # The centre retains the existing operator room. The lower recesses
        # on both sides are represented only by their dark exterior reveal.
        end=i in (0,6)
        wall='#dddcd5' if end else '#505a5e'
        setback=.48 if end else .96
        p0=(x+setback,.086,z)
        p1=(X+setback,.086,Z)
        p2=(X+setback,4.16,Z)
        p3=(x+setback,4.16,z)
        g.quad(p0,p1,p2,p3,wall)
        if end:
            for t in (.28,.70):
                tx=x+setback+(X-x)*t-.129
                g.box(tx,2.14,z+t*PITCH,.121,1.13,1.54,'#4b5b63')
        for j in (0,.5):
            t=z+j*PITCH
            tx=x+(X-x)*j
            g.box(tx+.729,2.19,t,1.156,4.25,.479,'#dadad5')
        g.beam((x+.33,4.846,z),(X+.33,4.846,Z),.496,1.657,'#d2d3cf')
        g.beam((x+.52,5.733,z),(X+.52,5.733,Z),.93,.183,'#ebebe5')
        for y in (4.357,5.16):
            g.beam((x+.083,y,z),(X+.083,y,Z),.036,.032,'#a7abaa')
        for t in (0.,1.):
            u=x+(X-x)*t
            z0=z+(Z-z)*t
            g.quad((u+.09,4.14,z0),(u+.09,5.83,z0),
                   (-306.32,5.83,z0),(-306.32,4.14,z0),'#c0c3bf')
        g.quad((x+.084,5.825,z),(X+.084,5.825,Z),
               (-306.38,5.825,Z),(-306.38,5.825,z),'#d2d5cf')
        g.quad((x+.072,4.082,z),(X+.072,4.082,Z),
               (-306.39,4.082,Z),(-306.39,4.082,z),'#c4c6c1')


def build(s):
    if s.key!='hangzhou':
        return []
    changes=_retire(s)
    _arch(s.static)
    _red_surface(s)
    bank=_riverside(s)
    _rear(s.static)
    _towers(s.static)
    s.notes.append(dict(section='Hangzhou | stadium west stand and river walk',evidence=FILE,
                        replaced=changes,mastCount=len(MASTS),bankAdjustmentM2=bank,
                        note='保持原分区座椅和中央双窗小室，改弧形膜篷、看台前缓冲区与后侧滨水步道。'))
    views = [
        ('HZ-STAND','西看台弧形桁架','arch',[-295.46,7.55,352.62],[-250.64,5.75,327.1],42,1.61,
         'field','看台中段高、两端低，前檐下有两排斜杆交替连接上下弦。中央小室前方是蓝白座席。'),
        ('HZ-STAND','膜篷南端与拉杆','tip',[-298.35,10.83,396.42],[-259.15,27.624,425.66],43,1.5,
         'air','白色膜篷在南端收成圆弧。顺着顶部连杆往北看，八个桅杆沿看台排开，端部的拉杆向外展开。'),
        ('HZ-STAND','看台背后的河岸步道','bank',[-307.75,5.73,357.4],[-336.84,40.77,437.12],49,1.43,
         'air','看台背面朝河，步道贴着弯曲的岸线绕过两端。白色柱列与场地内侧的座席分区相对。'),
        ('HZ-STAND','跑道西侧的红色缓冲带','runoff',[-292.12,3.11,352.64],[-281.68,2.88,397.59],56,1.5,
         'panorama','跑道西侧的红色场地一直延伸到看台前，靠座席的一边有一条浅灰色通道。')
    ]
    return [dict(id=key,title=title,code='refine-obs-exthz2-'+tag,target=target,eye=eye,
                 fov=fov,aspect=aspect,url=SRC[photo]['url'],sourceTitle=SRC[photo]['title'],description=note)
            for key,title,tag,target,eye,fov,aspect,photo,note in views]


def catalog(byid,add,ref,pose):
    stand=byid['HZ-STAND']
    # Keep the search outline consistent with the bowed rear and rounded tips.
    profile = sorted([-R,-65.18,-63.22,-TURN,*MASTS,0.,TURN,63.22,65.18,R])
    rim = [[round(_section(q)[0],3),round(CENTRE+q,3)] for q in profile]
    rim += [[round(_section(q)[1],3),round(CENTRE+q,3)] for q in profile[-2:0:-1]]
    stand.update(geometryUpdated=True,top=16.79,bounds=[-309.68,290.64,-289.54,423.36],
                 foot=[dict(shell=rim)],
                 facade='蓝白座席前后分区，中央是双窗小室。八处桅杆沿看台排开，弧形前檐下可以看到交错的斜杆。',
                 roof='白色膜篷中段高、两端低。临跑道面较直，靠河一侧向外弯，南北两端收圆。',
                 work='保留座席和看台小室，按正面全景及西南航拍修正桅杆位置、檐口曲线和临河步道。',
                 review='沿正面全景的顶部连杆逐一核对，八处桅杆正对前排七块座席的分界。航拍可见两端拉杆展开。',
                 latestChange='重建弧形膜篷和下方桁架，改为八处桅杆，接回看台后的沿河步道。',
                 limits='校方介绍约可容纳 1700 人。桅杆数按照片判读，膜面曲率、杆件截面、座椅数量、背部开间和岸线为估计。')
    track=byid['HZ-TRACK']
    track.update(geometryUpdated=True,facade='红色跑道环绕足球场，西侧红色铺面接到看台前，四角有照明灯塔。',
                 latestChange='对照正面全景和西南角航拍，恢复看台前的红色铺面，移除重复灯杆并将西侧两座灯塔移至膜篷外。',
                 limits='西侧缓冲带、台阶收口和灯塔位置根据实景比例估计，跑道和球场不作测量或比赛计距依据。')
    track['sourceIds']=list(dict.fromkeys([*track['sourceIds'],'HZ3.FIELD','HZ3.SW','HZ3.STAND']))
