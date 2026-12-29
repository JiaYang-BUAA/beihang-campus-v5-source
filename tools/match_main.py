"""Outside surfaces of the New Main Building. All fitting is in the V5 local x,z frame."""
from sitekit import ROOT, read, rect, np, pi, cos, sin
from shapely.ops import unary_union

FILE='evidence/roof-xueyuan.json'
INFO=read(ROOT/FILE)
P=4.05
# The north bars carry two open courts each. D already has its genuine north notch.
TOWERS=[
 ('G',278.15,50.4,81.,(296.2,335.72),66.81),
 ('A',415.85,50.4,81.,(440.42,479.70),66.81),
 ('F',278.15,123.3,40.5,(296.2,),139.50),
 ('B',456.35,123.3,40.5,(479.70,),139.50),
 ('E',278.15,196.2,40.5,(296.2,),212.40),
 ('C',456.35,196.2,40.5,(479.70,),212.40)]
# The six lower flights of roof sit behind the tall horizontal frame.
LINKS=[
 ('GF',278.15,82.8,40.5,40.5,293.53,103.05),
 ('FE',278.15,155.7,40.5,40.5,293.53,175.95),
 ('AB',456.35,82.8,40.5,40.5,481.47,103.05),
 ('BC',456.35,155.7,40.5,40.5,481.47,175.95),
 ('ED',318.65,196.2,48.6,32.4,335.55,215.3),
 ('DC',407.75,196.2,48.6,32.4,424.65,215.3)]
ZINC='#a5acae'
ALU='#c9ccca'
STONE='stone:#c8b9ae'
PALE='stone:#cfc8bc'
SLATE='#434e54'


def cut_roof(s):
    """Cut the cap, core lid and underside at the exact survey elevations.
    Editing only roof-facing triangles preserves every elevation and each existing doorway.
    """
    from collections import Counter
    counts=Counter()
    def choose(mat,tri,lo,hi,mid):
        remove=np.zeros(len(lo),bool)
        if not np.any((lo[:,1]>=25.85)&(lo[:,0]>277)&(hi[:,0]<498)&(lo[:,2]>49)&(hi[:,2]<229)):
            return remove
        def box(x,z,X,Z,y,Y):
            return ((lo[:,0]>x-.002)&(hi[:,0]<X+.002)&(lo[:,2]>z-.002)&(hi[:,2]<Z+.002)
                    &(lo[:,1]>y-.002)&(hi[:,1]<Y+.002))
        for key,x,z,w,_,_ in TOWERS:
            # Full width caps and their thin edge (12) plus the two core triangles.
            flat=box(x+.34,z+.34,x+w-.34,z+32.4-.34,47.51,47.67)&((hi[:,0]-lo[:,0]>w-.78)|(hi[:,2]-lo[:,2]>31.63))
            inner=box(x+2,z+2,x+w-2,z+30.4,47.63,51.4)
            counts[key+'-top']+=int(flat.sum())
            counts[key+'-screens']+=int(inner.sum())
            remove|=flat|inner
        for key,x,z,w,d,c,q in LINKS:
            roof=box(x+.33,z+.33,x+w-.33,z+d-.33,25.93,25.93)&(hi[:,0]-lo[:,0]>w-.72)&(hi[:,2]-lo[:,2]>d-.72)
            # Retain the plant-room parapet and the openings in the stand-off frame.
            if w>d:units=box(x+14,z+14,x+w-14,z+d-8,25.89,26.91)
            else:units=box(x+11,z+10,x+w-11,z+d-10,25.89,26.91)
            counts[key+'-top']+=int(roof.sum())
            counts[key+'-panels']+=int(units.sum())
            remove|=roof|units
        # Two dark strips on the roof of the bridge appear in both overhead images.
        # Rebuild as recessed filters with a shallow curb, not a hole through the truss.
        units=box(361.05,59.8,413.96,75.2,47.69,49.42)
        counts['bridge']+=int(units.sum())
        return remove|units
    s.edit({59},choose,'New Main | six tower caps and six podium roofs')
    for k,*_ in TOWERS:assert counts[k+'-top']==14 and counts[k+'-screens']==(2096 if k in ('A','G') else 952),counts
    for k,*_ in LINKS:assert counts[k+'-top']==2 and counts[k+'-panels']==180,counts
    assert counts['bridge']==272,counts
    return dict(counts)


def rim(g,x,z,w,d,y,h,t,c):
    for sign in (-1,1):
        g.box(x,y+h/2,z+sign*(d+t)/2,w+2*t,h,t,c)
        g.box(x+sign*(w+t)/2,y+h/2,z,t,h,d,c)


def well(g,width,depth,floors,stair):
    """Exterior-facing light well. Darkening in the recess is baked, not fog."""
    w,d=width/2,depth/2
    g.flat(0,0,width,depth,-floors*P,'stone:#283038')
    # Keep the lower reaches subdued. Floor lines and side-light rhythm follow
    # the upward school photo. Wall depths are approximations to the visible void.
    for side in range(4):
        u,v=(w,d) if side%2==0 else (d,w)
        def point(a,y,b):
            return [(a,y,-v+b),(v-b,y,a),(-a,y,v-b),(-v+b,y,-a)][side]
        def panel(a,b,y,Y,th,c):
            g.quad(point(a,y,th),point(b,y,th),point(b,Y,th),point(a,Y,th),c)
        for j in range(floors):
            y=-P*(j+1);cy=y+2.02
            tint=min(j,5)
            face=['#b9ada3','#ac9e93','#8f857e','#756e6c','#5b5a5a','#474749'][tint]
            panel(-u,u,y,y+P,0,'stone:'+face)
            panel(-u,u,y+P-.033,y+P-.008,.012,'#585652')
            if stair and side==3:continue
            for x in np.linspace(-.71*u,.71*u,4):
                if stair and not j and side in (0,2):
                    # Low ribbon immediately below the two side parapets.
                    panel(x-.945,x+.945,cy-.075,cy+.775,.032,'#252b31')
                    panel(x-.868,x+.868,cy+.004,cy+.683,.046,'skin:#516d77')
                    panel(x+.309,x+.373,cy+.002,cy+.693,.067,'#8a9191')
                    g.beam(point(x-.954,cy-.072,.092),point(x+.954,cy-.072,.092),.182,.066,'#a29a8d')
                    continue
                panel(x-.945,x+.945,cy-1.242,cy+1.272,.032,'#252b31')
                panel(x-.869,x+.869,cy-1.139,cy+1.153,.046,
                      'skin:'+['#497087','#425e71','#384957','#35414a','#29353e','#253239'][tint])
                panel(x+.309,x+.373,cy-1.182,cy+1.176,.067,'#777e80')
                panel(x-.908,x+.908,cy+.591,cy+.649,.074,'#777e80')
                if j<4:
                    g.beam(point(x-.954,cy-1.2,.092),point(x+.954,cy-1.2,.092),.182,.066,'#a29a8d')
    # The slender external steel zigzag and its half-landings are visible from above.
    # No connection to indoor rooms or navigable route is inferred here.
    if stair:steel(g,w,floors)
    rim(g,0,0,width,depth,-.02,.39,.266,'stone:#c3bcb3')
    rim(g,0,0,width-.062,depth-.062,.37,.088,.336,'#e2dfd4')


def steel(g,w,floors):
    for sign in (-1,1):
        for a in (.25,2.65):
            g.box(-w+a,-floors*P*.5,sign*3.33,.173,floors*P,.168,'#3c4144')
    g.box(-w+1.45,-.039,-3.38,2.58,.136,1.49,'#555d60')
    g.box(-w+1.45,.77,-4.054,2.58,.077,.075,'#545d61')
    for sign in (0,1):
        g.box(-w+.224+sign*2.435,.39,-4.054,.065,.78,.065,'#485455')
    for j in range(floors*2):
        y=-P*(j+1)*.5
        z=3.32*(1 if j%2 else -1)
        g.box(-w+1.45,y+.06,-z,2.58,.12,1.32,'#484f54')
        g.box(-w+1.45,y+1.03,-z*1.19,2.53,.061,.051,'#4e5358')
        for i in range(10):
            g.box(-w+.284+i*.262,y+.556,-z*1.19,.033,.92,.031,'#505559')
        # Consecutive runs occupy opposite halves of the full-width landing.
        u=1.45+(.631 if j%2 else -.631)
        for a in (u-.556,u+.556):
            g.beam((-w+a,y+.045,-.81*z),(-w+a,y+P/2+.045,.81*z),.116,.168,SLATE)
            g.beam((-w+a,y+1.052,-.81*z),(-w+a,y+P/2+1.052,.81*z),.041,.056,'#71767a')
            for q in (.05,.52,.98):
                g.box(-w+a,y+.56+q*P/2,1.62*z*(q-.5),.045,.97,.044,'#4b5356')
        for i in range(12):
            g.box(-w+u,y+.078+(i+1)*P/26,1.62*z*((i+.5)/12-.5),1.173,.084,.454,'#59626a')



def plant(g):
    # Low envelope and shallow vent banks, mirrored towards the shorter service strip.
    g.box(0,.18,0,6.9,.36,13.8,'#a6a099')
    g.box(0,1.148,-2.14,5.41,1.57,8.8,'#b9b7ac')
    g.box(0,1.978,-2.14,5.59,.12,8.96,'#d0cdc4')
    for s in (-1,1):
        for i in range(7):
            g.box(s*2.743,.523+.188*i,-2.14,.092,.09,8.79,'#6c777b')
        g.box(2.58*s,.55,4.27,.19,.35,4.98,'#878e91')
    g.box(-.36,.668,4.51,3.82,.68,3.64,'#bdbcb5')
    g.disk(-.36,4.51,1.546,1.037,'#5d6669',24)
    g.arc(-.36,4.51,1.488,1.053,.084,'#9ba5a5',n=24)
    for a in range(8):
        t=a*pi/4
        g.beam((-.36,1.077,4.51),(-.36+cos(t)*1.44,1.077,4.51+sin(t)*1.44),.05,.038,ALU)


def screen(g,x,z,w,d,h):
    # Open, four-sided vertical fins; the horizontal coping is a continuous rail.
    for s in (-1,1):
        for X,Z,L,swap in [(x,z+s*d/2,w,False),(x+s*w/2,z,d,True)]:
            def block(u,y,a,b,t,c):
                if swap:g.box(X,y,Z+u,t,b,a,c)
                else:g.box(X+u,y,Z,a,b,t,c)
            for y in (.27,h*.5,h-.12):
                block(0,47.66+y,L,.114,.153,'#6d7677')
            for i,u in enumerate(np.linspace(-L/2+.11,L/2-.11,round(L/.404))):
                block(u,47.66+h/2,.074 if i%5 else .135,h,.21,'#949b9c'if i%5 else '#aeb1af')
            block(0,47.66+h+.012,L+.08,.108,.355,'#c4c5bc')


def grid(g,x,z,w,d,y,holes,q=2.025):
    # Cut all roof joint strips around the openings instead of covering them.
    for axis in (0,1):
        U,V=(x,z) if axis==0 else (z,x)
        W,D=(w,d) if not axis else (d,w)
        for u in np.arange(U+q,U+W-.2,q):
            runs=[(V,V+D)]
            for hole in holes:
                a,b,A,B=hole.bounds
                if axis:a,b,A,B=b,a,B,A
                if a-.04<u<A+.04:
                    runs=[s for lo,hi in runs for s in [(lo,min(b-.04,hi)),(max(B+.04,lo),hi)] if s[1]-s[0]>.1]
            for lo,hi in runs:
                if axis:g.flat((lo+hi)/2,u,hi-lo,.019,y+.010,'#929490')
                else:g.flat(u,(lo+hi)/2,.019,hi-lo,y+.005,'#949591')

def planters(g):
    # Four separate narrow plots by the inner edge of each podium.
    for sign in (-1,1):
        for i in range(4):
            x=sign*1.092;z=(i-1.5)*4.18
            g.box(x,.151,z,2.138,.302,4.111,'stone:#b0aaa0')
            g.flat(x,z,1.98,3.916,.314,'#64654c')
            for j in range(5):
                for k in (-1,1):
                    dx=.427*k+.133*sin(j*i+sign*k)
                    h=.255+.085*cos(2.5*j+i)
                    g.orb(x+dx,.306+h*.58,z+.764*(j-2),.57,h,.492,
                          ('#60734e','#77814a','#6a7948','#88905a')[(i*9+j+k)%4],6,3)


def hatch(g,x,z):
    w,d=6.55,14.64
    rim(g,x,z,w,d,47.68,.73,.47,PALE)
    rim(g,x,z,w-.09,d-.09,48.41,.107,.564,'#d3d1c5')
    g.flat(x,z,w,d,47.73,'#3b4b4a')
    for j in range(16):
        g.box(x,47.84,z+(j-7.5)*.897,6.51,.119,.137,'#505e5b')


def bridge(g):
    g.begin('New Main | H bridge, eight roof strips')
    for x in (363.97,411.03):hatch(g,x,66.56)
    for i in range(8):
        x=387.5+(i-3.5)*4.05
        g.box(x,47.81,66.56,2.83,.25,13.56,'#acafa9')
        g.box(x,47.993,66.56,2.69,.121,13.37,'#bdc3c1')
        for d in (-1,1):
            g.box(x+d*1.294,48.069,66.56,.068,.092,13.32,'#d0cec5')
        for j in range(1,7):
            g.box(x,48.058,66.56+(j-3.5)*1.89,2.538,.039,.039,'#8f9898')


def make_roofs(s):
    g=s.static
    tall=s.kit('New Main | high light court',lambda k:well(k,14.05,14.84,9,True))
    short=s.kit('New Main | podium light court',lambda k:well(k,15.15,15.25,5,False))
    fan=s.kit('New Main | screened service bank',plant)
    garden=s.kit('New Main | paired planting strips',planters)
    centers=[]
    for key,x,z,w,cols,cz in TOWERS:
        g.begin('New Main | '+key+' open roof')
        base=rect(x+.347,z+.347,x+w-.347,z+32.4-.347)
        holes=[]
        for i,cx in enumerate(cols):
            cut=rect(cx-7.025,cz-7.42,cx+7.025,cz+7.42)
            assert base.contains(cut.buffer(.43))
            holes.append(cut)
            sign=1 if cx<x+w/2 else -1
            s.place(tall,cx,47.66,cz,pi if sign>0 else 0)
            s.place(fan,cx+sign*11.23,47.66,cz,pi if sign>0 else 0)
            centers.append([key+str(i+1),cx,47.66,cz])
            # The screen is at one side, not over the centre of the shaft.
            if len(cols)==1:
                screen(g,cx+sign*3.57,cz,23.56,17.21,3.38)
            else:
                screen(g,cx+sign*3.78,cz,24.08,17.13,3.38)
        roof=base.difference(unary_union(holes))
        assert abs(roof.area+sum(h.area for h in holes)-base.area)<1e-5
        g.poly(roof,47.66,'stone:#b8b6ac')
        grid(g,x+.49,z+.49,w-.98,31.42,47.66,holes)
    for key,x,z,w,d,cx,cz in LINKS:
        g.begin('New Main | '+key+' lower court')
        base=rect(x+.34,z+.34,x+w-.34,z+d-.34)
        cut=rect(cx-15.15/2,cz-15.25/2,cx+15.15/2,cz+15.25/2)
        assert base.contains(cut.buffer(.44))
        g.poly(base.difference(cut),25.93,'stone:#b9bcb5')
        grid(g,x+.47,z+.48,w-.94,d-.96,25.93,[cut])
        s.place(short,cx,25.93,cz)
        centers.append([key,cx,25.93,cz])
        if d==w:
            sign=(1 if cx<x+w/2 else -1)
            assert abs(cx-(x+w/2))>4
            s.place(garden,cx+10.65*sign,25.93,cz)
        else:
            for sign in (-1,1):s.place(garden,cx+10.71*sign,25.93,cz)
    bridge(g)
    return centers


def catalog(byid,add,ref,pose):
    b=byid['JK112']
    b['top']=51.142
    b['roof']+='北侧 A、G 座各露出两口方井，B、C、E、F 座各有一口，东西与南侧裙房另有六口。H 座屋面中央有八条浅色长带。'
    b['limits']+='屋面开口按两期俯视影像配准，井深、侧窗、外钢梯的重复位置和设备轮廓为照片推估。'
    b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),'新主楼天井','新主楼屋面','新主楼采光井']))


def build(s):
    if s.key!='xueyuan':return []
    retired=cut_roof(s)
    apertures=make_roofs(s)
    s.notes.append(dict(section='New Main | open roof survey',evidence=FILE,removed=retired,
                        courts=apertures,bridgeBands=8))
    rows=[
     ('roofs','七座塔楼与连楼屋面',[387.5,38,139.5],[409,337,233],43,1.35,'aerial',
      'A、G 各有两口方井。四座较短的塔楼各有一口，另有六口分布在较低的裙房屋面。D 座北侧另有退台。'),
     ('north','A 座双井与 H 座连桥',[430.67,46.8,67.4],[467.3,119.4,145.6],49,1.45,'plan',
      'H 座连桥的两条深色带之间排着八条浅色长带。旁边是 A 座的两口采光井，设备和格栅退到井沿一侧。'),
     ('court','B 座采光井旁的格栅',[479.7,43.9,139.5],[487.9,72.6,150.44],45,1.12,'photo',
      '可以沿井壁看到成排侧窗和折返的深色钢梯。钢梯的形态参照校方仰拍，具体朝向与井深为估计。'),
     ('link','裙房井口与窄种植带',[480.5,25.2,103.05],[495.8,55.8,110.05],47,1.22,'photo',
      '在 A、B 两座之间，街面顶梁跨过较低的裙房，采光井旁有成组的长条分格。')]
    return [dict(id='JK112',title=title,code='refine-obs-mainroof-'+code,target=t,eye=e,
                 fov=f,aspect=a,description=desc,url=INFO['sources'][key]['url'],
                 sourceTitle=INFO['sources'][key]['title']) for code,title,t,e,f,a,key,desc in rows]
