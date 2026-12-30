"""Evidence-led Shahe refinements registered to V5's metre coordinates.

The 01/02 dorm entrances face each other across the shared court. 03/04
are served by a different, offset path. See evidence/refine-sh.json for
source dates, calibration, retained geometry and photographic limits.
"""
import shapely as sh
from shapely.geometry import LineString, Point, Polygon, box
import numpy as np

CAMPUS_MAP = 'https://www.buaa.edu.cn/images/sh20261013.jpg'
PHOTO_01 = 'https://m.thepaper.cn/newsDetail_forward_7564307'
PHOTO_04 = 'https://zwb.buaa.edu.cn/info/1509/5142.htm'
FOOD = 'https://global.buaa.edu.cn/__local/3/AC/4B/92F9D99881224EB99D3029CC236_9947A252_2EFC54.pdf'

GLASS = ('#405966', '#4e6970', '#47616d', '#526f79')
LIGHT = '#cbd1d2'
STEEL = '#697577'
MASONRY = '#979b99'
RED = '#985d50'
FLOORS = tuple(3.046 + 3.421*j for j in range(6))
# Original south portal (x,z), new inner wall (x,z), wall span, new bearing.
DORMS = ((369.,10.,358.,-21.5,21.,'west'), (285.,11.,293.,-20.,24.,'east'))


class _Face:
    """u is to the viewer's right, d projects outwards."""

    def __init__(self,g,x,z,direction):
        self.g, self.x, self.z, self.direction = g, x, z, direction
        self.nx, self.nz = {'east':(1,0), 'west':(-1,0), 'north':(0,-1), 'south':(0,1)}[direction]

    def p(self,u,y,d):
        return (self.x+self.nz*u+self.nx*d, y, self.z-self.nx*u+self.nz*d)

    def block(self,u,y,d,w,h,t,col):
        self.g.box(*self.p(u,y,d), *((t,h,w) if self.nx else (w,h,t)),col)

    def pane(self,u,y,d,w,h,col):
        a,b = u-w*.5,u+w*.5
        c,e = y-h*.5,y+h*.5
        self.g.quad(self.p(a,c,d),self.p(b,c,d),self.p(b,e,d),self.p(a,e,d),col)

    def beam(self,a,b,w,t,col):
        self.g.beam(self.p(*a),self.p(*b),w,t,col)


def _clear_dorms(mat,verts,lo,hi,mid):
    # Restrict the cut to the appliqués on the two wall faces. The base
    # prisms, façade footings and roof coping must remain continuous.
    remove = np.zeros(len(lo),dtype=bool)
    for sx,sz,x,z,span,direction in DORMS:
        old = ((lo[:,0]>sx-6.47)&(hi[:,0]<sx+6.47)&
               (lo[:,2]>sz-.20)&(hi[:,2]<sz+7.63)&
               (lo[:,1]>-.05)&(hi[:,1]<8.22)&
               ((hi[:,2]>sz+.276)|(hi[:,2]<sz-.006)))
        front = ((lo[:,2]>z-span/2-.032)&(hi[:,2]<z+span/2+.032)&
                 (lo[:,1]>.015)&(hi[:,1]<22.73))
        if direction == 'west':
            front &= (lo[:,0]>x-1.29)&(hi[:,0]<x+.055)
        else:
            front &= (lo[:,0]>x-.055)&(hi[:,0]<x+1.29)
        remove |= old|front
    return remove


def _window(f,u,y,d,w,h,pieces=3,index=0,frame=LIGHT,edge=.09):
    f.pane(u,y,d,w+2*edge,h+2*edge,frame)
    f.pane(u,y,d+.017,w,h,GLASS[index%4])
    f.pane(u,y+h*.23,d+.041,w,.062,frame)
    for j in range(1,pieces):
        f.pane(u+w*(j/pieces-.5),y,d+.044,.061,h,frame)


def _shelf(f,u,y,d,full=True):
    f.block(u,y+.054,d+.588,2.029,.147,1.182,'#dddeda')
    for a in (-.473,.473):
        f.block(u+a,y+.45,d+.666,.879,.681,.457,'#d5d7d2')
        f.pane(u+a,y+.454,d+.905,.556,.499,'#707f7e')
        if full:
            for k in range(3):
                f.pane(u+a,y+.356+k*.103,d+.918,.546,.021,'#acb3ab')
    if full:
        f.beam((u-.015,y+1.956,d+.269),(u+.38,y+1.11,d+.45),.046,.046,'#d2d1c8')
        f.beam((u+.38,y+1.11,d+.45),(u+.344,y+.719,d+.67),.046,.046,'#d2d1c8')


def _restore_south(g,number,sx,sz):
    # Fill just the ground and first floor openings skipped in V4. The
    # spacing, widths and air-conditioner shelves continue the four rows above.
    start,end = (333.,410.) if number==1 else (243.,317.)
    pitch = (end-start-.982)/10
    f = _Face(g,0,sz,'south')
    for j in range(10):
        mid = end-.491-(j+.5)*pitch
        if abs(mid-sx) < 7.51:
            for y in FLOORS[:2]:
                for i,k in enumerate((1,-1)):
                    _window(f,mid+k*.192*pitch,y,.175,pitch*.348,2.178,3,i)
        post = end-.491-j*pitch
        if abs(post-sx) < 7.343:
            for y in FLOORS[:2]:
                _shelf(f,post,y-1.458,0)


def _steps(f,w,d,base,top,n,run):
    # Individual stone treads and narrow shadow lines. d is the upper edge.
    dh = (top-base)/n
    for i in range(n):
        h = top-dh*i
        f.block(0,(h+base)/2-.018,d+(i+.5)*run,w,h-base+.036,run,'#b3b2a9')
        f.block(0,h-.026,d+(i+1)*run+.006,w+.012,.043,.021,'#898c86')
    for sign in (-1,1):
        u = sign*(w/2-.084)
        for i in range(7):
            a = i/6
            f.block(u,top+.481-(top-base-dh)*a,d+run*(.5+(n-1)*a),.05,1.022,.05,STEEL)
        for y in (.52,1.012):
            f.beam((u,top+y,d+.15*run),(u,base+dh+y,d+(n-.15)*run),.061,.062,STEEL)


def _glazing(f,width,y,top,d,n,door_count):
    # The central glazed leaves are recessed between fixed lights.
    f.block(0,(top+y)/2,d-.087,width+.12,top-y+.05,.164,'#283a41')
    pitch = width/n
    transom = y+min(2.681,(top-y)*.738)
    for k in range(n):
        u = -width/2+(k+.5)*pitch
        f.pane(u,(transom+y)/2,d+.014,pitch-.052,transom-y-.039,('#2d4148','#324954')[k%2])
        f.pane(u,(transom+top)/2,d+.014,pitch-.05,top-transom-.065,GLASS[(k+1)%4])
        if (n-door_count)//2 <= k < (n+door_count)//2:
            sig = 1 if (k-(n-door_count)//2)%2==0 else -1
            f.block(u,y+.117,d+.053,pitch-.051,.172,.082,STEEL)
            f.block(u,y+1.245,d+.05,pitch-.05,.094,.081,STEEL)
            handle = u+sig*(pitch*.5-.143)
            f.block(handle,y+1.191,d+.186,.041,.644,.048,'#c2cbc7')
            for v in (.912,1.47):
                f.block(handle,y+v,d+.129,.04,.045,.117,'#9aa8a9')
    for k in range(n+1):
        f.block(-width/2+k*pitch,(top+y)/2,d+.043,.069,top-y+.031,.115,'#808986')
    for h in (y+.041,transom,top-.047):
        f.block(0,h,d+.061,width+.073,.112,.113,'#8f9998')


def _atrium(s,number,data):
    g = s.static
    sx,sz,x,z,span,direction = data
    g.begin('sh-residence-'+str(number))
    _restore_south(g,number,sx,sz)
    f = _Face(g,x,z,direction)
    # Photogrammetric ratios on the 640 px wide 2020 image: the pale
    # centre is 101/225 of the visible front. Four continuous bands rise above.
    center = 10.32 if number==1 else 10.48
    side = (span-center)*.5
    depth = 1.934 if number==1 else 1.755
    for sign in (-1,1):
        u = sign*(center+side)*.5
        f.block(u,11.106,.076,side-.016,20.624,.146,RED)
        f.block(u,.846,.108,side-.012,1.421,.243,'#777e7d')
        f.block(u,21.958,.071,side-.01,1.537,.191,'#a5aaa5')
        f.block(u,22.68,.105,side+.023,.192,.29,'#ccd0c9')
        f.block(u,11.411,.177,1.18,22.55,.118,'#858d8e')
        for y in FLOORS:
            for k in (-1,1):
                _window(f,u+k*(side*.297),y,.197,side*.309,2.048,2,int(k>0),edge=.074)
            _shelf(f,u,y-1.458,.073)
        f.pane(u,.717,.246,side*.665,.51,'#455459')
        f.block(u,.774,.26,.065,.601,.102,LIGHT)
    # A narrow projection is also present on the aerial and the official plan.
    f.block(0,15.344,depth/2-.016,center,15.56,depth+.053,'#a9b1af')
    f.block(0,23.16,depth*.48,center+.193,.163,depth+.364,'#d0d3cc')
    for j,y in enumerate(FLOORS[2:]):
        _window(f,0,y,depth+.059,center*.768,1.558,9,j+1,edge=.071)
        f.block(0,y-.898,depth+.072,center*.804,.098,.213,'#c3c7c1')
    f.block(0,7.536,depth+.312,center+.11,.343,.923,'#687274')
    f.block(0,7.782,depth+.374,center+.074,.143,.799,'#afb5af')
    f.block(0,7.008,depth+.304,center+.062,.754,.701,'#485459')
    for sign in (-1,1):
        u = sign*(center/2-.486)
        f.block(u,4.52,depth*.54,.978,4.66,depth+.073,'#ac8865')
        f.block(u,1.313,depth*.54,1.012,2.451,depth+.078,'#858680')
        f.block(u,4.412,depth+.071,.99,.068,.077,'#c6b9a4')
    # Window-band parapet, dark undercroft, stair and landing share a datum.
    _glazing(f,center-1.985,2.48,6.68,.463,8,4)
    landing = depth+1.114
    f.block(0,1.287,landing*.5,center+.357,2.378,landing,'#a4a296')
    f.block(0,2.489,landing*.5,center+.427,.093,landing+.028,'#c7c5bb')
    _steps(f,center+.452,landing,.153,2.543,14,.35)
    for sign in (-1,1):
        u = sign*(center*.5+.135)
        for h in (3.062,3.553):
            f.block(u,h,(depth+landing)*.5,.063,.058,landing-depth+.147,STEEL)
        f.block(u,3.031,depth+.052,.058,1.031,.058,STEEL)
    f.block(0,7.868,depth+.646,5.168,.041,.086,'#748181')
    g.label('学生'+str(number)+'公寓',f.p(0,8.385,depth+.693),5.01,'#224b7a',direction)
    # Paired planters, outside the steps, frame the approach in the photograph.
    for sign in (-1,1):
        u = sign*(center*.5+1.461)
        f.block(u,.283,3.31,2.053,.36,5.65,'#868984')
        f.block(u,.454,3.31,1.905,.097,5.435,'#695947')
        f.block(u,.693,3.31,1.826,.402,5.317,'#516835')
        f.block(u,.91,3.31,1.736,.084,5.261,'#6e8148')

    # Blue and white identification plaques on the two gables along the
    # entrance road in the university's east dormitory panorama.
    wing = _Face(g,335. if number==1 else 318.,-45.83 if number==1 else -43.23,direction)
    wing.block(0,4.345,.102,1.276,.694,.145,'#d4d8d3')
    wing.pane(0,4.584,.189,1.28,.169,'#244c85')
    g.label(str(number),wing.p(-.361,4.259,.212),.203,'#29364d',direction)
    g.label('学生公寓',wing.p(.193,4.263,.213),.603,'#29364d',direction)


def _old_court(mat,verts,lo,hi,mid):
    remove = np.zeros(len(lo),dtype=bool)
    for x,z,n in ((296.,-141.,1),(360.,-139.,-1)):
        # The two old pavement boxes overlap one another at their centre.
        # Select both and their grey cross-joints only, not the nearby seats.
        a,b = sorted((x+n*7.11,x+n*32.85))
        walk = ((lo[:,0]>a)&(hi[:,0]<b)&(lo[:,2]>z-4.62)&(hi[:,2]<z+4.62)&
                (lo[:,1]>.12)&(hi[:,1]<.397)&
                ((abs(lo[:,1]-.125)<.002)|(abs(lo[:,1]-.354)<.002)|
                 (abs(lo[:,1]-.355)<.002)|(abs(lo[:,1]-.39)<.002)))
        remove |= walk
    # The 04 photograph has a broad intermediate landing and lower flight.
    # The two tiny end faces of the upper landing rails are included here.
    stairs = ((lo[:,0]>352.45)&(hi[:,0]<357.689)&(lo[:,2]>-144.41)&
              (hi[:,2]<-133.59)&(hi[:,1]<3.70)&(lo[:,1]>.05))
    oldrails = ((lo[:,0]>357.39)&(hi[:,0]<359.75)&(lo[:,1]>2.56)&
                (hi[:,1]<3.65)&(abs(abs(mid[:,2]+139)-5.319)<.056)&
                ((lo[:,1]<2.59)|(hi[:,1]>3.609)))
    return remove|stairs|oldrails


def _north_court(s):
    g=s.static
    g.begin('sh-04-split-stair')
    f=_Face(g,360.,-139.,'west')
    _steps(f,10.46,2.46,.685,2.498,15,.303)
    f.block(0,.318,4.72,10.432,.709,4.595,'#a19c93')
    f.block(0,.354,7.823,11.18,.693,1.629,'#a19c93')
    f.block(0,.72,7.824,11.216,.079,1.632,'#c1bdae')
    _steps(f,11.182,8.645,.218,.759,4,.364)
    for sign in (-1,1):
        for y in (3.009,3.494):
            f.block(sign*5.147,y,1.514,.058,.058,2.179,STEEL)
        f.block(sign*5.147,3.014,.56,.057,1.034,.058,STEEL)
        f.beam((sign*5.146,1.817,7.02),(sign*5.509,1.768,8.72),.057,.063,STEEL)
        for y in (2.596,3.558):
            f.block(sign*6.078,y,2.394,1.876,.063,.071,LIGHT)
        for j in range(7):
            f.block(sign*(5.277+.258*j),3.069,2.392,.047,.983,.055,LIGHT)
    g.begin('sh-03-04-walk')
    # The two door axes differ by two metres. Transition across the open
    # middle of the court and retain the trees, lamps and rails on both sides.
    apron=Polygon([(303.08,-145.59),(324.9,-145.59),(330.2,-143.59),(350.91,-143.59),
                   (350.91,-134.41),(330.2,-134.41),(324.9,-136.41),(303.08,-136.41)])
    from shahe_lanes import COURT
    g.poly(apron.difference(COURT),.218,'#c3beaf',.245)
    for x in (305.16,308.33,311.5,314.67,317.84,321.01,324.18,331.1,334.27,340.91,344.08,347.25):
        z=-141 if x<325 else -139
        g.flat(x,z,.103,9.154,.229,'#9d9e94')
    s.protect(apron,'sh-residence-fronts',.14)
    # The four rings and diverging paths follow the salmon court plan.
    # The planted centres are retained, with widths estimated from the map.
    g.begin('sh-03-04-garden')
    for x in (272.48,382.48):
        for z in (-165.03,-115.74):
            p=Point(x,z)
            ring=p.buffer(6.86,quad_segs=11).difference(p.buffer(4.215,quad_segs=11))
            paths=[ring]
            for i in (-1,1):
                for k in (-1,1):
                    corner=(x+12.78*i,z+14.203*k)
                    start=(x+3.86*i,z+4.21*k)
                    paths.append(LineString([start,(x+9.364*i,z+8.44*k),corner]).buffer(.685,quad_segs=3))
            frame=box(x-13.07,z-14.61,x+13.07,z+14.61)
            paths.append(frame.difference(frame.buffer(-1.014)))
            walk=sh.union_all(paths)
            g.poly(walk,.112,'#c2beae',.178)
            g.arc(x,z,4.131,.123,.144,'#a5a59a',n=36)
            g.disk(x,z,3.99,.023,'#859556',n=24)
            s.protect(walk,'sh-east-dorm-ring',.13)


def _east_paths(s):
    g=s.static
    g.begin('sh-east-lanes')
    # Dark strokes on the university plan fix the axes. The actual paving
    # colours and longitudinal borders come from the east residence panorama.
    lines=[
        ([(326.07,25.56),(326.07,-61.28)],7.18),
        ([(337.68,-61.34),(337.68,-216.91)],5.44),
        ([(221.,-61.49),(421.25,-61.49)],5.12),
        ([(296.12,-173.71),(359.81,-173.71)],3.83),
        ([(296.13,-105.42),(359.73,-105.42)],3.83),
        ([(421.22,-216.83),(421.22,25.39)],6.422),
        ([(248.82,18.62),(303.,18.1),(407.2,15.36)],2.821),
        ([(248.82,18.62),(248.82,11.17)],2.6)]
    from shahe_lanes import lane
    paths=lane(s,[LineString(line).buffer(w/2,cap_style='flat') for line,w in lines])
    # Two entrances and their connecting approach form a single, paved court.
    # Keep the short western access arm and two inset corners shown on the plan.
    plaza=Polygon([(293.01,-25.24),(306.83,-25.24),(309.26,-27.57),(309.26,-32.921),
                   (322.1,-32.921),(324.3,-35.019),(328.81,-35.019),(332.31,-33.841),
                   (347.211,-33.841),(347.211,-29.345),(357.994,-29.345),(357.994,-12.45),
                   (347.211,-12.45),(347.211,-8.93),(355.68,-8.93),(355.68,-5.071),
                   (307.151,-5.071),(307.151,-12.99),(293.01,-12.99)])
    edges=paths.buffer(1.05,quad_segs=4).difference(paths).difference(plaza)
    edges=edges.difference(box(328.,-225.,347.,-218.761)).difference(box(319.,26.26,333.,29.8))
    g.poly(edges,.143,'#c2c0b3',.207)
    g.poly(plaza.difference(paths),.153,'#b8b6a8',.219)
    for x in (321.76,330.38):
        for a,b in ((-57.76,-34.88),(-4.74,22.24)):
            g.flat(x,(a+b)/2,.316,b-a,.151,'#af9462')
    for x in (321.66,330.48):
        g.flat(x,-20.99,.148,27.35,.164,'#8c887c')
    # A planted strip and the curved paving at the 03 approach are visible on
    # both the winter aerial and the university plan. They stop at the stairs.
    for k in (-1,1):
        line=LineString([(303.2,-141+8.08*k),(303.9,-141+13.19*k),
                         (305.82,-141+18.944*k),(307.88,-141+22.99*k)])
        g.poly(line.buffer(1.06,quad_segs=4),.129,'#bab9a8',.197)
        hedge=LineString([(x-1.364,z) for x,z in line.coords])
        g.poly(hedge.buffer(.304,quad_segs=3,cap_style='flat'),.688,'#667c41',.73)
    s.protect(paths,'sh-east-lane',.11)
    s.protect(box(294.,-26.43,357.954,-15.02),'sh-01-02-entry',.05)

    # Curved single-arm lamp and ochre edge paving visible at the north gables.
    # Positions beyond the photographed corner follow the curb, not a lamp survey.
    for x,z,sign in ((331.67,-41.74,-1),(320.58,3.69,1)):
        g.post(x,z,-.052,5.882,.082,'#9ba29f')
        g.post(x,z,.014,.626,.121,'#757e78')
        curve=((0,5.86),(.062,6.24),(.256,6.55),(.572,6.82),(1.019,7.02),(1.543,7.079))
        for (a,b),(u,v) in zip(curve,curve[1:]):
            g.pipe((x+sign*a,b,z),(x+sign*u,v,z),.059,'#a5aba8',6)
        g.orb(x+sign*1.783,7.079,z,.442,.125,.182,'#818b89',8,4)
        g.orb(x+sign*1.783,7.022,z,.392,.109,.14,'#e3e6d9',8,4)


def _old_food(mat,verts,lo,hi,mid):
    # Two generic west light bays in the final 17 m of the elevation, plus
    # the three generic broad lights on the south return. Keep the link beam.
    west = ((lo[:,0]>441.84)&(hi[:,0]<443.17)&(lo[:,2]>-84.55)&
            (hi[:,2]<-67.789)&(hi[:,1]<15.06))
    west_bands = ((lo[:,0]>442.52)&(hi[:,0]<443.195)&
                  (abs(lo[:,2]+85)<.001)&(abs(hi[:,2]+68)<.001))
    south = ((lo[:,0]>443.58)&(hi[:,0]<448.985)&(lo[:,2]>-67.913)&
             (hi[:,2]<-67.623)&(hi[:,1]<14.65))
    return west|west_bands|south


def _canteen(s):
    # The clinic bridge anchors the photo to the south-west corner.
    # The grey end wall is much broader than a structural mullion.
    g=s.static
    g.begin('sh-canteen-south-return')
    f=_Face(g,443.,-85.,'west')
    f.block(14.33,7.494,.112,5.391,14.917,.265,'#969d9e')
    f.block(14.33,.478,.188,5.431,.781,.298,'#565c60')
    f.block(14.33,14.823,.197,5.445,.37,.235,'#c3c4bd')
    # The adjacent plain pier and shadowed downstand frame three separate
    # louvred screens. Each is fastened in front of the window return.
    f.block(.439,7.311,.171,.699,14.486,.375,'#d2d3cb')
    f.block(11.603,7.566,.214,.22,14.68,.465,'#c9cbc4')
    for i,y in enumerate((2.562,7.558,12.469)):
        _window(f,4.112,y,.132,6.403,2.809,5,i,'#646e72',.096)
        _window(f,10.694,y,.134,1.483,2.838,1,1,'#6d7574',.09)
        for u,w in ((4.115,6.396),(10.694,1.474)):
            f.pane(u,y-.168,.187,w,.068,'#667377')
            f.block(u,y-1.638,.151,w+.197,.428,.343,'#929797')
        f.block(8.656,y,.378,2.194,4.524,.686,'#957d4b')
        for j in range(26):
            f.block(8.656,y-2.098+.167*j,.801,2.112,.076,.201,'#c9a85c')
        for sign in (-1,1):
            f.block(8.656+sign*1.104,y,.493,.088,4.652,.883,'#d6ba74')
        f.block(8.656,y+2.279,.507,2.291,.117,.881,'#d9ca9d')
    f.block(6.018,14.914,.159,11.304,.229,.41,'#c7c9c1')
    r=_Face(g,443.,-68.,'south')
    r.block(2.351,7.51,.098,4.703,14.897,.219,'#c1c3bd')
    r.block(2.351,.476,.111,4.704,.753,.271,'#666967')
    _window(r,2.18,12.437,.251,1.136,2.105,2,0,'#727b7b')
    for h in (4.551,5.089,9.573,10.062,13.979,14.55):
        f.pane(14.327,h,.267,5.362,.088,'#d8d9d3')
        r.pane(2.35,h,.228,4.709,.089,'#e1e1d9')
    # A low hedge stops short of the open passage beneath the two bridges.
    g.box(442.022,.173,-70.861,1.293,.441,5.127,'#898a7e')
    g.box(442.015,.613,-70.861,1.179,.562,5.047,'#526535')
    g.box(442.017,.893,-70.861,1.127,.061,4.972,'#74874b')

    g.begin('sh-canteen-forecourt')
    forecourt=box(425.72,-185.34,442.94,-68.007).difference(sh.union_all([
        box(434.915,-166.041,443.,-150.953),box(434.918,-104.044,443.,-84.945)]))
    g.poly(forecourt,.118,'#bcb7aa',.192)
    for z in (-143.44,-111.06):
        for sign in (-1,1):
            g.flat(431.872,z+sign*6.869,12.299,.352,.131,'#a29982')
        for j in range(7):
            g.flat(426.691+1.771*j,z,.029,13.365,.127,'#a6a297')
    for z in (-143.44,-111.06):
        s.protect(box(429.61,z-3.734,439.21,z+3.734),'sh-east-food-entry')



def _old_lab_street(mat,verts,lo,hi,mid):
    # V4 left an entire 243 m sandstone rectangle and short centre stripes
    # through the 02/03/04/05/06 footprints instead of west of the buildings.
    if mat==1:
        return ((lo[:,0]>-155.65)&(hi[:,0]<-141.)&(lo[:,2]>64.5)&
                (hi[:,2]<307.8)&(hi[:,1]<.081))
    if mat==3:
        return ((lo[:,0]>-149.05)&(hi[:,0]<-147.55)&(lo[:,2]>64.5)&
                (hi[:,2]<307.8)&(lo[:,1]>.101)&(hi[:,1]<.124))
    # Eight unsupported V4 bench backs and seats occupy the actual drive.
    return ((lo[:,0]>-179.7)&(hi[:,0]<-177.26)&(lo[:,2]>73.)&
            (hi[:,2]<266)&(lo[:,1]>.4)&(hi[:,1]<1.2))


def _lab_lanes(s):
    # The surveyed east-west link passes BELOW the existing overhead walkway.
    # Stop on the western edge of the main plaza without covering its border.
    s.edit({1,3,15},_old_lab_street,'sh-lab-retired-drive')
    g=s.static
    g.begin('sh-lab-ways')
    runs=[
        ([-177.84,60.31],[-177.84,303.63],5.84),
        ([-79.58,56.83],[-79.58,214.40],5.73),
        ([-108.84,214.40],[-108.84,229.83],4.67),
        ([-139.06,202.09],[-139.06,214.40],7.431)]
    bays=sh.union_all([box(-94.762,160.371,-81.18,174.71),
                       box(-176.09,185.64,-174.05,203.58)])
    # The bridge piers occupy z=211.62..212.20 and z=219.62..220.20.
    # Use a local offset through the opening, within the control-point error.
    cross=LineString([(-177.84,214.4),(-162.2,214.4),(-158.7,214.586),
                      (-155.3,215.178),(-152.3,215.45),(-145.6,215.45),
                      (-142.3,215.244),(-138.4,214.642),(-133.75,214.4),(-43.99,214.4)])
    parts=[LineString([a,b]).buffer(w/2,cap_style='flat') for a,b,w in runs]
    spine=sh.union_all(parts+[cross.buffer(2.65,quad_segs=3,cap_style='flat')])
    road=spine.union(bays).buffer(1.481,quad_segs=3).buffer(-1.481,quad_segs=3)
    g.poly(road,.115,'#898d8c',.187)
    # Parallel and transverse parking bands can be separated on the aerial.
    # Pitches are visual estimates, not a surveyed stall inventory.
    parking=[]
    for z,Z in ((97.31,156.17),(232.18,244.61),(249.86,280.25)):
        parking.append(box(-174.924,z,-168.881,Z))
        n=round((Z-z)/2.714)
        for j in range(n+1):
            v=z+.107+(Z-z-.214)*j/n
            g.flat(-171.87,v,5.067,.067,.132,'#d9d8c9')
    for z,Z in ((94.84,114.73),(121.43,152.91)):
        parking.append(box(-85.217,z,-82.442,Z))
        n=round((Z-z)/6.621)
        for j in range(n+1):
            g.flat(-83.844,z+.112+(Z-z-.224)*j/n,2.317,.068,.132,'#d5d4c9')
    park=sh.union_all(parking).difference(road)
    g.poly(park,.118,'#969995',.188)
    # The western path intersects the two existing west garden branches.
    pavement=road.buffer(.963,quad_segs=3).difference(road).difference(park)
    # Avoid overlaying the J4 west steps and the deep wall returns.
    pavement=pavement.difference(box(-178.362,194.37,-172.,202.319))
    for x in (-150.65,-147.35):
        pavement=pavement.difference(box(x-.318,211.578,x+.318,212.234))
    g.poly(pavement,.147,'#b9b7ad',.216)
    s.protect(road,'sh-lab-access',.25)
    s.protect(park,'sh-lab-parking')


def build(s):
    """Refine V5 without rebuilding any unrelated campus mesh."""
    if s.key!='shahe':
        return []
    s.edit({53,54},_clear_dorms,'sh-01-02-portal-correction')
    s.edit({53},_old_court,'sh-03-04-approach')
    s.edit({53,54},_old_food,'sh-food-corner')
    for n,info in enumerate(DORMS,1):
        _atrium(s,n,info)
    _north_court(s)
    _east_paths(s)
    _canteen(s)
    _lab_lanes(s)
    return [
        dict(id='JK209',title='三、四号实验楼间的横路',code='refine-lab-crossing',
             target=[-149.,4.92,214.39],eye=[-170.769,3.988,214.18],fov=48,
             description='三、四号实验楼之间的路穿过连廊下方，向东接广场，向西通往花园旁的南北路。停车带按航片示意。',url=CAMPUS_MAP),
        dict(id='SS201',title='学生1公寓西门',code='refine-dorm1',
             target=[356.51,10.608,-21.49],eye=[325.47,2.602,-21.98],fov=48,
             description='入口位于两排宿舍之间，宽阶通向内凹玻璃门，上方浅灰墙有四道横窗。门厅形状参照校方旧照，墙面色彩参照改造资料。',url=PHOTO_01),
        dict(id='SS202',title='学生2公寓东门',code='refine-dorm2',
             target=[294.39,10.56,-20.],eye=[325.38,2.612,-19.31],fov=48,
             description='二公寓的院门朝东，和一公寓隔着步行路相对。位置依据校图与航片，门扇和横窗按一公寓近似。',url=CAMPUS_MAP),
        dict(id='SS203',title='三公寓北院环路',code='refine-dorm-gardens',
             target=[271.75,1.083,-164.95],eye=[266.32,50.51,-151.16],fov=48,
             description='三、四公寓各有南北两座内院。校图画出了环路与通向四角的支路，路宽和地面材质为估计。',url=CAMPUS_MAP),
        dict(id='SS204',title='学生4公寓台阶',code='refine-dorm4',
             target=[357.89,3.56,-139.],eye=[338.77,3.58,-139.58],fov=48,
             description='门前有一段长梯，下方接宽平台和较短的一段台阶。台阶层次、两侧栏杆按校方照片表现，踏步数和尺寸为估计。',url=PHOTO_04),
        dict(id='ST201',title='食堂南端与连桥',code='refine-dining',
             target=[442.679,7.15,-75.49],eye=[420.98,2.963,-57.552],fov=48,
             description='从门诊部一侧望向食堂，三层金色百叶旁是灰色实墙，转角处可见高窗和架空连桥。门前铺地按照片近似。',url=FOOD+'#page=5'),
    ]
