"""Photographed bicycle shelters and open charge points in the first precinct."""
from math import pi, sin, cos
import numpy as np
from shapely.geometry import box
from sitekit import ROOT, read
from refine_xy import Face
from walk_life import views
from sight_life import refs

FILE='evidence/sight-life6.json'
DATA=read(ROOT/FILE)
BID='西北生活区-'
# (old centre and plan dimensions, triangle count). The earlier proxy bikes,
# unsupported plinths, cover and rails are removed as a single indexed set.
OLD=[(-474.,-474.4,3.3,24.6,3296),(-391.5,-522.08,73.61,6.73,7760),
     (-345.71,-489.68,6.48,18.78,5708),(-255.3,-482.55,14.19,5.28,2564),
     (-506.18,-381.15,2.71,11.86,252)]
STEEL='#829192'
TRIM='#acb6b1'
SHADE='#516365'
GROUND=.178
GLAZE=('#51b5c5','#49aec1','#52bdcc')


def retire(s,rows,section):
    count=[0]*len(rows)
    def cut(m,t,a,b,c):
        mask=np.zeros(len(t),bool)
        for i,(x,z,w,l,_) in enumerate(rows):
            select=((a[:,0]>=x-w/2-.449)&(b[:,0]<=x+w/2+.449)&
                    (a[:,2]>=z-l/2-.449)&(b[:,2]<=z+l/2+.449)&
                    (a[:,1]>.092)&(b[:,1]<4.14))
            mask|=select
            count[i]+=int(select.sum())
        return mask
    p=len(s.strip)
    s.edit({59},cut,section)
    n=sum(v['removed'] for v in s.strip[p:])
    assert [r[-1] for r in rows]==count and n==sum(count),(count,n)
    return n


def _xy(f,u,d):
    x,_,z=f.p(u,0,d)
    return x,z


def pad(s,f,a,b,c,d,y=GROUND,protect=True):
    x0,z0=_xy(f,a,c)
    x1,z1=_xy(f,b,d)
    shape=box(min(x0,x1),min(z0,z1),max(x0,x1),max(z0,z1))
    s.static.poly(shape,y,'tile:#bcbcb4',y+.157)
    if protect:s.protect(shape,'Residence | shelter and apron',.076)
    return shape


def scooters(s,f,us,d,side,y=GROUND,seed=2):
    rng=np.random.default_rng(seed)
    angle=(pi*.5 if f.nz else pi)+(pi if side<0 else 0)
    for j,u in enumerate(us):
        x,z=_xy(f,u,d+rng.uniform(-.046,.046))
        model=('Charcoal scooter','Pearl scooter','Cycle blue','Charcoal scooter','Pearl scooter')[(j+seed)%5]
        s.place(model,x,y,z,angle+rng.uniform(-.085,.105),.945+rng.uniform(0,.071))


def rack(f,a,b,d,side=-1,col='#818f8c'):
    for u in np.linspace(a,b,round((b-a)/4.46)+1):
        f.box(u,.794,d,.075,1.324,.081,STEEL)
    f.box((a+b)/2,1.329,d,b-a,.096,.083,col)
    for j,u in enumerate(np.arange(a+.22,b-.102,1.066)):
        f.box(u,1.326,d+side*.078,.175,.157,.092,'#c5c8c1')
        f.pane(u,1.32,d+side*.129,.091,.064,'#4a5856')
        if j%6==0:
            f.box(u+.339,1.564,d,.422,.526,.269,'#c3c9c4')
            f.pane(u+.339,1.61,d+side*.146,.251,.21,'#bd664a')
    if b-a>4.6:
        f.box((a+b)/2,1.095,d,b-a,.042,.076,'#9ba39a')


def grille(f,a,b,d,base=GROUND):
    if b-a<.118:return
    for h in (base+.076,2.363,2.592):
        f.box((a+b)/2,h,d,b-a,.043,.052,STEEL)
    for x in (a,b):f.box(x,(2.63+base)/2,d,.083,2.63-base,.078,STEEL)
    for x in np.linspace(a,b,max(2,round((b-a)/.18)+1))[1:-1]:
        f.box(x,(base+2.59)/2,d,.031,2.59-base,.036,TRIM)


def _red(f,u,d,sign):
    # Small red bag and two long-handled implements in the reference.
    for y in (2.167,2.357):
        f.bar((u-.876,y,d),(u+.768,y,d),.018,'#b64538')
        for v in (-1,1):
            f.bar((u-.968,y+v*.069,d),(u-.828,y,d),.016,'#ba4335')
        f.bar((u-.968,y-.071,d),(u-.968,y+.071,d),.015,'#b24236')
    f.box(u-.087,2.023,d+sign*.052,.237,.426,.078,'#ad372f')
    f.pane(u-.087,2.134,d+sign*.1,.143,.023,'#c99a7f')


def front(f,which,L):
    x,z=_xy(f,which*L/2,0)
    return Face(f.g,x,z,f.nz*which,-f.nx*which)


def arch(f,length,width,step,edge=2.748,rise=.813,plain=False):
    h,r=length/2,width/2
    us=np.linspace(-h+.083,h-.083,round((length-.166)/step)+1)
    def y(d):return edge+rise*(1-(d/r)**2)
    ds=np.linspace(-r,r,11)
    for i,(a,b) in enumerate(zip(ds,ds[1:])):
        f.g.quad(f.p(-h,y(a),a),f.p(h,y(a),a),f.p(h,y(b),b),f.p(-h,y(b),b),GLAZE[i%3])
    for d in (-r,-r*.47,0.,r*.47,r):
        f.box(0,y(d)-.034,d,length+.027,.068,.059,STEEL)
    for i,u in enumerate(us):
        for a,b in zip(ds,ds[1:]):
            f.beam((u,y(a)-.057,a),(u,y(b)-.057,b),.063,.064,TRIM)
        f.box(u,edge-.108,0,.063,.084,width,STEEL)
        if i in (0,len(us)-1) or i%4==1:
            for j,d in enumerate(np.linspace(-r*.837,r*.837,7)):
                f.beam((u,edge-.09,d),(u,y(d)-.061,d),.045,.044,TRIM)
                x=d+(1 if j%2 else -1)*r*.258
                if abs(x)<r:
                    f.beam((u,edge-.105,d),(u,y(x)-.078,x),.042,.044,STEEL)
        d0=[0.] if plain else [-r+.085,r-.085]
        for d in d0:
            f.box(u,(GROUND+edge)/2,d,.087,edge-GROUND+.084,.083,STEEL)
            for s in (-1,1):
                if abs(d+s*.822)<r:
                    f.beam((u,1.832,d),(u,edge-.12,d+s*.818),.061,.049,STEEL)
        if i%3==1:
            f.bar((u,2.276,0),(u,edge-.105,0),.012,SHADE)
            f.g.orb(*f.p(u,2.275,0),.098,.104,.098,'#a93832',7,4)
    return us


def _bench(f,u,d):
    for k in range(5):
        f.box(u,.613,d+(k-2)*.077,1.831,.056,.067,'#b5ae8c')
    for h in (.731,.857,.983,1.109):
        f.box(u,h,d-.217,1.831,.103,.055,'#b6b18e')
    for k in (-.749,.749):
        f.box(u+k,.574,d,.054,.063,.492,'#48504c')
        f.box(u+k,.812,d-.207,.049,.663,.054,'#414d49')
        for sign in (-1,1):
            f.beam((u+k,GROUND,d+sign*.256),(u+k,.583,d+sign*.13),.067,.051,'#474e4b')


def _north(s):
    g=s.static
    g.begin('No. 107 | north arch, gates and centre aisle')
    f=Face(g,-391.5,-522.08,0,1)
    L=73.61
    pad(s,f,-37.076,38.038,-3.68,3.68)
    # Extra apron at the east end meets the diagonal of the main lane.
    g.poly(box(-353.47,-525.733,-343.417,-518.482),.143,'tile:#b6bbb4',.276)
    arch(f,L,6.73,3.753)
    for end in (-1,1):
        q=front(f,end,L)
        for x in (-1,1):
            grille(q,*sorted((x*1.012,x*3.236)),.0)
        if end>0:
            _red(q,1.952,.083,1)
            q.box(-1.379,1.86,.043,.501,.737,.041,'#e3e0d4')
            for y in (1.611,1.738,2.13):q.pane(-1.379,y,.073,.368,.038,'#a4644b')
    for k in (-1,1):
        rack(f,-36.514,36.489,k*3.003,-k)
        scooters(s,f,[-28.627,-22.451,-15.18,-6.011,7.738,15.726,21.422,27.172,
                      30.224,31.216,32.237,33.206,34.228],k*2.053,k,seed=2+k)
    for u in np.arange(-36.256,36.82,1.143):
        f.blade(u,GROUND+.009,-3.668,3.668,.013,'#9fa7a5')
    for d in (-.968,0,.968):
        f.blade(0,GROUND+.011,d-.01,d+.01,L,'#9ba5a2')


def _east(s):
    g=s.static
    g.begin('No. 107 | lateral garden entrance, seat and edging')
    # Leave the carriageway on the east free. The old outer posts sat over
    # the edge of the street. The hinged panel in the older proxy is absent
    # in this view: the opening faces the street partway along the shelter.
    f=Face(g,-346.617,-489.68,-1,0)
    pad(s,f,-9.721,10.025,-3.228,3.217)
    arch(f,18.78,5.514,3.096)
    grille(f,-9.297,9.298,2.679)
    grille(f,-9.297,.059,-2.668)
    grille(f,3.133,9.296,-2.668)
    for sign in (-1,1):
        q=front(f,sign,18.78)
        grille(q,-2.677,2.677,.008)
    rack(f,-8.911,8.911,2.386)
    scooters(s,f,[-8.172,-6.989,-5.694,-3.893,-1.91,.174,1.65,3.288,4.916,6.061,7.931],1.495,1)
    scooters(s,f,[-7.273,-5.858,-4.293,4.813,6.862,7.886],-1.644,-1)
    # A low stone curb and a wooden seat at the south return, with a clear
    # opening left beside the curb for the side entrance.
    end=front(f,1,18.78)
    _red(end,1.137,.09,1)
    pad(s,f,10.026,11.304,-3.213,3.008,.167)
    _bench(end,-.439,.538)
    f.box(10.973,.345,.016,.34,.359,5.571,'#c7c6bb')
    f.box(-.767,.437,-2.823,1.875,.542,.277,'#aaa69b')
    f.box(-.802,.721,-2.828,1.935,.057,.315,'#c8c4b7')
    f.box(7.305,.421,-2.872,3.88,.507,.248,'#a4a69d')
    x,z=_xy(f,9.874,-2.791)
    g.post(x,z,.165,3.755,.047,'#afb4b2')
    f.beam((9.874,3.721,-2.791),(10.53,4.051,-2.694),.073,.063,'#b5b9b5')
    g.orb(*f.p(10.54,4.037,-2.691),.19,.086,.416,'#899294',8,4)


def _south(s):
    g=s.static
    g.begin('No. 109 | open arch and central charging rail')
    f=Face(g,-255.74,-482.55,0,1)
    pad(s,f,-7.351,7.638,-3.053,3.197)
    arch(f,14.19,5.28,3.571,2.694,1.054,True)
    rack(f,-6.792,6.873,.019,1)
    for k in (-1,1):
        scooters(s,f,[-6.174,-5.024,-3.616,-1.34,.291,1.373,2.635,4.292,5.481],1.259*k,-k,seed=4+k)
    f.box(4.212,1.606,.003,.954,.61,.363,'#b2c1be')
    f.pane(4.491,1.628,.191,.302,.391,'#bd593d')
    q=front(f,1,14.19)
    q.box(1.211,2.369,-.067,.364,.538,.107,'#b44535')
    q.bar((1.211,2.581,-.063),(1.211,2.753,-.063),.024,'#8c908e')
    for i in (0,.223):
        g.post(-248.78,-482.089+i,GROUND,.573,.097,'#ac3425')
        g.post(-248.78,-482.089+i,.568,.621,.043,'#734438')


def _brick(f,a,b,d,top=2.345):
    # A thin bonded wall. Keep a low-contrast mortar pattern so the short
    # red-orange fittings read separately even in the shadow of the canopy.
    f.box((a+b)/2,(top-.135)/2,d,b-a,top+.135,.158,'#966959')
    f.box((a+b)/2,top+.037,d,b-a+.042,.081,.236,'#a7775c')
    f.pane((a+b)/2,.329,d-.086,b-a,.426,'#a59e8d')
    for j,y in enumerate(np.arange(.584,top,.118)):
        f.pane((a+b)/2,y,d-.089,b-a,.011,'#b58971')
        if j%3==0:
            for u in np.arange(a+.116+(j%2)*.198,b-.073,.404):
                f.pane(u,y+.061,d-.088,.012,.104,'#ab7a63')


def _west(s):
    g=s.static
    g.begin('No. 107 | wall-side row and shallow cyan lean-to')
    f=Face(g,-474.,-474.4,-1,0)
    pad(s,f,-12.696,12.69,-2.053,1.909)
    pad(s,f,-13.141,13.315,-7.552,-2.054,.117)
    _brick(f,-12.66,12.66,1.642,2.63)
    ds=np.linspace(-1.77,1.537,6)
    def h(d):return 2.813+.147*d-.092*d*d
    for i,(a,b) in enumerate(zip(ds,ds[1:])):
        g.quad(f.p(-12.34,h(a),a),f.p(12.34,h(a),a),f.p(12.34,h(b),b),f.p(-12.34,h(b),b),GLAZE[i%3])
    for d in (-1.746,-.054,1.478):
        f.box(0,h(d)-.036,d,24.687,.07,.047,STEEL)
    for u in np.linspace(-12.267,12.267,8):
        f.box(u,1.424,1.434,.107,2.584,.099,STEEL)
        f.beam((u,1.834,1.433),(u,h(.157)-.059,.157),.077,.063,STEEL)
        for a,b in zip(ds,ds[1:]):f.beam((u,h(a)-.042,a),(u,h(b)-.042,b),.058,.064,TRIM)
    rack(f,-12.147,12.143,1.311,-1,'#af5647')
    scooters(s,f,[-11.27,-10.193,-8.18,-6.71,-4.992,-1.777,1.127,2.668,3.732,5.471,7.217,9.332,10.423,11.47],.346,1)


def _open(s):
    g=s.static
    g.begin('No. 102 | exposed wall-mounted outlets')
    # Place the wall on the boundary side, leaving the outlet face towards
    # the residential block. No shelter or opening through the wall.
    f=Face(g,-506.18,-381.15,-1,0)
    pad(s,f,-6.446,6.48,-4.018,1.536)
    _brick(f,-6.436,6.47,1.451,2.439)
    f.box(0,.313,.326,12.831,.288,1.941,'#b0a999')
    f.box(.013,.471,-.616,12.844,.067,.105,'#99947f')
    for u in (-6.163,-2.259,2.168,5.843):
        f.box(u,.949,.339,.097,1.029,.079,'#505d5d')
    f.box(0,1.385,.313,12.244,.117,.089,'#7e8884')
    f.box(0,1.176,.328,12.279,.044,.046,'#b64f31')
    for u in np.arange(-5.868,5.976,.866):
        f.box(u,1.401,.246,.235,.152,.074,'#cd6139')
        f.pane(u,1.412,.204,.077,.074,'#f6b774')
    f.box(1.294,1.611,.182,.576,.627,.176,'#9ba29d')
    f.pane(1.283,1.595,.085,.369,.399,'#a64630')
    for u in (-3.786,-3.521):
        g.post(*_xy(f,u,-.077),.448,.874,.103,'#aa3128')
    scooters(s,f,[-2.654,-1.596,.157,1.456,3.394,4.787],-1.774,1)
    for u in np.arange(-6.186,6.32,1.127):
        f.blade(u,GROUND+.007,-3.976,-.66,.016,'#a3a499')


def build(s):
    assert s.key=='xueyuan'
    n=retire(s,OLD,'First precinct | empty shelter proxies and reversed wall-side rail')
    for fn in (_north,_east,_south,_west,_open):fn(s)
    s.notes.append(dict(section='First precinct | four shelters and a brick wall charging rail',retired=n,source=FILE))
    return views(DATA,'sightlife6')


def catalog(byid,add,ref,pose):
    for k,codes in (('01',['west','north','east']),('04',['south']),('09',['open'])):
        b=byid[BID+k]
        refs(b,ref,'SIGHTLIFE6',DATA,[*codes,'plan'])
        note=DATA['changes'][k]
        b['work']+=note
        b['geometryUpdated']=True
        b['latestChange']=note
        b['limits']+=DATA['limits']
