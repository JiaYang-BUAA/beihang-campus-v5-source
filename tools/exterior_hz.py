"""Hangzhou research wings. Exterior coordinates use the original V4 footprint.

u runs along the arrival facade, from the outer wing toward the courtyard.
d grows out toward the campus street. All dimensions below are in metres.
"""
import numpy as np
from sitekit import ROOT, read

FILE = 'evidence/exterior-hz.json'
SRC = read(ROOT / FILE)['sources']
# origin x,z, street sign, u sign, minor width, next gable start/end, offset
SITES = {
    'R1': (-144., 233., 1, -1, 31., 64., 104., 17.),
    'R2': (-147.429, -224.062, 1, 1, 29.132, 60.835, 102.406, 18.),
    'R3': (149., -199., -1, 1, 28., 61., 100., 18.)
}
# Outside ends of the long street wall, measured in the same u coordinate.
END = {'R1':165., 'R2':163.655, 'R3':165.}
WHITE, PALE, SILL = '#e6e8e5', '#d8dedf', '#adb7ba'
DARK, FRAME = '#233644', '#526574'
ASHLAR, JOINT, CAP = '#818688', '#565e62', '#b8bbb8'
PANE = ['#4d6676', '#496777', '#536d7d', '#40586c', '#496478']
GLASS = ['#27435a', '#304e5d', '#385868', '#2a4150']
FOOT = .117
LANDING = 1.317
LINTEL = 4.88
EAVES = 24.16


class Frame:
    """Two signed orthogonal plan directions. Corners are always in u, y, d order."""

    def __init__(self, g, origin, along, out):
        self.g = g
        self.x, self.z = origin
        self.au, self.bu = along
        self.ad, self.bd = out

    def point(self, u, y, d):
        return (self.x + self.au * u + self.ad * d, y,
                self.z + self.bu * u + self.bd * d)

    def turn(self, u, sign):
        """A court side at fixed u, with its own width measured along d."""
        x, _, z = self.point(u, 0, 0)
        return Frame(self.g, (x,z), (self.ad,self.bd), (self.au*sign,self.bu*sign))

    def slab(self, a, b, y, Y, d, D, c):
        x, h, z = self.point(.5*(a+b), .5*(y+Y), .5*(d+D))
        if self.au:
            self.g.box(x,h,z,b-a,Y-y,D-d,c)
        else:
            self.g.box(x,h,z,D-d,Y-y,b-a,c)

    def face(self, a, b, y, Y, d, c):
        p = self.point
        self.g.quad(p(a,y,d), p(b,y,d), p(b,Y,d), p(a,Y,d), c)

    def top(self, a, b, d, D, y, c):
        p = self.point
        self.g.quad(p(a,y,d), p(b,y,d), p(b,y,D), p(a,y,D), c)

    def edge(self, a, y, d, b, Y, D, w, h, c):
        self.g.beam(self.point(a,y,d), self.point(b,Y,D), w,h,c)


def _trim_r2(s):
    """Subtract the spurious east closure, retaining long returns and copings.

    The old mass included several faces running the full length of the block.
    Clip their triangles to the outside of the two adjoining rectangular cuts
    before sending the remaining pieces back to the static mesh.
    """
    g = s.static
    g.begin('hz-R2-courtyard-cut')
    colours = {2:'#ddd7c7', 4:'#355b6e', 8:'#dce0dc', 15:'#d7dad7',
               18:'#d3cfc2', 41:'#848989', 42:'#a67965', 43:'#355259',
               44:'#bdc4c4', 45:'#865b45', 46:'#bdc1bc'}

    def keep_outside(poly, boundaries, colour):
        # Each outside fragment terminates here. Only the inside part is tested
        # against the next half-plane, so corner triangles never overlap.
        for axis, x, sign in boundaries:
            if len(poly) < 3:
                return
            inside, outside = [], []
            v = poly[-1]
            for w in poly:
                p, q = (v[axis]-x)*sign, (w[axis]-x)*sign
                if (p >= 0) != (q >= 0):
                    cross = v + (w-v) * (p/(p-q))
                    inside.append(cross)
                    outside.append(cross)
                (inside if q >= 0 else outside).append(w)
                v = w
            if len(outside) >= 3:
                g.raw(outside, [(0,j,j+1) for j in range(1,len(outside)-1)], colour)
            poly = inside

    # Obsolete paving, ramps and the freestanding bronze visor project into
    # the newly opened square. None of these plates is part of the street.
    def retire(m,t,l,h,c):
        if m in (41,46):
            return (h[:,0]>-149)&(l[:,0]<-102)&(c[:,2]>-226.1)&(c[:,2]<-163.24)&(h[:,1]<5)
        if m == 45:
            return (c[:,0]>-151)&(c[:,0]<-140)&(c[:,2]<-199)&(c[:,2]>-224)
        return (h[:,0]>-159.13)&(c[:,0]<-125)&(l[:,2]>=-196.949)&(h[:,2]<-194.925)
    def gable(m,t,l,h,c):
        # V2 fins and handrail fragments underneath the V4 survey cladding.
        return ((l[:,0]>-147.425)&(h[:,0]<-139.92)&(l[:,2]>-224.7)&(h[:,2]<-194.85))
    s.edit({8,42,43,44}, gable, 'R2 | original gable and rail attachments')
    s.edit({41,45,46,42}, retire, 'R2 | superseded stair and return')
    # Nonrectangular notch avoids cutting into the surviving north wing.
    # Cutting the deep section first leaves an 11.5 m wide return behind
    # the minor gable, so only remove that tail from distinct older objects.
    def cut(m,t,l,h,c):
        region = ((h[:,0]>-159.08)&(l[:,0]<-125)&(h[:,2]>-194.91)&
                  (l[:,2]<-163.237)&(l[:,1]<26))
        tail = ((h[:,0]>-147.416)&(l[:,0]<-125)&(l[:,2]<-194.91)&
                (h[:,2]>-197.03)&(l[:,1]<26))
        # Free end of the old east wall. It must be clipped against the long
        # boundary at the middle wing, even when it starts north of the notch.
        old = (l[:,2]>-197.04)&(l[:,0]>-159.08)&(h[:,0]>-147.416)
        hit = region | tail
        cross = hit & ((l[:,0]<-159.08)|(h[:,2]>-163.237)|
                       ((l[:,2]<-194.91)&~old))
        for j in np.flatnonzero(cross):
            if old[j]:
                planes = [(2,-163.237,-1)]
            elif tail[j] and not region[j]:
                planes = [(0,-147.416,1),(2,-197.03,1),(2,-194.91,-1)]
            else:
                planes = [(0,-159.08,1),(2,-194.91,1),(2,-163.237,-1)]
            keep_outside(t[j].astype(float), planes, colours[m])
        return hit
    s.edit(set(colours), cut, 'R2 | reopen north court to the eastern walk')


def _retire(s):
    """Retire just the outward-facing claddings and the two old stair kits."""
    def remove(m,t,l,h,c):
        retired = np.zeros(len(t), bool)
        for key,(x,z,sx,sz,w,near,far,D) in SITES.items():
            u = (c[:,2]-z)*sz
            d = (c[:,0]-x)*sx
            span = h[:,0]-l[:,0]
            # Old front courses on both ends. Keep the structural wall at d=0.
            retired |= ((u>-.08)&(u<w+.08)&(d>-.06)&(d<1.28)&(span<1.9))
            retired |= ((u>near-.025)&(u<END[key]+.025)&(d>D-.06)&(d<D+1.26)&(span<1.9))
            if key != 'R2':
                # The minor return used the original continuous dark bands.
                fat = np.abs(h[:,2]-l[:,2])
                retired |= ((u>w+.018)&(u<w+.67)&(d> -84)&(d<.19)&
                            (fat<.78)&(h[:,1]>5.9)&(l[:,1]<24.15))
                retired |= ((u>w+.38)&(u<near-1.0)&(d>-21.0)&(d<11)&(h[:,1]<5.84))
            else:
                # The old projecting crossbars used to end on the solid block.
                retired |= ((u>w+.12)&(u<near-.2)&(d>-82)&(d<.4)&(l[:,2]>-191.91)&(h[:,2]<-191.44))
        return retired
    s.edit({70,71}, remove, 'R1–R3 | replace gable screens, doors and court approaches')


def _panels(f, a,b,y,Y,d, cols, rows, c, vertical=.022):
    f.face(a,b,y,Y,d,c)
    for u in np.linspace(a,b,cols+1)[1:-1]:
        f.face(u-vertical,u+vertical,y,Y,d+.016,'#9da8ae')
    for h in np.linspace(y,Y,rows+1)[1:-1]:
        f.face(a,b,h-.012,h+.012,d+.028,'#aeb8bb')


def _ribbons(f, a, b, y, Y, d, colour, pale=False, screened=False):
    """Ribbon windows with projecting sills, thin opening lights and reveals."""
    f.face(a,b,y,Y,d,colour)
    n = max(4,round((b-a)/1.83))
    dy,du = (Y-y)/4,(b-a)/n
    for i in range(4):
        low = y+i*dy
        h = low + (.38 if pale else .401)*dy
        H = low + .945*dy
        for j in range(n):
            u = a+du*j
            f.face(u+.032,u+du-.032,h,H,d+.053,PANE[(j+3*i)%len(PANE)])
            if j:
                f.face(u-.034,u+.034,h,H,d+.09,FRAME)
            if not screened and (j+2*i)%9 == 3:
                # A top-hung pane projects from just below the high transom.
                p = f.point
                btm = H-.70
                f.g.quad(p(u+.065,H-.05,d+.137),p(u+du-.065,H-.05,d+.137),
                         p(u+du-.065,btm,d+.449),p(u+.065,btm,d+.449),'#374f60')
                f.edge(u+.052,btm,d+.454,u+du-.052,btm,d+.454,.058,.066,SILL)
        f.face(a,b,H-.765,H-.698,d+.104,'#99a8b3')
        f.slab(a,b,h-.090,h+.018,d-.007,d+.282,PALE)
        f.slab(a,b,H-.026,H+.091,d-.007,d+.236,SILL)
        if pale:
            f.slab(a,b,low+.64,low+.79,d-.011,d+.177,WHITE)
            f.face(a,b,low+.427,low+.588,d+.04,'#566d7c')
        else:
            f.face(a,b,low+.39,low+.427,d+.048,'#ced1cc')
            f.slab(a,b,low+.786,low+.884,d+.028,d+.271,'#d1d4cf')
            for j in range(2,n,2):
                u = a+du*j
                f.face(u-.016,u+.016,low+.044,h-.097,d+.023,'#746c61')


def _perforations(s,f,a,y,d,n):
    # A staggered 8 x 9 punched pattern repeated in modular panels. The dark
    # backs and a lower return suggest depth at eye level without boolean holes.
    W,H = 3.04,3.16
    def hole_panel(g):
        for j in range(9):
            h = .181+j*(H-.362)/8
            for i in range(8):
                u = .166 + i*.368 + (j%2)*.126
                g.quad((0,h-.088,-u+.107),(0,h-.088,-u-.107),
                       (0,h+.088,-u-.107),(0,h+.088,-u+.107),'#475966')
                g.quad((0,h-.088,-u+.107),(0,h-.088,-u-.107),
                       (.032,h-.135,-u-.107),(.032,h-.135,-u+.107),'#839095')
    kit = s.kit('hz-R1-punched-aluminium', hole_panel)
    _panels(f,a,a+W*n,y,y+H*6,d,n,6,'#dcdfdd')
    for col in range(n):
        for row in range(6):
            s.place(kit,*f.point(a+W*col,y+H*row,d+.048))


def _screen(s,f,key,a,b,d,major):
    """White end screens and ribbon bands differ on the two ends of each wing."""
    y, Y = LINTEL+.14, EAVES-.18
    f.slab(a,b,y-.07,Y+.04,d-.31,d+.231,PALE)
    if key == 'R1':
        w = 3.04 * (8 if major else 6)
        u = a if major else b-w
        _perforations(s,f,u,y,d+.78,8 if major else 6)
        t,v = (u+w,b-.61) if major else (a+1.32,u)
        _ribbons(f,t,v,y,Y,d+.336,'#b86b60' if major else '#bb9672')
        f.slab(u,u+w,y,Y,d+.192,d+.749,PALE)
        f.slab(a if not major else b-.62,a+1.33 if not major else b,
               y,Y,d+.185,d+.804,PALE)
    elif key == 'R2' and not major:
        u = b - 10.17
        _ribbons(f,a+.85,u,y,Y,d+.317,'#b8755d')
        _panels(f,a,a+.84,y,Y,d+.792,1,8,PALE)
        f.slab(u,b,y,Y,d+.204,d+.54,'#c5cbcd')
        slot = u+5.54
        f.face(slot-.332,slot+.332,y,Y,d+.561,DARK)
        for h in np.linspace(y,Y,9)[1:-1]:
            f.face(slot-.33,slot+.33,h-.08,h+.08,d+.615,SILL)
        for q in np.linspace(u+.066,b-.068,38):
            if abs(q-slot)>.338:
                f.slab(q-.039,q+.039,y,Y,d+.518,d+.863,WHITE)
    elif key == 'R3' and not major:
        u = a + 17.92
        _ribbons(f,a+1.03,u,y,Y,d+.342,'#bac6ca',pale=True,screened=True)
        f.slab(a,a+1.07,y,Y,d+.161,d+.8,PALE)
        for q in np.linspace(a+1.12,u-.074,53):
            f.slab(q-.033,q+.033,y,Y,d+.648,d+.834,'#bfc9ce')
        f.slab(u,b,y,Y,d+.207,d+.725,'#bcc8cb')
        _panels(f,u,b,y,Y,d+.742,10,18,'#d7dcdf')
        for h in np.linspace(y,Y,7)[1:-1]:
            f.face(u,b,h-.046,h+.046,d+.789,'#939fa6')
    else:
        u = a + (22.12 if key == 'R2' else 21.28)
        f.slab(a,u,y,Y,d+.17,d+.688,PALE)
        if key == 'R2':
            _panels(f,a,u,y,Y,d+.72,32,17,'#d4dadd',.015)
            for v in np.linspace(a,u,9):
                f.slab(v-.039,v+.039,y,Y,d+.674,d+.773,'#7b8b98')
        else:
            _panels(f,a,u,y,Y,d+.72,20,4,'#cecfc9',.026)
            for v in np.linspace(a+.06,u-.055,11):
                f.slab(v-.032,v+.032,y,Y,d+.685,d+.789,'#939993')
        _ribbons(f,u,b-.84,y,Y,d+.303,'#c8d0d5' if key=='R2' else '#d7b751',key=='R2')
        f.slab(b-.85,b,y,Y,d+.143,d+.76,PALE)
    f.slab(a-.042,b+.042,Y,EAVES+.058,d-.264,d+1.06,WHITE)
    f.slab(a-.04,b+.04,LINTEL-.112,y,d-.269,d+1.018,'#d4d9da')
    f.face(a,b,LINTEL-.102,LINTEL-.031,d+1.039,'#7e8c94')


def _stone(f,a,b,y,Y,d,D):
    """Coursed ashlar with narrow staggered joints."""
    f.slab(a,b,y,Y,d,D,ASHLAR)
    rows = max(1,round((Y-y)/.456))
    for j in range(rows):
        h = y + (Y-y)*j/rows
        H = y + (Y-y)*(j+1)/rows
        if j:
            f.face(a,b,h-.018,h+.018,D+.016,JOINT)
            f.face(a,b,h+.018,h+.044,D+.019,'#9ca2a0')
        for q in np.arange(a+(.65 if j%2 else 1.57),b-.13,1.88):
            f.face(q-.014,q+.014,h+.036,H-.01,D+.02,'#666e70')


def _outer(f,key,a,b,d):
    # The last entrance faces the same street but has a much narrower solid
    # panel, flanked by a deep perimeter frame around the window ribbons.
    y, Y = LINTEL+.14, EAVES-.18
    u = a + (11.78 if key=='R2' else 13.22)
    border = b-1.216
    f.slab(a,b,y-.07,Y+.04,d-.31,d+.214,PALE)
    f.slab(a,u,y,Y,d+.187,d+.684,PALE)
    _panels(f,a,u,y,Y,d+.716,12 if key=='R3' else 20,
            4 if key=='R3' else 14,'#d1d2ce' if key=='R3' else '#d6dbdf')
    for q in np.linspace(a,u,5 if key!='R3' else 8):
        f.slab(q-.041,q+.041,y,Y,d+.687,d+.779,'#919b9e')
    _ribbons(f,u,border,y,Y,d+.317,'#d8b84c' if key=='R3' else '#c0cbcf',pale=key!='R3',screened=key=='R3')
    if key=='R3':
        for q in np.linspace(u+.075,border-.089,55):
            f.slab(q-.034,q+.034,y,Y,d+.623,d+.812,'#b0bdc5')
    f.slab(border,b,y,Y,d+.163,d+.873,PALE)
    f.slab(a+.042,b+.039,Y,EAVES+.058,d-.263,d+1.06,WHITE)
    f.slab(a+.041,b+.041,LINTEL-.112,y,d-.268,d+1.018,'#d4d9da')
    f.face(a+.001,b,LINTEL-.102,LINTEL-.031,d+1.039,'#7e8c94')


def _portal(f,key,a,b,d,major,outer=False):
    """Three recessed portals in each research block, seen from the street."""
    if outer:
        u,v = a+2.54,a+20.449
        colour = {'R1':'#b7c0bf','R2':'#b6c2c6','R3':'#d8b332'}[key]
    elif major:
        start,end = {'R1':(8.47,22.34),'R2':(9.12,23.4),'R3':(8.72,25.14)}[key]
        u,v = a+start,a+end
        colour = {'R1':'#9c5042','R2':'#b5c0c3','R3':'#cfab38'}[key]
    else:
        u,v = {'R1':(12.4,28.63),'R2':(9.14,26.94),'R3':(10.03,25.83)}[key]
        colour = {'R1':'#be986c','R2':'#a86952','R3':'#d7af3d'}[key]
    _stone(f,a-.02,u,-.06,LINTEL-.093,d-1.09,d+.922)
    _stone(f,v,b+.025,-.06,LINTEL-.093,d-1.09,d+.922)
    # The wall inside the recess sits behind projecting stone jambs.
    f.slab(u-.02,v+.02,-.073,LINTEL-.135,d-.43,d+.253,DARK)
    for q in (u,v):
        f.slab(q-.064,q+.064,LANDING,LINTEL-.126,d+.24,d+.94,'#596168')
    right = not outer and (not major or key=='R1')
    split = (u+v)/2 if outer or not major else u+(v-u)*(.476 if right else .343)
    t,r = (u+.101,split) if right else (split,v-.143)
    p,q = (split,v-.11) if right else (u+.109,split)
    _panels(f,p,q,LANDING,LINTEL-.187,d+.341,max(3,round((q-p)/1.24)),1,colour,.009)
    # Floor-to-ceiling lights, glazed double doors and a blue visibility strip.
    cols = 6 if r-t<8.5 else 8
    w = (r-t)/cols
    for k in range(cols):
        x = t+k*w
        f.face(x,x+w,LANDING+.047,LINTEL-.217,d+.331,GLASS[(k+2)%4])
        f.face(x+.034,x+w-.034,LANDING+1.82,LANDING+2.476,d+.348,PANE[(2*k+1)%5])
        f.face(x+.028,x+w-.028,LANDING+1.17,LANDING+1.303,d+.366,'#316ca4')
        if 0<k<cols-1:
            tx = x+(.154 if k%2==0 else w-.154)
            f.slab(tx-.025,tx+.025,LANDING+.85,LANDING+1.683,d+.446,d+.493,'steel:#c8c9c4')
            for hh in (.9,1.63):
                f.slab(tx-.017,tx+.017,LANDING+hh,LANDING+hh+.038,d+.326,d+.472,SILL)
    for x in np.linspace(t,r,cols+1):
        f.slab(x-.035,x+.035,LANDING,LINTEL-.168,d+.298,d+.406,'steel:#959f9f')
    for hh in (LANDING+.048,LANDING+2.52,LINTEL-.28):
        f.slab(t,r,hh-.042,hh+.041,d+.305,d+.423,'steel:#95a0a7')
    canopy = colour if key!='R2' or not major else SILL
    f.slab(u-.161,v+.161,LINTEL-.267,LINTEL-.158,d+.232,d+1.627,canopy)
    f.slab(u-.174,v+.174,LINTEL-.214,LINTEL-.135,d+1.557,d+1.692,'#b2aba1')
    for t0 in np.linspace(u+.56,v-.56,8):
        f.top(t0-.072,t0+.072,d+.977,d+1.097,LINTEL-.288,'#fff6df')
    # Broad fan-out of the foreground stair, with pale stone nosings.
    left,rightedge = u-.59,v+.59
    f.slab(left,rightedge,-.06,LANDING,d-.296,d+1.898,'tile:#b5b6b3')
    for j in range(8):
        h = LANDING-.15*j
        xx,XX = left-.186*(j+1),rightedge+.186*(j+1)
        dd = d+1.898 + .386*j
        f.slab(xx,XX,-.04,h,dd,dd+.386,'tile:#999c9b')
        f.slab(xx,XX,h-.033,h+.009,dd+.303,dd+.407,'tile:#d6d6d0')
        for angle in np.arange(u+.54+(j%2)*.84,v-.21,2.64):
            f.top(angle-.01,angle+.01,dd+.004,dd+.303,h+.009,'#808989')
    if key=='R1' and not major:
        f.g.label('中法航空学院',f.point(p+2.38,3.28,d+.406),2.44,'#50483a','east')
    if outer and key in ('R1','R2'):
        txt = '中法未来科技学院' if key=='R1' else '天目山实验室'
        f.g.label(txt,f.point(.5*(p+q),3.17,d+.413),2.97,'#444e54','east')
    if key=='R3' and major and not outer:
        # Twin slim handrails run along the sloping return on the courtyard
        # side of the stepped entrance. Wall plates are deliberately unlettered.
        for j in range(3):
            x = q-.46-.67*j
            f.slab(x-.186,x+.186,3.519-.191*j,3.78-.191*j,d+.312,d+.392,'#96701f')
            f.face(x-.128,x+.129,3.581-.191*j,3.709-.191*j,d+.411,'#baa058')
        inner,ramp_outer = left-4.69,left-2.19
        for v0,v1,y0,y1 in [(d+1.143,d+2.21,LANDING,LANDING),
                             (d+2.21,d+8.58,LANDING,FOOT)]:
            pnt=f.point
            f.g.quad(pnt(inner,y0,v0),pnt(ramp_outer,y0,v0),
                     pnt(ramp_outer,y1,v1),pnt(inner,y1,v1),'tile:#b4b6b0')
            for x in (inner+.092,ramp_outer-.092):
                f.g.quad(pnt(x,.015,v0),pnt(x,y0,v0),pnt(x,y1,v1),pnt(x,.015,v1),CAP)
                for h in (.59,.945):
                    f.edge(x,y0+h,v0,x,y1+h,v1,.05,.05,'steel:#ada792')
                for t0 in np.linspace(0,1,5 if y0>y1 else 2)[1:]:
                    v2=v0+(v1-v0)*t0
                    f.edge(x,.06,v2,x,y0+(y1-y0)*t0+.93,v2,.047,.047,'steel:#a7a694')
        f.slab(inner,left,-.057,LANDING,d+.12,d+1.143,'tile:#b0b2ad')
        f.slab(ramp_outer,left,-.046,LANDING,d+1.143,d+1.897,'tile:#b0b1ae')
    # The two confirmed names in the second building are plain type, with no seal.
    if key=='R2' and not outer:
        if major:
            for text,width,height in [('天目山实验室',6.8,9.51),('TIANMUSHAN LABORATORY',6.78,8.57)]:
                f.g.label(text,f.point(a+10.55,height-.066,d+.841),width,'#525f67','east')
                f.g.label(text,f.point(a+10.61,height,d+.91),width,'#f4f3ed','east')
            f.g.label('天目山实验室',f.point(.5*(p+q),3.29,d+.401),2.58,DARK,'east')
        else:
            for txt,y,w0 in [('BVPI',3.83,1.22),('中西智能学院',3.324,2.69)]:
                f.g.label(txt,f.point(.5*(p+q),y,d+.403),w0,'#ffefdc','east')
    # Windows in the stone plinth continue toward the long wing.
    if major and not outer:
        for q0 in np.arange(v+1.54,b-3.45,4.62):
            f.face(q0,q0+3.51,2.59,4.35,d+.95,FRAME)
            for k in range(3):
                x = q0+.075+1.14*k
                f.face(x,x+1.078,2.66,4.27,d+.973,GLASS[(k+1)%4])
            f.slab(q0-.06,q0+3.56,2.486,2.588,d+.853,d+1.059,SILL)
    return u,v


def _court(f,key,w,near,D):
    """Stepped approach to the raised forecourt, in three broad flights."""
    g = f.g
    g.begin('hz-'+key+'-raised-court')
    left = w+13.405
    right = near-3.62
    high = FOOT + 30*.163
    back, head = -16.595, -6.36
    face = 3.789
    # Solid stone end with a recessed horizontal joint and a projecting band.
    _stone(f,w-.075,left,-.077,high+.635,back,face)
    f.slab(w-.15,left+.076,high+.591,high+.696,back,face+.079,CAP)
    f.slab(w-.17,left+.09,high+.696,high+.813,face-.279,face+.087,'#d0d2cf')
    f.slab(w-.045,left-.285,high+.655,high+.733,back+.14,face-.32,'tile:#b8bcb9')
    f.slab(left,right,-.063,high,back,head,'tile:#c2c5c0')
    # Side spandrel leaves a shaded passage beneath the upper terrace.
    f.slab(right,near+.074,3.93,high,back,head+.06,ASHLAR)
    f.slab(right+.077,near-.069,-.03,3.94,head-.54,head-.38,'#283943')
    for v in (right+.085,near-.13):
        f.slab(v-.072,v+.072,-.04,high+.064,back,head+.139,ASHLAR)
    # The passage remains level with the plaza. This separates the dark
    # stone return from the edge of the stairs and covers the exposed grass.
    f.slab(right,near+.984,-.082,FOOT,head-.46,-.063,'tile:#a4a7a5')
    if key!='R2':
        f.slab(near,near+.984,-.071,FOOT,-.063,D-.316,'tile:#a5a8a4')
    for z in np.arange(head+.22,-.1,1.19):
        f.top(right,near,z-.022,z+.022,FOOT+.015,'#797f81')
    if key=='R1':
        g.label('中法航空学院',f.point(w+6.51,3.33,face+.099),7.05,'#493e34','east')
    if key=='R2':
        g.label('中西智能学院',f.point(w+6.51,3.33,face+.099),7.05,'#493e34','east')
    g.begin('hz-'+key+'-court-stairs')
    end = head
    for j in range(3):
        lo = high-j*1.63
        a = end
        for k in range(10):
            h = lo-k*.163
            f.slab(left,right,-.034,h,end,end+.343,'tile:#a4a9a7')
            f.slab(left,right,h-.033,h+.011,end+.28,end+.357,'tile:#d1d2cd')
            end += .343
        # Flat intermediate landings and raking masonry cheeks.
        if j<2:
            f.slab(left,right,-.032,lo-1.63,end,end+1.18,'tile:#bdc1bd')
        for edge in (right-.005,left-.409):
            p = f.point
            for side in [edge,edge+.399]:
                g.quad(p(side,.015,a),p(side,lo+.756,a),
                       p(side,lo-.874,end),p(side,.015,end),ASHLAR)
            f.edge(edge+.2,lo+.776,a,edge+.2,lo-.854,end,.46,.118,CAP)
            f.face(edge,edge+.399,.004,lo-.874,end,ASHLAR)
            if j<2:
                f.slab(edge,edge+.399,-.01,lo-.874,end,end+1.18,ASHLAR)
                f.slab(edge-.028,edge+.43,lo-.905,lo-.796,end,end+1.18,CAP)
        if j<2:
            end += 1.18
    # On the podium, give the perimeter a rim and joints. The two green beds
    # are specific to the R3 entrance and do not appear on the R1 stone deck.
    for p in np.arange(back+1.01,face-.28,1.237):
        f.top(w+.08,left-.311,p-.016,p+.016,high+.746,'#949b99')
    for u in np.arange(w+1.16,left-.6,1.46):
        f.top(u-.014,u+.014,back+.16,face-.33,high+.742,'#9fa5a2')
    if key == 'R3':
        for u in (w+3.36,w+9.8):
            f.slab(u-1.78,u+1.78,high+.704,high+1.046,-6.2,-1.97,WHITE)
            f.slab(u-1.57,u+1.57,high+1.046,high+1.213,-6.02,-2.15,'lawn:#7c965a')
    else:
        for a,b in ((w+.16,w+.38),(left-.286,left-.09)):
            f.slab(a,b,high+.705,high+1.084,head if a>left-1 else back+.12,face-.34,PALE)
    # Finish the retaining face and return the low rear parapet. The inward
    # side is not a visitor entrance. Do not infer a path through the podium.
    g.begin('hz-'+key+'-court-returns')
    rear = Frame(g,(f.x,f.z),(f.au,f.bu),(-f.ad,-f.bd))
    _stone(rear,w-.016,right,-.067,high-.13,-back-.04,-back+.128)
    f.slab(w+.037,near-.091,high-.147,high+.86,back-.18,back+.118,'#899196')
    f.slab(w+.016,near-.082,high+.832,high+.935,back-.214,back+.154,CAP)
    f.slab(right-.18,right+.134,high-.04,high+.741,back+.12,head+.025,ASHLAR)
    f.slab(right-.21,right+.162,high+.725,high+.792,back+.12,head+.02,CAP)
    # A short transverse flight joins the slightly raised near corner to the
    # upper landing. Its exact depth is obscured in the oblique photographs.
    for k in range(4):
        h = high+.733-k*.18325
        f.slab(left+k*.373,left+(k+1)*.373,high-.038,h,back+.29,head-.131,'tile:#b1b6b3')
    if key=='R2':
        # The angled view shows three dark edges on the upper platform.
        for u in (left+3.17,right-3.11):
            f.slab(u-.128,u+.128,high-.03,high+.687,back+.08,back+4.063,'#545e63')
            f.slab(u-.161,u+.161,high+.65,high+.723,back+.106,back+4.135,CAP)
        f.slab(left+3.31,right-3.24,high-.02,high+.691,back+3.862,back+4.064,ASHLAR)
        f.slab(left+3.35,right-3.29,high+.658,high+.725,back+3.831,back+4.094,CAP)
    else:
        # Inward-facing ribbons in the two courts match the red / yellow
        # spandrels on their opposite wings, with a full corner reveal.
        r = f.turn(w,1)
        extent = -83. if key=='R1' else -82.
        r.slab(extent,.032,3.86,24.137,-.083,.199,PALE)
        _ribbons(r,extent+.403,-.489,4.004,23.91,.312,'#a05549' if key=='R1' else '#c5a448')
        r.slab(extent,.083,23.87,24.261,-.17,.879,WHITE)
        for u in (extent+.187,-.242):
            r.slab(u-.231,u+.23,3.918,24.119,.126,.776,PALE)
    if key=='R2':
        # The central block has a lower roof than its eastern end cap.
        # Reclose the exposed core and continue the copper inner ribbon.
        g.begin('hz-R2-north-return')
        r = f.turn(near,-1)
        r.slab(-11.22,D,-.03,24.056,-.118,.142,PALE)
        r.slab(-82.38,D,-.04,4.328,-.336,.544,ASHLAR)
        r.slab(-82.38,D,4.29,21.637,-.253,.439,'#ab6b52')
        _ribbons(r,-82.01,D-.59,4.425,21.512,.59,'#ad694e')
        r.slab(-82.41,D,21.51,21.775,-.08,1.082,WHITE)
        for u in (-82.02,-46.04,-12.21,D-.412):
            r.slab(u-.362,u+.362,4.23,21.842,.45,1.026,PALE)
        r.slab(-11.18,D,21.694,24.12,-.204,.48,'#cbd0cf')
        r.slab(-11.31,D,23.978,24.431,-.296,.752,WHITE)
        for u in np.arange(-74.27,-18,4.46):
            r.face(u,u+3.905,1.393,3.726,.581,'#425b68')
            r.face(u+1.947,u+2.016,1.393,3.726,.624,SILL)
        rear = f.turn(w,1)
        rear.slab(-82.4,.36,-.079,4.362,-.29,.539,ASHLAR)
        rear.slab(-82.4,.36,4.293,EAVES,-.107,.49,'#b97b62')
        _ribbons(rear,-81.98,-.36,4.352,23.92,.654,'#b07153')
        for u in (-82.073,-34.04,-.372):
            rear.slab(u-.329,u+.329,4.249,EAVES,.59,.998,PALE)
        rear.slab(-82.4,.414,23.95,24.2,-.063,1.043,WHITE)


def _forecourt(f,key,near,D,outer):
    """Warm paving bands run up to the existing roadside tree rows."""
    f.g.begin('hz-'+key+'-forecourt')
    end,road,links = {
        'R1': (30.1,40.928,(21.25,51.48,81.71)),
        'R2': (32.1,44.357,(21.02,51.53,83.25)),
        'R3': (33.8,48.499,(23.11,52.85,83.41))
    }[key]
    a,b = 6.94,near+29.41
    for lo,hi,base in ((a,near,-.062),(near,b,D-.316)):
        f.slab(lo,hi,-.111,FOOT,base,end,'tile:#cfcbbf')
        # Medium joints between long pavers, dark bands every fourth bay.
        for j,u in enumerate(np.arange(lo+.26,hi-.34,.598)):
            half = .159 if not j%4 else .011
            c = '#7e7f7e' if not j%4 else '#a8a8a1'
            f.top(u-half,u+half,base+.04,end-.01,FOOT+.013,c)
        for j,d in enumerate(np.arange(base+1.52,end-.17,1.55)):
            half = .161 if not j%4 else .014
            c = '#838481' if not j%4 else '#a7a8a2'
            f.top(lo,hi,d-half,d+half,FOOT+.026,c)
    for u in links:
        f.slab(u-2.42,u+2.42,-.109,FOOT,end,road,'tile:#c6c6bd')
        for e in (u-2.26,u+2.26):
            f.top(e-.11,e+.11,end,road,FOOT+.019,'#838580')
    # The other end of the street facade has a separate paved approach.
    edge = {'R1':142.15, 'R2':143.63, 'R3':142.78}[key]
    lo,hi = outer-.189,outer+23.21
    f.slab(lo,hi,-.094,FOOT,D-.053,end,'tile:#d2cfc5')
    for u in np.arange(lo+.352,hi-.112,2.285):
        f.top(u-.175,u+.175,D+.06,end-.016,FOOT+.014,'#797b78')
    for v in np.arange(D+5.471,end-.077,5.283):
        f.top(lo,hi,v-.141,v+.141,FOOT+.023,'#898883')
    f.slab(edge-2.31,edge+2.31,-.087,FOOT,end,road,'tile:#c6c6bc')
    for e in (edge-2.162,edge+2.162):
        f.top(e-.094,e+.094,end,road,FOOT+.018,'#838580')
    for l,r,d in ((a-3.12,a,3.096),(b,b+2.42,D+3.21),(hi,hi+2.25,D+2.49)):
        f.slab(l,r,-.102,.18,d,end-1.31,'#bebdb5')
        f.slab(l+.115,r-.115,.18,.235,d+.119,end-1.43,'lawn:#6b8b4a')
        for j,h in enumerate(np.arange(d+.883,end-1.93,1.343)):
            f.g.orb(*f.point((l+r)/2,.363,h),(1.1,.937,1.012)[j%3],.436,
                    (r-l)*.455,('lawn:#7f9a4c','lawn:#6f9041','lawn:#658945')[j%3],n=7,m=3)


def build(s):
    if s.key!='hangzhou':
        return []
    first = len(s.strip)
    _trim_r2(s)
    _retire(s)
    g = s.static
    views = []
    for key,(x,z,sx,sz,w,near,far,D) in SITES.items():
        f = Frame(g,(x,z),(0,sz),(sx,0))
        _court(f,key,w,near,D)
        outer = END[key]-33.47
        _forecourt(f,key,near,D,outer)
        g.begin('hz-'+key+'-entrances')
        for major,a,b,d in ((False,0,w,0.),(True,near,outer,D)):
            _screen(s,f,key,a,b,d,major)
            _portal(f,key,a,b,d,major)
        _outer(f,key,outer,END[key],D)
        _portal(f,key,outer,END[key],D,True,outer=True)
        outer_eye = D + (13.38 if key=='R1' else 14.92)
        # Cam positions lie on the building side of the existing street trees.
        for label,target,eye,fov,aspect in (
            ('front',(w*.62,10.87,.01),(w*.42,4.34,28.91),60,1.45),
            ('middle',(near+15.53,5.61,D+.22),(near+17.59,3.55,D+13.034),55,1.48),
            ('outer',(outer+12.153,8.047,D+.262),(outer+10.65,3.728,outer_eye),66,1.41),
            ('court',(w+14.22,8.4,-6.4),(near-6.83,12.89,26.37),54,1.56)):
            note = SRC[key]['views'][label]
            pose = lambda xyz:[round(coord,3) for coord in f.point(*xyz)]
            views.append(dict(id=key,title=note['title'],code='refine-obs-exthz-'+key.lower()+'-'+label,
                              target=pose(target),eye=pose(eye),fov=fov,aspect=aspect,
                              url=SRC[key]['url'],sourceTitle=SRC[key]['title'],description=note['description']))
    s.notes.append(dict(section='Hangzhou | research wing entrances',evidence=FILE,
                        buildings=list(SITES),replacedBaseTriangles=sum(t['removed'] for t in s.strip[first:]),
                        note='重开科研二号楼东侧北院，调整九处入口山墙、石阶、铺地和院前高台。'))
    return views


def catalog(byid,add,ref,pose):
    for key in SITES:
        row = byid[key]
        item = SRC[key]
        notes = item['views']
        row.update(geometryUpdated=True,latestChange=item['change'],
                   review=item['facade'],facade=item['facade'],
                   entryInfo=notes['front']['description']+notes['middle']['description'],
                   limits=item['limits'])
        row['aliases'] = list(dict.fromkeys([*row.get('aliases',[]),*item['aliases']]))
        ref('HZ.EXT.'+key,item['title'],item['url'],item['facade'],'全景未标拍摄日')
        row['sourceIds'] = list(dict.fromkeys(['HZ.EXT.'+key,*row['sourceIds']]))
