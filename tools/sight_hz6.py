"""West lawn, north forecourt and grounded sculpted seating in the south square."""
from math import sin,cos,pi
from collections import Counter
import numpy as np
from sitekit import Point,Polygon,LineString,rect,sh,parts,tri,rings
from observed_gardens import _form as closed
from observed_verges import vertical_groups
from sight_hz import shots,_curve,_clean
from sight_hz5 import PARK_EDGE,N

FILE='evidence/sight-hz6.json'
G=.305
LEVEL=.416
OUTER=((-92.421,275.713),(-83.32,276.574),(-69.281,281.228),(-58.186,290.414),
       (-50.563,302.74),(-48.747,313.783),(-49.971,326.531),
       (-55.631,338.415),(-65.026,346.83),(-75.868,350.971),(-92.794,354.12))
INNER=((-57.891,291.262),(-64.923,296.314),(-69.092,307.01),(-70.732,315.832),
       (-69.421,325.658),(-65.611,332.989),(-58.625,341.071),(-47.616,348.622))
# Narrow waist, four deep returns, and the longer rounded south end. These
# control points are approximated from plan imagery. No image is embedded.
EDGE_POINTS=(
    (-57.762,302.393),(-55.423,302.952),(-55.914,305.762),(-54.897,307.332),
    (-52.69,306.873),(-52.528,309.38),(-54.407,311.21),(-56.397,311.068),
    (-56.268,313.074),(-53.319,314.755),(-52.679,317.083),(-53.674,319.999),
    (-55.684,321.171),(-57.846,320.26),(-59.211,318.723),(-60.97,319.429),
    (-61.128,321.017),(-60.112,323.542),(-60.363,326.084),(-62.099,328.193),
    (-64.417,328.103),(-65.993,326.153),(-66.67,322.444),(-66.093,319.086),
    (-64.697,316.413),(-62.321,314.327),(-60.549,313.193),(-60.753,311.68),
    (-62.081,311.299),(-64.141,312.284),(-65.791,311.772),(-65.789,310.07),
    (-64.973,308.875),(-62.357,308.254),(-60.926,306.973),(-60.339,304.735),
    (-59.189,302.685))


def _retire(s):
    counts=Counter()
    def old(m,t,lo,hi,c):
        x,y,z=lo.T
        X,Y,Z=hi.T
        def part(a,b,u,v,h,k):return (x>a)&(X<b)&(z>u)&(Z<v)&(y>h)&(Y<k)
        tests={'ring':part(-68.02,-51.81,302.,329.,.488,.766),
               'tangents':part(-67.,-53.,295.,334.,.439,.489),
               'curve':part(-90.,-22.,271.,359.,.42195,.42205),
               'westSlab':part(-86.94,-83.06,257.99,431.1,.46,.56),
               'northSlab':part(-95.1,95.1,260.81,266.19,.43,.529)}
        hit=np.zeros(len(t),bool)
        for name,p in tests.items():
            counts[name]+=int(p.sum())
            hit|=p
        return hit
    s.edit({70},old,'South lawn | replace raised west paths, thin tube and north slab')
    expected=dict(ring=2064,tangents=24,curve=169,westSlab=12,northSlab=12)
    if dict(counts)!=expected:raise ValueError(('West square control',counts))
    # Reuse the old lamp, seat slab and all eastern path geometry. Only the
    # western secondary walk and its rim are merged with the curved paving.
    g=s.static
    n=0
    for k in ('walk:#c8c7b6','#cdc6b8'):
        keep=[]
        for t in g.parts[k]:
            a,b=t.min((0,1)),t.max((0,1))
            if (a>[-72.,-.1195,294.5]).all() and (b<[-57.,.465,339.7]).all():n+=len(t)
            else:keep.append(t)
        g.parts[k]=keep
    assert n==448,n
    g.stats['HZ-PLAZA | paths']-=n
    assert g.stats['HZ-PLAZA | paths']>=0
    return n+sum(counts.values())


def _slab(g,shape,y,depth,color):
    for shell in parts(shape):
        v,f=tri(shell)
        h=y(v[:,0],v[:,1])
        g.raw(np.c_[v[:,0],h,v[:,1]],f[:,::-1],color)
        if not depth:continue
        for ring in rings(shell):
            p=np.c_[ring[:,0],y(ring[:,0],ring[:,1]),ring[:,1]]
            for a,b in zip(p,np.roll(p,-1,axis=0)):
                g.quad(a,b,b-[0,depth,0],a-[0,depth,0],color)


def _avenue(g):
    g.begin('hz-plaza-north-verge')
    # The old crossbar was above open air and passed through the row of
    # street trees. The walk now follows the public street and turns around
    # the nearest planted corner. Keep the original north road level.
    north=rect(PARK_EDGE,N+.002,95.,260.079)
    g.poly(north,.184,'walk:#c8c8bf',.269)
    g.tile((PARK_EDGE,N+.029,95.,N+.186),.195,'#dbdcd3')
    for x in np.arange(-94.186,94.913,1.852):
        g.flat(x,258.799,.019,2.484,.188,'#a6a69f')
    x,X=PARK_EDGE,-88.838
    g.quad((x,.164,260.079),(x,.168,271.104),(X,G,271.104),(X,.164,260.079),'lawn:#85a04e')
    g.quad((x,.168,271.104),(x,.168,414.809),(X,G,414.809),(X,G,271.104),'lawn:#85a04e')
    g.quad((X,.164,260.079),(X,G,271.104),(94.996,G,271.104),(94.996,.164,260.079),'lawn:#85a04e')
    # Wide approaches at the north ends of both tree-lined avenues.
    for side in (-1,1):
        x=18.04*side
        g.quad((x-5.756,.189,260.075),(x-5.756,.465,270.855),
               (x+5.756,.465,270.855),(x+5.756,.189,260.075),'walk:#d4d4ca')
        for u in np.linspace(x-5.42,x+5.42,15):
            g.quad((u-.009,.196,260.084),(u-.009,.472,270.842),
                   (u+.009,.472,270.842),(u+.009,.196,260.084),'#afb0a5')
    # Small square clearing shown beside the western avenue in plan view.
    square=rect(-61.74,260.087,-48.587,271.157)
    island=rect(-60.614,260.286,-59.386,261.53)
    def hp(x,z):return .19+.01327*(z-260.087)
    _slab(g,square.difference(island),hp,.201,'walk:#c7c5ba')
    g.poly(island,.178,'#746854')
    for x in np.arange(-60.817,-49.,1.284):
        _slab(g,rect(x-.014,260.139,x+.014,271.082).difference(island),lambda x,z:hp(x,z)+.006,0,'#a09c90')
    for z in np.arange(261.286,271.11,1.444):
        _slab(g,rect(-61.662,z-.012,-48.637,z+.012).difference(island),lambda x,z:hp(x,z)+.008,0,'#a4a69e')


def _ground(x,z):
    # Grade at the west edge of the retained V4 lawn. North fillet and
    # side sidewalk join at the same elevation as the pool-side curb.
    x=np.asarray(x)
    z=np.asarray(z)
    return np.where(x< -88.838,.168+(G-.168)*(x-PARK_EDGE)/(-88.838-PARK_EDGE),
                    np.minimum(G,.164+(G-.164)*(z-260.079)/(271.104-260.079)))


def _loops(g):
    g.begin('hz-plaza-west-walks')
    outer=_curve(OUTER)
    inner=_curve(INNER)
    shape=sh.union_all([outer.buffer(1.018,quad_segs=5),inner.buffer(.804,quad_segs=5),
                        _curve([(-55.274,295.294),(-58.962,298.104),
                                (-62.129,301.91)]).buffer(.515,quad_segs=4),
                        _curve([(-52.821,332.17),(-57.487,331.508),
                                (-59.739,328.843)]).buffer(.514,quad_segs=4),
                        _curve([(-90.012,260.113),(-92.128,263.957),(-92.35,273.858),
                              (-92.35,410.588),(-92.555,416.034)]).buffer(1.177,quad_segs=6)])
    # Keep the northwest corner open to the paved junction.
    shape=shape.union(Polygon([(-95.01,258.857),(-88.217,259.469),(-91.504,263.955),
                              (-91.525,269.011),(-94.996,268.055)]))
    shape=shape.intersection(rect(PARK_EDGE,260.083,-42.,415.104))
    shape=shape.buffer(.265,quad_segs=3).buffer(-.265,quad_segs=3)
    # The retained reading seat has its own foundation on the west side.
    wells=sh.union_all([rect(x-w,z-.556,x+w,z+.556)for x,z,w in
                       ((-94.526,261.911,.404),(-90.156,260.906,.509))])
    shape=_clean(shape.difference(wells))
    g.poly(wells,.175,'#6e614c')
    def h(x,z):
        ramp=np.clip((np.asarray(x)+91.659)/5.685,0,1)
        near=.273+(LEVEL-.273)*ramp
        return np.minimum(near,.198+.062*(np.asarray(z)-260.079))+.251*np.clip((np.asarray(z)-408.039)/6.772,0,1)
    # Split the top at the shoulder so no long triangle can cut through
    # the sloping verge. Give the paving a real edge down to the turf.
    def split(g,p,fn,ink):
        for lo,hi in ((-95.,-91.659),(-91.659,-85.974),(-85.974,-39.99)):
            for a,b in ((260.,261.294),(261.294,263.61),(263.61,408.039),(408.039,415.152)):
                q=p.intersection(rect(lo,a,hi,b))
                _slab(g,q,fn,0,ink)
    rim=_clean(shape.buffer(.078,quad_segs=3))
    for ring in parts(rim):
        for r in rings(ring):
            for u,v in zip(r,np.roll(r,-1,axis=0)):
                points=[0.,1.]
                for axis,values in ((0,(-91.659,-85.974)),(1,(261.294,263.61,408.039))):
                    if abs(v[axis]-u[axis])<.0001:continue
                    points.extend(t for t in ((s-u[axis])/(v[axis]-u[axis])for s in values)if .0001<t<.9999)
                seg=u+np.array(sorted(points))[:,None]*(v-u)
                p=np.c_[seg[:,0],h(seg[:,0],seg[:,1])-.011,seg[:,1]]
                for a,b in zip(p,p[1:]):
                    g.quad(a,b,b-[0,.345,0],a-[0,.345,0],'#807f71')
    split(g,rim,lambda x,z:h(x,z)-.011,'#9d9c8c')
    split(g,shape,h,'walk:#aeafa6')
    for i,route in enumerate((outer,inner)):
        for d in np.arange(.481,route.length-.269,1.384):
            p,q=route.interpolate(d-.026),route.interpolate(d+.026)
            v=np.array([p.y-q.y,q.x-p.x])
            v/=np.linalg.norm(v)
            a=route.interpolate(d)
            if i and outer.distance(a)<1.71:continue
            if a.x<-84.:continue
            mid=np.array(a.coords[0])
            g.stroke(*(mid-v*(.967-.188*i)),*(mid+v*(.967-.188*i)),LEVEL+.005+i*.002,.018,'#81857e')
    for x,z in ((-94.526,261.911),(-90.156,260.906)):
        for j in range(3):
            a=j*pi*2/3.
            g.beam((x+.373*sin(a),.17,z+.505*cos(a)),(x+.129*sin(a),1.455,z+.129*cos(a)),.041,.036,'#826e58')
    return shape


def _rim(g):
    g.begin('hz-plaza-curved-edge')
    # Flat cap with a slight overhang and a continuous recessed plinth.
    # The old curved tube had daylight beneath its entire length.
    form=closed(EDGE_POINTS)
    def band(width):
        return _clean(form.buffer(width*.5,quad_segs=4).difference(form.buffer(-width*.5,quad_segs=4)))
    g.poly(band(.584),.372,'#938e7e',.106)
    g.poly(band(.543),.695,'#d6d3c4',.338)
    g.poly(band(.624),.744,'#f3eee2',.064)
    line=form.exterior
    for u in np.arange(.812,line.length-.19,2.386):
        a,b=line.interpolate(u-.069),line.interpolate(u+.069)
        v=np.array([a.y-b.y,b.x-a.x])
        v/=np.linalg.norm(v)
        p=np.array(line.interpolate(u).coords[0])
        g.stroke(*(p-v*.301),*(p+v*.301),.747,.013,'#cccabb')
    for x,z in ((-58.059,306.554),(-63.559,322.817)):
        assert form.boundary.distance(Point(x,z))>1.15
        g.disk(x,z,.69,.323,'#8a765c',16)
        g.arc(x,z,.645,.334,.067,'#786952',n=16)
    return form


def _cluster(g,p,j):
    # Nested low planting follows the silhouette of the bed. Small groups
    # mark the pink edge seen from the pool without modelling each flower.
    p=_clean(p)
    g.poly(p,.387,'#735744',.291)
    inset=p.buffer(-.491,quad_segs=3).simplify(.034)
    inner=p.buffer(-1.754,quad_segs=3).simplify(.042)
    g.poly(inset,.542,'#96aa42',.178)
    if not inner.is_empty:g.poly(inner,.569,'lawn:#677c38',.046)
    flower=_clean(p.buffer(-.053,quad_segs=2).difference(inset.buffer(-.028,quad_segs=2)))
    g.poly(flower,.466,'#945066'if j!=1 else'#788b36',.089)
    for item in parts(p.buffer(-.274,quad_segs=3)):
        border=item.exterior
        for i,t in enumerate(np.arange(.17,border.length-.11,.386)):
            x,z=border.interpolate(t).coords[0]
            h=.503+.061*sin(i*4.114)
            a=np.arange(6)*pi/3+i*1.874
            y=np.zeros(6)+.453
            tip=(x+.023*cos(i*2.71),h+.065,z+.047*sin(i*2.47))
            v=np.vstack([tip,np.c_[x+.254*np.cos(a),y,z+.223*np.sin(a)]])
            col=(('#c54c83','#9e3e69','#ce6698','#a23b5e')if j!=1 else
                 ('#709438','#879e44','#6b8731','#819342'))[i%4]
            g.raw(v,[[0,k+1,(k+1)%6+1]for k in range(6)],col)


def _shade(s,path):
    g=s.static
    g.begin('hz-plaza-planted-return')
    # The bed seen alongside the hall narrows to the southeast by the
    # branch in the walk. Retain the established trees and their shadows.
    beds=[
       [(-90.09,284.588),(-83.44,282.329),(-76.54,284.769),(-69.927,289.931),
        (-69.658,296.399),(-71.113,304.813),(-72.889,311.668),(-78.33,315.44),
        (-83.618,311.389),(-88.061,306.607),(-90.019,300.016)],
       [(-89.56,264.825),(-80.274,261.589),(-67.136,262.644),(-64.225,269.535),
        (-67.331,276.124),(-76.858,273.428),(-86.572,273.834),(-91.098,270.156)],
       [(-65.544,273.024),(-56.847,271.997),(-49.088,266.567),(-37.87,267.676),
        (-34.879,277.853),(-35.364,294.01),(-41.854,304.088),(-47.802,297.439),
        (-53.736,287.991),(-66.194,280.282)],
       [(-74.99,332.141),(-69.781,336.421),(-67.896,341.246),(-73.337,344.914),
        (-82.781,346.714),(-85.618,340.771),(-82.743,336.919)]]
    blocked=path.buffer(.396)
    for i,ctrl in enumerate(beds):
        area=closed(ctrl).difference(blocked)
        _cluster(g,area,i)
        core=area.buffer(-1.931)
        rng=np.random.default_rng(24617+i)
        for j in range(60):
            x,z=rng.uniform(core.bounds[:2],core.bounds[2:])
            if sh.contains_xy(core,x,z):
                s.place('Privet',x,.537,z,j,1.146+rng.uniform(-.061,.814))
    # Smaller round pockets lie between the branching paths.
    for j,(x,z,r) in enumerate(((-68.658,289.406,1.865),(-45.35,323.446,1.995),
                                 (-64.764,336.742,1.868),(-76.129,323.783,2.51))):
        bed=Point(x,z).buffer(r,quad_segs=8).difference(blocked)
        g.poly(bed,.391,'#6d8051',.107)
        if bed.contains(Point(x,z)):s.place('Privet',x,.374,z,j,1.337)
        for i in range(9):
            a=i*2.36
            u=x+cos(a)*r*.689
            v=z+sin(a)*r*.693
            if sh.contains_xy(bed,u,v) and path.distance(Point(u,v))>.59:
                s.place('Tuft',u,.371,v,i,1.532)
    # Existing pair 1009 intersects the recovered south return; move only
    # that pair to the tree visible inside the same southern lobe.
    for members in vertical_groups(s.key,s.inst):
        if members[0]==(3,1009):
            assert np.linalg.norm(s.inst[3][1009,[0,2]]-[-62.3125,328.4459])<.001
            for n,j in members:s.inst[n][j,[0,2]]=[-63.559,322.817]
            break
    else:raise ValueError('South garden tree')
    s.place('Braced sapling',-58.059,.309,306.554,.31,1.41)
    for key,i in (('Low path light',39),('Garden disc lights',1)):
        x,y,z,a,k=s.places[key][i]
        assert -67.<x<-61. and 297.<z<336. and abs(y-.429)<.001
        s.places[key][i]=(x,.305,z,a,k)


def build(s):
    if s.key!='hangzhou':return []
    n=_retire(s)
    _avenue(s.static)
    paths=_loops(s.static)
    _rim(s.static)
    _shade(s,paths)
    s.notes.append(dict(section='Hangzhou | west lawn',evidence=FILE,retired=n,tree=[1009],
                        note='以全景中的彩色花带和低矮白色曲边为据，补实原悬空细边和沿街入口，接回摆动的两支园路。'))
    return shots(FILE,[
        ('HZ-PLAZA','park',[-72.564,1.23,299.728],[-98.913,31.775,248.17],53,1.62),
        ('HZ-PLAZA','petals',[-79.764,1.28,293.454],[-74.837,14.649,275.421],50,1.59),
        ('HZ-PLAZA','outline',[-59.78,.381,314.987],[-59.464,44.444,321.42],46,1.65),
        ('HZ-PLAZA','bend',[-59.628,1.13,313.45],[-52.761,12.142,333.645],47,1.64),
        ('HZ-PLAZA','inside',[-60.174,.936,317.83],[-54.911,2.156,311.357],62,1.53)])


def catalog(byid,add,ref,pose):
    b=byid['HZ-PLAZA']
    text='从体育馆旁的弯路转入西草坪，白色低边围着两株树。沿路有黄绿和紫红两色花带。'
    b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
             limits=b.get('limits','')+'西庭低边轮廓依全景和俯视图估计，弧面高度、树种和花期未实测。')
    b['aliases']=list(dict.fromkeys(['南广场西草坪','南广场曲边','西草坪白色坐边','体育馆旁花园',*b.get('aliases',[])]))
