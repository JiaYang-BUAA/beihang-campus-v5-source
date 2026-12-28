"""Local V5 updates from sbp aerials and BUAA's north-campus panoramas.

All distances are in the existing Hangzhou scene. See evidence/refine-hz.json
for source image keys, inferred dimensions and limits of the reconstruction.
"""
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, box as rect

SBP = 'https://www.sbp.de/en/project/hangzhou-international-innovation-institute/'
VR = 'https://www.720yun.com/vr/b9ejzgwnvv6?s=15110397'
CANOPY = 'Central_Canopy_HZ_detail'

# Existing roof apertures. In R2 the low deck and the four outer corner
# supports already exist. R1/R3 had a flush opaque cap below the grilles.
WELLS = (
    ('R1-a', -153., 97., -128., 127.),
    ('R1-b', -256., 174., -229., 202.),
    ('R2-a', -157.271, -121.656, -130.729, -90.839),
    ('R2-b', -257.557, -193.629, -231.014, -164.527),
    ('R3-a', 132., -99., 157., -65.),
    ('R3-b', 232., -169., 258., -138.),
    ('R3-c', 234., -99., 258., -65.),
)
# building number, west face, north/south limits, landing exit along z,
# elevation of the white frame.
ENDS = ((9, 15., -321., -301., 1, 15.77),
        (11, 15.429, -385.146, -365.439, -1, 12.696),
        (13, 15.429, -452.836, -434.843, -1, 15.84))


def _cut_wells(s):
    """Clip just the affected triangles of the old continuous roof skin."""
    cuts = sh.union_all([rect(x+.91, z+.91, X-.91, Z-.91)
                         for name,x,z,X,Z in WELLS if not name.startswith('R2')])
    replaced = []
    def select(mat, v, lo, hi, mid):
        remove = np.zeros(len(v), dtype=bool)
        for key,x,z,X,Z in WELLS:
            if key.startswith('R2'):
                if mat == 8:
                    remove |= ((lo[:,0] > x-.15) & (hi[:,0] < X+.15) &
                               (lo[:,2] > z-.12) & (hi[:,2] < Z+.12) &
                               (lo[:,1] > 23.931) & (hi[:,1] < 24.235))
            elif mat == 70:
                remove |= ((lo[:,0] > x-.165) & (hi[:,0] < X+.165) &
                           (lo[:,2] > z-.21) & (hi[:,2] < Z+.21) &
                           (lo[:,1] >= 24.11) & (hi[:,1] < 24.775) &
                           (abs(v[:,:,1]-24.14).max(1) > .006))
        if mat == 70:
            for k in np.flatnonzero(abs(v[:,:,1]-24.14).max(1) < .001):
                face = Polygon(v[k][:,[0,2]])
                if face.intersection(cuts).area > .0001:
                    replaced.append(face)
                    remove[k] = True
        return remove
    s.edit({8,70}, select, 'hz-research-grilles')
    old = sh.union_all(replaced)
    if cuts.difference(old).area > .01:
        raise ValueError('Hangzhou research deck changed. Recheck aperture bounds.')
    # The roof colour is sampled directly from the existing vertex paint.
    s.static.begin('hz-refine-research-cap')
    s.static.poly(old.difference(cuts), 24.14, '#dfdfd7')


def _deck(g, key, x, z, X, Z):
    """Fit one inset. The rings and folded bands are visible in plan.
    They are modelled as low outlines without assigning a use to them.
    """
    g.begin('hz-refine-'+key)
    inset = key.startswith('R2')
    offset = .22 if inset else .91
    a,b,c,d = x+offset, z+offset, X-offset, Z-offset
    w,h,u,t = c-a, d-b, (x+X)/2, (z+Z)/2
    if not inset:
        for A,B,C,D in [(a,b,a,d),(a,d,c,d),(c,d,c,b),(c,b,a,b)]:
            g.quad((A,21.64,B),(C,21.64,D),(C,24.14,D),(A,24.14,B),'#8c979c')
        # Cap the curb and let its side return to the re-cut roof.
        for side in (-1,1):
            g.box(u,24.295,t+side*(h/2+.18),w+1.04,.33,.41,'#c9cfd0')
            g.box(u+side*(w/2+.18),24.294,t,.41,.327,h-.025,'#c9cfd0')

    y = 21.665 if inset else 21.64
    g.flat(u,t,w,h,y,'#655f56' if key.startswith('R3') else '#555c58')
    for i in range(1,9):
        g.flat(a+w*i/9,t,.033,h,y+.014,'#454c4c')
    for j in range(1,11):
        g.flat(u,b+h*j/11,w,.035,y+.018,'#464c4d')
    # Slightly darker perimeter return, and six points on two spine members.
    g.border(u,t,w-.44,h-.44,y+.026,.27,'#858278')
    xi = (a+.34*w, a+.68*w)
    zj = tuple(b+q*h for q in (.19,.48,.77))
    bright = '#d2cdbb'
    bands = []
    def band(points, width=.32):
        line = sh.LineString([(a+w*p, b+h*q) for p,q in points])
        bands.append(line.buffer(width/2,cap_style='flat',join_style='mitre'))
    if key == 'R1-a':
        for sx,xx in enumerate(xi):
            for j,zz in enumerate(zj):
                r = ((1.32,1.52,1.30),(3.12,2.48,1.53))[sx][j]
                g.disk(xx,zz,r-.16,y+.04,'#454d48',22)
                g.arc(xx,zz,r,y+.112,.29,bright,n=24)
        band([(.17,.11),(.17,.56),(.21,.63)])
    elif key.startswith('R2'):
        band([(.2,.10),(.53,.18),(.48,.36),(.57,.54),(.28,.66),(.25,.89),(.39,.94)])
        band([(.92,.11),(.88,.26),(.78,.37),(.86,.63),(.77,.79),(.85,.92)])
        if key == 'R2-a':
            band([(.22,.61),(.21,.84),(.59,.86),(.74,.95)],.24)
    elif key.startswith('R3'):
        band([(.12,.06),(.12,.19),(.34,.19),(.34,.57),(.15,.57),(.15,.91),(.68,.91),(.68,.72)])
        band([(.13,.11),(.86,.11),(.86,.84),(.69,.84)])
        for sx in (0,1):
            col = '#827666' if sx else '#4f554f'
            g.flat(a+w*(.48+.30*sx),b+h*.39,w*.19,h*.28,y+.036,col)
    else:
        band([(.13,.12),(.13,.9),(.58,.9),(.58,.72)])
        band([(.87,.09),(.87,.51),(.8,.51),(.8,.88)])
    g.poly(sh.union_all(bands),y+.093,bright,.082)
    # Tie the columns to the spine and rest all east-west blades upon it.
    bearing = 24.06 if inset else 24.42
    for xx in xi:
        g.box(xx,bearing-.10,t,.235,.21,h+.53,'#b2b7b4')
        for zz in zj:
            if key != 'R1-a':
                g.arc(xx,zz,1.44 if key.startswith('R2') else .71,y+.126,.285,bright,n=16)
            g.post(xx,zz,y-.013,bearing-.17,.315,'#8b958e',8)
            g.post(xx,zz,y+.10,y+.32,.442,'#c0bfb2',8)
    count = round(h/1.67)
    for zz in np.linspace(b+.26,d-.26,count):
        g.box(u,bearing+.122,zz,w+.55,.265,.21,'#dce0db')
    for side in (-1,1):
        g.box(u+side*(w/2+.17),bearing+.098,t,.17,.31,h+.19,'#bac4c7')


# Same roof section, 4.2 m grid, measured blade widths and trim allowance as
# the underlying survey. Avoid another membrane when the user hides the lid.
_LIGHTS = ((-15,29,-9,43), (-15,19,-9,27), (-3,33,3,39), (-3,19,3,29),
           (9,31,15,43), (9,21,15,29), (-15,-43,-9,-29), (-15,-27,-9,-21),
           (-3,-43,3,-39), (-3,-35,3,-29), (-3,-27,3,-19),
           (9,-43,17,-29), (9,-27,17,-19))
_ARRAYS = ((-31.9,89.,-17.1,125.7), (17.1,89.,31.9,125.7),
           (-20.,126.,20.,129.4), (-31.9,-115.6,-17.1,-80.2),
           (17.1,-115.6,31.9,-80.2), (-20.,-119.6,20.,-116.2))
_DEPTH = (.74,.74,.74,.74,.76,.78,.84,.95,1.07,1.18,1.27,1.36,
          1.54,1.77,1.85,2.,2.14,2.41,2.62,2.84)


def _top(z):
    t = abs(z)
    return 28 + 17/(66.6*(385-66.6)) * (t*t if t < 66.6 else 66.6*(2*t-66.6))


def _roof(g):
    # The bright longitudinal rails can be seen across the original rungs.
    # The broad northeast pair has an extra bay. Leave the sky gaps open.
    for grid in _LIGHTS:
        x,z,X,Z = [v*4.2+d for v,d in zip(grid,(.16,.16,-.16,-.16))]
        for p in np.linspace(x,X,5 if X-x>30 else 4)[1:-1]:
            g.beam((p,_top(z)-.058,z-.18),(p,_top(Z)-.058,Z+.18),
                   .126,.154,'#c8d0ce')
        for p in (x-.023,X+.023):
            g.beam((p,_top(z)+.012,z-.105),(p,_top(Z)+.012,Z+.105),
                   .179,.127,'#e2e3de')
        for q in (z-.012,Z+.012):
            g.box((x+X)/2,_top(q)+.01,q,X-x-.119,.132,.155,'#d3d7d5')
    # Pale subdivisions on the six dark fields in the source, kept clear of
    # the nearby light-well trims. All six are on the straight end sections.
    def line(x,z,X,Z,off,col):
        g.quad((x,_top(z)+off,z),(x,_top(Z)+off,Z),
               (X,_top(Z)+off,Z),(X,_top(z)+off,z),col)
    for x,z,X,Z in _ARRAYS:
        nx,nz = round((X-x)/2), round((Z-z)/3.7)
        for p in np.linspace(x,X,nx+1):
            line(p-.037,z,p+.037,Z,.127,'#95a6af')
        for q in np.linspace(z,Z,nz*2+1):
            line(x,q-.032,X,q+.032,.111,'#879ca9')
    # Fold joints over the two sloping edges. Use the actual segmented top
    # heights on the sagging centre section rather than a flat datum.
    for q in np.arange(-191.58,192.,2.06):
        A,B = _top(q-.024)+.026, _top(q+.024)+.026
        for side in (-1,1):
            a,b = side*78, side*84
            g.quad((a,A,q-.024),(a,B,q+.024),(b,B-.86,q+.024),(b,A-.86,q-.024),'#aeb8bb')
    # Continuation of the blade's existing side seams onto its underside.
    # The narrow saddle plates clasp, but do not fill, the paired stay gaps.
    seats = [(j-8.5)*8.4 for j in range(18)]
    seams = [-75.6]+[x+d for x in seats[:-1] for d in (2.93,5.47)]+[75.6]
    for i in range(-19,20):
        z = 4.12*i
        y,depth = _top(z)-.94,_DEPTH[abs(i)]
        for x in seams:
            g.flat(x,z,.035,depth,y-.012,'#869299')
        if abs(z)<66.6:
            for x in seats:
                g.flat(x,z,.779,depth+.067,y-.017,'#9cabb1')
                for step in (-.328,.328):
                    g.flat(x+step,z,.039,depth+.054,y-.027,'#717f87')


def _prepare_gables(s):
    # Old small signs were on the southern side of each west elevation.
    # Do not touch the neighbouring vertical glazing or the individual tiles.
    def select(mat, v, lo, hi, mid):
        mask = np.zeros(len(v), dtype=bool)
        for n,x,z,Z,side,H in ENDS:
            mask |= ((abs(v[:,:,0]-(x-.769)).max(1)<.003) &
                     (lo[:,1]>4) & (hi[:,1]<9) & (lo[:,2]>z) & (hi[:,2]<Z))
        return mask
    s.edit({70},select,'hz-north-dorm-west-numerals')

    def replace(mat,v,lo,hi,mid):
        # D9/D13 have a separate solid cladding face at the end. Recess a
        # strip into that outer skin only, preserving the shell behind it.
        # D11's old orange lip continued across its vertical glazing.
        mask = np.zeros(len(v),dtype=bool)
        for n,x,z,Z,side,H in ENDS:
            zone = (lo[:,2]>=z-.005)&(hi[:,2]<Z+.005)
            if n==11:
                mask |= zone & (lo[:,0]>x-.76) & (hi[:,0]<x-.19) & (
                    lo[:,1]>12.326) & (hi[:,1]<12.73)
            else:
                mask |= zone & (abs(v[:,:,0]-(x-.417)).max(1)<.002) & (
                    lo[:,1]>.10) & (hi[:,1]<H+.02)
        return mask
    s.edit({70},replace,'hz-north-dorm-faces')


def _west(g,x,y,z,w,h,color):
    g.quad((x,y-h/2,z-w/2),(x,y-h/2,z+w/2),
           (x,y+h/2,z+w/2),(x,y+h/2,z-w/2),color)


def _steps(g,x,t,side):
    # x is the outer surface of the lower wall and t the door centre.
    steel,dark,edge = '#a9b7bd','#52626a','#d4d8d7'
    deck,base = 1.66,.13
    # Double glazed door, transom, push bars and a short cantilever hood.
    _west(g,x-.109,deck+1.22,t,2.08,2.44,'#355562')
    for dv in (-1.02,-.047,.047,1.02):
        g.box(x-.15,deck+1.22,t+dv,.10,2.45,.054,steel)
    for h in (.085,1.17,2.29):
        g.box(x-.172,deck+h,t,.072,.059,2.05,steel)
    for dv in (-.46,.46):
        g.box(x-.205,deck+.96,t+dv,.065,.082,.7,edge)
        _west(g,x-.217,deck+1.32,t+dv,.83,.106,'#41779e')
    g.box(x-.88,deck+2.535,t,1.85,.13,2.63,'#a4afb5')
    g.box(x-1.819,deck+2.552,t,.07,.146,2.68,edge)
    for dv in (-1.15,1.15):
        g.beam((x-.035,deck+2.12,t+dv),(x-1.24,deck+2.48,t+dv),.055,.066,dark)
    # Open underside of the landing. Nine rises, with the last at the deck.
    far,near = x-2.46,x-.4
    z0,z1 = t-side*1.55,t+side*1.55
    g.box(x-1.235,deck-.089,t,2.51,.176,3.12,'#848d92')
    g.flat(x-1.235,t,2.49,3.10,deck+.006,'#b1b6b3')
    rise = (deck-base)/9
    run = .305
    for k in range(1,10):
        z = z1+side*run*(k-.5)
        y = deck-rise*k
        g.box((far+near)/2,y-.038,z,near-far+.063,.076,run-.008,'#a5afb2')
        g.flat((far+near)/2,z+side*.114,near-far+.041,.044,y+.006,'#d2d3cc')
    for p in (far,near):
        for q in (z0,z1):
            g.box(p,(deck+base)/2-.055,q,.108,deck-base-.073,.108,dark)
        g.beam((p,deck-.126,z1),(p,base-.029,z1+side*run*9),.103,.173,dark)

    def balustrade(A,B,count):
        v = np.array(A)
        d = np.subtract(B,A)
        for k in range(count):
            u,y,z = v+d*k/count
            size = .047 if k%4==0 else .023
            g.box(u,y+.504,z,size,1.085,size,steel)
        # The cross return slots into the thicker longitudinal rail.
        width,height = (.049,.051) if d[0] else ((.051,.055) if d[1] else (.055,.058))
        for y0 in (.137,1.024):
            g.beam(v+[0,y0,0],v+d+[0,y0,0],width,height,steel)
    balustrade((near,deck,z0),(far,deck,z0),13)
    balustrade((far,deck,z0),(far,deck,z1),19)
    for p in (far,near):
        z2 = z1+side*run*9
        balustrade((p,deck,z1),(p,base,z2),18)
        g.box(p,base+.492,z2,.057,1.105,.057,steel)


def _end(g,n,x,z,Z,side,H):
    g.begin('hz-refine-dorm-D'+str(n))
    t,w = (z+Z)/2,Z-z
    wall = x-(.318 if n==11 else .417)
    glass,frame = '#345763','#82949d'
    # A ribbon window separates the tiled base from the projecting frame.
    # The narrow central mullions of D11 continue above the white panels.
    y0,y1 = H-1.635,H-.371
    _west(g,wall-.11,(y0+y1)/2,t,w-.14,y1-y0,glass)
    for q in np.linspace(z+.11,Z-.11,round(w/1.48)+1):
        _west(g,wall-.134,(y0+y1)/2,q,.068,y1-y0,'#233f4b')
    g.box(wall-.062,y0-.035,t,.18,.083,w-.061,'#c4c8c5')
    _west(g,wall-.025,.265,t,w-.08,.185,'#899498')
    if n!=11:
        bottom = 1.54
        head = y0-1.83
        def panel(a,b,z0,z1):
            _west(g,wall,(a+b)/2,(z0+z1)/2,z1-z0,b-a,'#c7cece')
        for a,b in ((z,t-1.14),(t+1.14,Z)):
            panel(.12,H,a,b)
        panel(.12,bottom,t-1.14,t+1.14)
        panel(head,H,t-1.14,t+1.14)
        for y in (bottom,head):
            g.flat(wall+.055,t,.11,2.28,y,'#8b9a9e')
        for q in np.linspace(z,Z,17)[1:-1]:
            if abs(q-t)>1.117:
                _west(g,wall-.014,(y0+.29)/2,q,.022,y0-.32,'#929ea2')
        for y in np.arange(.78,y0,.625):
            if bottom<y<head:
                for a,b in ((z,t-1.14),(t+1.14,Z)):
                    _west(g,wall-.021,y,(a+b)/2,b-a-.022,.021,'#9da8ab')
            else:
                _west(g,wall-.021,y,t,w-.022,.021,'#9da8ab')
        # Vertical inset with shaded returns down to the landing.
        h = head-bottom
        _west(g,wall+.11,bottom+h/2,t,2.28,h,glass)
        for q in (-1.14,1.14):
            g.box(wall+.033,bottom+h/2,t+q,.18,h-.012,.101,'#9caaae')
        for q in (-.485,.485):
            _west(g,wall+.089,bottom+h/2,t+q,.041,h,'#243e4a')
        for y in (4.73,7.85,10.92):
            _west(g,wall+.068,y,t,2.188,.43,'#8c999e')
            _west(g,wall+.054,y+.23,t,2.18,.065,'#c5cdca')
        # Steel guards on the shallow balcony ledges above the white frame.
        for floor in range(7 if n==9 else 10):
            y = H+floor*(3.13 if n==9 else 3.144)+1.432
            for h in (.335,.755):
                g.box(x-.478,y+h,t,.061,.049,w-2.29,'#a8b5bc')
            for q in np.linspace(z+1.44,Z-1.44,14):
                _west(g,x-.489,y+.384,q,.048,.792,'#9aacb6')
            g.box(x-.358,y-.043,t,.326,.09,w-2.31,'#c28a35')
    else:
        for a,b in ((z,t-1.01),(t+1.01,Z)):
            g.box(x-.475,12.522,(a+b)/2,.56,.399,b-a-.018,'#e4e5dd')
        for q in (-.39,.39):
            _west(g,wall-.099,30.46,t+q,.049,34.73,'#56747d')
        for y in np.arange(14.39,47.,3.147):
            _west(g,wall-.11,y,t,1.975,.056,'#b3bbc0')
    # The real marks sit high near the north corner on ALL three gables.
    size = {9:1.24,11:1.93,13:2.08}[n]
    g.label(str(n),(wall-.09,y0-1.84,z+w*.131),size,'#397c89','west')
    _steps(g,wall,t,side)


def _sashes(g):
    # A few leaves swung open to the side along the second-level walk.
    # Positions are fitted to the existing mullions, not a fixed window state.
    for name,x,dx,z,cols in [('D11',15.579,2.4549,-365.439,(20,22,25,27,30)),
                              ('D12',109.864,2.4788,-366.296,(1,3,5,7,8))]:
        g.begin('hz-refine-open-sashes-'+name)
        for i,col in enumerate(cols):
            for floor in range(2,14):
                if (i*7+floor*3)%11>=5:
                    continue
                y = 1.68 + 3.144*floor
                anchor = x+col*dx+.092
                start,end = (anchor,z+.116),(anchor+.611,z+.393+.061*((floor+col)%3))
                A,B = (start[0],y,start[1]),(end[0],y,end[1])
                C,D = (end[0],y+1.504,end[1]),(start[0],y+1.504,start[1])
                g.quad(A,B,C,D,'#7193a1' if floor%3 else '#597985')
                for a,b in ((A,B),(B,C),(C,D),(D,A)):
                    g.beam(a,b,.047,.045,'#354850')


def build(s):
    _cut_wells(s)
    for well in WELLS:
        _deck(s.static,*well)
    _prepare_gables(s)
    for end in ENDS:
        _end(s.static,*end)
    _sashes(s.static)
    s.kit(CANOPY,_roof)
    s.place(CANOPY,0,0,0)

    def view(code, building, title, text, eye, target, fov=48, url=SBP):
        return dict(id=building,code='refine-hz-'+code,title=title,
                    description=text,url=url,eye=eye,target=target,fov=fov)
    return [
        view('r1','R1','科研一号楼 · 圆环与格栅',
             '顺着东侧屋面的白色格栅往下看，两列圆环大小不同。院底标高按相邻组团估算。',
             [-151,62,130],[-140.5,23.1,112],51),
        view('r2','R2','科研二号楼 · 格栅下的折线',
             '两道纵梁托着密排的横向格栅。浅色折线穿过格栅下方，细部沿航片勾画。',
             [-156,61,-124],[-144,23.1,-106.25],51),
        view('r3','R3','科研三号楼 · 屋面天井',
             '科研三号楼有三组矩形格栅，西南侧的一组紧邻内院。浅色轮廓与科研一号楼的圆环不同。',
             [138,66,-59],[144.5,23.1,-82],49),
        view('roof','ROOF','南段天窗与屋面分格',
             '从上方看，南段六组天窗围着深色板阵。细长的纵杆与更密的横向构件交叉，天井间能看到下方空间。',
             [26,113,170],[0,36.4,111],53),
        view('soffit','ROOF','悬挂屋面 · 仰看双索',
             '站在中庭西侧抬头看，双索从横向铝板间穿过。由中央往两端，板条逐渐加宽。',
             [-31,5,23],[-38,27,0],56),
        view('d9','D9','9 号楼西端 · 向南的钢梯',
             '橙色横带下方，浅灰墙面中央有一列窄窗。西门外的平台接着向南落地的小钢梯。',
             [-8,15.2,-319],[14,6.87,-311],46,VR),
        view('d11','D11','11 号楼西端 · 竖向窗带',
             '整片白色山墙由中间的玻璃竖带分开。靠北的楼号下方，钢梯从平台向北落地。',
             [-8,13.2,-367],[14.8,6.4,-375.29],45,VR),
        view('d13','D13','13 号楼西端 · 端门平台',
             '橙色窗间板绕过转角。西端可见楼号、门篷、平台和钢梯上段，围挡后的下段按邻楼估算。',
             [-9.15,13.88,-442.45],[14.8,6.5,-443.83],42,VR),
        view('link','HZ-DN-LINK','二层连廊 · 橙色与青色宿舍楼',
             '沿二层连廊向北，左侧是橙色的 11 号楼，右侧是青色的 12 号楼。从这里可以看清窗带和侧开的窗扇。',
             [102,6.2,-338],[102,12.5,-384],55,VR),
    ]
