"""East ceremonial axis and Green Garden, Xueyuan. Evidence in observed-xy.json.

The original sign outlines are part of the surveyed GLB. Reuse its actual indexed
faces, rather than approximating the writing a second time or applying a decal.
"""
import math
from collections import Counter
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from sitekit import ROOT, array, parts, read, tri

C = -279.6
BADGE = 450.35
FLAG = 408.25
STONE = 487.72
GARDEN = (3.04, -231.66)
AXIS = 'https://zwb.buaa.edu.cn/info/1368/3986.htm'
STEPS = 'https://zwb.buaa.edu.cn/info/1244/3982.htm'
ARCH = 'https://xinwen.bjd.com.cn/content/s6aed3ea0e4b0e42f8f028a56.html'
# [minX, maxX, minZ, maxZ, minY, maxY] in the immutable lite mesh.
BOUNDS = {
    'margins': (393.59, 500.41, C-19, C+19, .40, .48),
    'grass': (398.39, 489.61, C-7.81, C+7.81, .32, .48),
    'pole': (396.5, 400.64, -282.31, -276.02, .38, 16.84),
    'disc': (456.25, 471.15, -287.05, -272.15, .45, .69),
    'inscription': (485.76, 489.68, -287.2, -272.0, .44, 3.26),
    'bank': (4.285, 5.837, -233.575, -229.72, .24, .353),
}


def _inside(lo, hi, key):
    x, X, z, Z, y, Y = BOUNDS[key]
    return ((lo[:,0] > x) & (hi[:,0] < X) & (lo[:,1] > y) &
            (hi[:,1] < Y) & (lo[:,2] > z) & (hi[:,2] < Z))


def _finish(rgb):
    a = np.asarray(rgb[:3], dtype=float) / 255.
    srgb = np.where(a <= .0031308, 12.92*a, 1.055*a**(1/2.4)-.055)
    return '#' + bytes(np.rint(255*srgb).astype('u1')).hex()


def _surveyed_objects(site):
    g = site.static
    g.begin('Xueyuan | registered crest, inscription and flag')
    # Keep the source vertex buffers unchanged. Only the precise index subsets
    # selected in this pass are transformed and emitted in the new site mesh.
    primitives = site.d['meshes'][0]['primitives']
    before = {i: site.cache[i][2].copy() for i, p in enumerate(primitives)
              if p['material'] in (59, 64) and i in site.cache}
    count = Counter()

    def select(m, v, lo, hi, mid):
        if m == 0:
            masks = {'margins': _inside(lo, hi, 'margins'), 'bank': _inside(lo, hi, 'bank')}
        elif m == 11:
            masks = {'grass': _inside(lo, hi, 'grass')}
        elif m == 64:
            masks = {'gold': _inside(lo, hi, 'inscription')}
        else:
            masks = {k: _inside(lo, hi, k) for k in ('pole', 'disc', 'inscription')}
            masks['plates'] = ((lo[:,0] > 371.761) & (hi[:,0] < 371.86) &
                               (lo[:,1] > 3.84) & (hi[:,1] < 4.8) &
                               (abs(abs(mid[:,2] - C) - 1.95) < .18))
        for k, values in masks.items():
            count[k] += int(values.sum())
        return np.logical_or.reduce(list(masks.values()))

    site.edit({0, 11, 59, 64}, select, 'observed-xy-axis-and-green-inlet')
    assert count == dict(margins=48, grass=12, pole=900, disc=4525,
                         inscription=3484, gold=1098, plates=48, bank=24), count
    for i, p in enumerate(primitives):
        m = p['material']
        if m not in (59, 64):
            continue
        pos, ix, keep = site.cache[i]
        selected = ix[before.get(i, True) & ~keep]
        if not len(selected):
            continue
        rgb = array(site.d, site.b, p['attributes']['COLOR_0'])[selected[:,0], :3]
        v = pos[selected]
        l, h = v.min(1), v.max(1)
        for key, anchor, center, scale in [
            ('disc', (463.7, .594, C), (BADGE, .433, C), (.463, .50, .463)),
            ('inscription', (STONE, .455, C), (STONE, .455, C), (.72, .78, .68)),
            ('pole', (398.58, 0, C), (FLAG, 0, C), (1., 1., 1.)),
        ]:
            pick = _inside(l, h, key)
            for c in np.unique(rgb[pick], axis=0):
                # Replace the boxy pedestal and solid rectangular cloth below.
                if key == 'pole' and tuple(c) in [(121,122,119), (127,8,5)]:
                    continue
                piece = v[pick & (rgb == c).all(1)]
                points = (piece.reshape(-1, 3) - anchor) * scale + center
                color = _finish(c)
                if m == 64:
                    color = 'steel:#d7a950'
                if key == 'pole' and tuple(c) == (127,141,139):
                    color = 'steel:#c2caca'
                g.raw(points, np.arange(len(points)).reshape(-1,3), color)
    site.notes.append(dict(section='Xueyuan historic axis survey', removed=dict(count),
                           badgeX=BADGE, poleX=FLAG, mottoX=STONE,
                           source='evidence/observed-xy.json'))


def _flag(g):
    # The flag is flat at the hoist, where the original five stars are attached.
    # The fly curls away from the pole. Vary elevation at the same stations so
    # both faces, the lower hem and the folds share the exact same edge.
    x = FLAG
    folds = [(.031, .066, 0.), (1.39, .066, 0.), (1.7, .144, -.03),
             (2.03, .18, -.06), (2.31, .099, -.083), (2.65, -.054, -.085),
             (2.91, -.073, -.11), (3.21, .019, -.132), (3.541, .171, -.13)]
    rows = []
    for u, off, drop in folds:
        rows.append([(x+off+dx, y+drop, C+u)
                     for dx, y in [(-.025,14.012),(.025,14.012),(.025,16.30),(-.025,16.30)]])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            g.quad(a[i-1], a[i], b[i], b[i-1], '#c82b22')
    g.quad(*rows[0], '#b72823')
    g.quad(*rows[-1][::-1], '#b72823')
    # Photographs 24–26 show two nosings, a continuous centre stripe
    # and a returned granite seat wall with stepped geometric end caps.
    for i,(back,front,y) in enumerate(((x+1.886,x-1.936,.556),(x+1.836,x-1.547,.722))):
        g.box((back+front)*.5,(y+.356)/2,C,back-front,y-.356,5.972,'stone:#d2d0c9')
        g.box(front+.032,y-.019,C,.109,.055,5.987,'#dcdad1')
        g.box(front+.008,y-.094,C,.038,.042,5.966,'#706e65')
        g.flat(front+.081,C,.069,5.96,y+.009,'#b5b3aa')
        for k in (-1,1):
            g.flat(front+.184,C+k*1.148,.385,.021,y+.007,'#938f87')
        g.box(front-.034,y-.078,C,.022,.146,.537,'steel:#635449')
        length=(.397 if not i else 3.361)
        g.flat(front+length/2,C,length,.557,y+.013,'steel:#776757')
        g.flat(front+length/2,C,length,.067,y+.019,'#c1d2c8')
    for u in (-.638,.18,1.021):
        for k in (-1,1):
            g.flat(x+u,C+k*1.62,.016,2.642,.731,'#a6a292')
    for k in (-1,1):
        g.flat(x+.112,C+k*1.783,3.33,.012,.729,'#a6a292')
        z=C+k*3.161
        g.box(x,.712,z,3.885,.704,.366,'stone:#b4afa2')
        g.box(x,1.094,z,3.912,.079,.386,'stone:#d2d1cc')
        g.box(x-.047,.636,C+k*2.983,3.46,.093,.062,'#6a645e')
        # Nested right angles incised at the ends of the side walls.
        end=x-1.958
        g.box(end,.668,z,.056,.571,.34,'#c4bdae')
        for j in range(4):
            w=.068+j*.068
            y=.489+j*.101
            u=z-k*.146
            g.box(end-.033,y,u+k*w*.5,.013,.018,w,'#867f73')
            g.box(end-.033,(.396+y)/2,u+k*w,.013,y-.396,.015,'#867f73')
    g.box(x+1.796,.73,C,.311,.66,5.986,'stone:#afa99d')
    g.box(x+1.796,1.086,C,.343,.097,5.979,'stone:#d2d1ca')
    g.post(x,C,.723,.786,.326,'steel:#494e4a',24)
    g.post(x,C,.783,.817,.296,'steel:#a3aaa3',24)
    g.post(x,C,.814,1.136,.178,'steel:#888376',16)
    for j in range(6):
        a=j*math.pi/3
        g.post(x+.249*math.cos(a),C+.249*math.sin(a),.811,.842,.017,'#65665e',6)


def _motto(g):
    # Preserve the stone's top bevel and sloped face. The narrow light trough
    # sits on its lower sill, below the signature.
    for k in range(-3, 4):
        z = C+k*1.311
        g.box(STONE+.951, .879, z, .176, .075, 1.278, 'steel:#596a70')
        g.box(STONE+.933, .919, z, .089, .018, 1.219, '#c1c9c0')
    for k in (-3, -2, -1, 1, 2, 3):
        z = C+k*1.34
        g.box(STONE+1.385, .615, z, .012, .282, .018, '#9e9b90')


def _avenue(g):
    g.begin('Xueyuan | avenue paving and paired lawns')
    lo, hi = 377.81, 500.4
    west, east = 406.31, 493.5
    # The aerial shows a clear stone crossing in the middle of the lawns.
    # A single gap-shaped outline avoids a lawn hidden beneath the badge.
    beds = [(west, BADGE-4.55), (BADGE+4.55, east)]
    for i, (u, v) in enumerate(beds):
        bed = box(u, C-5.955, v, C+5.955)
        if i == 0:
            bed = bed.difference(box(u-.1, C-3.386, FLAG+1.982, C+3.386))
        else:
            bed = bed.difference(box(STONE-1.367, C-5.108, STONE+1.367, C+5.108))
        g.poly(bed, .458, 'lawn:#679048', .11)
        # Narrow light channels and the two flush metal reveals beside them.
        for end in (-1, 1):
            edge = (u if end < 0 else v)
            if edge == west:
                for sign in (-1, 1):
                    g.box(edge-.048, .401, C+sign*4.67, .096, .10, 2.573, '#adab9d')
            else:
                g.box(edge+end*.048, .401, C, .096, .10, 11.91, '#adab9d')
    # Distinct longitudinal bands of pale stone and warm grey projection bays.
    g.tile((lo, C-6.12, west, C+6.12), .381, 'stone:#c8c2b8')
    g.tile((east, C-6.12, hi, C+6.12), .381, 'stone:#c8c2b8')
    g.tile((BADGE-4.55, C-6.12, BADGE+4.55, C+6.12), .381, 'stone:#bcb6aa')
    for u, v in [(lo, west), (BADGE-4.55, BADGE+4.55), (east, hi)]:
        for x in np.arange(u+.81, v-.07, .81):
            g.flat(x, C, .017, 12.20, .392, '#b3afa6')
        for j in range(-4, 5):
            g.flat((u+v)/2, C+j*1.31, v-u, .023, .399, '#afa99c')
    for sign in (-1, 1):
        z = C+sign*9.73
        g.flat((hi+lo)/2, z, hi-lo, 7.22, .381, 'stone:#c1baaf')
        for q in range(-3, 4):
            g.flat((hi+lo)/2, z+q, hi-lo, .023, .392, '#aaa598')
        # Bays between the pairs of flush lights remain unpainted in daylight.
        for j, x in enumerate(np.linspace(lo, hi, 39)[1:-1]):
            g.flat(x, z, .026, 7.22, .398, '#a5a394')
        for x in np.linspace(west, east, 15):
            g.flat(x, z, .196, 6.81, .405, '#a0978a')
            for k in (-1, 1):
                h = z+k*3.09
                g.flat(x, h, .269, .241, .415, '#666b65')
                g.flat(x, h, .162, .135, .426, '#e9e5cc')
        for r, length, finish in [(6.039,.168,'#68685c'), (13.46,.239,'#938f85')]:
            g.box((west+east)/2, .397, C+sign*r, east-west, .079, length, finish)
        g.flat((west+east)/2, C+sign*6.036, east-west, .064, .446, '#e6dfbf')
        # Match the tree wells to the paired plane-tree instances already on site.
        for j in range(13):
            x = 397.+8.12*j
            z = C+sign*16.03
            g.flat(x, z, 1.76, 1.477, .374, '#766d54')
            g.border(x, z, 1.81, 1.524, .394, .109, '#a8a397')
            g.arc(x, z, .535, .386, .087, '#5f6353', n=16)
        # The two light poles visible outside the rows of paving in the photo
        # stand between trunks, clear of the lateral pedestrian strip.
        for j in (1, 3, 5, 7, 9, 11):
            x = 401.06+j*8.12
            z = C+sign*13.814
            g.box(x, .521, z, .403, .36, .397, '#746e60')
            g.box(x, 3.391, z, .171, 5.449, .182, 'steel:#444d4c')
            g.box(x, 6.037, z-sign*.424, .17, .171, 1.047, 'steel:#444d4c')
            g.box(x, 5.927, z-sign*.741, .131, .064, .377, '#cfd4c5')
    g.flat((lo+west)/2, C, west-lo, .556, .411, '#777972')
    g.flat((lo+west)/2, C, west-lo, .057, .425, '#ede6c5')
    for x in [384.7, 391.8, 398.9]:
        g.flat(x, C, .137, 26.68, .406, '#999286')
    _motto(g)
    _flag(g)


def _entrance(site):
    g=site.static
    g.begin('Xueyuan | entrance plaque and hedge flanks')
    # The renovation photo shows one dark vertical tablet on the pier just
    # left of the centre aisle, from the visitor's viewpoint facing west.
    z = C+1.95
    g.box(371.79, 4.339, z, .078, 1.512, .423, 'steel:#453f3b')
    g.box(371.835, 4.339, z, .019, 1.466, .385, '#60544b')
    for t in (-1, 1):
        g.box(371.849, 4.339, z+t*.179, .014, 1.439, .008, '#bdac8f')
    for y in (3.633, 5.045):
        g.box(371.849, y, z, .014, .012, .349, '#bdac8f')
    g.pipe((371.841,4.84,z), (371.86,4.84,z), .133, '#c8b798', 16)
    g.pipe((371.859,4.84,z), (371.87,4.84,z), .111, '#524e47', 16)
    for t in (-1, 1):
        g.beam((371.88,4.877,z+t*.086), (371.88,4.845,z), .018,.028,'#ded3b6')
        g.beam((371.88,4.815,z+t*.069), (371.88,4.805,z), .023,.015,'#ded3b6')
    for text, y in [('主', 4.408), ('楼', 3.962)]:
        g.label(text, (371.863, y, z), .25, '#e4d5b4', 'east')
    # Tightly clipped front edges are darker than the rows behind. Keep the
    # steps, stone balusters, glazed doors and the original red roof lettering.
    for side in (-1, 1):
        for j in range(12):
            z = C+side*(15.454+.462*j)
            x = 377.331+.044*math.sin(j*2.1)
            y = .945+.032*math.cos(2.68*j)
            site.place('Privet',x,y-.453,z,1.941*j,1.55+.081*math.sin(j))
            if j%2==1:
                site.place('Privet',x+.341,y-.232,z,1.116*j,1.153+.049*math.cos(j))


def _clip_walk(g, opening):
    """Cut a true inlet through the old paving, including vertical curb faces."""
    lo, left, hi, right = opening.bounds
    removed = 0
    for color in ('walk:#d4c3a7', '#cdc6b8', '#afa492'):
        old = g.parts.get(color, [])
        out = []
        for mesh in old:
            lower, upper = mesh.min(axis=1), mesh.max(axis=1)
            candidates = ((lower[:,0] < hi) & (upper[:,0] > lo) &
                          (lower[:,2] < right) & (upper[:,2] > left) & (upper[:,1] < .27))
            if not candidates.any():
                out.append(mesh)
                continue
            pieces = []
            for face in mesh[candidates]:
                xy = face[:,[0,2]].astype(float)
                horizontal = np.ptp(face[:,1]) < 1e-6
                if horizontal:
                    source = Polygon(xy)
                    if not source.intersects(opening):
                        pieces.append(face[None])
                        continue
                    rest = source.difference(opening)
                else:
                    # The edge triangles only have two unique plan points.
                    # Work in distance along that edge and world elevation.
                    two = np.unique(xy, axis=0)
                    if len(two) != 2 or not LineString(two).intersects(opening):
                        pieces.append(face[None])
                        continue
                    a, b = two
                    delta = b-a
                    u = delta/(delta@delta)
                    rest = Polygon(np.c_[(xy-a)@u, face[:,1]])
                    cut = LineString(two).intersection(opening)
                    for segment in getattr(cut, 'geoms', [cut]):
                        if segment.geom_type != 'LineString':
                            continue
                        t = (np.asarray(segment.coords)-a)@u
                        rest = rest.difference(box(t.min(), -1, t.max(), 1))
                removed += 1
                normal = np.cross(face[1]-face[0], face[2]-face[0])
                for polygon in parts(rest):
                    q, indices = tri(polygon)
                    if horizontal:
                        pos = np.c_[q[:,0], np.full(len(q),face[0,1]), q[:,1]]
                    else:
                        p = a+q[:,:1]*delta
                        pos = np.c_[p[:,0],q[:,1],p[:,1]]
                    t = pos[indices].astype('f')
                    dot = np.cross(t[:,1]-t[:,0], t[:,2]-t[:,0])@normal
                    t[dot < 0] = t[dot < 0, ::-1]
                    pieces.append(t[np.abs(dot) > 1.e-12])
            out.append(np.concatenate([mesh[~candidates], *pieces]))
        # Only the old, warm-beige Green Garden path layer intersects the cut.
        g.stats['Green Garden | paths'] += sum(map(len, out))-sum(map(len, old))
        g.parts[color] = out
    assert removed > 0, 'Missing Green Garden shore path'
    return removed


def _inlet(site):
    g = site.static
    # Keep the exact projected edge of the existing lake for a watertight join.
    p = next(p for p in site.d['meshes'][0]['primitives'] if p['material'] == 20)
    pos = array(site.d, site.b, p['attributes']['POSITION'])
    mask = ((pos[:,0] > 4.6) & (pos[:,0] < 5.5) &
            (pos[:,2] > -233.55) & (pos[:,2] < -229.8))
    edge = np.unique(pos[mask][:,[0,2]], axis=0)
    assert len(edge) == 3
    lake = float(pos[mask][0,1])
    # The short western lobe appears on the official plan. Its ends are only
    # approximate at this map scale. Do not extend it into the adjacent path.
    bank = [(1.77,-229.83),(-1.88,-230.08),(-4.04,-229.86),(-6.91,-228.67),
            (-9.06,-228.96),(-10.68,-229.79),(-11.46,-231.01),(-11.26,-232.56),
            (-9.86,-234.2),(-8.24,-235.04),(-6.47,-235.09),(-3.72,-234.25),
            (-.97,-233.62),(1.07,-233.46)]
    inlet = Polygon([*edge, *bank])
    assert inlet.is_valid
    trimmed = _clip_walk(g, inlet)
    g.begin('Green Garden | rock-edged inlet')
    # The lake reflection needs only the horizontal surface. The submerged
    # sides and foundations are part of the stone bank in observed_lotus.
    g.poly(inlet, lake, 'lotuswater:#55868b')
    site.protect(inlet, 'Green Garden side pool', .46)
    # One boulder occupied the old closed bank, right in the open arch.
    stones = site.inst[10]
    old = np.flatnonzero(np.linalg.norm(stones[:,[0,2]]-[4.8,-231.6],axis=1) < .01)
    assert len(old) == 1
    stones[old[0]] = (-8.08, .35, -235.27)
    for name in ('Tuft', 'Low path light', 'Reading seat'):
        rows = site.places.get(name, [])
        stayed = [v for v in rows if not inlet.buffer(.19).intersects(Point(v[0],v[2]))]
        if len(stayed) != len(rows):
            site.counts[name] -= len(rows)-len(stayed)
            site.places[name] = stayed
    # Layered, angular horizontal slabs show through the opening in the photo.
    rng = np.random.default_rng(4809)
    colors = ['#9e9481', '#aa9f8b', '#978976', '#b6a88e', '#aea38f']
    def slab(x, y, z, r, height, w, angle, color):
        ring = np.arange(7)*(2*math.pi/7) + rng.uniform(-.09, .09, 7)
        scale = rng.uniform(.83, 1.10, 7)
        a = r*np.cos(ring)*scale
        b = w*np.sin(ring)*scale
        p = a*math.cos(angle) - b*math.sin(angle)
        q = a*math.sin(angle) + b*math.cos(angle)
        low = np.c_[x+p*.89, y+rng.uniform(-.038,.02,7), z+q*.89]
        mid = np.c_[x+p, y+height*.69+rng.uniform(-.043,.024,7), z+q]
        top = np.c_[x+p*.80, y+height+rng.uniform(-.035,.021,7), z+q*.82]
        verts = np.vstack([low, mid, top, [x,y+height+.017,z]])
        faces = []
        for k in range(7):
            n = (k+1)%7
            for j in (0, 7):
                faces.extend([(k+j, k+j+7, n+j+7), (k+j, n+j+7, n+j)])
            faces.append((21,n+14,k+14))
        g.raw(verts, faces, 'stone:'+color)
    outline = LineString([edge[-1], *bank, edge[0]])
    for i, dist in enumerate(np.arange(.18,outline.length,.84)):
        a = outline.interpolate(dist)
        if 1.0 < a.x < 5.0:
            continue
        b = outline.interpolate(dist+.1)
        angle = math.atan2(b.y-a.y, b.x-a.x)
        for tier in range(1+(i%4 != 1)):
            slab(a.x+.18*tier, -.04+.29*tier, a.y, .74+.06*(i%3),
                 .39+.073*(i%2), .48+.064*tier, angle, colors[(i*3+tier)%5])
    # The taller bank-side rockery is built with the other weathered stones in
    # observed_lotus, south of the abutment and clear of the bridge approach.
    site.notes.append(dict(section='Green Garden side pool', pathFacesCut=trimmed,
                           area=round(inlet.area,2), bridgeCenter=list(GARDEN),
                           source='evidence/observed-xy.json'))


def _arch(site):
    g = site.static
    g.begin('Green Garden | one-span white stone footbridge')
    x, z = GARDEN
    ux, uz = math.sin(.27), math.cos(.27)

    def pt(t, h, w):
        return (x+t*ux+w*uz, h, z+t*uz-w*ux)

    def panel(points, c):
        # At both spring lines the outer and inner radii meet at one vertex.
        vertices = list(dict.fromkeys(pt(*p) for p in points))
        if len(vertices) == 3:
            g.raw(vertices, [(0,1,2)], 'stone:'+c)
        else:
            g.quad(*vertices, 'stone:'+c)

    def deck(t):
        return 2.57-.36*max(0., abs(t)-.64)

    def soffit(t):
        return .05+1.87*math.sqrt(max(0., 1-(t/1.98)**2))

    def ring(t):
        return .05+2.058*math.sqrt(max(0., 1-(t/2.176)**2))

    path = LineString([pt(t,0,0)[::2] for t in (-7.08, 7.08)])
    site.protect(path, 'Green Garden bridge deck', 1.48)
    # Separate, radially jointed voussoirs around an open arch. Both sides are
    # modelled, so an oblique view sees the inner vault rather than a dark disk.
    knots = np.unique(np.round(np.r_[np.linspace(-5.54,5.54,17), -.64, .64,
                                     -7.08,7.08,1.98*np.sin(np.linspace(-math.pi/2,math.pi/2,25)),
                                     -2.176,2.176], 6))
    for n, (a,b) in enumerate(zip(knots,knots[1:])):
        h, k = soffit(a), soffit(b)
        r, s = ring(a), ring(b)
        A, B = deck(a)-.152, deck(b)-.152
        if abs((a+b)/2) < 1.98:
            panel([(a,h,-1.19),(a,h,1.19),(b,k,1.19),(b,k,-1.19)], '#8f897d')
        for side in (-1, 1):
            w = side*1.19
            if abs((a+b)/2) < 2.176:
                panel([(a,h,w),(b,k,w),(b,s,w),(a,r,w)], ['#d6cebc','#e5dfce','#dcd6c7'][n%3])
            if A > r and B > s:
                panel([(a,r,w),(b,s,w),(b,B,w),(a,A,w)], '#d7d2c7')
            panel([(a,A,w),(b,B,w),(b,B+.124,w),(a,A+.124,w)], '#a79e91')
    # A level keystone landing, fine stone steps and projecting tread edges.
    g.beam(pt(-.64,2.486,0), pt(.64,2.486,0), 2.49, .168, 'stone:#ddd6c8')
    for direction in (-1,1):
        for i in range(16):
            a = direction*(.64+.4025*i)
            b = a+direction*.4025
            h = deck(a)-.085
            g.beam(pt(a,h-.136,0), pt(b,h-.136,0), 2.483, .272, 'stone:#d3cec2')
            g.beam(pt(b-direction*.06,h-.012,0), pt(b,h-.012,0), 2.501, .04, 'stone:#eee5d5')
        g.beam(pt(direction*7.08,.129,0), pt(direction*7.77,.129,0), 2.583,.283,'stone:#cec9bd')
    # Short parapet panels, open slots, a continuous rail and square posts.
    posts = [-6.28,-4.87,-3.46,-2.05,-.64,.64,2.05,3.46,4.87,6.28]
    for side in (-1,1):
        w = side*1.134
        for a,b in zip(posts,posts[1:]):
            for dz, height, width, col in [(.173,.443,.165,'#dbd5c7'),(.405,.079,.206,'#e7e3d6'),(.715,.108,.142,'#ddd9cf')]:
                g.beam(pt(a,deck(a)+dz,w),pt(b,deck(b)+dz,w),width,height,'stone:'+col)
            if a < 0 < b:
                # The plaque is visible, its inscription cannot be resolved.
                g.beam(pt(-.426,2.797,side*1.229),pt(.426,2.797,side*1.229),.036,.295,'stone:#776f65')
        for t in posts:
            h = deck(t)
            a,b,c = pt(t,h,w)
            g.beam((a,b-.13,c),(a,b+.888,c),.188,.188,'stone:#e1dccc')
            g.beam(pt(t-.12,h+.879,w),pt(t+.12,h+.879,w), .247,.075,'stone:#efebdf')
            g.orb(a,b+.969,c,.093,.105,.093,'stone:#e1dccf',7,3)
        for sign in (-1,1):
            for i in range(5):
                y = .302+.249*i
                start = math.sqrt(max(0,1-((y-.05)/2.058)**2))*2.176+.018
                end = min(5.44,.64+(2.40-y)/.36)
                if start < end:
                    g.beam(pt(sign*start,y,side*1.195),pt(sign*end,y,side*1.195),.011,.012,'#b5af9f')


def build(site):
    if site.key != 'xueyuan':
        return []
    _surveyed_objects(site)
    _avenue(site.static)
    _entrance(site)
    _inlet(site)
    _arch(site)
    evidence = read(ROOT/'evidence'/'observed-xy.json')
    # XY-GREEN itself is added later by site_catalog, so its close view is
    # registered there alongside the two existing views instead of here.
    result = [dict(id=id, code='refine-obs-xy-'+code, title=name, target=t, eye=e,
                 fov=fov, aspect=lens, url=url, sourceTitle=title, description=desc)
            for id, code, name, t, e, fov, lens, url, title, desc in [
        ('JK101', 'tablet', '主楼门牌与柱廊', [371.67,4.32,C+1.64], [378.58,3.42,C+3.5],
         47,1.19,AXIS,'北航总务部 · 主楼群自然景观',
         '面向主楼，正门左侧石柱上有一块深色竖牌。牌上方是小圆徽，下方竖写“主楼”。'),
        ('JK101', 'approach', '正门台阶与绿篱', [371.11,6.51,C], [396.8,5.52,C+11.58],
         53,1.27,STEPS,'北航总务部 · 主楼修缮后外立面',
         '宽台阶通向柱廊下的玻璃门。台阶两侧有浅色石栏和修剪过的低绿篱。'),
        ('XY-MOTTO', 'motto', '校风石题词与落款', [488.3,1.47,C], [498.33,1.83,C+.34],
         47,1.34,AXIS,'北航总务部 · 主楼群室外景观中轴线',
         '从东门向西看，浅色石碑立在草坪东端。金色题词分两行，右下方有沈元的落款。'),
        ('XY-STARS', 'seal', '星空之路透光校徽', [BADGE,.43,C], [456.46,6.4,C+.27],
         49,1.16,AXIS,'北航总务部 · 透光校徽',
         '两块草坪之间留有横向铺地。地徽的两圈细环之间排着中英文校名，中央图案下方是建校年份。'),
        ('XY-STARS', 'flag', '旗台与两侧步道', [FLAG,1.05,C], [397.89,4.82,C-4.15],
         51,1.18,AXIS,'北航总务部 · 星空之路中轴夜景',
         '靠近主楼的草坪西端嵌入浅色旗台，台面两边有石沿。草坪旁的步道上可以看到成对的地灯。'),
        ('XY-STARS', 'promenade', '从主楼看东门', [442.85,1.05,C], [380.37,19.5,C+1.97],
         42,1.27,AXIS,'北航总务部 · 星空之路投影',
         '从主楼朝东，旗台、地徽和校风石依次排列在中轴线上。白天可见草坪侧边的灯槽，夜间投影未模拟。'),
    ]]
    assert {r['code'].removeprefix('refine-obs-xy-') for r in result} | {'lotus'} == set(evidence['viewKeys'])
    return result


def catalog(byid, ref=None):
    """Update picking footprints, shared cameras and the linked sources."""
    def record(item, regions, top, target, eye, fov, aspect, text, limits):
        output = []
        for region in regions:
            shell = [[round(a,3), round(b,3)] for a,b in region.exterior.coords[:-1]]
            output.append(dict(shell=shell))
        points = np.vstack([r['shell'] for r in output])
        bounds = np.r_[points.min(axis=0), points.max(axis=0)].tolist()
        item.update(foot=output, bounds=bounds, top=top, target=target, view=[target,eye],
                    area=round(sum(r.area for r in regions),2), distance=round(math.dist(target,eye),2),
                    geometryUpdated=True, siteLens=dict(fov=fov,aspect=aspect),
                    limits=limits, facade=text, review=text+limits, work=text, latestChange=text)
    record(byid['XY-STARS'],
           [Point(BADGE,C).buffer(7.42*.463,quad_segs=16), box(406.28,C-3.37,410.22,C+3.37)],
           16.812,[BADGE,.5,C],[458.65,9.16,C+.49],49,1.12,
           '星空之路的两片长草坪之间是透光校徽。靠近主楼的一端设有旗台。',
           '地徽大小和旗台位置结合校方照片与冬季影像估计。日间模型保留灯槽和地灯，未模拟夜景投影。')
    record(byid['XY-MOTTO'], [box(STONE-1.39,C-5.14,STONE+1.39,C+5.14)],
           2.59,[STONE,1.49,C],[502.6,2.75,C+.94],46,1.2,
           '东门内侧的草坪上有一座浅色斜面石碑，正面为两行金色校风题词，右下有沈元的落款。',
           '碑宽、斜度、题字字形和分缝按实景近似。')
    b = byid['XY-GREEN']
    b['aliases'] = list(dict.fromkeys([*b['aliases'],'荷花池','绿园荷花池','绿园石桥','绿园拱桥','白石拱桥']))
    b['facade'] = '中央圆场向东通往荷花池。池塘西南岸的小水湾上有一座白色单孔石拱桥，桥旁有叠石。'
    b['limits'] = '桥形与石岸参考绿园实拍。桥位以校图上的小水湾为依据，湾岸、台阶、桥长和栏杆间距均为估计。'
    if ref is not None:
        ref('XY.LOTUS.BRIDGE', '北京日报 · 北航绿园荷花池', ARCH,
            '图集中“绿园荷花池满目金黄”一图可见白色单孔石拱桥、两侧石栏、叠石岸和假山。', '2026-11-06')
        if 'XY.LOTUS.BRIDGE' not in b['sourceIds']:
            b['sourceIds'].insert(0, 'XY.LOTUS.BRIDGE')
    for v in b['near']:
        if v[3].get('code') == 'circle':
            v[1:3] = [[-86.4,.88,-279.6],[-85.1,26.4,-301.75]]
            v[3].update(fov=52,aspect=1.13)
    b['near'].append(['荷花池石拱桥', [GARDEN[0],1.43,GARDEN[1]],
                      [19.22,3.08,-235.71], dict(fov=46,aspect=1.26,code='refine-obs-xy-lotus')])
    b.setdefault('fieldNotes',[]).append(['荷花池石拱桥', '白色拱桥跨过小水湾，栏板之间留有透空的横缝。桥心牌匾文字无法辨清，模型中留白。'])
