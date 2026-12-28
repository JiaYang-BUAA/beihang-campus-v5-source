"""Small repeated plants, attached to the existing green island and step planters.

These are representative clusters, not a botanical inventory. The site-specific
modules establish location, scale, number of planters and relative elevation.
"""
from math import pi, sin, cos, hypot
from random import Random
import numpy as np

def _leaf(g,c,rad,angle,length,width,up,col):
    # A leaf folds down both sides of a raised midrib.
    x,y,z=c
    a,b=cos(angle),sin(angle)
    p=(x+rad*a,y,z+rad*b)
    q=(p[0]+length*a,p[1]+up,p[2]+length*b)
    m=((p[0]+q[0])*.5,p[1]+up*.6+width*.37,(p[2]+q[2])*.5)
    u=(m[0]-b*width,m[1]-width*.34,m[2]+a*width)
    v=(m[0]+b*width,m[1]-width*.34,m[2]-a*width)
    g.raw([p,q,m,u,v],[[0,3,2],[2,3,1],[0,2,4],[2,1,4]],col)

def _shrub(g):
    rng=Random(6703)
    palette=('#3e692e','#66853b','#547b37','#60833f','#50722d','#77944a','#7e9f5b')
    # Rounded overlapping masses under the outer leaves prevent transparency
    # sorting, retain the silhouette at walking height and hide the branch joins.
    g.orb(0,.455,0,.618,.434,.61,'#385728',9,5)
    for k in range(9):
        a=2*pi*k/9+.18
        x,z=cos(a)*.426,sin(a)*.426
        g.pipe([0,.073,0],[x,.602,z],.027,'#6d563d',5)
        g.orb(x,.502+rng.uniform(-.028,.073),z,.345,.423,.357,palette[k%5],7,4)
    g.orb(.01,.72,-.03,.5,.454,.491,'#507632',8,5)
    for i in range(78):
        q=rng.uniform(-.522,1.)
        a=i*2.399963+q*.26
        h=.582+q*.499
        rad=.698*(1-q*q)**.5
        x,z=cos(a)*rad,sin(a)*rad
        g.orb(x,h,z,.142,.143,.149,rng.choice(palette[1:]),5,3)
        for j in range(3):
            u=a+rng.uniform(-1.34,1.34)
            amt=rng.uniform(.112,.227)
            _leaf(g,(x,h+.047,z),.011,u,amt,.046+rng.random()*.028,.108*q+rng.uniform(-.042,.126),rng.choice(palette))
    # Thin leaves at the crown are deliberately asymmetric; instances rotate.
    for i in range(39):
        a=i*2.39996;r=rng.uniform(.03,.403)
        _leaf(g,(cos(a)*r,1.06-.39*r*r,sin(a)*r),0,a+rng.random(),
              .092+rng.random()*.132,.059,.088+rng.random()*.113,rng.choice(palette[2:]))

def _green(s):
    g=s.static;cx,cz=-83.18,-94.67
    name=s.kit('South garden shrub',_shrub)
    centers=[]
    for color in ('#5a793f','#758947','#6f8c4e'):
        keep=[]
        for tri in g.parts.get(color,()):
            x,y,z=map(float,tri[0,0])
            if (len(tri)==24 and -.28<y<.001 and
                    abs(hypot(x-cx,z-cz)-11.415)<.002):
                centers.append((x,z,y))
            else:keep.append(tri)
        g.parts[color]=keep
    assert len(centers)==22,len(centers)
    g.stats['xy-dorm-20-21-green']-=22*24
    assert g.stats['xy-dorm-20-21-green']>=0
    for i,(x,z,t) in enumerate(centers):
        scale=.879+.486*(t+.14)
        # Keep the original gap to each bench and the four narrow walks.
        assert min(abs(x-cx),abs(z-cz))>2
        s.place(name,x,.18,z,.231+2.4*i,scale)
    moved=0
    for tri in g.parts['#758e51']:
        if len(tri)==52 and abs(tri[:,1:,1].mean()-.208)<.001:
            mi,ma=tri.min((0,1)),tri.max((0,1))
            if abs((mi[0]+ma[0])/2-cx)<.001 and abs((mi[2]+ma[2])/2-cz)<.001:
                g.parts['lawn:#73974d'].append(tri);moved+=1
                original=tri
    assert moved==1
    g.parts['#758e51']=[t for t in g.parts['#758e51']if t is not original]
    s.notes.append(dict(section='Green island shrubs',centres=22,role='All original planting centres, estimated crown form.'))

def _flowers(g):
    rng=Random(198824)
    green=('#536d2a','#73923a','#5c8434','#769f46','#869648')
    petal=('#a63258','#de647c','#c8495d','#dc7291','#b54452')
    # Small white rim and dark planting substrate set back from its edge.
    g.box(0,.014,0,1.05,.083,1.68,'#655039')
    for t in (-1,1):
        g.box(t*.535,.031,0,.069,.113,1.709,'#ece9e1')
        g.box(0,.033,t*.836,.997,.116,.067,'#e3e1df')
    for i in range(18):
        z=(i//3-2.5)*.244+rng.uniform(-.033,.033)
        x=(i%3-1)*.318+rng.uniform(-.02,.02)
        y=.12+rng.uniform(-.012,.056)
        g.orb(x,y,z,.202,.114,.197,rng.choice(green),5,3)
        for j in range(5):
            a=i+j*2*pi/5
            _leaf(g,(x,y+.041,z),0,a,.181,.066,.025+rng.uniform(-.03,.086),rng.choice(green))
        if (i%3==0 or i in [4,5,7,13,14,16]):
            for j in (-1,1):
                q=(x+.061*j,y+.149+rng.uniform(-.01,.046),z+.019*j)
                g.orb(*q,.081,.056,.078,rng.choice(petal),5,3)
                g.orb(q[0]+.012,q[1]+.043,q[2],.035,.023,.033,'#dda052',4,2)

def _bank(s):
    g=s.static
    name=s.kit('Stair planter blooms',_flowers)
    # Retire both solid placeholder strips in the first mesh, then remove
    # each of the 64 blocks on the east and 64 on the west by exact extents.
    def old(mat,v,lo,hi,mid):
        return (((np.abs(np.abs(v[:,:,0])-14.60)<.62)&(v[:,:,2]>-220)&(v[:,:,2]<-195.82)&
                 (v[:,:,1]>.1)&(v[:,:,1]<8.)).all(1))
    start=len(s.strip)
    s.edit({25},old,'hz-forum-retire-mono-planter')
    assert sum(e['removed']for e in s.strip[start:])==192
    colors=('#b7445b','#8aaf40','#d86a7e','#b4ad4e','#aa405a','#8ba646','#ce6675','#aaab45')
    counts=[0,0]
    for col in colors:
        keep=[]
        for t in g.parts.get(col,[]):
            v=t.reshape(-1,3);lo=v.min(0);hi=v.max(0)
            x,y,z=(lo+hi)*.5
            match=(len(t)==12 and abs(abs(x)-14.60)<.3 and -219.16<z<-196.2 and
                   np.allclose(hi-lo,[.367,.135,.27],atol=.0002))
            if match:counts[int(x>0)]+=1
            else:keep.append(t)
        g.parts[col]=keep
    assert counts==[64,64],counts
    for k in ('hz-C9','hz-forum-north-stairs'):
        g.stats[k]-=64*12
        assert g.stats[k]>=0
    for i in range(8):
        for j in (-1,1):
            s.place(name,14.6*j,.26+5.955*(4*i+3)/32+.513,-218.3+3*i,pi*(i%2==0) if j<0 else pi*(i%2==1))
    slopes=[t for t in g.parts['#769343'] if len(t)==2 and
            -221.18 < t[:,:,2].min() < -221.16 and 21.1<abs(t[:,:,0]).min()<21.2]
    assert len(slopes)==2,len(slopes)
    g.parts['lawn:#729044'].extend(slopes)
    g.parts['#769343']=[t for t in g.parts['#769343']if all(t is not a for a in slopes)]
    s.notes.append(dict(section='North forecourt flowers',boxes=16,role='Photographed planter rows. Colours, plant sizes and individual stems estimated.'))

def build(site):
    if site.key=='xueyuan':_green(site)
    if site.key=='hangzhou':_bank(site)
    # Remove empty colour buckets if a colour was exclusive to a retired box.
    for c in [key for key,v in site.static.parts.items() if not v]:del site.static.parts[c]
