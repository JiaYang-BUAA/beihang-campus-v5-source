"""Xueyuan Dayuncun: revise the ten crowns in their original local frames.

Retain the surveyed blocks and the four lower wings. A local axis u follows
the main row, positive d faces the common garden, and y is the elevation.
"""
from collections import Counter
from math import cos, sin, radians, hypot, pi
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from shapely.geometry import Point, Polygon, box
from sitekit import parts, read, rings, tri
from refine_xy import _DAY, Face
import td_signs

DATA = Path(__file__).resolve().parents[1]/'evidence'/'observed-village.json'
# Registered high-end pier, then coordinate of the low leading edge of the
# blade. The equipment bays constrain the pier to the nearest clear interval.
CROWNS = ((1.435,-23.66),(3.87,-22.16),(1.945,-18.24),
          (-1.94,20.66),(-3.86,20.74),(-3.975,22.68),
          (10.345,-19.62),(6.935,-18.11),(7.435,-17.64),(4.935,-20.09))
STONE='#d7d8d1'
IVORY='#e4e4db'
GLASS='pane:#425c69'
SILVER='#a9b0ad'


class Block:
    def __init__(self,n):
        self.n=n
        x,z,w,t,degrees,k=_DAY[n-1]
        self.x,self.z,self.w,self.t,self.k=x,z,w,t,k
        self.a=radians(degrees)
        self.c,self.s=cos(self.a),sin(self.a)
        self.h=k*3.22+.02 if n<=6 else k*3.25+.7
        self.dir=1 if n<=6 else -1
        self.mirror=-1 if n in (4,5,6) else 1
        self.u,self.low=CROWNS[n-1]
        self.length=abs(self.low-self.u)

    def p(self,u,y,d):
        v=d*self.dir
        return self.x+self.c*u-self.s*v,y,self.z+self.s*u+self.c*v

    def local(self,v):
        x,z=v[...,0]-self.x,v[...,2]-self.z
        return x*self.c+z*self.s,(z*self.c-x*self.s)*self.dir

    def front(self,g):
        return Face(g,self.x,self.z,-self.s*self.dir,self.c*self.dir)


def _retire(s):
    cnt=Counter()
    def select(m,V,l,h,mid):
        out=np.zeros(len(V),dtype=bool)
        for n in range(1,11):
            b=Block(n)
            local=((abs(mid[:,0]-b.x)<32)&(abs(mid[:,2]-b.z)<23)&
                   (l[:,1]>b.h-.22)&(h[:,1]<b.h+7.))
            ii=np.flatnonzero(local)
            if len(ii):
                u,d=b.local(V[ii])
                # End walls, roof plane and parapets lie outside this envelope.
                take=((abs(u)<b.w*.455)&(abs(d)<5.1)).all(1)
                out[ii[take]]=True
                cnt[n]+=int(take.sum())
        # V4 assigned the vertical name from an oblique courtyard photograph
        # to wing 2. The full photo places it on the adjacent central pair.
        ii=np.flatnonzero((abs(mid[:,0]+248.3)<7)&(abs(mid[:,2]-377.)<4)&
                          (l[:,1]>14.7)&(h[:,1]<26.6))
        if len(ii):
            u,d=Block(2).local(V[ii])
            chosen=(abs(d-31.68)<.002).all(1)
            out[ii[chosen]]=True
            cnt['old letters']+=int(chosen.sum())
        return out
    s.edit({59},select,'Dayuncun | former roof plates and misplaced lettering')
    assert [cnt[n] for n in range(1,11)]==[1480]*8+[1492,1480],cnt
    assert cnt['old letters']==304,cnt
    return {str(k):v for k,v in cnt.items()}


def _retarget_stairs(g):
    """Re-register the earlier detailed glazed risers on 7–10 without
    duplicating a single sill, window, panel or end-wall face."""
    colors=('#d6d8d6','#e1e0d9','#a5aba6','#425d67','#cdd3ce',
            '#d4d5ce','#838c8d','#bfc7c4')
    count=Counter()
    for col in colors:
        for t in g.parts.get(col,()):
            if len(t) not in (2,12):
                continue
            x,_,z=t[0,0]
            if not (-433.<x<-267. and 381.<z<500.):
                continue
            for num in range(7,11):
                b=Block(num)
                old=.347*b.w
                u,d=b.local(t)
                if np.max(np.abs(u-old))>2.842 or d.min()<b.t/2-.042 or d.max()>b.t/2+1.481:
                    continue
                delta=b.u-old-.119*(u-old)
                t[:,:,0]+=delta*b.c
                t[:,:,2]+=delta*b.s
                count[num]+=len(t)
                break
    for n in range(7,11):
        b=Block(n)
        assert count[n]==50+8*b.k,(n,count)
        # Put back the previous louvre faces that had been hidden by the
        # old offset stair. The underlying equipment boxes are retained.
        f=b.front(g)
        for u in np.arange(-b.w/2+3,b.w/2-1.5,6.41):
            if abs(u-.347*b.w)>=2.93:
                continue
            for y in np.linspace(2.18,b.h-1.72,b.k):
                f.pane(-u,y-.514,b.t*.5+.961,.854,.623,'#a99f80')
                for dy in (-.159,.116):
                    f.pane(-u,y-.514+dy,b.t*.5+.979,.82,.074,'#ddd7bc')
    return {str(k):v for k,v in count.items()}


def _shaft(g,b):
    h,u=b.h,b.u
    side=b.dir
    f=b.front(g)
    center=u*side
    # Full-height pilasters in the two end blocks. In 2–5 retain the entry
    # structure and the pergola above the lower, transverse wing.
    if b.n<=6:
        y0=.117 if b.n in (1,6) else min(29.17,h-.016)
        front=b.t*.5+(.951 if b.n in (1,6) else .615)
        f.box(center,(h+y0)*.5,front-.559,4.807,h-y0+.015,1.122,STONE)
        for k in range(b.k):
            y=h*(k+.532)/b.k
            if y-1.291<y0:
                continue
            f.pane(center-.88,y,front+.038,1.043,1.457,GLASS)
            f.pane(center+.547,y,front+.041,1.273,1.753,GLASS)
            for a in [-.88,.547]:
                f.pane(center+a,y+.026,front+.063,.052,1.457,IVORY)
            f.pane(center+.547,y+.421,front+.079,1.246,.051,IVORY)
            f.pane(center,y-1.274,front+.052,4.735,.047,'#abaea6')
        f.box(center-1.89,(h+y0)*.5,front+.066,.912,h-y0+.032,.148,IVORY)
        f.box(center+1.817,(h+y0)*.5,front+.065,1.045,h-y0+.031,.14,IVORY)
    else:
        front=b.t*.5+1.112

    # The solid riser extends out to the garden face. Two narrow, stacked
    # openings continue the shaft past the roof line. The outer blade stops at
    # the far edge of the riser instead of spanning the uncovered service roof.
    d0=-2.52
    cap=h+6.777
    f.box(center,(h+cap-.179)*.5,(front+d0)*.5,4.673,cap-h-.059,front-d0,STONE)
    f.box(center,cap-.088,(front+d0)*.5,4.811,.176,front-d0+.188,'#c4c7c0')
    for sign in (-1,1):
        f.box(center+sign*1.84,h+3.352,front+.056,.946,6.625,.145,IVORY)
    for y in (h+1.451,h+4.452):
        f.pane(center,y,front+.022,1.235,1.162,'#455c64')
        f.pane(center,y+.105,front+.047,.054,.966,'#b7c2bb')
        f.pane(center,y+.289,front+.049,1.249,.048,IVORY)
        f.blade(center,y-.604,front,front+.198,1.326,'#a7aaa3')
        f.pane(center,y,d0-.019,1.195,1.092,'#546974')
    # Thin leading rib visible above the continuous return.
    f.box(center-1.803,cap-.804,front+.029,1.097,1.833,.316,IVORY)


def _blade(g,b):
    """Curved, perforated sheet, with only the physical edges skinned."""
    north=b.n<=6
    roof='steel:#be7660' if north else 'steel:#d3d4ce'
    edge='#875849' if north else '#949e9e'
    frame='#b9c2bf'
    a,z=-b.length,4.017
    radius=2.702 if b.length>=22 else 2.398
    circle=-5.813
    def pt(t,d,lift=0.):
        rise=.608+5.946*(1.-((z-t)/(z-a))**1.88)
        return b.p(b.u+t*b.mirror,b.h+rise+lift,d)
    skin=box(a,-4.376,z,4.376)
    # Rectangular bite at the staircase. The end folds back beyond the core.
    skin=skin.difference(box(-2.381,-2.556,2.381,4.471))
    skin=skin.difference(Point(circle,0).buffer(radius,quad_segs=10))
    slot=np.linspace(a+max(3.52,b.length*.201),circle-radius-1.839,6)
    half=min(.694,(slot[1]-slot[0])*.315)
    for u in slot:
        skin=skin.difference(box(u-half,-2.521,u+half,2.521))
    assert len(skin.interiors)==7 and skin.is_valid
    # Split the two faces at common chord stations. Internal cuts do not
    # get side walls. Each opening has one continuous fascia and an open sky.
    cuts=sorted({a,z,*np.linspace(a,z,15),-2.381,2.381})
    def dual(t,d,lift):
        return np.array([pt(u,v,lift) for u,v in zip(t,d)])
    for left,right in zip(cuts,cuts[1:]):
        for patch in parts(skin.intersection(box(left,-4.8,right,4.8))):
            p,indices=tri(patch)
            if not len(indices):
                continue
            g.raw(dual(*p.T,.153),indices[:,::-1],roof)
            g.raw(dual(*p.T,-.043),indices,edge)
    for ring in rings(skin):
        for p,q in zip(ring,np.roll(ring,-1,axis=0)):
            points=[p,q]
            if abs(q[0]-p[0])>.00001:
                points.extend(p+(q-p)*((t-p[0])/(q[0]-p[0])) for t in cuts
                              if min(p[0],q[0])+.00001<t<max(p[0],q[0])-.00001)
                points.sort(key=lambda v:v[0])
            for r,t in zip(points,points[1:]):
                g.quad(pt(*r,-.043),pt(*t,-.043),pt(*t,.153),pt(*r,.153),edge)
    for left,right in zip(cuts,cuts[1:]):
        for sign in (-1,1):
            if sign==1 and left>=-2.381 and right<=2.381:
                continue
            g.beam(pt(left,sign*4.356,.014),pt(right,sign*4.356,.014),.139,.256,edge)
    # The circular rim follows the actual aperture; the cross ribs sit below
    # the plate, inside the structural zone and outside the six slots.
    for i in range(40):
        t,s=pi*i/20,pi*(i+1)/20
        g.beam(pt(circle+radius*cos(t),radius*sin(t),.161),
               pt(circle+radius*cos(s),radius*sin(s),.161),.104,.087,frame)
    feet=np.linspace(a+.61,-2.624,5)
    for i,(left,right) in enumerate(zip(feet,feet[1:])):
        u=(left+right)*.5
        for d in (-3.866,3.866):
            foot=b.p(b.u+u*b.mirror,b.h+.049,d)
            for t in (left,right):
                g.beam(foot,pt(t,d,-.074),.145,.163,frame)
            g.box(*foot,.522,.192,.49,'#aeb4ae')
        if i:
            g.beam(pt(left,-4.172,-.124),pt(left,4.172,-.124),.147,.181,'#8e9a9a')
    _shaft(g,b)


def _letters(g,b):
    """Photographed shaft names on the two sides of the central court."""
    f=b.front(g)
    def raw(v,faces,color):
        u,y,d=np.asarray(v).T
        g.raw(np.stack(b.p(u,y,d),axis=-1),faces,color)
    ink=SimpleNamespace(raw=raw)
    # The old name remained on wing 2 because the building number in the
    # detail photograph was read out of context. Do not repeat it on 2 or 5.
    for j,ch in enumerate('大运村公寓'):
        p=(-3.746,24.201-2.057*j,31.584)
        td_signs.text(ink,ch,p,1.532,'#476e82','south')
    # The sign has a round light disc above it; the logo detail is unresolved.
    g.pipe(b.p(-3.746,26.46,31.469),b.p(-3.746,26.46,31.561),.863,'#97a29f',24)
    g.pipe(b.p(-3.746,26.46,31.552),b.p(-3.746,26.46,31.586),.752,'#dfdfd8',24)
    f.box(4.678,13.327,31.506,1.149,.797,.123,'#dad8c9')
    f.pane(4.429,13.327,31.581,.531,.655,'#5a7072')
    td_signs.text(ink,str(b.n),(4.938,13.327,31.587),.328,'#913e36','south')


def _return_edges(i,j):
    left,right=Block(i),Block(j)
    def points(b,sign):
        return [b.p(sign*(b.w/2-.137),0,k*b.dir*(b.t/2+.026)) for k in (-1,1)]
    a,b=points(left,1),points(right,-1)
    quad=Polygon([(x,z) for x,y,z in [a[0],b[0],b[1],a[1]]])
    assert quad.is_valid and quad.area>1
    return left if left.h<=right.h else right, quad


# Every joint below appears as a shared wall in both the campus map and
# the aerial views. The large opening between 3 and 4 remains open.
JOINTS=((6,5),(5,4),(3,2),(2,1),(7,8),(8,9),(9,10))


def _returns(g):
    """Continue the low member to its neighbour without moving either wing."""
    for i,j in JOINTS:
        b,quad=_return_edges(i,j)
        g.poly(quad,b.h,'#989f98')
        coords=list(quad.exterior.coords)
        for a,c in [(coords[0],coords[1]),(coords[2],coords[3])]:
            dx,dz=c[0]-a[0],c[1]-a[1]
            span=hypot(dx,dz)
            f=Face(g,(c[0]+a[0])/2,(c[1]+a[1])/2,dz,-dx)
            f.pane(0,(b.h-.134)*.5,0,span,b.h+.134, '#deded6' if i<7 else '#dfdcda')
            f.pane(0,1.572,.063,span,3.134,'#797f84')
            f.box(0,b.h+.086,.043,span+.043,.417,.329,IVORY)
            # Preserve the adjoining tower's original grid on wide infill;
            # narrow panel joints have no additional openings.
            n=int((span-.564)/2.984)
            if n<1:
                continue
            pitch=(b.h-.06)/b.k
            for u in ((np.arange(n)+.5)/n-.5)*(span-.61):
                for level in range(b.k):
                    y=.06+(level+.54)*pitch
                    f.pane(u,y,.089,1.78,1.739,IVORY)
                    f.pane(u,y,.117,1.617,1.584,GLASS)
                    f.pane(u,y,.14,.063,1.584,'#b5c3bd')
                    f.pane(u,y+.391,.144,1.628,.044,'#b5c3bd')


def build(s):
    if s.key!='xueyuan':
        return []
    data=read(DATA)
    removed=_retire(s)
    g=s.static
    g.begin('Dayuncun | south stair housings')
    shifted=_retarget_stairs(g)
    for n in range(1,11):
        g.begin('Dayuncun | SS'+str(130+n)+' roof')
        _blade(g,Block(n))
    g.begin('Dayuncun | named courtyard walls')
    for n in (3,4):
        _letters(g,Block(n))
    g.begin('Dayuncun | staggered roof junctions')
    _returns(g)
    s.notes.append(dict(section='Dayuncun | courtyard and roof study',removed=removed,
                        shifted=shifted,source='evidence/observed-village.json'))
    entries=[]
    for v in data['views']:
        src=data['sources'][v['source']]
        entries.append(dict(id=v['id'],title=v['title'],code='refine-obs-village-'+v['key'],
                            target=v['target'],eye=v['eye'],fov=v['fov'],aspect=v['aspect'],
                            description=v['description'],url=src['url'],sourceTitle=src['title']))
    return entries


def catalog(byid,add,ref,pose):
    data=read(DATA)
    photo=data['sources']['university']
    ref('XY3.DAYUNI',photo['title'],photo['url'],photo['observation'],photo['date'])
    for n in range(1,11):
        bid='SS'+str(130+n)
        b=byid[bid]
        info=data['buildings'][bid]
        for key in info['sources']:
            src=data['sources'][key]
            linked=['SITE.XY.OBS-VILLAGE-'+r['key'].upper() for r in data['views']
                    if r['id']==bid and r['source']==key]
            code=next((t for t in linked if t in b['sourceIds']),'XY.VILLAGE.'+key.upper())
            ref(code,src['title'],src['url'],src['observation'],src['date'])
            if code not in b['sourceIds']:
                b['sourceIds'].append(code)
        if n==2:
            b['work']=b.get('work','').replace('、顶格架及竖写楼名','和顶格架')
        if n in (3,4):
            b['facade']+='朝向中央庭院的短翼端墙上有竖排的“大运村公寓”。'
        b.update(top=round(Block(n).h+6.89,3),geometryUpdated=True,
                 roof=info['roof'],latestChange=info['work'])
        b['limits']+='屋盖跨度、竖井宽度和接缝位置为影像估计值。'
    # Include the new shared walls in the lower building's pick footprint.
    for i,j in JOINTS:
        owner,poly=_return_edges(i,j)
        b=byid['SS'+str(130+owner.n)]
        b['foot'].append(dict(shell=[list(p) for p in list(poly.exterior.coords)[:-1]]))
    from shapely.ops import unary_union
    for n in range(1,11):
        b=byid['SS'+str(130+n)]
        domain=unary_union([Polygon(k['shell']) for k in b['foot']])
        b.update(bounds=[round(x,3) for x in domain.bounds],area=round(domain.area,2))
