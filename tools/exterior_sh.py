"""Exterior of the four Shahe research towers, in campus coordinates.

The street elevations and the court do not repeat the same window pattern.
See evidence/exterior-sh.json for the image correspondences. Model units are
metres. Calibration of a facade does not give the depth of its reveals.
"""
from collections import Counter
from math import pi
from pathlib import Path
from types import SimpleNamespace
import json

import numpy as np
from refine_sh import _Face, _glazing
from sitekit import Geometry
import second_sh

FILE = 'evidence/exterior-sh.json'
SRC = json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
# Feet and connecting podiums retained from the registered campus drawing.
TOWERS = ((-385.7,81.,-339.,115.8),(-447.,98.5,-412.,159.3),
          (-441.,226.6,-387.2,261.),(-362.2,195.3,-327.,248.))
LINKS = ((-412.,111.65,-385.7,119.1),(-439.2,159.3,-415.,226.6),
         (-387.2,227.3,-362.2,234.6))
STONE = 'lining:#dcdcd7'
GAP = '#a1a4a4'
SEAL = '#374957'
GLASS = ('pane:#577487','pane:#627d8f','pane:#688594','pane:#536d7e')
ANGLE = {'south':0.,'north':pi,'east':-pi/2,'west':pi/2}


def _retire(s):
    """Replace these seven solids, their fittings and the former facade pass."""
    def select(mat,t,lo,hi,mid):
        mask = np.zeros(len(t),bool)
        for x,z,X,Z in TOWERS+LINKS:
            mask |= ((lo[:,0]>x-2.91)&(hi[:,0]<X+2.91)&
                     (lo[:,2]>z-2.91)&(hi[:,2]<Z+2.91))
        return mask & (lo[:,1]>-.05) & (hi[:,1]<46.1)

    count = len(s.strip)
    s.edit({12,16,17,25,34,35,36,53},select,'sh-retire-research-elevations')
    removed = sum(row['removed'] for row in s.strip[count:])
    # Reproduce just the two displaced sets of additions. Only discard whole
    # pieces where both the colour and all vertex bytes agree. Leave the
    # cut-outs, landscaped grade, stairs, glazing and subgrade walls intact.
    patches = Geometry(s.key)
    patches.begin('sh-research-facades')
    second_sh._tower_details(patches)
    second_sh._paired_returns(SimpleNamespace(static=patches,edit=lambda *args:None))
    g = s.static
    for color,pieces in patches.parts.items():
        old = Counter(a.tobytes() for a in pieces)
        keep = []
        for a in g.parts[color]:
            key = a.tobytes()
            if old.get(key,0):
                old[key] -= 1
            else:
                keep.append(a)
        assert not +old, color
        if keep:
            g.parts[color] = keep
        else:
            del g.parts[color]
    for key,n in patches.stats.items():
        assert g.stats[key]==n, key
        del g.stats[key]
    return removed,sum(patches.stats.values())


def _faces(g,r):
    x,z,X,Z = r
    for side,u,v,w in (('south',(x+X)/2,Z,X-x),('east',X,(z+Z)/2,Z-z),
                       ('north',(x+X)/2,z,X-x),('west',x,(z+Z)/2,Z-z)):
        face = _Face(g,u,v,side)
        face.half = w/2
        yield face,w


def _pier(f,a,b,base,top,depth,tone=STONE,front=0.):
    """Three surfaces. The base and crown terminate against solid bands."""
    p = f.p
    f.pane((a+b)/2,(base+top)/2,front,b-a,top-base,tone)
    for u in (a,b):
        # At each outside corner the adjacent wall already closes the pier.
        if abs(abs(u)-f.half)<1e-5:
            continue
        f.g.quad(p(u,base,front),p(u,base,-depth),p(u,top,-depth),
                 p(u,top,front),'#b7bdbe')
    # Panel arrises are very fine in the oblique photos. Use a shallow
    # joint only on the wide solid returns and at the foot of each pier.
    if top<10.:
        for k in range(1,int(top)):
            if base+.12 < k*1.047 < top-.089:
                f.pane((a+b)/2,k*1.047,front+.012,b-a-.012,.018,'#adb1af')
    if b-a>2.4 and top<10.:
        n = round((b-a)/1.36)
        for j in range(1,n):
            f.pane(a+(b-a)*j/n,(base+top)/2,front+.017,.02,top-base,GAP)


def _windows(g,variant):
    # One eight-storey vertical composed of four paired openings. The light
    # reflected by the two panes is interrupted by the dark narrow vent.
    f = _Face(g,0,0,'south')
    for k in range(4):
        sill = 10.56+8.40*k
        f.pane(0,sill+3.96,-.193,1.493,7.93,SEAL)
        for j in range(2):
            y = sill+.045+3.924*j
            f.pane(0,y+1.944,-.172,1.395,3.872,GLASS[(variant+3*k+j)%4])
            f.pane(0,y+3.298,-.137,1.406,.064,'#405369')
            f.pane(0,y+3.508,-.135,.049,.364,'#758493')
            f.pane(0,y+2.012,-.140,.056,3.855,SEAL)
            if (variant+2*k+3*j)%7 != 0:
                f.pane(.368,y+1.956,-.114,.571,1.726,'#354b5d')
                f.pane(.383,y+1.99,-.092,.477,1.573,'#465c70')
                f.pane(.625,y+1.982,-.071,.031,1.623,'#91a3ae')
            f.pane(0,y+.984,-.127,1.376,.045,'#485c66')
        f.pane(0,sill+3.963,-.123,1.461,.103,'#536978')
        f.pane(0,sill+.063,-.094,1.477,.066,'#768897')
        # Horizontal sill and head surfaces expose the depth at oblique angles.
        for h in (sill,sill+7.92):
            if (k==0 and h==sill) or (k==3 and h!=sill):
                continue  # The full-width bands already close these two ends.
            g.quad((-.741,h,.011),(.741,h,.011),(.741,h,-.205),(-.741,h,-.205),
                   '#adb3b5' if h==sill else '#899399')
        if k!=3:
            f.pane(0,sill+8.16,0.,1.48,.48,STONE)


def _recess(f,u,width,narrow):
    """Full-depth slots on the short ends, wider glazed loggias elsewhere."""
    f.pane(u,27.13,-1.091,width+.015,33.258,'#263340')
    for j in range(8):
        y = 10.565+j*4.20
        f.pane(u,y+1.90,-1.051,width-.108,3.327,
               'pane:#344f60' if narrow else 'pane:#426277')
        for i in range(1,2 if narrow else 5):
            v = u+width*(i/(2 if narrow else 5)-.5)
            f.pane(v,y+1.916,-1.006,.084,3.378,'#74848b')
        f.block(u,y+.069,-.536,width+.016,.309,1.109,'#a2acad')
        f.pane(u,y+.08,.026,width-.008,.211,'#bdc3c1')
        f.pane(u,y+.705,-.163,width-.118,.949,'cover:#8ba9a9')
        f.block(u,y+1.197,-.141,width-.063,.054,.076,'#7c898b')
        if not narrow:
            for k in (-1,0,1):
                f.pane(u+k*width*.244,y+.70,-.124,.057,.939,'#8d9b99')


def _upper(s,f,width,n,slot):
    # slot=(position from viewer left, number of occupied pitches).
    # On the signed gable there are nine windows and a single dark slot,
    # followed by a wider blank return. Do not add a window over the sign.
    pitch = (width-1.44)/n
    prev = -width/2
    for j in range(n):
        if slot and (slot[0]<j<sum(slot) or
                     slot[1]==1 and (j>slot[0] if slot[0]==9 else j<slot[0])):
            continue
        u = pitch*(j-(n-1)*.5)
        special = slot and j==slot[0]
        if special:
            narrow = slot[1]==1
            w = 2.134 if narrow else 3*pitch-1.32
            u += (slot[1]-1)*pitch/2
        else:
            w = 1.48
        _pier(f,prev,u-w/2,10.56,43.68,1.154)
        if special:
            _recess(f,u,w,narrow)
        else:
            kind = (j*5+n)%7 in (0,3)
            name = s.kit('Shahe | two-storey light '+('B' if kind else 'A'),
                         lambda g:_windows(g,int(kind)))
            s.place(name,*f.p(u,0,0),angle=ANGLE[f.direction])
        prev = u+w/2
    _pier(f,prev,width/2,10.56,43.68,1.154)
    if slot and slot[1]==1:
        return ((slot[0]-(n-1)*.5)*pitch,2.134)
    return None


def _curtain(f,u,w,n,entrance=False,link=False):
    # Each floor of the two-storey base has its own top light. The floor
    # edge behind the curtain wall shows as a grey green shadow box.
    d = -.317 if link else -.425
    bottom,top = .15,9.438
    for j in range(n):
        v = u+w*((j+.5)/n-.5)
        for r,(y,Y) in enumerate(((bottom,4.238),(5.537,top))):
            if entrance and not r:
                continue
            f.pane(v,(y+Y)/2,d,w/n,Y-y,GLASS[(2*j+r+j//3)%4])
            f.pane(v,Y-.734,d+.031,w/n-.037,.075,'#758992')
            if r:
                f.pane(v,y+1.363,d+.023,w/n-.026,.058,'#829597')
        if j:
            f.pane(v-w*.5/n,7.488 if entrance else 4.794,d+.048,.073,
                   3.897 if entrance else 9.273,'#46555d')
    f.pane(u,4.888,d+.071,w,1.303,'#879394' if not link else '#a9b0ae')
    for j in range(1,n):
        v = u+w*(j/n-.5)
        f.pane(v,4.888,d+.087,.021,1.288,'#717c7f')
    for y in (4.231,5.551):
        f.pane(u,y,d+.105,w,.055,'#6e7d7f')
    if not entrance:
        f.block(u,.257,-.217,w+.004,.323,.442,'#777f7c')


def _entry(g,f,u,w,plaque):
    x,_,z = f.p(u,0,0)
    e = _Face(g,x,z,f.direction)
    _glazing(e,w-.135,.194,4.242,-.399,8,4)
    e.block(0,.104,1.082,w+.124,.202,3.59,'#bbb9b2')
    for j in range(1,4):
        e.block(0,.212,2.744-j*.74,w-.037,.016,.022,'#9b9d9c')
    # The slab crosses both side piers. A return along its edge hides
    # the darker underside where it enters the glazed curtain.
    e.block(0,4.563,1.27,w+3.113,.346,3.519,'#b7bdbd')
    e.block(0,4.766,1.308,w+3.166,.111,3.528,'#dbded9')
    e.block(0,4.423,3.063,w+3.203,.363,.113,'#c8cccb')
    e.block(0,4.341,1.518,w+1.12,.105,2.898,'#919899')
    for j in (-2,-1,0,1,2):
        e.block(w*j*.194,4.273,2.171,.314,.038,.124,'#f2ede0')
    if plaque:
        e.block(w/2+.67,2.114,.065,1.053,.749,.114,'#7a7c7d')
        e.pane(w/2+.67,2.114,.135,.971,.676,'#303d43')
        for j in (-1,1):
            for k in (-1,1):
                e.pane(w/2+.67+j*.428,2.114+k*.271,.147,.025,.025,'#cbcabe')


def _base(f,width,n,slot,door,plaque):
    # The main glazing bays group the vertical windows in threes.
    start,end = -width/2,width/2
    if slot:
        u,w = slot
        f.pane(u,4.812,-.485,w,9.299,'pane:#374954')
        for y in (4.302,5.432):
            f.pane(u,y,-.438,w,.161,'#889392')
        if u<0:
            _pier(f,start,u-w/2,.018,9.44,.664)
            start = u+w/2
        else:
            _pier(f,u+w/2,end,.018,9.44,.664)
            end = u-w/2
    count = 3 if slot else n//3
    pitch = (end-start-1.417)/count
    a = start+1.417
    _pier(f,start,a,.018,9.44,.664)
    for j in range(count):
        b = start+(j+1)*pitch
        u,w = (a+b)/2,b-a
        _curtain(f,u,w,6,j==door)
        if j==door:
            _entry(f.g,f,u,w,plaque)
        a = b+1.417
        _pier(f,b,a,.018,9.44,.664)


def _cover(g,x,z,X,Z,base,h,tone='#d8d8d1'):
    """The prominent pale raised rectangles visible above the roof surface."""
    a,b = (x+X)/2,(z+Z)/2
    g.box(a,base+h*.5,b,X-x,h,Z-z,tone)
    g.box(a,base+h+.047,b,X-x+.102,.097,Z-z+.102,'#e0e1da')
    # Very narrow joints across the raised covers.
    count = max(1,round(max(X-x,Z-z)/3.25))
    for j in range(1,count):
        if X-x>Z-z:
            g.flat(x+(X-x)*j/count,b,.037,Z-z-.025,base+h+.108,'#b6b9b5')
        else:
            g.flat(a,z+(Z-z)*j/count,X-x-.025,.037,base+h+.108,'#b6b9b5')


def _roof_unit(g):
    g.box(0,.533,0,2.317,1.13,2.786,'#a4afaf')
    g.box(0,1.138,0,2.409,.144,2.861,'#c7cecb')
    g.flat(0,0,2.02,2.438,1.221,'#899796')
    for a in (-.69,.69):
        g.disk(0,a,.501,1.248,'#475758',12)
        g.arc(0,a,.451,1.272,.057,'#aab5b0',n=12)
        for k in (-1,0,1):
            g.flat(k*.211,a,.044,.77,1.29,'#768483')
    for side in (-1,1):
        f = _Face(g,0,side*1.393,'south' if side==1 else 'north')
        for k in range(5):
            f.pane(0,.202+.159*k,.017,2.059,.064,'#6e8080')


def _crown(s,num,r):
    g = s.static
    x,z,X,Z = r
    cx,cz = (x+X)/2,(z+Z)/2
    base = 44.295
    g.box(cx,43.995,cz,X-x,.63,Z-z,STONE)
    g.flat(cx,cz,X-x-.57,Z-z-.57,base+.03,'#a5adac')
    # Short return parapets and a continuous cap.
    for f,w in _faces(g,r):
        rise = .005 if f.nx else 0.
        f.block(0,44.657-rise,-.112,w+(-.474 if f.nx else .044),.714,.262,'#d3d5d0')
        f.block(0,45.02-rise,-.124,w+(-.534 if f.nx else .052),.087,.30,'#ecebe5')
        f.pane(0,44.036,.017,w-.009,.034,GAP)
    # Tall side screens. The completion flight shows the roof behind them
    # as a recess, with a low strip across the short ends.
    a,b,A,B = x+3.942,z+3.936,X-3.942,Z-3.936
    for f,w in _faces(g,(a,b,A,B)):
        long = (w>max(X-x,Z-z)*.762)
        height = 1.65 if long else 1.337
        f.block(0,base+.5*height-(.005 if f.nx else 0.),0,w+.084,height,.137,'#aeb5b5')
        f.block(0,base+height+.017,0,w+.126,.068,.217,'#d1d4d3')
        n = round(w/2.095)
        for j in range(n+1):
            f.pane(w*(j/n-.5),base+height/2,.073,.068,height,'#838f94')
    unit = s.kit('Shahe | equipment pair',_roof_unit)
    if num in (1,3):
        _cover(g,a+1.043,B-11.707,A-1.153,B-1.342,base,1.511)
        # Bright equipment concentrated at one side of a dark channel.
        left = a+2.68 if num==1 else a+6.741
        for j in range(6 if num==1 else 7):
            px = left+3.36*j
            s.place(unit,px,base,b+2.34)
            g.box(px,base+.357,b+5.012,.672,.68,3.39,'#c1c7c5')
        for j in range(2):
            _cover(g,A-5.886,b+.89+3.174*j,A-1.25,b+3.391+3.174*j,base,1.411)
        g.box((left+A-8.7)/2,base+.273,b+7.681,A-left-6.758,.545,1.138,'#c7cdca')
        g.box(A-6.573,base+.394,b+4.096,.838,.781,7.601,'#d9ddda')
    elif num==2:
        _cover(g,A-12.566,b+1.377,A-1.099,b+31.302,base,1.59)
        _cover(g,A-12.342,b+33.72,A-1.145,B-3.256,base,1.499)
        for j in range(9):
            s.place(unit,a+2.283,base,b+2.836+3.347*j,angle=pi/2)
        for i in (0,1):
            g.box(a+6.39+i*1.688,base+.345,b+16.915,.806,.692,31.267,'#c8cdca')
        for j in range(3):
            _cover(g,a+.918+j*3.33,B-6.618,a+3.623+j*3.33,B-.944,base,1.284)
        g.box(a+6.288,base+.415,b+34.837,10.918,.847,1.543,'#c4cbcb')
    else:
        _cover(g,a+1.391,b+4.159,a+10.71,b+17.684,base,1.556)
        _cover(g,a+1.36,B-10.747,a+8.94,B-1.033,base,1.265)
        for i in (0,1):
            _cover(g,A-7.676+i*3.422,B-5.403,A-4.779+i*3.422,B-1.03,base,1.297)
        # Several pale doglegs are legible in the January overhead image.
        # Preserve those silhouettes. Service functions are not inferred.
        for j in range(4):
            p,q = a+8.12+j*2.473,b+19.091+j*2.958
            h = base+.701+.024*j
            g.box((p+A-2.879)/2,h,q,A-p-2.879,1.133,1.193,'#cdd2cf')
            g.box(p,h+.016,(q+B-7.816)/2,1.243,1.16,B-7.816-q,'#d1d7d3')
            g.beam((p,h+.084,q+.948),(p+.876,h+.084,q),1.186,1.181,'#d4d8d3')
        for i in range(4):
            s.place(unit,A-4.702,base,b+2.468+i*3.472,angle=pi/2)


def _tower(s,num,r):
    g = s.static
    x,z,X,Z = r
    cx,cz = (x+X)/2,(z+Z)/2
    g.begin('Shahe | research 0%d elevations'%num)
    g.box(cx,4.707,cz,X-x-1.114,9.512,Z-z-1.114,'#334551')
    g.box(cx,10.,cz,X-x,1.12,Z-z,STONE)
    g.box(cx,27.116,cz,X-x-2.282,33.184,Z-z-2.282,'#243d47')
    # Gable recesses and the four wider loggias as seen from outside.
    slots = {(1,'north'):(3,3),(1,'west'):(9,1),(1,'east'):(2,1),
             (2,'west'):(3,3),(2,'south'):(9,1),
             (3,'north'):(3,3),(3,'west'):(9,1),(3,'east'):(2,1),
             (4,'north'):(9,1),(4,'east'):(3,3),(4,'south'):(2,1)}
    doors = {(1,'south'):1,(2,'east'):3,(3,'north'):2}
    for f,w in _faces(g,r):
        key = num,f.direction
        n = (15,21,18,18)[num-1] if w>40 else 12
        slot = _upper(s,f,w,n,slots.get(key))
        _base(f,w,n,slot,doors.get(key),num==1)
        if key==(2,'east'):
            g.label('二号楼',f.p(-27.774,10.02,.049),2.892,'#433e71','east')
        if key==(4,'north'):
            g.label('四号楼',f.p(12.948,10.017,.049),2.935,'#2a4063','north')
            f.block(14.036,2.262,.053,1.424,.921,.092,'#687275')
            f.pane(14.036,2.262,.108,1.319,.813,'#314248')
    g.begin('Shahe | research 0%d roof'%num)
    _crown(s,num,r)


def _links(s):
    g = s.static
    g.begin('Shahe | research gallery and podium')
    for i,r in enumerate(LINKS):
        x,z,X,Z = r
        wide = i==1
        dx,dz = (.51,-.63) if wide else (-.63,.51)
        cx,cz = (x+X)/2,(z+Z)/2
        g.box(cx,4.696,cz,X-x-2*dx,9.504,Z-z-2*dz,'#293f50')
        # A light open railing stands above the two shorter roofs.
        g.box(cx,9.937,cz,X-x-.037,1.013,Z-z-.037,'#d7d9d4')
        g.flat(cx,cz,X-x-.327,Z-z-.322,10.452,'#bfc3bf')
        for f,w in _faces(g,r):
            if bool(f.nx)!=wide:
                continue
            n = 7 if wide else 3
            span = w/n
            for j in range(n):
                u = (j+.5-n/2)*span
                _curtain(f,u,span-1.14,6,link=True)
            for j in range(n+1):
                u = (j-n/2)*span
                _pier(f,max(u-.57,-w/2),min(u+.57,w/2),.012,9.438,.578)
            if not wide:
                f.pane(0,10.853,-.164,w-.105,.873,'cover:#adbfc3')
                f.block(0,11.303,-.17,w-.091,.048,.088,'#9ca6a6')
                for v in np.linspace(-w/2+.101,w/2-.101,1+round(w/1.78)):
                    f.pane(v,10.869,-.13,.054,.915,'#859193')
        if wide:
            _cover(g,x+3.07,z+17.08,x+11.074,z+24.111,10.45,1.794)
            _cover(g,x+6.27,z+30.63,x+20.216,z+46.802,10.45,.962,'#bbc2c1')
            for j in range(2):
                for k in range(4):
                    s.place('Shahe | equipment pair',x+4.531+3.47*k,10.46,z+4.436+j*3.785)
            for k in range(5):
                s.place('Shahe | equipment pair',x+4.794+3.364*k,10.46,Z-7.38)
            for k in range(4):
                s.place('Shahe | equipment pair',x+8.12+3.364*k,10.46,Z-10.867)


def _marker(g,x,z,detailed):
    face = 'north' if detailed else 'south'
    f = _Face(g,x,z,face)
    f.block(0,1.071,0,.813,1.87,.178,'#2f3d3b')
    f.block(0,1.773,.001,.819,.542,.188,'#493d7a')
    f.block(0,.179,0,.867,.124,.261,'#929996')
    if not detailed:
        return
    # The lettering and directions are readable in the signed view. Do not
    # trace, reproduce or invent a seal for the purple header.
    white = '#e1e6e1'
    # A simple navigation symbol in place of the indistinct official mark.
    pts = np.linspace(0,2*pi,23)
    for a,b in zip(pts,pts[1:]):
        f.beam((.183*np.cos(a),1.773+.183*np.sin(a),.107),
               (.183*np.cos(b),1.773+.183*np.sin(b),.107),.008,.009,'#b9b8d1')
    g.quad(f.p(-.116,1.771,.108),f.p(.113,1.892,.108),
           f.p(.005,1.653,.108),f.p(-.009,1.745,.108),white)
    for y,name in ((1.32,'三号楼'),(1.121,'四号楼'),(.831,'二号楼')):
        g.label(name,f.p(.049,y,.096),.278,white,face)
    for a,b in [((-.273,1.227),(-.273,1.38)),((-.332,1.323),(-.273,1.38)),
                ((-.217,1.323),(-.273,1.38)),((-.355,.826),(-.211,.826)),
                ((-.27,.881),(-.211,.826)),((-.27,.768),(-.211,.826))]:
        f.beam((*a,.101),(*b,.101),.016,.018,white)


def _garden(s):
    from shapely.geometry import LineString, Polygon, box
    from sitekit import smooth
    g = s.static
    g.begin('Shahe | gable lawn and street verge')
    # Reuse the exact triangulation around the three openings. Assign the
    # same procedural grass and paving as neighbouring Shahe paths.
    for old,new in (('#859658','lawn:#93a65c'),('#c7c4b8','tile:#c7c4b8'),
                    ('#a5ae4d','hedge:#a5ae4d'),('#567039','hedge:#567039'),
                    ('#748542','hedge:#748542')):
        keep = []
        for part in g.parts[old]:
            x,y,z = part.min((0,1))
            X,Y,Z = part.max((0,1))
            if x>=-414.95 and X<=-327 and z>115.91 and Z<226.51 and y>-.12 and Y<.629:
                g.parts[new].append(part)
            else:
                keep.append(part)
        if keep:
            g.parts[old] = keep
        else:
            del g.parts[old]
    # Trees in the original model occupied the paved entrance to 01.
    # Move both the crown and trunk of each tree onto the grass.
    for oldx,newx,newz in ((-369.86,-356.564,128.54),(-377.97,-344.641,131.589)):
        for node in (1,2):
            v = s.inst[node]
            mask = (abs(v[:,0]-oldx)<.016)&(abs(v[:,2]-122.66)<.016)
            assert mask.sum()==1
            v[mask,0],v[mask,2] = newx,newz
    _marker(g,-364.74,151.726,True)
    _marker(g,-375.52,120.423,False)
    # A second, parallel yellow border and an uneven band of grass in the
    # lawn photograph. Break both at the crossing in the completion view.
    def border(obj):
        for i in range(5):
            obj.orb((i%2-.5)*.412,.183+.027*(i%3),(i//2-1)*.245,
                    .373,.211,.326,('hedge:#c0bc39','hedge:#abb83a','hedge:#b4b531')[i%3],7,4)
    yellow = s.kit('Shahe | yellow border',border)
    for k,(a,b) in enumerate(((128.12,141.327),(149.016,164.979),(172.591,181.041),
                              (188.246,190.847))):
        for j,z in enumerate(np.arange(a+.351,b-.278,.764)):
            s.place(yellow,-361.956,.185,z,angle=j*1.49,scale=1.167+.104*(j%3))
            if k and k<3:
                s.place(yellow,-349.922,.147,z,angle=j*2.264,scale=1.172+.115*(j%3))
                s.place('Privet',-348.674,.123,z,angle=j*.648,scale=1.154+.175*(j%3))
    for i,z in enumerate((135.46,143.915,152.004,160.983,173.073,181.046)):
        s.place('Braced sapling',-342.528+(i%2)*.631,.136,z,angle=i*3.52,
                scale=1.191+.084*(i%3))
    # On the west, a strip of lawn separates the recessed podium from the
    # footpath. The road edges are oblique and the strip narrows at 02.
    for x,z,n in ((-451.223,104.448,8),(-448.317,163.322,9),(-446.66,229.874,5)):
        for i in range(n):
            s.place('Braced sapling',x+i*.165,-.051,z+6.687*i,
                    angle=i*1.691,scale=1.486+.111*(i%3))
    for z in (167.838,182.793,198.156,214.538):
        s.place('Braced sapling',-442.482,-.052,z,angle=z*.171,scale=1.497)
    # The pale walk and cross paths follow the bases visible in R14-2.
    g.box(-449.016,-.004,128.91,1.653,.144,60.777,'#b7b7ac')
    for j,z in enumerate((98.925,116.231,150.128,158.494)):
        end = -455.738+.042*(z-98.925)
        g.box((end-449.853)/2,-.006,z,-449.853-end,.139,1.74,'#bdbcb4')
    g.box(-440.526,-.013,192.978,1.949,.146,67.007,'#b7b7ac')
    # A narrow walk turns around 04 in the east elevation. Its radii are
    # estimated from the photograph. Stop at the surveyed roadside paving.
    curve = smooth([(-319.042,195.307),(-321.36,202.173),(-321.86,224.26),
                    (-320.861,240.463),(-321.706,248.917),(-328.629,252.076),
                    (-353.723,252.27),(-361.85,254.866),(-369.37,261.23),
                    (-379.04,263.76),(-440.92,263.76),(-450.18,263.731)],3)
    path = LineString(curve).buffer(1.016,cap_style=2)
    g.poly(path,.072,'tile:#c5c5b9',.15)
    lawn = Polygon([(-326.81,195.49),(-319.642,195.49),(-314.315,221.54),
                    (-308.87,230.505),(-294.874,249.61),(-326.81,249.568)])
    for part in (lawn,box(-439.632,261.082,-387.433,269.99)):
        g.poly(part.difference(path),.016,'lawn:#93aa64',.081)
    for i,(x,z) in enumerate(((-324.769,201.87),(-324.372,210.576),(-324.683,219.803),
                              (-324.564,228.981),(-324.526,238.149),(-316.89,242.98),
                              (-313.476,231.935),(-309.268,242.064))):
        s.place('Braced sapling',x,.016,z,angle=i*2.222,scale=1.03+.061*(i%3))


def catalog(byid,add,ref,pose):
    for num,(facade,roof) in enumerate((
        ('一号楼南面有五个玻璃开间，入口雨棚位于从西数第二间。上部十五列窄窗每两层一组。',
         '屋顶南半部为东西向的浅色长台，北面留有较深的设备带。'),
        ('二号楼东面朝中庭，楼名在左端。西面靠北的宽凹廊将前三列窗与南侧窗列隔开。',
         '屋面东侧为南北向分段长台，西侧为窄带。低裙房向南连到三号楼。'),
        ('三号楼北面靠东有宽凹廊，西面从北往南是九列竖窗、一道暗槽和转角实墙。',
         '横向平顶，南侧浅色长条上盖向东延伸。北侧局部可见成组短条。'),
        ('四号楼北面靠西的实墙上有楼牌，旁边是一道暗槽。东墙的宽凹廊与北侧暗槽宽度不同。',
         '西侧有浅色台面，靠东能辨认多道平行折线。')
    ),1):
        b = byid['JK%d'%(217+num)]
        b.update(facade=facade,roof=roof,top=46.,
                 limits='窗列、凹廊和屋顶轮廓按公开照片与影像核对。遮挡面、门窗进深与屋面构件尺寸为估计。')


def build(s):
    if s.key!='shahe':
        return []
    base,overlays = _retire(s)
    for num,r in enumerate(TOWERS,1):
        _tower(s,num,r)
    _links(s)
    _garden(s)
    s.notes.append(dict(section='Shahe | research 01 to 04 exterior',evidence=FILE,
                        replacedBaseTriangles=base,replacedFacadeTriangles=overlays,
                        towerBounds=TOWERS,linkBounds=LINKS,
                        note='沿用各楼原定位与下沉庭院，仅更新地上外观和周边绿地。'))
    shots = [
        (218,'一号楼南门雨棚','one-door',[-371.48,3.388,115.89],[-369.393,2.26,130.71],41,1.48,'SH-R14-FACE',
         '从西向东数，第二个开间上方的浅色雨棚跨过两侧石柱，右手边有一块深色铭牌。'),
        (218,'一号楼南面双层窗组','one-lights',[-364.816,27.44,115.745],[-349.447,20.906,134.824],42,1.39,'SH-R14-FACE',
         '竖向窗带跨过两层楼，浅色横带把八层窗分成四组。窗内可见窄长的深色开启扇。'),
        (218,'一号楼东北角','one-corner',[-362.922,21.354,95.309],[-288.742,43.67,25.474],38,1.45,'R14',
         '北面东端三列窗之后是宽凹廊，东面靠南的暗槽要窄得多。两个转角可以对照竣工时的斜俯照片。'),
        (219,'二号楼西面凹廊','two-west',[-446.908,21.464,123.613],[-510.255,26.815,106.113],48,1.47,'R14',
         '从西边看，靠北的前三列窗之后是一组宽凹廊，栏板和楼板逐层分开。'),
        (219,'二号楼东面楼牌','two-sign',[-411.995,10.42,155.465],[-391.35,4.837,147.205],47,1.4,'SH-R14-FACE',
         '二号楼铭牌靠近东面南端，下方是两层玻璃，旁边的低裙房向南连接三号楼。'),
        (220,'三号楼西南转角','three-corner',[-429.535,22.004,248.58],[-492.634,23.166,289.321],47,1.43,'R14',
         '西面竖窗在转角之前收住，深槽右侧留出整片浅色实墙。转过墙角是朝南的长排窗。'),
        (220,'三号楼与连廊','three-link',[-397.566,20.512,226.79],[-385.367,11.56,186.114],59,1.45,'R14',
         '朝向庭院的宽凹廊在三号楼东端附近，浅色楼板与栏板逐层分开，左侧接向四号楼。'),
        (221,'四号楼前的指路牌','four-lawn',[-353.772,16.34,193.531],[-362.993,1.616,145.629],59,1.41,'SH-R4',
         '沿草坪向南看，紫色指路牌在右边，前方是四号楼。指路牌位置按照片估计。'),
        (221,'四号楼东侧宽凹廊','four-east',[-326.95,22.57,231.31],[-267.688,11.517,264.83],47,1.53,'R14',
         '南端三列窄窗与中段窗列之间，宽凹廊正对东侧绿地。'),
        (221,'科研楼四座屋顶','roofs',[-384.54,29.17,172.22],[-457.35,268.953,332.159],47,1.28,'SH3.WORK',
         '一、三号楼屋面有东西向长台，二号楼的台面沿南北分段，四号楼上方可见平行折线。设备外形由影像估计。')
    ]
    return [dict(id='JK%d'%num,title=title,code='refine-obs-extsh-'+code,
                 target=t,eye=e,fov=fov,aspect=aspect,url=SRC[src]['url'],
                 sourceTitle=SRC[src]['title'],description=note)
            for num,title,code,t,e,fov,aspect,src,note in shots]
