"""The raised north approach and the two stairs facing the C5 courts.

The C8/C9 views fix the outline and relative position of the open well.
Retain the existing ground, glazing, thresholds, roof, apron over the two
inner passages, planter crowns and east-side flowers. Dimensions in metres.
"""
from math import cos, ceil, hypot
from shapely.geometry import box as rect
from second_hz import VR

STONE = '#d5d4ce'
WHITE = '#e5e5e0'
RISER = '#b3b5b4'
JOINT = '#909797'
STEEL = 'steel:#a9b5b5'
GLASS = 'caseglass:#7babaf'
SILL = '#6d7b80'
DARK = '#414d54'
TOE, LAND, BACK = -219.8, -195.855, -171.545
LOW, HIGH = .27, 6.22
WELL = (-11.1, -189.1, 11.1, -176.95)
EXPECTED = {8:392, 17:4, 18:212, 20:1200, 21:684, 22:768, 70:216}


def _strip(site):
    # Two complete rectangular boxes (24 faces) seal the well in the
    # source. Remove both, not just the upper finish. Keep the pre-existing
    # ground slab (y=1.19), planter tops (25) and flanking coping at y=7.82.
    def pick(mat,v,lo,hi,mid):
        def inside(x,y,z,X,Y,Z):
            return ((lo[:,0]>x)&(hi[:,0]<X)&(lo[:,1]>y)&(hi[:,1]<Y)&
                    (lo[:,2]>z)&(hi[:,2]<Z))
        take = inside(-19.01,-.01,-219.98,19.01,7.59,-195.68)
        if mat in (18,20):
            take |= (inside(-20.015,-.01,-195.861,20.015,6.225,-171.54)&
                     ((hi[:,2]-lo[:,2]>24.)|(hi[:,0]-lo[:,0]>39.5)))
        if mat in (8,17,18):
            east = inside(20.735,.176,-205.005,29.615,7.81,-184.05)
            west = inside(-29.615,.176,-213.57,-20.735,7.81,-192.62)
            take |= (east|west)&(lo[:,1]<.256)
        if mat in (20,21,22,70):
            take |= inside(-14.64,.76,-57.34,14.64,6.3,-53.98)
            take |= inside(-14.64,.76,63.90,14.64,6.3,67.18)
        if mat in (20,21):
            take |= inside(-34.1,-.01,-223.91,34.1,.337,-219.56)
        return take
    start = len(site.strip)
    site.edit(set(EXPECTED),pick,'hz-forum-old-approach-deck-and-court-stairs')
    removed = {}
    for record in site.strip[start:]:
        m = record['mat']
        removed[m] = removed.get(m,0)+record['removed']
    if removed!=EXPECTED:
        raise ValueError(f'Recheck Hangzhou north deck and C5 courts: {removed}')


def _guard(g,a,b,*,base=.11,top=1.09,spacing=1.65,cap=STEEL):
    """Continuous glazed edge, narrow stiles, metal shoe and handrail."""
    x,y,z = a
    X,Y,Z = b
    def edge(u):
        return (x,y+u,z),(X,Y+u,Z)
    g.quad(*edge(base),*edge(top-.04)[::-1],GLASS)
    offset,depth = (base-.041,.117) if base>.2 else (base/2-.007,base+.019)
    g.beam(*edge(offset),.099,depth,SILL)
    g.beam(*edge(top),.082,.074,cap)
    n = max(1,ceil(hypot(X-x,Z-z)/spacing))
    for j in range(n):
        t = j/n
        g.box(x+(X-x)*t,y+(Y-y)*t+(base+top)/2,z+(Z-z)*t,
              .042,top-base,.042,STEEL)


def _north_deck(g):
    # Cut through the finish AND the plinth. Clipped paving stripes and real
    # depth under the rim let the original y=1.19 floor show in the opening.
    x,z,X,Z = WELL
    deck = rect(-20.01,LAND,20.01,BACK).difference(rect(*WELL))
    for side,end in ((-1,-192.69),(1,-184.16)):
        a,b = sorted((19.99*side,20.69*side))
        deck = deck.union(rect(a,LAND,b,end))
        _guard(g,(side*18.89,HIGH,LAND+.16),(side*20.54,HIGH,LAND+.16))
        _guard(g,(side*20.54,HIGH,LAND+.16),(side*20.54,HIGH,end-.055))
    g.poly(deck,HIGH,STONE,.38)
    g.poly(deck,HIGH-.38,'#a6adad')
    g.quad((-19.95,1.19,LAND),(19.95,1.19,LAND),
           (19.95,5.84,LAND),(-19.95,5.84,LAND),RISER)
    for side in (-1,1):
        u = side*19.95
        g.quad((u,1.19,LAND),(u,5.84,LAND),(u,5.84,BACK),(u,1.19,BACK),RISER)
    for j in range(-9,10):
        u = j*2.08
        width = .165 if abs(j) in (2,6) else .032
        g.poly(rect(u-width/2,LAND,u+width/2,BACK).intersection(deck),
               6.235,SILL if width>.1 else '#adafae')
    for j in range(1,15):
        w = LAND+j*1.62
        g.poly(rect(-20.01,w-.017,20.01,w+.017).intersection(deck),6.231,'#adafae')
    rim = [(x-.13,z-.13),(X+.13,z-.13),(X+.13,Z+.13),(x-.13,Z+.13)]
    for (a,b),(c,d) in zip(rim,rim[1:]+rim[:1]):
        _guard(g,(a,HIGH,b),(c,HIGH,d),base=.127,top=1.14,spacing=1.86)
    # Reveal behind the visible columns. The dark strip is an exterior
    # representation only. There is no inferred door, sign or route below.
    for u in (x,X):
        g.quad((u,1.19,z),(u,1.19,Z),(u,5.84,Z),(u,5.84,z),'#a3aaab')
        for j in range(1,7):
            w = z+(Z-z)*j/7
            g.box(u,3.51,w,.026,4.64,.031,'#828d8e')
    g.quad((x,1.19,z),(x,5.84,z),(X,5.84,z),(X,1.19,z),'#a6adad')
    g.quad((x,1.19,Z),(x,5.15,Z),(X,5.15,Z),(X,1.19,Z),'#374a53')
    for j in range(1,18):
        u = x+(X-x)*j/18
        g.box(u,3.17,Z-.052,.062,3.99,.102,SILL)
    for y in (1.39,4.36):
        g.box(0,y,Z-.092,X-x+.023,.114,.10,SILL)
    for u in (-3.70,3.70):
        g.box(u,3.174,Z-.33,.55,3.97,.682,'#d2d6d3')
    g.box(0,5.497,Z-.27,X-x+.033,.714,.576,'#969fa2')
    for j in range(-4,5):
        g.flat(j*2.28,(z+Z)/2,.039,Z-z,1.202,'#929a9d')
    for i in range(1,6):
        g.flat(0,z+i*(Z-z)/6,X-x,.032,1.206,'#929a9d')


def _approach(g):
    # Meet the road edge with a shallow bevel. The flanking beds start
    # behind the coloured paving, the grid is confined to its middle.
    g.box(0,.109,-221.84,68,.322,4.08,'#b8a18c')
    g.quad((-34,.104,-224.21),(-34,LOW,-223.88),
           (34,LOW,-223.88),(34,.104,-224.21),'#bdb8ac')
    for j in range(-9,10):
        g.flat(j*1.82,-221.84,.151,4.08,.281,'#655c54')
    for w in (-223.57,-221.82,-220.07):
        g.flat(0,w,32.92,.163,.286,'#655c54')
    for side in (-1,1):
        g.flat(16.57*side,-221.84,.212,4.08,.284,WHITE)
        g.flat(17.85*side,-220.36,2.77,1.12,.291,STONE)
        # Taper the narrow paving up to the existing stone slab at y=1.19.
        # The lower return outside the bank stops at the flanking apron.
        w = -213.76 if side<0 else -205.19
        a,b = side*18.848,side*20.74
        for z,h,Z,H in ((TOE,LOW,w,1.126),(w,1.126,-202.641,1.19)):
            g.quad((a,h,z),(a,H,Z),(b,H,Z),(b,h,z),'#b4a18e')
        a,b = sorted((side*29.61,side*34))
        g.tile((a,TOE,b,w),LOW,'#a5a399')
        for u in (side*29.78,side*33.84):
            g.box(u,.532,(w+TOE)*.5,.295,1.10,w-TOE+.022,WHITE)


def _north_stairs(g):
    # The central blocks span three of the shallow side treads. Draw only
    # exposed surfaces. At the rest there is a real uninterrupted level run.
    rest = 2.10
    flight = (LAND-TOE-rest)/2
    pitch, rise = flight/18, (HIGH-LOW)/36
    mid = (LOW+HIGH)*.5
    g.tile((-15.85,TOE+flight,15.85,TOE+flight+rest),mid,STONE)
    for u in (-12,-8,-4,0,4,8,12):
        g.flat(u,(TOE+LAND)/2,.035,rest,mid+.012,JOINT)
    for d in (-1,1):
        u = d*15.85
        g.quad((u,.19,TOE+flight),(u,mid,TOE+flight),
               (u,mid,TOE+flight+rest),(u,.19,TOE+flight+rest),RISER)
    for start,level in ((TOE,LOW),(TOE+flight+rest,mid)):
        for i in range(18):
            z = start+pitch*i
            y = level+rise*(i+1)
            centre = level+3*rise*(1+i//3)
            for side in (-1,1):
                a,b = 1.85*side,15.85*side
                g.quad((a,y-rise,z),(b,y-rise,z),(b,y,z),(a,y,z),RISER)
                g.tile((min(a,b),z,max(a,b),z+pitch),y,STONE)
                g.flat(8.85*side,z+.041,14,.059,y+.009,SILL)
                g.quad((b,.19,z),(b,y,z),(b,y,z+pitch),(b,.19,z+pitch),RISER)
                if centre-y>.01:
                    g.quad((a,y,z),(a,y,z+pitch),(a,centre,z+pitch),(a,centre,z),JOINT)
            if not i%3:
                g.tile((-1.85,z,1.85,z+pitch*3),centre,WHITE)
                g.quad((-1.85,centre-rise*3,z),(1.85,centre-rise*3,z),
                       (1.85,centre,z),(-1.85,centre,z),'#abb1b5')
                for u in (-.92,0,.92):
                    g.flat(u,z+pitch*1.5,.021,pitch*3,centre+.011,JOINT)
                g.flat(0,z+.049,3.70,.079,centre+.01,'#878f92')
    for side in (-1,1):
        # Topsoil and existing east flower crowns are retained at their
        # original elevations. Seat the stone bases *into* the new treads.
        for i in range(8):
            y = .26+5.955*(4*i+3)/32
            z = -218.3+i*3
            u = 14.6*side
            g.box(u,y+.038,z,1.171,.958,1.843,WHITE)
            for a in (-.236,.236):
                g.flat(u+a,z-.807,.02,.23,y+.527,JOINT)
            if side<0:
                for j in range(8):
                    g.box(u+((j%2)-.5)*.446,y+.744+.022*cos(j+i),
                          z+(j//2-1.5)*.319,.367,.135,.27,
                          ('#aa405a','#8ba646','#ce6675','#aaab45')[(j+i)%4])


def _escalator(g,d):
    x = d*17.35
    n = 40
    z0,z1 = TOE+.52,LAND-.68
    dz,dy = (z1-z0)/n,(HIGH-LOW)/n
    for i in range(n):
        z = z0+i*dz
        y = LOW+(i+1)*dy
        g.tile((x-1.155,z,x+1.155,z+dz),y,DARK)
        g.quad((x-1.155,y-dy,z),(x+1.155,y-dy,z),
               (x+1.155,y,z),(x-1.155,y,z),'#242e33')
        g.flat(x,z+.032,2.31,.047,y+.012,'#9aa4a4')
    for w,W,y in ((TOE,z0,LOW),(z1,LAND,HIGH)):
        g.tile((x-1.5,w,x+1.5,W),y,SILL)
    for k in (-1,1):
        a,b = x+k*1.155,x+k*1.50
        g.quad((a,LOW+.184,z0),(b,LOW+.184,z0),
               (b,HIGH+.184,z1),(a,HIGH+.184,z1),STEEL)
        for u in (a,b if k==d else b+.023*d):
            g.quad((u,.18,z0),(u,LOW+.184,z0),(u,HIGH+.184,z1),(u,.18,z1),SILL)
        u = (a+b)*.5
        g.quad((u,LOW+.17,z0),(u,HIGH+.17,z1),
               (u,HIGH+.988,z1),(u,LOW+.988,z0),GLASS)
        g.beam((u,LOW+.26,z0),(u,HIGH+.26,z1),.164,.199,STEEL)
        g.beam((u,LOW+1.014,z0),(u,HIGH+1.014,z1),.145,.114,'#263238')
        # Rounded return of each belt above the comb plate.
        for y,w,s in ((LOW,z0,-1),(HIGH,z1,1)):
            arc = [(0,1.014),(.31,1.014),(.55,.91),(.65,.68),(.56,.46),(.31,.37),(0,.37)]
            for (p,h),(q,H) in zip(arc,arc[1:]):
                g.beam((u,y+h,w+s*p),(u,y+H,w+s*q),.144,.11,'#263238')
            g.box(u,y+.185,w+s*.24,.335,.414,.507,SILL)
            g.quad((u,y+.385,w),(u,y+.385,w+s*.46),
                   (u,y+.957,w+s*.46),(u,y+.957,w),GLASS)
        g.quad((a,LOW,z0),(b,LOW,z0),(b,LOW+.184,z0),(a,LOW+.184,z0),SILL)
        g.quad((a,HIGH,z1),(b,HIGH,z1),(b,HIGH+.184,z1),(a,HIGH+.184,z1),SILL)
    # Close the shallow landings at the ends of the exposed side trim.
    for a,b,y,Y in ((TOE,z0,LOW,LOW),(z1,LAND,HIGH,HIGH)):
        u = x+d*1.50
        g.quad((u,.18,a),(u,y,a),(u,Y,b),(u,.18,b),SILL)


def _bank(g,d):
    # Both slopes meet the same forecourt. Their top edges cannot share a
    # single z datum: the west and east wings have different setbacks.
    z, Z = -221.17, (-192.63 if d<0 else -184.06)
    y, Y = .49, 7.8
    a,b = d*20.74,d*29.61
    for lo,hi,colour in ((a,a+.4*d,WHITE),(a+.4*d,b-.4*d,'#769343'),
                         (b-.4*d,b,WHITE)):
        g.quad((lo,y,z),(lo,Y,Z),(hi,Y,Z),(hi,y,z),colour)
    # Cut each cheek at the retained end coping instead of tracing a
    # second plane over its exposed white end face.
    finish = Z-.17
    h = Y-.17*(Y-y)/(Z-z)
    for u in (a,b):
        g.quad((u,.115,z),(u,y,z),(u,h,finish),(u,.115,finish),'#c6c8c6')
        g.quad((u,.115,finish),(u,7.58,finish),(u,7.58,Z),(u,.115,Z),'#c6c8c6')
    g.quad((a,.27,z),(a,y,z),(b,y,z),(b,.27,z),RISER)
    g.box((a+b)*.5,y-.011,z,8.874,.122,.196,WHITE)
    for u in (a-d*.013,b+d*.013):
        for j in range(1,11):
            h = y+j*.673
            w = z+(h-y+.066)*(Z-z)/(Y-y)
            g.quad((u,h,w),(u,h+.025,w),(u,h+.025,Z),(u,h,Z),JOINT)
        n = round((Z-z)/2.32)
        for i in range(1,n):
            w = z+i*(Z-z)/n
            h = y+(Y-y)*i/n-.073
            g.quad((u,.27,w),(u,h,w),(u,h,w+.023),(u,.27,w+.023),JOINT)


def _court_stair(g,front,d):
    # +d points outwards toward C5. The existing foredeck ends at 'front',
    # so no tread or new central landing is left inside the old deck.
    y, Y = 1.19,5.185
    m = (y+Y)*.5
    back,face = front+d*.017,front+d*3.852
    r = 4.55
    g.tile((-r,min(front,face),r,max(front,face)),Y,STONE)
    g.tile((-r,min(front,face),r,max(front,face)),Y-.625,'#a7aeae')
    g.quad((-r,Y-.625,face),(r,Y-.625,face),(r,Y-.022,face),(-r,Y-.022,face),WHITE)
    g.quad((-r,Y-.625,front),(r,Y-.625,front),
           (r,4.885,front),(-r,4.885,front),'#a7aeae')
    lip = face-d*.097
    g.box(0,Y+.082,lip,2*r,.208,.194,WHITE)
    _guard(g,(-r,Y,lip),(r,Y,lip),base=.245,top=1.176)
    for s in (-1,1):
        # Two flights separated by a genuine horizontal half landing, the
        # rake changes at its two ends. The narrow middle rail follows it.
        runs = ((15.,10.58,y,m,12),(10.58,8.97,m,m,1),(8.97,r,m,Y,12))
        for A,B,h,H,count in runs:
            x,X = s*A,s*B
            for j in range(count):
                a = x+(X-x)*j/count
                b = x+(X-x)*(j+1)/count
                v = h+(H-h)*j/count
                V = h+(H-h)*(j+1)/count
                g.tile((min(a,b),min(back,face),max(a,b),max(back,face)),V,'#bcbfbc')
                if count>1:
                    b0,f0 = back+.194*d,face-.194*d
                    g.quad((a,v,b0),(a,v,f0),(a,V,f0),(a,V,b0),'#929d9f')
                    g.flat(a-s*.036,(back+face)/2,.048,3.61,V+.009,SILL)
            g.quad((x,h-.625,back),(x,h-.625,face),
                   (X,H-.625,face),(X,H-.625,back),'#a7aeae')
            for z,k in ((back,d),(face,-d)):
                # Unbroken pale folded stringers. Rake, rest and rake use
                # identical end profiles so there is no gap at the folds.
                w = z+.194*k
                for u in (z,w):
                    g.quad((x,h-.625,u),(X,H-.625,u),
                           (X,H+.186,u),(x,h+.186,u),WHITE)
                g.quad((x,h+.186,z),(x,h+.186,w),(X,H+.186,w),(X,H+.186,z),WHITE)
                _guard(g,(x,h,(z+w)/2),(X,H,(z+w)/2),
                       base=.245,top=1.176,spacing=1.60)
            mid = (back+face)/2
            g.beam((x,h+1.037,mid),(X,H+1.037,mid),.06,.066,STEEL)
            for j in range(3 if count>1 else 1):
                t = j/3
                g.box(x+(X-x)*t,h+(H-h)*t+.526,mid,.046,1.046,.046,STEEL)
        for z,k in ((back,d),(face,-d)):
            w = z+.194*k
            g.quad((15*s,y,z),(15*s,y,w),(15*s,y+.186,w),(15*s,y+.186,z),WHITE)
        g.box(r*s,Y+.526,(back+face)/2,.046,1.046,.046,STEEL)
        # The existing ledge runs the full width of the bridge, behind the
        # stairs. Keep the underpass open, with piers at the resting points.
        _guard(g,(s*(r+.1),Y,front-.16*d),(s*20.41,Y,front-.16*d),top=1.115)
        for x,h in ((9.78*s,m),(4.26*s,Y)):
            for offset in (.455,3.4):
                height = h-.621-y+.018
                g.box(x,y-.018+height/2,front+offset*d,.403,height,.383,'#c3c6c5')


def build(site):
    if site.key!='hangzhou':
        return []
    _strip(site)
    g = site.static
    g.begin('hz-forum-north-well')
    _north_deck(g)
    g.begin('hz-forum-north-stairs')
    _approach(g)
    _north_stairs(g)
    for side in (-1,1):
        _escalator(g,side)
        _bank(g,side)
    g.begin('hz-forum-c6-c7-stairs')
    _court_stair(g,-56.25,1)
    g.begin('hz-forum-c3-c4-stairs')
    _court_stair(g,66.05,-1)
    site.notes.append(dict(section='Hangzhou | C8 C9 approach and C5 courts',
                           evidence='evidence/observed-forum.json',
                           wellXZ=list(WELL),groundY=1.19,deckY=HIGH,
                           frontFlights=[18,18],confirmedPublicDoors=[]))
    return _views()


def _views():
    def near(key,code,title,eye,target,description,fov,aspect,source):
        return dict(id=key,code='refine-obs-forum-'+code,title=title,
                    eye=eye,target=target,description=description,fov=fov,
                    aspect=aspect,url=VR,sourceTitle='北航招生网 · '+source)
    north = '北区食堂航拍回望北立面'
    lake = '涟漪园向西望向北区连廊'
    return [
        near('HZ-CN-N','north','北广场 · 两翼之间的大台阶',
             [0,20.55,-253.70],[0,7.36,-189.23],
             '从北广场向南看，左边是医疗中心，右边是音乐厅。两侧草坡夹着扶梯和花箱，宽台阶在中间的平台处分成上下两段。',
             51,1.58,north),
        near('HZ-CN-N','well','玻璃大厅前的下沉空间',
             [14.83,16.25,-197.32],[0,4.05,-183.01],
             '沿大台阶上方的平台看向玻璃大厅，栏杆围着一个长方形开口。朝向大厅的一边能看见浅色立柱和一道深色窗带。',
             54,1.46,north),
        near('HZ-CN-N','bank','东侧草坡与扶梯',
             [10.93,4.01,-226.55],[18.51,3.76,-208.41],
             '医疗中心一侧的草坡沿浅色石墙落到广场边。花箱随着台阶逐级升高，扶梯在石墙和花箱之间。',
             53,1.38,'北区食堂航拍望向医疗中心'),
        near('HZ-CN-S','north-court','北区 · 玻璃连廊下的双梯',
             [9.08,5.52,-32.07],[-.81,6.47,-55.64],
             '从科教美育中心向北看，教学三号楼和四号楼之间有一座玻璃连廊。两边的楼梯在高处会合，平台下方可以望见后排立柱。',
             57,1.49,lake),
        near('HZ-CN-S','landing','北区 · 梯段中间的休息平台',
             [17.41,3.07,-44.65],[8.74,3.74,-53.02],
             '在涟漪园一侧看，浅色梯梁升到半层后转为水平，再沿上段楼梯抬高。栏杆也在这里折转，平台下面有短柱。',
             51,1.31,lake),
        near('HZ-CS-N','south-court','南区 · 向着中庭的楼梯',
             [-12.22,5.11,41.0],[.22,5.90,65.03],
             '从科教美育中心南侧回看，教学一号楼和二号楼之间的两列楼梯通向中间的平台。玻璃栏杆下面能看见连续的白色折线。',
             53,1.47,'科教美育中心东南转角望向南区'),
    ]


def catalog(byid,add,ref,pose):
    for key,aliases,change,facade,limits,refs in (
            ('HZ-CN-N',['北广场大台阶','北区玻璃大厅前平台'],
             '在原平台中部留出下沉空间，按实景分开两段台阶，延长两侧草坡，补平台栏杆、扶梯和花箱。',
             '北区大檐下，双排花箱和扶梯沿台阶上升。上方平台中间有一处长方形开口，后方是通高玻璃大厅。',
             '开口位置、下层窗带和台阶数由航拍估计。下层功能和具体出入口未核实。',
             ('HZ.C8','HZ.C9','HZ.SN')),
            ('HZ-CN-S',['北区中庭双梯','教学三号楼与四号楼之间的楼梯'],
             '补上中间休息平台、折线梯梁、栏杆和梯下短柱，保留原架空连廊。',
             'C6 与 C7 之间的楼梯分两段爬升，两侧在上方汇合，玻璃连廊下方架空。',
             '涟漪园一侧能看清平台和梯梁，另一侧部分被树遮挡。梯宽和级数按画面与现有高差估计。',
             ('HZ.C6',)),
            ('HZ-CS-N',['南区中庭双梯','教学一号楼与二号楼之间的楼梯'],
             '按科教美育中心一侧的斜视调整梯段与休息平台，补浅色梯梁和玻璃栏杆。',
             '南区玻璃连廊面向科教美育中心，双侧阶梯在中央平台汇合。',
             '照片可辨白色折线和中央平台。远侧栏杆、梯下支撑和踏步细节参照北区相似楼梯估计。',
             ('HZ.C5b',))):
        row = byid[key]
        if not row.get('view'):
            v = next(a for a in _views() if a['id']==key)
            row.update(view=[v['target'],v['eye']],
                       siteLens=dict(fov=v['fov'],aspect=v['aspect']))
        row.update(geometryUpdated=True,facade=facade,review=facade,work=change,
                   latestChange=change,limits=limits+'仅供辨认外观，未核实通行条件。')
        row['sourceIds'] = list(dict.fromkeys([*row.get('sourceIds',[]),*refs]))
        row['aliases'] = list(dict.fromkeys([*row.get('aliases',[]),*aliases]))
