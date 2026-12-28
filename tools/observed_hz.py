"""Hangzhou core, registered against the architect's and engineer's photographs.

Geometry in V5 metres, y up and z south. The slots replace the *solid* parts
of the old 33 cable-bearing blades only. Keep the original cable paths and
their edges, the through-glazing, the core roofs and the two real tree pools.
See evidence/observed-hz.json for photo keys and limits of the reconstruction.
"""
from math import cos, pi, sin

import numpy as np
from shapely.geometry import Point, Polygon, box as rect
from sitekit import parts, tri
from refine_hz import SBP, _DEPTH, _LIGHTS, _top
from entry_hz import HENN


ROOF = 'Central_Canopy_HZ_observed'
PAIRS = tuple((j-8.5)*8.4 for j in range(18))
EAST = 58.5, -12.2
WEST = -67.3, -9.5


def _old_blades(mat, v, lo, hi, mid):
    # 61 = aluminium blade stock, 64 = old rectangular saddle blocks.
    # 62 (vertical panel seams) and 65 (36 stainless stays) are untouched.
    r = 78.032 if mat == 61 else 71.793
    return ((lo[:, 0] >= -r) & (hi[:, 0] <= r) &
            (lo[:, 2] > -67.03) & (hi[:, 2] < 67.03) &
            (lo[:, 1] > 27.057) & (hi[:, 1] < 31.5))


def _blades(g):
    # Extrude the open U profile on both faces. Cable centre lines are
    # at x ± 0.20 m, y -0.682 m. Even at the steepest, widest blade the
    # cable clears the low return flange. The inherited underside plates
    # remain at y -0.957. Never close these gaps with a second full face.
    profile = np.array([[-.39,-.013],[-.315,-.013],[-.315,-.853],[.315,-.853],
                        [.315,-.013],[.39,-.013],[.39,-.94],[-.39,-.94]])
    cap = np.array([[0,1,2],[0,2,7],[7,2,3],[7,3,6],[6,3,4],[6,4,5]])
    # Omit the two coincident, buried outside cheek faces where a panel
    # butts against the U. A small return lip is made separately below.
    wall = []
    for j in (0,1,2,3,4,6):
        wall.extend([[j,j+8,j+9], [j,j+9,j+1]])
    faces = np.vstack((cap, cap[:, ::-1]+8, wall))
    slots = np.vstack([profile + [x,0] for x in PAIRS])
    spans = list(zip([-78.03] + [x+.39 for x in PAIRS],
                     [x-.39 for x in PAIRS] + [78.03]))
    for i in range(-16,17):
        z = 4.12*i
        y, half = _top(z), _DEPTH[abs(i)]/2
        for left,right in spans:
            g.box((left+right)/2, y-.47, z, right-left, .94, half*2, '#cfd4d7')
        # Use one batch per blade, sharing slot profiles across the 18 pairs.
        xy = slots + [0,y]
        f = np.c_[xy, np.full(len(xy),z-half-.036)].reshape(-1,8,3)
        b = np.c_[xy, np.full(len(xy),z+half+.036)].reshape(-1,8,3)
        g.raw(np.concatenate((f,b),axis=1).reshape(-1,3),
              (faces + np.arange(len(PAIRS))[:,None,None]*16).reshape(-1,3),
              '#a8b4bc')
        for side in (-1,1):
            zz = z + side*half
            wing = np.empty((len(PAIRS)*2,4,3))
            xx = (np.asarray(PAIRS)[:,None]+[-.39,.39]).ravel()
            wing[:,:,0] = xx[:,None]
            wing[:,:,1] = np.array([y-.013,y-.94,y-.94,y-.013])
            wing[:,:,2] = np.array([zz,zz,zz+.036*side,zz+.036*side])
            g.raw(wing.reshape(-1,3),
                  (np.arange(len(xx))[:,None,None]*4+[[0,1,2],[0,2,3]]).reshape(-1,3),
                  '#98a4a9')


def _saddle(g):
    # Short central cradles sit under each pair, not across the sky gap.
    for x in (-.2,.2):
        g.box(x,-.781,0,.151,.152,.228,'#53636e')


def _shoe(g):
    # Local +z points outwards at both ends. The pair passes through the
    # final notch and meets a common end plate before the transfer frame.
    slope = (_top(66.6)-_top(65.92))/.68
    g.box(0,-.693,.697,.578,.361,.105,'#65737b')
    for x in (-.2,.2):
        def p(u):
            return (x,-.682+u*slope,u)
        g.pipe(p(.154),p(.649),.068,'#7e8e97',8)
        g.pipe(p(.18),p(.264),.084,'#495c66',8)
        g.pipe(p(.562),p(.666),.097,'#9ba8af',8)
        g.pipe(p(.73),p(.812),.069,'#566870',6)


def _reveal(g, x, z, X, Z):
    # HENN 06. The existing transverse trusses alternate with single upper
    # rails. Connect the lower chords longitudinally and add end posts,
    # bearing blocks and folded panel joints inside the actual aperture.
    count = round((Z-z)/2.8)
    rows = np.linspace(z,Z,count+1)[1::2]
    rows = rows[rows < Z-.02]
    rails = np.linspace(x,X,5 if X-x>30 else 4)[1:-1]
    for u in rails:
        g.beam((u,_top(z)-1.208,z),(u,_top(Z)-1.208,Z),.119,.106,'#929fa5')
        for j,v in enumerate(rows):
            h = _top(v)
            g.box(u,h-.814,v,.112,.754,.113,'#bfc9cc')
            if j+1 < len(rows):
                q = rows[j+1]
                middle = (v+q)/2
                g.beam((u,h-1.18,v),(u,_top(middle)-.40,middle),.065,.064,'#b0bec5')
                g.beam((u,_top(middle)-.40,middle),(u,_top(q)-1.18,q),.065,.064,'#a8b7bf')
    for u,side in ((x,1),(X,-1)):
        # Split the seam into the two visible portions around the side rail.
        g.beam((u+side*.014,_top(z)-.731,z),(u+side*.014,_top(Z)-.731,Z),
               .031,.032,'#8b9ca3')
        for v in np.linspace(z,Z,count+1)[1:-1]:
            g.box(u+side*.013,_top(v)-.966,v,.034,.719,.031,'#899ba5')
        for v in rows:
            g.box(u+side*.102,_top(v)-1.211,v,.221,.186,.259,'#a3b0b7')
    for v,side in ((z,1),(Z,-1)):
        for u in np.linspace(x,X,round((X-x)/2.8)+1)[1:-1]:
            g.box(u,_top(v)-.958,v+side*.012,.032,.712,.028,'#8b999f')


def _eaves(g):
    for grid in _LIGHTS:
        _reveal(g, *(v*4.2+e for v,e in zip(grid,(.16,.16,-.16,-.16))))
    # Follow the same faceted (not analytic) soffit as the fascia between
    # x = 78 and 84. The cross joints and the dark clips are in V4.
    zs = sorted([-79.8,-66.6,66.6,79.8]+[i*4.12 for i in range(-19,20)])
    for side in (-1,1):
        for u in (80.,82.):
            off = -1.34 + .215*(u-78)/6 - .016
            for v,q in zip(zs,zs[1:]):
                a,b = side*u-.016,side*u+.016
                g.quad((a,_top(v)+off,v),(a,_top(q)+off,q),
                       (b,_top(q)+off,q),(b,_top(v)+off,v),'#8d999e')
        for i in range(-19,20):
            v = 4.12*i
            half = _DEPTH[abs(i)]/2
            # End return enclosing the last 18 cm of each blade. No new
            # face on the upper skin or on the inboard edge of the eave.
            for sign in (-1,1):
                g.box(side*77.884,_top(v)-.521,v+sign*(half+.046),
                      .216,.696,.093,'#a9b5bc')
            g.box(side*77.867,_top(v)-.977,v,.259,.097,2*half+.136,'#8a9da6')


def _bearings(g):
    # The dark towers already have 0.86 x 0.82 m posts up to the soffit.
    # Keep these shoes with the building when the main canopy is hidden.
    g.begin('hz-observed-core-bearings')
    for side in (-1,1):
        for sign,base in ((-1,32.6),(1,33.3)):
            for x in (side*29.4,side*75.6):
                for v in (138.6,155.4,180.6):
                    z = sign*v
                    h = _top(z)-1.34
                    g.box(x,base+.128,z,1.36,.274,1.246,'#627077')
                    g.box(x,base+.332,z,1.063,.145,.999,'#4e5b62')
                    g.box(x,h-.173,z,1.16,.237,1.034,'#535f66')
                    g.box(x,h-.083,z,1.291,.095,1.185,'#80909a')
                    for a in (-1,1):
                        g.box(x+a*.496,h-.416,z,.139,.329,.681,'#78858a')
                        g.pipe((x+a*.53,h-.414,z),(x+a*.624,h-.414,z),
                               .101,'#52616b',6)
            for v,q in ((138.6,155.4),(155.4,180.6)):
                g.box(side*75.6,base+.623,sign*(v+q)/2,.598,.533,q-v-.81,'#48565d')
                g.box(side*75.6,base+.905,sign*(v+q)/2,.647,.049,q-v-.813,'#758187')


def _canopy(s):
    s.edit({61,64},_old_blades,'hz-observed-open-saddles')
    def roof(g):
        _blades(g)
        _eaves(g)
    s.kit(ROOF,roof)
    s.place(ROOF,0,0,0)
    s.kit(ROOF+'_cradle',_saddle)
    s.kit(ROOF+'_socket',_shoe)
    for i in range(-16,17):
        z = 4.12*i
        for x in PAIRS:
            s.place(ROOF+'_cradle',x,_top(z),z)
            if abs(i)==16:
                s.place(ROOF+'_socket',x,_top(z),z,0 if i>0 else pi)
    _bearings(s.static)


def _old_discs(mat, v, lo, hi, mid):
    # V4 had two additional blue discs under flat annuli. The two true
    # planted mirror pools use other centres and an independent material.
    h = {17:.6, 18:.65, 20:.6, 24:.38}[mat]
    mask = np.zeros(len(v),dtype=bool)
    for (x,z),r in ((EAST,9.303),(WEST,10.003)):
        mask |= ((lo[:,0]>=x-r) & (hi[:,0]<=x+r) &
                 (lo[:,2]>=z-r) & (hi[:,2]<=z+r))
    return mask & (abs(lo[:,1]-h)<.002) & (abs(hi[:,1]-h)<.002)


def _profile(g, centre, section, colours, a=0., b=2*pi, n=80):
    # Section is ordered from the inner rim outwards, including vertical
    # faces and bevels. All courses use identical angular subdivisions.
    x,z = centre
    angle = np.linspace(a,b,n+1)
    lines = [np.c_[x+r*np.cos(angle),np.full(n+1,h),z+r*np.sin(angle)]
             for r,h in section]
    f = (np.arange(n)[:,None]+[0,1,n+2,0,n+2,n+1]).reshape(-1,3)
    for lo,hi,colour in zip(lines[:-1],lines[1:],colours,strict=True):
        g.raw(np.vstack((lo,hi)),f,colour)
    return lines


def _east_court(s):
    g = s.static
    x,z = EAST
    g.begin('hz-observed-C5-east-seat')
    # The opening faces the steps, towards +z. Keep both the access and
    # the centre paved and dry. The gravel is on the outside of the lawn.
    a,b = pi/2+.578, 2.5*pi-.578
    g.disk(x,z,6.365,.369,'#c8c8c4',80)
    for r in (1.056,2.089,3.122,4.155,5.188):
        g.arc(x,z,r,.379,.023,'#b2b3ae',n=80)
    for t in np.arange(24)*pi/12:
        g.stroke(x+3.14*cos(t),z+3.14*sin(t),x+5.915*cos(t),z+5.915*sin(t),
                 .387,.019,'#b9b9b4')
    g.arc(x,z,5.89,.383,.107,'#7b8385',a,b,80)
    lawn = [(6.536,.41),(7.137,.484),(7.882,.455),(8.598,.385),
            (8.631,.361),(9.596,.361),(9.714,.365),(9.714,.334)]
    rows = _profile(g,EAST,lawn,['#809b4c','#8ba755','#86a452',
                                '#51623c','#515659','#8b9091','#6f7578'],a,b)
    for i in (0,-1):
        for line,other in zip(rows[:3],rows[1:4]):
            u,h,v = line[i]
            U,H,V = other[i]
            g.quad((u,.34,v),(u,h,v),(U,H,V),(U,.34,V),'#778e46')
    # Flush threshold across the opening and a bullnose on either end.
    g.arc(x,z,6.216,.378,.474,'#9da3a3',b,a+2*pi,21)
    g.arc(x,z,6.613,.371,.102,'#646f76',b,a+2*pi,21)
    seat = [(5.995,.351),(5.995,.926),(6.041,.982),
            (6.546,.982),(6.601,.926),(6.601,.346)]
    body = _profile(g,EAST,seat,['#e0e1dc','#f7f7f3','#f6f6f1',
                                '#edefea','#ebeee9'],a,b)
    for i in (0,-1):
        g.raw([line[i] for line in body],
              [[0,1,2],[0,2,3],[0,3,4],[0,4,5]],'#e1e6e5')
    for t in np.linspace(a,b,22)[1:-1]:
        g.stroke(x+6.044*cos(t),z+6.044*sin(t),x+6.544*cos(t),z+6.544*sin(t),
                 .989,.019,'#bec3c2')
    for dx in (-3.54,3.54):
        # Low cut shrubs around a raised core, with live leaves in the web viewer.
        u,v = x+dx,z-6.671
        for j in range(6):
            t = 2*pi*j/6+dx
            X,Z = u+.594*cos(t),v+.601*sin(t)
            g.pipe((u,.391,v),(X,1.14,Z),.054,'#614d41',6)
            s.place('Privet',X,.698,Z,t,1.91+.112*sin(11*t))
        s.place('Privet',u,1.028,v,dx,2.271)


def _west_court(s):
    g = s.static
    # The west-facing oblique view resolves the central object as a tree.
    # Keep a low planted centre and leave the outer stone rings walkable.
    x,z = WEST
    g.begin('hz-observed-C5-west-tree')
    g.disk(x,z,3.903,.41,'#718844',80)
    courses = [(3.903,.41),(3.98,.477),(4.097,.477),(4.127,.375),
               (6.66,.375),(6.973,.375),(8.15,.375),(8.686,.375),
               (9.44,.375),(9.946,.375),(9.946,.337)]
    _profile(g,WEST,courses,['#56643e','#82878a','#667279','#d2d2cc',
                            '#818b8f','#c6c7c0','#acada7','#dfdfd7',
                            '#a4a7a7','#777f82'])
    for r in (4.756,5.39,6.024,7.561,9.09):
        g.arc(x,z,r,.384,.022,'#989e9d',n=80)
    for t in np.arange(40)*pi/20:
        g.stroke(x+4.156*cos(t),z+4.156*sin(t),x+9.899*cos(t),z+9.899*sin(t),
                 .391,.019,'#a2a7a4')
    g.disk(x,z,.92,.419,'#6b5b46',18)
    s.place('Way tree',x,.398,z,.215,.973)
    for k in range(27):
        u = k*2.39996
        r = 1.141+2.47*(k%8)/7
        s.place('Tuft',x+r*cos(u),.398,z+r*sin(u),u,.292+.114*cos(5*u))


def _old_apron(mat, v, lo, hi, mid):
    # Four original faces only. Step boxes end at x=43.87 and the
    # balustrades at x=43.1. The real entrance, pots and stairs remain.
    return ((abs(lo[:,0]-43.87)<.002) & (abs(hi[:,0]-49.)<.002) &
            (lo[:,2]>-3.303) & (hi[:,2]<23.303) &
            (abs(lo[:,1]-.36)<.002) & (abs(hi[:,1]-1.52)<.002))


def _pave(g, shape, plane, colour, lift=0.):
    # Clip the pattern in plan, then lift every vertex on its own facet.
    # The broad inlays partition the floor instead of floating above it.
    A,B,C = plane
    for p in parts(shape):
        v,f = tri(p)
        g.raw(np.c_[v[:,0], A*v[:,0]+B*v[:,1]+C+lift, v[:,1]], f[:,::-1], colour)


def _apron(g):
    # Bridge a model datum change over a wider landing. The real C5 entry
    # is recessed. The original global terrain cannot be lowered locally.
    g.begin('hz-observed-C5-apron')
    lo,hi = .371,1.52
    edge,start,turn,end = 43.87,45.11,50.23,67.86
    north,south = -3.3,23.3
    p,q,r = (start,north),(turn,north),(end,1.56)
    u,t,w = (start,south),(turn,south),(end,18.44)
    slope = (lo-hi)/(end-start)
    zones = [(rect(edge,north,start,south),(0,0,hi)),
             (Polygon([p,r,w,u]),(slope,0,hi-slope*start))]
    for a,b,c in ((p,q,r),(u,t,w)):
        plane = np.linalg.solve([[x,z,1] for x,z in (a,b,c)],[hi,lo,lo])
        zones.append((Polygon([a,b,c]),plane))
        zones.append((Polygon([b,(end,b[1]),c]),(0,0,lo)))
        # Continue the two retaining walls for the short flat lip only.
        v = a[1]
        g.quad((edge,.338,v),(edge,hi,v),(start,hi,v),(start,.338,v),'#808a8e')
        g.raw([(start,.338,v),(start,hi,v),(turn,lo,v),(turn,.338,v)],
              [[0,1,2],[0,2,3]],'#889196')
        g.quad((turn,.338,v),(turn,lo,v),(end,lo,v),(end,.338,v),'#91999a')
    g.quad((end,.338,north),(end,lo,north),(end,lo,south),(end,.338,south),'#929a9a')
    # The photographed rings continue out from the eastern stair. Fit
    # their centre between the west stair edge and the white seating.
    centre = Point(50.94,10.)
    rings = [(10.13,'#c3c5c5'),(10.511,'#81898f'),(11.76,'#dadad4'),
             (12.158,'#868d90'),(13.121,'#b7b9b8'),(14.545,'#deded7')]
    discs = [(centre.buffer(radius,quad_segs=32),col) for radius,col in rings]
    courses = [rect(x-.009,north,x+.009,south)
               for x in np.arange(edge+1.21,end-.06,1.21)]
    joints = [rect(edge,z-.01,end,z+.01)
              for z in np.arange(north+1.33,south-.03,1.33)]
    for face,plane in zones:
        left = face
        for disc,col in discs:
            _pave(g,left.intersection(disc),plane,col)
            left = left.difference(disc)
        _pave(g,left,plane,'#c0c2c1')
        for line in courses:
            _pave(g,line.intersection(face),plane,'#adafac',.008)
        for line in joints:
            _pave(g,line.intersection(face),plane,'#a6a9a9',.013)


def _service(s):
    # The yellow bay crosses the south lane opposite the end of the
    # balustrade. Retain the existing kerb lines and the remaining dashes.
    def dash(mat,v,lo,hi,mid):
        return ((lo[:,0]>37.98) & (hi[:,0]<46.23) &
                (lo[:,2]>37.574) & (hi[:,2]<37.666) &
                (abs(lo[:,1]-.496)<.002) & (abs(hi[:,1]-.496)<.002))
    s.edit({70},dash,'hz-observed-C5-south-marking')
    g = s.static
    g.begin('hz-observed-C5-south-marking')
    for x in (37.34,46.65):
        g.flat(x,37.62,.153,7.271,.499,'#dfb347')
    # Short dark slots at the lane edge. No invented text or event boards.
    for x in (28.88,52.94):
        g.flat(x,41.507,.849,.238,.493,'#4c5555')
        for i in range(9):
            g.flat(x-.371+.0928*i,41.507,.028,.23,.502,'#808784')


def _court(s):
    g = s.static
    s.edit({17,18,20,24},_old_discs,'hz-observed-C5-dry-courts')
    s.edit({20,21},_old_apron,'hz-observed-C5-short-return')
    _east_court(s)
    _west_court(s)
    _apron(g)
    _service(s)
    for (x,z),r in ((EAST,9.73),(WEST,9.95)):
        s.protect(Point(x,z).buffer(r),'C5 circular court')
    s.protect(rect(43.84,-3.3,67.86,23.3),'C5 stair forecourt')


def build(site):
    if site.key != 'hangzhou':
        return []
    _canopy(site)
    _court(site)

    def view(code, building, title, description, eye, target, fov, url=SBP):
        return dict(id=building, code='refine-obs-hz-'+code, title=title,
                    description=description, eye=eye, target=target,
                    sourceTitle=('HENN · 杭州国际校园建筑实景' if url == HENN else
                                 'sbp · 杭州国际校园结构与中庭航拍'),
                    fov=fov, aspect=1.24, url=url)
    return [
        view('saddle','ROOF','横板上的双索槽',
             '两根钢索从横板的开口穿过。槽底的短托与两侧折边按中庭近照估算。',
             [-3.675,29.02,2.735],[-4.2,27.29,0],49,HENN),
        view('end','ROOF','南端收索处',
             '从上方看向最后一道带索横板，钢索在端部汇入接头。接头外形与位置为示意。',
             [4.66,33.54,63.19],[4.2,30.96,66.46],44),
        view('well','ROOF','南侧天窗下的桁架',
             '从楼顶仰望，纵梁把相邻横架连起来，斜杆间留着透光的空隙。细杆和支座按照片近似。',
             [-44.06,35.47,142.81],[-54.56,39.61,151.12],50,HENN),
        view('forecourt','C5','科教美育中心前庭',
             '从东南侧看，台阶前的弧形石带呼应北侧的白色座墙。为衔接现有场地，平台向外缓降。',
             [64.9,14.81,34.21],[45.02,1.31,9.58],48),
        view('axis','C5','从南侧车道望向中庭',
             '沿黄线向北看，左侧是下沉展厅入口，前方的树池和开口座墙分列在广场两侧。',
             [49.85,5.02,42.94],[48.24,9.25,-7.93],58),
        view('seat','HZ-RIPPLES','东侧白色弧形座墙',
             '座墙朝台阶方向开口，外侧是草坡、修剪过的灌木和深色碎石。左侧圆池里的三株树各有独立树穴。',
             [55.75,3.07,5.11],[58.5,1.22,-12.2],50,HENN),
        view('tree','HZ-RIPPLES','西侧圆形树坛',
             '从西北侧沿着同心石带看向树坛，南面另有一处水池。树高和树冠范围由航片估算。',
             [-76.07,4.93,-24.73],[-67.3,2.55,-9.5],54),
    ]
