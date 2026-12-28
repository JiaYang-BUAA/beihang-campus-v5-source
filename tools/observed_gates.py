"""Public street and forecourt details, Shahe. See observed-gates.json.

The map and the model use campus axes. Z increases toward the south.
Keep place IDs and all previous views. The secondary gate records are
created by site_gates.catalog after the normal near-view loop.
"""
from pathlib import Path
import json
from math import atan2,hypot,pi

FILE='evidence/observed-gates.json'
SOURCES=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
SECTION='Shahe | gate forecourts'
SOUTH=206.55
NORTH=208.25


def _old_approaches(s):
    """Remove only the short site_gates strips being realigned. Each box
    or marking is checked as a whole so no old side face is left behind.
    """
    g=s.static
    boxes=((200.42,-463.93,213.,-435.61),(207.64,409.65,220.77,452.85),
           (-165.97,-463.67,-151.45,-439.71))
    def inside(shape,limits):
        x,z,X,Z=shape
        return any(a<x and b<z and X<c and Z<d for a,b,c,d in limits)
    removed=0
    for mat in ('road:#737b7c','#b9b8af','#e1ddce','#e8dfc6'):
        retained=[]
        for group in g.parts[mat]:
            keep=True
            if len(group) in (2,12):
                lo=group.min((0,1));hi=group.max((0,1))
                limits=(lo[0],lo[2],hi[0],hi[2])
                if inside(limits,boxes) and lo[1]>-.045 and hi[1]<.36:
                    keep=False
            if keep:
                retained.append(group)
            else:
                removed+=len(group)
        g.parts[mat]=retained
    assert removed==154, ('Unexpected Shahe approach geometry',removed)
    g.stats['Campus edge | approaches']-=removed
    s.masks[:]=[(q,label) for q,label in s.masks
                if label!='gate access' or not inside(q.bounds,boxes)]
    return removed


def _trim_curbs(s):
    """Cut the obsolete curb lines at two junctions, leaving the long
    unmodified portions of the same triangles where they were surveyed.
    """
    import numpy as np
    g=s.static
    g.begin('Shahe | kerbs at two crossings')
    rgb=s.d['materials'][23]['pbrMetallicRoughness']['baseColorFactor'][:3]
    color='#'+''.join('%02x'%round(255*(v*12.92 if v<=.0031308 else 1.055*v**(1/2.4)-.055)) for v in rgb)
    def append(triangle,axis,a,sign):
        out=[]
        for i,P in enumerate(triangle):
            Q=triangle[(i+1)%3]
            p=(P[axis]-a)*sign>=0
            q=(Q[axis]-a)*sign>=0
            if p:out.append(P)
            if p!=q:out.append(P+(Q-P)*((a-P[axis])/(Q[axis]-P[axis])))
        if len(out)>2:
            g.raw(out,[(0,j,j+1)for j in range(1,len(out)-1)],color)
    def parts(mat,t,lo,hi,mid):
        wide=hi[:,0]-lo[:,0]
        low=(lo[:,1]>.058)&(hi[:,1]<.262)
        south=(lo[:,2]>403.89)&(hi[:,2]<415.4)&(wide>424)&low
        north=(lo[:,2]>-443.1)&(hi[:,2]<-434.08)&(wide>295)&low&(lo[:,0]>-155.1)&(lo[:,0]<-154.3)
        west=(lo[:,2]>-443.1)&(hi[:,2]<-434.08)&(wide>295)&low&(hi[:,0]>-164.3)&(hi[:,0]<-163.9)
        inner=(lo[:,2]>-438.01)&(lo[:,2]<-437.6)&(hi[:,2]>-263.6)&(hi[:,2]<-263.39)&(lo[:,0]>-154)&(hi[:,0]<-141.51)&low
        turn=(lo[:,2]>-454.04)&(hi[:,2]<-435.83)&(lo[:,0]>-167.8)&(hi[:,0]<-150.98)&low
        for a in t[south].astype(float):
            append(a,0,197.93,-1);append(a,0,215.172,1)
        for a in t[north].astype(float):append(a,0,-140.65,1)
        for a in t[west].astype(float):append(a,0,-167.083,1)
        for a in t[inner].astype(float):append(a,2,-430.18,1)
        return south|north|inner|turn|west
    s.edit({23},parts,'sh-gates-kerb-crossings')


def _pavement(g,plate,level,edge=.165):
    """A single clean horizontal surface, with a narrow stone outer course."""
    inside=plate.buffer(-edge,quad_segs=4)
    g.poly(plate.difference(inside),level,'#c7c5b9',.285)
    g.poly(inside,level,'#b8b5a9')


def _secondary(s,north):
    """Run both ends of Shahang Middle Road into the existing road axis.
    Do not assign a building height or an architectural portal to Gate 2.
    """
    from shapely.geometry import box
    from shapely import union_all
    g=s.static
    g.begin('Shahe | '+('north' if north else 'south')+' second gate pavement')
    x=NORTH if north else SOUTH
    sign=-1 if north else 1
    z=-442.861 if north else 414.87
    end=-464.12 if north else 453.067
    h=.135
    def line(a,b,d,D):
        A,B=sorted((z+sign*d,z+sign*D))
        return box(x+a,A,x+b,B)
    L=abs(end-z)
    street=line(-5.96,5.96,-.135 if north else -10.947,L)
    wings=union_all([line(-8.82,-5.934,0,L-2.4),line(5.934,8.82,0,L-2.4)])
    # Flared edge on the side of the outer road. Keep the major crossing
    # unmarked where there are shadows instead of identifiable features.
    flare=line(-9.01,9.01,L-2.46,L)
    road=street.union(flare)
    if not north:
        # Hide the old east-west dashed line in the newly joined intersection.
        road=road.union(line(-8.706,8.706,-9.6,-.246))
    g.poly(road,h,'road:#737b7c',.222)
    wings=wings.difference(road.buffer(-.009))
    _pavement(g,wings,.254)
    for side in (-1,1):
        u=x+side*6.097
        g.box(u,.152,z+sign*(L-2.378)/2,.242,.242,L-2.38,'#bfbeb3')
        for i in range(int((L-2.8)/1.5)):
            g.flat(x+side*7.482,z+sign*(1.162+1.5*i),2.328,.022,.263,'#a29f95')
    # The internal road uses an interrupted centre stripe.
    for j in range(0,int(L-2.9),6):
        g.flat(x,z+sign*(j+1.897),.14,2.89,h+.012,'#e1decf')
    s.protect(road.union(wings),'Shahe | second gate pavement',.12)


def _north(s):
    from shapely.geometry import box,LineString
    from shapely import union_all
    g=s.static
    g.begin('Shahe | north bend and street corner')
    # The university aerial and the winter image show a short offset
    # from the gate to the road beside the north wing of the hotel.
    path=LineString([(-161.08,-462.75),(-159.42,-451.021),(-158.52,-446.59),
                     (-157.44,-443.28),(-155.68,-440.77),(-151.96,-438.79),
                     (-149.36,-436.878),(-148.12,-434.848),(-147.94,-430.14)])
    crossing=box(-167.224,-442.93,-140.51,-434.262)
    road=union_all([path.buffer(4.863,cap_style='flat',quad_segs=5),crossing,
                    box(-153.129,-438.74,-142.812,-430.13)])
    road=road.buffer(.576,quad_segs=4).buffer(-.576,quad_segs=4)
    g.poly(road,.143,'road:#777d7c',.237)
    # A rounded, light-coloured verge follows the change of bearing.
    margin=road.buffer(2.723,quad_segs=5).difference(road.buffer(-.01))
    margin=margin.intersection(box(-167.04,-462.3,-140.715,-430.2))
    _pavement(g,margin,.245,.146)
    # The transverse white stripes are visible on the west branch. Keep
    # clear of the old broken centre line and of the kerb returns.
    for i in range(9):
        g.flat(-169.756,-441.958+i*.844,3.29,.338,.138,'#d9d8cb')
    for u,v,U,V in [(-160.807,-460.717,-160.388,-457.754),
                    (-159.848,-454.138,-159.384,-450.873),
                    (-159.059,-449.082,-158.471,-446.518)]:
        g.stroke(u,v,U,V,.155,.128,'#dedaca')
    s.protect(road.union(margin),'Shahe | north bend',.063)


def _east(s):
    from shapely.geometry import box
    g=s.static
    g.begin('Shahe | pavement by the east entrance')
    # At the east entrance V4 already has a road and a set of pillars.
    # The 2026 overhead view shows the perpendicular band in the outer
    # pavement. Do not project the pillars onto other gates.
    for k in range(10):
        g.flat(494.61,29.065+k*1.005,2.868,.468,.284,'#d8d7c9')
    for z,Z in ((21.861,28.205),(38.858,45.38)):
        q=box(486.26,z,517.12,Z)
        _pavement(g,q,.269,.211)
        for i in range(18):
            g.flat(487.37+i*1.699,(z+Z)/2,.027,Z-z-.412,.277,'#a3a396')
        s.protect(q,'Shahe | east crossing',.02)
    # The much smaller opening north of the dining hall has a short
    # light strip to either side of the continuation of the campus lane.
    for z,Z in ((-231.188,-228.763),(-218.175,-215.796)):
        q=box(478.917,z,510.146,Z)
        _pavement(g,q,.257,.162)
        for i in range(18):
            g.flat(479.611+i*1.728,(z+Z)/2,.023,Z-z-.341,.265,'#a6a59d')
        s.protect(q,'Shahe | east second gate pavement',.02)


def _south_garden(s):
    from shapely.geometry import box
    g=s.static
    g.begin('Shahe | second lawn inside south gate')
    # Tie the nearer rectangle to the west stone screen and the axis.
    # It is separate from the older lawn centred near Z=335. Unlike the
    # previous area this crosses a short, very shallow change in grade.
    bed=box(-10.481,383.639,3.681,403.107)
    middle=bed.buffer(-.18,join_style='mitre')
    g.poly(bed.difference(middle),.384,'#bdb9ab',.202)
    g.poly(middle,.367,'lawn:#809355')
    for x in (-10.394,3.594):
        for j in range(14):
            g.flat(x,384.59+j*1.334,.156,.028,.396,'#908d85')
    for z in (383.728,403.018):
        for j in range(10):
            g.flat(-9.611+j*1.363,z,.027,.157,.396,'#908d85')
    s.protect(bed,'Shahe | south gate lawn',.106)
    # The previous approach stops the ornate lighting at Z=388. The
    # southern photograph shows another matching pair behind the stone.
    # Reuse the campus lamp kit installed by observed_arena, no new mesh.
    if 'PT201 cluster lamp' in s.models:
        for x in (-16.717,9.886):
            s.place('PT201 cluster lamp',x,.218,405.87,0,1.227)


def _lamp_positions(s):
    # Preserve the order of instances for the final street-furniture pass.
    # The independent north bend adjustment belongs to observed_verges.
    changes=[]
    lights=s.places.get('Street standard',[])
    for i,(x,y,z,a,m) in enumerate(lights):
        for u,v,newX,newZ,newY,aim in ((206.,419.19,198.963,419.19,.254,0.),
                                       (3.,401.61,6.837,401.61,.213,pi)):
            if hypot(x-u,z-v)>.04:continue
            lights[i]=(newX,newY,newZ,aim,m)
            changes.append([u,v,newX,newZ])
    return changes


VIEWS=(
    ('SH-SG','南门内侧的两块草坪','garden',[-3.404,3.717,390.196],[-20.519,40.67,291.344],39,1.27,
     ('park','south'),
     '从大钟广场向南望，两块长方形草坪沿中轴前后排列。较远的一块紧靠门内广场，草坪两侧的铺地一直延伸到两道高墙。'),
    ('SH-SG','回望南门的石墙','screens',[-3.463,4.383,407.286],[-19.582,29.381,366.632],49,1.32,
     ('south','park'),
     '站在广场一侧回望南门，草坪两旁有浅色铺地和多头灯。两道高墙上端的方孔透出天空，墙外是斜面校名石。'),
    ('SH-E1','东门与沙航中街','east',[486.794,1.932,33.662],[517.694,17.812,51.726],48,1.36,
     ('east','map'),
     '从北沙河中路一侧朝校园看，横过门前的浅色条带与人行铺地相接。前方是向西延伸的沙航中街，北面靠近门诊部。'),
    ('SH-N1','唯实北楼旁的街角','north',[-157.811,1.29,-439.786],[-128.547,18.606,-457.001],51,1.36,
     ('north','complex'),
     '北门内的短路略有转折，西边是唯实北楼，沿街角能看到浅色路缘。校名墙的位置还没核实，图中保留门区示意。'),
    ('SH-S2','沙航中路南端','south2',[206.543,1.412,415.85],[187.25,23.952,469.341],49,1.36,
     ('map','whole'),
     '南2门在南门以东。从南面望向校园，沙航中路从路口向北延伸，右边是训练馆和综合体育馆。'),
    ('SH-N2','沙航中路北端','north2',[208.216,1.024,-438.918],[223.103,16.752,-473.89],49,1.32,
     ('map','whole'),
     '北2门在沙航中路北端，和靠近唯实北楼的北门是两个地点。沿这条路往南，东区公寓和食堂在路的东侧。')
)


def _shift(b,x):
    # Move the label, pick rectangle and camera by the same amount. The
    # default target and view sometimes share a list, so do not edit in place.
    dx=x-b['target'][0]
    def offset(p):
        return [round(p[0]+dx,4),*p[1:]]
    b['target']=offset(b['target'])
    b['view']=[offset(p) for p in b['view']]
    a,z,A,Z=b['bounds']
    b['bounds']=[a+dx,z,A+dx,Z]
    for part in b['foot']:
        part['shell']=[offset(p) for p in part['shell']]


def catalog(byid,add,ref,pose):
    ids={}
    for key,row in SOURCES.items():
        code=ids[key]=row.get('code','SH.GT.'+key.upper())
        if not row.get('registered'):
            ref(code,row['title'],row['url'],row['note'],row['date'])
    _shift(byid['SH-S2'],SOUTH)
    _shift(byid['SH-N2'],NORTH)
    gates=(
        ('SH-E1','北沙河中路一侧，沙航中街东端，门诊部以南。','横向浅色条带与两侧人行铺装相接。','北沙河中路东门','沙航中街东端'),
        ('SH-E2','北沙河中路一侧，东区公寓和食堂以北。','校道东端两侧是窄条铺地。','沙河东二门','沙河东2门'),
        ('SH-W1','北沙河西三路一侧，沙航中街西端。','西门在两组科研楼之间，以校图标注和道路交点定位。','北沙河西三路西门','沙航中街西端'),
        ('SH-N1','高教园中街一侧，唯实北楼以东。','靠近唯实北楼的路口略有转折，弯角处有一段浅色铺地。','唯实北楼旁北门','高教园中街北门'),
        ('SH-S2','南门以东，沙航中路南端，训练馆西南侧。','校道南端穿过横向路口，门前两侧留有窄条人行铺地。','沙航中路南端','沙河南二门'),
        ('SH-N2','高教园中街一侧，沙航中路北端，东区公寓西北方向。','门前道路顺接南北向校道。','沙航中路北端','沙河北二门'))
    for key,position,info,*aliases in gates:
        b=byid[key]
        b['position']=position
        b['facade']=info
        b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),*aliases]))
        b['limits']='门区按校图和影像近似定位。门楼样式和铺装尺寸未实测，实际开放情况请看校方通知。'
        if key=='SH-N1':
            b['limits']+='未能交叉确认网上照片中的校名墙位置，暂未绘制。'
        b['sourceIds']=list(dict.fromkeys([*b['sourceIds'],ids['whole']]))
    for key,title,short,t,e,fov,aspect,refs,desc in VIEWS:
        b=byid[key]
        code='refine-obs-gates-'+short
        assert not any(q[3].get('code')==code for q in b.get('near',[]) if len(q)>3)
        b.setdefault('near',[]).append(pose(title,t,e,fov,aspect,code))
        b.setdefault('fieldNotes',[]).append([title,desc])
        b['sourceIds']=list(dict.fromkeys([*b['sourceIds'],*[ids[k] for k in refs]]))
        b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),title]))


def build(s):
    if s.key!='shahe':
        return []
    removed=_old_approaches(s)
    _trim_curbs(s)
    _north(s)
    _secondary(s,True)
    _secondary(s,False)
    _east(s)
    _south_garden(s)
    moved=_lamp_positions(s)
    s.notes.append(dict(section=SECTION,evidence=FILE,retiredApproachTriangles=removed,
                        movedLamps=moved,northInscription=None,
                        gate2Axis={'SH-N2':NORTH,'SH-S2':SOUTH},
                        views=['refine-obs-gates-'+q[2] for q in VIEWS],
                        note='沙航中路南北端接路对齐。南门内增加靠近两座高墙的方草坪。'))
    # The six ordinary gates are created after the initial entries loop.
    # The matching catalog() call therefore appends all six views itself.
    return []
