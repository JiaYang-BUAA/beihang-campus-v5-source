"""Southern entrance to the Hangzhou campus. Public, above-ground details."""
from math import pi, sin, cos
import numpy as np
from sitekit import ROOT, read
from second_hz import _Face

FILE='evidence/walk-hz.json'
SRC=read(ROOT/FILE)['sources']['gallery']
METAL='steel:#9ea9a8'


def _retire(s):
    # Remove exactly the old cabin envelopes, leaving the freestanding
    # gates, original stone portals, inscription and the high masts intact.
    def select(m,t,lo,hi,mid):
        x,y,z=lo.T
        X,Y,Z=hi.T
        a,b=np.minimum(abs(x),abs(X)),np.maximum(abs(x),abs(X))
        if m==71:
            return (a>20.349)&(b<20.353)&(z>418.44)&(Z<426.9)
        if m==72:
            return ((a>24.55)&(b<24.63)&(z>428.43)&(Z<482.81)&
                    (y>1.22)&(Y<1.77))
        body=((a>20.09)&(b<24.39)&(z>418.)&(Z<427.36)&(y>.68)&(Y<3.586))
        # The two free-standing uprights on each side extend into that
        # bounding box. Their innermost faces belong to the uprights.
        body&=~((abs(X-x)<.0001)&(Z-z<.51)&(Y-y<1.43))
        deck=(b<24.37)&(z>415.59)&(Z<483.26)&(abs(Y-y)<.0001)
        bands=np.zeros(len(y),bool)
        for level in (.766,.781,.79,.775,.772):
            bands|=abs(y-level)<.0001
        bands|=(abs(y-.780)<.0001)&(z>451)&(X-x>16)
        return body|(deck&bands)
    start=len(s.strip)
    s.edit({70,71,72},select,'Hangzhou | south gate lodges, bridge joints and rail infill')
    cuts={str(r['mat']):r['removed'] for r in s.strip[start:]}
    if cuts!={'70':424,'71':32,'72':72}:
        raise ValueError(('Check the original south entrance',cuts))
    return cuts


def _lodge(g,side):
    # Outward from each inside face points towards the axis of the bridge.
    # Recess the glass relative to the grey siding and retain the three
    # successive metal bands above it. Surfaces beyond the windows are shut.
    x,z=20.41*side,418.204
    f=_Face(g,x,z,-2*side)
    width=8.932
    f.box(width/2,2.033,-1.955,width,2.596,3.619,'#606d71')
    f.box(width/2,.863,-.035,width+.002,.209,.261,'#455359')
    # Overlaid roof courses and a shallow drip. All mitres are covered
    # by the continuous, dark folded sheet at each height.
    for j in range(3):
        f.box(4.46,3.185+j*.156,-1.852,9.19+.044*j,.083,3.977+.049*j,
              ('#526068','#48585e','#687475')[j])
        f.box(4.47,3.262+j*.156,-1.861,9.133+.027*j,.08,3.88+.034*j,'#36494e')
    f.box(4.473,3.611,-1.866,9.228,.046,4.081,'#97a2a1')
    for k in range(7):
        f.box(.553+k*1.316,3.64,-1.871,.042,.035,3.916,'#788481')
    for n in (-3.843,.095):
        f.box(4.458,3.653,n,9.187,.084,.073,'#7a8585')
    for u in (-.081,9.014):
        f.box(u,3.65,-1.861,.092,.082,3.924,'#7d8886')
    # Wall parts are split around each actual opening. All glass is on a
    # separate recessed plane and no wall stripe continues across it.
    def wall(l,r,b,t):
        if r-l<.006 or t-b<.006:
            return
        f.box((l+r)/2,(b+t)/2,-.087,r-l-.004,t-b,.281,'#657478')
        for row in range(24):
            y=.998+.095*row
            if b+.012<y<t-.012:
                f.pane((l+r)/2,y,.065,r-l-.004,.013,'#454e51')
    openings=[(1.176,2.386,1.589,2.875,2),(2.47,3.395,.793,2.895,1),
              (3.436,7.604,1.586,2.887,5)]
    edge=0.
    for i,(l,r,b,t,n) in enumerate(openings):
        wall(edge,l,.965,3.182)
        wall(l,r,.965,b)
        wall(l,r,t,3.182)
        edge=r
        w=(r-l)/n
        for j in range(n):
            u=l+(j+.5)*w
            f.pane(u,(b+t)/2,-.062,w-.008,t-b,'#354d59' if i else '#819694')
            if i==1:
                f.box(u,1.149,-.014,w-.037,.519,.101,'#647177')
                f.box(u+.33,1.812,.047,.031,.519,.049,METAL)
                for y in (1.604,2.018):
                    f.box(u+.33,y,-.006,.029,.033,.124,'#627174')
        for u in np.linspace(l+.019,r-.019,n+1):
            f.box(u,(b+t)/2,-.016,.068,t-b+.021,.165,'#34454b')
            f.box(u,(b+t)/2,.066,.026,t-b,.021,'#8e9c9e')
        for y in (b,t):
            f.box((l+r)/2,y,-.018,r-l+.031,.058,.154,'#42565e')
        if i!=1:
            f.box((l+r)/2,b-.026,.068,r-l+.091,.049,.277,'#879492')
    wall(edge,width,.965,3.182)
    for p in (.036,width-.036):
        f.box(p,2.079,.063,.081,2.235,.112,'#47565a')
    # The projecting cap stops short of the small pair of windows.
    f.box(5.048,2.972,.241,5.67,.056,.887,'#8b979b')
    f.box(5.048,2.968,.674,5.706,.083,.056,'#65757b')
    for u in (2.431,3.405,5.082,6.741,7.595):
        f.box(u,2.913,.275,.042,.07,.784,'#53656a')
    # Between the door and the overhang is a short, narrow upper light.
    f.box(5.012,3.067,.074,5.148,.119,.042,'#334f58')
    for u in np.linspace(2.471,7.543,7):
        f.box(u,3.068,.101,.031,.127,.025,'#7f8e92')
    # Close the two returns next to the old stone piers.
    for u in (0.,width):
        f.box(u,2.047,-1.831,.028,2.54,3.694,'#536367')


def _stone(g):
    # The original grid has four columns and ten courses on each outer
    # face. Keep its joints. Fine pins occur near the middle seams only.
    for side in (-1,1):
        for centre in (12.14,22.29):
            for z,sgn in ((428.76,1),(416.58,-1)):
                x=centre*side
                g.box(x,.819,z+.042*sgn,4.537,.11,.139,'#c9c6bb')
                g.box(x,.889,z+.06*sgn,4.556,.039,.174,'#e2dfd3')
                for dx in (-.17,.17):
                    for y in (3.39,4.283,5.205,5.457,6.363,7.258):
                        g.pipe((x+dx,y,z+.004*sgn),(x+dx,y,z+.023*sgn),
                               .026,'#b1b2ad',7)
                g.box(x,9.929,z-.026*sgn,4.548,.051,.143,'#b6bab5')
                for u in range(5):
                    i=x+(u-2)*1.135
                    g.box(i,.837,z+.122*sgn,.018,.102,.023,'#afb5b3')


def _rails(g):
    # Alternating gold strips between the light horizontal members.
    # Reuse the post shafts, coping blocks and plinth.
    grid=[429+2.48*i for i in range(22)]+[482.684]
    for d in (-1,1):
        x=24.59*d
        for z in (grid[-1],):
            g.box(x,1.457,z,.283,.922,.283,'#e1e1db')
            g.box(x,1.921,z,.332,.102,.319,'#e5e6dd')
        g.box(x,1.836,455.663,.122,.076,54.268,'#dce3df')
        g.box(x,1.822,455.656,.144,.028,54.275,'#b8c4c3')
        g.box(x,1.118,455.647,.076,.04,54.28,'#b6c1c0')
        for j in range(7):
            g.box(x,1.169+j*.104,455.671,.054,.022,54.267,'#d1d6d0')
        for j,(a,b) in enumerate(zip(grid,grid[1:])):
            lo,hi=a+.125,b-.125
            # Continuous rails pin two staggered bands to each post.
            for k in range(6):
                y=1.221+k*.104
                edge=(.28,.384,.568,.379,.197,.17)[k]
                if j%2==1:
                    edge=1-edge
                gap=(.431,.48,.477,.459,.412,.333)[k]
                left=max(0.,edge-.5*gap)
                right=min(1.,edge+.5*gap)
                for u,v in ((0.,left),(right,1.)):
                    if v-u<.018:continue
                    g.box(x,y,lo+(u+v)*.5*(hi-lo),.039,.099,
                          (v-u)*(hi-lo),'#d9a248' if k%2 else '#e0aa51')
        for z in np.arange(430.12,481.6,4.95):
            g.box(x-.37*d,.786,z,.319,.031,.147,'#46555a')
            for i in range(5):
                g.flat(x-.369*d,z-.059+.029*i,.301,.009,.809,'#97a1a0')
    return len(grid)-1


def _pave(g):
    # Retain the original bearing slab, inscription and central lawn.
    # Joints expose the slightly darker bed. Chips are kept out of the
    # transverse expansion strip so there are no superposed finish planes.
    rng=np.random.default_rng(12317)
    shades=(('#b4b8b9','#b0b4b6','#a9afb3','#b6baba'),
            ('#cecfcf','#c8c9ca','#c4c6c7','#ced1cf'),
            ('#e3e4e0','#e1e0dc','#dfded9','#dedfdb'),
            ('#979fa3','#8e979c','#929b9f','#9da4a6'))
    n=0
    def pave(a,b,z,Z,widths,h=.778):
        nonlocal n
        g.tile((a,z,b,Z),.759,'#929a9b')
        zs=np.linspace(z,Z,round((Z-z)/.924)+1)
        for x,X,kind in widths:
            xs=np.linspace(x,X,round((X-x)/.899)+1)
            for u,v in zip(xs,xs[1:]):
                for w,W in zip(zs,zs[1:]):
                    tone=shades[kind][int(rng.integers(4))]
                    g.tile((u+.009,w+.009,v-.009,W-.009),h,tone)
                    n+=1
    xs=[8.26,9.948,11.102,13.613,14.505,19.975,22.02,24.365]
    for d in (-1,1):
        widths=[(*sorted((a*d,b*d)),k)for a,b,k in zip(xs,xs[1:],(2,0,2,3,0,2,0))]
        # Last few millimetres run beneath the edge of the raised stone.
        for z,Z in ((415.589,431.432),(431.95,483.125)):
            pave(*sorted((8.26*d,24.365*d)),z,Z,widths)
        g.flat(d*16.312,431.691,16.105,.523,.781,'#d6d9d7')
        for off in (-.171,.154):
            g.flat(d*16.312,431.691+off,16.107,.033,.788,'#5e676a')
        # Two small inset stones near the junction, one visibly darker.
        for i,(x,z) in enumerate(((18.38,429.717),(18.257,430.19))):
            g.flat(x*d,z,.211,.372,.785,('#717e81','#727a7d')[i])
    widths=[]
    for j in range(9):
        u=-8.26+j*16.52/9
        widths.append((u,u+16.52/9,2 if j%2==0 else 1))
    pave(-8.26,8.26,415.593,428.735,widths)
    pave(-8.26,8.26,451.045,483.22,widths)
    return n


def _banks(s):
    # The two later street lamps landed in the bridge itself. Return these
    # to the inside path, leaving the tall ring-light pair in the photograph.
    lights=s.places['Street standard']
    moved=[]
    for i,(x,y,z,a,k) in enumerate(lights):
        if abs(z-437.188)>.02 or abs(x)>22:
            continue
        d=np.sign(x)
        u=31.025*d
        lights[i]=(u,.521,415.387,pi/2,.711)
        moved.append([round(x,3),round(z,3),u,415.387])
    if len(moved)!=2:
        raise ValueError(('Check south bridge lights',moved))
    g=s.static
    g.begin('hz-south-gate-banks')
    # Slope the planted edge down to the retained grass surface and to the
    # road. The inner pads under the surviving masts are on the level part.
    rng=np.random.default_rng(7117)
    for d in (-1,1):
        for a,b,h,H in ((24.78,29.1,.504,.504),(29.1,32.71,.504,-.06)):
            for z,Z,v,V in ((420.124,435.,1.,1.),(435.,438.41,1.,0.)):
                g.quad((a*d,(h+.06)*v-.06,z),(b*d,(H+.06)*v-.06,z),
                       (b*d,(H+.06)*V-.06,Z),(a*d,(h+.06)*V-.06,Z),'lawn:#83a049')
        g.quad((24.79*d,-.06,420.16),(24.79*d,.505,420.16),
               (29.1*d,.505,420.16),(32.71*d,-.06,420.16),'#858f58')
        g.box(26.77*d,.556,431.63,.895,.297,.92,'#c3c4ba')
        g.box(26.77*d,.689,431.63,.817,.111,.834,'#d3d0c2')
        # Small planting beds have a curved border. Each low bush sits on
        # the graded surface and leaves space around the mast footing.
        for j in range(2):
            n=11 if j==0 else 9
            for i in range(n):
                z=421.041+i*1.221
                x=(25.657+.39*sin(i*.711)) if j==0 else (28.08+.371*cos(i*.774))
                if (x-26.77)**2+(z-431.63)**2<1.08:
                    continue
                y=.638+.089*rng.random()
                col=('#738d30','#739643','#85a045','#608438')[(2*i+j)%4]
                g.orb(d*x,y,z,.628,.334,.851,col,7,4)
                for k in range(4):
                    p=x+.316*sin(1.46*k+.51*j)
                    q=z+.413*cos(1.52*k)
                    g.orb(d*p,y+.152,q,.32,.163+rng.random()*.091,.396,
                          ('#8fa839','#688833','#95ab4c','#a3b44a')[(k+i)%4],6,3)
        for i in range(9):
            x=27.23+.289*sin(i*.854)
            g.orb(x*d,.658,421.16+i*.943,.586,.301,.577,
                  ('#753d43','#84414a','#895554')[i%3],8,4)
    return moved


def build(s):
    if s.key!='hangzhou':
        return []
    cuts=_retire(s)
    g=s.static
    g.begin('hz-south-gate-grey-lodges')
    for d in (-1,1):
        _lodge(g,d)
    g.begin('hz-south-gate-stone')
    _stone(g)
    g.begin('hz-south-gate-bridge-infill')
    bays=_rails(g)
    g.begin('hz-south-gate-apron')
    tiles=_pave(g)
    moved=_banks(s)
    s.notes.append(dict(section='Hangzhou | south gate and bridge',evidence=FILE,retired=cuts,
                        lodgeCount=2,railBaysEach=bays,bridgePaving=tiles,
                        lightShiftsXZ=moved,note='保留四座石框和校名石，重画门房侧窗与短檐、桥栏金色嵌条、桥面分带、门侧灌木和灯座。'))
    rows=[
        ('草坪和左右四道石框','entry',[0.,4.284,425.98],[-.77,10.219,469.36],52,1.64,
         '入口桥中央的草坪一直伸到校名石前，两侧灰色铺地通向四座石框。桥面外缘是带金色嵌条的浅色栏杆。'),
        ('东侧石框里的灰色门房','windows',[20.317,2.075,422.626],[15.108,2.644,425.527],54,1.56,
         '面向桥心的一侧从窄双窗转到一扇落地门和长窗。短挑檐从落地门上方伸出，檐口以上还有三道深色横边。'),
        ('从校内看门架内侧','west',[-21.126,4.502,422.311],[-14.71,5.622,412.762],52,1.5,
         '从西侧步道回望，薄石板的分缝沿着门框转入顶面。深灰门房低于门架，屋面和石框之间留着通透的空隙。'),
        ('桥栏上的金色短条','gold',[24.57,1.466,442.034],[20.658,1.675,439.402],41,1.57,
         '浅色栏柱之间是细横杆。金色短条沿横杆逐层错开，可以透过空隙看到桥外的水面。'),
        ('横缝和沿岸的灌木','bank',[23.892,2.466,430.193],[12.448,7.811,442.536],48,1.5,
         '浅色横缝从草坪边直达桥栏，穿过深浅不同的石材铺地。桥栏外的高杆灯立在灌木之间。')]
    return [dict(id='HZ-SG',title=t,code='refine-obs-walkhz-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=SRC['url'],sourceTitle=SRC['title'],description=d)
            for t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    b=byid['HZ-SG']
    b.update(geometryUpdated=True,
        facade='四座浅石门架分列中轴两旁，蓝字校名石前是长方形草坪。外侧门架下的灰色小屋朝桥心开有长窗、窄门和一对小窗。',
        review='桥两侧的金色短条在白色栏柱之间交错排列。石材铺地从桥面延伸到门架下，桥边有两处高杆灯。',
        work='重画门房的灰色侧墙、窄门和多层短檐，补桥栏嵌条、石板拼缝与桥头绿地，移开挡在桥面上的两根普通路灯。',
        latestChange='按校门口和空中两个视角调整门房、桥栏和铺地，补高杆灯基座与岸坡。',
        limits='门房分格和桥栏以东侧近景为主，西侧部分借用相似构造。铺地尺寸、植物和灯位按照片估计。模型只表达室外外观，出入请按学校现场安排。')
    b['sourceIds']=list(dict.fromkeys(['HZ26.GATE','HZ3.CAMP','HZ.G','HZ.M',*b['sourceIds']]))
    b['aliases']=list(dict.fromkeys(['南门桥','南门门架','南门校名石',*b.get('aliases',[])]))
