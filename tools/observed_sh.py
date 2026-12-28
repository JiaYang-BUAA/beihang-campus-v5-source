"""Shahe central axis. Distances in model metres. The illustrated lake level is an
estimate between the winter image and the mapped lake. Preserve the independent
fountain, seasonal railings and water material of the northern Sky Mirror.
"""
import json
from pathlib import Path
from math import pi, cos, sin, hypot

DATA = json.loads((Path(__file__).resolve().parents[1] / 'evidence/observed-sh.json').read_text('utf-8-sig'))
SRC = DATA['sources']
GEO = DATA['geometry']
DECK = (-14.25,135.53,9.13,143.31)
BELL = -2.21


def water_loop():
    """One closed outline for earcut, the map and place picking."""
    ring = GEO['waterXZ']
    for _ in range(2):
        ring = [[(1-t)*x+t*X,(1-t)*z+t*Z]
                for (x,z),(X,Z) in zip(ring,ring[1:]+ring[:1]) for t in (.225,.775)]
    return [[round(x,3),round(z,3)] for x,z in ring]


def catalog(add,ref,pose):
    refs = [('SH.LAKE.N','lakeNaming'),('SH.LAKE.P','photos'),('SH.LAKE.A','imagery')]
    for code,k in refs:
        r = SRC[k]
        ref(code,r['title'],r['url'],r['note'])
    ring = water_loop()
    x,z = zip(*ring)
    item = add('SH-LAKE','南湖',[min(x),min(z),max(x),max(z)],[8,1.65,102],[39,65,179],49,
               '大钟广场北端，西岸是校训树，东南侧是三号教学楼。',
               '从大钟往北走到广场尽头，可以看到临湖平台。湖岸向东伸出一处小湾，林间小路分别通向东西两岸。',
               ['SH-26','SH.LAKE.N','SH.LAKE.P','SH.LAKE.A'],
               aliases=['沙河南湖','南湖畔','南湖步道','南湖观景台','South Lake'],
               kind='garden',level='direct',areas=[ring],top=.45,
               limits='湖名与方位据北航校图。水线随季节变化，岸坡、平台尺度与林间步道按公开影像近似复原。')
    item['area'] = round(abs(sum(x*Z-X*z for (x,z),(X,Z) in zip(ring,ring[1:]+ring[:1])))*.5,2)


def _retire(s):
    """Select complete predecessor slabs, preserving the sculpture meshes."""
    import numpy as np
    def choose(mat,t,lo,hi,mid):
        def within(x,z,X,Z):
            return (lo[:,0]>=x)&(lo[:,2]>=z)&(hi[:,0]<=X)&(hi[:,2]<=Z)
        def flat(y):
            return (abs(lo[:,1]-y)<.0001)&(abs(hi[:,1]-y)<.0001)
        if mat==8:
            return within(-32,65,49,140)&flat(.12)
        if mat==6:
            disk = within(-34,63,51,141)&flat(.09)
            # A retained trail from the east has one end cap inside the box.
            paths = (within(-65,53,67,173)&(lo[:,1]>.0555)&(hi[:,1]<.1299)
                     &(abs(lo[:,1]-.0585)>.00008)&(abs(lo[:,1]-.1285)>.00008))
            return disk|paths
        if mat==5:
            return within(-14.46,214.19,8.51,232.91)&(lo[:,1]>.129)&(hi[:,1]<.171)
        if mat in (23,25,29,30):
            return within(-30.31,156.48,16.71,305.01)&(lo[:,1]>.09)&(hi[:,1]<.421)
        if mat==58:
            return ((within(-16,196.98,11.54,287.86)&flat(.387)) |
                    (within(-20.76,232.89,17.14,282.73)&flat(.403)))
        if mat==60:
            return within(-10.17,187.68,5.75,277.68)&flat(.386)
        # Select the V4 kerbs by vertex heights, keeping bronze, lights,
        # footings, patterned bands and the actual step geometry.
        candidate = within(-21,187.68,17.2,390.01)&(lo[:,1]>.246)&(hi[:,1]<.424)
        candidate |= within(28.99,123.62,49.81,136.4)
        pick = np.flatnonzero(candidate)
        out = np.zeros(len(t),dtype=bool)
        if not len(pick):
            return out
        y = t[pick,:,1]
        def pair(b,h):
            return ((abs(y-b)<.00008)|(abs(y-h)<.00008)).all(1)
        c = mid[pick]
        edge = (pair(.337,.419)|pair(.309,.407)|pair(.379,.411))&(c[:,2]<287.86)
        pad = pair(.3105,.4235)&(abs(c[:,0]-BELL)<9.181)&(abs(c[:,2]-242.16)<6.26)
        oldpath = pair(.247,.333)&((c[:,2]>=299.99)|(c[:,0]>28.9))
        oldpath |= pair(.25,.336)&(c[:,0]>37.99)&(c[:,2]<136.4)
        out[pick] = edge | pad | oldpath
        return out
    s.edit({5,6,8,23,25,29,30,53,58,60},choose,'sh-observed-lake-and-superseded-axis-paving')


def _willow(g):
    g.pipe((0,-.26,0),(.15,2.14,.04),.203,'#655442',7)
    for i in range(6):
        a = i*2.39996
        x,z = cos(a),sin(a)
        y = 3.97+.46*(i%3)
        col = ('#648342','#779343','#728c3f','#617f39','#6f8c43','#58773b')[i]
        g.pipe((.11,1.28+.109*i,.03),(1.83*x,y,1.83*z),.086,'#665843',5)
        g.orb(1.85*x,y+.82,1.85*z,1.87,1.83,1.77,col,7,4)
        for j in range(6):
            k = a-.45+j*.171
            u,v = cos(k),sin(k)
            r = 2.9+.33*sin(75*k)
            h = y-2.05+.62*sin(38*k)
            p = [(2.31*u,y+.97,2.31*v),(r*u-.24*v,y-.05,r*v+.24*u),
                 (r*u+.24*v,y-.05,r*v-.24*u),((r+.27)*u,h,(r+.27)*v)]
            g.raw(p,[(0,1,2),(1,3,2)],('#7b9a4a','#829f4d','#648342')[j%3])
    g.orb(.19,5.742,.22,2.135,1.64,2.341,'#769245',8,4)


def _reeds(g):
    for i in range(17):
        a = 2.4*i
        u,v = cos(a),sin(a)
        x,z = .038*i*u,.038*i*v
        y = .78+.49*abs(sin(i*1.13))
        w = .035+.019*abs(cos(i))
        p = [(x-w*v,-.077,z+w*u),(x+w*v,-.077,z-w*u),
             (x+.083*u-w*v,.71*y,z+.083*v+w*u),(x+.083*u+w*v,.71*y,z+.083*v-w*u),
             (x+.216*u,y,z+.216*v)]
        g.raw(p,[(0,1,2),(2,1,3),(2,3,4)],
              ('#616e37','#717d37','#708642','#7b8c47','#506a36')[i%5])


def _bank(s,lake):
    from sitekit import np,sh,tri,parts,rect
    g = s.static
    g.begin('SH-LAKE | uneven margin, wet sand, reeds and willow canopy')
    g.poly(lake,.115,'shahelake:#497972')
    edge = lake.exterior
    older = lake
    deck = rect(*DECK)
    # Shared-edge sloping beach. Each strip is a ring, not a filled disk.
    for d,col in ((.54,'#9c9271'),(3.04,'#c8b899'),(3.65,'#a29968'),(4.62,'#809753')):
        outer = lake.buffer(d,quad_segs=2)
        strip = outer.difference(older).difference(deck)
        for p in parts(strip):
            xz,faces = tri(p)
            r = sh.distance(edge,sh.points(xz))
            y = np.interp(r,[0,.54,3.04,3.65,4.62],[.115,.144,.252,.232,.035])
            g.raw(np.c_[xz[:,0],y,xz[:,1]],faces[:,::-1],col)
        older = outer
    for (x,z),(X,Z) in zip(older.exterior.coords,older.exterior.coords[1:]):
        g.quad((x,.035,z),(X,.035,Z),(X,-.065,Z),(x,-.065,z),'#809753')
    s.protect(lake.buffer(3.41,quad_segs=2),'SH-LAKE | shore')
    s.kit('South Lake reeds',_reeds)
    s.kit('South Lake willow',_willow)
    rng = np.random.default_rng(6419)
    for x,z,n in [(-22,122,14),(-21,97,12),(-2,81,20),(9,72,24),
                  (28,76,15),(40,101,19),(27,118,14),(15,129,10)]:
        center = edge.project(sh.Point(x,z))
        for j in range(n):
            d = (center+(j-n/2)*.432+rng.uniform(-.12,.12))%edge.length
            p = edge.interpolate(d)
            q = edge.interpolate((d+.48)%edge.length)
            a = np.arctan2(q.y-p.y,q.x-p.x)
            step = rng.uniform(-.48,1.17)
            scale = rng.uniform(.58,1.26)
            s.place('South Lake reeds',p.x+step*sin(a),.105+.049*max(0,step),
                    p.y-step*cos(a),a+j*1.51,scale)
    for x,z in [(-28.35,113.44),(-25.36,97.13),(-10.19,85.64),(14.25,67.42),
                (39.8,94.03),(17.14,133.54),(-18.85,133.34)]:
        for j in range(4):
            r = .28+.21*rng.random()
            g.orb(x+.68*j-.92,.234,z+.45*sin(j*2),r*1.439,r*.71,r,
                  ('#a89e85','#918973','#a19981','#b7a98e')[j],6,3)
    return older



def _terrace(g):
    import numpy as np
    g.begin('SH-LAKE | timber platform, railing and stone landing')
    x,z,X,Z = DECK
    center = (x+X)*.5
    for u in np.linspace(x+.48,X-.48,8):
        for v in [z+.52,Z-.53]:
            g.box(u,.297,v,.335,.71,.325,'#706858')
        g.box(u,.491,(z+Z)*.5,.223,.146,Z-z-.09,'#5b483b')
    g.box(center,.596,(z+Z)*.5,X-x,.122,Z-z,'#594134')
    g.box(center,.564,z-.035,X-x+.056,.212,.083,'#694d3c')
    for j in range(39):
        w = (Z-z)/39
        ends = [x,*np.arange(x+1.46+1.37*(j%2),X-.44,3.66),X]
        for i,(u,v) in enumerate(zip(ends,ends[1:])):
            g.flat((u+v)*.5,z+w*(j+.5),v-u-.016,w-.012,.679,
                   ('#91705a','#9b7860','#99745a','#916d56')[(j+i*3)%4])
    nodes = set()
    for a,b,n in [((x+.12,z+.1),(X-.12,z+.1),13),
                  ((x+.12,z+.1),(x+.12,Z-.15),4),
                  ((X-.12,z+.1),(X-.12,Z-.15),4)]:
        p = np.linspace(a,b,n+1)
        nodes.update(map(tuple,p))
        for y,w,h,c in [(1.728,.12,.084,'#775a46'),(.849,.058,.049,'#615446'),
                        (1.546,.044,.036,'#675141')]:
            g.beam((a[0],y,a[1]),(b[0],y,b[1]),w,h,c)
        for u,v in zip(p,p[1:]):
            for xx,zz in np.linspace(u,v,7)[1:-1]:
                g.box(xx,1.203,zz,.025,.68,.025,'#5b544a')
    for xx,zz in sorted(nodes):
        g.box(xx,1.181,zz,.089,1.072,.089,'#6a5342')
        g.box(xx,.721,zz,.151,.083,.151,'#4d473e')
    for j in range(2):
        y = .565-.113*j
        g.box(center,y*.5,Z+.214+.428*j,X-x,y,.428,'#bdb9ad')
        g.flat(center,Z+.383+.428*j,X-x-.04,.055,y+.007,'#e5e0d7')
    g.box(center,.144,(Z+.856+151.74)*.5,X-x,.394,151.74-Z-.856,'tile:#c8c3b7')
    for v in np.arange(144.98,151.73,1.16):
        g.flat(center,v,X-x-.024,.029,.351,'#9e9d93')


def _grove(s,bank):
    from sitekit import np,sh,LineString,Point,smooth,rect,parts
    g = s.static
    g.begin('SH-LAKE | west grove, east tributary and trail forks')
    routes = [[[(x-875)*.2019+BELL,(z-917)*.2012+242.42] for x,z in pts]
              for pts in GEO['walksPx']]
    # Ease the mouths to existing routes and skirt the retained lamp posts.
    routes[0][0] = [-12.1,53.4]
    routes[0][-1] = [-14.04,146.44]
    routes[1][-1] = [-23.68,158.84]
    routes[3][0] = [34.61,53.4]
    routes[3][-1] = [42.42,96.37]
    routes[4][1:2] = [[49.34,86.94],[56.04,87.92]]
    routes[5][0] = [43.07,112.28]
    routes[5][-1] = [9.,146.48]
    routes[7] = [[60.65,113.91],[55.8,115.71],[49.39,115.29],[46.66,118.54],
                 [45.36,127.16],[46.22,132.62]]
    routes.extend([[[-46.44,113.11],[-42,112.62],[-40.94,112.59]],
                   [[44.16,82.85],[54.93,78.18],[66.43,72.19]],
                   [[39.,125.],[42.13,124.35],[45.41,123.5]],
                   [[42.42,96.37],[49.06,98.42],[51.23,104.76],
                    [48.81,109.77],[43.07,112.28]]])
    lines = [LineString(smooth(route,2)) for route in routes]
    pieces = [path.buffer(.865 if i in (2,6,7,9) else 1.123,quad_segs=3)
              for i,path in enumerate(lines)]
    space = sh.union_all(pieces).simplify(.048,preserve_topology=True)
    from observed_motto import WEST_X,EAST_X
    plinth = rect(WEST_X,108.99,EAST_X,116.37)
    dock = rect(DECK[0],DECK[1],DECK[2],151.74)
    pavement = rect(-24.34,151.74,19.92,306.29)
    link = LineString([(39,125),(45.31,132.14),(48.95,136.27)]).buffer(1.37,quad_segs=3)
    space = space.union(link)
    forecourt = sh.union_all([dock,pavement,plinth,rect(48.905,116.605,74.535,139)])
    space = space.difference(forecourt).difference(bank)
    verge = space.buffer(-.106,join_style='mitre').simplify(.019)
    g.poly(space.difference(verge),.181,'walk:#b0ab95')
    g.poly(verge,.181,'walk:#cfc4ab')
    for p in parts(space):
        for loop in [p.exterior,*p.interiors]:
            for (x,z),(X,Z) in zip(loop.coords,loop.coords[1:]):
                g.quad((x,.181,z),(X,.181,Z),(X,-.069,Z),(x,-.069,z),'#aca694')
    s.protect(space,'SH-LAKE | walking paths',.32)
    s.protect(dock,'SH-LAKE | timber terrace',.4)
    planted = []
    for kind,points in [
            ('South Lake willow',[(-33.5,107.1),(-28.32,127.81),(-18.5,137.28),
                (13.81,138.01),(23.34,131.66),(36.25,114.99),(38.79,78.43)]),
            ('Way tree',[(-31.49,118.4),(-31.9,96.97),(-20.01,85.27),
                (-22.13,92.35),(-9.22,77.03),(-3.54,72.56),(2.91,66.14),
                (25.64,66.71),(31.94,71.56),(29.43,126.63),(34.04,122.41),
                (34.88,134.04),(21.51,146.55),(-12.84,69.21),(-28.32,74.09),
                (-40.11,132.18),(-38.17,141.44),(-24.86,148.07),(-18.91,149.1)])]:
        for i,(x,z) in enumerate(points):
            p = Point(x,z)
            if bank.distance(p)<.19 or space.distance(p)<.88 or forecourt.distance(p)<1.47:
                continue
            if np.min(np.sum((s.treeXY-[x,z])**2,axis=1))<3.36**2:
                continue
            if any(hypot(u-x,v-z)<4.38 for u,v in planted):
                continue
            s.place(kind,x,.044,z,i*1.763,1.04+.212*abs(sin(i*1.38)))
            planted.append((x,z))
    if planted:
        s.protect(sh.MultiPoint(planted).buffer(1.77,quad_segs=4),'SH-LAKE | grove')
    return space



def _plaza(s):
    from sitekit import rect,sh,np,parts
    g = s.static
    g.begin('SH-BELL | granite paving, four grass courts and tree trenches')
    base = rect(-24.34,151.74,19.92,306.29)
    pad = rect(-11.38,235.915,6.96,248.405)
    lawns = [rect(*q) for q in GEO['lawnXZ']]
    trunks = []
    slots = []
    blocks = [(156.1,162.46),(168.21,174.57),(180.32,186.68),(192.43,198.79),
              (204.54,210.9),(216.65,223.01),(228.76,235.12),(241.64,247.91),
              (288.12,294.48),(299.31,305.24)]
    for sign in (-1,1):
        for i,(a,b) in enumerate(blocks):
            for k,r in enumerate((12.82,16.93)):
                x = BELL+sign*r
                slots.append(rect(x-.885,a,x+.885,b))
                trunks.append((x,.357,(a+b)*.5,i,k))
    cut = sh.union_all(lawns[:6]+slots)
    pavement = base.difference(cut)
    relief = pad.difference(cut)
    main = pavement.difference(pad)
    lines = []
    for z in (161.92,173.69,181.03,212.91,231.52,242.42,254.57,263.38,274.69,284.37,305.9):
        lines.append(rect(-24.34,z-.19,19.92,z+.19))
    for x in (BELL-10.77,BELL+10.77):
        lines.append(rect(x-.099,151.74,x+.099,306.29))
    bands = sh.union_all(lines)
    # Inlaid stone bands and turf share the same plane without overlap.
    g.poly(main.difference(bands),.351,'tile:#c3bfb3')
    g.poly(main.intersection(bands),.351,'tile:#d4d1c6')
    g.poly(relief,.4235,'tile:#c2bdb3')
    for x,X in [(-24.34,DECK[0]),(DECK[2],19.92)]:
        g.quad((x,.351,151.74),(X,.351,151.74),(X,-.075,151.74),(x,-.075,151.74),'#a9a498')
    for x in [-24.34,19.92]:
        g.quad((x,.351,151.74),(x,.351,323.63),(x,-.075,323.63),(x,-.075,151.74),'#a9a498')
    for p in parts(relief):
        for (x,z),(X,Z) in zip(p.exterior.coords,p.exterior.coords[1:]):
            g.quad((x,.4235,z),(X,.4235,Z),(X,.349,Z),(x,.349,z),'#a8a297')
    for plot in lawns[:6]+slots:
        inner = plot.buffer(-.137,join_style='mitre')
        g.poly(plot.difference(inner),.351,'tile:#a8a598')
        g.poly(inner,.351,'lawn:#809454' if plot.area>17 else 'lawn:#758a49')
    for x,y,z,i,k in trunks:
        if np.min(np.sum((s.treeXY-[x,z])**2,axis=1)) < 3.57**2:
            continue
        asset = 'Way tree' if k==1 else 'Braced sapling'
        scale = (.771 if k==1 else 1.484)+.127*sin(i*.79+x)
        s.place(asset,x,y,z,i*2.4,scale)
    g.begin('SH-SG | north forecourt and paths across the entry gardens')
    south = rect(-23.44,323.63,16.78,384.87)
    turf = lawns[6]
    side = [rect(x-.769,z,x+.769,z+5.79) for x in (-16.64,9.82)
            for z in (327.13,336.46,355.55,365.21,374.77)]
    joints = sh.union_all([rect(-23.44,z-.18,16.78,z+.18)
                           for z in (324.6,334.36,346.77,355.33,364.79,374.4,383.12)])
    surface = south.difference(sh.union_all([turf,*side]))
    g.poly(surface.difference(joints),.351,'tile:#bdbbad')
    g.poly(surface.intersection(joints),.351,'tile:#d6d2c7')
    for plot in (turf,*side):
        inner = plot.buffer(-.122,join_style='mitre')
        g.poly(plot.difference(inner),.351,'tile:#a9a696')
        g.poly(inner,.351,'lawn:#7c9252')
    for j,plot in enumerate(side):
        x,z = plot.centroid.coords[0]
        if np.min(np.sum((s.treeXY-[x,z])**2,axis=1)) > 3.22**2:
            s.place('Braced sapling',x,.353,z,j*2.2,1.45+.17*sin(x+z))
    g.tile((-24.34,306.29,19.92,323.63),.351,'tile:#bdbab0')
    g.quad((-23.44,.351,384.87),(-23.44,.225,388.86),(16.78,.225,388.86),
           (16.78,.351,384.87),'tile:#c2bcab')
    for x in (-23.44,16.78):
        g.quad((x,.351,323.63),(x,.351,384.87),(x,-.077,384.87),(x,-.077,323.63),'#a09e94')
        g.quad((x,.351,384.87),(x,.225,388.86),(x,-.077,388.86),(x,-.077,384.87),'#a09e94')
    for x,X in [(-24.34,-23.44),(16.78,19.92)]:
        g.quad((x,.351,323.63),(X,.351,323.63),(X,-.069,323.63),(x,-.069,323.63),'#a4a092')
    s.protect(sh.union_all([rect(-12,151.74,7.5,306.29),rect(-11,323.63,5.03,388.86)]),
              'Shahe | central lawns')


def _mirror(s):
    """Plant the side gardens from the original plan. Nothing touches the pool."""
    from sitekit import np, LineString, Point, sh
    g = s.static
    g.begin('SH-AXIS | garden groups and stepped overlook')
    # Pixel centres of the main shrub groups on the public landscape drawing.
    groups = [(194,494),(208,535),(211,591),(236,616),(197,685),
              (211,780),(234,781),(200,832),(225,885),(201,977),(228,961),
              (195,1094),(878,485),(916,501),(930,539),(903,558),(911,661),
              (932,686),(913,777),(926,837),(923,879),(901,894),(923,967),
              (922,1015),(932,1108)]
    diagonals = [LineString([(-5+sign*26.17,-23.7-sign*4.73),
                             (-5+sign*65.62,-23.7-sign*10.306)]) for sign in (-1,1)]
    paths = sh.union_all([q.buffer(1.01) for q in diagonals]+
                         [LineString([(-75,z),(65,z)]).buffer(d)
                          for z,d in [(-87.02,1.13),(-42.51,1.92),(8.65,1.13)]])
    # Existing upper row and small trees already supply the vertical rhythm.
    # New planting stays in the outer half of each lawn behind the overlook.
    placed = []
    for i,(u,v) in enumerate(groups):
        x = -5+(u-571)/6.54
        z = -42.51+(v-730)*.1612
        for j in range(4):
            a = i*2.4+j*2.061
            r = (0,1.41,1.77,1.25)[j]
            xx,zz = x+r*cos(a),z+r*sin(a)
            if paths.distance(Point(xx,zz))<1.17 or abs(xx+5)>60.24:
                continue
            if np.min(np.sum((s.treeXY-[xx,zz])**2,axis=1))<1.38**2:
                continue
            if any(hypot(xx-U,zz-V)<1.16 for U,V in placed):
                continue
            kind = 'Dwarf maple' if j==0 and i%3!=0 else 'Privet'
            scale = (.67+.14*cos(i)) if kind=='Dwarf maple' else 1.77+.49*sin(i+2*j)
            s.place(kind,xx,.453,zz,a,scale)
            placed.append((xx,zz))
        for j in range(4):
            xx,zz = x+2.45*cos(i+1.571*j),z+2.31*sin(i+1.571*j)
            if paths.distance(Point(xx,zz))>.67 and abs(xx+5)<60.21:
                s.place('Tuft',xx,.451,zz,i+j,1.73+.24*sin(i+j))
    for sign in (-1,1):
        # The original bench strip is .712 wide. Use its front face and the
        # low approach paving. Do not cross cut the seasonal railing or jets.
        for z0,z1 in [(-91.64,-44.42),(-40.60,28.16)]:
            for z in np.arange(z0+3.19,z1-1.86,7.9):
                if min(abs(z-p) for p in (-87.02,8.65))<3.56:
                    continue
                face = -5+26.832*sign
                g.box(face,1.087,z,.019,.027,4.646,'#787970')
                for v in (-1.18,0,1.18):
                    g.flat(-5+27.19*sign,z+v,.702,.021,1.185,'#96938b')
                # Recessed lights on the riser are visible in the night view.
                for v in (-1.59,1.59):
                    g.box(face,.839,z+v,.036,.135,.276,'#74756b')
                    g.box(face-.022*sign,.839,z+v,.018,.055,.176,'#ede2be')
            for z in np.arange(z0+1.12,z1-.9,2.24):
                if min(abs(z-t) for t in (-87.02,-71.14,-58.36,-8.25,8.65,15.71)) < 1.23:
                    continue
                if diagonals[(1+sign)//2].distance(Point(-5+26.13*sign,z))<1.14:
                    continue
                g.flat(-5+26.03*sign,z,1.36,.022,.602,'#858578')


def build(s):
    if s.key!='shahe':
        return []
    from sitekit import Polygon, rect
    lake = Polygon(water_loop())
    assert lake.is_valid and lake.distance(rect(*DECK))>3.48
    _retire(s)
    bank = _bank(s,lake)
    _terrace(s.static)
    paths = _grove(s,bank)
    _plaza(s)
    _mirror(s)
    _shore_fittings(s,bank,paths)
    s.notes.append(dict(section='Shahe central axis', item='SH-LAKE',
                        limits='湖岸为中间水位示意。水面和拾取轮廓共用一条边线，天空之镜沿用原有干湿季切换。',
                        estimatedWaterArea=round(lake.area,2),
                        lakeClearOfWalks=round(paths.distance(lake),3),
                        evidence='evidence/observed-sh.json'))
    rows = [
        ('SH-LAKE','南岸临湖平台','lake-deck',[-2.62,1.16,135.63],[9.61,3.62,119.8],48,
         'photos','从湖面望向大钟广场，可以看到平台底下的支墩、深色栏杆和横铺的面板。平台分段与高度按照片估计。'),
        ('SH-LAKE','从南岸看校训树','lake-west',[-32.44,1.94,112.41],[-9.54,2.63,136.74],48,
         'photos','沿平台向西北望去，校训树在西岸的林间。近水处有草丛和浅色的裸岸，岸线随水位而变。'),
        ('SH-LAKE','湖东小湾和林间小路','lake-inlet',[38.34,1.37,105.14],[22.61,21.5,123.16],52,
         'SH-26','湖东有一处向外伸出的小湾，小路在岸边分叉。树下的转折和步道宽度依据校图近似绘制。'),
        ('SH-BELL','大钟广场的四块小草坪','bell-garden',[-2.21,1.82,242.42],[4.81,20.27,266.54],52,
         'photos','大钟周围有四块小草坪，南面是开敞的石铺广场。石凳和金白色多球灯沿两侧排列。'),
        ('SH-SG','从南门沿中轴望向大钟','gate-axis',[-2.21,4.38,242.42],[-4.51,6.35,348.72],34,
         'plaza','南门内的广场沿中轴向北接大钟和南湖，教学楼在右侧，实验楼在左侧。横向路两侧的草坪按航片近似复原。'),
        ('SH-AXIS','观景台阶与侧翼绿地','mirror-garden',[-38.15,1.43,-57.88],[-21.62,8.97,-39.48],53,
         'SH-SKYDETAIL','观景台阶沿水池两侧展开，横向步道穿过树行。外缘的灌木成组分布，树种与体量为示意。')
    ]
    return [dict(id=id,title=title,code='refine-obs-sh-'+code,target=target,eye=eye,
                 fov=fov,url=SRC[key]['url'],sourceTitle=SRC[key].get('title','北京航空航天大学 · 沙河校区平面图'),
                 description=description)
            for id,title,code,target,eye,fov,key,description in rows]

def _shore_fittings(s,bank,paths):
    """Correct the old freestanding lamp in water. Keep shaft and cap together."""
    from sitekit import Point
    from sitekit import np
    from observed_mesh import within
    g=s.static
    g.begin('SH-LAKE | existing lamp on eastern path')
    def pole(mat,v,l,h,c):
        return within(l,h,(29.3,97.49,30.2,98.01)) & (h[:,1]<6.21) & (l[:,1]>-.05)
    tag='SH-LAKE street light in open water'
    s.edit({3,12},pole,tag)
    gone={r['mat']:r['removed']for r in s.strip if r['tag']==tag}
    assert gone=={3:12,12:12},gone
    # Use a surveyed verge, clear of the path and the lake. Leave the lake's
    # appearance and its reflections independent of the Sky Mirror season.
    target=Point(51.701,95.963)
    assert target.distance(bank)>.59 and .41<target.distance(paths)<6.2
    s.protect(target.buffer(.572),tag)
    s.place('Street standard',target.x,.059,target.y,pi*.68,.843)
    s.notes.append(dict(section='Lake verge light',before=[29.75,97.75],
                        after=[target.x,target.y],clearanceToBank=round(target.distance(bank),2)))
    # Replace box tops only. Keep the original little lights and their posts. The
    # 2.514 by 1.953 m lower box becomes a mulch bed and 3 x 3 live shrubs.
    centres=[(sign,z)for sign in (-1,1)for a,b in [(-91.64,-44.42),(-40.60,28.16)]
             for z in np.arange(a+3.19,b-1.86,7.9)]
    def retired(mat,v,l,h,c):
        x=abs(c[:,0]+5.)
        def band(base,top):
            y=v[:,:,1]
            return ((abs(y-base)<.00008)|(abs(y-top)<.00008)).all(1)
        keep=(x>21.84)&(x<24.39)&(c[:,2]>=-90)&(c[:,2]<=28.)
        return keep & (band(.579,.849)|band(.811,.961)) & ((c[:,2]<-44.42)|(c[:,2]>-40.60))
    name='SH-AXIS old stepped green blocks'
    s.edit({53},retired,name)
    assert sum(r['removed']for r in s.strip if r['tag']==name)==48*len(centres),s.strip[-1]
    g.begin('SH-AXIS | detached hedge groups between lights')
    for i,(side,z) in enumerate(centres):
        x=-5+side*23.114
        g.flat(x,z+.108,2.485,1.934,.586,'#596842')
        for u in (-.813,0.,.813):
            for v in (-.622,.0,.622):
                a=i*.661+u*5.3+v*7.4
                s.place('Privet',x+u+.061*cos(a),.583,z+v+.089+.043*sin(a),
                        a,.912+.117*sin(a))
