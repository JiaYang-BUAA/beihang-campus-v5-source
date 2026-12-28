"""Xueyuan: student courts on either side of the circular garden.

The two reference plans describe the permanent outlines and paths. The red
arrows indicate access to a contractor's enclosure. They do not locate doors.
Run after second_xy, which supplies the registered roof furniture and garden.
"""
from collections import Counter
from math import atan2, cos, hypot, pi, sin
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from refine_xy import Face
from sitekit import read

DATA = Path(__file__).resolve().parents[1] / 'evidence' / 'observed-quads.json'
OLD = (-81.889, -91.2)
CX, CZ = -83.18, -94.67
PAVER = 'walk:#bcb9ab'
KERB = 'stone:#c9c6b8'
TRIM = '#e8e4d9'
BASE = '#898780'
# Preserve V4 roof datums and facade colours. The third/seventh north returns
# differ in length. The older survey also has a small N/S offset between rows.
# x0, x1, main north face, south face, storeys, old dorm colour, entrance fraction
BLOCKS = {
    'SS103': (-163., -99., -144., -130., 7, '#d1c7b3', .44),
    'SS107': (-66., 1., -146., -132., 6, '#d0c0ac', .50),
    'SS120': (-156., -102., -104., -90., 4, '#b3a590', .486),
    'SS121': (-66., 1., -107., -92., 4, '#b0ac9b', .548),
}


def _foot(bid):
    x, X, z, Z = BLOCKS[bid][:4]
    if bid in ('SS120', 'SS121'):
        return box(x, z, X, Z)
    # Normalised chain along the 2026 plan's north/east/south/west perimeter.
    # Mirror the terminal return. Retain the longitudinal extent of both roofs.
    a, b = .236, .761
    d = .030
    profile = [(0,z-8.3),(.111,z-8.3),(.111,z-.56), (a-d,z-.56),
               (a-d,z-1.52),(a+d,z-1.52),(a+d,z),(.419,z),
               (.419,z-.58),(.581,z-.58),(.581,z),(b-d,z),
               (b-d,z-1.52),(b+d,z-1.52),(b+d,z-.56),(.896,z-.56),
               (.896,z),(1,z),(1,Z),(b+d,Z),(b+d,Z+1.58),
               (b-d,Z+1.58),(b-d,Z),(a+d,Z),(a+d,Z+1.58),
               (a-d,Z+1.58),(a-d,Z),(0,Z)]
    pts = [(round(x+(X-x)*(u if bid == 'SS103' else 1-u), 3),v)
           for u,v in profile]
    return orient(Polygon(pts), sign=1.)


def _door(bid):
    x,X,z,Z,n,_,fraction = BLOCKS[bid]
    return (round(x+fraction*(X-x), 3), z if n == 4 else Z)


def _retire(s):
    # Only full, attributed V4 dorm shells are retired. second_xy has already
    # removed the two stock vent blocks on each roof (24 faces each).
    counts = Counter()
    def select(mat,v,lo,hi,mid):
        take = np.zeros(len(v), dtype=bool)
        if mat == 59:
            candidate = np.flatnonzero((lo[:,0]>-163.2) & (hi[:,0]<1.2) &
                                       (lo[:,2]>-152.2) & (hi[:,2]<-87.8))
            if not candidate.size:
                return take
            l,h=lo[candidate],hi[candidate]
            for bid,(x,X,z,Z,n,_,_) in BLOCKS.items():
                north = -152 if n > 4 else z
                crop = ((l[:,0]>x-.18) & (h[:,0]<X+.18) &
                        (l[:,2]>north-.18) & (h[:,2]<Z+2.15) &
                        (l[:,1]>.055) & (h[:,1]<n*3.28+.96))
                counts[bid] += int(crop.sum())
                take[candidate[crop]] = True
            return take
        # The old horizontal strip cuts across both four-storey dorms. Its
        # outer reaches stay in place, reconstructed with identical end planes.
        strip = ((abs(abs(v[:,:,0]+84.)-144.)<.002) &
                 (abs(abs(v[:,:,2]+91.2)-5.5)<.002) &
                 (abs(abs(v[:,:,1]-.012)-.035)<.001)).all(1)
        # Each of 64 sandstone boxes climbed by 1 mm. Replace those boxes
        # with an uninterrupted level path around the existing planting.
        radius2=(v[:,:,0]+81.6)**2+(v[:,:,2]+91.2)**2
        ring = (((radius2>13.1**2)&(radius2<15.74**2)).all(1) &
                (lo[:,1]>.133)&(hi[:,1]<.268))
        counts['strip'] += int(strip.sum())
        counts['ring'] += int(ring.sum())
        return strip | ring
    s.edit({8,59}, select, 'SS103/107/120/121 | dormitory courts and perimeter')
    assert counts == {'SS103':2632, 'SS107':2266, 'SS120':1236, 'SS121':1492,
                      'strip':12, 'ring':768}, counts
    return dict(counts)


def _sheet(f, left, right, low, high, color, offset=0.):
    if right-left > .0001 and high-low > .0001:
        f.pane((left+right)*.5, (low+high)*.5, offset, right-left, high-low, color)


def _opening(f, a,b, y,Y, door, glass):
    """Splayed shadows from genuine recesses. No glazing on the plaster."""
    u,w = (a+b)*.5,b-a
    back = -.305 if door else -.138
    for edge in (a,b):
        f.fin(edge,y,Y,back,0.,'#a89f90')
    f.blade(u,Y,back,0.,w,'#89857b')
    f.blade(u,y,back,.054,w,TRIM)
    frame = '#647371' if door else TRIM
    bar = .078 if door else .056
    mid = Y-.539 if door else y+.715*(Y-y)
    _sheet(f,a,b,y,Y,frame,back)
    for left,right in [(a+bar,u-bar*.5),(u+bar*.5,b-bar)]:
        _sheet(f,left,right,y+bar,mid-bar*.5,glass,back+.017)
        _sheet(f,left,right,mid+bar*.5,Y-bar,'#596f78',back+.017)
    if door:
        for side in (-1,1):
            f.box(u+side*.144,1.286,back+.088,.038,.661,.054,'#c4c9c4')
            for level in (.99,1.58):
                f.box(u+side*.144,level,back+.047,.041,.043,.081,'#8d9590')
        f.blade(u,y+.008,.055,.341,w,'#9a9a90')
        f.pane(u,(y+.195)*.5,.341,w,y-.195,'#8d8e84')
    else:
        f.pane(u,y-.036,.054,w,.072,'#c8c5b9')


def _bays(width, end):
    # Match the existing wall's spacing. Short, deep return faces are plain.
    if width<2.55:
        return []
    if end:
        count = 1 if width<13.8 else 2
    else:
        count = max(1,round((width-1.15)/3.48))
    spacing = (width-1.)/count
    extent = min(spacing*.69+.16, 2.62)
    return [(u-extent*.5,u+extent*.5) for u in
            ((i+.5-count*.5)*spacing for i in range(count))]


def _wall(g, p, q, bid, height, idx):
    x,X,z,Z,n,color,_ = BLOCKS[bid]
    dx,dz = q[0]-p[0],q[1]-p[1]
    span = hypot(dx,dz)
    f = Face(g, (p[0]+q[0])*.5,(p[1]+q[1])*.5, dz,-dx)
    px,pz = _door(bid)
    opening = (not dz and abs(pz-f.z)<.001 and
               min(p[0],q[0])+1.72 < px < max(p[0],q[0])-1.72)
    cols = _bays(span, bool(dz) and span<16.3)
    pitch = (height-.06)/n
    count = 0
    left,right = -.5*span,.5*span
    for i in range(n):
        entries = []
        floor = .06+i*pitch
        Y = floor+pitch
        sill = floor+.245*pitch-.08
        top = floor+.835*pitch+.08
        if not i and opening:
            center = (px-f.x)*f.nz
            entries.append((center-1.54, center+1.54, .274, 2.955, True))
        for a,b in cols:
            if not i and opening and a < center+1.77 and b > center-1.77:
                continue
            entries.append((a,b,sill,top,False))
        # No duplicate wall behind the doors or the glass. The upper and lower
        # sections abut their neighbours, leaving a continuous solid wall edge.
        r = left
        for j,(a,b,y,t,is_door) in enumerate(sorted(entries)):
            _sheet(f,r,a, floor,Y,color)
            _sheet(f,a,b, floor,y,BASE if is_door else color)
            _sheet(f,a,b, t,Y,color)
            tone = ('#455e69','#496371','#526b78')[(i*5+j+idx)%3]
            _opening(f,a,b,y,t,is_door,tone)
            r=b
            count+=int(not is_door)
        _sheet(f,r,right,floor,Y,color)
        if i:
            _sheet(f,left,right,floor-.065,floor+.065,'#e6ded0',.022)
    if opening:
        _sheet(f,left,center-1.54,.06,.636,BASE,.021)
        _sheet(f,center+1.54,right,.06,.636,BASE,.021)
    else:
        _sheet(f,left,right,.06,.636,BASE,.021)
    _sheet(f,left,right,-.144,.06,BASE)
    return count,int(opening)


def _block(g,bid):
    g.begin('xy-quads | '+bid)
    shape = _foot(bid)
    height = BLOCKS[bid][4]*3.28+.65
    points = list(shape.exterior.coords)
    rows = [_wall(g,p,q,bid,height,i) for i,(p,q) in enumerate(zip(points,points[1:]))]
    assert sum(n for _,n in rows) == 1, bid
    # The earlier study contributed the paired strips and raised centre to
    # 3/7, and the two longitudinal seams to 20/21. Keep those in place.
    # Embed the previously modelled centre's underside just inside the
    # deck, so its horizontal soffit does not share a plane with the roof.
    deck=height+.012 if BLOCKS[bid][4]>4 else height
    g.poly(shape,deck,'#888981')
    rim = shape.buffer(.114,join_style=2).difference(shape.buffer(-.237,join_style=2))
    g.poly(rim,height+.29,TRIM,.34)
    return sum(n for n,_ in rows)


def _align_planting(s):
    """Move the existing island as one group, opening gaps at the four paths.

    Match the original centre, shape and dimensions. Other plantings using the
    same colour are outside this selector. Existing instance indices stay put.
    """
    g=s.static
    dx,dz=CX-OLD[0],CZ-OLD[1]
    counts=Counter()
    for key,faces in (('#758e51',52),('#aba887',104)):
        for t in g.parts.get(key,()):
            if len(t)!=faces:
                continue
            center=(t.min((0,1))+t.max((0,1)))*.5
            if hypot(center[0]-OLD[0],center[2]-OLD[1])<.002:
                t += np.array([dx,0,dz],dtype='f')
                counts['lawn and curb']+=1
    for color in ('#5a793f','#758947','#6f8c4e'):
        for t in g.parts.get(color,()):
            if len(t)!=24 or abs(t[0,0,0]-OLD[0])>12.:
                continue
            x,y,z=t[0,0]
            k=round(atan2(z-OLD[1],x-OLD[0])*22/(2*pi))%22
            a=2*pi*k/22
            r=9.859+.453*sin(4*a)
            if abs(x-(OLD[0]+r*cos(a)))>.002 or abs(z-(OLD[1]+r*sin(a)))>.002:
                continue
            if abs(y-(.668+.115*cos(3*a)-.81))>.002:
                continue
            j=k//2
            sector,offset = (0 if j<5 else 1), (j if j<5 else j-5)
            # Two opposed groups per pair. Preserve every original clump.
            angle=sector*pi/2+(k%2)*pi+.278+offset*(pi/2-.556)/(4+sector)
            t[:,:,[0,2]]=(t[:,:,[0,2]]-[x,z])*.595+[CX+11.415*cos(angle),CZ+11.415*sin(angle)]
            counts['clumps']+=1
    for i,(x,y,z,a,r) in enumerate(s.places['Way tree']):
        if hypot(x-OLD[0],z-OLD[1])<7 and abs(y-.212)<.001:
            s.places['Way tree'][i]=(x+dx,y,z+dz,a,r)
            counts['trees']+=1
    assert counts == {'lawn and curb':2, 'clumps':22, 'trees':6},counts
    return dict(counts)


def _strip(points,width):
    return LineString(points).buffer(width*.5,cap_style=2,join_style=2)


def _garden(s):
    g=s.static
    g.begin('xy-quads | circular garden')
    aligned=_align_planting(s)
    disk=Point(CX,CZ)
    pavement=disk.buffer(9.96,quad_segs=20).difference(disk.buffer(7.985,quad_segs=20))
    # Four short paths radiate from the inner walk, leaving the centre wooded.
    arms = []
    for i in range(4):
        c,d=cos(i*pi*.5),sin(i*pi*.5)
        arms.append(_strip([(CX+r*c,CZ+r*d) for r in (9.16,12.57)],2.171))
    pavement=unary_union([pavement,*arms])
    g.poly(pavement,.241,PAVER,.047)
    g.poly(pavement.difference(pavement.buffer(-.109,join_style=2)),.25,KERB)
    for j in range(4):
        begin=j*pi*.5
        for k in range(1,10):
            a=begin+.159+(pi/2-.318)*k/10
            g.stroke(CX+8.107*cos(a),CZ+8.107*sin(a),
                     CX+9.824*cos(a),CZ+9.824*sin(a),.248,.018,'#918f84')
        for side in (-1,1):
            # Bollard lights flank the openings, not the middle of a path.
            px,pz=12.052,side*1.39
            x=CX+px*cos(begin)-pz*sin(begin)
            z=CZ+px*sin(begin)+pz*cos(begin)
            s.place('Low path light',x,.208,z,begin)
        for angle in (.478,1.092):
            a=begin+angle
            # Local +z of the slatted benches faces the central planting.
            x,z=CX+10.11*cos(a),CZ+10.11*sin(a)
            g.beam((x-sin(a)*1.083,.205,z+cos(a)*1.083),
                   (x+sin(a)*1.083,.205,z-cos(a)*1.083),.716,.081,'#b4b0a4')
            s.place('Reading seat',x,.2455,z,a+pi/2)
    s.protect(pavement,'SS120/121 inner footways',.08)
    return aligned


def _paving(g,outline,joins,y,material):
    """Finish the top exactly at the edges of retained road sections."""
    ground=outline.difference(joins)
    g.poly(ground,y,material)
    edge=ground.boundary.difference(joins.buffer(.0001))
    for p in getattr(edge,'geoms',[edge]):
        for (a,b),(c,d) in zip(p.coords,list(p.coords)[1:]):
            if hypot(c-a,d-b)>.0001:
                g.quad((a,y,b),(c,y,d),(c,-.136,d),(a,-.136,b),'#98968c')
    return ground


def _paths(s):
    g=s.static
    g.begin('xy-quads | lanes and footways')
    # The V4 lanes at -116 and -77 stay in place, including their street
    # lights. Keep the central north/south strip below the local streets.
    old=unary_union([box(a,z-2.325,b,z+2.325) for a,b,z in
                     [(-170,-90,-116),(-73,64,-116),(-162,-92,-77),(-71,64,-77)]])
    forecourt=Point(CX,CZ)
    lawn=forecourt.buffer(12.395,quad_segs=24)
    drive=unary_union([forecourt.buffer(16.353,quad_segs=24),
        Polygon([(-87.1,-159.),(-76.1,-159.),(-74.27,-151.5),
                 (-74.27,-45.),(-76.1,-37.4),(-87.1,-37.4),
                 (-93.74,-45.),(-93.74,-151.5)]),
        box(-90.05,-118.325,-72.98,-113.675),
        box(-92.05,-79.325,-70.98,-74.675)]).difference(lawn)
    # Narrow planted dividers align with the approach lanes in both maps.
    pockets=[]
    for low,high in [(-150.42,-121.62),(-72.316,-45.72)]:
        p=box(-86.696,low,-79.656,high).buffer(.552,quad_segs=5)
        pockets.append(p)
        g.poly(p,.224,KERB,.357)
        g.poly(p.buffer(-.192),.231,'lawn:#879e5a')
    drive=drive.difference(unary_union(pockets))
    traffic=_paving(g,drive,unary_union([old,*pockets]),.197,'#a4a398')
    for edge,tail in [(-159.,-161.84),(-37.4,-34.54)]:
        g.quad((-87.1,.197,edge),(-76.1,.197,edge),
               (-76.1,.047,tail),(-87.1,.047,tail),'#a4a398')
    # South footpaths between the building-side tree rows and the shaded
    # gardens. The old strip's remote ends retain their old width and grade.
    # The apron east of Heyi already covers the remote western segment.
    # Join it with a level lip at x=-173.88, rather than a step into the lawn.
    g.box(-202.2,.012,-91.2,51.6,.07,11.,PAVER)
    g.box(36.17,.012,-91.2,47.66,.07,11.,PAVER)
    for junction,taper,height,half in [(-173.88,-172.4,.207,1.525),(12.34,8.34,.047,5.5)]:
        g.quad((junction,height,-91.2-half),(junction,height,-91.2+half),
               (taper,.197,-89.675),(taper,.197,-92.725),PAVER)
        for side in (-1,1):
            u,v=-91.2+side*half,-91.2+side*1.525
            g.quad((junction,height,u),(taper,.197,v),(taper,-.13,v),
                   (junction,-.13,u),'#9a998d')
    arms=[_strip([(-172.4,-91.2),(-168.3,-91.2),(-161.79,-84.69),(-92.49,-84.69)],3.05),
          _strip([(-72.51,-86.59),(2.64,-86.59),(7.25,-91.2),(8.34,-91.2)],3.05),
          _strip([(-168.43,-115.71),(-168.43,-77.),(-161.86,-77.)],2.786),
          _strip([(7.07,-115.97),(7.07,-77.)],2.446)]
    # Paved links to the bench bays in the gardens south of the two blocks.
    for x1,x2,z in [(-155.23,-116.31,-84.69),(-59.54,-17.34,-86.59)]:
        arms.extend([box(x1-.863,z,x1+.863,-78.95),
                     box(x2-2.07,z,x2+2.07,-78.95)])
    for bid in BLOCKS:
        x,z=_door(bid)
        arms.append(box(x-1.866,min(z,-116.),x+1.866,max(z,-116.)))
    paths=unary_union(arms)
    existing=unary_union([drive,old,*(_foot(b) for b in BLOCKS)])
    pavement=_paving(g,paths,existing,.197,PAVER)
    # Subtle flush edges and paving joints, away from every intersection.
    for L,R,z in [(-154.21,-118.62,-84.69),(-58.22,-19.62,-86.59),
                  (-113.96,-99.7,-84.69),(-14.99,2.21,-86.59)]:
        for sign in (-1,1):
            g.flat((L+R)*.5,z+sign*1.447,R-L,.14,.203,KERB)
        for x in np.arange(L+.632,R-.077,1.249):
            g.flat(x,z,.018,2.74,.204,'#959587')
    for bid in BLOCKS:
        x,z=_door(bid)
        a,b=sorted([z,-118.325 if z<-116 else -113.675])
        for z0 in np.arange(a+.648,b-.41,1.277):
            g.flat(x,z0,3.67,.021,.205,'#999788')
    # All four short approaches meet the retained north lane.
    traversable=unary_union([traffic,old,pavement])
    for bid in BLOCKS:
        x,z=_door(bid)
        assert traversable.buffer(.001).covers(LineString([(x,z),(x,-116.)])),bid
        assert not traversable.intersects(_foot(bid).buffer(-.01)),bid
    s.protect(unary_union([traffic,pavement]),'SS103/107 and SS120/121 routes',.093)
    return traversable


def _plant(s,walk):
    # Lines of trees, not a census of individual trunks. Respect the planted
    # strips along both footways, keep approach paths and the lamp bases clear.
    g=s.static
    g.begin('xy-quads | tree lines and seats')
    outline=unary_union([_foot(bid) for bid in BLOCKS])
    count=0
    def plant(x,z,size):
        nonlocal count
        point=Point(x,z)
        assert walk.distance(point)>.37,('trunk on pavement',x,z)
        assert outline.distance(point)>size*3.24,('tree in wall',x,z)
        s.place('Way tree',x,.013,z,count*2.39996,size)
        count+=1
    for depth,xs,scale in [
        (-110.62,[-156.5,-148.85,-141.26,-135.9,-122.7,-115.2,-107.7],.831),
        (-110.73,[-63.7,-56.2,-48.68,-41.32,-34.88,-22.3,-14.78,-7.14,-.21],.806),
        (-87.65,[-153.64,-145.81,-138.03,-130.38,-122.84,-111.09,-104.64],.623),
        (-89.57,[-61.92,-54.42,-47.31,-40.16,-32.24,-24.93,-10.74,-2.83],.645),
        (-71.16,[-140.91,-134.81,-129.14,-45.49,-35.71,-27.62],.78)
    ]:
        for i,x in enumerate(xs):
            plant(x,depth+.109*sin(4.2*i),scale*(.923+.07*cos(2.64*count)))
    for start in (-146.1,-68.03):
        for i in range(4):
            for sign in (-1,1):
                x=-83.18+sign*2.134
                z=start+5.81*i+.54*sign
                s.place('Way tree',x,.232,z,count*2.39996,.692+.041*sin(count))
                count+=1
    for x,z,sign in [(-118.78,-81.82,-1),(-113.88,-81.82,1),
                     (-19.79,-82.71,-1),(-14.89,-82.71,1)]:
        g.box(x,.028,z,.727,.37,2.207,'#b7b4a8')
        s.place('Reading seat',x,.213,z,sign*pi*.5)
    return count


def build(s):
    if s.key!='xueyuan':
        return []
    data=read(DATA)
    removed=_retire(s)
    window_counts={b:_block(s.static,b) for b in BLOCKS}
    aligned=_garden(s)
    paths=_paths(s)
    added=_plant(s,paths)
    s.notes.append(dict(section='South dormitories | footprints and circular garden',
                        source='evidence/observed-quads.json',removed=removed,
                        windows=window_counts,retained=aligned,treeInstances=added,
                        entrances='OpenStreetMap indications, unconfirmed after refurbishment'))
    result=[]
    for row in data['views']:
        src=data['sources'][row['source']]
        result.append(dict(id=row['id'],title=row['title'],code='refine-obs-quads-'+row['key'],
                           target=row['target'],eye=row['eye'],fov=row['fov'],aspect=row['aspect'],
                           description=row['description'],url=src['url'],sourceTitle=src['title']))
    return result


def catalog(byid,add,ref,pose):
    data=read(DATA)
    for bid in BLOCKS:
        b=byid[bid]
        info=data['buildings'][bid]
        for key in info['refs']:
            src=data['sources'][key]
            linked=['SITE.XY.OBS-QUADS-'+row['key'].upper() for row in data['views']
                    if row['id']==bid and row['source']==key]
            code=next((k for k in linked if k in b['sourceIds']),'XY.QUADS.'+key.upper())
            ref(code,src['title'],src['url'],src['observation'],src['date'])
            if code not in b['sourceIds']:
                b['sourceIds'].append(code)
        shell=_foot(bid)
        b.update(foot=[dict(shell=[list(x) for x in list(shell.exterior.coords)[:-1]])],
                 bounds=list(shell.bounds),area=round(shell.area,2),
                 level='aerial',geometryUpdated=True,status='轮廓与步道已复核',
                 facade=info['facade'],position=info['position'],limits=info['limits'],
                 latestChange=info['work'])
        b['aliases']=list(dict.fromkeys([*b.get('aliases',[]), *info['aliases']]))
