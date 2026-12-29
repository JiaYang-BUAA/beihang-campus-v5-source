"""Student blocks 2, 4 and 9. All distances are in the local Xueyuan frame.

No survey-quality facade photography is available for the three complete
buildings. Retain the V4 storey grid and the separate roof models from
second_xy. The door-side proportions are from the mapped wall segments.
"""
from collections import Counter
from math import hypot
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from refine_xy import Face
from sitekit import ROOT, read

FILE = 'evidence/court-life2.json'
DATA = read(ROOT / FILE)
HEIGHT = 20.33
PITCH = (HEIGHT-.06)/6
PAVING = .197
TRIM = '#deded5'
STONE = '#b2b4ac'
GLASS = ('pane:#435e70','pane:#385365','pane:#485e68','pane:#3b5565')
WALL = {2:'#c4c9c9',4:'#c9bca7',9:'#c3bdb2'}
APRON = 'walk:#bbb8aa'
MASONRY = 'stone:#c7c4b6'
BIDS = (2,4,9)
# The deck datums match the previously registered overhangs and rooftop
# features. Keep the roof of block 4 and its two valleys unchanged.
FOOT = {
    2: [(-163,-62),(-99,-62),(-99,-46),(-124.687,-46),(-124.687,-45.471),
        (-137.313,-45.471),(-137.313,-46),(-163,-46)],
    4: [(-230,-186),(-161,-186),(-161,-162),(-171,-162),(-171,-176),
        (-220,-176),(-220,-162),(-230,-162)],
    9: [(-150,-186),(-102,-186),(-102,-165),(-110.32,-165),(-110.32,-172),(-150,-172)]
}
# Project the OSM opening onto the corresponding length between corners,
# not onto the axis-aligned bbox. In particular the 9 entrance is just
# west of its east return. The two V4 end-wing openings have no such pins.
DOOR = {
    2: (round(-163+64*31.3/67.5,3),-45.471),
    4: (round(-220+49*21.2/41.5,3),-176.),
    9: (round(-150+39.68*34.2/40.,3),-172.)
}


def _retire(s):
    stock = Counter()
    def old(mat,tri,lo,hi,centroid):
        pick = np.zeros(len(lo),dtype=bool)
        use=np.flatnonzero((lo[:,0]>-230.186)&(hi[:,0]<-98.814)&
                           (lo[:,2]>-186.186)&(hi[:,2]<-43.85)&
                           (lo[:,1]>.055)&(hi[:,1]<21.236))
        if not len(use):
            return pick
        a,b=lo[use],hi[use]
        for n,x,z,X,Z in [(2,-163,-62,-99,-46),(4,-230,-186,-161,-162),(9,-150,-186,-102,-165)]:
            mask = (a[:,0]>x-.186)&(b[:,0]<X+.186)&(a[:,2]>z-.186)&(b[:,2]<Z+2.15)
            stock[n]+=int(mask.sum())
            pick[use[mask]]=True
        return pick
    s.edit({59},old,'Student blocks | retire three stock envelopes, including repeated doors')
    assert stock == {2:2084,4:2948,9:1868},stock
    return {str(k):v for k,v in stock.items()}


def _face(f,a,b,y,Y,d,col):
    if b>a+.0005 and Y>y+.0005:
        f.pane((a+b)*.5,(y+Y)*.5,d,b-a,Y-y,col)


def _window(f,n,a,b,y,Y,i,j):
    # A single recessed glass plane per light with a contrasting upper
    # ventilator. All of the sills turn back into the masonry.
    u = (a+b)*.5
    w = b-a
    depth = {2:-.202,4:-.173,9:-.161}[n]
    for v in (a,b):
        f.fin(v,y,Y,depth,.008,'#939490' if n==2 else '#948d80')
        f.pane(v+(.031 if v==b else -.031),(y+Y)/2,.018,.064,Y-y+.053,TRIM)
    f.blade(u,Y,depth,.039,w,'#777770')
    f.blade(u,y,depth,.126,w,'#aeb2ad')
    f.pane(u,y-.039,.126,w+.013,.078,'#cacbc2')
    f.blade(u,y-.078,-.012,.127,w+.013,'#92958e')
    f.pane(u,Y+.038,.039,w+.124,.076,TRIM)
    f.pane(u,(y+Y)/2,depth,w,Y-y,'#c8cdc6' if n!=9 else '#bec6c4')
    base,top=y+.066,Y-.067
    mid=top-(.514 if n==4 else .435)
    if n==2:
        # Broad centre lights, flanked by narrower sashes. The full height
        # below the distant roof is obscured in the panorama.
        cuts = (a+.04,u-.216*w,u+.216*w,b-.04)
    elif n==4:
        cuts = (a+.036,u,b-.036)
    else:
        cuts = (a+.036,u+(-1 if j%2==0 else 1)*w*.101,b-.036)
    for k,(l,r) in enumerate(zip(cuts,cuts[1:])):
        col = GLASS[(3*i+2*j+k//2)%4]
        if n==2 and k==1:
            _face(f,l+.029,r-.029,base,top,depth+.019,col)
        else:
            _face(f,l+.027,r-.027,base,mid-.026,depth+.021,col)
            _face(f,l+.027,r-.027,mid+.026,top,depth+.022,
                  'pane:#526b79' if (j+i)%3 else 'pane:#4b6475')
    if n==4:
        f.pane(u,mid,depth+.044,w-.137,.038,'#e5e4d9')


def _entrance(f,u,n):
    b,Y = .274,2.913
    edge = 1.723
    panel = -.337
    dim = '#414d51'
    for side in (-1,1):
        f.fin(u+side*edge,b,Y,panel,0.,'#8b877e')
        f.box(u+side*1.859,1.669,.039,.277,2.876,.285,'#b5b3a7')
        f.box(u+side*1.868,.441,.067,.311,.479,.307,'#87857c')
    f.blade(u,Y,panel,.08,2*edge,'#686d6c')
    f.pane(u,(b+Y)*.5,panel,edge*2,Y-b,dim)
    for j in range(4):
        pos = u+(j-1.5)*.8615
        f.pane(pos,1.342,panel+.031,.784,2.013,'pane:#233944' if j in (1,2) else 'pane:#354c57')
        f.pane(pos,2.643,panel+.037,.793,.421,'pane:#425c6c')
        f.pane(pos,.497,panel+.054,.781,.184,'#697577')
        for h in (1.254,1.298):
            f.pane(pos,h,panel+.051,.798,.018,'#b4b9b6')
    for side in (-1,1):
        pos = u+side*.121
        f.box(pos,1.432,-.099,.041,.763,.048,'#bdc1bf')
        for y in (1.127,1.739):
            f.box(pos,y,-.205,.041,.052,.23,'#929895')
    f.pane(u,2.389,panel+.047,3.355,.071,'#838d8b')
    # Size the shallow shade from the available facade width, keeping the
    # west-facing side of the 9 return clear. Shade depth is not measured.
    reach={2:2.171,4:1.906,9:1.518}[n]
    span={2:4.887,4:4.579,9:4.302}[n]
    f.box(u,3.014,(reach-.108)/2,span-.086,.184,reach+.151,'#a1a29e')
    f.box(u,3.148,(reach-.032)/2,span,.108,reach+.166,
          {2:'#cdd3d3',4:'#dfd8c6',9:'#bdbcaf'}[n])
    f.box(u,2.951,reach+.051,span-.03,.052,.089,'#686f6d')
    f.box(u,.225,.777,4.363,.098,2.329,MASONRY)
    f.box(u,.204,2.083,4.492,.087,.297,'#a1a099')
    f.box(u,.206,2.384,4.594,.043,.323,'#babab2')
    for dx in (-1.866,1.866):
        if n==4:
            f.box(u+dx,1.607,reach-.229,.187,2.682,.225,'#b8b1a3')
            f.box(u+dx,.445,reach-.229,.228,.348,.297,'#85817a')
        else:
            f.beam((u+dx,2.413,.139),(u+dx,2.954,reach-.193),.101,.103,'#787e7c')
    f.box(u,.274,-.126,3.481,.032,.541,'#82817c')


def _wall(g,n,p,q):
    dx,dz = q[0]-p[0],q[1]-p[1]
    span = hypot(dx,dz)
    f = Face(g,(p[0]+q[0])/2,(p[1]+q[1])/2,dz,-dx)
    x0,z0=DOOR[n]
    portal = f.nz==1 and f.z==z0 and abs(x0-f.x)<span/2-1.77
    u=x0-f.x
    a,b=-span/2,span/2
    center = n==2 and f.nz==1 and f.z > -45.5
    end = bool(dz)
    short = span<2.75
    if center:
        count=4
    elif short:
        count=0
    elif end:
        count=max(1,round(span/5.8))
    else:
        count=max(1,round((span-.82)/(3.828 if n==2 else 3.569)))
    step = (span-1.207)/max(1,count)
    width = min(2.78 if n==2 else 2.394,step*.698)
    if end:
        width = min(width,1.504)
    if center:
        width=1.642
    col=WALL[n] if not center else '#acb8bd'
    if end and n!=4:
        col='#b2b7b5' if n==2 else '#b4ada1'
    _face(f,a,b,-.171,.06,0.,'#787a72')
    openings=0
    for i in range(6):
        y=.06+i*PITCH
        Y=y+PITCH
        sill = y+.761
        head = y+(2.718 if n!=2 else 2.809)
        entries=[]
        if portal and i==0:
            entries.append((u-1.723,u+1.723,.274,2.913,True))
        for j in range(count):
            x=(j-(count-1)/2)*step
            if portal and i==0 and abs(x-u)<2.067+width/2:
                if abs(x-u)<2.62:
                    continue
                x=u+np.sign(x-u)*(2.174+width/2)
            entries.append((x-width/2,x+width/2,sill,head,False))
        last=a
        for j,(l,r,low,high,door) in enumerate(sorted(entries)):
            _face(f,last,l,y,Y,0.,col)
            _face(f,l,r,y,low,0.,col)
            _face(f,l,r,high,Y,0.,col)
            if door:
                _entrance(f,u,n)
            else:
                _window(f,n,l,r,low,high,i,j)
                openings+=1
            last=r
        _face(f,last,b,y,Y,0.,col)
        if i:
            thick = .123 if n==4 else .073
            f.pane(0,y-.071,.018,span,thick,'#dbd5c6' if n==4 else '#a5a8a1')
            if n==4 and not end:
                f.blade(0,y-.122,-.003,.114,span-.014,'#ada99d')
                f.pane(0,y-.091,.115,span-.014,.064,'#c6c4ba')
    for q,r in ([(a,u-1.723),(u+1.723,b)] if portal else [(a,b)]):
        _face(f,q,r,.052,.592,.031,'#868680' if n!=2 else '#757f80')
        _face(f,q,r,.594,.663,.046,STONE)
    if center:
        for side in (-1,1):
            f.box(side*(span/2-.108),10.326,.012,.201,20.184,.208,'#d1d5cf')
    if not short:
        # Cover the small vertical gap between the original 4 roof and the
        # old parapet. A light fascia returns around the corners.
        if n==4:
            f.box(0,20.391,-.048,span,.418,.255,'#bfb39f')
            f.pane(0,20.218,.137,span,.131,'#e0daca')
        else:
            f.pane(0,20.167,.043,span,.155,'#a7aeac')
    return openings,int(portal)

def _slope_marks(g):
    # Muted patches on two planes of the U hip. Both positions are in the
    # western half in the January scene. Their use is unknown.
    g.begin('Dorm 4 | darker patches on the hipped roof')
    def panel(start,end,d,D,west):
        def p(x,dist,off):
            y=22.502-1.79*dist/5.355+off
            return (-225.-dist,y,x) if west else (x,y,-181.+dist)
        xy=[(start,d),(end,d),(end,D),(start,D)]
        face=[p(x,v,.056)for x,v in xy]
        g.quad(*face,'#858880')
        for i,a in enumerate(xy):
            b=xy[(i+1)%4]
            g.quad(p(*a,-.012),p(*b,-.012),p(*b,.056),p(*a,.056),'#818579')
            g.beam(p(*a,.084),p(*b,.084),.073,.08,'#aaa99d')
        for x in np.linspace(start,end,int((end-start)/1.59)+1)[1:-1]:
            g.beam(p(x,d,.07),p(x,D,.07),.023,.035,'#909489')
    panel(-216.831,-201.793,.408,4.449,False)
    panel(-199.672,-197.041,.412,4.481,False)
    panel(-177.49,-171.951,.437,4.643,True)


def _roof(g,n,outline):
    if n==4:
        g.poly(outline,20.413,'#b0a995')
        # Finish the soffit behind the overhanging ridges. The old pitched
        # roof is untouched, including the lapped valleys.
        taper=outline.buffer(.354,join_style=2).difference(outline.buffer(-.093,join_style=2))
        g.poly(taper,20.519,'#aaa496')
        _slope_marks(g)
        return
    g.poly(outline,HEIGHT+.003,'#959791')
    rim=outline.buffer(.116,join_style=2).difference(outline.buffer(-.206,join_style=2))
    g.poly(rim,HEIGHT+.249,'#bfc0b6',.276)
    top=outline.buffer(.169,join_style=2).difference(outline.buffer(-.24,join_style=2))
    g.poly(top,HEIGHT+.305,'#d8d7ce',.074)
    if n==9:
        # The former full-width east end obscured the re-entrant corner. In
        # the registered roof, six small pale projections edge the south side.
        for x in (-146.407,-139.833,-133.153,-126.608,-120.345,-113.336):
            g.box(x,20.019,-171.717,2.572,.266,.633,'#b2b1a9')
            g.box(x,20.196,-171.627,2.671,.146,.914,'#dbdad0')
        return
    # A front fascia under the retained curved central cover. Only its top
    # portion is visible above the nearer buildings in the stadium panorama.
    f=Face(g,-131.,-45.471,0,1)
    f.box(0,21.051,-.727,6.084,.948,.688,'#bcc6c6')
    for y in (20.793,21.083,21.383):
        f.pane(0,y,-.369,6.056,.05,'#939d9c')
    f.box(0,21.536,-.7,6.301,.137,.788,'#d7d8cf')


def _building(g,n):
    g.begin('Dorm '+str(n)+' | envelope and single mapped portal')
    shape=orient(Polygon(FOOT[n]),sign=1.)
    assert shape.is_valid
    vertices=list(shape.exterior.coords)
    rows=[_wall(g,n,p,q) for p,q in zip(vertices,vertices[1:])]
    assert sum(m for _,m in rows)==1
    _roof(g,n,shape)
    return sum(k for k,_ in rows)


def _pavers(g,poly):
    g.poly(poly,PAVING,APRON,.342)
    trim = poly.difference(poly.buffer(-.124,join_style=2))
    g.poly(trim,PAVING+.006,MASONRY)


def _streets(s):
    """Join the two branches of the northern service path to the centre drive.

    The existing 37 m bicycle shelter and rail obstruct the straight approach
    from Heyi. Bring the paths around its two ends; do not re-site the canopy.
    """
    g=s.static
    g.begin('Student courts | branches by the shelter and the central garden')
    x2,z2=DOOR[2]
    x4,z4=DOOR[4]
    x9,z9=DOOR[9]
    def strip(pts,width):
        return LineString(pts).buffer(width/2,cap_style=2,join_style=2)
    # Shared southern edge of the previously built northern lane around
    # the circular garden, matched point by point at its sloped junction.
    drive=Polygon([(-87.1,-159.),(-76.1,-159.),(-74.27,-151.5),
                   (-74.27,-45.),(-76.1,-37.4),(-87.1,-37.4),
                   (-93.74,-45.),(-93.74,-151.5)])
    north=strip([(-237.1,-151.733),(-174.39,-151.733),(-166.31,-155.903),
                 (-86.91,-155.903)],4.158).difference(drive)
    # Connect the west apron with the lane, then taper down to the original
    # verge of Campus West Road so that the join has no floating surface.
    north=unary_union([north,box(-236.02,-151.842,-218.372,-148.17),
                      box(-217.81,-151.752,-176.24,-149.284),
                      strip([(-178.684,-152.189),(-178.684,-149.234)],4.862)])
    g.poly(north,.183,'walk:#a19e94',.357)
    for a,b in [(-165.807,-161.768),(-159.136,-157.041),(-152.921,-138.733),
                (-136.141,-119.139),(-112.385,-94.011)]:
        for z in (-157.861,-153.945):
            g.flat((a+b)*.5,z,b-a,.129,.189,'#bebcb0')
    g.quad((-237.1,.183,-153.812),(-237.1,.183,-149.654),
           (-238.804,.047,-149.654),(-238.804,.047,-153.812),'#ada99f')
    # The narrow sidewalk along Campus Middle Road lies 151 mm below
    # the dorm walk. Join them on a 2.29 m taper at the north end.
    for side in (-156.867,-153.294):
        g.quad((side,.197,-185.81),(side,.047,-188.1),
               (side,-.16,-188.1),(side,-.16,-185.81),'#aaa698')
    g.quad((-156.867,.197,-185.81),(-156.867,.047,-188.1),
           (-153.294,.047,-188.1),(-153.294,.197,-185.81),APRON)
    # The access beside the 9 east wing is offset from the centre of the roof.
    # It connects to the E-W arm, and further west to the inter-building lane.
    paths = [box(x2-2.088,z2,x2+2.088,-32.325),
             box(x2-4.482,z2,x2+4.482,z2+4.243),
             box(x4-1.997,z4,x4+1.997,-159.361),
             box(x4-4.681,z4,x4+4.681,z4+4.252),
             box(-217.281,-162.087,-173.411,-159.129),
             box(-217.281,-161.278,-214.463,-151.815),
             box(-176.055,-161.278,-173.411,-151.815),
             box(x9-1.983,z9,x9+1.983,-155.964),
             box(x9-4.348,z9,x9+4.348,z9+4.035),
             box(-156.867,-185.81,-153.294,-155.963),
             box(-156.301,-163.275,x9,-160.732)]
    walk=unary_union(paths).difference(north)
    assert walk.is_valid
    rack=box(-213.845,-158.155,-176.755,-154.325)
    assert min(walk.distance(rack),north.distance(rack))>.42
    for n in BIDS:
        assert not walk.intersects(Polygon(FOOT[n]).buffer(-.005))
    _pavers(g,walk)
    # No overlapping surfaces at the lane connections. Restrict flush stone
    # joints to the middle of each paved walk, clear of the court thresholds.
    for x,a,b,w in ((x2,z2+4.707,-32.533,3.825),(x4,z4+4.703,-162.287,3.676),
                    (x9,z9+4.429,-158.301,3.613),(-155.081,-185.387,-158.276,3.261),
                    (-215.872,-158.811,-154.123,2.496),(-174.733,-158.787,-154.121,2.312)):
        for z in np.arange(a,b,1.042):
            g.flat(x,z,w,.026,.208,'#999687')
    for a,b,z,w in ((-214.03,x4-2.33,-160.611,2.631),
                    (x4+2.42,-176.55,-160.611,2.633),
                    (-152.87,x9-2.25,-162.003,2.238)):
        for x in np.arange(a,b,1.117):
            g.flat(x,z,.023,w,.208,'#989685')
    # Short path linking the two 4 approaches to the original shelter pad,
    # just inside its west and east ends. Retain the pad's 0.28 m surface.
    for x,X in [(-214.463,-213.845),(-176.755,-176.055)]:
        h,H=(PAVING,.28) if x<-200 else (.28,PAVING)
        g.quad((x,h,-157.768),(X,H,-157.768),(X,H,-154.708),(x,h,-154.708),'#aaa89e')
    treezone=unary_union([walk,north,box(-156.867,-188.1,-153.294,-185.81)])
    # Replace the exposed 32 cm edges of the old grass plinth with
    # shallow grass shoulders, set below the stone curb along both walks.
    lawns=unary_union([box(-163.02,-46.03,-98.91,-35.491),
                       box(-230.159,-176.04,-160.733,-153.817),
                       box(-150.016,-172.074,-101.864,-157.956),
                       box(-157.831,-185.87,-151.324,-157.938)])
    lawns=lawns.difference(unary_union([Polygon(FOOT[n]) for n in BIDS]+[treezone,rack]))
    g.poly(lawns,.096,'lawn:#7e9853',.252)
    s.protect(treezone,'Access to student flats 2 / 4 / 9',.121)
    return treezone


def _courts(s,paths):
    g=s.static
    g.begin('Student courts | planting by entrances on the south side')
    outline=unary_union([Polygon(FOOT[n]) for n in BIDS])
    num=0
    # Distinct rows on opposite flanks of the gate rather than shrubs on
    # top of the entrance. The trees represent canopies, not individual IDs.
    for lo,hi,z,N,scale in [(-159.52,-141.96,-38.211,4,.802),
                         (-123.371,-101.139,-38.55,5,.794),
                         (-216.169,-203.722,-166.61,3,.86),
                         (-187.023,-175.826,-166.296,3,.823),
                         (-147.551,-123.084,-166.588,5,.827),
                         (-107.314,-102.711,-161.324,2,.726),
                         (-225.413,-220.917,-157.449,2,.676),
                         (-168.012,-162.674,-158.71,2,.63)]:
        for j,x in enumerate(np.linspace(lo,hi,N)):
            p=Point(x,z+.24*np.sin(j*2.49))
            assert paths.distance(p)>.42 and outline.distance(p)>scale*3.14,(x,z)
            s.place('Way tree',p.x,.094,p.y,2.3996*num,scale*(1.+.076*np.sin(1.+num*3.2)))
            num+=1
    rng=np.random.default_rng(20409)
    count=0
    for n in BIDS:
        x,z=DOOR[n]
        for sign in (-1,1):
            # The end of the 9 east wing is close to the opening. Keep
            # the planted bed and the tree crowns to the west of it.
            if n==9 and sign==1:
                continue
            lo,hi=((4.893,13.749) if n==4 else (4.974,12.113))
            if sign<0:
                lo,hi=-hi,-lo
            a,b=x+lo,x+hi
            depth=z+4.667
            area=box(a,depth-.742,b,depth+.742).buffer(.165,quad_segs=3)
            assert area.distance(paths)>.043 and area.distance(outline)>.43
            g.poly(area,.197,'stone:#aaab9e',.348)
            g.poly(area.buffer(-.142),.209,'lawn:#859752')
            # A continuous clipped hedge with offsets along both faces,
            # individual leaf clusters on the ends and a grass edge.
            hedge=[]
            for j,v in enumerate(np.linspace(a+.071,b-.071,round((b-a)/.152))):
                t=depth+rng.uniform(-.028,.028)
                height=.793+.036*np.cos(j*.356)+rng.uniform(-.04,.041)
                hedge.append([(v+rng.uniform(-.024,.024),y+rng.uniform(-.017,.017),t+off)
                              for y,off in ((.191,-.474),(height-.138,-.52),(height,-.396),
                                            (height+.013,-.011),(height-.037,.371),
                                            (height-.151,.524),(.192,.518))])
            for p,q in zip(hedge,hedge[1:]):
                for i in range(6):
                    colours=('#658441','#63793c','#546d35','#648040') if i<2 or i>4 else (
                        '#829847','#7d9549','#7a9143','#8a9e49')
                    g.quad(p[i],q[i],q[i+1],p[i+1],colours[rng.integers(4)])
            for p in (hedge[0],hedge[-1]):
                g.raw(p,[(0,i,i+1) for i in range(1,6)],'#5a7539')
            for j,v in enumerate(np.linspace(a+.448,b-.448,round((b-a)/.725))):
                s.place('Tuft',v,.204,depth+.623,j*2.394,1.03+rng.uniform(-.062,.119))
                count+=1
    return num,count


def _seat_crown(g):
    # The four pairs of supports from the former 2 roof extended through
    # its curved upper face by a few centimetres at the corners.
    seated=0
    for t in g.parts['#d1d1c6']:
        if len(t)!=12:
            continue
        lo,hi=t.min((0,1)),t.max((0,1))
        if abs(lo[1]-20.3195)>.001 or abs((lo[0]+hi[0])*.5+131)>6.1:
            continue
        if min(abs((lo[2]+hi[2])*.5+45.361+8.632*k)for k in (.082,.893))>.001:
            continue
        assert abs(hi[0]-lo[0]-.292)<.001 and abs(hi[2]-lo[2]-.322)<.001
        t[:,:,1][t[:,:,1]>22.5]-=.132
        seated+=1
    assert seated==8,seated


def build(s):
    assert s.key=='xueyuan'
    removed=_retire(s)
    _seat_crown(s.static)
    windows={str(n):_building(s.static,n)for n in BIDS}
    paths=_streets(s)
    trees,tufts=_courts(s,paths)
    mapped={str(n):list(DOOR[n]) for n in BIDS}
    s.notes.append(dict(section='Student housing | 2, 4 and 9',retired=removed,openings=mapped,
                        windows=windows,trees=trees,tufts=tufts,source=FILE))
    out=[]
    for n,code,title,t,e,f,a,key,note in DATA['views']:
        src=DATA['sources'][key]
        out.append(dict(id='SS1%02d'%n,code='refine-obs-courtlife2-'+code,title=title,
                        target=t,eye=e,fov=f,aspect=a,description=note,
                        url=src['url'],sourceTitle=src['title']))
    return out


def catalog(byid,add,ref,pose):
    for n in BIDS:
        bid='SS1%02d'%n
        b=byid[bid]
        info=DATA['blocks'][str(n)]
        shape=Polygon(FOOT[n])
        b.update(foot=[dict(shell=FOOT[n])],bounds=list(shape.bounds),area=round(shape.area,2),
                 facade=info['facade'],limits=info['limits'],roof=info['roof'])
        b['aliases']=list(dict.fromkeys(b.get('aliases',[])+
                           ['学%d楼'%n,'学生%d号公寓'%n,'%d公寓南侧'%n]))
        for k in info['sources']:
            src=DATA['sources'][k]
            if k.startswith('pin'):
                continue
            code='COURTLIFE.'+k.upper()
            ref(code,src['title'],src['url'],src['observation'],src['date'])
            if code not in b['sourceIds']:
                b['sourceIds'].append(code)
