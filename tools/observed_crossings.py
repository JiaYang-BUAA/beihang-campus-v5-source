"""Street-edge corrections at Shahe's west and second east entrances.

The existing gate records are registered only after the standard entries
pass.  As in observed_gates, add the near views from catalog(), once.
"""
from math import sin,cos,pi
from pathlib import Path
from collections import Counter
import json
import numpy as np
import shapely as sh
from shapely.geometry import Polygon,LineString,box

FILE='evidence/observed-crossings.json'
SECTION='Shahe | eastern and western approaches'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
WPOS=(-459.84,69.305)
ROAD='road:#737b7c'
CURB='#c9c5b9'
WHITE='#e2e0d4'
PAVE='#b9b6ab'
STREET='road:#727a7a'
EXTENT=box(-519.13,-475.13,519.13,483.13)


def _original_colour(site,mat):
    rgb=site.d['materials'][mat]['pbrMetallicRoughness']['baseColorFactor'][:3]
    return '#'+''.join('%02x'%round(255*(v*12.92 if v<=.0031308 else
                           1.055*v**(1/2.4)-.055))for v in rgb)


def _base(site):
    """Replace V4's shortcut across the public junction and move the
    illustrative frame with its cap and bases. Clip just the projecting
    ends of the existing canteen link, never an entire campus road.
    """
    g=site.static
    g.begin('Shahe | west gate schematic frame and alley cuts')
    totals=Counter()
    moved=Counter()

    def clip(tri,limit,col):
        out=[]
        for i,p in enumerate(tri):
            q=tri[(i+1)%3]
            if p[2]>=limit:out.append(p)
            if (p[2]>=limit)!=(q[2]>=limit):
                out.append(p+(q-p)*((limit-p[2])/(q[2]-p[2])))
        if len(out)>2:
            g.raw(out,[(0,j,j+1)for j in range(1,len(out)-1)],col)

    def cut(m,t,l,h,mid):
        span=(l[:,0]>-520.31)&(h[:,0]<-453.07)&(l[:,2]>56.91)&(h[:,2]<83.59)
        if m==1:span&=(l[:,1]>.0139)&(h[:,1]<.171)
        elif m==2:span&=(l[:,1]>.157)
        elif m==3:span&=(l[:,1]>.241)
        elif m==53:span&=(h[:,0]<-476.4)
        elif m!=10:span[:]=False
        totals['west']+=int(span.sum())
        col=_original_colour(site,m)
        if m in (10,53):
            # Do not move the speculative row of posts on the crossing.
            keep=span&(l[:,0]>-481)
            if keep.any():
                v=t[keep].astype('d')+[WPOS[0]+478.55,0,WPOS[1]-70.62]
                # V4's mat 53 is multiplied by vertex colours. Keep the
                # two original tones from shahe.side_access, not white.
                if m==53:
                    cap=v[:,:,1].min(1)>6.
                    groups=((v[cap],'#c8c5bb'),(v[~cap],'#c6bba8'))
                else:
                    groups=((v,col),)
                for part,colour in groups:
                    if len(part):
                        g.raw(part.reshape(-1,3),np.arange(part.size//3).reshape(-1,3),colour)
                moved[m]+=len(v)
        if m==2:
            links=(l[:,0]>-471.6)&(h[:,0]<-463.36)&(l[:,1]>.036)&(h[:,1]<.148)
            links&=(((l[:,2]>47.73)&(h[:,2]<60.84))|((l[:,2]>79.66)&(h[:,2]<90.81)))
            totals['links']+=int(links.sum())
            span|=links
        if m in (1,2,3,23,28):
            # The vertical extension of the short lane east of the dining
            # hall ends in a bend on the official map, not a squared stub.
            turn=(l[:,0]>470.41)&(h[:,0]<487.51)&(l[:,2]>-201.64)&(l[:,2]<-193.39)
            turn&=(h[:,1]<.27)
            for tri in t[turn].astype('d'):clip(tri,-193.39,col)
            span|=turn
            totals['turn']+=int(turn.sum())
        if m==23:
            edge=(l[:,0]>422.84)&(h[:,0]<424.)&(l[:,2]>-203.18)&(l[:,2]<-197.05)
            for tri in t[edge].astype('d'):clip(tri,-197.05,col)
            span|=edge
            totals['kerb']+=int(edge.sum())
        return span

    site.edit({1,2,3,10,23,28,53},cut,'sh-w1-intersection-and-dining-turn')
    assert totals['west']==432 and totals['links']==24,totals
    assert moved=={10:36,53:60},moved
    assert totals['turn'] and totals['kerb'],totals
    return dict(totals),sum(moved.values())


def _east_old(site):
    """Two well-defined sets of old paving. Preserve all of E1."""
    g=site.static
    parts={'Campus edge | approaches':('road:#737b7c','#b9b8af','#e1ddce','#e8dfc6'),
           'Shahe | pavement by the east entrance':('#c7c5b9','#b8b5a9','#a6a59d')}
    counts=[]
    def east(bounds):
        x,z,X,Z=bounds
        return 469.5<x and X<514.81 and -231.22<z and Z<-215.76
    for name,cols in parts.items():
        retired=0
        for col in cols:
            kept=[]
            for t in g.parts[col]:
                if len(t) in (2,8,12):
                    x,y,z=t.min((0,1));X,Y,Z=t.max((0,1))
                    if -.033<y and Y<.349 and east((x,z,X,Z)):
                        retired+=len(t)
                        continue
                kept.append(t)
            if kept:g.parts[col]=kept
            else:g.parts.pop(col,None)
        g.stats[name]-=retired
        counts.append(retired)
    assert counts==[58,124],counts
    site.masks[:]=[(p,k) for p,k in site.masks if k not in
                 ('gate access','Shahe | east second gate pavement') or not east(p.bounds)]
    return counts


def _paving(g,p,h,tone=PAVE,width=.18):
    if p.is_empty:return
    p=sh.set_precision(p.simplify(.002),.001)
    inner=sh.set_precision(p.buffer(-width,quad_segs=4).simplify(.002),.001)
    # The 6 mm recess meets the inner face of the kerb. A millimetre
    # grid keeps almost collinear long kerb runs stable in float32.
    g.poly(p.difference(inner),h,CURB,h+.084)
    g.poly(inner,h-.006,tone)


def _curve(points,r=2):
    a=np.asarray(points,dtype=float)
    for _ in range(r):
        a=np.vstack([a[0],np.stack([.76*a[:-1]+.24*a[1:],.24*a[:-1]+.76*a[1:]],axis=1).reshape(-1,2),a[-1]])
    return a.tolist()


def _zebra(g,start,end,axis,centre,n,width,level):
    pitch=(end-start)/n
    for k in range(n):
        t=start+pitch*(k+.5)
        if axis=='x':g.flat(t,centre,pitch*.46,width,level,WHITE)
        else:g.flat(centre,t,width,pitch*.46,level,WHITE)


def _west(s):
    """The actual gate lies on the east branch of a much larger junction.
    Keep the adjoining perimeter road, existing buildings and lamp positions.
    """
    from shapely.affinity import affine_transform
    g=s.static
    g.begin('Shahe | west junction, three crosswalks and refuges')
    # Local X is referenced to the median. Use the same small shear for
    # both branches, the paint and the median shoulders.
    slope=.0548
    def axis(z):return -491.4+slope*(z-65.)
    def shear(p):
        return affine_transform(p,[1.,slope,0.,1.,axis(0.),0.])
    width=15.22
    street=shear(box(-width,-482,width,490))
    north=_curve([(axis(50.9)+width,50.9),(-476.72,57.9),(-473.74,61.9),
                  (-469.64,63.98),(-465.29,64.27)])
    south=_curve([(-464.43,74.84),(-469.49,75.39),(-473.92,78.9),
                  (-474.96,83.45),(axis(86.52)+width,86.52)])
    # Keep the road inside the existing kerbs where ShaHang Middle
    # Street takes over. The inner arm has no zebra in the aerial.
    mouth=Polygon([(-481.11,50.9),*north,(-462.92,64.25),(-462.13,74.62),
                   *south,(-481.11,86.52)])
    outer=Polygon([(-523,53.8),(-514.16,53.8),(-511.15,49.46),(-506.99,48.34),
                   (-505.12,46.47),(-501.85,46.47),(-500.61,87.03),(-503.61,87.03),
                   (-508.84,82.16),(-511.44,78.28),(-523,78.28)])
    # Connect the ends of the old perimeter paving. No implication of
    # vehicular access at either of these short, unmarked returns.
    head=Polygon([(-472.67,48.16),(-464.23,48.09),(-464.15,61.65),
                  (-465.19,66.03),(-472.29,64.41)])
    tail=Polygon([(-469.02,72.32),(-461.54,74.99),(-461.54,81.98),(-459.21,85.03),
                  (-468.81,85.27)])
    surface=sh.union_all([street,outer,mouth,head,tail]).simplify(.002)
    cut=surface.intersection(EXTENT).simplify(.001)
    h=.109
    g.poly(cut,h,STREET,h+.083)

    # The public walk stays outside the existing campus perimeter lane.
    # The inset compensates for the model's thick inside kerbs.
    band=surface.buffer(2.24,quad_segs=5).difference(surface.buffer(-.021,quad_segs=4))
    keep=Polygon([(-525,-480),(-488.92,-480),(-476.86,-6),(-476.,42),
                  (-475.24,48),(-464.12,57.1),(-464.12,77.03),
                  (-472.46,86),(-464.98,265),(-449.36,487),(-525,487)])
    band=band.intersection(keep).intersection(EXTENT.buffer(-.038))
    # Two side aprons and the short pavement at the old portal. The old
    # frame is retained only as a scale indication at the new site.
    for z,Z in ((56.75,62.15),(77.79,82.63)):
        pad=box(-464.161,z,-456.337,Z)
        if z>70:pad=box(-461.127,z,-456.337,Z)
        band=band.union(pad.difference(surface.buffer(-.016)))
    _paving(g,band,.204,'#b6b3a9',.169)
    for z,Z in ((-479.,40.31),(93.35,486.)):
        p=LineString([(0,z),(0,Z)]).buffer(.914,quad_segs=6)
        verge=shear(p).intersection(EXTENT.buffer(-.061))
        g.poly(verge,.254,CURB,.217)
        g.poly(shear(p.buffer(-.149)).intersection(EXTENT.buffer(-.094)),.268,'lawn:#788657')
        # Solid limits along the median, dashed lane lines elsewhere.
        for key in (-1,1):
            x=1.19*key
            seg=shear(LineString([(x,z),(x,Z)]).buffer(.071,cap_style=2))
            g.poly(seg.intersection(EXTENT.buffer(-.041)),.123,'#ddce9f')
            for u in (4.59,8.02,11.46):
                for t in np.arange(z+.77,Z-2.6,7.94):
                    fl=shear(box(u*key-.064,t,u*key+.064,t+2.6))
                    if fl.bounds[2]<-519.13:continue
                    g.poly(fl.intersection(EXTENT.buffer(-.042)),.121,'#dcdacd')
    for z in (43.71,89.593):
        _zebra(g,axis(z)-15.03,axis(z)+15.03,'x',z,31,3.42,.123)
    for z,sign in ((40.89,-1.),(92.51,1.)):
        x=axis(z)
        g.flat(x+sign*7.42,z,12.014,.313,.125,WHITE)
    # The third crossing is on the campus-opposite side of the street.
    for i in range(32):
        z=50.14+i*1.005
        g.flat(axis(z)-16.182,z,3.516,.465,.124,WHITE)
    s.protect(cut,'Shahe | west public street',.02)


def _east(s):
    """Only the west carriageway of Beishahe Middle Road fits on this tile."""
    g=s.static
    g.begin('Shahe | east second transverse marking')
    street=box(506.13,-478.,523.,486.)
    top=_curve([(479.349,-228.642),(499.8,-228.685),
                (506.13,-228.683),(506.13,-236.9)],3)
    bot=_curve([(506.13,-210.15),(506.13,-218.49),
                (498.98,-218.489),(479.349,-218.453)],3)
    mouth=Polygon([*top,(508.,-236.9),(508.,-210.15),*bot])
    body=street.union(mouth)
    streetCut=body.intersection(EXTENT)
    g.poly(streetCut,.115,STREET,.202)
    # The original east entrance ten stripes and its entire approach
    # stay visible at their previous level. Do not put a second line or
    # footway across the termination of that branch.
    e1=box(480.,21.597,524.,45.842)
    lateral=box(501.233,-476.,506.218,485.)
    corner=body.buffer(2.631,quad_segs=6).intersection(box(479.384,-239.,506.198,-207.))
    margin=lateral.union(corner).difference(e1).difference(body.buffer(-.021))
    margin=margin.intersection(EXTENT.buffer(-.027))
    _paving(g,margin,.222,'#b8b2a6',.177)
    # Narrow, warm-toned paving beside the traffic lanes. The dark canopy
    # north of the road in the older aerial is not reintroduced.
    paving=box(502.311,-475.096,505.56,483.096).difference(e1.buffer(.026))
    g.poly(paving.intersection(margin.buffer(-.247)),.234,'#a58671')
    for z in (-229.981,-217.128):
        for k in range(10):
            g.flat(480.11+k*1.52,z,.031,2.114,.231,'#a5a096')
    _zebra(g,-228.355,-218.786,'z',498.104,11,4.76,.129)
    for start,end in ((-474.,-239.8),(-206.72,21.6),(45.86,481.8)):
        for x in (509.724,513.255,516.786):
            for z in np.arange(start+.63,end-2.7,8.21):
                g.flat(x,z+1.344,.131,2.689,.128,'#dad9d1')
    s.protect(streetCut,'Shahe | east second junction',.021)


def _canteen(s):
    """Short east-going lane towards the north-east corner of the dining
    hall. Rejoin the two retained roads at their measured mesh edges.
    """
    g=s.static
    g.begin('Shahe | north return at east dining hall')
    def arc(x,r):
        return [(x+r*cos(a),-193.352+r*sin(a))
                for a in np.linspace(-pi/2.,0.,11)]
    p=[(423.382,-204.23),(424.597,-203.788),(426.37,-203.684)]
    p+=arc(471.284,10.332)
    p+=arc(468.492,5.479)[::-1]
    p+=[(426.002,-198.805),(424.608,-198.361),(423.382,-197.169)]
    road=Polygon(p)
    # Join the two lower asphalt caps with a short roll at each end.
    # Assign the same values to the ends of the side faces.
    from sitekit import tri
    v,f=tri(road)
    y=np.minimum(.155,np.minimum(.119+.035*(v[:,0]-423.382),
                                  .112+.033*(-193.352-v[:,1])))
    verts=np.c_[v[:,0],y,v[:,1]]
    g.raw(verts,f[:,::-1],ROAD)
    for p1,p2 in zip(verts,np.roll(verts,-1,axis=0)):
        g.quad(p1,p2,(p2[0],-.084,p2[2]),(p1[0],-.084,p1[2]),ROAD)
    shoulders=road.buffer(.774,quad_segs=4).difference(road.buffer(-.018))
    shoulders=shoulders.intersection(box(425.561,-205.,484.,-193.409))
    _paving(g,shoulders,.232,'#bdb9ad',.151)
    # Short stone end pieces in the outer return show the change of
    # direction. They finish before the surviving side kerb.
    for i in range(1,10):
        theta=-pi/2+i*pi/20.
        d,e=cos(theta),sin(theta)
        def xy(r):return (471.284+r*d,-193.352+r*e)
        g.stroke(*xy(10.459),*xy(10.99),.242,.031,'#a39f93')
    s.protect(road,'Shahe | dining return',.08)


def _view(id,title,short,t,e,fov,aspect,source,text):
    return dict(id=id,title=title,code='refine-obs-crossings-'+short,target=t,eye=e,
                fov=fov,aspect=aspect,url=SRC[source]['url'],
                sourceTitle=SRC[source]['title'],description=text)


VIEWS=[
    _view('SH-W1','西门与北沙河西三路','west',
          [-479.71,1.38,67.86],[-516.722,49.211,103.308],55,1.39,'SH3.WORK',
          '沙航中街向西接到北沙河西三路。路口北、南、西三侧有横道，西门在路口东边的校道上。门架保留原模型的示意外形。'),
    _view('SH-E2','东2门前的短横道','east',
          [492.112,.943,-223.516],[516.512,26.119,-203.975],49,1.35,'SH.CROSS.E2',
          '北沙河中路沿校区东侧延伸。临路的暖色铺地在东2门前中断，短横道沿南北方向接到两边的人行道。'),
    _view('SH-E2','食堂北侧的转角','canteen',
          [459.415,.897,-200.81],[466.131,33.078,-239.871],54,1.44,'SH-26',
          '东2门南侧有一条短路，沿食堂北侧转向食堂与快递服务中心之间。转角依校图和相邻道路绘制。')
]


def catalog(byid,add,ref,pose):
    # This pass follows observed_gates; both ordinary gates already exist.
    k='SH.CROSS.E2'
    src=SRC[k]
    ref(k,src['title'],src['url'],src['note'],src['date'])
    west=byid['SH-W1']
    x,z=WPOS
    dx,dz=x-west['target'][0],z-west['target'][2]
    west['view']=[[round(u+dx,4),h,round(v+dz,4)]for u,h,v in west['view']]
    west['target']=[x,west['target'][1],z]
    bounds=[round(x-6.63,4),round(z-12.551,4),round(x+6.63,4),round(z+12.551,4)]
    X,Z,A,B=bounds
    west.update(bounds=bounds,foot=[dict(shell=[[X,Z],[A,Z],[A,B],[X,B]])],
                area=round((A-X)*(B-Z),2),top=6.61,
                position='沙航中街西端，北沙河西三路交叉口东侧。',
                facade='路口南北两边各有窄分隔带。西门的示意门架位于校内道路一侧。',
                limits='西门按校图和航片定位到一段门区。门架沿用旧模型的示意造型，实际外观和开放情况待核。')
    west['sourceIds']=list(dict.fromkeys([*west['sourceIds'],'SH3.WORK']))
    east=byid['SH-E2']
    east.update(facade='校道和北沙河中路交会处有短横道，沿街铺地在转角处加宽。',
                limits='按校图和影像估算东2门路口、路缘及食堂北侧的转角。门楼外观、实际通行安排待核。')
    east['sourceIds']=list(dict.fromkeys([*east['sourceIds'],k]))
    for row in VIEWS:
        b=byid[row['id']]
        code=row['code']
        assert all(q[3].get('code')!=code for q in b.get('near',[]) if len(q)>3)
        b.setdefault('near',[]).append(pose(row['title'],row['target'],row['eye'],
                                             row['fov'],row['aspect'],code))
        b.setdefault('fieldNotes',[]).append([row['title'],row['description']])
        b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),row['title']]))


def build(site):
    if site.key!='shahe':
        return []
    cuts,moved=_base(site)
    retired=_east_old(site)
    _west(site)
    _east(site)
    _canteen(site)
    site.notes.append(dict(section=SECTION,evidence=FILE,retired=cuts,
                           retiredApproaches=retired,reusedPortalTriangles=moved,
                           westMarkerXZ=list(WPOS),views=[v['code'] for v in VIEWS],
                           note='西门移出市政交叉口。门架造型沿用原示意。东2门和食堂的北侧支路按图接续。'))
    return []
