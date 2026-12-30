"""Hangzhou wetland garden. Stone paving, two waterside platforms and planted shore."""
import numpy as np
from sitekit import ROOT, read, array, rect, Point, LineString, Polygon, sh, smooth, parts, rings
from ground_hz import retire

FILE='evidence/sight-hz.json'
EAST=(-154.38,-.733,4.807)
NORTH=(-191.69,-30.243,3.128)
LOG='#935543'
PATH=.658
WATER=.606
LAWN=.538
GOLD='#deb039'
PALE='#cecec1'


def _original(s):
    # Read the pre-existing pool, never substitute a guessed ellipse.
    p=next(p for p in s.d['meshes'][0]['primitives'] if p['material']==73)
    face=array(s.d,s.b,p['attributes']['POSITION'])[array(s.d,s.b,p['indices']).reshape(-1,3)]
    clip=(face[:,:,0].min(1)>-252.)&(face[:,:,0].max(1)<-138.)&(abs(face[:,:,1]-WATER).max(1)<.0001)
    pond=sh.union_all(sh.polygons(face[clip][:,:,[0,2]]))
    assert 5800<pond.area<5900,pond.area
    old=[]
    groups={.637:0,.658:0,.668:0,.679:0}
    count=[0]
    def select(m,t,lo,hi,c):
        x,y,z=lo.T
        X,Y,T=hi.T
        base=(x>-270.5)&(X<-104.61)&(z>-45.91)&(T<51.81)
        remove=base&(x>-195.03)&(X<-151.868)&(z>-37.85)&(T<-10.12)&(
            (np.abs(np.abs(t[:,:,1]-.583)-.135)<.00009).all(1)|
            (np.abs(np.abs(t[:,:,1]-.724)-.0275)<.00009).all(1))
        count[0]+=int(remove.sum())
        for level in groups:
            found=base&(abs(Y-level)<.00005)&(abs(y-level)<.00005)
            if level==.658 and found.any():old.append(t[found][:,:,[0,2]])
            groups[level]+=int(found.sum())
            remove|=found
        return remove
    s.edit({70},select,'Hangzhou wetland | old floating boardwalks and paving')
    if count[0]!=1932 or groups!={.637:1528,.658:694,.668:187,.679:378}:
        raise ValueError(('Old wetland changed',count,groups))
    def source(g):
        for x,z,r in ((-158.91,-17.17,6.96),(-190.18,-33.04,4.73)):
            g.arc(x,z,r-.118,.831,.124,'#977659',n=53)
    n=retire(s.static,source,'Hangzhou | missing road sections')
    if n!=212:raise ValueError(('Unexpected deck cap',n))
    original=sh.union_all(sh.polygons(np.concatenate(old)))
    # Remove complete individual reed blades when the changed deck or its
    # opening now occupies their original patch. Preserve every other reed.
    blocked=sh.union_all([Point(x,z).buffer(r+.12)for x,z,r in (NORTH,EAST)])
    clipped=[0]
    def grasses(m,t,lo,hi,c):
        x,y,z=lo.T
        X,Y,T=hi.T
        hit=(x>-198.)&(X<-146.)&(z>-36.)&(T<6.)&(abs(y-.599)<.00007)&(Y>.637)
        if hit.any():
            use=sh.intersects(sh.polygons(t[hit][:,:,[0,2]]),blocked)
            hit[hit]=use
            clipped[0]+=int(use.sum())
        return hit
    s.edit({70},grasses,'Hangzhou wetland | reeds under new decks')
    return pond,original,count[0]+sum(groups.values())+n+clipped[0]


def _curve(points):
    return LineString(smooth(points,3)).simplify(.025)


def _clean(shape):
    return sh.remove_repeated_points(shape,.0025).simplify(.003, preserve_topology=True)


WALKS=(
    ((-265.64,-27.62),(-271.124,-21.85),(-272.813,-9.2),
     (-273.887,1.6),(-272.953,12.2),(-269.77,19.4),(-262.79,24.81),(-259.78,25.136)),
    ((-259.62,24.089),(-260.47,31.58),(-264.22,39.52),(-265.121,47.712),
     (-264.7,52.364),(-266.127,53.125),(-271.078,53.125)),
    ((-271.55,-45.414),(-268.937,-45.06),(-268.,-40.2)),
    ((-256.06,-16.),(-251.22,-16.)),((-231.68,-16.),(-227.66,-16.)),
)


def western():
    west=sh.union_all([_curve(c).buffer(r,quad_segs=6)for c,r in zip(WALKS,(1.169,1.318,1.438,1.339,1.305))])
    west=west.union(_curve([(-270.123,-45.414),(-267.21,-45.137),(-264.192,-44.936)]).buffer(1.418,quad_segs=5))
    west=west.difference(rect(-278.,-50.,-269.393,-41.))
    west=west.difference(rect(-278.,48.,-269.374,57.))
    west=_clean(west)
    return west


def _form(pond,old):
    # Aerial control points locate the shorter path and the disk against
    # the eastern bank. The larger circular timber disk no longer floats
    # out on the long former spur across the water.
    site=rect(-270.589,-45.932,-103.848,52.893)
    path=old.difference(rect(-169.,-24.,-130.,-.34)).difference(rect(-195.,-38.,-184.,-30.))
    keep=sh.union_all([Point(x,z).buffer(9.51,quad_segs=6) for x,z in ((-242.,-16.),(-213.,-33.45),(-209.13,39.54))])
    path=path.difference(pond.buffer(.244).difference(keep))
    # The main dark stripe is on the building side of the pale pavers.
    north=_curve([(-265.758,-43.657),(-243.,-41.),(-215.,-41.1),(-189.,-36.1),
                  (-161.,-31.6),(-134.,-34.),(-108.,-39.2)])
    east=_curve([(-136.,-33.5),(-131.,-24.),(-132.1,-13.),(-140.5,1.6),
                 (-139.5,14.3),(-132.,23.),(-117.,31.),(-107.,37.)])
    # Adapt the old path to the real continuous branches, preserving the
    # original west bridge abutments and other garden connections.
    path=sh.union_all([path,north.buffer(2.142,quad_segs=4),
                       east.buffer(2.21,quad_segs=4),
                       _curve([(-151.,-.824),(-146.734,.038),(-142.,.657),(-139.42,1.546)]).buffer(1.637,quad_segs=4),
                       _curve([(-191.648,-36.486),(-191.673,-31.86)]).buffer(1.623,quad_segs=4)])
    path=path.buffer(.128,quad_segs=3).buffer(-.128,quad_segs=3).intersection(site)
    # Merge bridge landings into the same paving before laying the curb.
    path=path.union(western()).buffer(.381,quad_segs=4).buffer(-.381,quad_segs=4)
    disks=sh.union_all([Point(x,z).buffer(r-.139,quad_segs=18) for x,z,r in (NORTH,EAST)])
    path=_clean(path.difference(disks))
    return path,north,east


def _finish(g,p,north,east):
    g.begin('hz-wetland-coloured-walks')
    # Reinstate the already traced path perimeter as a supported stone
    # edge, rather than leaving its top plane in the air at the grass.
    rim=_clean(p.buffer(.112,quad_segs=3))
    g.poly(rim,.642,'#a49f90',.153)
    g.poly(p,PATH,'walk:'+PALE)
    dark=sh.union_all([north.offset_curve(-1.022).buffer(.878,quad_segs=3,cap_style='flat'),
                       east.offset_curve(-.87).buffer(.934,quad_segs=3,cap_style='flat')])
    g.poly(_clean(dark.intersection(p)),.669,'walk:#555861')
    for i,curve in enumerate((north,east)):
        for j,(offset,width,col) in enumerate(((-2.038,.109,GOLD),
                                             (-1.892,.115,'#e1dfd3'),
                                             (-.052,.108,'#deded9'),
                                             (.692,.084,'#9c9c98'),
                                             (1.976,.088,GOLD))):
            band=curve.offset_curve(offset).buffer(width/2,cap_style='flat',join_style=2)
            if i and j in (0,4):band=band.difference(north.buffer(2.18))
            g.poly(_clean(band.intersection(p)),.678+j*.001+i*.009,col)
        # The ashlar joints are absent from the dark strip and the deck.
        for u in np.arange(.782,curve.length-.342,1.786):
            a,b=curve.interpolate(u-.15),curve.interpolate(u+.15)
            n=np.array([a.y-b.y,b.x-a.x])
            n/=np.linalg.norm(n)
            c=np.array(curve.interpolate(u).coords[0])
            f=LineString([c+n*.073,c+n*1.921]).buffer(.014,cap_style='flat')
            poly=f.intersection(p).difference(dark)
            if i and north.distance(curve.interpolate(u))<2.32:continue
            if poly.area>.007:g.poly(_clean(poly),.671+i*.002,'#afb1ac')


def _podium(g,x,z,r,ang,half,h):
    # A wood-grain round surface with a low, solid, curved apron on the
    # water side. Keep the rear open. The board ends follow a true circle.
    g.begin('hz-wetland-board-%s'%('east' if x>-175 else 'north'))
    n=88
    def panel(rad,low,high,theta,col):
        v=[]
        for a in theta:
            v.extend(((x+rad*np.cos(a),low,z+rad*np.sin(a)),
                      (x+rad*np.cos(a),high,z+rad*np.sin(a))))
        idx=np.arange(len(theta)-1)[:,None]*2+[0,1,3,0,3,2]
        g.raw(v,idx.reshape(-1,3),col)
    angles=np.linspace(0,np.pi*2,n+1)
    panel(r,.447,h+.005,angles,'#884e3d')
    g.disk(x,z,r,h-.03,'#694638',n)
    # Cut each narrow board to the circular line and terminate it at the
    # low steel edge. A slight change in tone identifies the distinct strips.
    disk=Point(x,z).buffer(r-.031,quad_segs=22)
    for i,u in enumerate(np.arange(z-r,z+r,.191)):
        strip=disk.intersection(rect(x-r,u+.006,x+r,u+.185))
        if strip.area<.002:continue
        g.poly(_clean(strip),h,('#af7450','#9d5e41','#a6694a','#ac704e')[i%4])
    g.arc(x,z,r-.027,h+.006,.051,'#8f5846',n=n)
    top=h+.426
    for shift in (0,-.26):
        arc=np.linspace(ang-half,ang+half,45)
        panel(r+shift,h+.005 if not shift else h-.014,top,arc,'#924f3a' if not shift else '#875040')
    for a in (ang-half,ang+half):
        def q(d,H):return x+d*np.cos(a),H,z+d*np.sin(a)
        g.quad(q(r,h),q(r,top),q(r-.26,top),q(r-.26,h),'#905039')
    g.arc(x,z,r-.13,top,.26,'#a86546',ang-half,ang+half,44)
    for u in (r+.025,r-.287):
        panel(u,top-.02,top+.013,arc,'#a7684e')
    g.arc(x,z,r-.131,top+.013,.312,'#bb7b50',ang-half,ang+half,44)
    for a in np.linspace(ang-half+.004,ang+half-.004,16):
        g.arc(x,z,r-.131,top+.018,.313,'#865033',a-.002,a+.002,1)
    # Flush landing on the land side. It rises only a few centimetres
    # from the pavers to the planks.

    if x>-175:
        g.quad((x+r-.197,h+.008,z-1.296),(x+r-.197,h+.008,z+1.296),
               (x+r+.783,.665,z+1.296),(x+r+.783,.665,z-1.296),'#ad8769')
    else:
        g.quad((x-1.211,h+.009,z-r+.209),(x+1.211,h+.009,z-r+.209),
               (x+1.211,.665,z-r-.638),(x-1.211,.665,z-r-.638),'#b49274')



def _shore(s,p,pond,north,east):
    g=s.static
    g.begin('hz-wetland-lily-fringe')
    rng=np.random.default_rng(33107)
    # Reuse the planted terrain area for dry-side vegetation. Small blades
    # on the water margin meet the lower stone and grass layers directly.
    cover=sh.union_all([Point(x,z).buffer(r+.234) for x,z,r in (NORTH,EAST)])
    allowed=pond.buffer(-.719).difference(cover).difference(p.buffer(.293))
    leaves=0
    for x,z,rx,rz in ((-191.8,-21.24,5.2,1.7),(-180.2,-18.17,3.8,1.6),
                      (-169.54,-14.1,5.376,1.65),(-156.283,-12.061,5.,1.96),
                      (-161.253,6.241,3.867,2.186),(-181.669,10.82,5.,1.19)):
        for j in range(66):
            u,v=rng.uniform(-1.,1.,2)
            if u*u+v*v>1:continue
            X=x+u*rx
            Z=z+v*rz
            if not sh.contains_xy(allowed,X,Z):continue
            R=rng.uniform(.122,.363)
            a=np.linspace(.175,6.028,8)+j*1.29
            y=WATER+.012+rng.random()*.019
            g.raw(np.vstack([[X,y,Z],np.c_[X+R*np.cos(a),y+.01+.008*np.sin(2*a),Z+R*.81*np.sin(a)]]),
                  [[0,k+2,k+1] for k in range(7)],('#91a45d','#8fa656','#809241','#9eae64')[j%4])
            leaves+=1
    # The yellow flowers are confined to the verges. In profile, a
    # low head is joined to its stem, never floating above the road.
    clumps=0
    for off in (-2.64,2.614):
        verge=north.offset_curve(off)
        for d in np.arange(47.177,verge.length-3,.569):
            a=verge.interpolate(d)
            x,z=a.x,a.y+rng.uniform(-.17,.17)
            point=Point(x,z)
            if p.distance(point)<.259 or pond.distance(point)<.572 or cover.distance(point)<.237:continue
            base=LAWN if pond.distance(point)>1.465 else .578
            s.place('Tuft',x,base,z,rng.random()*6.27,rng.uniform(.991,1.397))
            clumps+=1
            if d<67 or d>124:continue
            for k in range(2):
                h=base+rng.uniform(.284,.556)
                dx=rng.uniform(-.131,.141)
                tip=(x+dx,h,z+.031*k)
                g.raw([(x-.017,base-.02,z),(x+.017,base-.02,z),tip],[[0,1,2]],'#6c8736')
                a=np.arange(6)*np.pi/3
                g.raw(np.vstack([tip,np.c_[tip[0]+.069*np.cos(a),h+.021+.014*np.cos(3*a),tip[2]+.069*np.sin(a)]]),
                      [[0,j+1,(j+1)%6+1]for j in range(6)],'#dfaa27'if k else'#f0c437')
    dry=rect(-268.2,-45.797,-105.,52.85).difference(pond.buffer(.79)).difference(p.buffer(.63)).difference(cover)
    for x,z in ((-202.2,-36.015),(-198.117,-33.316),(-182.752,-30.409),(-176.116,-28.191),
                (-164.28,-28.438),(-147.323,-29.845),(-126.416,-26.272),(-155.2,-40.364),
                (-169.215,-41.528),(-187.289,-41.121),(-144.435,-38.693)):
        if sh.contains_xy(dry,x,z):s.place('Braced sapling',x,LAWN,z,z*.717,1.174+.152*np.cos(x))
    for i in range(36):
        a=2*np.pi*i/36
        x,z=EAST[0]+5.53*np.cos(a),EAST[1]+5.38*np.sin(a)
        if sh.contains_xy(dry,x,z):s.place('Privet',x,LAWN,z,a,1.076)
    for poly in parts(pond):
        border=poly.exterior
        for v in np.arange(.14,border.length,.563):
            x,z=border.interpolate(v).coords[0]
            if x<-206.3 or z>11.:continue
            pt=Point(x,z)
            if p.distance(pt)<.57 or cover.distance(pt)<.315:continue
            s.place('Tuft',x,.613,z,v*2.717,1.328+.427*np.sin(v*2.18))
    # Reed rafts stand beside the inset timber platform. Skip the opening.
    for x,z in ((-154.3,-6.201),(-153.821,4.764),(-156.324,5.39),(-161.05,-5.624)):
        for _ in range(14):
            X,Z=x+rng.uniform(-.683,.618),z+rng.uniform(-.759,.683)
            if cover.distance(Point(X,Z))<.35 or not sh.contains_xy(allowed,X,Z):continue
            for j in range(5):
                a=j*2.399+X
                u,v=.457*np.cos(a),.457*np.sin(a)
                h=rng.uniform(.412,.809)
                g.raw([(X,.59,Z),(X+u*.6-v*.163,WATER+h*.511,Z+v*.6+u*.163),
                       (X+u,WATER+h,Z+v),(X+u*.6+v*.164,WATER+h*.49,Z+v*.6-u*.164),
                       (X+u*.489,WATER+h*.681,Z+v*.489)],
                      [[0,1,4],[0,4,3],[4,1,2],[4,2,3]],'#5f8337'if j%2 else'#789442')
    # The wetland panorama shows a tall, light grey disc lamp and a
    # rectangular drain on the building side of the dark lane. Continue
    # this treatment only within the visible straight.
    for d in (67.831,82.314,96.753,111.46,125.872):
        a,b=north.interpolate(d-.1),north.interpolate(d+.1)
        u,v=b.x-a.x,b.y-a.y
        dx,dz=u/np.hypot(u,v),v/np.hypot(u,v)
        x,z=north.interpolate(d).coords[0]
        L=x+dz*2.935
        T=z-dx*2.935
        if p.distance(Point(L,T))<.288 or pond.distance(Point(L,T))<.672:continue
        g.post(L,T,LAWN-.029,LAWN+.37,.094,'#969793')
        g.post(L,T,LAWN+.344,3.734,.051,'#cad0cd')
        g.post(L,T,3.701,3.801,.077,'#7e8b8a')
        g.post(L,T,3.796,3.886,.216,'#f4f1e9',12)
        g.post(L,T,3.878,3.954,.269,'#bdc0b7',12)
        u,v=x+dz*1.721,z-dx*1.721
        def pt(a,b):return u+a*dx+b*dz,v+a*dz-b*dx
        g.stroke(*pt(-.542,0),*pt(.542,0),.682,.239,'#424746')
        for p0 in np.arange(-.478,.49,.087):
            g.stroke(*pt(p0,-.113),*pt(p0,.113),.689,.025,'#989c95')
    return leaves,clumps


def _lamps(s,p,pond):
    # Correct only the low lamps in the recovered path. All unrelated
    # garden lights and the retained tree pairs keep their positions.
    lamps=s.places['Low path light']
    changed=[]
    available=rect(-270.48,-45.911,-104.013,52.9).difference(p.buffer(.279))
    available=available.difference(pond.buffer(.386))
    available=available.difference(sh.union_all([Point(x,z).buffer(r+.32) for x,z,r in (NORTH,EAST)]))
    available=available.difference(Point(-219.73,-8.21).buffer(4.23))
    for i,(x,y,z,a,k) in enumerate(lamps):
        pos=Point(x,z)
        if not (-269.<x<-105. and -46.<z<53. and abs(y-.548)<.001):continue
        if p.distance(pos)>.192 and pond.distance(pos)>.293:continue
        candidates=[]
        for angle in np.arange(24)*np.pi/12.:
            for d in (.625,.898,1.256,1.651,2.192,2.747,3.539,4.717,6.386):
                u=x+d*np.cos(angle)
                v=z+d*np.sin(angle)
                if sh.contains_xy(available,u,v):
                    candidates.append((d+abs(p.distance(Point(u,v))-.47)*.81,u,v))
                    break
        if not candidates:raise ValueError(('Wetland lamp',i,x,z))
        _,u,v=min(candidates)
        changed.append(i)
        lamps[i]=(u,LAWN,v,a,k)
    return changed


def shots(file,rows):
    records={r['code'].split('-')[-1]:r for r in read(ROOT/file)['comparisons']}
    assert len(rows)==len(records),file
    result=[]
    for id,suffix,target,eye,fov,aspect in rows:
        row=records[suffix]
        result.append(dict(id=id,code=row['code'],title=row['title'],url=row['url'],
                           sourceTitle=row['sourceTitle'],target=target,eye=eye,
                           fov=fov,aspect=aspect,description=row['compare']))
    return result


def build(s):
    if s.key!='hangzhou':return []
    g=s.static
    pond,old,retired=_original(s)
    p,n,e=_form(pond,old)
    _finish(g,p,n,e)
    _podium(g,*NORTH,1.859,1.521,.727)
    _podium(g,*EAST,3.077,1.466,.716)
    leaves,grasses=_shore(s,p,pond,n,e)
    moved=_lamps(s,p,pond)
    s.notes.append(dict(section='Hangzhou | wetland paths and shore',evidence=FILE,
                   retired=retired,lowLamps=moved,lilyPads=leaves,flowerStrip=grasses,
                   note='校核湿地园两处圆台的临水位置，补北岸双色步道、外缘黄线和水边花草。'))
    return shots(FILE,[
       ('HZ-WET','front',[-197.224,1.451,-36.782],[-173.19,2.31,-33.627],59,1.58),
       ('HZ-WET','deck',[-154.11,1.194,-.537],[-178.172,13.418,3.897],42,1.63),
       ('HZ-WET','reeds',[-153.852,2.107,-.327],[-179.513,2.35,3.132],43,1.63),
       ('HZ-WET','north',[-194.692,.984,-31.482],[-191.663,16.639,-12.141],53,1.54),
       ('HZ-WET','back',[-129.973,2.93,-33.559],[-160.238,2.267,-31.992],59,1.55)])


def catalog(byid,add,ref,pose):
    b=byid['HZ-WET']
    text='重新对齐湿地园两处圆台和岸线，补北岸双色步道、黄花带和抬高的弧形台缘。'
    b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
       facade='三座白色小拱桥连起树岛和湖岸。北岸的深浅双色步道有两道黄边，临水圆台靠水的一边抬高，背后留着开口。',
       limits=b.get('limits','')+'圆台位置及弧边参考斜俯图、全景和顶视图，北台细部参照东侧，尺寸及栽植为估计。')
    b['aliases']=list(dict.fromkeys(['湿地园木台','湿地园圆台','湿地园北岸步道',*b.get('aliases',[])]))
