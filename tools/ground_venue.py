"""The swimming hall and gym forecourt, Xueyuan Road.

Two seasonal panoramas and a leaf-off aerial set constrain the arrangement,
not the exact inventory. Distances in local V5 coordinates. Nothing here
indicates permission to drive, walk, enter or park.
"""
from math import pi,sin,cos
from collections import Counter
import numpy as np
from shapely.geometry import box
from field_venue import _subset
from sitekit import ROOT,read
from walk_street import views
from walk_vision import _parked

FILE='evidence/ground-venue.json'
DATA=read(ROOT/FILE)
Y=.235
CARS=['#ebece6','#414952','#b4b9ba','#385979','#f3efde','#a03531']
CLEAR=[(106.12,112.93),(163.295,168.555),(181.1,190.93),(203.74,209.31)]


def _retire(s):
    counts=Counter()
    def remove(m,t,l,h,c):
        if m==8:
            hit=_subset(l,h,87.99,236.01,.08,.24,22.99,63.01)
            counts['apron']+=int(hit.sum())
            return hit
        kerb=_subset(l,h,129.99,140.02,.085,.368,28.83,29.19)
        slabs=_subset(l,h,93.19,125.205,.327,1.013,29.62,30.93)
        counts['kerb']+=int(kerb.sum())
        counts['steps']+=int(slabs.sum())
        return kerb|slabs
    s.edit({0,8},remove,'Pool forecourt | buried carriageway, closed driveway and detached steps')
    assert counts=={'apron':12,'kerb':60,'steps':24},counts
    return dict(counts)


def _road(s):
    g=s.static
    g.begin('Pool forecourt | lowered approach across the original carriageway')
    # North of the kerb the asphalt already exists at .104. Preserve it
    # as well as its interrupted centre line. Reuse the original apron height.
    apron=box(88,28.848,236,63)
    cut=box(129.955,28.32,140.044,32.238)
    g.poly(apron.difference(cut),Y,'tile:#bbb7ac',.284)
    g.quad((129.934,.104,28.797),(129.934,Y,32.241),(140.067,Y,32.241),
            (140.067,.104,28.797),'road:#909093')
    for x in (129.959,140.04):
        g.quad((x,.104,28.819),(x,-.075,28.819),(x,-.075,32.237),(x,Y,32.237),'#888984')
    # The narrow passage under the bridge remains open in both directions.
    for lo,hi in [(88,129.917),(140.083,236)]:
        g.poly(box(lo,29.162,hi,37.434),.263,'walk:#ada295',.049)
        for z in (29.619,31.641,33.646,35.672,37.382):
            g.flat((lo+hi)/2,z,hi-lo,.026,.269,'#958a7e')
        for x in np.arange(lo+.183,hi-.076,1.983):
            g.flat(x,33.279,.021,8.123,.268,'#958f81')
        # Red-brown border and pale yellow textured strip in the two public views.
        for z,w,col in [(31.947,.468,'#b07361'),(32.839,.487,'#d5ae63'),(33.168,.064,'#be8759')]:
            g.flat((lo+hi)/2,z,hi-lo,w,.277,col)
        for x in np.arange(lo+.06,hi-.334,.461):
            for r in (-1,0,1):
                g.flat(x+.14,32.84+r*.136,.304,.037,.283,'#ebc779')
        for p in np.arange(lo+1,hi-.8,2.0):
            g.box(p,.331,28.823,1.924,.041,.062,'#cd893b')
            g.box(p,.265,28.832,1.921,.102,.053,'#ca8a31')
    for x,sign in [(129.91,-1),(140.128,1)]:
        for k in range(4):
            a=sign*.226*k
            g.flat(x+sign*(.216+abs(a)),32.818,.157,.529,.286,'#c28d44')
            for m in range(3):
                g.post(x+sign*(.214+abs(a)),32.646+m*.174,.282,.302,.047,'#dfbc71',7)
        for i,z in enumerate((30.191,31.73,33.27)):
            # Red and yellow low steel bollards around the corner.
            k=x+sign*(.187+.341*max(0,2-i))
            g.post(k,z,.253,.311,.202,'#3d3f3f',12)
            g.post(k,z,.308,.694,.159,'#c7a333',12)
            g.post(k,z,.429,.573,.166,'#be4838',12)
            g.post(k,z,.692,.721,.171,'#dfb442',12)
        for z in (34.431,36.11,37.992):
            if sign>0 and z==36.11:continue
            g.post(x+sign*.173,z,.25 if z<37 else .232,.358,.15,'#927f6d',10)
            g.orb(x+sign*.173,.538,z,.227,.232,.227,'carved:#baa894',12,7)
    # Mature trees are not new POIs. Model a small soil opening under each
    # trunk, locating the beds at the actual instance transformations.
    for x,y,z in s.inst[3]:
        if not 89<x<234 or not 35.1<z<37.15:continue
        x,z=float(x),float(z)
        # At the curb return, keep clear of the two rows of stone spheres.
        if 128<x<142:continue
        g.disk(x,z,.814,.278,'#706051',18)
        g.arc(x,z,.835,.293,.136,'stone:#c5b9a5',n=20)
        for j in range(7):
            a=j*.897
            X,Z=x+.656*cos(a),z+.656*sin(a)
            g.orb(X,.281,Z,.065,.038,.073,'#867467',5,3)
    # A pair of small grates, flush with the drop on each side of the lane.
    for x in (130.684,139.301):
        g.box(x,.235,32.818,.511,.032,.844,'#535b5d')
        for i in range(11):g.box(x,.253,32.461+i*.071,.47,.033,.031,'#737b7b')
        for z in np.arange(34.268,55.8,4.305):
            g.flat(x,z,.084,1.836,.253,'#ddd6c4')


def _sort(g,x,z):
    # Four bays below a low folded cap. The openings and separators are
    # actual recesses. Front points toward the avenue on the north.
    for i in (-1,1):
        g.box(x+.778*i,.787,z,.079,1.035,.531,'#615b51')
    g.box(x,.321,z,1.641,.105,.592,'#716a61')
    g.box(x,1.326,z,1.731,.077,.617,'#8c8370')
    g.box(x,1.364,z+.195,1.714,.083,.19,'#9b927f')
    g.box(x,1.311,z-.31,1.757,.07,.054,'#baa98c')
    for j,(color,detail,label)in enumerate([('#34679c','#4279ad','可回收物'),
                       ('#555250','#74706c','其他垃圾'),('#a14536','#bc513c','有害垃圾'),
                       ('#49824a','#5c9956','厨余垃圾')]):
        x0=x+(j-1.5)*.37
        g.box(x0,.725,z,.347,.725,.454,color)
        g.box(x0,1.092,z,.354,.067,.473,detail)
        g.box(x0,1.119,z-.029,.286,.045,.253,'#252b2e')
        for r in (-1,1):
            g.box(x0+.17*r,1.19,z-.072,.024,.214,.381,'#898073')
            g.box(x0+.148*r,.769,z-.231,.009,.551,.014,'#bbb19b')
        g.box(x0,.89,z-.234,.25,.016,.019,'#c3bea9')
        gx=x0;gy=.962;gz=z-.247
        for k in range(3):
            t=k*2*pi/3
            g.beam((gx+.051*sin(t),gy+.054*cos(t),gz),
                   (gx+.051*sin(t+1.762),gy+.054*cos(t+1.762),gz),.012,.011,'#e0ded1')
        g.label(label,(x0,.817,z-.244),.247,'#eeebdc','north')
        g.box(x0,.468,z-.238,.163,.027,.015,'#d0cebb')

def _car(g,body):
    _parked(g,body)
    # Slightly recessed dark glazing, A/B pillars, rear number plate,
    # mirrors and the ends of the bumpers. No brand or registration.
    for i in (-1,1):
        g.beam((i*.858,.919,1.224),(i*.676,1.462,.466),.058,.061,body)
        g.beam((i*.858,.913,-1.693),(i*.66,1.454,-.85),.093,.094,body)
        g.box(i*.915,.94,.823,.188,.097,.116,body)
        g.box(i*.934,.941,.757,.134,.079,.018,'#647786')
        for z in (.611,-.827):
            g.box(i*.901,.756,z,.029,.026,.153,'#a2a6a1')
        for z in (-1.352,1.431):
            g.pipe((i*.933,.314,z),(i*.947,.314,z),.074,'#555b5f',7)
    g.box(0,.562,-2.187,.528,.142,.044,'#476280')
    g.box(0,.412,-2.161,1.445,.042,.067,'#343638')
    g.box(0,.691,2.12,.605,.133,.093,'#343538')
    for j in (0,1):g.box(0,.672+j*.041,2.177,.569,.014,.02,'#879093')


def inventory():
    # The same bays as field_venue._plaza. The protected spaces include
    # sightlines from the original street-level views and the axial doors.
    for side,(lo,hi)in enumerate(((89.28,126.51),(143.2,229.34))):
        for row,(z0,gap)in enumerate(((39.14,2.731),(49.696,2.651))):
            end=hi if row==0 else hi-4.73
            cols=round((end-lo)/gap)
            dx=(end-lo)/cols
            for j in range(cols):
                x=lo+(j+.5)*dx
                if any(a-1<x<b+1 for a,b in CLEAR):continue
                if 178.9<x<193.2 or (row and 89<x<94.21):continue
                if (j+row*4+side*7)%9 in (1,5):continue
                if (row and 169.4<x<180)or(row and x>219.1):continue
                shade=(j*3+side+j//4+row*2)%5
                if (side,row,j) in [(1,0,0),(1,1,11),(0,0,2)]:shade=5
                angle=(pi if row else 0) + .011*cos(2.3*j+row)
                scale=.953+.043*cos(j*2.623+1.45*row)
                yield (shade,x+.061*sin(1.853*j+row),z0+2.325+.059*cos(j*2.06+row),angle,scale)
    # Cars glimpsed in the recess to the south of the bridge. Their long
    # axis is transverse to the lane, parallel to the existing bay marks.
    for k in (1,2,4,6,8,9,11,14,15,17,19,20,22,23):
        yield (k%5,128.079,75.644+(k+.5)*2.802,-pi/2,.901)


def _vehicles(s):
    g=s.static
    g.begin('Gym square | arrivals, cycle stand and marked bays')
    for j,col in enumerate(CARS):
        s.kit('Gym | sedan %d'%j,lambda q:_car(q,col))
    rows=list(inventory())
    for shade,x,z,angle,scale in rows:
        # The ten-facet tyres touch the ground at the lowest pair of vertices.
        base=Y-.314*(1-cos(pi/10))*scale
        s.place('Gym | sedan %d'%shade,x,base,z,angle,scale)
        if z>65:continue
        # Paired low concrete wheel stops with dark rubber ends.
        k=1 if angle>1 else -1
        for sign in (-1,1):
            X=x+sign*.792;Z=z+1.814*k
            g.box(X,.296,Z,.573,.122,.183,'#4e5051')
            for u in (-.143,.143):g.box(X+u,.359,Z,.101,.02,.173,'#e3bc54')
    # Two bicycles, two scooters and a short inverted-U rack off the lane.
    for j,x in enumerate((124.66,125.433,126.314,127.135)):
        s.place(('Cycle blue','Cycle gold','Charcoal scooter','Pearl scooter')[j],
                x,.237,51.051+.147*cos(j),pi/2+.094*cos(j*3))
    for x in (124.318,125.879,127.567):
        for z in (50.381,51.601):g.post(x,z,.225,.875,.034,'#929795',7)
        g.pipe((x,.869,50.381),(x,.869,51.606),.041,'#9ba1a3',8)
    return len(rows)


def build(s):
    assert s.key=='xueyuan'
    retired=_retire(s)
    _road(s)
    _sort(s.static,144.368,35.809)
    count=_vehicles(s)
    s.notes.append(dict(section='Gym and pool | road edge and north forecourt',
             replaced=retired,sedans=count,bicycles=4,apron=Y,source=FILE))
    return views(DATA,'groundvenue')


def catalog(byid,add,ref,pose):
    for code in ('PT103','PT104'):
        b=byid[code]
        b['aliases']=list(dict.fromkeys([*b['aliases'],'游泳馆广场'if code=='PT104'else'体育馆北广场','两馆之间']))
        b['limits']+='广场上车辆、树池和垃圾桶的位置按夏秋全景作示意，车位和交通组织以现场为准。'
        b['latestChange']='北侧的红黄路缘和步道在两馆之间留出路口，通往步桥下方。'
        b['geometryUpdated']=True
        for key,source in DATA['sources'].items():
            name='GROUND.VENUE.'+key.upper()
            ref(name,source['title'],source['url'],source['note'],source['date'])
            b['sourceIds']=list(dict.fromkeys([name,*(i for i in b['sourceIds']
                                      if not i.startswith('SITE.XY.OBS-GROUNDVENUE-'))]))
