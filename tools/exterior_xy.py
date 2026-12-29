"""Xueyuan campus, the three street fronts in evidence/exterior-xy.json.

Coordinates are in the existing campus frame.  The panorama is used for
counts and proportions, and the ground photographs for details within
openings. None of the photographs is baked into a material.
"""
from collections import Counter
from math import pi, cos, sin, sqrt
from pathlib import Path
from types import SimpleNamespace
import json
import os
import numpy as np
import td_signs
from sitekit import Geometry
from refine_xy import Face

FILE = 'evidence/exterior-xy.json'
DATA = json.loads((Path(__file__).resolve().parents[1] / FILE).read_text('utf-8-sig'))
STONE, LIP, JOINT = '#dcc7ac', '#eddbc3', '#b5a187'
BRONZE, STEEL = '#6d4d38', 'steel:#bec7c6'


def _retire(s):
    """Match entire additive pieces from their generators, down to the last
    vertex. No spatial cuts into the original buildings or adjacent roads.
    The old site edits / protected areas have already been applied once.
    """
    import final_xy, extra_xy
    g = s.static
    retired = {}
    for make, section, select in (
        (extra_xy._music, 'xy-x-PT102', lambda a,b: b[2] > -28),
        (extra_xy._hospital, 'xy-x-PT108', lambda a,b: b[2] > 105),
        (final_xy._ruxin, 'xy-f-L108', lambda a,b: True)
    ):
        model = Geometry('xueyuan')
        if make is final_xy._ruxin:
            make(model)
        else:
            make(SimpleNamespace(static=model, edit=lambda *a: None, protect=lambda *a: None))
        n = 0
        for color, parts in model.parts.items():
            old = Counter(t.tobytes() for t in parts
                          if select(t.min((0,1)), t.max((0,1))))
            if not old:
                continue
            lengths = {len(key)//36 for key in old}
            kept = []
            for t in g.parts[color]:
                if len(t) in lengths and old.get(key := t.tobytes(), 0):
                    old[key] -= 1
                    n += len(t)
                else:
                    kept.append(t)
            assert not any(old.values()), (section, color)
            if kept:
                g.parts[color] = kept
            else:
                g.parts.pop(color)
        assert 0 < n <= g.stats[section], (section, n)
        g.stats[section] -= n
        retired[section] = n
    return retired


def _joints(f, u0, u1, y0, y1, d, nx, ny, color=JOINT, stagger=True, t=.022):
    """Thin inset joints on the exposed areas only."""
    w, h = (u1-u0)/nx, (y1-y0)/ny
    for j in range(ny):
        if j:
            f.pane((u0+u1)*.5, y0+j*h, d, u1-u0, t, color)
        for i in range(1, nx+int(j%2 and stagger)):
            u = u0+(i-.5*(j%2 and stagger))*w
            f.pane(u, y0+(j+.5)*h, d, t*.86, h-t, color)


def _frame(f, u, y0, y1, d, w, t, depth, color):
    for sign in (-1, 1):
        f.box(u+sign*(w-t)/2, (y0+y1)/2, d, t, y1-y0, depth, color)
    for y in (y0+t/2, y1-t/2):
        f.box(u, y, d, w-2*t, t, depth, color)


def _rail(f, a, b, count, height=.91, r=.03, color=STEEL):
    for t in np.linspace(0, 1, count):
        u, y, d = [p+t*(q-p) for p, q in zip(a,b)]
        f.bar((u,y-.02,d), (u,y+height,d), r, color)
        f.bar((u,y,d), (u,y+.071,d), r*1.9, color, 8)
    for h in (height*.5, height):
        f.bar((a[0],a[1]+h,a[2]), (b[0],b[1]+h,b[2]), r*1.08, color, 8)


def _arch(f, u, bottom, spring, r, face, glass, top, small=False, door=False):
    """A continuous open intrados, recessed head and radial stone mouldings.
    The flank edges stop at the spring. No flat rectangle covers the reveal.
    """
    n = 12 if small else 18
    unit = .031 if small else .067
    # Recessed window / door backing. The arch above it is a circular fan.
    glasscolor='skin:#365369' if door else 'skin:#456481'
    f.pane(u, (bottom+spring)/2, glass, 2*r, spring-bottom, glasscolor)
    def point(i, radius, d):
        a = i*pi/n
        return f.p(u+radius*cos(a), spring+radius*sin(a), d)
    fan = [f.p(u,spring,glass)]+[point(i,r,glass) for i in range(n+1)]
    f.g.raw(fan, [[0,i+1,i+2] for i in range(n)], glasscolor)
    for i in range(n):
        p, q = point(i,r,face), point(i+1,r,face)
        f.g.quad(q,p,point(i,r,glass),point(i+1,r,glass),'#b7a187')
        f.g.quad(p, (p[0],top,p[2]), (q[0],top,q[2]), q, STONE)
        for start, end, d, d2, col in (
            (-.76, .05, glass+.022, glass+.065, BRONZE),
            (0, .89, face+.003, face+.035, LIP),
            (.89, 1.65, face+.035, face+.020, JOINT),
            (1.65, 2.67, face+.020, face+.107, LIP),
            (2.67, 3.24, face+.107, face+.025, '#c2a98a')):
            a, b = r+unit*start, r+unit*end
            f.g.quad(point(i,a,d),point(i,b,d2),point(i+1,b,d2),point(i+1,a,d),col)
    for sign in (-1, 1):
        v = u+sign*r
        # The solid jamb ends exactly on v. Inset the lining inside the
        # opening to prevent coplanar faces in oblique street views.
        f.fin(v-sign*.012, bottom, spring, glass, face, '#bda78d')
        f.box(v-sign*unit*.49,(bottom+spring)/2,glass+.048,
              unit,spring-bottom,.095,BRONZE)
        for offset,h,w in ((-.096,.18,3.95),(.031,.065,4.61)):
            scale = .51 if small else 1
            f.box(v+sign*unit*1.29,spring+offset*scale,face+.059,w*unit,
                  h*scale,.167*scale,LIP)
        if door:
            for y in np.linspace(bottom+.715,spring-.34,7):
                f.fin(v-sign*.023,y,y+.019,glass+.012,face-.03,'#907e69')
    # Tall windows have four lights across. The attic windows have two.
    for x in ([0] if small else [-r/2,0,r/2]):
        high = spring+sqrt(r*r-x*x)-unit*.5
        low = spring-2.36 if door else bottom
        f.box(u+x, (low+high)/2, glass+.061, unit*.97,
              high-low, .059, BRONZE)
    rows = 3 if small else 5
    for y in np.linspace(spring-2.36 if door else bottom+.035,spring,4 if door else rows+1):
        f.box(u,y,glass+.089,2*r-.061,unit,.078,BRONZE)
    if door:
        _frame(f,u,bottom,spring-.96,glass+.181,2*r-.09,.122,.138,'#503426')
        _frame(f,u,bottom,spring-2.36,glass+.219,2.12,.099,.159,'#865d3c')
        f.box(u,(bottom+spring-2.36)/2,glass+.257,.078,spring-bottom-2.36,.092,BRONZE)
        for sign in (-1,1):
            for h in (bottom+.351,bottom+2.349):
                f.pane(u+sign*1.278,h,glass+.185,.346,.078,BRONZE)
            f.pane(u+sign*.522,bottom+.136,glass+.258,.892,.16,'#473128')
            x=u+sign*.155
            f.bar((x,bottom+.874,glass+.372),(x,bottom+1.623,glass+.372),.023,'patina:#bd9367')
            for y in (bottom+.934,bottom+1.552):
                f.box(x,y,glass+.321,.055,.043,.102,'#886a45')


def _balustrade(f, u, bottom, top, d, w, count):
    """Silhouetted limestone spindles, with a narrow projecting rail."""
    gap = w/count
    f.pane(u,(bottom+top)/2,d-.114,w,top-bottom,'#8d7967')
    for y in (bottom+.04, top-.045):
        f.box(u,y,d,w+.095,.096,.266,LIP)
    h = top-bottom
    for i in range(count):
        pos = u-w/2+gap*(i+.5)
        # Tapered sections keep both the light shaft and recessed collar.
        rings = [(0,.28),(.21,.31),(.42,.18),(.61,.29),(.80,.18),(1,.34)]
        verts = [(pos+sx*gap*width, bottom+h*t, d+sz*gap*width)
                 for t,width in rings for sx,sz in ((-1,1),(1,1),(1,-1),(-1,-1))]
        q = [(4*k+j,4*k+(j+1)%4) for k in range(len(rings)-1) for j in range(4)]
        f.g.raw([f.p(*v) for v in verts],
                [t for a,b in q for t in ((a,b,b+4),(a,b+4,a+4))],'#e1cdb3')


def _tympanum(f):
    """Two sloping cornices, a recessed pediment and a simplified scroll."""
    g = f.g
    for sign in (-1, 1):
        def roof(x,d):
            return f.p(sign*x, 24.092-.197*x, d)
        for d in (.264,-12.521):
            g.raw([f.p(0,21.573,d),f.p(11.98*sign,21.573,d),roof(0,d),roof(11.98,d)],
                  [[0,1,2],[2,1,3]],STONE)
        g.quad(roof(0,.716),roof(12.236,.716),roof(12.236,-12.811),
               roof(0,-12.811),'#b87553')
        for x in np.linspace(.136,12.17,29):
            g.beam(roof(x,.707),roof(x,-12.80),.064,.071,'#d08a62')
        for off, w, h, colour in ((0,.458,.285,LIP),(-.24,.29,.164,JOINT)):
            g.beam((388.063,24.092+off,-12.076),
                   (388.063+12.21*sign,21.687+off,-12.076),w,h,colour)
        # Relief is a bilateral approximation. The crest is not legible in VR.
        for j in range(2):
            pts = [(sign*x, y-.075*j, .365-.047*j) for x,y in
                   ((.41,22.36),(1.32,22.67),(2.21,22.46),(2.61,22.25),
                    (2.5,22.06),(2.21,22.12),(2.27,22.23))]
            pts2 = [(sign*x,y-.066*j,.357-.047*j) for x,y in
                    ((1.76,22.55),(2.87,22.68),(3.65,22.35),(4.34,22.26),
                     (5.21,22.23),(5.92,22.08))]
            for strand in (pts,pts2):
                for a,b in zip(strand,strand[1:]):
                    f.beam(a,b,.087,.08,LIP if not j else '#a58f72')
        for i in range(4):
            x=sign*(3.26+i*.524)
            f.beam((x,22.44-i*.072,.333),(x+.29*sign,22.61-i*.07,.348),.066,.106,LIP)
    for i in range(8):
        a = i*pi/4
        g.orb(*f.p(.574*cos(a),22.412+.227*sin(a),.357),.221,.123,.095,
              '#dcc19b',6,3)
    g.orb(*f.p(0,22.41,.413),.37,.241,.149,'#e6cca3',9,4)


def _music_wing(g):
    f = Face(g,361.74,-18.11,0,1)
    f.box(0,7.886,-3.596,29.946,15.603,7.196,'#cdb99f')
    _joints(f,-14.87,14.87,.203,15.45,.018,19,20)
    for y,h,t,col in ((.533,.422,.41,'#c1aa90'),(7.66,.241,.551,LIP),
                      (8.031,.532,.451,STONE),(8.433,.255,.793,LIP),
                      (15.023,.356,.596,LIP),(15.541,.531,.773,STONE),
                      (15.928,.191,.882,LIP)):
        f.box(0,y,.353,30.073,h,t,col)
    for i in range(9):
        u = (i-4)*3.68
        f.box(u,7.962,.265,.431,15.288,.54,STONE)
        f.box(u,.785,.316,.604,.76,.629,LIP)
        f.box(u,15.635,.292,.626,1.558,.762,STONE)
        f.box(u,16.465,.263,.769,.144,.82,LIP)
    for i in range(8):
        u = (i-3.5)*3.68
        for y,h,w in ((3.917,5.305,1.631),(10.37,2.355,1.297),(13.51,1.074,1.063)):
            f.pane(u,y,.065,w,h,'skin:#2c4049')
            _frame(f,u,y-h/2-.079,y+h/2+.079,.125,w+.142,.085,.189,'#9f8565')
            f.box(u,y+h/2+.143,.224,w+.552,.178,.405,LIP)
            f.box(u,y-h/2-.082,.171,w+.422,.142,.333,'#e6d4ba')
            f.box(u,y,.114,.062,h,.075,BRONZE)
            divs=4 if y<6 else 1
            for v in np.linspace(y-h*.34,y+h*.32,divs) if divs>1 else [y+h*.216]:
                f.pane(u,v,.153,w,.066,BRONZE)
            if y<6:
                for sign in (-1,1):
                    f.box(u+sign*1.024,y,.178,.195,h+.292,.287,STONE)
        _balustrade(f,u,15.955,16.492,.256,3.20,11)


def _music_steps(f):
    """Five risers and the independent inclined slab to the east."""
    g = f.g
    floor = .938
    f.box(0,.539,-.863,23.464,.798,3.864,'#b6a791')
    for k in range(5):
        y = floor-k*.149
        d = 1.246+k*.326
        f.box(0,(y+.094)/2,d,13.597+.095*k,y-.094,.339,'#c4b8a6')
        f.pane(0,y-.054,d+.179,13.53+.095*k,.033,'#938778')
    f.box(-9.15,.311,1.451,4.52,.266,.746,'#cbbb9f')
    # Top, stone side returns and steel rails follow the same sloping datum.
    def top(u):
        return floor-.758*(u-6.693)/6.694
    for d in (1.007,2.498):
        f.g.quad(f.p(6.693,.135,d),f.p(13.387,.135,d),
                 f.p(13.387,top(13.387),d),f.p(6.693,floor,d),'#ada89f')
        _rail(f,(6.797,top(6.797),d),(13.281,top(13.281),d),7,.858)
    f.g.quad(f.p(6.693,floor,1.007),f.p(6.693,floor,2.498),
             f.p(13.387,top(13.387),2.498),f.p(13.387,top(13.387),1.007),'#c4bfb6')
    # Keep the six pots off both stair centreline and ramp.
    for side in (-1,1):
        for k in range(3):
            x,_,z=f.p(side*(7.34+k*1.927),0,3.419)
            g.post(x,z,.166,.651,.292,'#584539',10)
            g.post(x,z,.576,.683,.324,'#78604a',10)
            g.post(x,z,.659,1.039,.079,'#7e6a49',6)
            for j in range(23):
                a = j*2.39996+.91*k
                h = .967+.215*cos(4*a)
                r = .734+.176*sin(3*a)
                def frond(t,w):
                    return (x+t*r*cos(a)-w*sin(a), .899+h*t*(1.81-1.27*t),
                            z+t*r*sin(a)+w*cos(a))
                # A spindle, two swept blade sections and tapered frond tip.
                verts=[frond(0,0),frond(.314,.038),frond(.314,-.038),
                       frond(.676,.046),frond(.676,-.046),frond(1,0)]
                g.raw(verts,[(0,1,2),(1,3,4),(1,4,2),(3,5,4)],
                      ('#698530','#97aa4b','#557332')[j%3])


def _music(g):
    g.begin('xy-ext | PT102 three arch front')
    _music_wing(g)
    f = Face(g,388.063,-12.672,0,1)
    # Thick returns meet the retained north block. The recess in the middle
    # is open to the street across three stone arches, not a black decal.
    f.box(0,10.807,-7.826,23.277,21.541,9.397,'#c5ad93')
    for sign in (-1,1):
        f.box(sign*9.316,4.025,-1.577,4.658,7.858,3.189,STONE)
        _joints(f,sign*9.316-2.325,sign*9.316+2.325,.674,7.92,.034,3,10)
        f.box(sign*11.27,4.361,.09,.655,6.956,.282,'#e6d2b5')
        f.box(sign*9.326,11.986,-1.615,4.637,7.831,2.958,STONE)
        _joints(f,sign*9.326-2.31,sign*9.326+2.31,8.808,15.544,-.117,3,8)
        f.box(sign*11.249,12.101,.03,.596,7.502,.471,'#dfc7a8')
        x=sign*8.773
        f.pane(x,13.732,-.078,1.382,1.128,'skin:#263543')
        _frame(f,x,13.083,14.392,-.021,1.561,.116,.253,'#c3aa89')
        f.box(x,13.208,.074,1.856,.156,.373,LIP)
        f.pane(x,13.615,.113,1.289,.059,BRONZE)
        f.pane(x,13.739,.115,.048,.979,BRONZE)
        f.box(sign*9.005,18.743,-1.748,5.188,5.737,2.796,STONE)
        _joints(f,sign*9.005-2.568,sign*9.005+2.568,16.323,21.341,-.329,3,6)
        f.box(sign*11.273,18.85,-.142,.597,4.974,.493,'#e5ccb0')
    # Three large windows echo the openings below. The six attic windows
    # and the little square flank windows are separate, independent reveals.
    pitch, r = 4.304, 1.573
    for i in range(3):
        u = (i-1)*pitch
        _arch(f,u,.932,6.043,r,0,-2.759,8.006,door=True)
        _arch(f,u,9.696,13.84,r,-.099,-.459,15.84)
        _balustrade(f,u,8.838,9.703,-.037,3.056,12)
        f.box(u,9.203,-1.668,3.172,1.008,2.734,STONE)
    for j in range(4):
        u = (j-1.5)*pitch
        f.box(u,4.32,-1.564,pitch-2*r,7.401,3.128,STONE)
        f.box(u,4.385,.129,.816,6.673,.311,'#e0c6a6')
        _joints(f,u-.394,u+.394,1.346,7.793,.303,1,6,stagger=False)
        f.box(u,12.27,-1.544,pitch-2*r,7.191,2.89,STONE)
        f.box(u,12.28,.027,.687,7.065,.282,'#e2cbae')
        for y,h,w,d in ((1.174,.492,1.121,.252),(1.462,.131,1.151,.297),
                        (7.691,.191,.93,.313),(7.86,.132,1.081,.392),
                        (9.207,.927,.944,.196),(9.728,.105,.984,.241),
                        (15.492,.157,.871,.235),(15.647,.127,.979,.271)):
            f.box(u,y,d/2,w,h,d+.145,LIP)
    small = .655
    for i in range(6):
        u = (i-2.5)*2.097
        _arch(f,u,17.244,19.908,small,-.264,-.628,21.221,small=True)
        _balustrade(f,u,16.542,17.248,-.152,1.179,5)
        f.box(u,16.783,-1.837,1.32,.853,2.711,STONE)
    for i in range(7):
        u = (i-3)*2.097
        f.box(u,18.733,-1.687,2.097-2*small,4.956,2.846,STONE)
        f.box(u,18.799,-.104,.552,4.79,.346,'#e1c9a8')
        for y in (16.555,21.044):
            f.box(u,y,.023,.694,.22,.361,LIP)
    for y,h,t,w,col in ((.654,.488,.425,23.447,'#ccbaa1'),
                        (7.991,.188,.462,23.565,LIP),(8.282,.445,.335,23.628,STONE),
                        (8.574,.163,.655,23.939,LIP),(8.759,.173,.573,23.81,STONE),
                        (15.842,.214,.433,23.652,LIP),(16.069,.291,.582,23.787,STONE),
                        (16.31,.208,.741,23.983,LIP),(21.352,.166,.466,23.784,JOINT),
                        (21.537,.221,.726,24.087,LIP)):
        f.box(0,y,-.341,w,h,2*t+.119,col)
    for sign in (-1,1):
        p = Face(g,388.063+sign*11.65,-18.899,sign,0)
        _joints(p,-6.161,6.219,.921,21.57,.013,8,25)
        for h in (8.27,16.103,21.451):
            p.box(0,h,.086,12.747,.244,.281,LIP)
    # Close the floor and roof planes between front skin and retained shell.
    for y in (8.329,16.069,21.509):
        f.box(0,y,-1.847,23.26,.214,2.893,'#b59d82')
    _tympanum(f)
    # The small round seal is represented by its rim only. The characters
    # are individually offset so the name reads down the right wall.
    for radius in (.479,.35):
        for i in range(22):
            def pt(n):
                return (8.916+radius*cos(n*pi/11),6.966+radius*sin(n*pi/11),.101)
            f.beam(pt(i),pt(i+1),.049,.031,'patina:#917e68')
    for i,ch in enumerate('晨兴音乐厅'):
        td_signs.text(g,ch,f.p(8.916,5.849-.938*i,.109),.771,'#635443','south')
    for u in (-10.492,-9.933):
        f.box(u,4.979,.143,.088,.31,.179,'#8d8575')
        f.box(u,5.065,.286,.279,.191,.421,'#c0b7a3')
        f.pane(u,5.056,.51,.187,.119,'#f0e6cc')
    _music_steps(f)


def _louvres(f,u,y,d,w,h):
    _frame(f,u,y-h/2,y+h/2,d,w,.047,.353,'#8496a1')
    f.pane(u,y,d-.086,w-.091,h-.09,'#53636e')
    for j in range(8):
        f.box(u,y+(j-3.5)*(h-.119)/8,d+.122,w-.078,.034,.103,'#96a3aa')


def _ruxin_wall(g):
    # Retain the survey footprint. The photograph shows paired openings in
    # the pale end wall and deeper rectangular fins on the west return.
    f = Face(g,192.48,-20,0,1)
    f.box(0,18.26,.135,16.999,13.394,.206,'#d7dfe3')
    _joints(f,-8.46,8.46,11.59,24.951,.266,15,11,'#88959c',False,.029)
    for u in (1.226,3.405):
        for k in range(5):
            y=13.242+2.481*k
            f.pane(u,y,.295,1.084,1.536,'#596973')
            f.pane(u,y-.044,.322,.932,1.363,'skin:#426a83')
            f.pane(u,y+.391,.342,.938,.075,'#203a4a')
            f.pane(u-.227,y-.165,.353,.053,1.097,'#203a4a')
            f.box(u,y-.745,.351,1.134,.074,.241,'#c2c8ca')
            for sign in (-1,1):
                f.box(u+sign*.545,y,.334,.063,1.521,.17,'#a3aeb6')
    f = Face(g,184,-29,-1,0)
    for u in (-7.666,-4.681,-1.705,1.313,4.298,7.276):
        f.box(u,13.016,.344,.344,23.605,.943,'#c8cfd3')
        for y in np.linspace(2.79,24.19,11):
            f.pane(u,y,.83,.332,.024,'#778894')
    for j in range(6):
        y=2.361+4.049*j
        _louvres(f,6.11,y,.987,1.998,1.167)
    # The flank glazing remains in the inherited window openings. Add
    # panel joints and individual return fins on the band next to the hall.
    f = Face(g,165.419,-9,0,1)
    for u in np.linspace(-11.843,11.843,7):
        f.box(u,6.092,.193,.221,10.434,.411,'#c4cdd0')
        for y in np.linspace(1.561,10.648,7):
            f.pane(u,y,.409,.217,.027,'#74868f')
    for i in range(6):
        u=(i-2.5)*3.9477
        for k,y in enumerate((2.026,5.684,9.372)):
            if i in (2,3) and k==0:
                continue
            f.pane(u,y,.096,3.669,2.328,'skin:#3c6176')
            _frame(f,u,y-1.184,y+1.184,.143,3.732,.063,.122,'#637885')
            f.lines(u,3.554,y-1.156,y+1.139,.221,3,.049,'#84989e')
            f.box(u,y+.635,.176,3.669,.081,.153,'#899799')
            f.box(u,y-1.231,.229,3.719,.111,.376,'#c6cfd4')
    for u in (-9.861,9.861):
        for y in (3.815,7.544):
            _louvres(f,u,y,.315,1.317,.759)


def _ruxin_entry(g):
    f=Face(g,180.807,-9,0,1)
    # Portal sits inside the shadowed reveal. Its suspended head is set
    # back from the glass ribbon immediately above it.
    f.box(0,2.234,.17,6.804,4.116,.443,'#293b43')
    f.pane(0,2.018,.431,6.685,3.672,'skin:#395865')
    f.lines(0,6.677,.216,3.832,.459,6,.043,'#28333a')
    for y in (1.426,2.918,3.573):
        f.pane(0,y,.473,6.678,.039,'#233238')
    for sign in (-1,1):
        f.box(sign*2.188,2.03,.659,.593,2.92,.502,'#cdbfaf')
        f.box(sign*2.181,.682,.705,.622,.181,.47,'#85827b')
    f.box(0,3.688,.693,4.969,.521,.451,'#d0bcaa')
    f.box(0,3.443,.725,3.792,.079,.452,'#786150')
    # Diagonal mitres at the two corners and the short return of each jamb.
    for sign in (-1,1):
        f.beam((sign*2.455,3.925,.934),(sign*1.883,3.451,.934),.014,.017,'#8d8179')
        f.box(sign*1.867,2.021,.658,.068,2.796,.219,'#58463c')
    _frame(f,0,.609,3.413,.623,3.771,.082,.162,'#493c36')
    for i in range(4):
        u=(i-1.5)*.918
        f.pane(u,1.981,.57,.915,2.595,('skin:#53757c','skin:#496975')[i%2])
        f.box(u,2.967,.656,.899,.056,.087,'#534c46')
        f.pane(u,1.973,.711,.861,.073,'#dee1cc')
        f.pane(u,1.956,.722,.417,.015,'#737c77')
    for x in (-.919,0,.919):
        f.box(x,2.021,.681,.077,2.709,.124,'#51453f')
    for x in (-.135,.135):
        f.bar((x,1.458,.817),(x,2.138,.817),.016,STEEL)
        for y in (1.511,2.08):
            f.box(x,y,.753,.041,.047,.124,'#907b65')
    f.box(.466,3.241,.711,.809,.092,.061,'#e4e0d2')
    nameface=os.environ.get('CAMPUS_MOTTO_FONT','C:/Windows/Fonts/STXINGKA.TTF')
    if not Path(nameface).is_file():
        nameface=None
    for name,x,w in [('如心',-.836,1.012),*[(c,.028+i*.418,.214) for i,c in enumerate('会议中心')]]:
        td_signs.text(g,name,f.p(x+.014,3.687,.934),w,'#805630','south',nameface)
        td_signs.text(g,name,f.p(x,3.698,.955),w,'#e6b65a','south',nameface)
    f.box(-3.345,2.211,.678,.502,3.994,1.085,'#c2c4c3')
    _joints(f,-3.581,-3.106,.491,4.083,1.236,1,5,'#8b9496',False)
    f.box(-3.029,3.394,.844,.163,.372,.298,'#4f5050')
    f.box(-2.986,3.395,.909,.174,.278,.244,'#ece8d9')
    f.box(-3.25,1.102,1.069,.089,.746,.368,'#48413c')
    # Three treads meet the existing paving. The handrail is on the left.
    f.box(0,.365,.88,5.823,.496,1.021,'#a9a193')
    for i in range(3):
        y=.614-.148*i
        d=1.388+i*.281
        f.box(0,(y+.092)/2,d,5.79,y-.092,.292,'#acaa9f')
        f.box(0,y-.018,d+.143,5.816,.039,.058,'#ccc8bc')
        f.pane(0,y-.082,d+.153,5.741,.033,'#7f766a')
    for sign in (-1,1):
        f.box(sign*3.004,.386,1.362,.279,.48,1.636,'#b2ada6')
        f.box(sign*3.009,.648,1.363,.325,.059,1.686,'#c7c4bc')
    _rail(f,(-3.021,.67,1.192),(-3.021,.67,2.137),2,.771,.023)
    # A short flat section bridges the corner into the curved blue bay.
    for k in range(6):
        y=4.246+(k+.5)*1.219
        f.box(.452,y,.691,6.841,1.211,1.092,('skin:#3881a2','skin:#418cac','skin:#478faf')[k//2])
        for x in np.linspace(-2.935,3.758,7):
            f.pane(x,y,1.249,.033,1.206,'#496170')
        f.box(.429,y-.604,1.224,6.879,.033,.091,'#36586b')
    f.box(.419,4.193,.718,6.972,.144,1.174,'#829299')
    g.post(184.206,-8.174,.449,4.183,.369,'skin:#bdbbb1',14)
    g.post(184.206,-8.174,.422,.659,.394,'#555b5c',14)


def _ruxin(g):
    g.begin('xy-ext | L108 granite portal and curtain wall')
    _ruxin_wall(g)
    _ruxin_entry(g)
    def arc(t,y,r):
        a=.58*pi*t
        return (188.2+r*cos(a),y,-20+r*sin(a))
    glass = ('skin:#377da6','skin:#358cb2','skin:#409ec1','skin:#45a7c4',
             'skin:#3b8eb1','skin:#337ea6','skin:#306e92')
    for i in range(21):
        a,b=i/21,(i+1)/21
        # The photos show six horizontal rows of glass above an inset plinth.
        # A slow shift of tint across the arc keeps the silhouette legible.
        for j in range(6):
            y0,y1=4.216+j*1.229,4.216+(j+1)*1.229
            col=glass[max(0,min(6,int((i+1)/3.21+.72*cos(i*1.1+j*.46))))]
            g.quad(arc(b,y0,13.13),arc(a,y0,13.13),arc(a,y1,13.13),arc(b,y1,13.13),col)
            g.beam(arc(a,y0,13.147),arc(b,y0,13.147),.047,.039,'#21445a')
        g.beam(arc(a,4.189,13.152),arc(a,11.588,13.152),.049,.029,'#23475d')
        g.quad(arc(b,.306,12.643),arc(a,.306,12.643),arc(a,4.213,12.643),
               arc(b,4.213,12.643),'skin:#385763')
        g.beam(arc(a,.729,12.68),arc(b,.729,12.68),.167,.747,'#aca59b')
        g.beam(arc(a,.932,12.763),arc(b,.932,12.763),.093,.066,'#c4c1b7')
        g.beam(arc(a,.947,12.689),arc(a,4.197,12.689),.061,.068,'#384448')
        g.beam(arc(a,3.267,12.682),arc(b,3.267,12.682),.079,.056,'#464d4c')
        g.quad(arc(a,4.172,12.385),arc(a,4.172,13.179),
               arc(b,4.172,13.179),arc(b,4.172,12.385),'#4a5558')
        g.beam(arc(a,4.163,13.161),arc(b,4.163,13.161),.124,.117,'#536674')
        g.beam(arc(a,11.591,12.804),arc(b,11.591,12.804),.791,.146,'#637787')
    # The flat overhead glazing and the first curved panel meet at a
    # short skewed return. Close both the top skin and exposed lower reveal.
    def flat(y):
        return (184.651,y,-7.745)
    for j in range(6):
        ya,yb = 4.216+j*1.229,4.216+(j+1)*1.229
        g.quad(flat(ya),arc(1,ya,13.13),arc(1,yb,13.13),flat(yb),glass[6])
        g.beam(flat(ya),arc(1,ya,13.147),.051,.041,'#21445a')
    g.beam(arc(1,4.189,13.152),arc(1,11.588,13.152),.049,.041,'#23475d')
    g.beam(flat(11.571),arc(1,11.591,13.13),.366,.143,'#637787')
    g.quad((183.966,.313,-8.473),arc(1,.313,12.643),
           arc(1,4.191,12.643),(183.966,4.191,-8.473),'skin:#395764')
    # Continuous bed behind the lawn edging, on top of the old planting rings.
    for i in range(26):
        a,b=.092+.814*i/26,.092+.814*(i+1)/26
        g.quad(arc(a,.444,12.757),arc(a,.444,15.386),arc(b,.444,15.386),
               arc(b,.444,12.757),'#89954b')
        g.beam(arc(a,.317,15.415),arc(b,.317,15.415),.105,.32,'#b3aa9c')
        g.beam(arc(a,.47,15.414),arc(b,.47,15.414),.146,.073,'#d2cabb')
    for t in (.092,.906):
        g.beam(arc(t,.316,12.711),arc(t,.316,15.427),.112,.337,'#b3aa9c')
    for t in (.119,.315,.545,.781):
        x,_,z=arc(t,0,13.019)
        g.post(x,z,.413,4.183,.344,'skin:#c3c1b8',14)
        g.post(x,z,.429,.654,.361,'#5b605d',12)
        g.post(x,z,4.046,4.174,.358,'#a4a59a',12)
    for i,t in enumerate((.181,.387,.598,.812)):
        x,_,z=arc(t,0,14.096)
        g.post(x,z,.421,1.139,.137,'#697041',8)
        # Rounded clipped crowns, darker at the outer skirts.
        g.orb(x,1.445+.047*sin(i*3),z,1.337,.978,1.285,'skin:#5e7d39',14,7)
        for j in range(10):
            a=j*pi/5
            g.orb(x+1.023*cos(a),1.327+.109*sin(6*a),z+1.011*sin(a),
                  .373,.501,.37,('skin:#56753b','skin:#64823f')[j%2],6,4)


def _hospital(g):
    g.begin('xy-ext | PT108 glass screen, sign and canopy')
    f=Face(g,-300,109,0,1)
    white='#e2e2dd'
    stone='#d0d0ca'
    alum='#b2c0c0'
    # Preserve the H-plan, existing lane and relocated 407 shelter.
    # There are three pairs of openings between the two glazed bays.
    f.box(-2.539,9.527,.244,28.493,18.59,.299,white)
    f.box(-12.839,6.997,.893,6.242,13.729,1.433,stone)
    f.box(.125,11.479,.899,20.465,4.799,1.483,stone)
    _joints(f,-9.79,9.776,9.108,13.848,1.651,12,3,'#b7b9b3',False,.016)
    f.pane(-12.771,6.579,1.637,2.836,8.556,'skin:#405d63')
    f.lines(-12.771,2.783,2.283,10.867,1.661,3,.039,'#78908c')
    for y in np.linspace(2.324,10.851,9):
        f.pane(-12.762,y,1.679,2.786,.034,'#758885')
    for u in (-8.169,-5.291,-1.543,1.334,5.072,7.952):
        f.pane(u,11.354,1.672,1.552,1.543,'#747e80')
        f.pane(u,11.358,1.692,1.386,1.432,'skin:#45637b')
        f.pane(u-.187,11.353,1.711,.046,1.418,'#809197')
        _frame(f,u,10.541,12.176,1.723,1.641,.072,.201,'#bec2bf')
        f.box(u,10.568,1.766,1.716,.095,.295,'#c8c6ba')
    # The upper strip has hollow white rectangles with short stems above
    # and below: the dark glazing is visible through every centre.
    f.pane(-3.893,14.949,.421,28.412,2.107,'skin:#5b8196')
    f.lines(-3.912,28.325,13.914,15.984,.466,22,.046,'#234054')
    f.pane(-3.893,15.342,.49,28.33,.064,'#192d3b')
    for u in (-15.837,-9.634,-3.437,2.751):
        for h in (14.262,15.746):
            f.box(u,h,.988,.167,.734,.182,white)
        _frame(f,u,14.625,15.404,.997,1.796,.157,.21,'#efefea')
    f.box(-3.317,17.309,.589,29.041,2.53,.574,white)
    f.box(-3.317,15.977,.697,29.118,.158,.691,'#c5c9c6')
    f.box(-3.332,18.625,.598,29.139,.098,.652,'#cbcecc')
    for i,ch in enumerate('北航医院'):
        x=-2.582+2.164*i
        td_signs.text(g,ch,f.p(x+.041,17.261,.904),1.192,'#697c89','south')
        td_signs.text(g,ch,f.p(x,17.301,.954),1.192,'#3079bb','south')
    # The newer backlit photograph does not establish the colour of the
    # earlier red outline. Use the visible pale cross and a subdued rim.
    f.box(-4.911,17.331,.925,.547,1.087,.082,'#a4aaa9')
    f.pane(-4.911,17.331,.989,.457,.997,'#fbfbf5')
    for sign in (-1,1):
        f.box(-4.911+.409*sign,17.331,.925,.271,.547,.082,'#a4aaa9')
        f.pane(-4.911+.362*sign,17.331,.989,.272,.457,'#fbfbf5')
    # Right projecting stair bay. Multiple independent panels retain the
    # lighter blue sky reflection near the parapet.
    p=Face(g,-285.54,109,0,1)
    p.box(0,10.982,-.742,9.126,21.733,5.208,'#d1d4d1')
    p.pane(0,11.376,1.884,8.459,20.308,'#34515f')
    glass=('skin:#3b5d64','skin:#4c7689','skin:#58889c','skin:#609bb7','skin:#69a6c9')
    for i in range(6):
        for k in range(10):
            p.pane((i-2.5)*1.397,2.224+k*2.024,1.907,1.354,1.981,
                   glass[min(4,(k+int(i%3==0))//2)])
    p.lines(0,8.397,1.211,21.53,1.935,6,.036,'#476274')
    for y in np.linspace(1.226,21.501,11):
        p.pane(0,y,1.949,8.402,.038,'#54778a')
    p.box(0,21.808,-.635,9.269,.287,5.163,'#dbddd8')

    # South entrance: narrow secondary door, paired sliding leaves, blue
    # safety strip and the two outer glazed returns behind the stone piers.
    f.box(0,4.691,.683,19.826,8.879,.535,'skin:#40585e')
    f.lines(0,19.628,.452,9.047,.982,13,.076,'#98acab')
    for h in (3.975,5.532,7.919,8.939):
        f.box(0,h,.978,19.794,.121,.164,'#839695')
    f.box(0,4.666,1.301,19.829,.894,.807,'#b8bdbb')
    for u in (-6.469,-3.463,3.463,6.469):
        f.box(u,2.46,1.32,.517,3.871,.741,'#c2c6c3')
    for u in (-7.415,-5.787,-4.868,-3.427,-2.529,-1.706,2.109,3.307,4.451,6.368,8.117):
        f.box(u,7.049,1.273,.114,3.929,.134,'#c0ccca')
    for u in (-2.872,3.867):
        f.box(u,7.044,1.277,.488,3.962,.752,stone)
    # Glazed doors at centre, secondary door on the left.
    for i in range(4):
        u=(i-1.5)*1.439
        f.pane(u,2.319,1.198,1.434,3.396,('skin:#34565f','skin:#3f5e5f')[i%2])
        f.box(u,1.913,1.363,1.43,.153,.028,'#187ddd')
        f.pane(u,1.905,1.394,.608,.031,'#b3d6ee')
        f.pane(u,1.022,1.231,1.407,.686,'#42605f')
    f.box(0,3.453,1.444,5.881,.319,.212,alum)
    f.box(0,3.465,1.559,.249,.071,.051,'#354043')
    for u in np.linspace(-2.885,2.885,5):
        f.box(u,1.931,1.302,.067,2.772,.169,'#919e9e')
    _frame(f,-4.722,.604,3.738,1.446,1.618,.097,.169,alum)
    f.box(-4.723,2.156,1.457,.083,3.061,.125,alum)
    f.box(-4.723,1.774,1.491,1.604,.192,.103,'#cbd3d2')
    f.box(-4.723,3.778,1.431,1.566,.217,.151,'#31516a')
    # Segmented laminated glass, steel edge channels and under-slung heads.
    for i in range(5):
        u=-6.927+2.996*i
        for j in range(3):
            f.box(u,5.529,1.891+1.244*j,2.913,.067,1.182,'cover:#a7cbd4')
    for u in np.linspace(-8.411,6.556,6):
        f.box(u,5.384,3.043,.139,.237,4.097,'#a1a4a1')
        f.box(u,5.282,4.966,.201,.115,.637,'#909592')
        for d in (2.339,4.69):
            f.box(u,5.132,d,.264,.259,.246,'#d9d8cc')
            f.pane(u,5.099,d+.132,.187,.129,'#eeede0')
        for d in (1.324,2.524,3.772,5.046):
            f.box(u,5.61,d,.105,.108,.091,'#a8afac')
    for d in (1.27,2.518,3.761,5.011):
        f.box(-.924,5.533,d,15.099,.113,.108,'#bfc7c5')
    for u in (-5.417,3.563):
        f.bar((u,9.471,1.729),(u,5.636,4.526),.044,'patina:#b4947a',8)
        f.box(u,9.468,1.731,.148,.278,.18,'#858884')
        f.box(u,5.654,4.526,.152,.141,.216,'#877d70')
    f.box(0,.354,2.912,13.143,.446,3.786,'#a9a69e')
    for i in range(3):
        y=.555-i*.121
        base=.127-.004*i
        f.box(0,(y+base)/2,4.998+i*.346,13.497+.194*i,y-base,.362,'#b4b3aa')
        f.pane(0,y-.039,5.189+i*.346,13.518+.191*i,.027,'#737d80')
    for sign in (-1,1):
        u=sign*6.14
        _rail(f,(u,.573,2.277),(u,.573,4.853),3,.867,.029)
        _rail(f,(u,.558,4.943),(u,.249,5.887),2,.867,.029)
        f.bar((u,1.44,4.853),(u,1.425,4.943),.031,STEEL)
        for d in (2.359,3.52,4.778):
            f.bar((u,.571,d),(u,.851,d),.026,STEEL)
    # A small pale edge along the hedges ties these beds into the landing.
    for side in (-1,1):
        u=side*11.562
        f.box(u,.333,5.52,7.181,.356,.181,'#cecbc4')
        for dx in (-3.556,3.556):
            f.box(u+dx,.335,4.498,.158,.343,2.012,'#c1bdb6')
    # The planted strips and the bollards at the crossing already belong
    # to site_entrance_paths. Only add the short return of the rail here.
    _rail(f,(6.291,.549,2.171),(12.708,.179,2.171),6,.804,.029)
    _rail(f,(6.533,.562,3.109),(12.709,.178,3.109),6,.804,.029)
    for d in (2.127,3.154):
        g.quad(f.p(6.331,.167,d),f.p(12.753,.167,d),
               f.p(12.753,.196,d),f.p(6.331,.565,d),'#a7a6a1')
    g.quad(f.p(6.331,.565,2.127),f.p(6.331,.565,3.154),
           f.p(12.753,.196,3.154),f.p(12.753,.196,2.127),'#bcbcb6')


def build(s):
    if s.key != 'xueyuan':
        return []
    removed = _retire(s)
    for fn in (_music, _ruxin, _hospital):
        fn(s.static)
    s.notes.append(dict(section='Xueyuan | music hall, Ruxin and hospital facades',
                        evidence=FILE,replacedOverlayTriangles=removed,
                        note='原台基、道路与门前铺地用作定位基准。仅重建可核对的外立面与附属构件。'))
    for view in s.entries:
        if view.get('code') == 'refine-xy-clinic-south':
            view.update(title='校医院南门全景',
                        description='旧照中的玻璃雨棚与右侧楼梯间仍能在医院官网照片中找到，现按官网照片表现门口和蓝色楼名。')
    result=[]
    for id, title, code, t, e, fov, aspect, source, note in DATA['views']:
        r=DATA['sources'][source]
        result.append(dict(id=id,title=title,code='refine-obs-extxy-'+code,
                           target=t,eye=e,fov=fov,aspect=aspect,
                           url=r['url'],sourceTitle=r['title'],description=note))
    return result


def catalog(byid, add, ref, pose):
    hall=byid['PT102']
    hall.update(top=24.25,facade='晨兴音乐厅正面有三道深拱门。二层并排三扇大拱窗，顶层是一排六扇小拱窗。',
                roof='厅前橙色坡顶下是三角形山花，西翼栏杆沿平屋面展开。',
                entryInfo='入口右侧竖排厅名下方是带双道扶手的坡道。',
                limits='门窗数量据校园南路全景核对。拱廊进深、檐高和台阶尺寸为估计，山花纹样及圆形徽记只表现轮廓。')
    byid['L108'].update(facade='如心会议中心的弧形蓝玻璃幕墙下是一排浅色圆柱，后方墙面有两列窄窗。',
                        entryInfo='弧形幕墙一端是浅色石门框，门楣上“如心”两字略大于后面的“会议中心”。',
                        limits='入口和幕墙根据校方外景照片调整。幕墙弧度、分格和台阶尺寸为估计，沿用既有楼体位置。')
    byid['PT108'].update(facade='北航医院南门上方有蓝色楼名，横向窗带前是白色镂空方框。入口右侧为蓝色玻璃楼梯间。',
                         entryInfo='钢架玻璃雨棚下是带蓝色横条的玻璃门，入口两侧有金属扶手。',
                         limits='南立面据校医院官网照片与 2009 年旧照核对，照片拍摄日期及细部尺寸待核。就诊请以校医院公告为准。')
    for key, suffix in [('PT102','music'),('L108','ruxin'),('PT108','clinic')]:
        item=byid[key]
        match=next(row for row in item['near'] if len(row)>3 and
                   row[3].get('code')=='refine-obs-extxy-'+suffix)
        item['view']=match[1:3]
        item['siteLens']=dict(fov=match[3]['fov'],aspect=match[3]['aspect'])
