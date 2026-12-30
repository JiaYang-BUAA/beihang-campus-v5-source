"""The former No. 14 on the south side of North Canteen (114 on the campus map)."""
import numpy as np
from shapely.geometry import box, Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from refine_xy import Face
from sitekit import ROOT, read
from site_mobility import parked
from walk_life import views

FILE='evidence/sight-life.json'
DATA=read(ROOT/FILE)
BASE=.06
HEIGHT=40.7
PITCH=(HEIGHT-BASE)/13.
HIGH=HEIGHT+6.92
CORES=(-210.84,-172.26)
SOUTH=tuple(-213.83+8.77*j for j in range(7))
WEST=(-395.95,-387.5)
CREAM='#d7d8d4'
GREY='#969b9d'
EDGE='#7d8487'
JAMB='#e1e3dd'
PANE=('pane:#43565f','pane:#394e57','pane:#56696e','pane:#475f69')
BID='XY-N-114'


def _body():
    parts=[box(-228.46,-401.,-218.96,-374.45),box(-228.46,-383.,-156.,-374.45)]
    parts.extend(box(x-3.42,-389.87,x+3.42,-382.8) for x in CORES)
    parts.extend(box(x-2.784,-374.69,x+2.784,-371.164) for x in SOUTH)
    parts.extend(box(-231.29,z-2.431,-228.21,z+2.431) for z in WEST)
    return orient(unary_union(parts).simplify(.00001),1.)


def _retire(s):
    prev=len(s.strip)
    def select(m,v,a,b,c):
        return ((a[:,0]>-231.2)&(b[:,0]<-155.8)&(a[:,2]>-401.2)&(b[:,2]<-370.4)&
                (a[:,1]>-.054)&(b[:,1]<42.42))
    s.edit({59},select,'114 | omit the continuous punched grid and six opaque southern strips')
    n=sum(k['removed'] for k in s.strip[prev:])
    assert n==6186,n
    return n


def _light(f,u,y,w,h,panels,i,depth=.072):
    f.pane(u,y,depth-.017,w+.134,h+.132,'#b3b4ae')
    f.pane(u,y,depth,w+.083,h+.089,JAMB)
    f.pane(u,y,depth+.014,w,h,PANE[i%4])
    for k in range(1,panels):
        f.pane(u+w*(k/panels-.5),y,depth+.029,.053,h,'#c6cecd')
    if panels>=3:
        if i%5==2:
            f.pane(u-w*.5+w/(panels*2),y,depth+.022,w/panels-.065,h-.031,'#253339')
        f.blade(u,y-h/2-.067,.009,depth+.137,w+.195,'#a6abaa')
        f.pane(u,y-h/2-.092,depth+.137,w+.196,.058,'#babdbb')


def _face(g,x,z,X,Z):
    w=abs(X-x)+abs(Z-z)
    mx,mz=(x+X)/2,(z+Z)/2
    f=Face(g,mx,mz,Z-z,x-X)
    north=f.nz<-.99
    head=north and abs(mz+389.87)<.01
    side=abs(mz+386.435)<.01 and abs(f.nx)>.99
    inset=(f.nz>.99 and mz>-371.5) or (f.nx<-.99 and mx<-231.1)
    short=abs(w-3.286)<.01 or abs(w-2.83)<.01
    rim=HEIGHT if not (head or side) else HIGH
    f.pane(0,(HEIGHT-.14)*.5,0,w,HEIGHT+.14,CREAM)
    f.pane(0,.848,.018,w,1.704,'#976f65' if head or f.nx>.5 else '#858383')
    f.pane(0,1.727,.027,w,.073,'#b6afaa')
    f.pane(0,HEIGHT-.136,.032,w,.279,'#a9adaa')

    for i in range(1,13):
        f.pane(0,BASE+i*PITCH,.035,w,.151,GREY)
    if inset or short:
        # The southern side is only seen from above. Carry its existing
        # enclosed balcony finish to the seven offsets recorded in plan.
        f.pane(0,HEIGHT*.501,.044,w-.052,HEIGHT-.143,'#c4cdcf')
        for i in range(13):
            y=BASE+PITCH*(i+.559)
            _light(f,0,y,w-.331,1.72,max(2,round(w/1.072)),i,depth=.084)
            f.pane(0,BASE+i*PITCH+.201,.065,w,.163,'#939d9f')
        return
    for i in range(13):
        y=BASE+PITCH*(i+.592)
        k=i+int(-mx)
        if head:
            sign=1 if mx>-195 else -1
            _light(f,sign*1.86,y+.079,.399,.417,1,i,.091)
            if i:
                _light(f,-sign*1.93,y-1.013,1.167,1.405,2,k)
        elif side:
            _light(f,-1.927*f.nx,y,1.22,1.383,2,k)
        elif north and -384<mz<-382:
            if w>25:
                # Paired short windows and the twin rainwater stacks at
                # the centre divide two sets of longer casements.
                for u in (-12.488,-7.261,4.854,9.167,13.362):
                    _light(f,u,y,2.948,1.303,4,k+round(u))
                for u in (-4.167,-1.156):
                    _light(f,u,y,1.112,1.317,2,k)
            elif w>10.1:
                for u0 in (-3.272,1.174):
                    _light(f,u0,y,2.932,1.285,4,k+round(u0))
                _light(f,4.454,y,1.176,1.348,2,k)
            elif w>3.91:
                _light(f,0,y,min(2.82,w-.72),1.297,3,k)
        elif w>4.12:
            count=max(1,round(w/4.5))
            for j in range(count):
                _light(f,((j+.5)/count-.5)*w,y,min(w/count-.972,2.615),1.42,3,k+j)
        elif w>2.28:
            _light(f,0,y,1.172,1.317,2,k)
    if north and w>25:
        for u in (-2.942,-2.618):
            f.bar((u,.28,.147),(u,HEIGHT-.102,.147),.072,'#c0c3c1',6)
            for i in range(13):
                f.box(u,BASE+PITCH*i+.436,.092,.194,.096,.212,'#a1a6a5')
    if head or side:
        for i in (13,14):
            f.pane(0,BASE+i*PITCH,.031,w,.147,GREY)
        if side:_light(f,-1.917*f.nx,HEIGHT+1.417,1.181,1.321,2,2)
        if head:_light(f,1.042,HEIGHT+2.17,.412,.51,1,3)
        f.pane(0,rim-.144,.033,w,.278,EDGE)


def _building(g):
    shape=_body()
    coords=list(shape.exterior.coords)
    for a,b in zip(coords,coords[1:]):
        _face(g,*a,*b)
    g.poly(shape,HEIGHT,'#bfc0ba')
    g.poly(shape.buffer(.058,join_style=2).difference(shape.buffer(-.135,join_style=2)),HEIGHT+.236,'#b6b9b6',.245)
    for x in CORES:
        p=box(x-3.42,-389.87,x+3.42,-383.)
        g.poly(p,HIGH,'#c3c5bf',HIGH-HEIGHT+.057)
        g.box(x,HIGH+.048,-386.435,6.982,.121,7.027,'#aab1af')
        back=Face(g,x,-383.,0,1)
        for y in (HEIGHT+.11,HEIGHT+PITCH):
            back.pane(0,y,.032,6.771,.133,GREY)
    return shape


def _apron(s,shape):
    g=s.static
    g.begin('114 | north entrance and cycle parking')
    # One door is visible on the eastern projection. No duplicate on the
    # obscured western projection, and no continuation inside the building.
    x,z=CORES[1]+.253,-389.87
    f=Face(g,x,z,0,-1)
    f.box(0,1.466,.077,1.876,2.59,.166,'#817869')
    for sign in (-1,1):
        f.pane(sign*.406,1.47,.173,.792,2.316,'#c9c4b3')
        f.box(sign*.121,1.31,.211,.043,.286,.061,'#5f665e')
    f.pane(0,2.656,.18,1.659,.154,'#65594b')
    f.box(0,2.832,.568,2.581,.143,1.168,'#c5c1b5')
    f.pane(0,2.832,1.156,2.593,.124,'#938877')
    for sign in (-1,1):
        f.beam((sign*1.037,2.417,.027),(sign*1.037,2.782,.898),.063,.061,EDGE)
    g.tile([x-1.093,z-.858,x+1.093,z],.289,'#a8a397')
    # Align with the existing lane and the raised crossing at North Canteen.
    drive=LineString([(-218.4,-400.03),(-167.91,-400.03),
                      (-163.24,-400.67),(-159.742,-403.463),(-158.831,-406.26)]).buffer(1.93,quad_segs=5)
    drive=drive.union(box(-151.564,-405.99,-146.594,-368.174))
    spur=LineString([(-159.742,-403.463),(-157.86,-405.716),(-149.012,-406.198)]).buffer(1.72)
    door=box(x-1.413,-399.047,x+1.413,z)
    pads=[box(-199.224,-404.269,-183.232,-401.911),box(-181.22,-404.269,-166.378,-401.905),
          box(-191.281,-398.228,-177.383,-395.593),box(-168.678,-398.187,-164.381,-395.417)]
    field=unary_union([*pads,drive,spur,door]).intersection(box(-218.86,-405.96,-146.501,-368.17))
    field=field.difference(shape)
    # Taper the short east branch to meet the pre-existing kerb, without
    # replacing the street trees or extending the lane across the avenue.
    g.poly(field.difference(box(-152.,-372.12,-146.,-368.16)),.252,'road:#80817e',.407)
    X0,X1=-151.564,-146.594
    g.quad((X0,.252,-372.12),(X1,.252,-372.12),(X1,.047,-368.174),(X0,.047,-368.174),'#797f80')
    for e in (X0,X1):
        g.quad((e,.252,-372.12),(e,.047,-368.174),(e,-.146,-368.174),(e,-.146,-372.12),'#8d8e8b')
    g.poly(door,.268,'#b7ac9d')
    for z0 in np.linspace(-397.82,-391.,8):
        g.flat(x,z0,2.821,.019,.273,'#988f86')
    for k,p in enumerate(pads):
        a,b,c,d=p.bounds
        g.poly(p,.262,'#a6a39a')
        parked(s,(a+c)/2,(b+d)/2,(18,17,15,4)[k],base=.262,pitch=.798,style=2,
               skip=(2,7,12) if k!=3 else (1,))
    for a,b in ((-199.08,-190.67),(-189.8,-183.33),(-181.03,-174.33),(-173.24,-166.884)):
        zz=-404.165
        for u in np.linspace(a,b,round((b-a)/1.379)+1):
            g.post(u,zz,.248,.889,.036,'#edeae1',7)
            g.box(u,.297,zz,.196,.087,.288,'#bec1bf')
        for y in (.387,.857):
            g.box((a+b)*.5,y,zz,b-a,.038,.044,'#e0e0d8')
        for u in np.arange(a+.158,b-.083,.163):
            g.box(u,.618,zz,.018,.463,.019,'#e0e0d8')
    for k,x0 in enumerate((-193.98,-186.36,-164.126)):
        z0=-400.031
        g.flat(x0,z0,1.668,.136,.264,'#e1dfd4')
        for side in (-1,1):
            g.stroke(x0-.834,z0,x0-.368,z0+side*.291,.271+side*.002,.112,'#e1dfd4')
    # The planting occupies the islands inside the photographed bend.
    for p in [box(-163.8,-397.94,-158.17,-392.91),box(-158.28,-400.,-154.91,-392.921),
              box(-169.31,-395.14,-166.21,-391.21),box(-198.94,-397.48,-193.18,-393.94)]:
        clipping=p.difference(field.buffer(.152)).difference(shape.buffer(.211))
        if clipping.is_empty:continue
        g.poly(clipping,.199,'lawn:#769447',.342)
        g.poly(clipping.boundary.buffer(.241).intersection(clipping),.556,'#4c7136',.375)
        a,b,c,d=clipping.bounds
        for i in range(3):
            g.orb((a+c)*.5+i*.498-.51,.6,(b+d)*.5,.773,.635,.733,
                  ('#52783e','#678744','#5a7c37')[i],7,4)
    # Match the existing elevated strips on both sides of the lane. The
    # covering lawn leaves the whole approach open, including its bend.
    turf=box(-219.39,-405.95,-146.31,-382.934).difference(shape)
    hard=field.difference(box(-152.,-372.12,-146.,-368.16))
    g.poly(turf,.193,'lawn:#729951',.334)
    g.poly(hard.buffer(.163,quad_segs=4).difference(hard).intersection(turf),.267,'#b8b8a8')
    for xx,zz in [(-161.254,-397.771),(-169.486,-394.34),(-175.688,-394.14),
                  (-183.242,-393.813),(-190.218,-394.42),(-201.858,-393.893)]:
        s.place('Way tree',xx,.194,zz,.391*xx,.835+.025*np.cos(zz))
    s.protect(field,'114 | cycle apron and approach',.197)
    return field


def stamp(b,shape):
    b.update(foot=[dict(shell=[[round(x,4),round(z,4)] for x,z in list(shape.exterior.coords)[:-1]])],
             area=round(shape.area,2),bounds=list(shape.bounds),geometryUpdated=True)


def refs(b,ref,namespace,data,keys=None):
    for k in keys or data['sources']:
        src=data['sources'][k]
        code=namespace+'.'+k.upper()
        ref(code,src['title'],src['url'],src['observation'],src['date'])
        if code not in b['sourceIds']:b['sourceIds'].append(code)


def build(s):
    assert s.key=='xueyuan'
    n=_retire(s)
    s.static.begin('114 | paired north bays and enclosed balcony stacks')
    shape=_building(s.static)
    apron=_apron(s,shape)
    s.notes.append(dict(section='114 | north wall, two roof projections and cycle lane',
                        source=FILE,retired=n,footprint=round(shape.area,2),apron=round(apron.area,2)))
    return views(DATA,'sightlife')


def catalog(byid,add,ref,pose):
    b=byid[BID]
    for key in [BID,'北部附属建筑-05','北部附属建筑-06','北部附属建筑-07']:
        stamp(byid[key],_body())
        byid[key]['top']=round(HIGH+.1085,4)
    b.update(facade='北面两处凸墙高出檐口，墙面沿楼层有深灰色横缝。东端浅色门上是短雨眉，白栏围出自行车停放带。',
             roof='西端朝北转折，北墙有两处抬高的方形凸部。南墙有七组凸窗，西面有两组。',
             limits=DATA['limits'],latestChange='按原 14 楼施工记录和北区食堂全景校正北墙、窗组和车道。')
    b['work']='北区食堂南面是同一座折翼高楼，旧图的三段轮廓均并入 114 住宅。'
    b['aliases']=list(dict.fromkeys([*b['aliases'],'原14号学生楼','原14号公寓','青年教师公寓']))
    refs(b,ref,'SIGHTLIFE',DATA)
