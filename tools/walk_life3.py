"""Six and Eight, Xueyuan. Compare the three registered overhead dates.

Only the roofs, relative positions of corners, and three external thresholds
are registered. The six-floor datum and colours of the earlier buildings
have been kept. No indoor space or room-level assignments.
"""
from math import hypot
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from refine_xy import Face
from sitekit import Geometry, ROOT, read
from walk_life import replace_detail, hedge, register, views, STONE
from walk_life2 import row

FILE='evidence/walk-life3.json'
DATA=read(ROOT/FILE)
H=20.33
W6=round(1.-67.*9.9/71.9,3)
N6=round(-66.+(W6+66.)*41.1/62.,3)
A=9.429
B=50.182
INNER=-174.372
L=-164.881
R=-163.
D8=tuple(round(A+(B-A)*p/41.8,3) for p in (4.2,32.9))
SIX=[(-66,-64),(1,-64),(1,-41),(W6,-41),(W6,-49),(-66,-49)]
EIGHT=[(0,-184),(61,-184),(61,R),(B,R),(B,INNER),(A,INNER),(A,L),(0,L)]
MASONRY='stone:#c2b9a7'
CREAM='#ded7c6'
PAVER='walk:#bcb8a9'


class _Previous(Geometry):
    def raw(self,*args):
        # Do not disturb the earlier paired hip roof on block 4.
        if self.section=='xy-dorm-08':
            super().raw(*args)


def _retire(s):
    from second_xy import _four_eight
    counts={6:0,8:0}
    def test(m,t,lo,hi,c):
        x,y,z=lo.T
        X,Y,Z=hi.T
        common=(y>.055)&(Y<21.236)
        six=(x>-66.186)&(X<1.186)&(z>-64.186)&(Z<-38.85)&common
        eight=(x>-.186)&(X<61.186)&(z>-184.186)&(Z<-160.85)&common
        counts[6]+=int(six.sum())
        counts[8]+=int(eight.sum())
        return six|eight
    s.edit({59},test,'Student housing 6 and 8 | remove duplicated stock portals and intersecting walls')
    assert counts=={6:2444,8:2156},counts
    ref=_Previous('xueyuan')
    _four_eight(ref)
    counts['eastAndHip']=replace_detail(s.static,ref,758)
    return counts


def _downpipe(f,u):
    # Corner drips and rainwater heads stand just clear of the sills.
    f.bar((u,.373,.206),(u,20.372,.206),.075,'#96958b',8)
    f.bar((u,.408,.206),(u,.204,.412),.077,'#87867c',8)
    for h in np.arange(.656,20.,3.35):
        f.box(u,h,.103,.056,.062,.257,'#817d74')
        f.bar((u,h-.056,.206),(u,h+.056,.206),.091,'#bbb6aa',8)
    f.box(u,20.268,.199,.273,.323,.356,'#b1ad9e')


def _canopy(f,u):
    # Underside of the shallow cover and two diagonal ties to its jambs.
    for k in (-1,1):
        p=u+k*1.856
        f.beam((p,2.239,.081),(p,2.929,1.273),.092,.096,'#8c908e')
        f.box(p,2.391,.171,.125,.339,.076,'#91958e')
    f.box(u,2.872,.668,3.647,.061,1.396,'#d4d3c9')
    f.box(u,3.002,1.441,4.121,.119,.063,'#959b96')
    for k in (-1,1):
        f.box(u+k*.943,2.827,.774,.412,.047,.114,'#afb0a4')
        xi,_,zi=f.p(u+k*.943,0,.774)
        f.g.flat(xi,zi,.363,.086,2.801,'#eeeed9')


def _walls(g,n):
    shape=Polygon(SIX if n==6 else EIGHT)
    assert shape.is_valid and shape.exterior.is_ccw
    corners=list(shape.exterior.coords)
    counters=[]
    for (x,z),(X,Z) in zip(corners,corners[1:]):
        f=Face(g,(x+X)/2,(z+Z)/2,Z-z,x-X)
        length=hypot(X-x,Z-z)
        doors=[]
        if f.nz==1:
            if n==6 and z==-49:doors=[N6-f.x]
            if n==8 and z==INNER:doors=[v-f.x for v in D8]
        end=bool(Z-z)
        tint=('#c2b39d' if end else '#cdbfa9') if n==6 else ('#bdb5a8' if end else '#cec4b3')
        win=row(f,-length*.5,length*.5,6,H,doors,end,tint,False)
        counters.append((win,len(doors)))
        if length>16 and not end:
            for side in (-1,1):
                _downpipe(f,side*(length/2-.266))
        for u in doors:_canopy(f,u)
        f.box(0,20.229,.026,length-.02,.119,.218,CREAM)
    assert sum(k for _,k in counters)==(1 if n==6 else 2)
    return sum(w for w,_ in counters)


def _flat(g):
    # Keep the registered three groups of housings and the parallel strips
    # from second_xy. Their west/east ends are independent of the return.
    roof=Polygon(SIX)
    g.poly(roof,H-.003,'#989992')
    for low,high,top,tint,dep in ((.21,.122,H+.238,'#c4bcab',.273),
                                 (.251,.171,H+.302,'#dbd7cb',.089)):
        rim=roof.buffer(high,join_style=2).difference(roof.buffer(-low,join_style=2))
        g.poly(rim,top,tint,dep)
    # The end patches in the registered winter image are darker than
    # the caps. Retain the unoccupied areas as a plain roof surface.
    for x in (-62.664,-57.292,-3.627):
        g.flat(x,-56.586,.046,14.144,H+.017,'#858880')


def _hips(g):
    """One hipped envelope. Its west and east tips have different setbacks."""
    y=H+.382
    h=H+2.172
    dx=.355
    a,b=(-dx,y,-184-dx),(61+dx,y,-184-dx)
    c,d=(61+dx,y,R+dx),(B-dx,y,R+dx)
    e,f=(B-dx,y,INNER+dx),(A+dx,y,INNER+dx)
    p,q=(A+dx,y,L+dx),(-dx,y,L+dx)
    i=(A/2,h,(-184+INNER)/2)
    j=((61+B)/2,h,i[2])
    m=(i[0],h,L-3.946)
    n=(j[0],h,R-4.065)
    for one,two,three,four,col in [(a,i,j,b,'#bdb9ac'),(e,j,i,f,'#d4cfc1'),
        (b,j,n,c,'#c5c1b2'),(d,n,j,e,'#bdb9ad'),(f,i,m,p,'#c4beaf'),(q,m,i,a,'#b6b0a4')]:
        g.quad(one,two,three,four,col)
    g.raw([c,n,d,p,m,q],[[0,1,2],[3,4,5]],'#d5d1c5')
    for v,V in ((i,j),(j,n),(i,m),(a,i),(b,j),(f,i),(e,j),(q,m),(p,m),(c,n),(d,n)):
        g.beam(v,V,.137,.125,'#dcd8cc')
    ring=[a,b,c,d,e,f,p,q,a]
    for u,v in zip(ring,ring[1:]):
        for drop,width,depth,col in ((.131,.245,.289,'#cac7b8'),(.243,.274,.082,'#d8d2c3')):
            g.beam((u[0],y-drop,u[2]),(v[0],y-drop,v[2]),width,depth,col)
    roof=Polygon(EIGHT)
    # Close the gap below the overhang at both valleys. The old four
    # rectangular solids left an open seam at the east end.
    g.poly(roof,H+.013,'#b4ada0')
    lip=roof.buffer(.362,join_style=2).difference(roof.buffer(-.144,join_style=2))
    g.poly(lip,H+.172,'#b6b1a4',.201)
    g.poly(lip,H+.284,'#c3bcae',.118)


def _surf(g,outline,paving,points,level=.197):
    # Match the retained cross-lanes. No vertical internal faces at joins.
    g.poly(outline,level,paving)
    strips=outline.difference(outline.buffer(-.114,join_style=2))
    g.poly(strips,level+.007,STONE)
    for part in getattr(outline,'geoms',[outline]):
        ring=list(part.exterior.coords)
        for (x,z),(X,Z) in zip(ring,ring[1:]):
            if any(q.contains(Point((x+X)*.5,(z+Z)*.5)) for q in points):continue
            if hypot(X-x,Z-z)>.003:
                g.quad((x,level,z),(X,level,Z),(X,-.161,Z),(x,-.161,z),'#a5a59b')


def _forecourt(s):
    g=s.static
    g.begin('Residence 6 | east walk and curved west branch')
    # The service lane should meet the narrow arm at x=7.07 beyond the
    # two existing east-west paths. Keep the east refectory apron intact.
    join=box(-69.,-32.326,9.07,-32.324)
    cross=box(4.83,-74.676,9.07,-74.674)
    gate=unary_union([box(N6-1.961,-49,N6+1.961,-32.325),box(N6-4.416,-49,N6+4.416,-44.736)])
    side=box(5.281,-74.675,8.859,-32.325)
    from sitekit import smooth
    controls=[(-52.228,-31.724),(-52.228,-32.82),(-51.759,-33.663),(-50.464,-35.196),
              (-48.523,-36.124),(-46.807,-36.069),(-44.941,-35.236),
              (-43.923,-33.821),(-43.42,-32.79),(-43.42,-31.794)]
    bend=LineString(smooth(controls,3)).simplify(.025)
    loop=bend.buffer(.862,cap_style=2,quad_segs=5).intersection(box(-56,-39,-40,-32.325))
    for path,col in ((gate,PAVER),(side,'walk:#a5a398'),(loop,'walk:#bbb7aa')):
        _surf(g,path,col,[join,cross])
    for z in np.arange(-47.306,-32.586,1.149):
        g.flat(N6,z,3.616,.024,.209,'#a29c91')
    for z in np.arange(-74.177,-32.866,1.533):
        g.flat(7.07,z,3.313,.023,.209,'#999387')
    lanes=unary_union([gate,side,loop])
    shape=Polygon(SIX)
    assert lanes.distance(Point(-48.,-33.44))>.688
    assert not lanes.intersects(shape.buffer(-.01))
    patch=box(-67.012,-74.674,9.161,-32.326).difference(unary_union([lanes,shape]))
    g.poly(patch,.092,'lawn:#809b56',.261)
    for x,z,w in ((-46.691,-46.517,24.893),(-17.564,-46.378,10.714),
                  (-54.082,-66.147,18.33),(-15.111,-66.137,21.114)):
        assert patch.contains(box(x-w/2-.13,z-.722,x+w/2+.13,z+.722))
        hedge(g,x,z,w,1.149)
    for j,(x,z) in enumerate(((-61.39,-41.574),(-53.31,-42.174),(-43.357,-42.585),
             (-35.496,-40.883),(-21.261,-41.977),(-13.284,-41.435),
             (-3.321,-36.796),(-60.352,-70.877),(-52.261,-70.799),
             (-18.578,-70.17),(-10.791,-70.718),(-3.761,-70.293))):
        assert lanes.distance(Point(x,z))>1.8 and shape.distance(Point(x,z))>3.26
        s.place('Way tree',x,.09,z,2.302*j,.699+.067*np.cos(3.16*j))
    s.protect(lanes,'No. 6 | through approach and curved paving',.194)
    return lanes

def _lane(s):
    g=s.static
    g.begin('Residence 8 | two recesses facing the same paved lane')
    # Taper onto the existing section by 10. Its eastern end is very close
    # to the north-west edge of No. 7. Move the inside edge clear of it.
    road=Polygon([(-9.476,-158.117),(-7.091,-158.934),(64.079,-158.934),
                  (64.079,-154.829),(-7.091,-154.829),(-9.476,-153.972)])
    lateral=box(5.281,-154.829,8.859,-118.325)
    gate=unary_union([p for x in D8 for p in (
            box(x-1.876,INNER,x+1.876,-158.934),box(x-3.557,INNER,x+3.557,INNER+3.909))])
    omit=[box(-9.478,-158.127,-9.474,-153.963),box(5.141,-118.326,8.912,-118.324),
          box(5.21,-154.83,8.944,-154.828)]
    omit.extend(box(x-1.883,-158.935,x+1.883,-158.933) for x in D8)
    # Interior edges are joined to the doors and the lateral path at the
    # same level. Only expose the outer boundary of the united outline.
    lanes=unary_union([road,gate,lateral])
    assert lanes.is_valid and not lanes.intersects(Polygon(EIGHT).buffer(-.01))
    _surf(g,lanes,'walk:#a5a398',omit)
    for x in D8:
        g.poly(box(x-1.837,INNER+.15,x+1.837,-158.994),.206,PAVER)
        for z in np.arange(INNER+1.619,-159.06,.983):
            g.flat(x,z,3.452,.027,.215,'#989488')
    for z in np.arange(-154.311,-118.486,1.533):
        g.flat(7.07,z,3.312,.022,.208,'#999387')
    for x in np.arange(-6.823,63.87,1.849):
        g.flat(x,-156.883,.022,3.822,.21,'#969386')
    land=unary_union([box(-9.453,-188.061,64.711,-158.098),
                      box(1.461,-159.483,12.947,-118.383)])
    patch=land.difference(unary_union([lanes,Polygon(EIGHT)]))
    g.poly(patch,.096,'lawn:#819b54',.258)
    for x,z,w in ((4.461,-162.711,7.478),(27.574,INNER+1.884,17.641),
                  (56.406,-160.947,6.738),(46.608,INNER+1.822,1.918)):
        if not patch.contains(box(x-w/2-.122,z-.675,x+w/2+.122,z+.675)):
            raise ValueError((x,z,w))
        hedge(g,x,z,w,1.037)
    for j,(x,z) in enumerate(((20.141,-166.231),(27.17,-165.681),(34.578,-166.266),
           (46.581,-165.696),(3.172,-126.693),(3.419,-135.412),(3.272,-143.92),
           (3.18,-151.51),(10.948,-150.545),(11.123,-142.39),(10.862,-133.7),(10.911,-125.331))):
        assert patch.contains(Point(x,z)) and lanes.distance(Point(x,z))>1.497
        scale=.787 if j<4 else .564
        s.place('Way tree',x,.09,z,2.348*j,scale+.046*np.sin(j*2.15))
    s.protect(lanes,'No. 8 | entrances and eastern service lane',.131)
    return lanes


def build(s):
    assert s.key=='xueyuan'
    old=_retire(s)
    s.static.begin('Residence 6 | reduced short wing and south-facing threshold')
    w6=_walls(s.static,6)
    _flat(s.static)
    s.static.begin('Residence 8 | asymmetrical eaves and inner thresholds')
    w8=_walls(s.static,8)
    _hips(s.static)
    lanes6=_forecourt(s)
    lanes8=_lane(s)
    s.notes.append(dict(section='Courts 6 / 8 | connected eastern route',retired=old,
        windowCounts=[w6,w8],entrances=[N6,*D8],pavedArea=round(lanes6.area+lanes8.area,2),source=FILE))
    return views(DATA,'walklife3')


def catalog(byid,add,ref,pose):
    register(byid,ref,DATA,'WALKLIFE3',{'SS106':SIX,'SS108':EIGHT})
