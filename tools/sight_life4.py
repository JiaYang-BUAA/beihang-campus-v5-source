"""Dayuncun transverse wings. Keep existing numbers, pergolas and roof beams."""
import numpy as np
from shapely import set_precision
from shapely.geometry import box, Polygon, LineString, Point
from shapely.affinity import scale, rotate
from shapely.ops import unary_union
from sitekit import ROOT, read, Geometry, smooth
from observed_village import Block
from refine_xy import Face
from sight_life import refs
from sight_life3 import _pairs
from walk_life import views, replace_detail

FILE='evidence/sight-life4.json'
DATA=read(ROOT/FILE)
GRAY='#a1a5a2'
IVORY='#dfdfd6'
PALE='#d2d6d0'
LIGHT='#c2c9c3'
FACE='#dfdfd8'
PAVING='#c6a995'
TILE='#b69e8e'
BASE=.113
RANGE=range(2,6)


def _retire(s):
    counts=[0]*4
    back=[0]*4
    def cut(m,v,a,b,c):
        mask=np.zeros(len(v),dtype=bool)
        for i in RANGE:
            B=Block(i)
            ids=np.flatnonzero((abs(a[:,0]-B.x)<36.)&(abs(a[:,2]-B.z)<36.)&
                               (a[:,1]>.1)&(b[:,1]<29.031))
            u,d=B.local(v[ids])
            old=((np.abs(u).min(1)>7.026)&(np.abs(u).max(1)<8.113)&
                 (d.min(1)>8.911)&(d.max(1)<31.184)&(np.ptp(d,1)<3))
            hidden=((np.abs(u).max(1)<7.075)&(d.min(1)>8.76)&(d.max(1)<8.979)&(np.ptp(u,1)<3))
            mask[ids[old|hidden]]=True
            counts[i-2]+=int(old.sum())
            back[i-2]+=int(hidden.sum())
        return mask
    k=len(s.strip)
    s.edit({59},cut,'Dayuncun | cross-wing glass, vertical strips, conflicting boxes and hidden return panes')
    n=sum(row['removed'] for row in s.strip[k:])
    assert counts==[2312]*4 and back==[288]*4 and n==10400,(counts,back,n)
    old=Geometry(s.key)
    for i in RANGE:
        b=Block(i)
        old.begin('xy-r-SS'+str(130+i))
        for side in (-1,1):
            flank=Face(old,b.x,b.z,side*b.c,side*b.s)
            for row in range(9):
                y=1.91+3.22*row
                for v in (12.1,18.8,25.62):
                    u=-side*v
                    flank.pane(u,y-.39,8.054,.929,.747,'#999a8e')
                    for h in (-.207,0,.207):
                        flank.pane(u,y-.39+h,8.076,.898,.071,'#d4caae')
                    flank.blade(u,y-.981,6.972,8.113,1.298,'#aaa997')
    return n+replace_detail(s.static,old,2160)


def _bridge(b,g):
    f=b.front(g)
    # Complete the exterior across the one metre break between the two
    # reference rectangles. Match the existing low roof and end cap.
    f.blade(0,29.,7.999,9.,14.,'#9e9f98')
    f.blade(0,29.083,30.983,31.046,14.,'#bdbfb9')
    f.box(0,.071,31.226,14.254,.412,.578,'#8f9894')
    for sign in (-1,1):
        f.fin(7*sign,-.144,29.,8.,9.,FACE)
        f.fin(7*sign,.122,29.,31.,31.049,PALE)
        f.box(7*sign,.162,19.53,.223,.61,23.046,'#949f9c')
    f.pane(0,.384,31.505,13.981,.176,'#bcc2bb')
    # Shadows under the overhang, held just ahead of the existing fascia.
    f.box(0,29.237,31.777,14.414,.081,.122,'#adb7b4')
    for s in (-1,1):
        f.box(s*6.625,30.293,31.726,.484,2.377,.288,'#d6d9d5')
        f.pane(s*6.661,30.388,31.887,.148,2.11,'#c3c8c6')
    for k in range(9):
        y=1.91+3.22*k
        for x in (-.16,1.82):
            # Thin reveal on each side of the paired slit windows.
            for sign in (-1,1):
                f.fin(x+sign*.333,y-.774,y+.779,31.573,31.684,'#818e8d')
                f.pane(x+sign*.357,y,31.673,.041,1.612,'#a4aeac')
            f.blade(x,y+.792,31.523,31.699,.748,'#818883')
            f.pane(x,y+.783,31.705,.741,.042,PALE)
            f.pane(x,y-.817,31.783,.963,.061,'#a1a9a7')
    # The small roofed extension and the long wall share a closed skin.
    # No doors or indoor links are assigned.
    for side in (-1,1):
        face=Face(g,b.x,b.z,b.c*side,b.s*side)
        p,q=sorted((-side*8.648,-side*30.773))
        _pairs(face,p,q,3,9,(29.-.06)/9,7.,phase=side*13+b.n)
        for j,v in enumerate((8.611,16.034,23.381,30.874)):
            u=-side*v
            face.box(u,14.765,7.106,.375,28.876,.289,'#c8ccc9')
            face.pane(u,14.763,7.257,.287,28.883,IVORY)
            face.pane(u+.217,14.718,7.057,.051,28.885,'#a6adab')
            if j in (1,2):
                face.box(u,30.043,7.089,.243,2.994,.243,'#c8cbc5')
        face.box(-side*19.768,29.181,7.087,22.94,.212,.433,PALE)
        face.pane(-side*19.766,29.056,7.229,22.718,.125,GRAY)


def _xz(b,u,d):
    x,_,z=b.p(u,0,d)
    return (x,z)


def rect(b,u0,d0,u1,d1):
    return Polygon([_xz(b,u,d) for u,d in ((u0,d0),(u1,d0),(u1,d1),(u0,d1))])


def _route():
    p=read(ROOT/'evidence/ground-life3.json')['paths']
    curves=[LineString(smooth(p[key])).buffer(w,quad_segs=5)
            for key,w in [('ring',1.935),('west',1.822),('east',1.718)]]
    court=Polygon([(-319,343),(-316.8,340),(-305.2,340),(-302.9,343),
                   (-299.71,367.03),(-297.17,373.58),(-323.78,373.58),(-322.62,367.85)])
    return unary_union([*curves,court])


def _bed(s,b,p,keep):
    g=s.static
    # Keep the existing garden loop clear, especially below No. 4.
    bed=set_precision(p.difference(keep.buffer(.143)),.004).simplify(.003)
    g.poly(bed,.196,'#b6b3a7',.343)
    inner=bed.buffer(-.119,quad_segs=3)
    g.poly(inner,.219,'lawn:#6b8740')
    g.poly(inner.buffer(-.064),.495,'#48643a',.301)
    for j,u in enumerate(np.linspace(-5.935,5.935,22)):
        x,z=_xz(b,u,32.328)
        if not inner.contains(Point(x,z)):continue
        g.orb(x,.737+.164*np.sin(j*3.196+b.n),z,.644,.631,.549,
              ('#506a33','#476a3a','#5c803c','#658345')[j%4],7,4)
    for u in (-4.374,.617,4.89):
        x,z=_xz(b,u,33.27)
        if inner.contains(Point(x,z)):
            s.place('Way tree',x,.217,z,u,.664+.049*np.cos(x))
    return bed


def _garden(s):
    g=s.static
    keep=_route()
    patches=[]
    walks=[]
    for n in RANGE:
        b=Block(n)
        m=35.426 if n in (2,3) else 33.877
        edge=rect(b,-6.933,31.609,6.933,m).buffer(.194,quad_segs=4)
        patches.append(_bed(s,b,edge,keep))
        for side in (-1,1):
            u=side*7.039
            walk=rect(b,u,8.042,u+side*5.052,32.127)
            walks.append(walk)
        walks.append(rect(b,-11.987,31.497,11.987,m+2.757))
    # This courtyard is visible in the photograph with the amphitheatre on
    # the right. One planted oval sits between the unsigned and signed wings.
    island=rotate(scale(Point(-364.226,360.726).buffer(1,quad_segs=14),7.89,8.197),
                  -11.,origin='centroid')
    patches.append(island)
    g.poly(island,.209,'#ad9f8d',.354)
    g.poly(island.buffer(-.125),.265,'lawn:#728647',.097)
    lane=LineString([(-364.602,369.45),(-363.717,362.468),(-365.38,358.626),(-364.53,352.7)]).buffer(.831)
    hedge=island.buffer(-.204).difference(lane)
    g.poly(hedge,.686,'#485c2d',.457)
    g.poly(hedge.buffer(-.181),.766,'#526c35',.099)
    for i in range(32):
        theta=2*np.pi*i/32
        x,z=-364.226+6.591*np.cos(theta),360.726+6.752*np.sin(theta)
        if lane.contains(Point(x,z)):continue
        g.orb(x,.714+.062*np.cos(i*5.13),z,1.122,.561,1.24,('#526934','#678243','#57743a')[i%3],7,4)
    g.poly(lane.intersection(island.buffer(-.148)),.289,'#b1a995')
    for x,z in ((-368.,358.46),(-368.03,363.765),(-360.974,360.49)):
        s.place('Way tree',x,.256,z,x*.187,.73)
    # The pink paving leads to the existing paths, with a planted edge along
    # the transverse walls. Avoid the existing central flower bed and kerbs.
    walks.extend([Polygon([(-381.407,357.091),(-377.273,355.631),(-354.6,349.419),
                           (-347.,351.426),(-344.259,372.607),(-382.142,379.746)]),
                  Polygon([(-330.676,346.907),(-314.015,346.543),(-317.567,372.555),(-329.488,370.433)]),
                  Polygon([(-308.549,346.292),(-291.987,347.713),(-295.157,368.519),(-304.318,373.08)]),
                  Polygon([(-278.587,354.09),(-251.581,359.243),(-256.118,379.91),(-280.944,374.846)])])
    boundary=unary_union([rect(Block(n),-7.092,7.963,7.092,31.497) for n in RANGE]+[
        rect(Block(n),-Block(n).w/2,-8.26,Block(n).w/2,8.088) for n in range(1,7)])
    paving=unary_union(walks).difference(unary_union([keep,*patches,boundary]))
    paving=set_precision(paving,.005).simplify(.006)
    assert paving.is_valid and not paving.is_empty
    g.poly(paving,BASE,PAVING,.273)
    g.poly(paving.difference(paving.buffer(-.147,quad_segs=3)),BASE+.006,TILE)
    for z in np.arange(345.272,384.982,2.758):
        stripes=paving.intersection(box(-397.,z,-238.,z+.029))
        g.poly(set_precision(stripes,.003),BASE+.009,'#ab8e7e')
    s.protect(paving,'Dayuncun | aprons along the four garden wings',.073)
    return paving


def build(s):
    assert s.key=='xueyuan'
    n=_retire(s)
    s.static.begin('Dayuncun | lower wing junctions and paired window openings')
    for i in RANGE:
        _bridge(Block(i),s.static)
    s.static.begin('Dayuncun | four short-wing beds and courtyard paving')
    p=_garden(s)
    s.notes.append(dict(section='Dayuncun | four low wings, their planted edges and courts',
                        source=FILE,retired=n,apron=round(p.area,2)))
    return views(DATA,'sightlife4')


def catalog(byid,add,ref,pose):
    for n in RANGE:
        k=byid['SS'+str(130+n)]
        b=Block(n)
        refs(k,ref,'SIGHTLIFE4',DATA)
        # Keep the registered outline of the long block and the shared wall.
        # Add only the former joint and the extended end of the short wing.
        parts=[Polygon(f['shell'],f.get('holes',[])) for f in k['foot']]
        shape=unary_union([*parts,rect(b,-7.004,7.962,7.004,31.49)])
        assert shape.is_valid and shape.geom_type=='Polygon'
        k.update(foot=[dict(shell=[list(p) for p in list(shape.exterior.coords)[:-1]])],
                 area=round(shape.area,2),bounds=list(shape.bounds),geometryUpdated=True)
        k['facade']+='横向短翼两侧各有三组窗和浅黄挡板。端墙双排窄窗上方是方格挑架，墙脚有绿篱。'
        k['latestChange']='校正短翼侧窗和主墙交接处，补足墙脚绿篱和连到庭院环路的铺地。'
        k['limits']+=DATA['limits']
