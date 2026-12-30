"""The pool forecourt and the stripe-paved return east of the sports hall."""
from collections import Counter
from types import SimpleNamespace
import numpy as np
from sitekit import Point, LineString, Polygon, rect, sh
from ground_hz import retire
from sight_hz import shots
import extra_hz, observed_south

FILE='evidence/sight-hz5.json'
N=257.3373
S=438.554
LANE=.111
WALK=.182
GOLD='#e0b133'
EDGE='#d4d5d0'
X=-98.386
HALF=1.844
LEFT=X-HALF
RIGHT=X+HALF
PARK_EDGE=-94.991
TREES=((-180.6234,260.9056),(-170.5714,260.9056),(-160.5195,260.9056),
       (-150.4675,260.9056),(-140.4156,260.9056),(-130.3636,260.9056),
       (-120.3117,260.9056),(-110.2597,260.9056),(-104.7,260.906),
       (-106.722,267.028))


def _retire(s):
    # The old centred-line street is static geometry in site_landscape,
    # unlike the public east-west street and its legacy zebra crossing.
    g=s.static
    old=Counter()
    for color in ('#828789','#c1c1b8','#e9e6d9','#797b77','#515657','#989d9b',
                  '#e6be59','#edebe6','#d5ac34','#454b46'):
        rows=[]
        for t in g.parts[color]:
            a=t.min((0,1))
            b=t.max((0,1))
            if (a>[-102.352,-.1199,257.339]).all() and (b<[-95.748,.309,438.551]).all():
                old[color]+=len(t)
            else:rows.append(t)
        if rows:g.parts[color]=rows
        else:g.parts.pop(color)
    if sum(old.values())!=974:raise ValueError(('Sports hall lane',old))
    sec='Hangzhou | missing road sections'
    g.stats[sec]-=sum(old.values())
    assert g.stats[sec]>0
    n=sum(old.values())
    def north(m,t,lo,hi,c):
        x,y,z=lo.T
        X,Y,Z=hi.T
        return (x>-184.02)&(X<-107.12)&(z>257.2)&(Z<268.7)&(y>.08)&(Y<.4)
    s.edit({70},north,'Pool | replace square apron and centre stripes')
    assert s.strip[-1]['removed']==252,s.strip[-1]
    n+=252
    # This photograph covers twelve complete central dashes on the
    # public transverse street. Preserve both flanking intersections.
    def dash(m,t,lo,hi,c):
        x,y,z=lo.T
        X,Y,Z=hi.T
        return (x>-190.25)&(X<-110.2)&(z>252.2)&(Z<252.45)&(y>.1039)&(Y<.1201)
    s.edit({11},dash,'Pool | amber centre dashes in front of slanted glass')
    assert s.strip[-1]['removed']==144,s.strip[-1]
    n+=144
    def supplier(g):
        extra_hz.side(SimpleNamespace(static=g,protect=lambda *_:None))
    def legacy(v):
        x,y,z=v.min(0)
        X,Y,Z=v.max(0)
        if not (x>-106.897 and X<-102.51 and z>268.17 and Z<431.82 and Y<.18):return False
        return ((Y<.162 and X-x>4.37)or(y>.166 and z>268.3))
    n+=retire(g,supplier,'HZ S3 S4 | track apron and garden side',legacy)
    n+=retire(g,observed_south._north_lip,'hz-south-pool-base',
              lambda v:v[:,1].min()>.276 and v[:,1].max()<.28)
    return n


def boundaries():
    # A modest flare on the junction in the panorama. Keep the south end
    # inside the free width between the entrance apron and existing lamp.
    result=[]
    for side,a,b in ((-1,-102.554,-101.764),(1,-94.76,-95.44)):
        edge=X+side*HALF
        p=[]
        for d in np.linspace(0.,1.,15):
            p.append((edge+(a-edge)*(1-d)**2,N+(265.803-N)*d))
        for d in np.linspace(0.,1.,11):
            p.append((edge+(b-edge)*d**2,428.154+(S-428.154)*d))
        result.append(p)
    return result


def _lane(g):
    g.begin('hz-pool-lane')
    left,right=boundaries()
    road=Polygon([*left,*right[::-1]])
    g.poly(road,LANE,'road:#484d56')
    for a,b in ((left[0],right[0]),(left[-1],right[-1])):
        g.quad((a[0],LANE,a[1]),(b[0],LANE,b[1]),(b[0],-.069,b[1]),(a[0],-.069,a[1]),'#495055')
    for x in -188.714286+7*np.arange(12):
        g.box(x,.1077,252.3373,2.75,.012,.133,'#deb44e')
    # The two lane arrows point in opposite directions. The arrow close
    # to the canopy also has a short turning branch visible in the aerial.
    for x,z,k in ((-116.514,254.79,1),(-114.833,249.971,-1)):
        g.flat(x,z,3.217,.178,.1145,'#e9eae5')
        g.raw([(x+k*1.423,.117,z-.383),(x+k*1.423,.117,z+.383),
               (x+k*2.504,.117,z)],[[0,1,2]],'#e9eae5')
        if k>0:
            g.stroke(x-.42,z,x+.367,z+.724,.116,.176,'#e9eae5')
            g.raw([(x+.28,.118,z+.322),(x-.109,.118,z+.723),
                   (x+.721,.118,z+.884)],[[0,1,2]],'#e9eae5')
    # The real flank has two yellow edges and short bays along its length.
    # There is no white crossing or dashed yellow centre in the photographed
    # near stretch. Retain the crosswalk on the separate public street.
    for i,p in enumerate((left,right)):
        d=-1 if i==0 else 1
        def line(u):return [(x+d*u,z)for x,z in p]
        g.poly(Polygon([*line(-.187),*line(-.067)[::-1]]),LANE+.008,GOLD)
        g.poly(Polygon([*line(.003),*line(.132)[::-1]]).intersection(rect(-104.,N+.015,-94.,S-.017)),.191,'#c9c9c2',.157)
        for z in np.arange(268.917,426.,17.718):
            x=X+d*(HALF-.365)
            g.flat(x,z,.284,.761,LANE+.006,'#303236')
            for t in np.linspace(-.312,.312,7):
                g.flat(x,z+t,.274,.023,LANE+.011,'#919691')
    for j,(a,b)in enumerate(((268.194,275.916),(331.867,340.628),(407.115,415.517))):
        for z in (a,b):
            g.flat(X,z,HALF*2-.336,.094,LANE+.012,GOLD)
        if j==1:
            for d in (1.,-1.):
                g.stroke(X+d*(HALF-.162),a+.063,X-d*(HALF-.162),b-.063,LANE+.015+(d+1)*.001,.071,'#c3a34e')
    for t in (296.219,376.926):
        g.disk(X+.221,t,.302,LANE+.005,'#626464',16)
        g.arc(X+.221,t,.295,LANE+.009,.034,'#333b3a',n=16)
    # End the narrow grey sidewalk at its future garden joint. Its west
    # edge follows the actual curb instead of closing the flared lane.
    edge=Polygon([*right,(-91.826,S),(-91.826,N)])
    side=rect(-102.,N,PARK_EDGE,S).intersection(edge)
    g.poly(side,WALK,'walk:#c3c3be',.265)
    for z in np.arange(264.073,433.,1.735):
        if 265.804<z<428.145:
            g.flat((RIGHT+PARK_EDGE)*.5,z,PARK_EDGE-RIGHT-.265,.021,.189,'#a7a89f')
    return road


def _forecourt(g,road):
    g.begin('hz-pool-striped-paving')
    allp=sh.union_all([rect(-188.263,N,-98.6,268.194),rect(-181.921,268.194,-98.6,268.471),
                     rect(-106.895,268.453,-98.6,431.806),rect(-101.88,431.78,-98.6,S)])
    allp=allp.difference(road)
    wells=sh.union_all([rect(x-.557,z-.638,x+.557,z+.638)for x,z in TREES])
    area=allp.difference(wells)
    g.poly(area,WALK,'walk:#c2c3c4',.254)
    # Broad bands pass around the east corner. Diagonal cut lines keep
    # the two perpendicular patterns in register without overlapping.
    corner=Polygon([(-199.,N),(-101.41,N),(-106.891,268.511),(-199.,268.511)])
    north=area.intersection(corner)
    east=area.difference(corner)
    for z in (262.054,264.732,267.396):
        g.poly(north.intersection(rect(-188.27,z-.541,-99.,z+.541)),.19,'walk:#858d94')
    for x in (-106.126,-104.266,-102.425,-100.704):
        g.poly(east.intersection(rect(x-.378,N,x+.378,S)),.19,'walk:#89919a')
    for x in np.arange(-187.919,-100.576,1.781):
        g.poly(north.intersection(rect(x-.013,N,x+.013,268.594)),.196,'#a1a4a3')
    for z in np.arange(257.719,268.449,.847):
        g.poly(north.intersection(rect(-188.21,z-.011,-100.,z+.011)),.198,'#9fa3a3')
    for z in np.arange(269.411,431.467,1.881):
        g.poly(east.intersection(rect(-106.868,z-.012,-100.427,z+.012)),.196,'#989b9c')
    g.poly(allp.intersection(rect(-188.238,N,-102.309,N+.209)),.202,'#cfcdc5')
    g.poly(allp.intersection(rect(-188.253,259.88,-103.713,260.077)),.199,'#939697')
    g.poly(allp.intersection(rect(-181.761,267.642,-107.341,267.791)),.201,'#696e70')
    for x,z in TREES:
        g.flat(x,z,1.114,1.276,.143,'#766c53')
        g.border(x,z,1.202,1.368,.207,.118,'#d8d6cf')
        # The light braces sit on the soil and meet the original trunk.
        for j in range(3):
            a=2*np.pi*j/3+.248
            u,v=np.cos(a),np.sin(a)
            g.beam((x+.529*u,.139,z+.53*v),(x+.119*u,1.484,z+.119*v),.043,.048,'#80725a')
    for x in (-174.15,-144.137,-114.127):
        g.flat(x,257.605,.974,.373,.206,'#4f545a')
        for u in np.arange(-.411,.461,.098):
            g.flat(x+u,257.604,.029,.337,.209,'#949d98')


def _screens(g):
    g.begin('hz-pool-return-screen')
    # Pale stand-off rail around the two retained groups. The exposed
    # door between them stays completely free. No equipment layout change.
    for a,b in ((272.173,280.714),(286.803,291.392)):
        x=-103.528
        for u,v in (((x,a),(x,b)),((x,a),(-106.247,a)),((x,b),(-106.247,b))):
            p,q=np.array(u),np.array(v)
            n=int(np.ceil(np.linalg.norm(q-p)/.171))
            for j in range(n):
                point=p+(q-p)*(j+.5)/n
                g.box(point[0],.878,point[1],.046,1.342,.043,'#9eacaf')
            if p[0]!=q[0]:p[0]-=.032
            for y in (.341,1.466):
                g.beam((p[0],y,p[1]),(q[0],y,q[1]),.052,.054,'#c5cdcb')
        for z in np.linspace(a,b,round((b-a)/1.88)+1):
            g.box(x+.018,.879,z,.078,1.401,.081,'#9caaac')
            g.box(x+.018,.241,z,.168,.127,.144,'#a4aba8')


def build(s):
    if s.key!='hangzhou':return []
    removed=_retire(s)
    g=s.static
    road=_lane(g)
    _forecourt(g,road)
    _screens(g)
    s.notes.append(dict(section='Hangzhou | sports hall pool forecourt',evidence=FILE,
        retired=removed,treeWells=len(TREES),pavingRoute='east',note='改游泳馆北面树池和东北转角条带铺地，收窄体育馆东侧小路，保留原东门与北窗。'))
    return shots(FILE,[
        ('S4','corner',[-126.628,7.37,272.217],[-84.761,25.545,243.783],56,1.62),
        ('S4','bay',[-98.086,1.35,266.617],[-103.821,24.012,246.719],52,1.55),
        ('S4','strip',[-133.444,1.164,264.726],[-106.868,5.036,254.726],45,1.58),
        ('S4','rail',[-104.629,1.229,277.134],[-98.691,4.926,268.531],53,1.56),
        ('S3','lane',[-99.38,.989,321.666],[-98.194,4.438,266.217],49,1.57)])


def catalog(byid,add,ref,pose):
    for key,change,names in (
        ('S4','按体育组团全景改游泳馆东北角，深浅两种铺地在转角换向，方树池和低围栏分开。',['游泳馆北侧铺地','泳馆树池','体育馆东北转角']),
        ('S3','体育馆东侧小路在北端放宽，沿路是两条黄色边线，两旁铺地与馆前台阶相接。',['体育馆东侧小路','体育馆条纹铺地'])):
        b=byid[key]
        b.update(geometryUpdated=True,latestChange=change,work=b.get('work','')+change,
                 limits=b.get('limits','')+'路宽、树池和分色条带按全景估计，南段延续可见的铺地节奏。')
        b['aliases']=list(dict.fromkeys([*names,*b.get('aliases',[])]))
