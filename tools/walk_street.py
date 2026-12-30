"""Short facade, road and metadata helpers for the Xueyuan street survey.

Offsets are in metres in the model frame. A threshold is only a view of a
building exterior. No path is advertised as an accessible route.
"""
from collections import Counter
from math import atan2
import numpy as np
from shapely.geometry import box, Polygon
from refine_xy import Face

REVEAL='#4c585d'
FRAME='#b9c2c0'
PALE='#d2d4cf'
EDGE='#8c918d'


def replace(s, rules, label):
    """Match complete old triangles in just the survey layer, once each."""
    taken=Counter()
    def mask(mat,t,l,h,c):
        drop=np.zeros(len(t),dtype=bool)
        for name,(bounds,count,test) in rules.items():
            x,z,X,Z,b,y=bounds
            pick=((l[:,0]>x)&(l[:,2]>z)&(h[:,0]<X)&(h[:,2]<Z)&
                  (l[:,1]>b)&(h[:,1]<y))
            if test is not None:pick &= test(l,h,c)
            assert not np.any(pick&drop)
            drop|=pick
            taken[name]+=int(pick.sum())
        return drop
    s.edit({59},mask,label)
    assert taken=={k:n for k,(_,n,_) in rules.items()},dict(taken)
    return dict(taken)


def place(s,f,name,u,y,d=0,scale=1):
    s.place(name,*f.p(u,y,d),atan2(-f.nx,f.nz),scale)


def glazing(f,u,y,w,h,d=.02,light=FRAME,tone='#385565',split=True):
    # Inside returns, weather strip and a projecting sill on an inset sash.
    f.pane(u,y,d,w+.123,h+.11,REVEAL)
    f.pane(u,y,d+.016,w-.068,h-.045,tone)
    for sign in (-1,1):
        f.box(u+sign*(w/2+.024),y,d+.073,.081,h+.164,.176,light)
        f.box(u,y+sign*(h/2+.012),d+.063,w+.017,.071,.134,light)
    f.box(u,y-h/2-.067,d+.131,w+.298,.083,.298,EDGE)
    f.pane(u,y+h*.236,d+.063,w-.01,.057,light)
    if split:f.pane(u,y-h*.131,d+.076,.065,h*.731,light)


def portal(f,b,w,h,d=-.32,metal='#879393',glass='#314553'):
    """Recessed exterior joinery. Back wall is cut separately at the recess."""
    t=b+h
    f.box(0,b+h/2,d-.047,w+.019,h,.079,'#242f38')
    for i in range(4):
        u=(i-1.5)*w/4
        f.pane(u,b+h/2,d+.017,w/4-.061,h-.098,glass if i in (1,2) else '#415763')
        f.pane(u,b+.258,d+.047,w/4-.039,.317,'#596667')
    for u in np.linspace(-w/2,w/2,5):
        f.box(u,b+h/2,d+.05,.076,h,.085,metal)
    for j,y in enumerate((b+.063,b+h*.793,t-.023)):
        f.box(0,y,d+.087,w+.069,.079,.083,metal)
    for sign in (-1,1):
        u=sign*.142
        f.box(u,b+1.22,d+.25,.043,.76,.046,'#dad7c9')
        for y in (b+.875,b+1.565):
            f.box(u,y,d+.152,.043,.037,.198,metal)
        f.box(sign*(w/2+.035),b+h/2,d/2+.059,.144,h+.178,-d+.169,metal)
    f.box(0,t+.055,d/2+.068,w+.236,.119,-d+.168,metal)
    f.box(0,b-.036,d/2+.11,w+.233,.089,.28-d,'#8e9289')


def surround(g,p,h,colour,base=.452):
    g.poly(p,h,colour,h+.19)
    rim=p.buffer(.035,join_style=2).difference(p.buffer(-.046,join_style=2))
    g.poly(rim,base,'stone:#858580',base+.21)


def inset(g,p,f,w,depth,t,h,colour,base=.452):
    """Slab with an exterior recess and a solid lintel over it."""
    q=Polygon([(x,z) for x,_,z in (f.p(u,0,d)for u,d in
               ((-w/2,.12),(w/2,.12),(w/2,-depth),(-w/2,-depth)))])
    assert abs(q.intersection(p).area-depth*w)<.002
    cut=p.difference(q)
    surround(g,cut,h,colour,base)
    f.box(0,(t+h-.03)/2,-depth/2-.008,w+.012,h-t-.03,depth+.016,colour)


def course(g,p,h,c,edge='#aeb1a9',rise=.29):
    cap=p.buffer(.119,join_style=2)
    g.poly(cap,h+.048,c,.134)
    g.poly(cap.buffer(-.021,join_style=2).difference(cap.buffer(-.269,join_style=2)),
           h+rise,edge,rise-.024)
    g.poly(cap.difference(cap.buffer(-.285,join_style=2)),h+rise+.05,'#c9c9c1',.083)


def surface(g,ring,y,tint='#b9b7af',gap=1.92,width=.025,level=-.194):
    """Pavers clipped around walls and tree basins. Stop lines at the kerb."""
    from shapely.geometry import LineString
    g.poly(ring,y,'walk:'+tint,y-level)
    if not gap:return
    x,z,X,Z=ring.bounds
    for flip in (False,True):
        a,b,lo,hi=(x,X,z,Z) if not flip else (z,Z,x,X)
        for u in np.arange(a+gap,b-.05,gap):
            ends=[(u,v)if not flip else (v,u)for v in (lo-1,hi+1)]
            path=LineString(ends).intersection(ring)
            for fragment in getattr(path,'geoms',[path]):
                if fragment.geom_type!='LineString' or fragment.length<.076:continue
                A,B=fragment.coords[0],fragment.coords[-1]
                g.stroke(*A,*B,y+.011,width,'#93948f')


def metadata(b,shape,h,description,limits,aliases=(),**attrs):
    from shapely.geometry.polygon import orient
    polys=shape if isinstance(shape,(list,tuple)) else [shape]
    def shell(p):
        q=orient(p,sign=-1)
        return dict(shell=[[round(x,3),round(z,3)]for x,z in list(q.exterior.coords)[:-1]])
    x,z,X,Z=zip(*(p.bounds for p in polys))
    b.update(foot=[shell(p)for p in polys],bounds=[min(x),min(z),max(X),max(Z)],top=h,
             area=round(sum(p.area for p in polys),2),geometryUpdated=True,facade=description,limits=limits,
             aliases=list(dict.fromkeys([*b.get('aliases',[]),*aliases])),**attrs)
    if b.get('view'):
        b['distance']=round(float(np.linalg.norm(np.subtract(*b['view']))),2)


def attach(byid,ref,records,ident,keys,namespace):
    b=byid[ident]
    ids=[]
    for k in keys:
        row=records['sources'][k]
        code='WALK.'+namespace+'.'+k.upper()
        ref(code,row['title'],row['url'],row['note'],row['date'])
        ids.append(code)
    b['sourceIds']=list(dict.fromkeys([*ids,*b['sourceIds']]))
    return b


def views(records,label):
    out=[]
    for v in records['views']:
        src=records['sources'][v['source']]
        out.append(dict(id=v['id'],title=v['title'],target=v['target'],eye=v['eye'],
                        fov=v['fov'],aspect=v['aspect'],description=v['description'],
                        code='refine-obs-'+label+'-'+v['key'],sourceTitle=src['title'],url=src['url']))
    return out
