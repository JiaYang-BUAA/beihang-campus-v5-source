"""No. 5 student residence. See evidence/walk-life2.json for oblique views.

The secondary door at the south-east belongs to the exterior of this block.
Both the shop floors and the steps tagged as indoor remain outside this model.
"""
import numpy as np
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union
from sitekit import Geometry, ROOT, read
from refine_xy import Face
from walk_life import (replace_detail, window, sheet, door, hedge, PLATE, FRAME,
                       TRIM, GLASS, STONE, SEAM, views, register)

FILE='evidence/walk-life2.json'
DATA=read(ROOT/FILE)
H=23.61
PITCH=(H-.06)/7
X0=-1.547
X1=61.
TURN=round(61-(61-X0)*7.7/63.6,3)
REAR=-16.
TIP=-24.408
N=round(X0+(TURN-X0)*20.2/55.3,3)
S=round(X1-(X1-X0)*3.7/63.,3)
SHAPE=[(X0,REAR),(TURN,REAR),(TURN,TIP),(X1,TIP),(X1,0.),(X0,0.)]
SLATE='#6b7c85'
GLAZE='#8ba3ad'
PALE='#d2d6d3'


def _retire(s):
    from second_xy import _five
    def old(m,t,lo,hi,c):
        return ((lo[:,0]>-7.186)&(hi[:,0]<61.186)&(lo[:,2]>-25.186)&
                (hi[:,2]<2.15)&(lo[:,1]>.055)&(hi[:,1]<24.31))
    k=len(s.strip)
    s.edit({59},old,'No. 5 | full-depth east wing and unconnected central southern door')
    count=sum(row['removed'] for row in s.strip[k:])
    assert count==2800,count
    ref=Geometry('xueyuan')
    _five(ref)
    return count,replace_detail(s.static,ref,1170)


def row(f,a,b,storeys,height,entries=(),side=False,tint=PLATE,silver=True,bays=0):
    """Cut the returns at every opening; no invisible flat wall behind them."""
    pitch=(height-.06)/storeys
    count=bays or max(1,round((b-a-.75)/(5.78 if side else 3.58)))
    step=(b-a-.835)/count
    width=min(step*.676,1.679 if side else 2.29)
    assert all(a+2.207<v<b-2.207 for v in entries)
    sheet(f,a,b,-.188,.06,0.,'#858782')
    n=0
    for i in range(storeys):
        y=.06+i*pitch
        Y=y+pitch
        panes=[(u-1.722,u+1.722,.263,2.884,True)for u in entries if i==0]
        for j in range(count):
            p=a+.4175+step*(j+.5)
            if i==0 and any(abs(p-u)<2.25+width*.5 for u in entries):continue
            panes.append((p-width/2,p+width/2,y+.794,y+2.728,False))
        last=a
        for j,(l,r,bottom,top,entry) in enumerate(sorted(panes)):
            sheet(f,last,l,y,Y,0.,tint)
            sheet(f,l,r,y,bottom,0.,tint)
            sheet(f,l,r,top,Y,0.,tint)
            if entry:
                door(f,(l+r)/2,colour=tint,project=1.987)
            else:
                n+=1
                window(f,l,r,bottom,top,i,j,-.183 if not side else -.144,silver)
            last=r
        sheet(f,last,b,y,Y,0.,tint)
        if i:
            sheet(f,a,b,y-.064,y+.009,.021,SEAM if silver else '#b5ad9d')
            if not silver:
                f.blade((a+b)/2,y+.024,-.024,.108,b-a-.042,'#c1b9a7')
                sheet(f,a+.014,b-.014,y-.055,y+.023,.108,'#ede4d4')
    last=a
    for u in list(sorted(entries))+[b+1.83]:
        sheet(f,last,u-1.83,.035,.528,.033,'#888f90' if silver else '#8e8c82')
        sheet(f,last,u-1.83,.532,.594,.04,'#b2b6ae')
        last=u+1.83
    for j in range(1,count):
        u=a+.4175+j*step
        y=3.419 if any(abs(u-v)<2.286 for v in entries) else .591
        if silver or j%3==0:
            sheet(f,u-.012,u+.012,y,height-.317,.028,'#aab3b4' if silver else '#bbb4a5')
    return n


def _east(g):
    # The light end wall is visible above the canteen from the New Main
    # roof. Two narrow openings per level and a darker vertical return.
    g.begin('Residence 5 | tiled eastern end and paired slits')
    f=Face(g,X1,TIP/2,1,0)
    a,b=TIP/2,-TIP/2
    sheet(f,a,b,-.185,.06,0,FRAME)
    for i in range(7):
        y=.06+i*PITCH
        Y=y+PITCH
        tl=y+.938
        th=y+2.549
        last=a
        for q in (-.664,.664):
            l,r=q-.343,q+.343
            sheet(f,last,l,y,Y,0,PLATE)
            sheet(f,l,r,y,tl,0,PLATE)
            sheet(f,l,r,th,Y,0,PLATE)
            for u in (l,r):
                f.fin(u,tl,th,-.213,.047,'#929e9e')
            f.blade(q,tl,-.214,.128,.693,'#a7b2b5')
            f.blade(q,th,-.214,.055,.687,'#7a8a8b')
            f.pane(q,(tl+th)/2,-.21,.686,th-tl,'pane:#304956')
            f.pane(q,th-.439,-.171,.684,.061,FRAME)
            f.pane(q,tl-.038,.126,.739,.076,'#bfc5c4')
            last=r
        sheet(f,last,b,y,Y,0,PLATE)
        sheet(f,a,b,y+.038,y+.066,.022,'#a0aaac')
        for l,r in [(a,-1.034),(-.268,.268),(1.034,b)]:
            sheet(f,l,r,y+1.726,y+1.746,.019,'#a7b1b1')
    for u in np.linspace(a+.068,b-.068,16):
        if abs(u)<1.07:continue
        f.pane(u,11.992,.031,.024,23.165,'#95a1a6')
    f.box(a+.23,11.844,.035,.458,23.646,.192,PALE)
    f.box(b-.164,11.847,.048,.321,23.65,.155,PALE)


def _bay(f,a,b,i,j,last=False):
    """A dark recess between metal fins. The last bay is glazed to its toe."""
    y=.06+i*PITCH
    Y=y+PITCH
    u=(a+b)/2
    w=b-a
    front=.608 if not last else .287
    for side,x in ((-1,a),(1,b)):
        f.fin(x,y,Y,-.471,front,'#7a8c95')
    f.blade(u,y,-.471,front,w,FRAME)
    f.blade(u,Y-.019,-.471,front,w,'#86949c')
    f.pane(u,(y+Y)/2,-.459,w,Y-y,'#2e424e')
    base=y+.466 if last else y+.923
    count=5 if last else 4
    for k in range(count):
        v=a+(k+.5)*w/count
        f.pane(v,(base+Y-.286)/2,-.424,w/count-.062,Y-base-.286,GLASS[(j+i+int(k>=2))%4])
    for h in (base+.074,Y-.847):
        f.pane(u,h,-.389,w-.096,.055,FRAME)
    if last:
        f.box(u,y+.246,.026,w+.013,.449,.901,'#aebbbe')
        for k in range(2):
            f.pane(u,base+.219+k*.26,-.387,w-.08,.059,'#9aadb2')
    else:
        f.box(u,y+.413,.093,w+.025,.917,1.175,PALE)
        f.pane(u,y+.434,.698,.031,.871,SEAM)
        f.box(u,y+.879,.112,w+.034,.092,1.196,'#b5c0c2')
        f.pane(u,y+.107,.694,w-.056,.031,'#9ca6a5')


def _front(g):
    # New Main view C shows four deeper bands, then a glazed corner bay,
    # dark return and the pale end wall. The two ground thresholds coincide
    # with no upper slot, so only one ground bay on this side is omitted.
    g.begin('Residence 5 | eastern recessed windows and south-east landing')
    f=Face(g,0,0,0,1)
    x=31.227
    pitch=(59.754-x)/5.
    for j in range(5):
        a=x+j*pitch
        b=a+pitch
        for i in range(7):
            if i==0 and j==4:
                sheet(f,a,b,-.18,.263,0,FRAME)
                sheet(f,a,S-1.722,.263,2.884,0,SLATE)
                sheet(f,S+1.722,b,.263,2.884,0,SLATE)
                sheet(f,a,b,2.884,PITCH+.06,0,SLATE)
                door(f,S,project=1.832)
            else:
                _bay(f,a+.053,b-.053,i,j,j==4)
        f.box(a,11.813,.251,.488,23.665,1.389,'#9faeb4')
        f.pane(a,11.822,.962,.342,23.341,'#b3bec2')
        for i in range(7):
            f.pane(a,.587+i*PITCH,.972,.475,.029,'#798c90')
    f.box(59.713,11.817,.091,.309,23.641,.798,PALE)
    f.pane(60.374,11.755,-.236,1.253,23.844,'#41525c')
    f.fin(60.997,-.155,H,-.243,.079,'#909ca2')
    for i in range(7):
        y=.06+i*PITCH
        f.box(60.341,y+.147,.031,1.281,.186,.664,FRAME)
        for x in (59.889,60.882):
            f.box(x,y+1.718,-.083,.082,3.244,.331,'#71808a')
        f.pane(60.386,y+1.729,-.209,.916,2.788,'pane:#293b47')
        f.pane(60.386,y+2.461,-.173,.922,.064,'#738791')
        f.box(60.391,y+.671,-.074,.991,.802,.267,'#69767a')
        for j in range(4):
            f.pane(60.388,y+.369+.166*j,.073,.945,.047,'#a6b1b4')
    f.box(45.565,23.106,.172,28.764,1.082,1.228,PLATE)
    f.lines(45.573,28.657,22.594,23.625,.809,19,.029,'#a5aeaf')
    f.box(45.576,22.516,.131,28.749,.102,1.116,'#71828a')

    g.begin('Residence 5 | shorter west windows and raised centre')
    row(f,X0,31.225,7,H,(),False,'#c0c9cb',True,9)
    for u in (2.56,9.734,16.921,24.089):
        f.pane(u,11.631,.045,.866,22.798,'#778992')
        for i in range(7):
            y=.06+i*PITCH
            f.box(u,y+1.783,.121,.806,1.148,.213,'#95a6aa')
            for k in range(5):
                f.pane(u,y+1.391+k*.197,.237,.778,.07,'#c0c5c0')
    f.box(14.923,23.041,.121,32.996,1.051,.453,PALE)
    f.lines(14.912,32.891,22.564,23.551,.363,21,.022,'#a4afb0')
    for u in (20.97,34.123):
        f.box(u,24.954,-.716,.273,2.914,.211,'#c9cfcc')
    for h in (23.98,25.913,26.453):
        f.pane(27.558,h,-.76,12.811,.032,'#949e9c')

def _main(f,u):
    # The node on this wall records an automatic entrance. Model only a
    # closed four-panel exterior face below a sliding track, without pulls.
    h=2.941
    for dx in (-1.944,1.944):
        f.fin(u+dx,.268,h,-.477,.056,'#858d8d')
        f.box(u+dx*1.087,1.652,.063,.342,2.872,.289,PLATE)
        f.box(u+dx*1.083,.429,.099,.39,.391,.322,STONE)
    f.blade(u,h,-.475,.169,3.888,'#596568')
    f.pane(u,1.604,-.477,3.888,2.675,'#3d515b')
    for k in range(4):
        x=u+(k-1.5)*.966
        d=-.417 if k in (1,2) else -.451
        f.pane(x,1.377,d,.914,2.101,'pane:#344d5b' if k in (1,2) else 'pane:#2e424e')
        f.pane(x,1.378,d+.013,.914,.061,'#b8c5c3')
        f.pane(x,2.743,-.449,.919,.327,'pane:#51717e')
        f.pane(x,.386,d+.017,.91,.108,'#9aa3a1')
        if k in (1,2):
            f.box(x,1.371,d-.038,.958,2.129,.046,SLATE)
    f.box(u,2.51,-.324,3.882,.144,.304,'#87979c')
    f.box(u,.216,.473,4.721,.105,2.031,STONE)
    f.box(u,.221,1.563,4.861,.061,.206,'#999e99')
    f.box(u,3.061,.922,5.399,.212,2.212,FRAME)
    f.box(u,3.196,.951,5.463,.119,2.279,PLATE)
    for dx in (-2.127,2.127):
        f.beam((u+dx,2.364,.103),(u+dx,3.013,1.931),.087,.098,'#788388')
    for dx in (-1.149,1.149):
        X,_,Z=f.p(u+dx,2.93,1.372)
        f.g.box(X,2.947,Z,.214,.035,.211,'#d3d5ce')


def _rear(g):
    g.begin('Residence 5 | north access registered against the return')
    f=Face(g,0,REAR,0,-1)
    n=-N
    for a,b in [(-TURN,n-2.42),(n+2.42,-X0)]:
        row(f,a,b,7,H,(),False,'#c4caca')
    for side in (-1,1):
        x=n+side*2.181
        f.box(x,11.88,-.017,.491,23.67,.364,PLATE)
    for i in range(1,7):
        y=.06+i*PITCH
        sheet(f,n-1.956,n+1.956,y,y+.774,0,SLATE)
        sheet(f,n-1.956,n+1.956,y+2.801,y+PITCH,0,SLATE)
        for side in (-1,1):
            x=n+side*.977
            sheet(f,x-.978,x-.811,y+.774,y+2.801,0,SLATE)
            sheet(f,x+.811,x+.978,y+.774,y+2.801,0,SLATE)
            window(f,x-.811,x+.811,y+.774,y+2.801,i,1+(side>0),-.247)
        f.box(n,y+.038,.044,4.048,.126,.261,'#a1aeb2')
    sheet(f,n-1.944,n+1.944,-.189,.268,0,STONE)
    sheet(f,n-1.944,n+1.944,2.941,.06+PITCH,0,'#98a4a8')
    _main(f,n)
    row(Face(g,0,TIP,0,-1),-X1,-TURN,7,H,(),False,'#bbc5c8',True,2)
    row(Face(g,TURN,0,-1,0),TIP,REAR,7,H,(),True,'#a9b7bc',True,1)
    row(Face(g,X0,0,-1,0),REAR,0,7,H,(),True,'#c2cacc',True,2)
    for x in (-TURN+.318,-X0-.263):
        f.box(x,11.873,.012,.387,23.609,.291,'#d3d8d7')
    # The earlier roof pass supplies the three bright housings. Close
    # their underside by replacing the two old intersecting roof slabs.
    outline=Polygon(SHAPE)
    g.poly(outline,H-.004,'#999c97')
    g.poly(outline.buffer(.102,join_style=2).difference(outline.buffer(-.2,join_style=2)),
           H+.242,'#bac5c6',.271)
    g.poly(outline.buffer(.144,join_style=2).difference(outline.buffer(-.241,join_style=2)),
           H+.307,'#d2d7d5',.09)
    return outline


def _paths(s,outline):
    g=s.static
    g.begin('Residence 5 | north court, east turn and shop forecourt')
    # Follow the exterior branches to the east pavement. Do not give the
    # shop a fictitious storefront directly below the middle of the dorm.
    approach=unary_union([box(N-1.924,-27.675,N+1.924,REAR),
                         box(N-4.628,REAR-4.517,N+4.628,REAR),
                         box(-12.546,11.966,65.923,14.797),
                         box(62.136,-27.675,65.923,14.797),
                         box(61.218,-27.675,64.001,-24.661),
                         box(S-2.626,0.,61.445,4.214),
                         box(S-1.741,2.861,63.13,5.413)])
    assert approach.is_valid and not approach.intersects(outline.buffer(-.011))
    # Exclude both the existing lane edge and the previous transverse path
    # from the vertical curb faces, avoiding coincident walls at the joint.
    g.poly(approach,.197,'walk:#bab7ab')
    joins=unary_union([box(-12.551,11.953,-12.543,14.811),box(-19.,-27.677,64.008,-27.672)])
    for part in approach.geoms:
        ring=list(part.exterior.coords)
        for (x,z),(X,Z) in zip(ring,ring[1:]):
            if joins.contains(Point((x+X)/2,(z+Z)/2)):continue
            g.quad((x,.197,z),(X,.197,Z),(X,-.19,Z),(x,-.19,z),STONE)
    g.poly(approach.difference(approach.buffer(-.122,join_style=2)),.205,'stone:#cbc8bc')
    for z in np.arange(-27.189,-17.903,.926):
        g.flat(N,z,3.588,.021,.209,'#9b9589')
    for x in np.arange(-11.927,61.905,1.254):
        g.flat(x,13.389,.022,2.519,.208,'#a2a197')
    for z in np.arange(-26.846,14.4,1.373):
        g.flat(64.03,z,3.379,.019,.212,'#a6a497')
    for z in np.arange(.927,4.07,.847):
        g.flat(S,z,4.76,.021,.212,'#a3a299')
    for x in np.arange(S-1.233,61.29,.947):
        g.flat(x,2.755,.017,2.579,.208,'#a3a094')
    g.quad((-12.546,.197,14.797),(65.923,.197,14.797),(65.923,.046,16.412),
           (-12.546,.046,16.412),'walk:#bdb9ac')
    g.quad((65.923,.197,14.797),(65.923,.046,16.412),(65.923,-.141,16.412),(65.923,-.141,14.797),STONE)
    # The service link in the gap joins the same inner lane. The paving
    # spur at the west edge stops at the buried retail outline. No stairs.
    spur=unary_union([box(-16.383,-27.675,-11.241,11.966),
                      box(-11.419,-22.221,-6.149,-19.468),
                      box(-8.884,-27.675,-6.113,-16.354)])
    g.poly(spur,.183,'walk:#979890',.352)
    for x in (-16.24,-11.36):
        g.flat(x,-7.843,.127,39.497,.195,'#c6c3b5')
    for x in (-8.741,-6.294):
        g.flat(x,-19.184,.081,5.39,.193,'#c9c7bc')
    g.poly(box(-10.211,-16.342,X0,-1.218),.138,'walk:#a6aba4',.298)
    for x in np.linspace(-10.08,-1.829,5):
        g.flat(x,-8.762,.044,14.689,.146,'#878e8a')
    lanes=unary_union([approach,spur])
    area=box(-16.536,-27.671,65.85,11.966)
    lawns=area.difference(unary_union([lanes,outline,box(-10.211,-16.342,X0,-1.218)]))
    g.poly(lawns,.091,'lawn:#7d994f',.276)
    for x,z,w in [(5.913,-18.06,11.689),(35.859,-18.374,22.831),
                  (8.883,2.65,16.713),(26.673,2.831,13.51),(43.309,3.012,14.147)]:
        p=box(x-w/2-.117,z-.68,x+w/2+.117,z+.68)
        assert lawns.contains(p)
        hedge(g,x,z,w,1.078)
    for j,x in enumerate((3.152,11.46,25.862,34.711,43.58,49.621)):
        z=-22.891+.853*np.sin(j*1.64)
        assert lanes.distance(Point(x,z))>2.612 and outline.distance(Point(x,z))>2.69
        s.place('Way tree',x,.092,z,j*2.35,.773+.049*np.sin(j*1.41))
    s.protect(lanes,'Residence 5 | north and east approaches',.253)
    return lanes


def build(s):
    assert s.key=='xueyuan'
    retired=_retire(s)
    _east(s.static)
    _front(s.static)
    shape=_rear(s.static)
    lanes=_paths(s,shape)
    s.notes.append(dict(section='Residence 5 | distinct north and south-east approaches',
        retired=retired,northDoor=N,southEastDoor=S,pavedArea=round(lanes.area,2),source=FILE))
    return views(DATA,'walklife2')


def catalog(byid,add,ref,pose):
    register(byid,ref,DATA,'WALKLIFE2',{'SS105':SHAPE})
