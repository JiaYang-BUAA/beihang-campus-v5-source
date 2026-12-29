"""Shahe axis, exterior details registered against the campus photographs.

All positions are in the same local metres as the frozen model. Geometry
shared by the still, drained and fountain compositions is stored once.
"""
from collections import Counter
from math import cos,sin,pi
from sitekit import ROOT,read,rect,np

FILE='evidence/mirror-shahe.json'
SRC=read(ROOT/FILE)['sources']
X=-5.
Z=-97.01
PYRAMIDS=(X-25.68,X+25.68)
RIM='steel:#9ca5a6'
EDGE='#a49f94'
POOL=.574


def retire(s):
    g=s.static
    g.begin('Shahe | retain surveyed curtain-wall panes at the correct depth')
    counts=Counter()
    def choose(m,t,lo,hi,mid):
        def mask(x,X,z,Z,y,Y):
            return ((lo[:,0]>x-.001)&(hi[:,0]<X+.001)&(lo[:,1]>y-.001)&(hi[:,1]<Y+.001)
                    &(lo[:,2]>z-.001)&(hi[:,2]<Z+.001))
        rm=np.zeros(len(t),dtype=bool)
        for i,cx in enumerate(PYRAMIDS):
            a=mask(cx-4.68,cx+4.68,Z-4.68,Z+4.68,.385,6.53)
            counts[str(i)+'-'+str(m)]+=int(a.sum())
            rm|=a
        if m==54:
            # Move only the upper glass of the recessed doorway and the glazed
            # leaves in the slot windows into the facade reflection pass. Every
            # vertex remains in the original plane. Do not open up the lobby.
            fg=mask(-125,110,-144.311,-144.309,1.73,11.87)
            porch=mask(-19,9,-162.13,-162.065,6.65,12.29)
            for label,a,clr in [('porch',porch,'porch:#657e8b'),('slots',fg,'porch:#365366')]:
                counts[label]+=int(a.sum())
                if a.any():
                    v=t[a].reshape(-1,3)
                    g.raw(v,np.arange(len(v)).reshape(-1,3),clr)
                    rm|=a
        if m==61:
            # The north apron has three rows of six on either side in the
            # estate photograph. The separate southern bank is retained.
            jets=mask(-21.1,11.1,-103,-92,.728,1.35)
            counts['apron']+=int(jets.sum())
            rm|=jets
        return rm
    s.edit({53,54,55,61},choose,'Sky Mirror | casements, glass lights, cascade outlets')
    for i in (0,1):
        for m,n in ((53,744),(54,4),(55,12),(61,672)):
            assert counts[str(i)+'-'+str(m)]==n,counts
    assert (counts['apron'],counts['slots'],counts['porch'])==(1512,1760,72),counts
    return dict(counts)


def lantern(g,cx,cz,side):
    # Design drawing: light wells about 46 x 60 pixels relative to a pool
    # width of 210 px on the reference thumbnail. Ground and coping are
    # wider than the glass, and only the long faces have the 12-panel run.
    w,d=7.64,9.74
    b,y,rise=.29,3.024,3.74
    g.begin('Sky Mirror | '+side+' glass pyramid')
    g.box(cx,(y+b)/2,cz,w,y-b,d,'pier:#c0ab8d')
    g.box(cx,y+.019,cz,w+.08,.082,d+.08,'#c9ba9e')
    # The east and west walls carry a narrow lamp above the horizontal joint.
    face=[(-1,-1),(-1,1),(1,1),(1,-1)]
    for i,(u,v) in enumerate(face):
        a=np.array([cx+u*w/2,0.,cz+v*d/2])
        U,V=face[(i+1)%4]
        h=np.array([cx+U*w/2,0.,cz+V*d/2])
        length=float(np.linalg.norm(h-a))
        ox=(a[0]+h[0])/2-cx;oz=(a[2]+h[2])/2-cz
        norm=np.array([ox,0.,oz])/max(abs(ox),abs(oz))
        def p(t,Y,e):
            return a+(h-a)*t+norm*e+np.array([0,Y,0])
        for Y in (b+.14,b+1.305,y-.362):
            g.beam(p(0,Y,.008),p(1,Y,.008),.018,.018,'#97866f')
        n=12 if i%2==0 else 13
        for j in range(1,n):
            g.box(*p(j/n,(y+b)/2,.011),.022,y-b-.014,.022,'#aa9479')
        if i in (1,3):
            k=.706 if i==1 else .294
            g.box(*p(k,2.238,.074),.282,.666,.162,'#3a3937')
            g.box(*p(k,2.242,.172),.173,.531,.066,'#dcd7c1')
        A=p(0,3.087,-.246)+(h-a)*(.246/length)
        B=p(1,3.087,-.242)-(h-a)*(.246/length)
        T=np.array([cx,3.087+rise,cz])
        g.raw([A,B,T],[[0,1,2]],'skylight:#97a7aa' if i in (1,3) else 'skylight:#83989c')
        g.beam(A,B,.149,.10,'steel:#777e81')
        g.beam(A,T,.133,.138,'steel:#acb6b6')
        # Project a regular diagonal lattice into the actual sloped face.
        # Each half-rhombus at the base belongs to one of six cells.
        n=np.cross(T-A,B-A)
        n=n/np.linalg.norm(n)
        if n[1]<0:n=-n
        for j in range(1,6):
            t=j/6;u=A*(1-t)+B*t
            for flip,peak in enumerate((A*(1-t)+T*t,B*t+T*(1-t))):
                # Rotate the second family about its contact with the sill.
                v=peak
                lift=n*(.053 if flip else .04)
                g.beam(u+lift,v+lift,.066,.068,RIM)
                g.beam(u+n*.087,v+n*.087,.025,.023,'#d6d9cf')
            # Inner braces are visible through the frosted panels.
            if j in (2,4):g.beam(u-n*.146,T-n*.146,.081,.112,'#586163')
    g.box(cx,y+.014,cz,w-.48,.096,d-.48,'#545a57')
    g.box(cx,3.087+rise+.028,cz,.26,.119,.268,'#93999a')
    # Stand on the stone base, down to the original grade.
    g.box(cx,.147,cz,w+.64,.408,d+.58,'#b4a489')
    g.box(cx,.229,cz+5.09,w+.74,.636,.562,'#ada390')
    g.box(cx,.539,cz+5.105,w+.81,.072,.581,'#c2bba7')


def facade(g):
    g.begin('Shahe | south portal reveal, transoms and support plates')
    # The pale edge of the paired ground openings is recessed below a
    # nearly black header. Keep the two short vertical panels distinct.
    for sign in (-1,1):
        for j in range(6):
            for offset,w in ((5.63,1.52),(12.65,4.26),(19.68,1.52)):
                a=offset+j*16.8
                if a+w/2>=88.22-.25:continue
                cx=X+sign*(23.78+a)
                for edge in (-1,1):
                    g.box(cx+edge*(w*.5-.043),6.79,-144.18,.061,10.051,.268,'steel:#5d6669')
                g.box(cx,1.739,-144.165,w,.073,.381,'#a3a7a1')
                for k in ([0.] if w<3 else [-1.285,1.285]):
                    u=cx+k
                    span=1.519 if w<3 else 1.665
                    # The side lights shown ajar have a shallow bottom lip.
                    if (j+int(offset)+int(sign))%3!=0:
                        y=9.11 if j%2 else 8.186
                        v=u+.209*span*sign
                        for d in (-1,1):
                            g.beam((v+d*span*.206,y+.85,-144.231),
                                   (v+d*span*.206,y,-144.043),.043,.047,'#617078')
                        g.box(v,y,-144.034,span*.434,.044,.044,'#697b84')
                        g.quad((v-.2*span,y,-144.06),(v+.2*span,y,-144.06),
                               (v+.2*span,y+.833,-144.238),(v-.2*span,y+.833,-144.238),'skin:#20313d')
                    for d in (-1,1):
                        g.box(u+d*span*.48,12.813,-144.098,.034,1.909,.042,'#3a4446')
    # A narrow doubled ring around the three distinct sets of doors.
    for shift,w in [(-11.13,4.31),(0,9.51),(11.13,4.31)]:
        x=X+shift
        for j in (-1,1):
            g.box(x+j*w*.5,3.973,-161.786,.104,4.919,.083,'#65737a')
        g.box(x,6.445,-161.799,w+.107,.057,.074,'#7c827d')

def _jet(g):
    """One instant of the water column. The base is shared by all 200 outlets.
    The tube tapers into a broken core and a sparse field of detached drops.
    """
    rng=np.random.default_rng(602)
    # Colour encodes translucency for the outdoor water material. Solid
    # geometry keeps the column three-dimensional from overhead as well.
    faces=6
    theta=np.arange(faces)*2*pi/faces
    pt=None
    for j,(h,r,alpha) in enumerate(((0,.036,'aa'),(.28,.031,'c1'),(2.67,.041,'b2'),
                                  (5.2,.046,'a7'),(8.3,.065,'8d'),(10.4,.084,'7d'),
                                  (11.7,.126,'68'),(12.,.082,'53'))):
        t=h/12
        ring=np.array([(.135*t*t+r*cos(a),h,.063*t+r*sin(a)) for a in theta])
        if pt is not None:
            for i in range(faces):
                k=(i+1)%faces
                g.quad(pt[i],ring[i],ring[k],pt[k],'jet:#'+alpha+'eaf8')
        pt=ring
    # Thin outward filaments and highlights along the return trajectory.
    for i in range(19):
        a=rng.uniform(-pi,pi)
        def point(r,y):return (.135+r*cos(a)+.23*(1.-y/12),y,.063+r*sin(a))
        top=rng.uniform(8.92,12.28)
        r=rng.uniform(.025,.211);q=rng.uniform(.112,.471)
        for j in range(5):
            t=rng.uniform(.014,1.04)
            y=top*(1-t*t*.898)
            span=.049+t*.24
            w=.016+.013*(1.-t)
            mid=point(r+q*t,y)
            p=(mid[0]+w*sin(a),mid[1],mid[2]-w*cos(a))
            m=(mid[0]-w*sin(a),mid[1],mid[2]+w*cos(a))
            g.raw([point(r+q*t+.008,y-span),p,m,point(r+q*t-.007,y+span*.77)],[[0,1,2],[3,2,1]],
                  'jet:#a4e8ef' if j%3 else 'jet:#6ee0ed')
    # Ripple and splash edges. The ring height stays clear of the wet plane.
    for j,radius in enumerate((.134,.386,.589,.839)):
        phase=rng.uniform(-pi,pi)
        steps=16 if j<2 else 22
        near=[];far=[]
        for q in np.arange(steps)*2*pi/steps:
            R=radius*(1+.117*sin(q*4+phase)+rng.uniform(-.065,.065))
            y=(.032 if j==0 else .018)+.021*rng.random()
            near.append((R*.69*cos(q),y+.03*(j==0),R*.69*sin(q)))
            far.append((R*cos(q),y,R*sin(q)))
        for i in range(steps):
            if j>=2 and rng.random()<.236:continue
            k=(i+1)%steps
            g.quad(near[i],near[k],far[k],far[i],['jet:#d8eff2','jet:#a1e5ee','jet:#6acbdf','jet:#40c8d9'][j])


def _spring(g):
    # The terrace outlets are broader and much shorter than the southern jets.
    item=np.arange(9)*2*pi/9;last=None
    for k,(y,r) in enumerate(((0.,.051),(.281,.068),(.59,.126),(.657,.089))):
        points=[(r*cos(t),y+.017*sin(4*t+.62*k),r*sin(t)) for t in item]
        if last:
            for i in range(9):
                j=(i+1)%9
                g.quad(last[i],points[i],points[j],last[j],'jet:#d6e8fa')
        last=points
    for i in range(11):
        t=2*pi*i/11
        for j in (1,2,3,4):
            r=.105+.051*j
            g.orb(r*cos(t),.618-.036*j*j+.024*cos(t*4+j),r*sin(t),.019,.052,.02,'jet:#bee9ea',4,2)


def show(s):
    name=s.kit('Sky Mirror | spray study',_jet)
    north=s.kit('Sky Mirror | spring study',_spring)
    g=s.static
    g.begin('Sky Mirror | six lips per cascade level')
    for sign in (-1,1):
        x0=X+sign*11.93
        for j in range(3):
            z=-91.64-9.70+j*3.779
            h=1.204-j*.244
            for i,x in enumerate(np.linspace(x0-3.262,x0+3.262,6)):
                g.post(x,z,h+.018,h+.127,.091,'steel:#79807b',10)
                g.post(x,z,h+.115,h+.158,.071,'#9e9e92',10)
                g.disk(x,z,.049,h+.162,'#4c554f',10)
                s.place(north,x,h+.161,z,(i+j)*1.428,.957+.207*cos(i*5.76+j*1.12))
            # Separate slender spillway lips in the stepped basins.
            g.box(x0,h+.062,z+1.887,8.264,.036,.043,'#bdbbb1')
    heights=[]
    for j,z in enumerate(np.linspace(-9.36,11.64,20)):
        group=[]
        for i,x in enumerate(np.linspace(X-4.12,X+4.12,10)):
            m=1.-abs(i-4.5)/5
            w=1.-abs(j-9.5)/10
            profile=.22+.19*m+.22*w+.33*(.5+.5*cos((i-4.5)*1.36+(j-9.5)*.74))
            h=profile*(.931+.114*sin(i*.979+j*2.752))
            s.place(name,x,POOL+.009,z,i*7.23+j*3.732,h)
            group.append(round(h*12,3))
        heights.append(group)
    # The centre seal and lower pipe bank remain visible when the display is off.
    return heights


def catalog(byid,add,ref,pose):
    b=byid['SH-AXIS']
    for r in b['near']:
        if len(r)<4:continue
        code=r[3].get('code','')
        if code.startswith('refine-obs-waterfront-'):
            r[3]['dry']=False
            if code.endswith(('-south','-cascade')):r[3]['spray']=True
    b['aliases']=list(dict.fromkeys([*b['aliases'],'南池音乐喷泉','玻璃金字塔','天空之镜喷泉','跌水池']))
    b['facade']='中央圆徽分隔南北两池，北广场两侧是覆着菱格玻璃的机房。南池喷泉由 200 个喷头组成，切到池底可以看到它们的位置。'
    b['limits']='喷泉近景定格一次喷水形态。南池喷头总数来自校方，分排、喷高、北端涌泉数和机房尺寸按实景估计。'
    a=byid['JK201-E']
    a['facade']+='南门上方两排玻璃映出广场对面，石材回墙后仍保留玻璃门扇。'
    a['limits']+='反射色随视角变化，窗扇的开启状态按照片近似。'


def build(s):
    if s.key!='shahe':return []
    counts=retire(s)
    for cx,side in zip(PYRAMIDS,('west','east')):
        lantern(s.static,cx,Z,side)
    facade(s.static)
    heights=show(s)
    s.notes.append(dict(section='Shahe | two light wells, south glass, fountain',evidence=FILE,
                        replacements=counts,southNozzles=200,northSpouts=36,
                        jetHeights=heights,lightWellBase=[7.64,9.74]))
    rows=[
     ('SH-AXIS','south','南池喷泉与国实楼',[-5,5.39,-8.75],[-5,2.76,32.5],41,1.47,'detail',
      '南池 200 个喷头分排布置。这里定格一组高低不同的水柱，切回「池边倒影」可以看平静水面。'),
     ('SH-AXIS','cascade','北广场两侧的涌泉跌水',[5.71,1.727,-97.75],[14.86,6.22,-86.12],40,1.38,'detail',
      '几级窄水台分列在石阶两侧。两端的小金字塔是机房的玻璃顶，夜景照片能看清涌泉的分组。'),
     ('SH-AXIS','lantern','菱形玻璃采光顶',[20.68,3.014,-97.01],[12.87,3.24,-82.84],34,1.37,'front',
      '石材墙脚上是四坡玻璃顶。沿斜边排布的两组金属杆相交，在底边形成半格，下面是窄灯与石板分缝。'),
     ('JK201-E','portal','南门上方的玻璃幕墙',[-5,7.11,-157.57],[-2.21,4.91,-125.53],36,1.52,'front',
      '两道向内收拢的石墙分别标着 A、B。两排反光玻璃后退到门扇上方，入口两边各有较窄的门组。'),
     ('JK201-E','bays','A 座南侧的高窗',[42.85,8.12,-144.09],[26.59,5.37,-126.42],49,1.3,'front',
      '连续的浅色石墙中，成对的窄窗和宽窗交替出现。下方有一条深色勒脚，短小的开启扇藏在竖框之间。')]
    return [dict(id=id,title=title,code='refine-obs-waterfront-'+code,target=t,eye=e,
                 fov=f,aspect=a,description=note,url=SRC[k]['url'],sourceTitle=SRC[k]['title'],
                 spray=(code in ('south','cascade')))
            for id,code,title,t,e,f,a,k,note in rows]
