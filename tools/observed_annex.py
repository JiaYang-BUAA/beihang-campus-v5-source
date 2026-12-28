"""Exterior observations at halls 12–15, after refine_xy and closing_xy.

Keep both the central roof and the glazed wing walls. The overhead image gives
a relative light-well grid. The low angle panorama gives the cap silhouette.
"""
from collections import Counter
from math import sin, cos, pi
import numpy as np
from shapely.geometry import box, Polygon
from sitekit import ROOT, read
from refine_xy import Face

ROOF_ID = '东南附属建筑-03'
DATA = ROOT/'evidence'/'observed-annex.json'


def _retire(s):
    # Precision masks refer to the immutable lite asset. Do not erase the old
    # flat roof (10.26 m), its parapet, or either adjacent courtyard elevation.
    counts = Counter()
    curb = {
        'west junction': (80.415,355.60,80.80,361.60),
        'east junction': (253.80,354.40,254.20,360.40),
        'east landing': (253.80,246.40,254.20,254.40),
        'north apron': (236.80,241.42,248.80,241.79),
        'west path': (134.80,241.42,138.80,241.79),
    }

    def select(m, v, lo, hi, mid):
        if m == 0:
            ground = (lo[:,1]>.09) & (hi[:,1]<.35)
            mask = np.zeros(len(v), dtype=bool)
            for k,(x,z,X,Z) in curb.items():
                match = ground & (lo[:,0]>x)&(hi[:,0]<X)&(lo[:,2]>z)&(hi[:,2]<Z)
                counts[k] += int(match.sum())
                mask |= match
            return mask
        # Each of the 44 lights was a stack of two cuboids. All of their
        # vertices lie on one of these four exact levels, even the bottom faces.
        region = ((lo[:,0]>161.70)&(hi[:,0]<224.74)&(lo[:,2]>266.42)&(hi[:,2]<320.)
                  &(lo[:,1]>10.21)&(hi[:,1]<11.11))
        indices = np.flatnonzero(region)
        heights = v[indices,:,1]
        matched = np.zeros(len(heights), dtype=bool)
        for k,base,cap in [('old curb',10.23,10.81),('old cap',10.715,11.085)]:
            found = ((abs(heights-base)<.001)|(abs(heights-cap)<.001)).all(1)
            counts[k] += int(found.sum())
            matched |= found
        region[indices] = matched
        return region

    s.edit({0,59},select,'Observed annex | flat skylights and obstructing curbs')
    assert counts == {'old curb':528,'old cap':528,'north apron':72,
                      'east landing':48,'west path':24,'east junction':36,'west junction':36}, counts
    return dict(counts)


def _replace_parts(g, finish, section, predicate):
    # Only complete generated components within this building are replaced.
    # Decrement their original section, keeping the per-section audit useful.
    kept, found = [], []
    for row in g.parts[finish]:
        (found if predicate(row) else kept).append(row)
    if kept:
        g.parts[finish] = kept
    else:
        del g.parts[finish]
    g.stats[section] -= sum(map(len,found))
    return found


def _roof(s, grid):
    g = s.static
    g.begin('G112-115 | low hipped rooflights')
    colors = ['#cccac0','#becacc','#e1dfd2','#d3d7cf']
    roof = 10.26
    extent = []
    for j,z in enumerate(grid['rowZ']):
        n = 5+j%2
        for i in range(n):
            x = grid['centerX']+(i-.5*(n-1))*grid['pitch']
            extent.append((x,z))
            # Dark membrane flashing, pale upstands and a thin folded rim
            # replace the two opaque boxes of the earlier aerial reconstruction.
            g.flat(x,z,4.142,4.091,roof+.018,'#66655d')
            g.box(x,10.372,z,3.926,.231,3.914,'#aba99f')
            g.box(x,10.48,z,3.996,.095,3.979,'#d0cfc5')
            for sign in (-1,1):
                g.box(x+sign*1.93,10.547,z,.058,.084,3.921,'#999e99')
                g.box(x,10.548,z+sign*1.933,3.779,.079,.058,'#9b9e95')
            rim = [(x+a*1.857,10.543,z+b*1.838) for a,b in [(-1,-1),(-1,1),(1,1),(1,-1)]]
            crest = [(x+a*.202,11.048,z+b*.164) for a,b in [(-1,-1),(-1,1),(1,1),(1,-1)]]
            for k in range(4):
                g.quad(rim[k-1],rim[k],crest[k],crest[k-1],colors[k])
                g.beam(rim[k],crest[k],.055,.048,'#e2e1d7')
            g.quad(*crest,'#d9dbd2')
    assert len(extent)==44
    for x,z in extent:
        assert 157.55+2.1 < x < 229.55-2.1 and 262.35+2.08 < z < 324.55-2.08
    # Fine cap along the four existing upstands. The surrounding roof slab is
    # the surveyed one, not a second sheet added above it.
    g.border(193.55,293.45,72.,62.2,10.571,.269,'#bcbcb2')
    for z in (287.202,302.162):
        g.flat(193.55,z,71.813,.068,10.273,'#6d6d65')
    return len(extent)


def _walks(s):
    g = s.static
    g.begin('G112-115 | public approaches')
    # South street west end aligns with the existing G116 apron, which reaches
    # z=355.189. Keep its junction and the school on the opposite side clear.
    lane = Polygon([(80.4,355.607),(90.,355.195),(226.6,355.195),
                    (254.2,354.409),(254.2,360.383),(230.7,360.363),
                    (100.3,360.363),(80.4,361.589)])
    g.poly(lane,.116,'#7a7f7e',.254)
    s.protect(lane,'Street south of Weimin Hall',.14)
    for a,b in ((109.29,134.8),(138.9,179.08),(209.08,226.61)):
        g.box((a+b)/2,.025,355.068,b-a,.334,.234,'stone:#b2ae9f')
    for x,z,X,Z in [(80.4,361.738,100.33,360.516),(100.33,360.516,230.7,360.516),
                     (230.7,360.516,254.14,360.534),(226.69,355.062,252.23,354.338)]:
        g.beam((x,.033,z),(X,.033,Z),.229,.322,'stone:#aaa79a')
    # The slender west lane and the two stubs follow the published plan.
    # No new stair or door is asserted where the street elevation is unknown.
    west = box(134.829,241.41,138.792,355.192)
    for z,w in ((294.694,3.291),(318.451,2.536)):
        west = west.union(box(138.78,z-w/2,145.023,z+w/2))
    g.poly(west,.162,'walk:#b8b3a2',.32)
    s.protect(west,'West walk between halls 15 and 16',.132)
    for z in np.arange(242.98,355.08,1.81):
        if min(abs(z-q) for q in (290.,294.69,318.45)) < 2.44:
            continue
        g.flat(136.813,z,3.897,.021,.174,'#a49e90')
    # One connected surface from the corner steps to both existing pavements.
    # The chamfer follows the building rather than a rectangular placeholder.
    apron = Polygon([(138.792,243.516),(229.79,243.516),(236.73,241.404),
                     (254.176,241.404),(254.176,254.399),(249.447,262.8),
                     (249.447,324.946),(243.041,324.946),(243.041,253.961),
                     (238.028,247.936),(145.,247.936),(138.792,246.811)])
    g.poly(apron,.218,'tile:#b9b8ae',.358)
    s.protect(apron,'Northeast and east hall approaches',.13)
    for z in np.arange(247.,324.768,1.356):
        x = 243.623 if z>255 else 245.179
        g.tile((x,z,249.379,z+.021),.232,'#9f9e96')
    for x in np.arange(141.6,229.64,1.477):
        g.flat(x,245.78,.022,4.216,.23,'#a6a299')
    for x in (245.33,247.488):
        g.flat(x,292.418,.031,64.85,.241,'#aaa9a0')
    # Low rectangular tree bed just beyond the east apron. Leave the actual
    # row of plane trees in place below the crown line.
    for z,Z in ((258.39,289.49),(301.03,324.56)):
        g.box(250.858,.067,(z+Z)/2,2.55,.47,Z-z,'#6b8448')
        for x in (249.54,252.173):
            g.box(x,.061,(z+Z)/2,.142,.548,Z-z,'stone:#b3ae9e')
    # Flared fan of paving at the south entrance. Preserve the older treads.
    forecourt = Polygon([(183.85,350.057),(204.15,350.057),(207.72,353.684),
                         (209.075,355.193),(179.094,355.193),(180.228,353.918)])
    g.poly(forecourt,.201,'stone:#c4bfb0',.339)
    s.protect(forecourt,'Weimin south apron',.212)
    # A nearest-edge relocation would put two trunks in the road at the NE
    # corner. Reuse the existing planted verge and keep crown and trunk paired.
    for i,old,new in [(147,(250.8,246.86),(250.8,262.11)),
                      (148,(250.8,256.90),(250.8,272.13)),
                      (1442,(245.68,243.48),(250.8,281.93)),
                      (1186,(140.39,244.4),(140.47,251.76))]:
        for ni in (3,4):
            assert np.allclose(s.inst[ni][i,[0,2]],old,atol=.016)
            s.inst[ni][i,[0,2]] = new
    for x in np.arange(184.29,204.13,1.334):
        g.flat(x,354.468,.026,1.137,.214,'#a69e8c')
    for side in (-1,1):
        # The low stone wings and two changes of return are visible in the
        # head-on archival photograph. Preserve the clearance between them.
        x = 194+side*10.893
        g.box(x,.041,350.286,1.727,.376,5.753,'stone:#adae9f')
        g.box(x,.36,351.863,1.651,.298,2.804,'stone:#aaa89a')
        g.box(x,.525,351.857,1.741,.111,2.929,'stone:#c5c5b7')


def _corner(s):
    g = s.static
    f = Face(g,240.5,251,6,-5)
    sides = _replace_parts(g,'#b4b3aa','xy-r-G112',
                           lambda q: len(q)==12 and abs(q[:,:,1].min()-.263)<.001
                           and abs(q[:,:,1].max()-1.371)<.001
                           and abs(q[:,:,0].mean()-242.3)<3.1 and abs(q[:,:,2].mean()-249.5)<3.6)
    assert len(sides)==2
    g.begin('G112 | entrance flanks, mullions and side light')
    for sign in (-1,1):
        # The cheeks follow the falling profile of the stair. Two flared side
        # planes run back to the arrival level beneath the folded canopy.
        u = sign*3.911
        front,back = 4.221,.662
        d0,d1 = .412,1.196
        for x in (u-.324,u+.324):
            f.g.quad(f.p(x,.195,back),f.p(x,.195,front),
                     f.p(x,d0,front),f.p(x,d1,back),'stone:#bcb9ac')
        f.g.quad(f.p(u-.324,d1,back),f.p(u+.324,d1,back),
                 f.p(u+.324,d0,front),f.p(u-.324,d0,front),'stone:#d6d1c3')
        for d,y in ((front,d0),(back,d1)):
            f.g.quad(f.p(u-.324,.195,d),f.p(u+.324,.195,d),
                     f.p(u+.324,y,d),f.p(u-.324,y,d),'stone:#a5a497')
        g.quad(f.p(sign*4.238,.847,.886),f.p(sign*7.332,.266,.39),
               f.p(sign*7.199,.245,3.189),f.p(sign*4.238,.341,4.031),'stone:#b0b0a7')
        f.box(sign*2.91,2.495,.524,.218,3.228,.172,'#b4ac94')
        f.box(sign*2.91,2.442,.627,.043,3.086,.049,'#d2cbb6')
        f.box(sign*3.239,1.588,.247,.216,1.649,.067,'#606968')
        for u in (2.855,5.816,8.417):
            p = f.p(sign*u,0.,5.41 if u<7 else 4.567)
            x,z = p[0],p[2]
            g.post(x,z,.211,.274,.146,'steel:#646865',8)
            g.post(x,z,.257,1.041,.066,'steel:#ab4a43',8)
            for h in (.451,.798,.952):
                g.post(x,z,h,h+.088,.071,'#dedfcd',8)
            g.post(x,z,1.029,1.076,.076,'steel:#9ca39d',8)
    f.box(0,4.014,.522,6.005,.256,.194,'#bab39f')
    f.box(0,3.893,.599,5.589,.031,.107,'#6d695c')
    f.box(0,.925,.762,5.798,.027,.571,'#807c6f')
    for k in range(-6,7):
        f.box(k*.551,.917,1.795,.016,.014,1.456,'#878579')
    for u in (-1.445,1.445):
        f.box(u,2.315,.514,.064,2.599,.081,'#a8a99b')
    # The straight north return has a small door in the glass band beside the
    # broad chamfer lobby. The lettering in the photo is not legible.
    side = Face(g,233.782,248,0,-1)
    side.box(0,1.739,.28,1.952,3.078,.098,'#273a37')
    for u in (-.933,0,.933):
        side.box(u,1.759,.414,.077,3.023,.166,'#929c95')
    for h in (.323,3.117):
        side.box(0,h,.414,1.996,.102,.174,'#a6aba1')
    side.box(0,3.337,.497,2.154,.228,.494,'#9ba59f')
    for u in (-.47,.47):
        side.pane(u,1.587,.524,.853,.078,'#4e8db3')
    for u in (-.116,.116):
        side.bar((u,1.156,.563),(u,1.852,.563),.024,'#aebdb6')
    side.box(0,.247,.595,2.137,.081,.621,'stone:#c0bdb1')
    # Slender tower panel joints and the slender uprights to its north edge.
    t = Face(g,243.,265.578,1,0)
    for i in (-2.39,-1.32,.251,2.1):
        t.pane(i,13.316,1.153,.028,26.033,'#848d91')
    for u in (-2.888,2.926):
        t.bar((u,.281,1.683),(u,26.006,1.683),.052,'#bec7c6')
        for y in np.arange(1.52,26,2.177):
            t.beam((u,y,1.131),(u,y,1.697),.059,.056,'#8c9798')
    # At the end of the trimmed hedge there is a short white loop guard.
    for k in range(7):
        x = 252.14
        z = 255.268+.415*k
        for d in (-.198,.198):
            g.post(x,z+d,.13,.724,.023,'#d7dbd6',6)
        for j in range(6):
            a,b = pi*j/6,pi*(j+1)/6
            g.pipe((x,.724+.201*sin(a),z+.198*cos(a)),
                   (x,.724+.201*sin(b),z+.198*cos(b)),.023,'#e1e5df',5)
    g.beam((252.14,.371,255.058),(252.14,.371,257.991),.051,.056,'#bdc1bd')
    for z in (255.076,257.958):
        g.box(252.14,.135,z,.342,.126,.253,'#92958c')
    for k in range(18):
        z = 258.737+k*.601
        g.orb(251.067,.647+sin(k*.78)*.033,z,1.117,.594,.759,
              ['#587333','#607b36','#617937'][k%3],7,4)
        g.orb(251.473,.91,z+.136,.584,.326,.603,'#708a3b',6,3)
    # Only the foreground crossing visible in the reference is striped.
    for k in range(6):
        g.flat(246.228+.99*k,249.672,.459,3.083,.25,'#e8e5d7')


def _east(s):
    g = s.static
    g.begin('G113 | east return, spandrel screens and inset bay')
    f = Face(g,243.,291.625,1,0)
    # The top projecting ledge also runs along the east face. In the previous
    # mesh only the north wall had it. The full-height tower stays unobscured.
    span = 45.526
    f.box(0,20.486,.887,span-.08,.261,1.517,'#546363')
    f.box(0,20.406,1.603,span-.026,.151,.197,'#b8c0bc')
    f.box(0,20.953,1.536,span-.05,.721,.195,'#7d8985')
    for u in np.linspace(-22.47,22.47,18):
        f.box(u,20.977,1.684,.046,.641,.086,'#aeb6ae')
    for i in (2,5,10,14):
        f.pane((i/17-.5)*span,20.979,1.693,1.223,.551,'#394540')
    h = (24.6-.06)/6
    for j in range(6):
        y = .06+(j+.54)*h
        # The oblique view resolves narrow side-hung panes and a thin upper
        # transom. Show a sparse selection at a shallow opening angle.
        for i in range(34):
            u = ((i+.5)/34-.5)*span
            if j == 0 and -9.3<u<.4:
                continue
            if (i+2*j)%4 == 1:
                f.pane(u,y+.191,.253,.031,2.186,'#9aafa6')
            if j == 0 or (i*7+j*5)%13 not in (1,4):
                continue
            a,b = u-.598,u+.068
            l,t = y-.936,y+.685
            f.pane((a+b)/2,(l+t)/2,.261,b-a,t-l,'#203f40')
            for x in (a,b):
                g.raw([f.p(x,l,.276),f.p(x,l,.483),f.p(x,t,.276)],[(0,1,2)],'#304b46')
                f.beam((x,l,.493),(x,t,.281),.038,.039,'#879d94')
            g.quad(f.p(a,l,.481),f.p(b,l,.481),f.p(b,t,.275),f.p(a,t,.275),'#41695c')
            f.box((a+b)/2,l,.488,b-a+.071,.047,.039,'#9aafa3')
        if not 1 <= j <= 4:
            continue
        for k in range(2,33,4):
            if (k//4+3*j)%5 == 0 or (j==1 and k in (10,14)):
                continue
            u = (k/34-.5)*span
            y0 = y-2.046
            f.box(u,y0,.305,1.272,.793,.078,'#303e3a')
            for du in ((-.299,.298) if k%3 else (0.,)):
                f.box(u+du,y0,.356,.522,.646,.176,'#b9b9ac')
                f.pane(u+du,y0,.459,.412,.526,'#74827c')
                for dy in np.arange(-2,3)*.094:
                    f.pane(u+du,y0+dy,.472,.419,.028,'#a3aba0')
    # An interruption in the ground glazing is visible from the junction.
    # Only the recess and its unlettered surround are recoverable in this view.
    # Do not add a fictional set of doors or identify an accessible route.
    bay = Face(g,243.,296.124,1,0)
    bay.box(0,2.004,.28,7.263,3.891,.099,'#777e76')
    bay.box(0,4.049,.731,7.627,.404,1.013,'#a6aeaa')
    bay.box(0,3.812,.742,7.48,.104,1.042,'#535e5c')
    for side in (-1,1):
        bay.box(side*3.541,2.018,.515,.378,3.693,.596,'#a1aaa3')
        bay.box(side*3.337,2.032,.412,.09,3.468,.274,'#525f58')
    for j in range(5):
        bay.pane(0,1.022+j*.556,.343,6.546,.018,'#69766f')
    for i in (-1,0,1):
        bay.pane(i*1.647,2.02,.347,.024,3.431,'#69726b')
    bay.box(0,.258,.774,7.302,.103,1.063,'stone:#a8a799')


def _pot(g, x, z, angle):
    """Short paired cycads on the flanks of the photographed south portal."""
    offset = .439-.199
    for a,b,r,c in [(.199,.272,.315,'#786f63'),(.269,.332,.236,'#596578'),
                    (.328,.692,.279,'#8999aa'),(.68,.739,.311,'#51698a'),
                    (.738,.755,.256,'#594933')]:
        g.post(x,z,a+offset,b+offset,r,c,10)
    for i in range(10):
        a = i*2*pi/10+angle
        g.quad((x+.282*cos(a-.071),.397+offset,z+.282*sin(a-.071)),
               (x+.287*cos(a+.087),.466+offset,z+.287*sin(a+.087)),
               (x+.286*cos(a+.043),.618+offset,z+.286*sin(a+.043)),
               (x+.281*cos(a-.061),.548+offset,z+.281*sin(a-.061)),'#c4cdd0')
    g.post(x,z,.752+offset,1.211+offset,.103,'#685743',8)
    for j in range(11):
        a = angle+2.39996*j
        u = np.array([cos(a),0,sin(a)])
        v = np.array([-sin(a),0,cos(a)])
        origin = np.array([x,1.113+offset+.033*(j%3),z])
        w = .62+.17*sin(2.2*j)
        def p(t):
            return origin+u*w*t+[0.,.357*sin(pi*t)+(.17+.13*cos(j))*t,0.]
        for k in range(3):
            g.beam(p(k/3),p((k+1)/3),.028,.022,'#627637')
        for k in range(1,7):
            t = k/7.1
            for side in (-1,1):
                tip = p(t+.109)+side*v*(.081+.109*sin(pi*t))-[0,.072+.09*t,0]
                g.raw([p(t-.056),p(t+.031),tip],[(0,1,2)],['#536833','#3a5832','#425e2c'][j%3])


def _weimin(s):
    g = s.static
    text = _replace_parts(g,'#777456','xy-r-G114',
                          lambda v: np.abs(v[:,:,2]-351.105).max()<.0003 and
                          v[:,:,0].min()>187.8 and v[:,:,0].max()<200.2)
    old = _replace_parts(g,'#99aba9','xy-r-G114',
                         lambda v: abs(v[:,:,1].mean()-1.467)<.002 and
                         np.abs(v[:,:,2]-350.704).max()<.0004)
    assert len(text)>=3 and len(old)==1
    g.begin('G114 | raised sign, door heads and safety band')
    # Preserve the exact original triangulated Chinese outlines. Return only
    # their exterior edges, leaving the apertures inside the strokes open.
    sign = np.concatenate(text)
    front = sign.copy()
    front[:,:,2] = 351.224
    g.raw(front.reshape(-1,3),np.arange(front.size//3).reshape(-1,3),'#d3c5aa')
    edges = Counter()
    for t in front:
        points = list(map(tuple,t.tolist()))
        for k in range(3):
            edges[tuple(sorted((points[k-1],points[k])))] += 1
    for (a,b),n in edges.items():
        if n == 1 and a != b:
            g.quad(a,b,(*b[:2],351.071),(*a[:2],351.071),'#756b55')
    f = Face(g,194.,350.,0,1)
    for i in range(6):
        u = (i-2.5)*(11.846/6)
        f.pane(u,1.469,.712,1.824,.113,'#38598a')
        f.pane(u,1.515,.723,1.824,.015,'#8294ae')
        for side in (-1,1):
            f.pane(u+side*.877,1.788,.706,.021,2.634,'#748183')
        f.box(u,.554,.723,1.872,.147,.053,'#777e7d')
        f.pane(u,3.626,.716,1.826,.036,'#676d69')
    for u in (-3.939,0.,3.939):
        f.box(u,3.247,.781,3.784,.212,.265,'#7f8079')
        f.box(u,3.354,.884,3.862,.056,.11,'#a6a6a0')
    for side in (-1,1):
        f.box(side*6.116,2.898,.716,.185,5.079,.377,'#a5aba7')
        f.box(side*6.209,2.918,.938,.049,5.062,.04,'#b6b9b2')
        for j in (0,1,2):
            u = side*(2.068,5.314,8.792)[j]
            f.box(u,7.065,1.116,.194,.239,.128,'#727f84')
            f.box(u,5.482,4.593,.239,.085,.172,'#858e8c')
        _pot(g,194.+side*9.047,352.408,side*.11)
    for i in range(-6,7):
        f.box(i*1.401,.447,1.929,.017,.017,2.285,'#928f88')
    # Longitudinal seams cross the previously modelled short soffit joints.
    for d in (1.437,2.549,3.656):
        f.box(0,5.052,d,19.693,.027,.026,'#838c8c')
    for u in np.linspace(-8.952,8.952,10):
        for d in (1.428,3.65):
            g.post(194+u,350+d,5.001,5.022,.058,'#ebead1',8)


def build(s):
    if s.key != 'xueyuan':
        return []
    data = read(DATA)
    removed = _retire(s)
    n = _roof(s,data['grid'])
    _walks(s)
    _corner(s)
    _east(s)
    _weimin(s)
    s.notes.append(dict(section='G112-115 | registered rooflights',count=n,
                        stations=data['grid']['rowZ'],replaced=removed,
                        source='evidence/observed-annex.json'))
    result = []
    for row in data['views']:
        src = data['sources'][row['source']]
        result.append(dict(id=row['id'],title=row['title'],code='refine-obs-annex-'+row['key'],
                           target=row['target'],eye=row['eye'],fov=row['fov'],aspect=row['aspect'],
                           url=src['url'],sourceTitle=src['title'],description=row['description']))
    return result


def catalog(byid,add,ref,pose):
    data = read(DATA)
    for bid, keys in [('G112',('map','cornerPhoto')),('G113',('eastPoint','cornerPhoto')),
                      ('G114',('southPoint','map','street')),('G115',('map','westPoint')),
                      (ROOF_ID,('aerial','panorama'))]:
        b = byid[bid]
        for k in keys:
            src = data['sources'][k]
            code = 'ANNEX.'+k.upper()
            if code not in b['sourceIds']:
                ref(code,src['title'],src['url'],src['observation'],src.get('date','公开资料'))
                b['sourceIds'].append(code)
    roof = byid[ROOF_ID]
    roof.update(roof='低屋面上有八排浅坡方形天窗，五个和六个交错，共 44 个。第四排和第六排以南各有一道较宽的间隔。',
                position='十二至十五馆之间。北侧是十二馆，南侧是为民楼，东西两侧为十三馆和十五馆。',
                facade='低屋面周围有较高的楼翼。天窗下部是浅色方框，四个斜面在上方收拢。',
                limits='排列和相对间距按冬季影像拟合，低矮天窗的轮廓参考新主楼方向的实景。天窗高度、边框和屋面细部均为估计。',
                aliases=list(dict.fromkeys([*roof['aliases'],'中央采光顶','采光屋盖','科研楼天窗','十二至十五馆屋盖'])))
    roof['view'] = [[193.55,10.71,293.45],[191.72,77.937,316.08]]
    roof['target'] = roof['view'][0]
    roof['siteLens'] = dict(fov=59,aspect=1.24)
    roof['distance'] = round(float(np.linalg.norm(np.subtract(*roof['view']))),2)
    byid['G112']['limits'] += '东北角门厅依据实拍，门前护柱及绿篱的数量和现况可能变化。'
    byid['G113']['facade'] += '东侧层间有成组的开口和白色机箱。底层窗带中部可见一处收进的灰色开间。'
    byid['G113']['limits'] += '东侧开间与地图入口的位置近似，照片未看清门扇，不据此推定通行状态。'
    byid['G114']['facade'] += '入口有立体字、蓝色玻璃防撞带和两侧盆栽。门前浅色铺地接向楼南侧的路。'
    byid['G115']['position'] += '西侧是通向十六馆一带的南北步道。'
    byid['G115']['limits'] += '西侧步道参照校图和开放地图，西门外观及开放情况尚未确认。'
