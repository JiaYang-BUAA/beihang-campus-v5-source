"""The two raised areas in Vision Garden. H is a paving motif only.
No assumption of an operating landing site or access is made from this mark.
"""
from math import sin,cos,pi,sqrt,tau,atan2
import numpy as np
import shapely as sh
from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import scale
from sitekit import ROOT,read,parts
from sight_garden import bush,tree,bench
from sight_weishi import slab
LETTER=(391.681,304.718)
BED=(370.74,304.81)
UPPER=1.854
GARDEN=1.796

def oval(x,z,a,b):
    return scale(Point(x,z).buffer(1,quad_segs=21),a,b)

def mound():
    return sh.union_all([oval(*BED,11.974,9.643),oval(*LETTER,13.421,10.748)]).buffer(4.35,quad_segs=6).buffer(-4.35,quad_segs=6)

def terrace(site):
    g=site.static
    g.begin('Vision Garden | double lawn, planted returns and stair')
    a=mound()
    # The coping turns into both side walls. The stair openings are cut out
    # before meshing. No horizontal slab crosses the lower end of either flight.
    stair=box(377.312,291.18,380.36,301.54)
    turn=box(373.59,309.6,376.838,319.87)
    top=a.difference(stair.union(turn))
    slab(g,top,GARDEN,-.147,'lawn:#98aa5a')
    kerb=top.boundary.buffer(.141,quad_segs=3).difference(box(377.,301.04,380.67,302.321)).difference(box(373.29,309.181,377.,310.12))
    slab(g,kerb,GARDEN+.074,.032,'stone:#c8bba4')
    shoring=top.buffer(.76,quad_segs=3).difference(sh.union_all((stair,turn)))
    g.poly(shoring,.693,'rockface:#cabea2',.822)
    g.poly(shoring.buffer(.18),.175,'lawn:#7d9b56',.341)
    lower=.263
    for x,z,sign,w in ((378.836,294.341,1,2.693),(375.214,316.798,-1,2.894)):
        g.box(x,.069,z-sign*.731,w+.18,.387,1.717,'walk:#cec3b4')
        for i in range(10):
            h=lower+(UPPER-lower)*(i+1)/10
            Z=z+sign*(i+.5)*.722
            g.box(x,(h-.136)/2,Z,w,h+.136,.722,'stone:'+['#bab29e','#d0c4ad'][i%2])
            g.box(x,h-.039,Z-sign*.326,w+.034,.094,.091,'stone:#ebe1ce')
        for f in (-1,1):
            # Low wing walls follow the pitch of the graded bank.
            u=x+f*(w*.5+.077)
            g.beam((u,.439,z),(u,UPPER+.053,z+sign*7.213),.144,.184,'stone:#d6c8b3')
    # Return the flights to the two retained paths.
    paths=[[(378.836,294.54),(378.836,291.76),(378.354,287.446)],
           [(375.214,316.71),(374.178,320.218)]]
    for p in paths:
        slab(g,LineString(p).buffer(1.245,cap_style='flat'),.249,-.111,'walk:#bdaf97')
    A=oval(LETTER[0]-.227,LETTER[1],8.646,4.902)
    B=oval(BED[0],BED[1],6.921,4.684)
    # A short band of individual pavers between the two rounded terraces.
    for j in range(10):
        g.box(376.81+j*.824,UPPER-.078,304.434+.222*sin(j*.31),.618,.157,1.613,'tile:#d6d4c7')
    for loop in [A,B]:
        slab(g,loop,UPPER,1.639,'stone:#8c8578')
        slab(g,loop.buffer(.203).difference(loop),UPPER+.003,1.66,'stone:#c5b79e')
    for path in ([(378.828,301.04),(379.01,304.529)],[(375.212,309.795),(375.212,307.302)]):
        g.poly(LineString(path).buffer(1.368,cap_style='flat'),UPPER-.013,'walk:#d5cfbf',.088)
    site.protect(a.buffer(.885),'Vision Garden elevated islets',.112)
    for k in (stair,turn):site.protect(k,'Vision Garden stepped approach',.186)
    return A,B

def pavers(g,top):
    g.begin('Vision Garden | separate hexagonal pavers and dark circular letter')
    rng=np.random.default_rng(7946)
    x,z=LETTER
    tones=['#c5c0b7','#d3cfc6','#c2bdb4','#ccc8bc','#d1cabf','#cccabe']
    radius=.269
    d=radius*sqrt(3)
    base=[(cos(t)*radius*.943,sin(t)*radius*.943) for t in np.arange(6)*tau/6]
    n=0
    for i in range(-24,24):
        for j in range(-13,13):
            a=x+radius*1.5*i;b=z+d*(j+(i%2)*.5)
            shape=Polygon([(a+u,b+v)for u,v in base])
            tile=shape if top.contains(shape) else top.intersection(shape)
            if tile.area<.003:continue
            g.poly(tile,UPPER+.011,'stone:'+tones[int(rng.integers(len(tones)))]);n+=1
    assert 700<n<1150,n
    g.arc(x,z,3.469,UPPER+.024,.322,'stone:#555558',n=97)
    for f in (-1,1):g.flat(x,z+f*1.389,3.856,.376,UPPER+.027,'stone:#535354')
    g.flat(x,z,.392,2.411,UPPER+.027,'stone:#535354')

def western(site,top):
    g=site.static
    g.begin('Vision Garden | connecting pads and small tree seat')
    x,z=BED
    g.poly(top.buffer(-.031),UPPER+.027,'tile:#d6ccbe')
    g.disk(x,z,1.424,UPPER+.04,'#6c8154',38)
    for a,b in zip(np.linspace(0,tau,25),np.linspace(0,tau,25)[1:]):
        g.beam((x+1.314*cos(a),UPPER+.22,z+1.314*sin(a)),(x+1.314*cos(b),UPPER+.22,z+1.314*sin(b)),.426,.407,'stone:#c5bca9')
    tree(site,x,z,2.02,.723,0,UPPER+.01)
    for j,(u,v,t)in enumerate([(x+3.5,z+1.24,1.292),(x-4.1,z-.67,-1.951)]):
        bench(site,u,v,t,UPPER+.035,.865)
    for j in range(17):
        t=pi*.75+j*pi*.038
        bush(site,x+6.03*cos(t),z+5.26*sin(t),.576+.138*cos(j),j%2,GARDEN-.03)

def garden(site):
    g=site.static
    g.begin('Vision Garden | evergreen hedge and southeast avenue')
    wall=mound().exterior
    for i,u in enumerate(np.arange(.07,wall.length,.623)):
        p=wall.interpolate(u)
        if (p.y<304 and 376.8<p.x<381.23) or (p.y>=304 and 372.2<p.x<378.41):continue
        b=wall.interpolate(u+.182)
        a=atan2(b.y-p.y,b.x-p.x)
        v=1.315+.137*cos(i*.327)
        # The outer line sits on the lower wall shelf.
        x=p.x-.315*sin(a);z=p.y+.315*cos(a)
        bush(site,x,z,v,i%2,.592)
    for j,(x,z,r)in enumerate([(400.,301.84,1.292),(401.256,304.788,.962),(399.618,307.337,1.235),
                (396.84,311.277,.974),(390.424,311.446,.722),(386.,310.73,.861),
                (389.592,298.14,.832),(394.771,299.051,1.12),(398.32,299.461,1.215)]):
        for i in range(5):
            y=GARDEN-.07+.38*r*i
            g.orb(x+.113*sin(j+i),y+.211,z+.113*cos(j-i),(.958-.116*i)*r,.786*r,(.841-.124*i)*r,
                  'hedge:'+['#325337','#34553e','#43623a','#456c42','#588048'][i],9,5)
    for j,(x,z)in enumerate([(388.3,316.05),(393.19,315.66),(397.12,315.99),(365.23,317.791),
                              (358.891,315.499),(353.6,317.575)]):
        tree(site,x,z,j*1.8,.892+.102*cos(j),j%3,.112)
    for x,z in [(360.69,288.835),(374.85,290.927),(394.633,290.24)]:
        site.place('Garden disc lights',x,.151,z,0,1.041)

def build(site):
    a,b=terrace(site)
    pavers(site.static,a)
    western(site,b)
    garden(site)
    return views()

def catalog(byid,add,ref,pose):
    b=byid['XY-WEISHI']
    b['aliases']+=['唯实园H字','H字铺地','唯实园双圆台','唯实园草坡']
    b['facade']+='东侧绿坡上有两块圆场。深灰色的圆环和 H 字嵌在浅色六角砖之间。'
    b['limits']+='H 字只按可见铺装表现。台地标高、连接步道和树池外形由屋顶和地面两处影像估计。'

def views():
    doc=read(ROOT/'evidence/sight-hill.json')
    return [dict(id=v['id'], code='refine-obs-sighthill-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
