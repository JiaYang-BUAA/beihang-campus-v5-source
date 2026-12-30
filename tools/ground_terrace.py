"""Match the 15 crossings of the pre-existing aggregate paths and the
ten clipped hedge rows on the conference roof. Derive the openings from
the V4 walk centre lines. Widths and vegetation density are estimated.
"""
from math import sin
import numpy as np

ROWS=[117.2+8.04*j for j in range(5)]
CENTRES=(370.57,404.43)
PATHS=((-2.36,-1.82,-2.34,-3.88,-5.48,-6.19,-5.97,-5.,-4.47,-5.58),
       (2.96,3.54,2.64,1.21,-.41,-.74,1.37,4.16,5.03,4.68),
       (-4.02,-5.33,-5.87,-6.28,-5.87,-5.14,-5.56,-6.49,-7.38,-7.15))


def centres(index,z):
    curves=PATHS[:2] if not index else PATHS[2:]
    return [CENTRES[index]+float(np.interp(z,np.linspace(115.68,156.56,10),q))for q in curves]


def spans(index,z):
    left=CENTRES[index]-9.265
    for a,b in zip(centres(index,z-.82),centres(index,z+.82)):
        yield (left,min(a,b)-.635)
        left=max(a,b)+.635
    yield left,CENTRES[index]+9.265


def _bed(s,x,X,z,seed):
    g=s.static
    # The field is at +5.224. Keep the canopy above it and plant below it.
    g.box((x+X)*.5,5.471,z,X-x,.539,1.405,'hedge:#576d37')
    n=max(3,round((X-x)/.402))
    rng=np.random.default_rng(seed)
    cross=[(-.719,-.189),(-.703,-.091),(-.571,-.023),(-.235,.016),
           (.164,.011),(.522,-.015),(.705,-.081),(.714,-.207)]
    section=[]
    for j in range(n+1):
        xx=x+(X-x)*j/n
        height=5.848+rng.uniform(-.044,.049)
        section.append([(xx,height+dy+rng.uniform(-.032,.033),z+dz+rng.uniform(-.015,.015))
                       for dz,dy in cross])
    for a,b in zip(section,section[1:]):
        for i in range(len(cross)-1):
            g.quad(a[i],a[i+1],b[i+1],b[i],rng.choice(['hedge:#657f40','hedge:#617a3c','hedge:#6a8449']))
    for end in (0,-1):
        q=section[end]
        g.raw(q,[[0,i,i+1]for i in range(1,len(q)-1)],'hedge:#58703a')
    if z<126:
        for i in range(round((X-x)/.684)):
            xx=x+.402+i*.676
            if xx>X-.417:break
            s.place('Privet',xx,5.443,z+.374*sin(1.831*i),i+z,.772+.139*sin(i*2.11))


def build(s):
    assert s.key=='xueyuan'
    count=np.zeros((2,5),int)
    def retire(m,t,l,h,c):
        hit=np.zeros(len(l),bool)
        for i,x in enumerate(CENTRES):
            focus=(l[:,0]>x-9.295)&(h[:,0]<x+9.295)&(l[:,1]>5.17)&(h[:,1]<5.957)
            # Paths, lamp bases and skylight edges fall below this height.
            focus&=(l[:,1]>5.46)|((np.abs(l[:,1]-5.175)<.001)&((h[:,0]-l[:,0]+h[:,2]-l[:,2])>1.32))
            for j,z in enumerate(ROWS):
                old=focus&(l[:,2]>z-.762)&(h[:,2]<z+.762)
                count[i,j]+=old.sum();hit|=old
        return hit
    s.edit({59},retire,'Conference gardens | hedge faces crossing aggregate strips')
    assert (count==396).all(),count
    s.static.begin('Conference gardens | path breaks in ten hedges')
    for i in range(2):
        for j,z in enumerate(ROWS):
            for n,(x,X)in enumerate(spans(i,z)):
                _bed(s,x,X,z,107+i*93+j*4+n)
    s.notes.append(dict(section='Conference gardens | existing paths through hedges',
                   retired=count.tolist(),gaps=15,source='evidence/ground-pod.json'))
