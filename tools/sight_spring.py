"""Green Garden cascade. The south bank belongs to the short western pool.
A separate static material keeps the falling sheets off the planar reflector.
"""
import math
import numpy as np
from sitekit import ROOT,read
from sight_garden import limestone,tree,bush,bench

# x, z, top level, width at a cross section. Upstream left to downstream right.
# Both ends of a step are included. The last lip discharges into the existing inlet.
PROFILE=[
    (-2.97,-220.66,2.714,1.255),(-2.81,-221.38,2.692,1.436),
    (-2.63,-221.91,2.678,1.21),(-2.57,-222.087,2.613,1.16),
    (-2.44,-222.365,2.118,1.244),(-2.34,-222.489,2.084,1.445),
    (-2.02,-223.72,2.073,2.42),(-1.81,-224.01,2.041,2.032),
    (-1.72,-224.192,1.963,1.993),(-1.55,-224.483,1.488,2.245),
    (-1.51,-224.565,1.457,2.414),(-1.44,-225.71,1.432,2.612),
    (-1.38,-226.18,1.416,2.028),(-1.285,-226.353,1.328,1.944),
    (-1.12,-226.596,.876,2.256),(-1.058,-226.718,.852,2.65),
    (-.895,-227.82,.815,2.28),(-.792,-228.38,.79,1.642),
    (-.71,-228.534,.71,1.512),(-.567,-228.825,.278,1.838),
    (-.532,-229.015,.246,2.053),(-.501,-229.34,.218,2.52),
    (-.423,-229.851,.196,2.564),(-.359,-230.39,.131,2.43)]
FALLS=(3,8,13,18)

def watercourse(g):
    rng=np.random.default_rng(1930)
    g.begin('Lü Yuan | dark limestone behind the falls')
    k=26
    rows=[]
    for i,(x,z,y,width)in enumerate(PROFILE):
        for side in (-1,1):
            if i in FALLS:continue
            pos=x+side*(width*.5+.712)
            # Cliff shelves step back at the eastern end, clear of the bridge.
            if side>0 and i>18:continue
            if i>=21:continue
            if i%2 or i==0:
                for tier,b in enumerate(np.arange(.048,y-.073,.534)):
                    t=min(b+.741,y+.218)
                    limestone(g,pos+side*.25,b-.11,z,.983,t-b+.133,1.056,.18*side,43*i+94*tier+side+105,
                              wet=(tier==0))
        row=[]
        for j in range(k+1):
            r=j/k-.5
            off=.018*math.sin(29*r+i*.5)
            row.append([x+width*r,y+rng.uniform(-.019,.021)+off,z+(.063*r+.04*math.sin(15*r+i*.35))])
        rows.append(np.array(row))
    for i,(P,Q) in enumerate(zip(rows,rows[1:])):
        A=P[[0,-1]].copy();B=Q[[0,-1]].copy()
        A[:,1]-=.091;B[:,1]-=.091
        A[:,2]+=.086;B[:,2]+=.086
        g.quad(A[0],B[0],B[1],A[1],'#2f4942')
        for s in (0,1):
            a=A[s].copy();b=B[s].copy();a[1]=b[1]=-.05
            g.quad(A[s],a,b,B[s],'#817659')
        # Flat, dark shelves between short, folded sheets of water.
        for j in range(k):
            t='rapids:'
            colors=(['#92bec1','#bfd1c8','#627f83','#7f9fa0','#728b8d','#a2bbbc'] if i in FALLS else
                    ['#657c68','#617367','#667969','#576c62'] if i-1 not in FALLS else
                    ['#7b9c98','#b1c2b4','#637e7b','#cddbd2'])
            g.quad(P[j],P[j+1],Q[j+1],Q[j],t+colors[int(rng.integers(len(colors)))])
        if i not in FALLS:continue
        # Fine strands do not cross the top edge. The random seed fixes each strand.
        for j in range(42):
            u=rng.uniform(.03,.97)
            r=rng.uniform(.0029,.011)
            def on(s):
                f=s*k
                h=int(f)
                def v(D):return D[h]+(D[h+1]-D[h])*(f-h)
                return v(P)+[0,.017,-.009],v(Q)+[0,.011,-.026]
            a,b=on(u);c,d=on(u+r)
            a1=rng.uniform(0.,.395)
            b1=rng.uniform(.5,1.0)
            g.quad(a+(b-a)*a1,c+(d-c)*a1,c+(d-c)*b1,a+(b-a)*b1,
                   ['#bfd4d1','#d2ded4','#8eaca7'][j%3])
        for j in range(18):
            a=Q[j+4].copy();a[2]-=rng.uniform(.059,.19);a[1]+=.015
            g.orb(*a,.08,.028,.074,'#bdcbc2' if j%2 else '#dde4df',5,2)

def garden(site):
    g=site.static
    g.begin('Lü Yuan | stratified banks')
    rng=np.random.default_rng(71)
    # Separate scale breaks and recesses between the rough stones.
    for j,(x,z,tier,r)in enumerate([
        (-4.17,-220.73,5,1.24),(-3.67,-222.45,4,.98),(-2.33,-219.99,5,1.3),
        (-1.,-220.226,5,1.12),(.73,-221.03,5,1.332),(1.64,-222.46,4,1.182),
        (1.34,-224.15,4,1.151),(1.17,-225.82,3,1.232),(1.495,-227.14,2,1.114),
        (1.274,-228.66,1,1.01),(-4.35,-225.38,3,1.192),(-4.645,-223.78,3,.981),
        (-4.9,-226.83,2,1.261),(-3.22,-228.47,2,1.228),(-5.241,-220.92,3,1.17),
        (-5.441,-222.77,3,1.32),(-5.983,-225.79,2,1.18),(-6.73,-226.88,1,1.31),
        (-2.31,-218.786,3,1.252),(-.64,-218.85,2,1.36),(1.2,-219.436,2,1.24),
        (2.68,-220.86,1,1.21),(2.84,-222.66,2,.942),(2.81,-224.03,1,.873)]):
        for layer in range(tier):
            h=layer*.609+.033
            rx=r*(1-.061*layer)
            limestone(g,x-.135*layer+rng.uniform(-.18,.18),h-.08,z+rng.uniform(-.22,.22),
                      rx,rng.uniform(.694,.918),rx*.89,rng.uniform(-.74,.74),600+j*13+layer,wet=False,rough=.093)
    watercourse(g)
    # Close both narrow grass tips left between the original walkway and the abutments.
    from shapely.geometry import Polygon
    from sight_bridge import local
    for sign in (1,-1):
        approach=Polygon([local(sign*t,0,w)[::2]for t,w in ((3.41,-1.16),(4.437,-3.38),(7.93,-2.23),
                        (9.54,-1.22),(8.412,2.28),(5.481,2.08),(4.12,1.29))])
        g.poly(approach,.267,'walk:#cec0a6',.272)
    for j,(x,z) in enumerate([(-5.462,-221.67),(-5.83,-224.15),(-5.01,-227.56),(-3.729,-228.917),
                               (-2.62,-229.),(-6.4,-222.71),(-6.32,-225.57),(-4.64,-228.8)]):
        bush(site,x,z,.79+(j%3)*.187,j%2,1.458 if j==0 else .896 if j<3 or j==6 else .573)
    # Familiar trunk by the south landing and trees rooted in the western rockery.
    for i,(x,z,h,s) in enumerate([(2.87,-225.2,.143,1.06),(-4.28,-225.47,.14,1.19),
                                 (-6.19,-223.514,.138,1.013),(-8.485,-226.3,.139,.917),(-3.87,-217.6,.15,1.18),(.11,-216.95,.19,1.04),(-5.724,-215.75,.16,1.406),(-7.136,-220.96,.143,.849),(-.732,-214.211,.16,1.15),
                                 (-14.36,-223.517,.165,.928),(-11.58,-219.75,.168,1.21),
                                 (-13.33,-235.83,.16,1.137),(-8.53,-238.93,.133,1.09)]):
        tree(site,x,z,i*.91,s,i%3,h)
    for j in range(9):
        bush(site,-8.35-.448*j,-225.7-.238*j,.847+.119*math.sin(j),j%2)
    for j in range(12):
        bush(site,-8.03+j*.998,-216.7+.621*math.sin(j),1.63+.396*math.cos(j),j%2)
    # The bridge lands on a pale fan of paving at both ends. A second arc of
    # seats surrounds a group of mature trees. Keep the middle of the path free.
    g.begin('Green Garden | mosaic aprons by the pool')
    from sitekit import parts
    import shapely as sh
    areas=[Polygon([(-11.83,-236.05),(-8.51,-242.8),(-4.01,-246.4),(4.45,-246.78),
             (2.84,-241.15),(2.09,-238.69),(.44,-238.01),(-1.29,-235.914),(-6.86,-236.35)]),
           Polygon([(3.709,-224.635),(6.1,-225.138),(11.017,-220.356),(19.084,-216.548),
             (18.62,-213.473),(5.072,-215.436),(2.934,-219.286)])]
    for shape in areas:
        g.poly(shape,.269,'walk:#998c76',.254)
        # Tapered stone joints with a consistent narrow reveal.
        x,z,X,Z=shape.bounds
        samples=np.array([(a+rng.uniform(-.234,.26),b+rng.uniform(-.226,.187))
                           for a in np.arange(x-1,X+1,.837)for b in np.arange(z-1,Z+1,.739)])
        cells=sh.voronoi_polygons(sh.MultiPoint(samples))
        for i,p in enumerate(cells.geoms):
            for part in parts(shape.intersection(p).buffer(-.011,join_style='bevel')):
                if part.area>.022:g.poly(part,.282,'stone:'+['#cbbfac','#c9bfae','#d2c8b4','#c3beaf'][i%4])
    for i,(x,z,a,r) in enumerate([(-4.912,-238.469,.8,1.18),(-2.751,-242.8,3.2,1.127),(-6.65,-242.685,.38,1.067)]):
        tree(site,x,z,a,r,i%3,.177)
        limestone(g,x,.083,z,.937,.235,.702,.326,880+i,rough=.027)
    for x,z,a in [(-3.811,-238.327,.92),(-5.438,-239.69,.16),(-5.455,-242.865,.28),
                  (-2.602,-241.887,-.126),(-3.821,-243.634,.211)]:
        bench(site,x,z,a,.28,.827)

def build(site):
    garden(site)
    return views()

def catalog(byid,add,ref,pose):
    b=byid['XY-GREEN']
    b['aliases']=list(dict.fromkeys(b['aliases']+['绿园瀑布','荷花池叠水','绿园假山']))
    b['facade']+='站在白石桥上向假山一侧看，水流沿石台逐级落入桥边的小水湾。'
    b['limits']+='叠水表现全景拍摄时的开水状态，水流、树木和坐凳均为示意。'

def views():
    doc=read(ROOT/'evidence/sight-spring.json')
    return [dict(id=v['id'], code='refine-obs-sightspring-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
