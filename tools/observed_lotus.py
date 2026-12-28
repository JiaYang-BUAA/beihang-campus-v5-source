"""Xueyuan Green Garden. Small instanced summer stands and cut limestone shelves.

The bridge is built first by observed_xy. Its inlet and the original 102 pond
faces must share one horizontal material for the viewer's reflection camera.
"""
from collections import Counter
from math import atan2, cos, sin, pi, hypot
import numpy as np
from shapely.geometry import Point, Polygon, LineString
from sitekit import ROOT, array, read

WATER = 'lotuswater:#55868b'
SHORE = 'Green Garden stone shelf '
LEAF = 'Green Garden lotus leaf '
BLOOM = 'Green Garden lotus '
REED = 'Green Garden water sedges'
AX = 'https://www.meipian.cn/w0m2mfp'
PH = 'https://www.sohu.com/a/714573140_121124024'
BUAA = 'https://news.buaa.edu.cn/info/1007/53957.htm'


def _water_and_bank(site):
    g = site.static
    prim = site.d['meshes'][0]['primitives']
    i = next(i for i,p in enumerate(prim) if p['material'] == 20)
    v = array(site.d, site.b, prim[i]['attributes']['POSITION'])
    ix = array(site.d, site.b, prim[i]['indices']).reshape(-1,3)
    heights = np.unique(v[:,1])
    assert len(ix) == 102 and len(heights) == 1 and abs(heights[0]-.15) < .00001
    y = float(heights[0])
    assert WATER in g.parts and np.all(np.concatenate(g.parts[WATER])[:,:,1] == heights[0])
    # All legacy water faces have a downward normal. Keep exact coordinates
    # and connectivity, but give the single-sided reflector an upward normal.
    face = v[ix]
    assert (np.cross(face[:,1]-face[:,0],face[:,2]-face[:,0])[:,1] < 0).all()
    g.begin('Green Garden | one planar pond and inlet')
    g.raw(v, ix[:,::-1], WATER)
    count = Counter()

    def original(m, vertices, lo, hi, mid):
        # The pale strip along this pond originally comprised 104 small boxes.
        # Two are already removed at the open mouth of the west inlet.
        mask = ((lo[:,0]>-15) & (hi[:,0]<61) & (lo[:,2]>-320) & (hi[:,2]<-211) &
                (lo[:,1]>.12) & (hi[:,1]<( .37 if m == 0 else .70 )))
        count[m] += int(mask.sum())
        return mask

    site.edit({0,20,44,45,46,47}, original, 'green-garden | original water, rim and oversized pads')
    assert count == {0:1224, 20:102, 44:2556, 45:2976, 46:2892, 47:2976}, count
    # Keep the glTF instance identities. Use the old irregular boulders as
    # submerged course stones with small tips at the base of the stone ledge.
    node = site.d['nodes'][10]
    assert site.d['meshes'][node['mesh']]['primitives'][0]['material'] == 58
    attrs = node['extensions']['EXT_mesh_gpu_instancing']['attributes']
    scales = array(site.d,site.b,attrs['SCALE'])
    shore = array(site.d,site.b,attrs['TRANSLATION'])[:,[0,2]].copy()
    assert len(shore) == 104 and np.allclose(shore[64], (4.8,-231.6))
    site.inst[10][:,1] = y+.037+.027*np.cos(np.arange(len(shore))*2.733)-scales[:,1]
    site.notes.append(dict(section='Green Garden pond surface', oldLeaves=sum(count[j] for j in range(44,48)),
                           removedRimFaces=count[0], originalWaterFaces=102, waterY=y,
                           waterLayer='site-lotuswater', source='evidence/observed-lotus.json'))
    return y, shore


def _shelf(g, variant, rockery=False):
    """Irregular bevels and horizontal beds, wet at the base, warmer on top."""
    rng = np.random.default_rng(197+variant+38*rockery)
    tint = [('#534e45','#777664','#988d78','#b4a891','#c1b6a0'),
            ('#54524b','#6e7064','#8d897c','#aaa798','#c5bca7'),
            ('#454b3d','#676a52','#8c866d','#a79b80','#bbaa91')][variant%3]
    # Off-axis plan edges keep the stones from looking like bevelled boxes.
    outline = np.array([(-1,-.39),(-.74,-.74),(-.28,-.84),(.05,-.74),
                        (.42,-.81),(.9,-.62),(1.03,-.14),(.89,.46),
                        (.51,.76),(.21,.69),(-.21,.86),(-.77,.68),(-1.05,.31)])
    outline += rng.uniform(-.08,.08,outline.shape)
    outline *= [.97, .92] if rockery else [1.18,.91]
    hx = rng.uniform(-.09,.08) if rockery else rng.uniform(-.036,.037)
    hz = rng.uniform(-.086,.071) if rockery else rng.uniform(-.045,.052)
    rings = []
    for i,(y,r) in enumerate([(-.154,.88),(.068,.987),(.154,.92),(.202,1.039),(.327,.967),(.392,.845)]):
        dx = .053*sin(i*1.89+variant)
        xz = outline*r + rng.uniform(-.04,.04,outline.shape)
        xz[:,0] += dx
        h = (y+.014*variant)*(2.02 if rockery else 1.) + xz[:,0]*hx+xz[:,1]*hz
        h += rng.uniform(-.033,.027,len(h))
        ring = np.c_[xz[:,0],h,xz[:,1]]
        rings.append(ring)
    n = len(outline)
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(n):
            k = (i+1)%n
            light = [0,1,1,2,3][j]
            if rockery and j < 2:
                light += 1
            if j in (1,3) and (i+variant)%4 == 2:
                light += 1
            g.quad(a[i],b[i],b[k],a[k],tint[light])
    top = rings[-1]
    middle = [top[:,0].mean(),top[:,1].mean()+.024,top[:,2].mean()]
    for i in range(n):
        g.raw([middle,top[(i+1)%n],top[i]], [(0,1,2)], tint[3 if (i+variant)%4==1 else 4])


def _shore(site, y, shore):
    for k in range(3):
        site.kit(SHORE+str(k), lambda g, v=k: _shelf(g,v))
    for k in range(2):
        site.kit(SHORE+'crag'+str(k), lambda g, v=k: _shelf(g,v,True))
    g = site.static
    g.begin('Green Garden | wet stone edge')
    rng = np.random.default_rng(694)
    # The two shore segments flanking station 64 now belong to the open inlet.
    # Run the ledge to each spring but leave the view through the arch clear.
    for i,(a,b) in enumerate(zip(shore,np.roll(shore,-1,axis=0))):
        if i in (63,64):
            continue
        dx,dz = b-a
        length = hypot(dx,dz)
        n = np.array([-dz,dx])/length
        p,q = a-n*.644,b-n*.644
        g.quad((a[0],y-.07,a[1]),(a[0],y+.101,a[1]),(b[0],y+.101,b[1]),(b[0],y-.07,b[1]),'#55564a')
        g.quad((a[0],y+.101,a[1]),(p[0],y+.101,p[1]),(q[0],y+.101,q[1]),(b[0],y+.101,b[1]),'#877e6c')
        pieces = max(1,round(length/1.94))
        for j in range(pieces):
            along = (j+.5+rng.uniform(-.065,.065))/pieces
            x,z = a+along*(b-a)+n*rng.uniform(-.24,-.028)
            h = y+rng.uniform(-.09,.058)
            r = min(1.26,max(.76,length/pieces*.507))
            angle = atan2(dz,dx)+rng.uniform(-.157,.152)
            site.place(SHORE+str((i+j)%3),x,h,z,angle,r)
            if i in (60,61,62,65,66,67,68) or (i+3*j)%9 == 0:
                # A second, inset shelf above a wet shadow gap.
                site.place(SHORE+str((i+j+1)%3),x-.181*n[0],h+.273*r,z-.181*n[1],
                           angle+.15,.785*r)
    # The high outcrop in the bridge photograph rises behind its south end.
    # The direction of the cascade in the separate detail photo is uncertain.
    for tier, stations in enumerate([
        [-225.8,-224.2,-222.69,-221.3,-219.85],[-225.3,-223.8,-222.08,-220.48],
        [-224.75,-223.33,-221.96,-220.68],[-224.0,-222.52,-221.27],[-223.33,-221.89],[-222.61]
    ]):
        for i,z in enumerate(stations):
            x = .38-.183*tier + rng.uniform(-.18,.25)
            site.place(SHORE+'crag'+str((tier+i)%2),x,.112+tier*.642,z,
                       1.57+rng.uniform(-.27,.27),rng.uniform(.95,1.126))
    # Small buttresses on the return side break the vertical silhouette.
    for i,z in enumerate((-224.75,-223.22,-221.74)):
        site.place(SHORE+'crag'+str(i%2),-1.19,.165,z,1.2+.33*i,1.06)
        site.place(SHORE+str(i%3),1.39,.126,z,1.57+.13*i,.92)


def _leaf(g, variant):
    # Raised peltate leaves with the petiole terminating at the central dimple.
    # Staggered edges and a tilted midrib distinguish a young, upright leaf
    # from a mature nearly horizontal one. The outline stays uncut.
    radius,h,tilt,lift,base,mid,edge,rib = [
        (.334,.338,.146,.097,'#426e43','#548245','#679456','#8dab62'),
        (.296,.689,.664,.158,'#416837','#507b32','#628b3a','#859e51'),
        (.357,.548,-.268,.123,'#3e774c','#4e8652','#6a9c61','#91b372'),
        (.315,.263,.05,.077,'#3a6943','#507f4c','#619053','#88a461'),
        (.315,.703,.459,.132,'#426f36','#54843a','#69954a','#89ad62')
    ][variant]
    close = variant < 3
    n = 40 if close else 20
    center = np.array([.068*sin(variant+1),h,.064*cos(variant+.93)])
    stem = [.023,-.077,0.]
    if close:
        elbow = .44*center + [-.024,0,.026]
        g.pipe(stem,elbow,.011,'#647b3a',5)
        g.pipe(elbow,center,.0095,'#788940',5)
    else:
        g.pipe(stem,center,.011,'#5f7939',4)
    def vertex(i,r):
        a = 2*pi*i/n
        w = .045*sin(3*a+variant)+.036*cos(5*a-variant)
        x = radius*r*(1+w*r)*cos(a)
        z = radius*r*(.958+.072*cos(2*a+variant))*(1+w*r)*sin(a)
        u = lift*(r**1.35)+.032*(r**3)*sin(5*a+.3*variant)+.014*(r**2)*cos(3*a)
        return center+[x*cos(tilt)-u*sin(tilt),x*sin(tilt)+u*cos(tilt),z]
    rings = [[vertex(i,r) for i in range(n)] for r in ((.19,.45,.7,.867,1.) if close else (.34,.73,1.))]
    finish='skin:'+mid
    for i in range(n):
        k = (i+1)%n
        g.raw([center,rings[0][k],rings[0][i]], [(0,1,2)],finish)
        for j,(a,b) in enumerate(zip(rings,rings[1:])):
            g.quad(a[i],a[k],b[k],b[i],finish)
        if close and i%4 == 0:
            # Separate tapered strips on both surfaces follow each fold,
            # including the paler underside visible at the waterline.
            a = 2*pi*i/n
            across = np.array([-sin(a)*cos(tilt),-sin(a)*sin(tilt),cos(a)])
            for side in (1,-1):
                raised = np.array([-sin(tilt),cos(tilt),0])*.0031*side
                points = [center+raised,*(row[i]+raised for row in rings)]
                c = rib if side == 1 else '#385c30'
                for j,(a0,b0) in enumerate(zip(points,points[1:])):
                    w = (.00325-j*.0006)*across
                    g.quad(a0-w,a0+w,b0+.66*w,b0-.66*w,c)
    if close:
        g.orb(*center,.017,.011,.016,'#95ab57',6,3)


def _petal(g, center, a, reach, height, width, tone, opening, seed):
    """A cupped, pointed blade, folded along the central ridge."""
    u = np.array([cos(a),0,sin(a)])
    v = np.array([-sin(a),0,cos(a)])
    top = center + reach*u + [0,height,0]
    base = center + .011*u
    # Rounded, slightly cupped petals. Taper the tips, curving both sides
    # back towards the stamen. No flat cut-out or camera-facing geometry.
    prior=None
    for j,(t,spread) in enumerate(((.18,.48),(.38,.86),(.56,1.),(.76,.84),(.921,.39))):
        midheight=height*t
        out=reach*(t*(1.06-.06*t))+.024*(1-opening)*sin(pi*t)
        c=center+u*(.011*(1-t)+out)+[0,midheight,0]
        row=[c+v*width*k*spread+u*(.005*(1-k*k)*sin(t*pi))+
             [0,(.006*k*k-.004*opening)*sin(t*pi),0] for k in (-1.,-.5,0.,.5,1.)]
        col='skin:'+tone[0 if j==0 else 1 if j<4 else 2]
        for i in range(4):
            if prior is None:g.raw([base,row[i],row[i+1]],[(0,1,2)],col)
            else:g.quad(prior[i],row[i],row[i+1],prior[i+1],col)
        prior=row
    for i in range(4):g.raw([prior[i],top,prior[i+1]],[(0,1,2)],'skin:'+tone[2])


def _flower(g, state):
    h = [1.02,.914,.885,.836][state]
    center = np.array([.037,h,-.038])
    elbow = np.array([.039,.6*h,.019])
    g.pipe([0,-.079,0],elbow,.0102,'#567833',5)
    g.pipe(elbow,center,.009,'#7d9248',5)
    if state == 3:
        # Seed head after the petals have fallen. A tapered cup and recessed seeds.
        pts = []
        for y,r in [(-.021,.013),(.038,.045),(.046,.042)]:
            pts.append([center+[r*cos(a),y,r*sin(a)]for a in np.arange(10)*pi/5])
        for k in range(10):
            g.quad(pts[0][k-1],pts[1][k-1],pts[1][k],pts[0][k],'#719239')
            g.quad(pts[1][k-1],pts[2][k-1],pts[2][k],pts[1][k],'#96ac4a')
        g.disk(center[0],center[2],.042,h+.046,'#adba5d',10)
        for a in np.arange(6)*pi/3:
            g.disk(center[0]+.024*cos(a),center[2]+.024*sin(a),.0054,h+.0478,'#50682c',5)
        return
    if state == 2:
        # The closed bud is pink at the tip with green outer sepals.
        for i in range(7):
            a = i*2*pi/7
            _petal(g,center,a,.004,.137+.006*cos(a),.014,
                   ('#c88877','#d68b96','#ed91ab'),0.,i)
        for i in range(5):
            _petal(g,center,i*2*pi/5+.4,.024,.089,.021,
                   ('#5b7433','#86984b','#b8a563'),.02,i)
        return
    wide = state == 0
    tones = [('#f4bfbe','#e790aa','#d56c96'),
             ('#f9d5c8','#f4b7c8','#e68aaa'),
             ('#ffebda','#f5cfd0','#f1a0b9')]
    for j,(n,reach,height,w) in enumerate([(8,.116,.042,.038),(7,.087,.078,.033),(5,.052,.091,.024)]):
        for i in range(n):
            a = i*2*pi/n+.71*j+.021*sin(i*1.75)
            r = reach*(1.+.075*cos(3*a))*(1. if wide else .68)
            b = height*(1.+.09*sin(5*a))+(0 if wide else .045)
            _petal(g,center+[0,.005*j,0],a,r,b,w*(1. if wide else .86),
                   tones[j],1. if wide else .54,i)
    g.orb(*list(center+[0,.046,0]),.029,.021,.029,'#d9a53b',9,3)
    for i in range(9):
        a = i*2*pi/9
        q = center+[.029*cos(a),.024,.029*sin(a)]
        tip = q+[.007*cos(a),.043+.007*sin(5*a),.007*sin(a)]
        g.raw([q+[-.005,0,0],q+[.005,0,0],tip],[(0,1,2)],'#eaba4c')
    g.disk(center[0],center[2],.016,h+.0667,'#e0c16c',9)


def _sedges(g):
    # The flat, tapering blades in the university's duck photograph.
    for j in range(16):
        a = j*2.399963
        u,v = np.array([cos(a),0,sin(a)]),np.array([-sin(a),0,cos(a)])
        r = (j/16)**.5
        p = u*(.131*r)-[0,.08,0]
        h = .78-.21*r+.13*cos(3.71*j)
        q = p+u*(.073*r)+[0,h*.62,0]
        t = p+u*(.32*r)+[0,h,0]
        w = v*.031
        g.quad(p-w,p+w,q+w*.74,q-w*.74,['#426e38','#5a823a','#637f40'][j%3])
        g.raw([q-w*.74,q+w*.74,t],[(0,1,2)],['#829744','#739346','#689047'][j%3])


def _stands(site, y, shore, plan):
    for i in range(5):
        site.kit(LEAF+str(i),lambda g, v=i:_leaf(g,v))
    for i,tag in enumerate(('open','half','bud','fruit')):
        site.kit(BLOOM+tag,lambda g,v=i:_flower(g,v))
    site.kit(REED,_sedges)
    rng = np.random.default_rng(331402)
    interior = Polygon(shore).buffer(-1.13)
    axis = LineString([(3.04,-231.66),(27.3,-237.73)])
    hero = [(13.06,-230.92,'open',1.),(12.812,-231.419,'half',1.084),
            (13.294,-230.462,'bud',1.116),(12.66,-230.48,'fruit',1.142)]
    shots = [(15.13,-231.37),(19.22,-235.71),(22.16,-235.09)]
    screen = LineString([shots[0],hero[0][:2]])
    for x,z,kind,r in hero:
        site.place(BLOOM+kind,x,y,z,0,r)
    flowers = [(x,z) for x,z,tag,r in hero]
    used = {}
    for n,(xc,zc,rx,rz,target,azimuth) in enumerate(plan):
        count = 0
        blooms = 0
        detailed = n < 2
        spacing = .324 if detailed else .385
        # Keep a discontinuous margin around the rock ledges. A broad channel
        # through the bridge stays open for a view of the reflected arch.
        for attempt in range(target*14):
            if count == target:
                break
            t = rng.random()*2*pi
            extent = rng.random()**.53*(.97+.076*sin(3*t)+.084*cos(t*5+n))
            u,v = rx*extent*cos(t), rz*extent*sin(t)
            x = xc+u*cos(azimuth)-v*sin(azimuth)
            z = zc+v*cos(azimuth)+u*sin(azimuth)
            p = Point(x,z)
            if not interior.contains(p) or p.distance(axis)<1.74:
                continue
            if any(hypot(x-a,z-b)<.56 for a,b in shots):
                continue
            ix,iz = int(np.floor(x/.48)),int(np.floor(z/.48))
            nearby = [pt for a in range(ix-1,ix+2) for b in range(iz-1,iz+2)
                      for pt in used.get((a,b),())]
            if any(hypot(x-a,z-b)<spacing for a,b in nearby):
                continue
            if any(hypot(x-a,z-b)<.218 for a,b in flowers):
                continue
            used.setdefault((ix,iz),[]).append((x,z))
            count += 1
            if (n and blooms < 1+target//18 and rng.random()<.071 and extent<.91
                    and not any(hypot(x-a,z-b)<.635 for a,b in flowers)):
                state = ['open','bud','half','open','fruit','half','bud'][(n+blooms)%7]
                site.place(BLOOM+state,x,y,z,t,rng.uniform(.941,1.21))
                flowers.append((x,z))
                blooms += 1
            else:
                variant = int(rng.integers(0,3)) if detailed else (3 if rng.random()<.48 else 4)
                scale = rng.uniform(.782,1.175)
                if p.distance(screen)<.429:
                    variant,scale = 0,min(scale,.947)
                site.place(LEAF+str(variant),x,y,z,t,scale)
    # Thin stands of emergent vegetation. No blanket fringe around all the
    # masonry, as the photographs show exposed horizontal ledges by the bridge.
    for n in [8,19,31,42,54,58,70,76,83,97]:
        a,b,c = shore[n:n+3]
        path = LineString((a,b,c))
        for j in range(8):
            d = (.049+j*.122)*path.length
            p,q = path.interpolate(d),path.interpolate(d+.1)
            az = atan2(q.y-p.y,q.x-p.x)
            delta = rng.uniform(.822,1.253)
            x,z = p.x-delta*sin(az),p.y+delta*cos(az)
            site.place(REED,x,y,z,rng.uniform(0,2*pi),rng.uniform(.71,1.309))
    counts = {k:len(v) for k,v in site.places.items() if k.startswith((BLOOM,SHORE,REED))}
    assert len(flowers) >= 24 and len(used)>320, (len(flowers),len(used))
    site.notes.append(dict(section='Green Garden | midsummer planting',instances=counts,
                           flowersAndSeedHeads=len(flowers),source='evidence/observed-lotus.json'))


def build(site):
    if site.key != 'xueyuan':
        return []
    plan = read(ROOT/'evidence'/'observed-lotus.json')['stands']
    y,shore = _water_and_bank(site)
    _shore(site,y,shore)
    _stands(site,y,shore,plan)
    return []


def catalog(byid,ref,pose):
    # Green Garden is added after the initial close-up pass in site_catalog.
    b = byid['XY-GREEN']
    ref('XY.LOTUS.SUMMER','北航校友影集 · 夏天的北航荷花池',AX,
        '第四组实拍中，粉色花朵、尖花苞和绿色莲蓬露出高低不一的叶面。部分叶片向上翻卷，叶脉从叶柄处向外展开。','校友影集')
    ref('XY.LOTUS.LEDGE','新生攻略 · 绿园与荷花池',PH,
        '石桥两端可见层叠的石岸。面向拱桥，左侧有较高的假山，岸边水草成簇。','2023')
    ref('XY.LOTUS.SEDGES','北航新闻网 · 大美北航',BUAA,
        '绿园水鸟实拍可见贴近水面的石层与后方成丛的细长挺水叶片。','2021-05-10')
    b['sourceIds'] = list(dict.fromkeys([*b['sourceIds'],'XY.LOTUS.SUMMER','XY.LOTUS.LEDGE','XY.LOTUS.SEDGES']))
    b['aliases'] = list(dict.fromkeys([*b['aliases'],'绿园荷花','荷塘','荷花池假山']))
    b['near'].extend([
        pose('近看荷花与莲蓬',[13.076,1.138,-230.955],[15.13,1.81,-231.37],42,1.29,'refine-obs-xy-petals'),
        pose('临水望桥与叠石',[2.95,1.32,-229.72],[22.16,1.65,-235.09],43,1.32,'refine-obs-xy-pond'),
    ])
    b['fieldNotes'].extend([
        ['近看荷花与莲蓬','浅粉花瓣围着金黄色花心。同一片荷叶间还可以找到细尖的花苞和小莲蓬。'],
        ['临水望桥与叠石','从水面看白色石桥，桥左侧有假山。桥下和岸边的石头露出一层层深浅不一的断面。']
    ])
    b['limits'] += '荷花取盛夏景象，花叶分布、水草和岸石位置为示意。'
