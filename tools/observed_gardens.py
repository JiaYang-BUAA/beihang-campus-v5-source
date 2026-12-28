"""Hangzhou Impression Garden and the northern landing of the south gallery.

The eastern garden is registered in metres, +x east and +z south. Aerial
shorelines are reconciled with BUAA's five views at panorama 23. Details and
the boundary between measurement and interpretation are in observed-gardens.json.
"""
from math import cos, hypot, pi, sin

import numpy as np
import shapely as sh
from shapely.geometry import LineString, Point, Polygon, box as rect

from sitekit import parts, smooth


PAN = 'https://www.720yun.com/vr/b9ejzgwnvv6?s=15110397'
RING = (140.1,8.24)
TREE = (232.54,1.72)
STEP = (231.19,24.69)
# Endpoints are on dry paths at either end of the visible railing.
BRIDGES = (((171.66,2.01),(170.48,10.92),2.35),
           ((186.41,24.19),(191.89,34.19),2.53),
           ((210.52,21.17),(215.51,26.55),2.36))
# Ground levels match the original garden boundary. No new cut below grade.
WATER = .31
PATH = .483
STEEL = '#566365'


def _line(coords):
    return LineString(smooth(coords,2)).simplify(.046)


def _trail(coords, width):
    return _line(coords).buffer(width/2,quad_segs=5)


def _form(points):
    # Two cyclic corner-cutting passes. Avoid a hard seam at the first point.
    a = np.array(points, dtype=float)
    for _ in range(2):
        b = np.roll(a,-1,axis=0)
        a = np.stack((.79*a+.21*b,.21*a+.79*b),axis=1).reshape(-1,2)
    return Polygon(a).simplify(.048)


def _sector(x,z,r,a,b,n=42):
    return Polygon([(x,z)]+[(x+r*cos(t),z+r*sin(t)) for t in np.linspace(a,b,n+1)])


def _remove(s):
    # Only the old local lawn with two holes, its paving/banks/water, and
    # the 16 isolated V2 shrub bases. Excludes the surrounding canal (13)
    # and the independently built wetland water (73).
    def east(mat,v,lo,hi,mid):
        level = {17:.395,18:.39,20:.445,24:.31,25:.412}[mat]
        return ((lo[:,0]>104.04)&(hi[:,0]<278.01)&
                (lo[:,2]>-40.56)&(hi[:,2]<42.01)&
                (abs(lo[:,1]-level)<.001)&(abs(hi[:,1]-level)<.001))
    s.edit({17,18,20,24,25},east,'hz-impression-original-islands')
    # V4 circular stone disc, wood disc and the old single diagonal path.
    def walks(mat,v,lo,hi,mid):
        return ((lo[:,0]>124.48)&(hi[:,0]<259.5)&(lo[:,2]>-14.4)&
                (hi[:,2]<7.71)&(lo[:,1]>.244)&(hi[:,1]<.62))
    s.edit({70},walks,'hz-impression-original-spine')


def _plan():
    # The west water passes under the short north-south bridge instead of
    # stopping at it. Separate arms meet under the two diagonal bridges.
    west = _form([(124,-1),(127,-10),(132,-14),(142,-15),(149,-9),
                  (152,-17),(158,-20),(168,-19),(172,-15),(168,-11),
                  (160,-7),(163,-1),(169,2.65),(176,3.53),(194,-.5),
                  (202,3.1),(206,8),(207,13),(211.25,18.2),(216.54,22.28),
                  (220.72,27),(204,30.81),(187.6,30.11),(179.85,22.45),
                  (184.15,16.08),(177,11.79),(169.87,9.02),(164.3,9.21),
                  (156.05,6.91),(147,8.55),(143.9,8.13),(138.9,4.05),
                  (132.05,5.03),(126.2,4.66)])
    south = _form([(120.34,25.77),(137.61,25.78),(145.33,24.06),
                   (155.82,24.91),(164.43,22.62),(178,23.4),
                   (185,26.15),(193.43,25.8),(202.47,28.84),
                   (209.55,30.62),(205.8,32.82),(183.04,32.97),
                   (164.38,31.33),(149.31,32.46),(131,32.73),(123.4,30.21)])
    east = _form([(212.4,21.85),(215.36,18.23),(216.42,15.37),
                  (224.68,9.67),(235.62,7.43),(240.3,6.22),
                  (237.75,-2.49),(239.36,-8.4),(245.7,-10.65),
                  (253.13,-9.12),(251.24,-1.71),(251.56,10.14),
                  (256.69,20.56),(252.17,25.64),(243.4,27.59),
                  (224.36,28.47),(217.77,26.33)])
    plaza = _form([(192.9,-.27),(202.42,-5.98),(208.43,-6.12),
                   (224.51,-10.29),(233.1,-9.14),(238.5,-1.29),
                   (237.51,7.76),(228.85,12.75),(218.6,16.42),
                   (212.27,23.73),(205.74,20.01),(204.29,11.37)])
    # At the water's edge a continuous set of curves shares a common centre.
    # The lower step sits in the pond and lands against the upper pavement.
    a,b = pi+.224,1.5*pi+.087
    wedge = _sector(*STEP,18.8,a,b)
    inset = _sector(*STEP,14.82,a,b)
    ts = np.linspace(a,b,43)
    outer = Polygon([(STEP[0]+r*cos(t),STEP[1]+r*sin(t))
                     for r,angles in ((18.8,ts),(14.82,ts[::-1])) for t in angles])
    circle = Point(*RING).buffer(5.17,quad_segs=24)
    tree = Point(*TREE).buffer(4.81,quad_segs=24)
    cove = Point(203.24,10.32).buffer(4.26,quad_segs=20)
    plaza = sh.union_all([plaza,cove,tree]).difference(wedge)
    pond = sh.union_all([west,south,east,inset]).difference(plaza).difference(outer)
    pond = pond.difference(circle).buffer(.39).buffer(-.39).simplify(.058)
    # Match widths to the existing side paths and join the approaches to
    # their actual endpoints. None of these routes crosses the wet surface.
    edge = _line([(104.7,-11.68),(116.1,-9.46),(125.94,-15.1),(145.65,-22.94),
                  (160.87,-24.58),(174.12,-23.54),(195.14,-20.72),
                  (215.11,-16.62),(232.24,-16.24),(251.28,-17.67),
                  (266.84,-22.74),(268.54,-39.83)])
    turn = _line([(236.63,-16.73),(231.02,-7.73),(232.71,1.03)])
    eastside = _line([(261.2,-19.56),(255.83,-7.51),(254.89,6.41),
                      (258.44,19.26),(264.96,30.56),(268.47,39.38)])
    roads = [
        ([(107.93,-9.72),(118.4,-8.63),(124.3,-5.6),(122.3,3.05),
          (123.32,12.71),(125.1,20.27),(119.67,25.4),(114.83,34.77)],4.43),
        ([(122.58,9.21),(132.77,7.71),RING,(150.24,13.08),
          (163.62,10.54),BRIDGES[0][1]],2.82),
        ([(126.,-9.),(123.42,-5.33),(122.84,7.43),(129.1,20.14),
          (145.8,23.19),(155.24,22.69),(165.39,19.99),
          (178.36,20.21),BRIDGES[1][0]],3.17),
        ([(165.1,20.01),(165.8,15.72),(166.5,11.86),BRIDGES[0][1]],2.61),
        ([BRIDGES[0][0],(168.24,-1.45),(171.83,-8.04),(180.63,-14.37),
          (180.65,-23.02)],2.84),
        ([(179.46,-14.6),(185.24,-10.76),(198.33,-3.55),(205.68,-1.94)],2.79),
        ([BRIDGES[0][0],(176.62,1.39),(192.31,-1.94),(199.48,-.94)],2.72),
        ([BRIDGES[1][1],(199.19,34.38),(210.21,32.65),
          BRIDGES[2][1],(225.7,31.04),(242.65,30.68),(255.17,27.1),
          (264.42,31.1)],3.12),
        ([BRIDGES[2][0],(209.77,16.33),(211.51,6.11)],3.32),
        ([(200.68,33.35),(204.26,35.98),(204.25,38.76)],5.3),
        ([(257.82,-13.12),(261.22,-19.24)],2.12),
    ]
    path = sh.union_all([_trail(coords,w) for coords,w in roads]+[
        edge.buffer(2.35),eastside.buffer(1.58),turn.buffer(1.6),plaza])
    pond = pond.difference(path.buffer(.3,quad_segs=3))
    openings = []
    for start,end,w in BRIDGES:
        l = LineString([start,end])
        t = l.length
        channel = LineString([l.interpolate(1.28),l.interpolate(t-1.28)]).buffer(w/2+.72,cap_style=2)
        pond = pond.union(channel)
        for pt in (start,end):
            tip = Point(*pt).buffer(w/2+.26,quad_segs=8)
            pond = pond.difference(tip)
            path = path.union(tip)
        openings.append(l.buffer(w/2+.065,cap_style=2))
    asphalt = edge.buffer(1.044,quad_segs=5)
    pond = pond.difference(asphalt.buffer(1.79)).difference(circle).difference(outer)
    path = path.difference(pond.buffer(.06)).difference(outer).difference(circle).difference(tree)
    clear = sh.union_all(openings)
    path = path.difference(clear).buffer(0).simplify(.036)
    pond = pond.buffer(0).simplify(.039).difference(circle).difference(outer)
    path = path.difference(sh.union_all([circle,tree,outer]))
    # Geographic clipping yields repeated points below float32 precision.
    pond = sh.remove_repeated_points(pond,.002).simplify(.001)
    path = sh.remove_repeated_points(path,.002).simplify(.001)
    return pond,path,circle,tree,outer,edge,clear


def _arch(g,start,end,w):
    # Five horizontal stainless rails below a wider top handrail. Abutments
    # stay outside the water and the shadow gap remains open below the deck.
    x,z = start
    length = hypot(end[0]-x,end[1]-z)
    ux,uz = (end[0]-x)/length,(end[1]-z)/length
    def p(u,v,y):
        return (x+u*ux-v*uz, y, z+u*uz+v*ux)
    def height(t):
        return PATH+.011+.106*sin(pi*t/length)
    count = round(length/.54)
    for j in range(count):
        a,b = j*length/count,(j+1)*length/count
        g.beam(p(a,0,height(a)-.088),p(b,0,height(b)-.088),w,.177,
               '#d6d5c9' if j%3 else '#cccfc7')
        g.beam(p(a,0,height(a)+.005),p(a,w/2-.13,height(a)+.005),.022,.012,'#879392')
        g.beam(p(a,0,height(a)+.005),p(a,.13-w/2,height(a)+.005),.022,.012,'#879392')
    for u in (.68,length-.68):
        g.beam(p(u,-w/2,.324),p(u,w/2,.324),.621,.327,'#a2a59c')
    for side in (-1,1):
        v = side*(w/2-.089)
        for j in range(6):
            a,b = j*length/6,(j+1)*length/6
            g.beam(p(a,v,height(a)+.039),p(b,v,height(b)+.039),.189,.08,'#aaaeb0')
            g.beam(p(a,side*w/2,height(a)-.146),p(b,side*w/2,height(b)-.146),
                   .069,.146,'#667477')
        pts = np.linspace(.12,length-.12,round(length/1.48)+1)
        for u in pts:
            g.beam(p(u,v,height(u)+.047),p(u,v,height(u)+1.157),.066,.061,STEEL)
            g.beam(p(u-.082,v,height(u)+.09),p(u+.082,v,height(u)+.09),
                   .138,.068,'#798383')
        for a,b in zip(pts,pts[1:]):
            for h in (.211,.384,.557,.73,.903,1.139):
                g.beam(p(a,v,height(a)+h),p(b,v,height(b)+h),
                       .079 if h>1 else .031,.064 if h>1 else .029,
                       STEEL if h>1 else '#6b797b')


def _rings(g, centre, radius, y, colour, w=.12):
    x,z = centre
    g.arc(x,z,radius-w/2,y,w,colour,n=96)


def _west_round(g,circle):
    # Alternating pale checks face the smaller western pool. The outside
    # bank has a low red-brown edge, with no fence across the approach.
    x,z = RING
    g.poly(circle,PATH+.006,'#d3cec1',.204)
    inner = circle.buffer(-.264)
    checks = []
    for i in range(-7,7):
        for j in range(-7,7):
            if (i+j)%2:
                checks.append(rect(x+i*.753,z+j*.753,x+(i+1)*.753,z+(j+1)*.753))
    g.poly(sh.union_all(checks).intersection(inner),PATH+.016,'#b7b5ab')
    _rings(g,RING,5.154,PATH+.015,'#ac9b84',.23)
    for a,b in zip(np.linspace(-2.89,-.136,40),np.linspace(-2.89,-.136,40)[1:]):
        def p(t):
            return (x+5.136*cos(t),.459,z+5.136*sin(t))
        g.beam(p(a),p(b),.147,.314,'#825a45')
    g.arc(x,z,5.128,.624,.201,'#a68063',-2.89,-.136,39)


def _east_round(g):
    # A wooden ring around a single tree, beside the shallow water steps.
    x,z = TREE
    g.disk(x,z,4.808,PATH+.003,'#775242',96)
    g.disk(x,z,2.088,PATH+.029,'#7d9148',48)
    for j in range(68):
        a = j*pi/34
        b = a+pi/34-.0033
        def p(r,t):
            return (x+r*cos(t),PATH+.028,z+r*sin(t))
        g.quad(p(2.12,a),p(2.12,b),p(4.766,b),p(4.766,a),
               ['#ac7455','#a47258','#b27c61','#a36b53'][j%4])
    _rings(g,TREE,2.183,PATH+.044,'#c6ac8e',.119)
    _rings(g,TREE,4.806,PATH+.043,'#8a5a43',.099)
    for j in range(3):
        a = j*2*pi/3+.3
        g.pipe((x+1.56*cos(a),.502,z+1.56*sin(a)),
               (x+.13*cos(a),2.849,z+.13*sin(a)),.059,'#866749',6)
    for i in range(12):
        a = i*pi/6
        g.orb(x+1.68*cos(a),.677,z+1.68*sin(a),.457,.26,.48,
              '#748c3e' if i%3 else '#9da94b',6,3)


def _water_steps(g):
    # Three shallow concentric courses, with a lower edge over the water
    # and a broad top rim tapering back into the slightly lower paving.
    x,z = STEP
    a,b = pi+.224,1.5*pi+.087
    angles = np.linspace(a,b,43)
    courses = ((14.82,.296),(14.82,.376),(15.83,.376),(15.83,.465),
               (16.9,.465),(16.9,.554),(17.94,.554),(18.80,PATH+.001))
    palette = ('#a8a79b','#cbc8bd','#989c95','#d5d1c6',
               '#9da19d','#dfdbd0','#d3cfc4')
    section = [np.c_[x+r*np.cos(angles),np.full(len(angles),y),z+r*np.sin(angles)]
               for r,y in courses]
    faces = (np.arange(42)[:,None]+[0,1,44,0,44,43]).reshape(-1,3)
    for r,t,col in zip(section[:-1],section[1:],palette):
        g.raw(np.vstack((r,t)),faces,col)
    for j in (0,-1):
        for k in (1,3,5,6):
            A,B = section[k][j],section[k+1][j]
            g.quad((A[0],.295,A[2]),A,B,(B[0],.295,B[2]),'#b0aea2')
    for r,y in (courses[1],courses[3],courses[5]):
        g.arc(x,z,r+.051,y+.007,.063,'#aaa899',a,b,42)
        for t in angles[2:-1:2]:
            g.stroke(x+(r+.12)*cos(t),z+(r+.12)*sin(t),
                     x+(r+1)*cos(t),z+(r+1)*sin(t),y+.009,.019,'#bcb9b0')


def _terrain(s,plan):
    g = s.static
    pond,path,circle,tree,outer,edge,clear = plan
    g.begin('hz-garden-impression-banks')
    # Keep the global datum and existing two V5 side connections. A separate
    # wet area actually passes underneath all three raised bridge decks.
    shore = rect(106.,-39.,269.89,42.)
    region = shore.difference(pond)
    g.poly(region,.395,'lawn:#8ca65b',.46)
    g.poly(pond,WATER,'gardenwater:#456e68')
    g.poly(pond.buffer(.44,quad_segs=3).difference(pond).intersection(region),
           .407,'#708143')
    g.poly(path.buffer(.107,quad_segs=3).difference(path).difference(pond),
           PATH-.023,'#939b92',.53)
    g.poly(path,PATH,'tile:#cecdc3',.55)
    g.poly(edge.buffer(1.042,quad_segs=3).intersection(path),PATH+.014,'#6a6b6b')
    g.poly(edge.buffer(1.134,quad_segs=3).difference(edge.buffer(1.046,quad_segs=3))
           .intersection(path),PATH+.021,'#d5b65d')
    # The short stone approaches meet the existing east gate bridge decks
    # at x=270.857, y=.670. No changes to the crossings or perimeter rails.
    for low,high in ((-41.72,-37.91),(37.91,41.72)):
        x,X = 266.14,270.86
        g.quad((x,.515,low),(x,.515,high),(X,.67,high),(X,.67,low),'#c6c7bf')
        for v in (low,high):
            g.quad((x,.102,v),(x,.515,v),(X,.67,v),(X,.102,v),'#9b9e99')
        g.quad((x,.102,low),(x,.515,low),(x,.515,high),(x,.102,high),'#9b9e99')
        s.protect(rect(x,low,X,high),'East landing',.125)
    g.begin('hz-garden-impression-bridges')
    for row in BRIDGES:
        _arch(g,*row)
    g.begin('hz-garden-impression-water-steps')
    _water_steps(g)
    _east_round(g)
    _west_round(g,circle)
    fixed = sh.union_all([path,circle,outer,clear,pond])
    s.protect(fixed,'Impression garden and footbridges',.185)
    s.walks.append(dict(zone='HZ-IMPRESSION',paths=3,
                        area=round(path.area+clear.area,2),
                        length=round(sum(LineString(q[:2]).length for q in BRIDGES),2)))


def _rail(g,x,a,b,y,Y,count):
    for i in range(count+1):
        t = i/count
        z = a+t*(b-a)
        bottom = y+t*(Y-y)
        g.box(x,bottom+.521,z,.069,1.174,.068,'#505e62')
    for d in (.169,.475,1.062):
        g.beam((x,y+d,a),(x,Y+d,b),.054,.058,'#48575a')


def _north_stair(s):
    # South gallery's pre-existing striped deck starts at z=47, y=4.395.
    # Its south end already has stairs. Here the panorama shows the second,
    # north flight, with an uninterrupted landing at the entrance to D6/D7.
    g = s.static
    g.begin('hz-garden-south-link-north-stair')
    x = 204.
    bottom,top = .496,4.395
    riser = (top-bottom)/24
    run = (47.-37.12-2*.98)/24
    cursor = 37.12
    for j in range(3):
        begin = cursor
        for i in range(8):
            y = bottom+riser*(8*j+i+1)
            end = cursor+run
            g.quad((198.08,y,cursor),(198.08,y,end),(209.92,y,end),(209.92,y,cursor),
                   '#c8c8c1' if i%2 else '#c1c4c1')
            g.quad((198.08,y-riser,cursor),(198.08,y,cursor),
                   (209.92,y,cursor),(209.92,y-riser,cursor),'#8f9696')
            g.flat(x,cursor+.056,11.55,.056,y+.009,'#899292')
            for u in (198.08,209.92):
                g.quad((u,.356,cursor),(u,y,cursor),(u,y,end),(u,.356,end),'#adb3b0')
            cursor = end
        for side in (-1,1):
            u = x+side*5.8
            lo = bottom+riser*8*j
            _rail(g,u,begin+.046,cursor-.046,lo+.119,y,3)
            g.beam((u,lo+.127,begin),(u,y+.064,cursor),.194,.163,'#d3d5d1')
        if j<2:
            g.box(x,(y+.335)/2,cursor+.49,11.84,y-.335,.98,'#c5c8c5')
            for side in (-1,1):
                u = x+side*5.8
                for d in (.169,.475,1.062):
                    g.beam((u,y+d,cursor-.046),(u,y+d+.119,cursor+1.026),.054,.058,'#48575a')
                g.box(u,y+.057,cursor+.49,.194,.117,.978,'#d3d5d1')
            cursor += .98
    assert abs(cursor-47.)<.001
    # Low concrete cheeks terminate at the original deck and cover the
    # otherwise visible void below the final riser. Keep the undercroft open.
    g.box(x,2.337,46.955,11.83,4.093,.084,'#9da6a6')
    for side in (-1,1):
        u = x+side*5.8
        _rail(g,u,47.018,52.857,4.395,4.395,5)
        for v in np.arange(47.152,52.81,.207):
            g.box(u,4.936,v,.032,.931,.032,'#647177')
        for d in (.169,.475,1.062):
            g.beam((u,top+d,46.954),(u,top+d,47.018),.061,.066,'#48575a')
    # Two yellow-edged pads, level pedestrian connection and landing.
    g.begin('hz-garden-halls-approach')
    g.tile((118.36,35.61,265.01,45.47),.457,'#c7c8bd')
    g.tile((119.41,36.912,263.93,39.766),.471,'#797773')
    for u,v in ((119.41,128.61),(156.12,196.31),(211.69,224.5),(248.35,263.93)):
        for z in (36.966,39.714):
            g.flat((u+v)/2,z,v-u,.085,.484,'#d9b348')
    for u,v in ((128.61,156.12),(224.5,248.35)):
        mid,w = (u+v)/2,v-u
        g.tile((u,36.87,v,43.885),.485,'#686a6a')
        g.border(mid,40.39,w-.206,6.749,.498,.127,'#e1b847')
        for j in (-1,1):
            g.stroke(mid+j*.32,40.4,mid+j*(w*.5-.33),43.689,.507,.106,'#dcb44c')
    g.tile((197.84,34.78,210.16,37.127),bottom,'#d7d6cc')
    for u in np.arange(198.22,210.,.978):
        g.flat(u,35.944,.026,2.29,bottom+.008,'#a9b0ae')
    for u,v in ((122.67,194.86),(213.4,261.71)):
        for x in np.arange(u+.89,v-.55,.96):
            g.orb(x,.796,44.63,.638,.374,.481,
                  '#698341' if int(x)%3 else '#587235',6,3)
        for x in np.arange(u+9.125,v-1,16.36):
            g.post(x,41.189,.437,3.824,.052,'#bec4c1',7)
            g.box(x,3.845,41.189,1.271,.09,.156,'#c9cdca')
            g.box(x,3.798,41.189,1.089,.031,.137,'#f5f2d9')
    s.protect(rect(118.36,35.61,265.01,45.47),'D6/D7 paved north frontage',.26)
    s.protect(rect(197.88,34.71,210.12,47.32),'South gallery north entrance',.22)


def _r3(s):
    # From the garden the R3 elevation has three wide openings between
    # yellow bands. Its two ends are light metal. The earlier repetition
    # of tall vertical fins belongs to the *other* sides of the building.
    def old(mat,v,lo,hi,mid):
        fin = ((lo[:,2]>-33.852)&(hi[:,2]<-33.168)&
               (lo[:,1]>3.693)&(hi[:,1]<23.647))
        face = ((lo[:,2]>-33.98)&(hi[:,2]<-33.53)&
                (hi[:,2]-lo[:,2]<.001)&(lo[:,1]>3.138)&(hi[:,1]<24.322))
        return (lo[:,0]>130.98)&(hi[:,0]<260.02)&(fin|face)
    s.edit({70},old,'hz-garden-R3-south-only')
    g = s.static
    g.begin('hz-garden-R3-yellow-ribbons')
    def pane(a,b,y,Y,z,col):
        g.quad((a,y,z),(b,y,z),(b,Y,z),(a,Y,z),col)
    # At grade the dark stone course runs behind the folded end frames.
    g.box(195.5,2.762,-33.814,127.924,4.842,.539,'#626c6f')
    for y in np.arange(.713,5.1,.385):
        pane(131.57,259.43,y,y+.024,-33.53,'#424e50')
    for x in np.arange(132.1,259.,1.346):
        pane(x,x+.023,.461,5.14,-33.521,'#515c5e')
    for i in range(50):
        a = 133.4+2.484*i
        pane(a+.032,a+2.456,1.722,3.957,-33.492,
             ('#546973','#70858b','#5b737c','#647d84')[i%4])
        pane(a+1.205,a+1.259,1.722,3.957,-33.473,'#99a5a5')
    for y in (1.685,3.104,3.927):
        g.box(195.5,y,-33.462,124.39,.086,.108,'#9aa6a6')
    g.box(195.5,5.371,-33.699,129.118,.481,.824,'#d3d8d6')
    g.box(195.5,5.083,-33.731,129.,.094,.643,'#9ca7a8')
    for a,b in ((131.,140.66),(157.62,159.71),(250.37,260.)):
        g.box((a+b)/2,14.163,-33.653,b-a,17.148,.743,'#d5d7d4')
        for x in np.linspace(a,b,max(2,round((b-a)/1.327)+1))[1:-1]:
            pane(x-.016,x+.016,5.623,22.71,-33.264,'#9ca6a8')
        for y in np.arange(6.53,22.7,1.255):
            pane(a+.015,b-.015,y,y+.023,-33.254,'#b8bfbf')
    # Warm rainscreen returns, inset glass and the thin horizontal
    # transom in the top third of the panes, seen from opposite angles.
    for a,b,n in ((140.66,157.62,7),(159.71,250.37,38)):
        mid,w = (a+b)/2,b-a
        for j in range(4):
            y = 5.604+4.976*j
            g.box(mid,y+1.072,-33.687,w,2.144,.589,'#d4ae50')
            g.box(mid,y+.026,-33.371,w,.069,.084,'#b08b45')
            for x in np.linspace(a,b,n+1)[1:-1]:
                pane(x-.011,x+.011,y+.081,y+2.107,-33.378,'#ba9448')
            if j==3:
                break
            Y = y+2.144
            for k in range(n):
                x = a+w*k/n
                X = a+w*(k+1)/n
                pane(x,X,Y,Y+2.832,-33.872,
                     ('#405660','#546773','#425967','#4b6370','#546b77')[(j*3+k)%5])
                if (k+2*j)%6==0:
                    pane(x+.088,X-.069,Y+.076,Y+1.696,-33.833,'#95acb3')
                if k:
                    pane(x-.034,x+.034,Y,Y+2.832,-33.812,'#a0abac')
                pane((x+X)/2-.021,(x+X)/2+.021,Y,Y+1.794,-33.825,'#849298')
            for dy in (.062,1.82,2.765):
                g.box(mid,Y+dy,-33.728,w,.086,.318,'#849398')
    # Distinct bent metal edge, aligned to the existing flat main roof.
    g.box(195.5,22.823,-33.659,129.15,.319,.87,'#ced2cf')
    g.quad((130.96,22.982,-33.211),(260.04,22.982,-33.211),
           (260.04,24.288,-34.079),(130.96,24.288,-34.079),'#dce0df')
    for x in np.linspace(131.15,259.85,58):
        g.beam((x,23.,-33.191),(x,24.31,-34.056),.048,.05,'#99a4a5')
    # A short paved walk terminates at the low stone return, separate
    # from the public entrance on the opposite side of the complex.
    g.begin('hz-garden-R3-stone-edge')
    g.tile((132.26,-33.53,258.37,-31.538),.477,'#858785')
    g.tile((164.33,-31.69,199.856,-29.58),.542,'#9c9a91')
    for a,b in ((164.29,179.651),(181.933,199.948)):
        g.box((a+b)/2,.933,-29.612,b-a,1.123,.654,'#5f6967')
        g.box((a+b)/2,1.518,-29.61,b-a+.084,.093,.777,'#8f958f')
        for y in (.61,.899,1.185):
            pane(a,b,y,y+.021,-29.272,'#424e4e')
        for x in np.arange(a+.793,b-.11,.837):
            pane(x,x+.019,.43,1.469,-29.263,'#475352')
    g.tile((179.651,-30.604,181.933,-21.625),.51,'#c3bfac')
    for z in np.arange(-29.33,-23.77,.494):
        g.flat(180.79,z,2.248,.026,.519,'#9f9e90')
    s.protect(rect(131.57,-33.54,259.5,-31.4),'R3 lower stone reveal')
    s.protect(rect(164.18,-32.,200.,-29.15),'R3 masonry terrace')


def _lilies(g):
    # Small cut-sided leaf patches are instanced along the wet side only.
    for j in range(14):
        a = j*2.394
        x,z = .188*j**.5*cos(a),.188*j**.5*sin(a)
        r,h = .164+.049*cos(j*4.298),.007*j
        t = np.linspace(.13,2*pi-.23,9)+a
        v = np.vstack([[x,h,z],
            np.c_[x+r*np.cos(t),h+.026*np.sin(2*t),z+.86*r*np.sin(t)]])
        g.raw(v,[(0,k+2,k+1)for k in range(8)],
              ('#6c8543','#9baf5a','#8e9f4f','#718f35')[j%4])


def _pink(g):
    for j in range(11):
        t = j*2.39
        x,z = .119*j**.5*cos(t),.119*j**.5*sin(t)
        c = ('#a85079','#b25577','#bc5d85','#974969')[j%4]
        g.orb(x,.19+.031*sin(j*3.),z,.166,.124,.174,c,5,3)


def _leaves(s,pond):
    s.kit('Impression water lilies',_lilies)
    rng = np.random.default_rng(2705)
    # Concentrations follow the garden panorama. No leaves under the steps.
    patch = pond.buffer(-.96,quad_segs=3)
    for a,b,_ in BRIDGES:
        patch = patch.difference(LineString([a,b]).buffer(2.21))
    sh.prepare(patch)
    for x,z,r,n in ((133,-3,3,8),(147,3.39,4.72,11),(159,-12,4.6,15),
                    (163,4,2.9,5),(176,6.3,3.1,6),(190,9.81,5,11),
                    (195,19.23,3.63,8),(149,28.43,5.9,10),(169,26.56,6,10),
                    (181.83,28.42,4.8,8),(229,19.134,3.77,10),
                    (237,22.92,3.56,8),(246,16,4.273,13),(246,1.2,4.273,11)):
        for k in range(n):
            angle = rng.uniform(0,2*pi)
            radius = r*rng.random()**.58
            u,v = x+radius*cos(angle),z+radius*sin(angle)
            if sh.contains_xy(patch,u,v):
                s.place('Impression water lilies',u,.347+.003*(k%3),v,angle,
                        rng.uniform(.64,1.06))


def _plants(s,plan):
    # Keep the same tree and shrub inventory. The 18 tall trees are
    # instanced trunk/crown pairs. Another 16 crowns have separate V2
    # branch meshes. Only those 16 local branch sets are replaced below.
    pond,path,circle,tree,outer,edge,clear = plan
    g = s.static
    g.begin('hz-garden-bank-planting')
    def forks(mat,v,lo,hi,mid):
        return ((lo[:,0]>124.32)&(hi[:,0]<262.26)&(lo[:,2]>-33.1)&
                (hi[:,2]<38.11)&(lo[:,1]>.245)&(hi[:,1]<5.91))
    s.edit({26},forks,'hz-impression-old-branch-sets')
    # Collect the original identities before moving either member.
    stems = [(3,j) for j,(x,y,z) in enumerate(s.inst[3])
             if 121<x<263 and -31<z<32]
    crowns,bushes = [],[]
    for i in (4,5,6):
        for j,(x,y,z) in enumerate(s.inst[i]):
            if not (122<x<269 and -34<z<40):
                continue
            if abs(y-.78)<.001:
                bushes.append((i,j))
            elif 4.33<y<5.415:
                crowns.append((i,j))
    assert (len(stems),len(crowns),len(bushes)) == (18,16,195)
    tall = [(126,-24),(141,-28.7),(158,-29.4),(173,-27.1),(194,-25.8),
            (212,-23.9),(231.45,-25.51),(249.9,-24.1),(261.79,-7.),(262,14),
            (252.04,33.8),(228.37,33.36),(188.34,-13.85),(159.16,17.75),
            (130.18,14.99),(118.01,2.17),(118.52,-25.),(130.3,34.12)]
    small = [TREE,(176.66,15.81),(144.16,16.67),(147.88,-11.07),
             (205.84,-11.58),(222.05,-12.28),(177.18,-4.3),(166.51,-.78),
             (190.84,-7.06),(159.31,8.92),(237.08,-8.4),(168.,-17.21),
             (258.62,25.84),(244.21,33.81),(154.31,34.19),(178.49,34.38)]
    invalid = sh.union_all([q for q,_ in s.masks]+[tree])
    verge = rect(117.15,-30.39,265.,34.61).difference(invalid.buffer(.766,quad_segs=3))
    sh.prepare(verge)
    # Move a point to its nearest free verge, not across a pond. Keep the
    # handrails and clear camera axes out of all stem locations.
    delta = np.arange(-8.,8.1,.5)
    grid = np.stack(np.meshgrid(delta,delta),axis=-1).reshape(-1,2)
    grid = grid[np.argsort(np.linalg.norm(grid,axis=1),kind='stable')]
    used = [TREE]
    def fit(pt,d):
        points = grid+pt
        points = points[sh.contains_xy(verge,*points.T)]
        separation = np.min(np.sum((points[:,None,:]-np.asarray(used))**2,axis=2),axis=1)
        good = points[separation>d*d]
        if not len(good):
            raise ValueError(('No bank tree position',pt))
        pos = tuple(good[0].tolist())
        used.append(pos)
        return pos
    for (i,j),candidate in zip(stems,tall,strict=True):
        old = s.inst[i][j,[0,2]]
        k = np.flatnonzero(np.linalg.norm(s.inst[4][:,[0,2]]-old,axis=1)<.006)
        assert len(k)==1
        value = fit(candidate,6.31)
        s.inst[i][j,[0,2]] = value
        s.inst[4][k[0],[0,2]] = value
        if hasattr(s,'treeXY'):
            s.treeXY[j] = value
    for (i,j),candidate in zip(crowns,small,strict=True):
        x,z = candidate if candidate==TREE else fit(candidate,3.67)
        s.inst[i][j,[0,2]] = [x,z]
        height = float(s.inst[i][j,1])
        g.post(x,z,.271,height-.291,.119,'#645742',7)
        for k in range(3):
            a = (k*2/3+.15)*pi
            g.pipe((x,1.87,z),(x+.977*cos(a),height-.412,z+.977*sin(a)),
                   .07,'#766448',6)
            if candidate!=TREE:
                g.pipe((x+.921*cos(a),.365,z+.921*sin(a)),
                       (x+.08*cos(a),2.092,z+.08*sin(a)),.036,'#947856',5)
    # Re-use the V2 shoreline shrubs on the new banks, avoiding all decks
    # and paving. Distribute the same instances in arc length order.
    centres = []
    for seg in parts(pond.buffer(1.221,quad_segs=4)):
        if seg.area<2:
            continue
        line = seg.exterior
        for u in np.arange(.461,line.length,.937):
            centres.append(line.interpolate(u).coords[0])
    candidates = np.asarray(centres)
    candidates = candidates[sh.contains_xy(verge,*candidates.T)]
    dist = np.min(np.sum((candidates[:,None,:]-np.asarray(used))**2,axis=2),axis=1)
    candidates = candidates[dist>1.11]
    assert len(candidates)>=len(bushes),len(candidates)
    selected = np.linspace(0,len(candidates)-1,len(bushes)).round().astype(int)
    for (i,j),pos in zip(bushes,candidates[selected],strict=True):
        s.inst[i][j,[0,2]] = pos
    # Correct the 8 procedural reed clusters from the previous garden pass.
    # Their originals marked the bank of the old diagonal water surface.
    old = next(q['edgeReedsXZ'] for q in s.srcMeta['landscape'] if q['id']=='HZ-IMPRESSION')
    if 'Tuft' in s.places:
        for j,row in enumerate(s.places['Tuft']):
            x,y,z,a,scale = row
            if abs(y-.327)>.001 or not any(hypot(x-u,z-v)<.72 for u,v in old):
                continue
            k = min(range(len(old)),key=lambda t:hypot(x-old[t][0],z-old[t][1]))
            u,v = candidates[selected[7+k*24]]
            s.places['Tuft'][j] = (u-.483*cos(a),.368,v-.483*sin(a),a,scale)
    s.kit('Impression flowering shrubs',_pink)
    for x,z,w,d,a in [(145.34,17.32,5.48,1.86,.264),(176.18,-4.94,4.41,1.316,-.363),
                       (206.58,-11.31,5.865,1.754,-.242),(222.66,33.06,4.18,1.39,.136)]:
        coords = [(x+w*cos(t)*cos(a)-d*sin(t)*sin(a),
                   z+w*cos(t)*sin(a)+d*sin(t)*cos(a)) for t in np.arange(32)*pi/16]
        bed = Polygon(coords).intersection(verge)
        g.poly(bed,.472,'#809537',.097)
        for k,(u,v) in enumerate(coords[:18]):
            if sh.contains_xy(verge,u,v):
                s.place('Impression flowering shrubs',u,.456,v,k*.709,.866+.153*cos(k))
    s.notes.append(dict(section='Impression garden planting',pairedTall=18,bracedTrees=16,
                        relocatedShrubs=195,reason='树木与原岸线脱离，按印象园全景在新水岸和步道之间调整。'))


def build(s):
    if s.key!='hangzhou':
        return []
    plan = _plan()
    _remove(s)
    _terrain(s,plan)
    _north_stair(s)
    _r3(s)
    _leaves(s,plan[0])
    _plants(s,plan)
    return _views()


def _views():
    def shot(key,name,title,description,eye,target,field):
        return dict(id=key,code='refine-obs-garden-'+name,title=title,
                    description=description,eye=eye,target=target,
                    fov=field,aspect=1.26,url=PAN,
                    sourceTitle='北航招生网 · 杭州国际校园全景（印象园）')
    return [
        shot('HZ-IMPRESSION','overview','从印象园望向中央屋盖',
             '蓝色宿舍在左，科研三号楼的黄色窗带在右。沿着水边的小路向西，能看到大屋顶下的科教美育中心。',
             [225.22,28.5,7.62],[150.08,4.56,6.18],51),
        shot('HZ-IMPRESSION','bridge','印象园 · 水道上的小桥',
             '从园中小岛向北走，金属栏杆的小桥跨过水道。桥两侧是浮叶和岸边草丛。',
             [170.32,2.47,14.01],[171.31,1.16,5.31],56),
        shot('HZ-IMPRESSION','shore','印象园 · 弧形亲水台阶',
             '印象园东侧，浅色台阶沿水面转弯，圆形木铺地环绕树池。岸边几级台阶的高差按实景估计。',
             [207.46,9.39,18.09],[227.89,.66,8.94],47),
        shot('HZ-IMPRESSION','island','圆台和花径',
             '从园中望向西侧的小圆台，浅色铺地贴着岸线，背后能看到两条小路绕过草地再汇合。',
             [168.82,13.19,-2.82],[140.1,.68,8.24],45),
        shot('HZ-DS-LINK','stairs','6、7 号楼之间的北侧楼梯',
             '从印象园朝南看，宽台阶通向两座宿舍之间的条纹连廊。台阶级数和栏杆分段为估计值。',
             [202.69,6.19,23.89],[204,3.24,46.41],49),
        shot('R3','ribbons','科研三号楼 · 朝向印象园',
             '从园中望向北岸，三道长窗夹在黄色横带之间。楼下是深色石材基座，园路边能看到一段矮石墙。',
             [168.78,12.91,20.53],[184.44,11.74,-33.43],44),
    ]


def catalog(byid,add,ref,pose):
    # Only revise the three previously indexed records. Keep other links,
    # descriptions and camera codes, including the south stair at the canteen.
    ref('HZ.OBS.IMPRESSION','北航招生网 · 杭州国际校园印象园全景',PAN,
        '印象园向西回看中央组团，另一面可见木色树池、弧形台阶和通往 6、7 号楼的桥与楼梯。')
    garden = byid['HZ-IMPRESSION']
    garden.update(position='校区东西向景观轴东端，科研三号楼以南，6、7 号学生宿舍以北。',
                  facade='三座带金属栏杆的小桥连接弯曲的园路。西侧有圆形铺地，东侧的树坛和弧形台阶临水。',
                  limits='桥位和水岸按公开航片及全景拟合。水线、步道宽度、树位和台阶尺寸为估计。',
                  work='按印象园航片重画分汊水岸与步行环线，补金属栏杆小桥、亲水台阶和两处圆形铺地。',
                  review='校方全景可见东侧弧形亲水台阶、树池和临近宿舍的窄桥。',
                  geometryUpdated=True,latestChange='重画水岸及步行环线，补三座小桥和东岸台阶。',
                  bounds=[116.,-26.9,260.,35.4],view=[[189.,.72,5.1],[196.,106.3,28.24]],
                  siteLens=dict(fov=51,aspect=1.27))
    # The highlight follows the park interior, avoiding adjacent halls.
    border = [[116.,-10.],[148.,-26.9],[180.,-24.6],[225.,-17.],
              [260.,-19.],[259.7,26.4],[220.,34.47],[190.,35.4],[124.,33.],[116.,22.]]
    garden['foot'] = [dict(shell=border)]
    garden['area'] = round(Polygon(border).area,1)
    garden['near'] = [[q[0],[140.1,.72,8.24],*q[2:]] if q[0]=='圆台和水径' else q
                      for q in garden.get('near',[])]
    route = byid['HZ-DS-LINK']
    route.update(position='南区食堂与 1 号楼之间向北延伸，北端在 6、7 号楼之间，面向印象园。',
                 facade='两端都有宽台阶。南侧台阶中间设窄绿槽，北侧通向印象园，连廊上的灰白条纹贯穿各楼之间。',
                 geometryUpdated=True,latestChange='补北侧台阶、两侧栏杆和 6、7 号楼门前的铺地。')
    route['foot'].append(dict(shell=[[198.08,37.12],[209.92,37.12],[209.92,47.],[198.08,47.]]))
    route['bounds'] = [198.05,37.12,209.95,242.]
    route['area'] = round(route['area']+11.84*9.88,2)
    r3 = byid['R3']
    r3.update(geometryUpdated=True,latestChange='临印象园南面按全景改为黄色窗间板和深灰石材基座。')
    r3['facade'] = '南面临印象园，黄色横带之间开连续长窗，两端为浅灰包边。西侧入口有退台和宽台阶，内院上方有开敞格架。'
    for item,words in ((garden,['印象园小桥','印象园亲水台阶','印象园圆台']),
                       (route,['南区宿舍连廊','6、7 号楼北侧楼梯','南区二层步道']),
                       (r3,['科研三号楼南面'])):
        item['aliases'] = list(dict.fromkeys([*item.get('aliases',[]),*words]))
        item['sourceIds'] = list(dict.fromkeys(['HZ.OBS.IMPRESSION',*item['sourceIds']]))
