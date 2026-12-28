"""Hangzhou lab galleries, dormitory ends and faculty buildings.

Only the local wall/ground details registered in evidence/final-hz.json
are amended. Campus axes and old faces are in metres, +z towards the south.
"""
from math import sin
import numpy as np
from refine_hz import _steps
from second_hz import (_Face, _doors, _tilt, _rail, VR, PAVING, METAL, EDGE,
                       WHITE, BLUE, DARK, CLEAR)

NORTH_AIR = 'https://h3i.buaa.edu.cn/__local/7/BA/B1/437EC07A994F07327DE4D3AD66C_3F2205D8_4E8634.jpg'
SOUTH_AIR = 'https://h3i.buaa.edu.cn/__local/B/2B/E0/7CF18E140D1FC588CCCC032E7E7_D4659B76_825FCF.jpg'
REPORT = 'https://www.ctdsb.net/c1673_202305/1755759.html'


def _local_cuts(s):
    def select(mat,v,lo,hi,mid):
        def inside(x,y,z,X,Y,Z):
            return ((lo[:,0]>x)&(lo[:,1]>y)&(lo[:,2]>z)&
                    (hi[:,0]<X)&(hi[:,1]<Y)&(hi[:,2]<Z))
        # Replace D6's old lower-right number and its thin seam graphics.
        # Keep the original west wall and its vertical glazing as backing.
        r = inside(119.225,4.8,61.7,119.234,8.56,64.14)
        r |= inside(119.235,11.414,46.69,119.844,29.545,67.27)
        # Retain the D1 door frame; only its old short canopy is replaced.
        r |= inside(208.82,7.411,229.32,210.913,7.783,238.51)
        r |= inside(-110.535,3.30,-342.14,-110.527,4.192,-338.52)
        return r
    s.edit({70},select,'hz-dorm-ends-and-lab-sign')


def _clear_walks(s):
    # The trunk and crown are separate GPU instances. Their original paired
    # coordinates identify them without depending on a fixed crown index.
    moves = ((816,123.41,342.15),(817,123.19,351.01),(818,123.37,361.31),
             (819,123.52,367.93),(820,123.32,382.86),(821,123.18,390.17),
             (945,224.38,-350.88),(946,236.91,-349.72),(788,114.09,51.14))
    for i,x,z in moves:
        before = s.inst[3][i,[0,2]]
        if np.linalg.norm(before-[x,z])<.01:
            continue
        if np.linalg.norm(before-[x,z])>13.01:
            raise ValueError('Hangzhou tree row no longer matches the survey')
        near = [(m,k) for m in (4,5,6) for k in
                np.flatnonzero(np.linalg.norm(s.inst[m][:,[0,2]]-before,axis=1)<.02)]
        if len(near)!=1:
            raise ValueError('Ambiguous Hangzhou canopy pairing')
        m,k = near[0]
        s.inst[m][k,[0,2]] = [x,z]
        s.inst[3][i,[0,2]] = [x,z]
        if hasattr(s,'treeXY'):
            s.treeXY[i] = [x,z]


def _d6(g):
    g.begin('hz-final-D6')
    f = _Face(g,120,0,-2)
    z,Z = 46.697,67.261
    t,w = (z+Z)/2,Z-z
    # The low panelled base extends to grade. The transparent stair slot and
    # projecting platform are on its centre line. North is left in this view.
    f.box(t,5.449,.264,w-.045,10.691,.316,'#c2cbcc')
    for q in np.linspace(z+.095,Z-.095,17):
        if abs(q-t)>1.12:
            f.pane(q,5.481,.438,.024,10.478,'#98a5aa')
    for y in np.arange(.688,10.693,.608):
        f.pane(t,y,.453,w-.054,.022,'#a1acac')
    f.pane(t,5.245,.494,2.465,8.986,'#354e59')
    for q in (t-.82,t+.82):
        f.pane(q,5.76,.529,.063,7.91,'#566a75')
    for y in (4.79,7.753,9.024):
        f.pane(t,y,.548,2.375,.352 if y<8 else .083,'#90a2aa')
    for q in (t-1.23,t+1.23):
        f.box(q,5.88,.517,.094,7.744,.224,'#a0abad')
    f.text('6',z+3.04,9.168,.583,1.136,1.201,ink='#3c6576')
    _steps(g,119.543,t,1)
    f.pane(t,11.201,.445,w-.041,.988,'#43606d')
    for q in np.linspace(z+.127,Z-.127,14):
        f.pane(q,11.195,.468,.056,.963,'#253f4c')
    # Six deep horizontal white fascias surround a short centre window in
    # each bay. The wall behind is well back from the two side trims.
    f.box(t,20.658,.097,w-.034,17.616,.24,'#c8beb1')
    for q in (z+.552,Z-.552):
        f.box(q,20.624,.535,1.097,17.696,1.054,WHITE)
    f.box(t,11.879,.514,w,.414,1.118,EDGE)
    for i in range(6):
        y = 12.126+i*2.831
        f.pane(t,y+.715,.327,2.17,1.184,'#415560')
        f.pane(t,y+.668,.356,2.176,.083,METAL)
        f.pane(t,y+.73,.373,.051,1.16,'#252f35')
        f.box(t,y+1.974,.597,w-2.142,1.61,.934,'#e0e3df')
        f.box(t,y+1.164,.546,w-2.191,.059,.78,'#a1a7a5')
    f.box(t,29.368,.47,w-.104,.254,1.195,WHITE)
    g.box(117.566,.096,59.84,4.943,.124,6.818,PAVING)
    g.tile((100.84,60.686,115.0945,62.522),.158,PAVING)
    g.flat(117.592,59.792,4.884,.098,.174,'#989da0')
    for q in np.arange(47.8,66.85,1.19):
        if not 55.0<q<63.11:
            g.orb(118.833,.352,q,.629,.349,.77,'#6b8743',7,3)


def _d1(g):
    g.begin('hz-final-D1')
    f = _Face(g,210.857,0,-2)
    t = 233.9155
    # The two white cheeks are separated by a narrow, intermittently
    # bridged return. Below them a glass ribbon turns the corner.
    for h in (-1,1):
        f.box(t+h*.724,20.672,.57,.584,17.61,.316,WHITE)
    for v in np.arange(13.366,29.,2.831):
        f.box(t,v,.501,1.071,.708,.216,'#acb4b3')
    f.pane(t,10.971,.408,19.632,.849,'#435a64')
    for q in np.linspace(224.22,243.61,12):
        f.pane(q,10.998,.445,.049,.863,'#263d48')
    # Orange reveal with one vertical turned-down end next to the stairs.
    f.box(235.262,7.588,1.06,13.347,.212,2.347,'#ca642a')
    f.box(241.836,5.931,1.102,.229,3.284,2.13,'#c35e29')
    for q in np.linspace(228.987,241.131,8):
        f.box(q,7.702,1.012,.038,.052,2.184,'#9f4d26')
        f.box(q,7.434,1.243,.059,.113,1.777,'#a6532c')
    for q in (t-2.55,t-1.008,t+1.008,t+2.55):
        f.pane(q,5.561,.905,1.316,.128,BLUE)
        f.box(q,4.579,.931,1.306,.117,.047,METAL)
    for q in (t-1.464,t+1.464):
        f.box(q,5.84,.984,.056,1.242,.092,METAL)
    for q in np.arange(225.4,243.45,1.409):
        f.pane(q,9.032,.361,.022,2.884,'#859195')
    g.flat(209.191,t,1.021,5.892,4.438,'#616e74')


def _split_face(points,axis,limit,side):
    """Split a convex face along a vertical or horizontal datum."""
    keep,inside = [],[]
    a = points[-1]
    for b in points:
        da,db = (a[axis]-limit)*side,(b[axis]-limit)*side
        if da*db<0:
            p = a+(b-a)*(da/(da-db))
            keep.append(p)
            inside.append(p)
        if db<=0:
            inside.append(b)
        if db>=0:
            keep.append(b)
        a = b
    return keep,inside


def _portico(s):
    # The southwest corner of A3 is open below the white ring. Clip just
    # this low pocket out of the three legacy surfaces; keep the columns.
    g = s.static
    g.begin('hz-final-A3-portico')
    depth,edge,top = -371.316,210.348,2.706
    west = []
    def trim(mat,v,lo,hi,mid):
        select = ((lo[:,0]>201.35)&(hi[:,0]<253.86)&(lo[:,2]>-383.59)&(hi[:,2]<-366.04)&
                  (lo[:,1]>-.031)&(lo[:,0]<edge)&(hi[:,2]>depth)&(lo[:,1]<top))
        if mat!=2:
            select &= hi[:,1]<2.799
        else:
            # Re-tessellate both triangles of the single west skin at once.
            # Splitting just its lower triangle would leave a T-junction.
            skin = ((abs(lo[:,0]-202.28571)<.002)&(hi[:,0]-lo[:,0]<.001)&
                    (hi[:,1]-lo[:,1]>45.)&(hi[:,2]-lo[:,2]>16.)&
                    (lo[:,2]>-383.46)&(hi[:,2]<-366.19))
            west.extend(v[skin])
            select |= skin
        for i in np.flatnonzero(select):
            if mat==2 and skin[i]:
                continue
            points = list(v[i].astype('d'))
            retain = []
            for axis,cut,sign in ((0,edge,1),(2,depth,-1),(1,top,1)):
                out,points = _split_face(points,axis,cut,sign)
                if len(out)>=3:
                    retain.append(out)
                if len(points)<3:
                    break
            if len(points)<3:
                select[i] = False
                continue
            for poly in retain:
                color = {2:'#aeb8bc',70:'#8f9ba1',71:'#405761'}[mat]
                for k in range(1,len(poly)-1):
                    if np.linalg.norm(np.cross(poly[k]-poly[0],poly[k+1]-poly[0]))>1e-6:
                        g.raw([poly[0],poly[k],poly[k+1]],[(0,1,2)],color)
        return select
    s.edit({2,70,71},trim,'hz-A3-open-corner')
    if len(west)!=2:
        raise ValueError('Recheck base of west A3 wall')
    points = np.concatenate(west)
    x,y,z = points.min(0).astype(float)
    _,Y,Z = points.max(0).astype(float)
    g.quad((x,y,z),(x,y,depth),(x,Y,depth),(x,Y,z),'#aeb8bc')
    g.quad((x,top,depth),(x,top,Z),(x,Y,Z),(x,Y,depth),'#aeb8bc')
    g.tile((202.283,depth,edge,-366.294),top,'#969d9d')
    g.tile((201.472,depth,edge,-365.44),.149,'#b6b8b1')
    g.box(206.317,1.377,depth-.048,8.08,2.67,.111,'#364952')
    g.box(edge+.05,1.374,-368.773,.113,2.67,5.082,'#3b5159')
    _doors(_Face(g,0,depth,1),206.921,.155,.038,3.534,2.383,4)
    for q in (-370.84,-368.71,-366.61):
        g.box(210.276,1.407,q,.109,2.61,.068,'#819196')
    g.box(202.914,1.382,-370.196,.624,2.702,.703,'#717f83')
    g.box(209.688,1.396,-366.695,.603,2.717,.693,'#738185')
    g.flat(206.462,-363.871,8.995,3.342,.155,PAVING)


def _faculty(g):
    # A2's north and A3's south corners are visible on opposite sides of
    # the planted walk. Keep the white rounded slabs from the base model.
    g.begin('hz-final-A2-A3')
    for z,Z,side in ((-320.03,-302.893,-1),(-383.433,-366.296,1)):
        west = _Face(g,202.286,0,-2)
        front = _Face(g,0,Z if side>0 else z,side)
        pitch = (47.-2.85)/15
        for i in range(15):
            floor = 2.85+i*pitch
            for face,a,b in ((west,z,Z),(front,202.286,222.462)):
                for q in ((a+.61,a+.977),(a+6.042,a+7.956),(a+12.341,a+13.17),(b-.842,b-.198)):
                    left,right = q
                    face.pane((left+right)/2,floor+1.491,.197,right-left,2.668,'#71808a')
                for x,X in ((a+1.23,a+5.901),(a+8.126,a+12.234),(a+13.36,b-1.021)):
                    u = (x+X)/2
                    face.pane(u,floor+1.212,.215,X-x,.055,'#293f48')
                    face.pane(u,floor+1.771,.229,X-x,.043,'#2f4149')
                    for p in np.arange(x+.236,X-.05,.284):
                        face.pane(p,floor+1.428,.241,.027,.597,'#253f49')
            if i in (1,3,4,8,10,12,13):
                _tilt(west,z+2.48+(i%2)*7.13,floor+2.055,.254,.73,1.136,.298)
        for q in (z+1.61,Z-1.58):
            west.pane(q,1.34,.185,.096,2.46,'#657581')
    # Lower wall vents and turning fascia at A2, under the glazed band.
    f = _Face(g,0,-320.03,-1)
    for p in (206.5,208.04,210.55):
        f.box(p,1.683,.249,.965,1.067,.128,'#9aabab')
        f.pane(p,1.669,.326,.76,.851,'#496371')


def _faculty_north(s):
    # The north-bank photograph resolves two distinct sets of roof rooms.
    # The older model repeated the small outboard pair on all four towers.
    marks = (-252.337,-320.027,-383.433,-452.836)
    def trim(mat,v,lo,hi,mid):
        r = np.zeros(len(v),dtype=bool)
        for z in marks:
            r |= ((lo[:,0]>209.70)&(hi[:,0]<244.23)&(lo[:,2]>z+3.96)&
                  (hi[:,2]<z+9.16)&(lo[:,1]>46.98)&(hi[:,1]<50.22))
        return r
    s.edit({15},trim,'hz-apartment-roof-rooms')
    g = s.static
    g.begin('hz-final-A1-A4-north')
    for k,z in enumerate(marks):
        compact = k>=2
        f = _Face(g,0,z,-1)
        boxes = ((223.12,8.35),(233.36,5.35)) if compact else ((213.45,16.46),(242.55,16.46))
        for a,width in boxes:
            f.box(a,48.895,-4.065,width,3.693,6.551,'#e1e3df')
            f.box(a,50.792,-4.07,width+.166,.141,6.737,'#d7dddc')
            if compact:
                f.pane(a-.538,48.783,-.771,1.603,2.18,'#536873')
                f.pane(a+1.336,48.883,-.751,.634,1.752,'#687e89')
            else:
                sign = 1 if a<228 else -1
                f.pane(a-sign*2.47,48.995,-.765,6.072,1.446,'#526c79')
                for q in (3.064,4.568):
                    f.pane(a+sign*q,48.996,-.764,.858,1.45,'#465e69')
        for i in range(15):
            y = 2.85+(i+.5)*(47.-2.85)/15
            if compact:
                f.pane(227.79,y,.273,30.44,2.61,'#c7cdca')
                for u,width in ((212.47,5.747),(219.971,1.426),(226.335,4.958),
                                (232.318,1.417),(240.032,6.697)):
                    f.pane(u,y+.134,.307,width,1.747,'#3c5766')
                    f.pane(u,y+.893,.343,width,.115,'#88999e')
            else:
                for u in (213.633,242.367):
                    f.pane(u,y,.264,16.882,2.608,'#62747d')
                    f.pane(u,y+.071,.293,16.687,1.581,'#3f5b6d')
                    for q in (-5.83,-2.922,0,2.922,5.83):
                        f.pane(u+q,y+.086,.339,.073,1.576,'#77868c')
                f.pane(228.,y,.276,11.861,2.623,'#d7dad6')
                for q in (-2.429,2.422):
                    f.pane(228.+q,y,.32,1.259,1.743,'#334e5e')


def _teachers(g):
    g.begin('hz-final-A5')
    f = _Face(g,243.,0,-2)
    t = -343.50
    for q in np.linspace(-354.63,-332.37,14):
        f.pane(q,1.93,.412,.022,3.291,'#65747a')
    for q in np.linspace(-354.822,-332.17,9):
        f.box(q,6.111,.968,.073,4.028,.139,'#acb7b8')
    for h in (5.044,6.86):
        f.pane(t,h,1.001,22.704,.069,'#a5b0b5')
    for q in (t-3.08,t+3.08):
        f.box(q,1.888,.677,.143,3.467,.593,'#53656c')
    f.box(t,3.412,.682,6.155,.241,.729,'#49565c')
    f.box(t,3.443,1.063,5.911,.049,.081,EDGE)
    _doors(f,t,.227,.756,4.486,2.438,4)
    for q in (t-2.66,t+2.66):
        f.pane(q,1.428,.781,.711,.134,BLUE)
    for q in np.arange(233.6,241.76,1.26):
        g.flat(q,t,.028,7.389,.234,'#a8aca9')
    g.flat(241.491,t,1.158,4.711,.25,'#626e70')
    # The western run follows the existing path. Two short timber bench
    # caps seen in the A5 court stand on the already modelled stone seats.
    for sign in (-1,1):
        q=t+sign*4.34
        g.box(234.688,.746,q,1.914,.118,1.141,'#966f58')
        for dx in (-.62,-.22,.19,.61):
            g.flat(234.688+dx,q,.022,1.13,.816,'#72513f')
        for i in range(9):
            x=232.7+i*1.116
            g.orb(x,.481,q+sign*1.076,.729,.44+.113*sin(1.51*i),.743,
                  ('#719243','#668837','#869a4c')[i%3],7,3)
        p = 230.9+sign*1.84
        g.box(p,.35,t+sign*4.745,1.83,.412,3.01,'#a1a299')
        g.box(p,.574,t+sign*4.745,1.904,.102,3.082,'#bdc0b8')
        g.box(p,.642,t+sign*5.48,1.867,.095,1.491,'#8c604b')
    g.box(224.342,.115,t,15.551,.174,7.42,'#c5c4bc')
    for x in np.arange(217.235,232.,1.579):
        g.flat(x,t,.027,7.417,.212,'#979f9e')
    # Narrow connecting walk between the open corner and the A5 forecourt.
    g.tile((195.31,-361.872,198.06,-323.86),.161,'#acb2ae')
    g.tile((198.06,t-1.53,216.578,t+1.53),.167,PAVING)
    g.stroke(196.69,-360.93,203.79,-362.62,.174,2.31,'#c0c0b7')
    g.stroke(196.69,-324.85,206.74,-321.38,.177,2.27,'#c0c0b7')
    for x in (215.83,219.47,223.46,227.71,231.61):
        for z in (t-4.03,t+4.04):
            g.orb(x,.443,z,.91,.534,.875,'#819a58',7,3)


def _court_road(g):
    # Tie the two north workshops into the existing waterfront drive and
    # stop before the active through lane. A shallow ramp meets its kerb.
    g.begin('hz-final-L56-lane')
    z = -357.12
    g.tile((-127.71,z-2.855,-104.15,z+2.855),.218,'#7b7e7c')
    g.quad((-104.15,.218,z-2.855),(-104.15,.218,z+2.855),
           (-102.90,.308,z+2.855),(-102.90,.308,z-2.855),'#818482')
    for sign in (-1,1):
        off = z+sign*2.742
        g.flat(-115.94,off,23.47,.051,.233,'#c7ae62')
        g.box(-117.01,.192,off+sign*.153,21.325,.141,.123,'#b2b8b5')
    # Narrow walk from the passage to the entrance apron on the south wing.
    g.box(-108.402,.103,-350.292,2.188,.142,7.843,'#b8b8af')
    g.box(-106.86,.134,-340.207,7.728,.137,10.128,'#b4b9b9')
    for x in np.linspace(-110.219,-103.463,5):
        g.flat(x,-340.205,.138,9.931,.214,'#7a878e')
    for q in np.linspace(-344.452,-335.985,6):
        g.flat(-106.843,q,7.595,.113,.223,'#828f93')
    for q in (-377.613,-371.174,-365.575):
        g.box(-106.926,.115,q,7.546,.191,2.104,'#c1c4be')
        for x in np.arange(-110.326,-103.18,1.11):
            g.flat(x,q,.032,2.096,.223,'#a7aca9')
        for sign in (-1,1):
            for i in range(4):
                g.orb(-109.776+i*.943,.321,q+sign*1.544,.556,.334,.574,
                      '#788c41' if i%2 else '#608539',6,3)
    for q,w in ((-330.927,5.224),(-400.599,13.47),(-437.161,9.841)):
        g.box(-106.94,.094,q,7.783,.161,w,'#84878a' if q>-430 else PAVING)
    # The two directional blades are visible, but the small place names
    # are below legibility in both views. Do not supply unverified wording.
    g.box(-106.77,1.663,-345.731,.105,2.985,.092,'#909592')
    for i in range(2):
        y = 2.544+i*.367
        g.box(-106.753,y,-345.677,.061,.303,2.13,'#dce2df')
        g.box(-106.701,y,-346.253,.021,.065,.39,'#7f9298')


def _north_labs(g):
    g.begin('hz-final-L5-L6')
    f = _Face(g,-111,0,2)
    for a,b,A,B in ((-347.,-328.,23.89,20.45),(-380.,-361.,20.45,23.89)):
        # Copper inner returns make the two inclined boxes read as a pair.
        for z,top in ((a+.277,A),(b-.277,B)):
            f.box(z,(4.415+top)/2,1.007,.136,top-4.48,.201,'#995d3f')
        g.beam(f.point(a+.24,A-.286,1.057),f.point(b-.24,B-.286,1.057),
               .166,.161,'#a86b4a')
        f.box((a+b)/2,4.534,.963,b-a-.581,.231,.37,'#a16846')
        for u in np.linspace(a+.32,b-.32,14):
            f.pane(u,2.092,.307,.021,3.749,'#acb4b5')
        # The vertical side joints stop below the inclined top.
        for u in np.linspace(a+.59,b-.59,13):
            h=A+(B-A)*(u-a)/(b-a)-.357
            f.pane(u,(h+17.03)/2,.144,.024,h-17.03,'#717f88')
    # L5 carries three separate lines: Chinese, French and English.
    for label,y,w,h in [('实验五号楼',3.963,2.775,.266),
                        ('BÂTIMENT DE TRAVAUX PRATIQUES 5',3.712,6.146,.169),
                        ('LABORATORY BUILDING 5',3.485,4.39,.155)]:
        f.text(label,-340.333,y,.588,w,h,ink='#364b54')
    _doors(f,-340.33,.241,.456,3.902,2.397,4)
    f.box(-340.257,2.743,.432,9.817,.089,.137,METAL)
    for u in (-344.996,-343.285,-337.367,-335.559):
        f.box(u,1.778,.412,.089,3.057,.164,'#9fa9ab')
    for u in (-344.226,-336.348):
        f.pane(u,1.451,.453,1.293,.096,BLUE)
    # Broad sliding leaves, with the meeting stile in the white side bay.
    f.pane(-331.794,2.037,.369,6.892,3.718,'#afb7b7')
    for i in range(4):
        q=-334.365+1.707*i
        f.box(q,2.057,.413,1.668,3.631,.092,'#d9dedc')
    for q in (-331.969,-331.635):
        f.box(q,1.411,.498,.057,1.126,.053,'#77858c')
    for q in (-342.747,-338.015):
        f.box(q,.231,.943,1.982,.061,.814,'#66737b')
    # Three window/door groups in the southern high bay of L6.
    for i,(z,Z) in enumerate(((-378.60,-373.64),(-372.42,-367.67),(-366.53,-361.98))):
        centre=(z+Z)/2
        f.pane(centre,1.81,.404,Z-z-.146,3.084,'#4e6c75')
        f.box(centre,2.706,.445,Z-z-.108,.111,.138,METAL)
        for v in np.linspace(z+.065,Z-.065,5):
            f.box(v,1.845,.427,.079,3.178,.159,'#afbdbe')
        _doors(f,centre+(.58 if i==0 else -.53),.245,.566,1.885,2.417,2)
    # The low blocks have a high clerestory and wide opaque service leaves.
    # Keep the existing tall copper screen and the three skylight strips.
    for z,Z,y,cap in ((-426.80,-380.17,4.901,6.80),(-327.82,-293.12,4.226,5.83)):
        f.box((z+Z)/2,(y+.136)/2,.199,Z-z,y-.136,.131,'#dee1dd')
        f.box((z+Z)/2,(cap+y)/2,.224,Z-z-.057,cap-y+.029,.101,'#899598')
        for q in np.arange(z+.294,Z-.31,1.479):
            f.pane(q,(y+.146)/2,.288,.019,y-.148,'#a4adae')
        f.box((z+Z)/2,y-.065,.433,Z-z+.065,.16,.586,'#d7d9d7')
        f.box((z+Z)/2,y+.096,.356,Z-z+.083,.103,.288,'#9a6247')
        a,b = z+.84,Z-1.11
        centre=(a+b)/2
        f.pane(centre,y+.674,.338,b-a,.914,'#39585c')
        for q in np.linspace(a,b,round((b-a)/1.06)+1):
            f.pane(q,y+.674,.366,.063,.935,'#9dabad')
    for q in (-409.341,-400.62,-391.241,-321.41,-309.747):
        f.pane(q,2.076,.317,6.83,3.813,'#abb7b7')
        for j in range(4):
            f.box(q+(j-1.5)*1.685,2.078,.36,1.653,3.727,.068,'#d5dcd9')
        f.box(q,1.45,.445,.1,1.426,.072,'#6d7c80')
    f.pane(-406.729,1.313,.407,1.145,2.328,'#314351')
    f.pane(-298.692,1.907,.341,5.844,3.04,'#486575')
    _doors(f,-298.923,.239,.452,3.585,2.469,4)
    for q in np.arange(-326.812,-293.87,.57):
        f.pane(q,10.046,.928,.065,7.024,'#ae7658')
    f.pane(-437.878,1.912,.297,16.134,3.299,'#426371')
    for q in np.linspace(-445.892,-429.862,10):
        f.box(q,1.919,.326,.094,3.342,.101,EDGE)
    _doors(f,-437.112,.248,.439,4.247,2.559,4)
    _court_road(g)


# The top-storey notch in the north wall is directly visible from D1. The
# two-course opening on L1 is visible on the opposite, southern elevation.
# (front, outward sign, pitch, first and last ribs, base of recess)
_BAYS = ((297.,-1,(128.-.64)/63,40,49,19.514),
         (422.,1,(90.8-.64)/45,3,10,15.748))


def _loggias(s):
    def select(mat,v,lo,hi,mid):
        r = np.zeros(len(v),dtype=bool)
        for z,side,p,i,j,base in _BAYS:
            a,b = 133.32+i*p,133.32+j*p
            within = (lo[:,0]>a+.173)&(hi[:,0]<b-.173)
            n,N = ((lo[:,2]-z,hi[:,2]-z) if side>0 else (z-hi[:,2],z-lo[:,2]))
            if mat==72:
                r |= within & (n>-.004)&(N<.853)&(lo[:,1]>4.247)&(hi[:,1]<25.733)&(
                    (abs(lo[:,1]-4.25)<.002)|(abs(hi[:,1]-25.73)<.002))
            if mat==70:
                r |= within & (n>.826)&(N<.901)&(lo[:,1]>4.242)&(hi[:,1]<25.738)&(
                    (abs(lo[:,1]-4.245)<.002)|(abs(hi[:,1]-25.735)<.002))
            if mat in (70,71):
                r |= within & (n>.149)&(N<.532)&(lo[:,1]>base+.27)&(hi[:,1]<23.088)
        return r
    s.edit({70,71,72},select,'hz-lab-loggias')
    g = s.static
    g.begin('hz-final-observed-loggias')
    for z,side,p,i,j,base in _BAYS:
        f = _Face(g,0,z,side)
        a,b = 133.32+i*p,133.32+j*p
        for k in range(i+1,j):
            u = 133.32+k*p
            for y,Y in ((4.25,base-.071),(23.351,25.73)):
                f.box(u,(y+Y)/2,.42,.26,Y-y,.856,'#d9dcda')
                f.box(u,(y+Y)/2,.862,.291,Y-y+.01,.053,'#e4e6e3')
        # Retain the strip below each opening and recess the upper head
        # behind the old fins. No surface is placed in front of their faces.
        c = (a+b)*.5
        f.pane(c,(base+23.28)/2,.205,b-a-.245,23.28-base,'#a6adb0')
        for j0 in range(1 if side<0 else 2):
            y = base+j0*3.766
            f.box(c,y+.207,.524,b-a-.283,.131,.835,'#bdc5c5')
            f.pane((a+c)/2,y+1.581,.227,c-a-.094,2.504,'#536671')
            for u in np.linspace(a+.22,c-.086,6):
                f.box(u,y+1.596,.281,.083,2.538,.122,'#81909a')
            f.box(c,y+3.313,.437,b-a-.31,.322,.463,'#949d9d')
            f.box(c,y+3.023,.361,b-a-.37,.073,.282,'#637075')
            _rail(g,f.point(a+.29,y+.262,.727),f.point(b-.29,y+.262,.727),.929,True)
        f.box(c,(base+23.21)/2,.395,.363,23.21-base,.461,'#b4babc')


def _glass_bridge(g,x,z,X,Z,top):
    # Glazed parapet on the steel gallery. The existing transverse framing
    # is kept. The thinner new members run only in the other direction.
    mid = (z+Z)/2
    for f in (_Face(g,x,0,-2),_Face(g,X,0,2)):
        N = round((Z-z)/1.67)
        edges = np.linspace(z+.18,Z-.18,N)
        for a,b in zip(edges,edges[1:]):
            f.pane((a+b)/2,top+.428,-.046,b-a-.069,.713,CLEAR)
        f.box(mid,top+.908,-.062,Z-z-.17,.041,.073,'#8e9ea5')
        for q in np.linspace(z+.165,Z-.165,N):
            f.box(q,(4.93+top-.68)/2,-.039,.052,top-.68-4.93,.082,'#718589')
        f.pane(mid,5.706,.064,Z-z-.317,.071,'#859499')
        for q in np.arange(z+.491,Z-.38,.284):
            f.pane(q,5.253,.051,.028,.846,'#566974')
    for a,b in zip(np.linspace(x+1.53,X-1.53,4),np.linspace(x+1.53,X-1.53,4)[1:]):
        for k in (1,2):
            g.box(a+k*(b-a)/3,25.727,mid,.105,.114,Z-z-.143,'#b8c3c6')
    # Three straight channels and regularly spaced rectangular soffit lights.
    for u in np.linspace(x+1.11,X-1.11,4):
        g.box(u,4.302,mid,.105,.074,Z-z-.638,'#849093')
        for v in np.arange(z+2.4,Z-1.83,4.583):
            g.box(u,4.253,v,.213,.041,1.292,'#f1edd9')


def _entrance_bays(g):
    # Ground-level stone returns and tall windows west of L2. The last set
    # of glass doors sits at the junction with the open passage.
    west = _Face(g,133,0,-2)
    west.box(343.382,1.972,.275,22.217,3.645,.216,'#c6bdb2')
    for a in np.linspace(333.654,351.873,10):
        west.pane(a,1.748,.463,1.126,2.996,'#506877')
        west.pane(a,2.326,.485,1.083,.071,METAL)
        west.box(a+.524,1.762,.509,.086,3.063,.255,EDGE)
    west.pane(353.077,2.077,.424,1.281,3.454,'#354c5a')
    _doors(west,353.017,.23,.529,1.269,2.531,2)
    west.awning(353.017,2.977,.403,1.82,1.567,2)
    west.pane(357.761,1.641,.204,4.782,2.832,'#354c5a')
    _doors(west,357.763,.237,.312,3.099,2.628,4)
    west.awning(357.712,3.099,.226,4.839,1.756,2,True)
    # L4. Keep the long glazed ground floor and insert the short opaque
    # bay with a pair of pale doors only where seen from the north.
    north = _Face(g,0,297.,-1)
    north.box(163.878,1.902,.317,19.592,3.544,.289,'#c7bfb4')
    for u in (155.481,157.206,159.041,166.366,168.022,171.456):
        north.pane(u,1.731,.517,1.159,2.958,'#3c5661')
        north.pane(u,1.96,.534,1.159,.059,METAL)
    for u in (161.726,164.13):
        north.box(u,1.704,.523,1.612,2.849,.108,'#afc2ca')
        north.box(u,1.644,.592,.038,2.563,.046,'#6e7e89')
        north.awning(u,3.126,.461,1.846,1.266,2)
        for k in range(3):
            g.box(u,.171-k*.033,296.118-.302*k,1.753,.297-.066*k,.289,PAVING)
    for a in (178.32,208.62):
        _doors(north,a,.271,.29,3.171,2.752,4)
        north.awning(a,3.122,.23,4.026,1.163,2)
    # Southern recess between L1 and L3. Retain the narrow illuminated slot.
    south = _Face(g,0,422.,1)
    for a,b in ((205.774,223.29),(233.48,260.70)):
        south.box((a+b)/2,1.975,.263,b-a,3.713,.214,'#c6bfb8')
        for u in np.arange(a+1.445,b-.96,2.532):
            south.pane(u,1.721,.416,1.496,3.038,'#405760')
            south.pane(u,2.032,.437,1.439,.073,METAL)
    for sign in (-1,1):
        g.box(228.34,8.796,412.54+sign*3.31,9.004,.151,.174,'#a2b0b4')
        g.box(228.34,6.393,412.54+sign*3.465,8.981,.083,.148,'#a8b2b1')


def _south_labs(g):
    g.begin('hz-final-L1-L4')
    _glass_bridge(g,133.19,359.15,159.44,390.,13.34)
    _glass_bridge(g,234.38,331.9,260.8,349.6,12.02)
    _entrance_bays(g)
    # Upper rails are legible in the two complementary views from D1.
    # Keep the actual open terrace clear of any new strip.
    for z,side,a,b,count in ((297.,-1,133.32,260.68,63),(422.,1,133.32,223.48,45),
                             (422.,1,233.22,260.98,14)):
        f = _Face(g,0,z,side)
        for k in range(count):
            u=a+(k+.5)*(b-a)/count
            f.pane(u,24.124,.462,1.778,.049,'#758286')
            for p in np.linspace(-.755,.755,6):
                f.pane(u+p,23.766,.441,.031,.658,'#75868a')
            if side>0:
                continue
            for n in range(5):
                if n==4 and 40<=k<49:
                    continue
                y = 4.45+n*3.766
                f.pane(u,y+1.177,.179,1.711,.067,'#8a9ca5')
                f.pane(u,y+2.917,.181,1.711,.061,'#778d98')
                if n in (1,2,3):
                    f.pane(u,y+.76,.209,1.716,.045,'#435867')
                    for du in (-.68,-.34,0,.34,.68):
                        f.pane(u+du,y+.451,.22,.029,.565,'#506573')
    # The inner yard and both open bridges form a continuous walking route.
    g.tile((161.02,331.924,234.29,389.992),.123,'#c6c3b6')
    for x in np.arange(163.,234.,2.936):
        g.flat(x,360.94,.034,57.593,.132,'#aea99d')
    for z in np.arange(334.,389.,3.315):
        g.flat(197.655,z,72.917,.026,.137,'#b1aba0')
    for x,z,w,h in ((134.138,374.66,53.013,10.743),
                    (249.347,340.489,30.188,8.815),(228.35,408.698,8.955,36.985)):
        g.box(x,.049,z,w,.178,h,PAVING)
    g.flat(157.49,374.87,99.807,2.897,.157,'#6f7575')
    g.flat(205.61,357.561,2.854,31.67,.168,'#737876')
    g.flat(212.316,340.68,103.111,3.041,.163,'#767b7b')
    for x,z,l,h in ((182.305,356.03,15.341,5.193),(179.03,359.988,8.776,2.718),
                    (213.13,367.96,11.484,5.763),(217.911,372.841,5.109,3.863)):
        g.box(x,.233,z,l,.232,h,'#a9a89d')
        g.flat(x,z,l-.331,h-.304,.36,'#819456')
    # Pale approach to L4 and the gridded pads outside L2. Quieter colour
    # than a motor lane. No speculative signs or operating assignments.
    g.tile((132.38,289.64,260.89,293.132),.17,'#b4b4b0')
    g.flat(196.6,291.25,128.128,1.303,.181,'#8c8b87')
    for x in (161.511,164.031,178.32,208.62):
        g.flat(x,294.769,2.114,3.417,.209,'#b8b7b3')
    for z,Z in ((321.43,369.293),(380.031,403.34)):
        g.tile((114.03,z,118.612,Z),.191,'#abaeb0')
    for q in (352.989,356.408,359.418):
        g.flat(125.744,q,13.984,1.445,.203,'#a5a9ab')
    for z,Z in ((332.208,351.232),(359.912,372.597),(377.001,395.72)):
        g.tile((110.83,z,121.12,Z),.214,'#a8abad')
        g.border(115.974,(z+Z)/2,9.61,Z-z-.626,.224,.091,'#c8a245')
        g.stroke(111.218,z+.394,120.724,Z-.401,.229,.094,'#c8a245')
        g.stroke(120.727,z+.394,111.237,Z-.393,.233,.087,'#c8a245')
    for q in (338.15,345.9,364.671,385.181,392.871):
        for i in range(4):
            g.orb(128.38,.387,q+.785*i,.57,.392,.534,'#7b9544',6,3)
    g.tile((224.125,427.186,229.593,437.911),.142,PAVING)
    for x in (226.32,227.38):
        g.flat(x,430.882,.064,13.517,.154,'#999c96')


def build(s):
    _clear_walks(s)
    _local_cuts(s)
    _loggias(s)
    _portico(s)
    g = s.static
    _d6(g)
    _d1(g)
    _faculty(g)
    _faculty_north(s)
    _teachers(g)
    _north_labs(g)
    _south_labs(g)
    def view(key,code,title,desc,eye,target,fov,url=VR):
        return dict(id=key,code='refine-hz-'+code,title=title,description=desc,
                    eye=eye,target=target,fov=fov,url=url)
    return [
        view('D6','d6-west','6 号楼 · 西端短梯',
             '楼号在浅色墙面靠北的一侧，中央是竖向玻璃窗。门外短梯向南落地，上方几排白色横板向外挑出。',
             [102.188,11.393,56.78],[119.45,6.397,57.31],56),
        view('D1','d1-west','1 号楼 · 步道尽端',
             '南区二层步道旁，白色端墙间露出一线竖窗，橙色入口雨篷在靠近台阶处向下折转。',
             [190.62,10.611,251.52],[210.35,9.44,235.034],49),
        view('A3','a3-corner','教师公寓 · 西南转角',
             '从院内向北看，白色挑板随灰色墙面转过圆角。底层一角有架空柱廊，窗前能看到深色栏杆。',
             [193.88,6.83,-353.04],[203.133,4.474,-366.63],59),
        view('A4','faculty-north','北岸回望教师公寓',
             '北面的四幢教师公寓有两种窗列和屋顶间布置。靠北两幢的白色小房集中在中央，靠南两幢向两边展开。',
             [202.67,67.31,-530.48],[227.71,36.22,-440.17],47,NORTH_AIR),
        view('A5','teacher-centre','教师发展中心 · 西侧入口',
             '两排公寓之间的步道通向一幢两层小楼。门庭上方是成排的玻璃窗，路边石座上有木质座面。',
             [223.201,4.034,-342.97],[242.23,3.399,-343.53],48),
        view('L5','lab5','实验五号楼 · 东门',
             '门楣上有中、法、英三行楼名。靠近高低两翼交接处，白色门板旁是带分格的玻璃门和深浅拼花铺地。',
             [-95.449,3.191,-345.081],[-110.514,2.818,-340.091],48),
        view('L6','lab6','实验六号楼 · 东侧低跨',
             '高楼与低跨相接的地方有三组落地门窗，白色大门上方沿着檐下排着一列窄窗。屋面可见三排采光条。',
             [-76.113,15.809,-355.211],[-110.435,6.394,-385.376],49),
        view('L1','lab1','实验一号楼 · 南面凹廊',
             '从南侧可以看到靠西的上层凹廊。靠东的两段楼体之间另有一座后退的短玻璃桥。',
             [171.171,31.642,481.718],[178.37,15.12,421.511],55,REPORT),
        view('L2','lab2','实验二号楼 · 西侧通廊',
             '从西面看，玻璃连廊架在通道上方，顶端是透空的钢梁格架。北侧一层沿浅色墙面排着窄窗和几组门。',
             [98,22.32,377.14],[133.137,11.33,374.14],58),
        view('L3','lab3','实验三号楼 · 内院与短桥',
             '东短桥的上方是开放格架，下方通道接入实验楼内院。院内通路与种植区按斜航片和俯视图拟合。',
             [187.709,22.71,380.215],[232.12,9.451,342.241],53,SOUTH_AIR),
        view('L4','lab4','实验四号楼 · 北面露台',
             '从水道一侧向南看，连续的竖向外框在上层让出一段带透明栏板的露台。窗间能看到细横档和开启扇。',
             [200.687,17.884,263.405],[221.588,16.71,296.801],48),
    ]
