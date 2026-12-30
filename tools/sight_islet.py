"""Green Garden's reed islet, lotus shoals and mallards. Static summer survey."""
from math import tau,cos,sin,sqrt,pi,atan2
import numpy as np
import shapely as sh
from shapely.geometry import Point,Polygon,LineString
from sitekit import read,ROOT
from sight_garden import limestone

CENTER=(21.76,-259.35)
BEARING=-.73
SURFACE=.15

def local(a,b):
    return [CENTER[0]+a*cos(BEARING)-b*sin(BEARING),CENTER[1]+a*sin(BEARING)+b*cos(BEARING)]

def island():
    return Polygon([local(a,b)for a,b in [(-6.,-.11),(-5.611,-1.09),(-4.08,-2.32),
        (-2.93,-2.638),(-1.52,-2.404),(.03,-2.121),(2.036,-2.392),(3.451,-1.745),
        (5.62,-1.226),(6.271,-.256),(5.832,.836),(4.785,1.41),(2.132,1.601),(.451,1.927),
        (-1.24,2.37),(-2.96,2.717),(-4.928,2.223),(-5.62,1.213)]])

def reeds(g,straw):
    rng=np.random.default_rng(1246+straw)
    colors=(['#656030','#938341','#b49f58','#c5ae73','#a2974f'] if straw else
            ['#4c622d','#718937','#829749','#9ca742','#88934d'])
    # A small clump, carrying both the slender blades and seed-bearing stalks.
    for i in range(23):
        a=2.39996*i+.42
        r=.294*sqrt((i+.48)/23)
        D=np.array([cos(a),0,sin(a)])
        W=np.array([-sin(a),0,cos(a)])
        h=rng.uniform(.48,1.34)*(.96-r)
        base=D*r+[0,-.049,0]
        angle0=rng.uniform(.142,.68)
        mid=base+D*(h*angle0*.17)+[0,h*.516,0]
        peak=base+D*(h*angle0*.789)+[0,h,0]
        w=W*.025
        g.quad(base-w*.58,mid-w,mid+w,base+w*.58,colors[i%3])
        g.raw([mid-w,mid+w,peak],[(0,1,2)],colors[2+i%3])
        if i%4==1:
            v=base+D*.117+[0,h*1.37,0]
            g.quad(base-w*.195,base+w*.195,v+w*.13,v-w*.13,colors[3])
            g.orb(*v,.023,.124,.023,'#b6a178' if straw else '#ad9457',4,2)

def fowl(g,drake):
    """The long horizontal body and rounded head follow the two birds in the gallery.
    Profile offsets denote a series of sections from the tail to the breast.
    """
    grey='#c1c1bb' if drake else '#b19a7a'
    dark='#453127' if drake else '#584132'
    # Lower third sits below the waterline.
    sections=[(-.331,.085,.006,.009),(-.23,.062,.059,.034),(-.148,.026,.106,.074),
              (-.03,.026,.121,.101),(.084,.038,.111,.114),(.155,.051,.08,.084),
              (.193,.059,.045,.055),(.211,.058,.005,.007)]
    def bands(seq,paints,n):
        circles=[]
        for x,y,rz,ry in seq:
            circles.append([[x,y+ry*cos(t),rz*sin(t)] for t in np.arange(n)*tau/n])
        for j,(l,r)in enumerate(zip(circles,circles[1:])):
            for i in range(n):g.quad(l[i-1],l[i],r[i],r[i-1],paints[j])
        for k in (0,-1):
            for i in range(n-2):
                g.raw(circles[k],[(0,i+1,i+2)] if k<0 else [(0,i+2,i+1)],paints[k])
    bands(sections,['#292727','#e7e1d6',grey,grey,dark,dark,dark],32)
    for sign in (-1,1):
        g.orb(-.059,.072,sign*.073,.152,.053,.047,'#98978f' if drake else '#74533d',20,8)
        # Folded primaries, light edging and the short blue speculum.
        for j in range(7):
            z=sign*(.085+.0054*j)
            color=('#4d5151' if drake else '#59453a') if j<2 else '#827b71' if drake else '#886a4b'
            if j==2:color='#d3d6ce'
            if j==3:color='#304573'
            g.orb(-.151+j*.013,.06+.0074*j,z,.087-j*.006,.009,.009,color,8,3)
        if not drake:
            for i in range(9):
                for j in range(4):
                    x=-.179+i*.023
                    y=.083+j*.0116
                    q=1-((x+.071)/.137)**2-((y-.08)/.046)**2
                    if q<.067:continue
                    g.orb(x,y,sign*(.075+.045*sqrt(q)),.011,.0042,.0026,'#58412f',6,3)
    g.orb(.116,.102,0,.074,.087,.068,dark,24,11)
    head='#145445' if drake else '#8d7657'
    if drake:
        g.orb(.119,.144,0,.073,.0095,.069,'#fcf4e3',24,6)
    g.orb(.127,.166,0,.067,.063,.063,head,26,11)
    g.orb(.147,.205,0,.081,.072,.071,head,34,18)
    # The top of the head is a single uninterrupted oval.
    for sign in (-1,1):
        if not drake:
            g.orb(.161,.217,.062*sign,.045,.0085,.0056,'#463129',9,4)
            g.orb(.159,.228,.06*sign,.04,.005,.0056,'#cba879',8,3)
        g.orb(.174,.217,.065*sign,.0104,.0104,.006,'#b99c59',10,5)
        g.orb(.175,.217,.068*sign,.0086,.009,.0072,'#161913',10,5)
        g.orb(.177,.22,.0745*sign,.00213,.002,.0013,'#fffbea',6,3)
    bill='#e1bc52' if drake else '#887860'
    bands([(.197,.191,.028,.022),(.227,.184,.027,.014),(.267,.172,.031,.011),
           (.286,.165,.029,.009),(.295,.165,.019,.0065)],[bill,bill,bill,'#393830'],10)
    for k in (-1,1):
        g.orb(.244,.191,k*.014,.007,.0027,.003,'#4c3827',8,3)

def soft(g,form,k):
    # Use the existing smooth-surface normals, with material breaks at feathers.
    form(g,k)
    for name in list(g.parts):
        if name.startswith('#'):g.parts['skin:'+name]=g.parts.pop(name)

def shallows(site):
    g=site.static
    g.begin('Lü Yuan | reed bank and rock toe')
    land=island()
    assert land.is_valid
    g.poly(land,.342,'#786546',.284)
    g.poly(land.buffer(-.193,quad_segs=2),.419,'#888053',.083)
    rng=np.random.default_rng(4249)
    edge=land.exterior
    for j,s in enumerate(np.arange(.05,edge.length,.699)):
        a,b=edge.interpolate(s),edge.interpolate(s+.06)
        limestone(g,a.x,.031,a.y,.468,rng.uniform(.29,.444),.364,atan2(b.y-a.y,b.x-a.x),70+j,True)
    for k in (0,1):
        site.kit('Reed bed '+str(k),lambda g,k=k:reeds(g,k))
        site.kit('Lü Yuan mallard '+str(k),lambda g,k=k:soft(g,fowl,k))
    interior=land.buffer(-.16)
    for x in np.arange(15.61,28.45,.445):
        for z in np.arange(-264.85,-253.42,.439):
            X,Z=x+rng.uniform(-.128,.128),z+rng.uniform(-.134,.134)
            if not sh.contains_xy(interior,X,Z):continue
            s=rng.uniform(.863,1.431)
            site.place('Reed bed '+str(int(rng.uniform()<.25)),X,.357,Z,rng.uniform(-pi,pi),s)
    # Only a transient summer vignette. A clear ring of water surrounds each bird.
    birds=[(21.613,-254.468,-.226,1),(20.871,-253.883,-.259,0)]
    for x,z,a,k in birds:
        assert land.distance(Point(x,z))>.44
        site.place('Lü Yuan mallard '+str(k),x,SURFACE,z,a,1.)
        for r in (.218,.296,.391):
            phase=-1.183+a
            g.arc(x-.079*cos(a),z-.079*sin(a),r,SURFACE+.006,.006,'#91b5a6',phase+3.052,phase+5.564,18)
    return land

def pad(g,k):
    """Lightweight mid-distance leaves. The original high-detail flowers stay intact."""
    n=14
    y=[.368,.219,.521][k]
    r=[.396,.361,.365][k]
    vec=[]
    for j in range(n):
        a=j*tau/n
        radius=r*(1+.051*sin(3*a+.7*k))
        vec.append([radius*cos(a),y+.114+.043*sin(a*3+k)+(.05+.078*k)*sin(a),radius*sin(a)])
    g.pipe([.064,-.01,.041],[0,y,0],.009,'#677839',4)
    center=np.array([0,y,0])
    for j in range(n):
        a,b=np.array(vec[j-1]),np.array(vec[j])
        color=['#638d37','#60903b','#658e33'][k]
        inner=lambda p:.52*(p+center)-np.array([0,.026+y*.04,0])
        g.quad(a,inner(a),inner(b),b,color)
        g.raw([center,inner(b),inner(a)],[(0,1,2)],['#61842b','#416e33','#60822c'][k])

def infill(site,land):
    from observed_lotus import BLOOM,LEAF
    lagoon=Polygon(site.srcMeta['gardens']['green']['lakeEdge']).buffer(-1.427)
    # Leave irregular openings around the bridge and the reed bed. Protect
    # existing water-level viewpoints without cutting channels across the pool.
    voids=[land.buffer(1.14),Point(21.25,-254.32).buffer(2.62),
           Point(7.81,-233.52).buffer(3.86),Point(5.652,-232.263).buffer(4.09),
           Point(13.54,-231.1).buffer(2.522),Point(15.13,-231.37).buffer(1.209),
           Point(19.22,-235.71).buffer(1.16),Point(22.16,-235.09).buffer(1.26),
           LineString([(8.2,-300),(15.41,-309)]).buffer(8.329)]
    patch=lagoon.difference(sh.union_all(voids))
    sh.prepare(patch)
    for k in range(3):site.kit('Peltate pad '+str(k),lambda g,k=k:soft(g,pad,k))
    present=np.array([(x,z)for name,values in site.places.items() if name.startswith((LEAF,BLOOM))for x,_,z,_,_ in values])
    seed=np.random.default_rng(271931)
    i=0
    for n,z in enumerate(np.arange(-302,-214,.646)):
        for x in np.arange(-9+(n%2)*.347,54,.746):
            X,Z=x+seed.uniform(-.157,.157),z+seed.uniform(-.181,.181)
            if not sh.contains_xy(patch,X,Z):continue
            if np.min(np.sum((present-[X,Z])**2,axis=1))<.432**2:continue
            p=.708+.167*cos(X*.417-Z*.312)+.113*sin(X*.23+Z*.421)
            if Z < -262.:p*=max(.11,1.-(-262-Z)*.023)
            if Z > -254. and X<28. and abs(Z+232.23+.248*(X-6.6))<2.37:p*=.167
            if Z> -253. and X>14. and Z< -239.:p+=.138
            if seed.uniform()>p: continue
            k=int(seed.integers(0,3))
            site.place('Peltate pad '+str(k),X,SURFACE,Z,seed.uniform(-pi,pi),seed.uniform(.828,1.218));i+=1
    assert 1400<i<5100,i
    site.notes.append(dict(section='Green Garden seasonal lotus drifts',extraPads=i,
                measuredBy='retained lake, reed contour and camera clearances',source='evidence/sight-islet.json'))

def build(site):
    land=shallows(site)
    infill(site,land)
    return views()

def catalog(byid,add,ref,pose):
    sid='XY.ISLET'
    v=views()
    ref(sid,'北航新闻网 · 绿园野鸭岛','https://news.buaa.edu.cn/info/1009/60241.htm',
        '文章记述野鸭岛、芦苇和野鸭。岛的位置由俯视影像与桥上全景互校。','2023')
    land=island()
    b=add('XY-ISLET','野鸭岛',list(land.bounds),[CENTER[0],.82,CENTER[1]],v[0]['eye'],v[0]['fov'],
        '绿园荷花池中部，石桥东北侧。请从岸边观赏。',
        '斜向的小岛边缘有低石，岛上长着一丛芦苇。岸边可以看到密集的荷叶。',
        [sid],aliases=['绿园野鸭岛','荷花池野鸭岛','芦苇岛','绿园水鸟'],
        limits='轮廓和高度按三版俯视影像与桥上全景估计。水鸟、花期和草色为场景示意。',level='direct',
        areas=[[list(p)for p in list(land.exterior.coords)[:-1]]],top=1.805)
    b.update(geometryUpdated=True,stage='景观')
    byid['XY-GREEN']['aliases'].extend(['绿园荷塘','盛夏荷叶'])

def views():
    doc=read(ROOT/'evidence/sight-islet.json')
    return [dict(id=v['id'], code='refine-obs-sightislet-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
