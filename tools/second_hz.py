"""Hangzhou entrances and dining terraces, measured against BUAA panoramas.

Model x points east and z points south. The observation limits, including
door identity and service elevations, are documented in second-hz.json.
"""
from math import cos, sin, pi
import numpy as np

VR = 'https://www.720yun.com/vr/b9ejzgwnvv6?s=15110397'
METAL = '#b4bfc1'
DARK = '#56666e'
EDGE = '#d7dcda'
WHITE = '#e6e6e0'
BLUE = '#235183'
CLEAR = 'cover:#8eafb7'
PAVING = '#c7c6bf'
FINS = '#794738'
# code, wall datum, outward direction (+/-1 = south/north, +/-2 = east/west),
# legacy portal width, height, sill, projection. Used only for selective cuts.
_PORTS = (('conference',-49.14,185.50,1,8.50,3.,1.20,.421),
          ('administration',-19.71,156.6,2,7.25,3.55,6.20,.729),
          ('library',20.57,156.6,-2,7.25,3.55,6.20,.729),
          ('auditorium',-50.57,-192.36,-1,8.45,3.10,1.20,.422))


class _Face:
    """Facade coordinates u (east or south), y, n (out from wall)."""
    def __init__(self,g,x,z,side):
        self.g,self.x,self.z = g,x,z
        self.step = 1 if side>0 else -1
        self.onx = abs(side)==2
        self.normal = {1:'south',-1:'north',2:'east',-2:'west'}[side]

    def point(self,u,y,n):
        if self.onx:
            return self.x+n*self.step,y,self.z+u
        return self.x+u,y,self.z+n*self.step

    def box(self,u,y,n,w,h,d,col):
        size = (d,h,w) if self.onx else (w,h,d)
        self.g.box(*self.point(u,y,n),*size,col)

    def pane(self,u,y,n,w,h,col):
        a,b,c,d = u-w/2,u+w/2,y-h/2,y+h/2
        self.g.quad(self.point(a,c,n),self.point(b,c,n),
                    self.point(b,d,n),self.point(a,d,n),col)

    def text(self,string,u,y,n,width,height,ink='#ecebe2'):
        # Control both typographic dimensions. Width-only fitting in the
        # original model made the three languages touch one another.
        out = self.g.parts[ink]
        first = len(out)
        self.g.label(string,self.point(u,y,n),width,ink,self.normal)
        rows = out[first:]
        span = np.ptp(np.concatenate(rows)[:,:,1])
        for a in rows:
            a[:,:,1] = y+(a[:,:,1]-y)*height/span
            # Dark, shallow metal return below and behind each outline.
            delta = np.subtract(self.point(.024,-.026,-.047),self.point(0,0,0))
            self.g.raw((a+delta).reshape(-1,3),np.arange(len(a)*3).reshape(-1,3),'#37464b')

    def awning(self,u,y,n,w,d,lights=3,glass=False):
        # Flat short metal profiles and the five ribs under the canopy.
        count = max(4,round(w/1.58))
        self.box(u,y,n+d-.045,w,.134,.112,EDGE)
        for i in range(count+1):
            self.box(u+w*(i/count-.5),y-.008,n+d/2,.064,.119,d-.049,METAL)
        for i in range(count):
            self.box(u+w*((i+.5)/count-.5),y+.009,n+d/2,
                     w/count-.05,.066,d-.096,CLEAR if glass else '#909b9e')
        for p in np.linspace(-w*.326,w*.326,lights):
            self.box(u+p,y-.038,n+d*.68,.204,.057,.113,'#ffefc9')


def _clear_entries(s):
    # Match complete local frame, sign, handle and pane pieces at each known
    # projection. Preserve both wings' full-height glass and wall structure.
    ranges = {6:(-.059,1.16),8:(.33,.39),22:(.061,.235),
              14:(.13,.166),70:(-.0815,.134)}
    def pick(mat,v,lo,hi,mid):
        remove = np.zeros(len(v),dtype=bool)
        for key,x,z,side,w,h,y,n in _PORTS:
            ix,iz,center,at = (2,0,z,x) if abs(side)==2 else (0,2,x,z)
            a,b = ranges[mat]
            near,far = (at+n+a,at+n+b) if side>0 else (at-n-b,at-n-a)
            remove |= ((lo[:,ix]>center-w*.5-.72)&(hi[:,ix]<center+w*.5+.72)&
                       (lo[:,1]>y-.031)&(hi[:,1]<y+h+2.4)&
                       (lo[:,iz]>near)&(hi[:,iz]<far))
        return remove
    s.edit(set(ranges),pick,'hz-replace-four-entrances')


def _doors(f,u,y,n,w,h,count,glass=False):
    for i in range(count):
        pitch = w/count
        a = u+(i+.5-count/2)*pitch
        f.pane(a,y+h/2,n,pitch-.025,h-.082,CLEAR if glass else
               ('#415e6c' if i%3==1 else '#486572'))
        for q in (.091,h-.077):
            f.box(a,y+q,n+.032,pitch-.045,.101,.077,METAL)
        f.pane(a,y+1.102,n+.063,pitch-.052,.119,BLUE)
        f.pane(a,y+1.105,n+.076,min(pitch*.25,.203),.024,'#adc1d0')
        lever = a+(1 if i%2==0 else -1)*(pitch/2-.11)
        f.box(lever,y+h*.48,n+.126,.039,h*.543,.052,'#afb9b9')
        for t in (.229,.731):
            f.box(lever,y+h*t,n+.069,.037,.042,.108,DARK)
    for a in np.linspace(u-w/2,u+w/2,count+1):
        f.box(a,y+h/2,n+.019,.063,h-.016,.121,EDGE)
    f.box(u,y+.018,n+.09,w+.20,.067,.30,'#89969a')


def _globe(f):
    # A blue suspended form inside white arcs can be seen through the library
    # doors. Keep it inside the reveal. The distant interior remains closed.
    g = f.g
    x,y,z = f.point(0,7.907,.702)
    g.orb(x,y,z,.311,.397,.806,'#295c8a',14,8)
    for roll,tilt in ((.28,.0),(-.26,.4),(.0,.83)):
        def point(t):
            u,v = 1.175*cos(t),.64*sin(t)
            return f.point(u*cos(roll)-v*sin(roll),y+v*cos(roll)+u*sin(roll),
                           .781+.349*sin(t+tilt))
        path = [point(t) for t in np.linspace(0,2*pi,25)]
        for A,B in zip(path,path[1:]):
            g.beam(A,B,.027,.026,'#e7e8df')


def _portal(g,code,x,z,side,oldw,oldh,y,offset):
    g.begin('hz-detail-'+code)
    f = _Face(g,x,z,side)
    hall = abs(side)==2
    library = code=='library'
    music = code=='auditorium'
    if hall:
        # The two doors are opposite one another on the elevated concourse.
        # The library has wider glazing and a darker projecting soffit.
        width,door,h,n = (8.92,5.18,2.67,1.422) if library else (8.59,5.41,2.72,.779)
        n1,head = 2.622,9.87
        text = [('图书馆',2.50,.556),('BIBLIOTHÈQUE',3.48,.346),('LIBRARY',1.92,.31)] if library else [
            ('行政中心',3.91,.65),('CENTRE ADMINISTRATIF',6.42,.355),('ADMINISTRATIVE CENTER',6.91,.34)]
    elif music:
        width,door,h,n,n1,head = 40.91,5.86,2.59,.638,2.49,4.52
        text = [('音乐厅',2.20,.617),('AUDITORIUM',3.33,.383)]
    else:
        width,door,h,n,n1,head = 9.84,5.54,2.782,.634,2.069,4.881
        text = [('会议中心',3.962,.64),('CENTRE DE CONFÉRENCES',6.95,.379),('CONFERENCE CENTER',5.87,.37)]
    opening = door+1.75 if hall else door+.43
    top = y+h
    # Preserve the mullion grid above each opening, with a slim opaque return
    # at its edges and a separate transom over the door leaves.
    f.pane(0,(head+y)/2,.362,opening,head-y,'#314950')
    for step in (-1,1):
        near = opening/2
        f.box(step*near,(head+y)/2,n/2+.23,.089,head-y-.021,n-.35,DARK)
        f.box(step*(near-.093),(head+y)/2,n+.25,.124,head-y,.562,EDGE)
        if hall:
            a = (door+opening)/4
            f.pane(step*a,y+h*.5,n-.066,(opening-door)/2,h,'#537481')
            f.pane(step*a,y+1.10,n+.033,(opening-door)/2-.107,.129,BLUE)
    f.box(0,top+.055,n+.086,opening-.116,.102,.161,METAL)
    f.pane(0,(head+top)/2,n-.023,opening-.136,head-top-.035,'#496673')
    for p in np.linspace(-opening/2+.14,opening/2-.14,6):
        f.box(p,(head+top)/2,n+.04,.045,head-top-.084,.08,METAL)
    if library:
        _globe(f)
    _doors(f,0,y,n,door,h,8 if hall else 6,library)
    f.awning(0,head,.39,width,n1-.39,lights=9 if music else 3,
             glass=code in ('conference','administration'))
    if hall:
        # Metal return on either side of the portal, behind the canopy.
        for p in (-1,1):
            f.box(p*(opening/2+.029),(head+y)/2,(n+.486)/2,.062,head-y-.059,n-.42,'#849197')
    # Three independent rows with clear space. The tall building names are
    # intentionally narrower than their long French or English translations.
    band = sum(row[2]+.122 for row in text)+.127
    inset = max(q[1] for q in text)+.45
    f.pane(0,head+band/2,.473,inset,band-.018,'#455d66')
    for u in (-inset/2,inset/2):
        f.box(u,head+band/2,.481,.053,band,.048,'#97a6a9')
    pos = head+.115
    for label,w,ht in reversed(text):
        f.text(label,0,pos+ht*.5,n1-.153,w,ht)
        pos += ht+.122
    for a in (-.33,.33):
        f.box(a*text[0][1],(head+pos)/2,n1-.249,.038,pos-head-.11,.068,'#899496')
    # Safety film is visible on the adjoining curtain wall, not just doors.
    span = 19.5 if music else (10.61 if hall else 11.85)
    for step in (-1,1):
        a,b = opening/2+.09,span
        q = np.linspace(a,b,round((b-a)/1.43)+1)
        for c,d in zip(q,q[1:]):
            f.pane(step*(c+d)/2,y+1.10,.39,d-c-.073,.116,BLUE)
            f.pane(step*(c+d)/2,y+1.10,.411,.21,.026,'#b3c8d8')
    # A distinct mat and threshold. The existing pavement stays in place.
    if hall:
        g.flat(x+np.sign(side)*(n+.766),z,1.16,door+.28,6.208,'#6c7678')
        for a in range(5):
            g.flat(x+np.sign(side)*(n+.35+.207*a),z,.024,door+.26,6.215,'#515c62')
    else:
        g.box(x,1.15,z+side*(n+.675),door+.41,.119,1.45,'#888f8c')
        for a in (-1,1):
            for i in range(1,4 if music else 3):
                u = x+a*4.9*i
                if music:
                    g.flat(u,-198.78,.122,7.68,1.203,'#838989')
                    g.flat(u,-208.135,.122,10.939,1.129,'#838989')
                else:
                    g.flat(u,z+10.9,.122,16.68,1.203,'#838989')
        for a in (3.6,8.55,13.5,18.45):
            sy = 1.132 if music and a>10.28 else 1.209
            g.flat(x,z+side*a,39.30 if music else 23.1,.094,sy,'#9da09b')


def _rail(g,A,B,height=1.03,glass=False):
    """An open guard, or individual glass lights with metal top and posts."""
    a = np.array(A,dtype='d')
    b = np.array(B,dtype='d')
    d = b-a
    run = np.linalg.norm(d)
    n = max(1,round(run/1.55))
    for i in range(n+1):
        q = a+d*i/n
        g.box(q[0],q[1]+height/2,q[2],.049,height+.027,.049,'#68787e')
    for h,t in ((height,.066),(.126,.037)):
        g.beam(a+[0,h,0],b+[0,h,0],t,t,'#718085')
    if glass:
        for i in range(n):
            u,v = a+d*(i+.027)/n,a+d*(i+.973)/n
            g.quad(u+[0,.141,0],v+[0,.141,0],v+[0,height-.038,0],u+[0,height-.038,0],CLEAR)
    else:
        step = d/run*.013
        for i in range(n):
            for k in range(1,8):
                p = a+d*(i+k/8)/n
                g.quad(p-step+[0,.128,0],p+step+[0,.128,0],
                       p+step+[0,height-.021,0],p-step+[0,height-.021,0],'#758185')


def _c6(g):
    # Viewed from the west, the low glazed volume starts about one third of
    # the way across the teaching block. The eastern door is under its gold end.
    g.begin('hz-detail-C6-court')
    a,b = -60.22,-19.86
    z,Z = -51.84,-47.59
    u,m = (a+b)/2,(z+Z)/2
    doors = (-45.25,-23.73)
    g.box(u,2.851,m,b-a,3.331,Z-z,'#3b5864')
    g.box(u,4.853,m+.098,b-a+.283,.694,Z-z+.41,'#a6b5ba')
    g.box(u,5.232,m+.105,b-a+.292,.095,Z-z+.435,EDGE)
    f = _Face(g,0,Z,1)
    for start,end in [(a,doors[0]-2.06),(doors[0]+2.06,doors[1]-2.06),(doors[1]+2.06,b)]:
        grid = np.linspace(start,end,round((end-start)/1.57)+1)
        for i,(x,X) in enumerate(zip(grid,grid[1:])):
            p = (x+X)/2
            f.pane(p,2.85,.051,X-x-.054,3.251,'#42636e' if i%2 else '#4a6772')
            f.pane(p,2.28,.095,X-x-.071,.092,BLUE)
            f.pane(p,2.28,.116,.21,.022,'#aac3d7')
        for x in grid:
            f.box(x,2.846,.096,.078,3.353,.153,METAL)
        f.box((start+end)/2,3.966,.133,end-start,.097,.129,METAL)
    for x in doors:
        _doors(f,x,1.203,.158,3.976,2.779,4)
        f.box(x,4.026,.25,4.038,.102,.15,EDGE)
        f.box(x,4.177,.557,4.83,.149,1.22,'#c4cece')
        for d in (-1.368,0,1.368):
            f.box(x+d,4.10,.72,.08,.031,.78,'#747f81')
        g.flat(x,Z+1.12,4.28,.918,1.208,'#707c7f')
        # Existing northern plinth lip ends at z=-43.27, y=1.19.
        for i in range(5):
            top = 1.19-.138*(i+1)
            p = -43.27+(i+.5)*.474
            g.box(x,(top+.32)/2,p,5.261,top-.32,.469,PAVING)
            g.flat(x,p+.18,5.211,.041,top+.008,'#879395')
        for v in (-2.455,2.455):
            g.flat(x+v,-45.26,.056,3.78,1.204,'#a3acaa')
    for x in (a,b):
        for p in (z+.55,z+1.86,z+3.14,Z-.08):
            g.box(x,2.843,p,.123,3.324,.081,METAL)
        _rail(g,(x,5.28,z+.41),(x,5.28,Z+.133),.932,True)
    _rail(g,(a+.08,5.28,Z+.185),(b-.08,5.28,Z+.185),.932,True)
    for p in np.linspace(a+.83,b-.83,22):
        f.pane(p,4.876,.317,.021,.61,'#8b999e')
    for A,B in [(a+.18,doors[0]-2.72),(doors[0]+2.72,doors[1]-2.72)]:
        g.box((A+B)/2,1.219,-45.286,B-A,.118,2.471,'#879e55')
        g.box((A+B)/2,1.253,-44.024,B-A+.088,.178,.126,'#dadbd1')
        for x in (A,B):
            g.box(x,1.248,-45.295,.119,.174,2.475,'#caced0')
        for x in np.arange(A+.55,B-.45,1.02):
            g.orb(x,1.361,-44.58,.58,.198,.466,'#709141',6,3)


def _north_court(s):
    # The court photos show a narrow, warm dark passage and two yellow-edged
    # rectangular pads, with broad pale paving on the pond side. Match only
    # the old north sheet, its dashes and its arrows, never the south walk.
    def marking(mat,v,lo,hi,mid):
        return ((lo[:,0]>-82.01)&(hi[:,0]<82.01)&(lo[:,2]>-41.65)&
                (hi[:,2]<-33.59)&(lo[:,1]>.478)&(hi[:,1]<.517))
    s.edit({70},marking,'hz-north-court-paving')
    g = s.static
    g.begin('hz-detail-teaching-forecourt')
    g.tile((-82,-43.255,82,-33.55),.371,'#cecac2')
    for p in np.arange(-81.4,81.8,1.44):
        g.flat(p,-38.41,.015,9.674,.381,'#b7b4ad')
    for q in (-42.221,-41.019,-39.817,-35.12,-33.968):
        g.flat(0,q,163.988,.022,.387,'#b9b8b2')
    g.tile((-82,-39.017,82,-36.034),.398,'#756d63')
    segments = [(-82,-70.96),(-50.41,31.953),(51.728,82)]
    for a,b in segments:
        g.flat((a+b)/2,-38.867,b-a,.065,.409,'#b79546')
        g.flat((a+b)/2,-36.147,b-a,.046,.412,'#aa904f')
    g.flat(0,-35.944,164,.139,.406,'#96958d')
    for x,X in ((-70.96,-50.41),(31.953,51.728)):
        u,w = (x+X)/2,X-x
        g.tile((x,-42.84,X,-36.05),.414,'#655f5c')
        g.border(u,-39.45,w-.196,6.602,.429,.125,'#dcaf35')
        g.flat(u,-39.597,w-.442,.067,.431,'#8c784b')
        for p in np.linspace(x+.486,X-.486,8):
            g.flat(p,-42.403,.169,.452,.434,'#c6a145')
    # Low timber flower boxes are visible beside the C6 approach and rail.
    from entry_hz import _planter
    _planter(g,-34.37,-34.75,.382,1.38)
    _planter(g,-61.59,-34.47,.382,1.17)


def _clear_halls(s):
    # All masks act on already registered local primitives, not whole
    # material batches. Limits retain the original structural end walls.
    def pick(mat,v,lo,hi,mid):
        def inside(x,y,z,X,Y,Z):
            return ((lo[:,0]>x)&(lo[:,1]>y)&(lo[:,2]>z)&
                    (hi[:,0]<X)&(hi[:,1]<Y)&(hi[:,2]<Z))
        if mat==34:
            # The two end walls of the former short central ramp.
            return inside(153.45,.13,247.70,163.53,1.79,252.08)
        if mat==35:
            # Two flights cut straight through the photographed terrace.
            return inside(130.48,.12,247.70,186.55,1.46,252.08)
        if mat==39:
            return inside(153.98,.27,247.72,163.02,1.56,252.08)
        result = np.zeros(len(v),dtype=bool)
        for region in (
             # North: platform stairs, planter placeholders, west return,
             # two-row name, square patches, low portal panels and frames.
             (25.68,.068,-238.31,33.97,4.091,-234.06),
             (78.75,.068,-238.31,87.04,4.091,-234.06),
             (18.30,.302,-235.92,92.69,1.24,-234.34),
             (16.62,4.48,-280.04,17.71,11.61,-237.38),
             (19.10,11.66,-275.46,91.11,13.19,-271.81),
             (23.41,7.40,-236.28,37.05,11.46,-235.97),
             (32.25,.081,-237.18,39.75,3.325,-236.73),
             (61.24,.081,-237.18,68.77,3.325,-236.73),
             # South: older cluster, two wide solid window patches and
             # primitive stair at odds with the continuous raised walk.
             (166.99,7.54,247.49,173.27,9.77,247.785),
             (181.75,7.40,247.541,184.67,10.561,247.65),
             (187.044,.187,233.849,189.88,4.692,240.86),
             (194.58,3.937,227.966,199.46,4.39,236.06),
             (198.02,4.397,209.76,198.22,5.67,228.02),
             (128.20,.085,247.13,135.76,3.332,247.61),
             (149.21,.085,247.13,156.76,3.332,247.61)):
            result |= inside(*region)
        # A horizontal cap over the southern recess had hidden its roof
        # opening. Only the panel over the last bay is replaced.
        result |= inside(160.91,7.32,248.01,167.05,11.67,248.05)
        # Two rails cross the old gap. Avoid removing the tops of the
        # surviving posts, which share their horizontal extents.
        rail = inside(198.04,4.63,178.14,198.18,5.62,227.87)
        result |= rail & ((abs(lo[:,1]-4.67)<.002)|(abs(hi[:,1]-4.77)<.002)|
                          (abs(lo[:,1]-5.50)<.002)|(abs(hi[:,1]-5.60)<.002))
        return result
    s.edit({34,35,39,70},pick,'hz-refectories-terraces')


# Uneven punched squares, traced from the southeast return of the southern
# dining hall. Offset pair and side length in tenths of a notional 7 × 7 grid.
_SQUARES = ((0,0,9),(18,0,4),(27,0,4),(34,0,4),(41,0,9),(57,0,19),
            (34,5,4),(18,15,4),(27,15,4),(34,10,4),(41,10,9),
            (12,23,9),(25,23,17),(49,20,9),(61,20,9),(12,34,4),
            (44,31,4),(49,31,4),(44,36,4),(56,31,9),(66,31,4),
            (26,43,9),(44,43,9),(56,43,9),(18,53,4),(11,58,4),
            (44,54,4),(49,54,4),(55,54,4),(61,54,4),(55,59,4),(61,59,4))


def _squares(f,u,y,n,scale,north=False):
    for i,(du,dv,ds) in enumerate(_SQUARES):
        if north:
            # The north canteen has its two largest panes at the left.
            du = 76-du-ds
            if i in (2,7,8,11,24,25):
                continue
        d = ds*scale
        a,b = u+scale*du+d/2,y-scale*dv-d/2
        f.box(a,b,n,d,d,.053,'#5c696b')
        f.pane(a,b,n+.034,d*.843,d*.843,'#304a55' if ds<9 else '#516b75')
        if north and ds>=17:
            _tilt(f,a,b,n+.054,d*.864,d*.873,.42)


def _tilt(f,u,y,n,w,h,out):
    A = f.point(u-w/2,y+h/2,n)
    B = f.point(u+w/2,y+h/2,n)
    C = f.point(u+w/2,y-h/2+.064,n+out)
    D = f.point(u-w/2,y-h/2+.064,n+out)
    f.g.quad(A,B,C,D,'#628595')
    for a,b in ((A,B),(B,C),(C,D),(D,A)):
        f.g.beam(a,b,.042,.043,'#50646c')


def _flight(g,start,end,w,count,col=PAVING):
    # treads between two known landings. Plate thickness is kept clear of
    # each neighbour so there are no coincident vertical sides.
    a = np.array(start)
    b = np.array(end)
    d = (b-a)/count
    onx = abs(d[0])>abs(d[2])
    for i in range(count):
        x,y,z = a+d*(i+.5)
        top = y+d[1]/2
        dx,dz = (abs(d[0])-.002,w) if onx else (w,abs(d[2])-.002)
        g.box(x,top-.103,z,dx,.206,dz,col)
        g.flat(x-.398*d[0],z-.398*d[2],.034 if onx else w-.122,
               w-.122 if onx else .034,top+.006,'#a6acaa')
    for sign in (-1,1):
        v = np.array([0,0,sign*(w/2-.07)]) if onx else np.array([sign*(w/2-.07),0,0])
        g.beam(a+v-[0,.171,0],b+v-[0,.171,0],.156,.231,'#969b98')
        _rail(g,a+v+[0,.062,0],b+v+[0,.062,0],.983)


def _ahu(g,x,z,y,angle=False):
    # White-cased rooftop equipment with a blue grille and a short duct.
    f = _Face(g,x,z,2 if angle else 1)
    f.box(0,y+.162,0,3.4,.327,2.18,'#989f9c')
    f.box(0,y+.916,0,3.21,1.358,1.97,'#c8d1cf')
    f.box(0,y+1.628,0,3.295,.114,2.042,WHITE)
    for sign in (-1,1):
        f.pane(0,y+.94,sign*.997,2.858,1.032,'#52707b')
        for v in (-1.4,-.458,.458,1.4):
            f.box(v,y+.945,sign*1.021,.073,1.093,.083,EDGE)
        for h in np.arange(.478,1.454,.133):
            f.pane(0,y+h,sign*1.036,2.807,.027,'#8ea1a3')
    f.box(-1.064,y+.361,-1.368,.87,.416,.824,'#c8cdca')


def _north(g):
    g.begin('hz-detail-north-canteen')
    # West: service tower, deep slit and return under the white wrapper.
    # The horizontal green line sits below the fins, not above them.
    f = _Face(g,17,0,-2)
    f.box(-273.57,5.906,.208,13.03,11.627,.77,WHITE)
    f.box(-265.694,7.424,.098,2.78,7.746,.454,'#426270')
    f.box(-265.694,11.465,.242,2.76,.551,.551,WHITE)
    for q in (-266.82,-265.89,-264.96):
        f.box(q,8.062,.419,.157,6.26,.505,FINS)
    f.box(-250.175,9.349,.064,28.072,4.639,.674,WHITE)
    f.box(-250.202,5.875,.036,28.137,2.396,.28,'#436473')
    f.box(-251.435,4.26,.197,30.59,.807,.596,WHITE)
    f.box(-251.441,4.71,.202,30.584,.145,.752,'#679041')
    f.box(-249.1,2.002,-.44,23.79,3.87,1.044,'#c9ae86')
    for q in np.linspace(-263.97,-236.52,22):
        f.box(q,5.914,.301,.173,2.284,.594,FINS)
        f.pane(q+.572,5.968,.191,.075,2.304,'#233f4a')
    for q in np.arange(-260.33,-237.99,1.73):
        f.pane(q,2.021,.094,.022,3.706,'#b59a73')
    for h in np.arange(.69,3.84,.644):
        f.pane(-249.12,h,.104,23.34,.022,'#b19573')
    for p in np.linspace(-279.02,-277.55,4):
        for i in range(5):
            if (int(abs(p)*4)+i)%3:
                f.pane(p,10.68-i*.49,.608,.223,.272,'#52707b')
    # Side stairs below the tall slot. Its landing stays within the tower gap.
    _flight(g,(14.98,.175,-263.72),(17.72,1.474,-263.72),3.565,8)
    g.box(18.28,.798,-263.72,1.11,1.344,3.569,PAVING)
    front = _Face(g,0,-237.4,1)
    front.box(21.54,1.988,.334,9.135,3.812,.837,'#cfb58e')
    for q in np.arange(17.3,25.47,1.55):
        front.pane(q,2.05,.774,.023,3.612,'#b09574')
    for h in np.arange(.63,3.86,.63):
        front.pane(21.561,h,.781,8.984,.021,'#b99f7d')
    for u in (36.,65.):
        front.pane(u,2.626,.72,7.33,2.565,'#334950')
        _doors(front,u,1.461,.81,6.95,2.372,6)
    # South-facing folded band. Retain the existing brown fins and the
    # sloping sill. Add the visible transverse glazing in the two upper bays.
    for u in np.arange(17.91,93.85,1.33):
        k = min(1.,max(0.,(u-45)/16))
        bottom,top = 4.68+k*2.58,7.04+k*3.69
        front.pane(u,bottom+.452*(top-bottom),.681,1.29,.066,'#7d949a')
    for u in (53.85,55.16,63.63,72.53,82.11,89.62):
        k = min(1.,max(0.,(u-45)/16))
        _tilt(front,u,6.54+k*3.65,.734,.78,.605,.426)
    for u in np.arange(18.27,41.4,1.53):
        front.pane(u,9.354,1.145,.021,4.391,'#cbd0cb')
    for h in np.arange(7.482,11.33,.684):
        front.pane(30.96,h,1.154,27.53,.015,'#d0d3cd')
    _squares(front,18.29,10.992,1.193,.049,True)
    for title,u,y,w,h in [('北区食堂',27.126,10.163,7.07,1.122),
                           ('RESTAURANT UNIVERSITAIRE NORD',31.04,9.034,14.86,.506),
                           ('NORTH CANTEEN',27.67,8.301,8.15,.484)]:
        front.text(title,u,y,1.327,w,h,ink='#334957')
    # A raised strip-paved terrace and west-facing short stair sit behind the
    # street edge. Stop the steel fence at the stair opening.
    g.box(58.24,.859,-235.239,66.68,1.16,4.912,'#a19e95')
    g.flat(58.24,-235.239,66.67,4.893,1.461,'#d0ccc4')
    for p,w in ((-233.257,.318),(-234.168,.182),(-235.537,.462),(-236.605,.154)):
        g.flat(58.24,p,66.61,w,1.474,'#858986')
    _flight(g,(22.38,.305,-234.067),(24.89,1.459,-234.067),2.39,7)
    _rail(g,(25.022,1.464,-232.865),(91.422,1.464,-232.865))
    _rail(g,(25.001,1.462,-235.376),(25.001,1.462,-236.55))
    _rail(g,(91.482,1.467,-232.918),(91.482,1.467,-236.62))
    # A second flight follows the rising east end of the folding strip.
    _flight(g,(67.36,1.472,-235.262),(77.65,4.355,-235.262),2.47,19)
    g.box(84.83,4.178,-235.262,14.244,.344,2.495,'#d6d5cf')
    g.raw([(67.94,1.454,-234.217),(77.857,1.454,-234.217),(77.857,4.064,-234.217)],
          [(0,1,2)],'#c4ad8c')
    for u in (77.683,91.186):
        g.box(u,2.723,-235.268,.353,2.564,2.401,'#cdbb9f')
    _rail(g,(77.814,4.354,-234.073),(91.876,4.354,-234.073))
    front.pane(84.51,5.292,.743,12.48,2.337,'#4b6976')
    _doors(front,84.51,4.35,.87,5.29,2.095,4)
    for x,z in [(24.4,-269.16),(29.12,-269.16),(34.11,-269.16),(79.14,-272.11),
                (83.24,-272.11),(87.32,-272.11),(76.54,-248.4),(81.,-248.4),
                (23.36,-247.72),(27.84,-247.72),(32.12,-247.72)]:
        _ahu(g,x,z,11.58)
    for x,z,l in ((29.18,-271.18,14.26),(83.19,-274.18,12.11),(28.01,-249.79,13.32)):
        g.box(x,11.973,z,l,.492,.867,'#afb9ba')
    # The narrow shrub border is attached to the pale service base.
    for x,z,n,dx,dz in ((15.98,-259.49,20,0,1.067),(17.33,-236.42,5,1.036,0)):
        for i in range(n):
            u,v = x+dx*i,z+dz*i
            g.orb(u,.418,v,.758,.569+.133*sin(i*2.22),.728,
                  ('#7d9745','#819b4d','#699146')[i%3],7,3)


def _south(g):
    g.begin('hz-detail-south-canteen')
    f = _Face(g,0,246.9,1)
    # The blank southeast block has small, unequal openings near its corner.
    # The larger awning lights are over the descending gallery to the west.
    for u in np.arange(167.544,186.84,1.728):
        f.pane(u,6.48,.642,.018,9.95,'#c7cdcb')
    for h in np.arange(1.857,11.432,.818):
        f.pane(177.01,h,.649,19.946,.016,'#cbd0cb')
    _squares(f,181.064,10.651,.684,.064)
    f.box(163.978,9.342,.913,5.983,3.806,.373,'#405561')
    for u in np.linspace(161.018,166.935,5):
        f.box(u,9.473,1.152,.11,3.612,.157,'#80959b')
    for h in (7.659,9.001,10.414):
        f.box(163.974,h,1.178,5.94,.098,.162,METAL)
    f.box(163.994,11.01,1.167,5.965,1.057,.178,WHITE)
    for u in (162.998,164.468):
        _tilt(f,u,9.69,1.263,1.171,1.207,.521)
    # Fine seams on the white folded fascia. The bottom and top follow the
    # original sill/soffit profile rather than a repeated straight strip.
    for u in np.arange(122.68,160.7,1.363):
        k = min(1.,max(0.,(u-140)/21))
        h = 10.81-3.47*k
        f.pane(u,(11.612+h)/2,1.147,.019,11.457-h,'#ccd0cd')
    # Restore the walkway across the east-side gap in the older model.
    # Underside columns and the end wall leave the underside readable.
    for y in (4.72,5.55):
        g.box(198.11,y,193.943,.11,.10,31.586,'#6b777a')
    g.box(198.11,4.973,209.686,.082,1.159,.082,'#667578')
    g.box(192.579,4.026,225.854,10.93,.591,32.291,'#b7bbb7')
    for i in range(11):
        g.flat(187.618+.991*i,225.86,.961,32.247,4.393,
               ('#babcbd','#d1d1cd','#a3a7a8','#c2c5c4','#d2d1cc')[i%5])
    for q in (212.77,221.32,229.87,238.42):
        for p in (188.23,196.274):
            g.box(p,1.943,q,.494,3.645,.521,'#c4c6c1')
    for q in (216.683,231.97,238.126):
        g.flat(192.54,q,10.867,.209,4.409,'#777f83')
    # The photographed opening is on the raised walk. Keep separate rows
    # of vertical fins on the east wall and add only a few movable sashes.
    east = _Face(g,187,0,2)
    for q in (215.578,218.734,226.109,231.341,232.385,235.54,239.71):
        _tilt(east,q,9.256,.488,.74,.787,.421)
    for q in (218.736,223.981,227.12,229.221,230.272,233.425,235.53):
        _tilt(east,q,6.36,.49,.726,.737,.408)
    east.box(243.812,5.767,.361,3.693,2.736,.187,'#46586a')
    _doors(east,243.812,4.39,.481,3.22,2.51,4)
    g.box(188.978,4.086,243.859,3.94,.596,3.73,'#c0c1ba')
    _rail(g,(187.544,4.392,245.596),(190.869,4.392,245.596))
    _rail(g,(190.909,4.388,245.538),(190.909,4.388,242.134))
    _flight(g,(194.521,.213,250.43),(194.521,4.387,242.011),6.93,21)
    _rail(g,(187.53,4.395,209.802),(197.945,4.395,209.802))
    # One continuous, striped southern forecourt instead of two solid stair
    # blocks cutting through the facades. Its original back edge is retained.
    g.box(156.176,.806,249.903,63.253,1.247,4.313,'#bbb4a7')
    g.flat(156.176,249.903,63.231,4.304,1.453,PAVING)
    for q,d in ((248.234,.279),(249.572,.227),(250.942,.305),(251.621,.168)):
        g.flat(156.176,q,63.189,d,1.461,'#969b9b')
    # Brighter stone upstand under the eastern landing of the outside stairs.
    g.box(157.391,1.565,249.513,7.405,.191,4.024,'#d9d4c9')
    g.box(157.401,1.678,251.513,7.413,.226,.222,'#cfcbbe')
    _rail(g,(153.78,1.704,251.512),(161.041,1.704,251.512))
    _rail(g,(161.060,1.662,251.439),(161.060,1.662,247.887))
    _flight(g,(153.681,1.661,249.05),(141.285,4.334,249.05),2.55,19)
    g.box(135.193,4.146,249.05,12.161,.36,2.666,'#c5c6bf')
    g.raw([(153.708,1.452,250.187),(141.066,1.452,250.187),(141.066,4.12,250.187)],
          [(0,1,2)],'#cdbd9e')
    for u in (129.42,140.928):
        g.box(u,2.719,249.06,.388,2.534,2.43,'#d1c1a6')
    _rail(g,(129.197,4.344,250.235),(141.134,4.344,250.235))
    _rail(g,(129.146,4.343,250.153),(129.146,4.343,247.787))
    f.pane(133.30,2.673,.559,5.29,2.435,'#374b52')
    _doors(f,133.30,1.452,.642,5.123,2.356,4)
    f.pane(139.211,2.663,.591,1.09,2.409,'#384b52')
    _doors(f,139.211,1.452,.642,.994,2.329,1)
    f.awning(133.30,3.835,.508,5.938,1.618,glass=True)
    f.pane(135.03,5.405,.681,11.476,2.373,'#425e69')
    _doors(f,135.042,4.339,.784,4.335,2.242,4)
    _rail(g,(125.31,1.461,251.964),(153.561,1.461,251.964))
    _rail(g,(161.323,1.462,251.964),(187.432,1.462,251.964))
    # East-side rooftop services seen in the oblique view. Reuse the long
    # existing northern equipment row and connect a separate shorter run.
    for q in (214.127,218.619,223.106,227.591,232.082,236.576):
        _ahu(g,183.714,q,11.611,True)
    g.box(181.684,12.105,225.631,.988,.453,25.172,'#a8b4b5')
    for q in np.arange(213.906,238.04,2.42):
        g.box(181.685,12.101,q,1.042,.492,.067,'#879497')
    # The long inner court is an existing open void. Frame the recessed
    # strip glazing and leave its 3.69 m deck in place.
    for c,lo,hi in [
            (_Face(g,0,219.399,1),138.16,170.84),
            (_Face(g,0,235.831,-1),138.16,170.84),
            (_Face(g,138.,0,2),219.686,235.546),
            (_Face(g,171.,0,-2),219.686,235.546)]:
        for u in np.linspace(lo,hi,round((hi-lo)/1.74)+1):
            c.box(u,6.501,.112,.072,4.673,.081,DARK)
        c.box((lo+hi)/2,6.557,.137,hi-lo+.047,.089,.086,'#839295')
        c.box((lo+hi)/2,8.927,.055,hi-lo+.053,.245,.39,EDGE)


def build(s):
    _clear_entries(s)
    _clear_halls(s)
    _north_court(s)
    g = s.static
    for door in _PORTS:
        _portal(g,*door)
    _c6(g)
    _north(g)
    _south(g)
    def camera(code,building,title,text,eye,target,fov):
        return dict(id=building,code='refine-hz-'+code,title=title,description=text,
                    url=VR,eye=eye,target=target,fov=fov)
    return [
        camera('conference','C1','会议中心 · 南侧门廊',
               '沿两侧草坡之间的通道走到门前，六扇玻璃门上方是分格玻璃雨篷和三行银色馆名。',
               [-49.64,3.7,200.4],[-49.14,4.02,186.28],46),
        camera('administration','C1','行政中心 · 大厅西侧',
               '行政中心的门厅面向图书馆。门框内侧有一排窄玻璃门，头顶的玻璃雨篷由金属肋分格。',
               [-8.16,8.07,155.47],[-19.05,9.26,156.6],51),
        camera('library','C2','图书馆 · 大厅东侧',
               '入口面对行政中心。三语馆名下方是深色金属挑檐，透过门扇可以看到厅内的蓝色球体与白色弧线。',
               [8.46,8.18,157.26],[19.51,9.23,156.6],50),
        camera('auditorium','C8','音乐厅 · 北广场',
               '音乐厅在大台阶西侧。入口上方的浅色挑檐沿玻璃长窗展开，门前铺地用深色石材分格。',
               [-46.55,4.24,-206.1],[-50.6,3.94,-193.82],50),
        camera('teaching-three','C6','教学三号楼 · 南侧前厅',
               '从中庭向北看，低矮玻璃门厅沿教学楼展开，屋顶有一排透明栏板。两组门分别位于玻璃窗带和金色墙板下方。',
               [-65.6,4.92,-21.71],[-40.6,6.25,-47.65],51),
        camera('north-dining','N-CANTEEN','北区食堂 · 西南转角',
               '白色外墙在西南角折转，深红竖片下是一线绿边。沿短梯可到南侧条纹铺地的露台。',
               [-2.8,15.23,-214.24],[25.8,6.66,-236.39],51),
        camera('south-dining','S-CANTEEN','南区食堂 · 折廊外梯',
               '南立面的白色斜廊与室外楼梯方向相同，东端浅色墙上散布着大小不同的方窗。',
               [188.7,20.1,272.1],[162,6.31,246.85],50),
        camera('south-walk','S-CANTEEN','南区食堂 · 二层步道',
               '南区食堂与宿舍之间有一段开阔的条纹铺地。靠食堂的一侧能看见两排红褐色遮阳片和外开窗。',
               [197.11,9.14,254.18],[188.13,6.81,233.8],55),
    ]
