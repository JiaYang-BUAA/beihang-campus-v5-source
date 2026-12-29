"""Hangzhou. Central court and four junctions under the hanging roof.

The model uses metres with +x east and +z south. The photographer is on the
south side of the court in sbp_07. C7 then appears beyond C5, on the right.
"""
from collections import Counter
from math import sin,cos,pi
from sitekit import ROOT, read, np
from second_hz import _Face
from shapely.geometry import box as rect

FILE='evidence/central-hangzhou.json'
SOURCES=read(ROOT/FILE)['sources']
WHITE='#c7cbcb'
SILVER='steel:#b1bdc1'
SEAM='#8c9598'
C5=23.4
C7_LEVELS=(4.75,10.60,14.53,18.45,22.40)
# Rows run from the pavement up. Only unmistakable open casements in the
# photograph are inclined. Matching dark closed panes have no angle inferred.
OPEN=((7,13,25),(25,),(16,29),(7,10,13,25,28))
ROADS=((-1,94.071,94.),(1,91.5,91.4))


def _cut(s):
    tally=Counter()
    def choose(m,t,lo,hi,mid):
        def within(x,X,z,Z,y,Y):
            return ((lo[:,0]>x-.001)&(hi[:,0]<X+.001)&(lo[:,2]>z-.001)&(hi[:,2]<Z+.001)
                    &(lo[:,1]>y-.001)&(hi[:,1]<Y+.001))
        drop=np.zeros(len(t),bool)
        if m==20:
            for sign,end,axis in ROADS:
                x=sign*axis
                a=within(x-.18,x+.18,-227.52,251.52,.16,.42)
                tally['curb']+=int(a.sum())
                drop|=a
        if m==6:
            a=within(-23.61,23.61,-23.61,23.61,1.4,15.38)
            # Preserve all 24x24 cells of the warped sheet.
            panel=within(-23.41,23.41,-23.41,23.41,1.74,15.29)
            a&=~panel
            tally['fourEdges']+=int(a.sum())
            drop|=a
        if m==71:
            a=within(-23.41,23.41,-23.41,23.41,.33,15.15)
            tally['C5 glazing']+=int(a.sum())
            if a.any():
                v=t[a].reshape(-1,3)
                s.static.raw(v,np.arange(len(v)).reshape(-1,3),'courtglass:#49595e')
            drop|=a
        if m==22:
            a=within(20.56,79.72,-47.083,-47.021,8.99,18.04)
            tally['C7 old floor lines']+=int(a.sum())
            drop|=a
        if m==70:
            a=within(-82.01,82.01,33.59,41.65,.479,.481)
            tally['southPaving']+=int(a.sum())
            drop|=a
        if m in (70,71):
            # Preserve the end posts of the low pavilion.
            rail=(lo[:,2]>-47.243)&(hi[:,2]<-47.177)&(lo[:,1]>5.27)&(hi[:,1]<6.27)
            a=within(31.25,79.91,-47.33,-46.681,4.68,22.55)&~rail
            tally['C7-'+str(m)]+=int(a.sum())
            drop|=a
        return drop
    s.edit({6,20,22,70,71},choose,'Hangzhou | central junctions, C5 eaves, C7 south glazing')
    assert {'curb':24,'fourEdges':48,'C5 glazing':136,
        'C7 old floor lines':36,'southPaving':2,'C7-70':744,'C7-71':390},tally
    return dict(tally)


def _teaching(g):
    g.begin('Hangzhou | C7 south, facing C5')
    f=_Face(g,0,-47.55,1)
    a,b=31.37,79.71
    pitch=(b-a)/36.5
    stations=[a+pitch*i for i in range(37)]+[b]
    low,top=C7_LEVELS[0],C7_LEVELS[-1]
    for i,(x,X) in enumerate(zip(stations,stations[1:])):
        w=X-x;u=(X+x)/2
        for j,(y,Y) in enumerate(zip(C7_LEVELS,C7_LEVELS[1:])):
            h=Y-y
            tint=['#4e6168','#526370','#606e74','#586973'][(i//6+j)%4]
            f.pane(u,(y+Y)/2,.286,w,h,'courtglass:'+tint)
            if i in OPEN[j]:
                v=y+h*(.42 if not j else .391)
                H=h*(.165 if not j else .232)
                f.pane(u,v,.32,w-.16,H,'#23323b')
                # Tilt about the upper edge. The locations with small
                # high-contrast bands need not have the same angle on site.
                depth=.514+.078*cos(i*1.5+j)
                def q(k,upper):
                    return f.point(u+k*(w*.5-.087),v+(.5 if upper else -.5)*H,.359 if upper else depth)
                for k in (-1,1):g.beam(q(k,True),q(k,False),.053,.047,SILVER)
                for t in (False,True):g.beam(q(-1,t),q(1,t),.049,.062,WHITE)
                g.quad(q(-1,False),q(1,False),q(1,True),q(-1,True),'skin:#647684')
            if j and i!=36:
                f.pane(u,Y-.284,.32,w-.076,.392,'courtglass:#32444d')
                f.box(u,Y-.483,.338,w-.077,.042,.043,'#667378')
        f.box(u,low+.228,.32,w-.048,.348,.036,'#44545b')
    for x in stations:f.box(x,(low+top)/2,.355,.074,top-low,.091,'#bcc6c8')
    for j,y in enumerate(C7_LEVELS):
        f.box((a+b)/2,y,.386,b-a+.027,.114,.087,'#c3ccce')
        if j in (1,2,3):
            f.box((20.57+b)/2,y,.494,b-20.57,.095,.057,WHITE)
            f.box((20.57+a)/2,y,.357,a-20.57,.032,.084,'#a79d8f')
    # Side elevation at the low end of the canopy, visible in sbp_08.
    # A louvred bay and a pale band turn the corner beyond the vestibule.
    end=_Face(g,79.71,0,2)
    end.box(-49.74,2.878,.338,4.174,3.387,.094,'#a4a6a2')
    end.box(-49.74,2.881,.406,1.916,2.014,.126,'#3a4244')
    for j in range(22):
        end.box(-49.74,1.983+.085*j,.496,1.782,.039,.092,'#757d7e')
    for x in (-50.681,-48.799):
        end.box(x,2.887,.483,.064,2.076,.112,'#9ba0a0')
    for y in (1.887,3.891):end.box(-49.74,y,.497,1.956,.049,.147,'#adb2b2')
    for z in (-51.72,-50.82,-48.66,-47.778):
        end.box(z,2.873,.39,.018,3.286,.019,'#767e7d')
    for y in (1.794,4.036):
        end.box(-49.74,y,.392,4.156,.021,.017,'#747e80')
    # Keep a visible reveal behind the return of the narrow glass canopy.
    end.box(-45.272,1.348,-.11,4.434,.307,.143,'#899594')
    for i in range(3):
        u=-46.673+i*1.429
        end.pane(u,2.736,-.115,1.32,2.446,'courtglass:#586f7b')
        end.pane(u,4.236,-.112,1.32,.46,'courtglass:#4e6471')
    # Narrow cover plates on the west champagne return, ending at the glass.
    for x in np.linspace(20.62,a-.057,9):
        f.box(x,13.583,.261,.016,17.61,.012,'#b0a18a')


def _height(x,z):
    return 8.56+6.68*x*z/(C5*C5)


def _gallery(g):
    g.begin('Hangzhou | C5 folded aluminium eave')
    # Run the seams along the existing mesh edges. This keeps them on
    # the saddle even very close to the high and low corners.
    for swap in (0,1):
        for step in range(1,24):
            a=-C5+step*1.95
            for k in range(24):
                b=-C5+k*1.95
                def xyz(u,v):
                    x,z=(v,u) if swap else (u,v)
                    return x,_height(x,z)+.013+swap*.005,z
                g.quad(xyz(a-.01,b),xyz(a+.01,b),xyz(a+.01,b+1.95),xyz(a-.01,b+1.95),'#adb5b7')
    # Four continuous folded edges, seventeen divisions on each. Adjacent
    # faces meet at the same mitred corner, including the underside.
    for d in (-1,1):
        for swap in (0,1):
            def v(t,off,dy):
                x,z=(d*C5,C5*t) if swap else (C5*t,d*C5)
                return x*(1+off/C5),_height(x,z)+dy,z*(1+off/C5)
            profile=[(0,0),(.348,-.018),(.808,-.429),(.795,-.509),(0,-.339)]
            for i in range(17):
                a,b=-1+i*2/17,-1+(i+1)*2/17
                for j,(q,r) in enumerate(zip(profile,profile[1:])):
                    m=('#d4d7d5','#c5cdcf','#858e94','#768084')[j]
                    if i%3==1 and j==1:m='#cbd1d1'
                    u=a+.00091 if i else a
                    g.quad(v(u,*q),v(b,*q),v(b,*r),v(u,*r),m)
                    if i:g.quad(v(a,*q),v(u,*q),v(u,*r),v(a,*r),'#828d92')
            # Screw heads and standoff cleats at existing spider joints.
            for i in range(1,17):
                t=-1+2*i/17
                height=v(t,0,0)[1]
                for y in np.arange(3.16,height-.46,2.92):
                    if swap and d>0 and y<3.25:continue
                    if swap and d>0 and 8.17<y<11.6 and t*C5>8.9:continue
                    a,b=(d*(C5+.163),t*C5) if swap else (t*C5,d*(C5+.163))
                    g.box(a,y,b,.108 if swap else .184,.07,.184 if swap else .108,SILVER)
                    if swap:g.pipe((a,y,b),(a+d*.079,y,b),.032,'#b1b8b8',6)
                    else:g.pipe((a,y,b),(a,y,b+d*.079),.032,'#b1b8b8',6)

def _apron(g,side,end,z,width,head,radius):
    # The covered carriageway and the north access strip have different
    # widths. Both end at the level of the retained outer road, y=.102.
    h=.102
    def y(d):
        return head+(h-head)*max(0.,(d-83.73)/(end-83.73))
    def p(d,u,dy=0):
        return side*d,y(d)+dy,z+u
    rows=[(82.,width/2),(83.73,width/2)]
    rows.append((end-radius,width/2))
    for a in np.arange(1,13)*pi/24:
        rows.append((end-radius*(1-sin(a)),width/2+radius*(1-cos(a))))
    for (x,w),(X,W) in zip(rows,rows[1:]):
        g.quad(p(x,-w),p(x,w),p(X,W),p(X,-W),'road:#747777' if z>0 else 'tile:#776f66')
        for sign in (-1,1):
            g.quad(p(x,sign*w),p(X,sign*W),p(X,sign*W,-.235),p(x,sign*w,-.235),
                   '#bfbcb1')
            off=.331 if z>0 else .135
            g.beam(p(x,sign*(w-off),.014),p(X,sign*(W-off),.014),.104 if z>0 else .068,
                   .009,'#d2a643')
            g.beam(p(x,sign*(w+.042),-.065),p(X,sign*(W+.042),-.065),
                   .133,.232,'#bdbbb2')
    # Stone fans fill the gap between the curved corners and the first
    # pair of roadside posts. The ground is continuous at the gutter.
    for sg in (-1,1):
        U=(5.48 if z<0 else 8.426)
        for j,((x,w),(X,W)) in enumerate(zip(rows,rows[1:])):
            a,b=sg*(w+.12),sg*(W+.12)
            def top(d,off):
                return side*d,y(d)+.031,z+off
            g.quad(top(x,a),top(x,sg*U),top(X,sg*U),top(X,b),'tile:#c9c4b9')
            for v,V in ((sg*U,sg*U),(a,b)):
                g.quad(top(x,v),top(X,V),(side*X,-.118,z+V),(side*x,-.118,z+v),'#a5a39c')
            if j and j<4:
                g.beam(p(x,a,.038),p(x,sg*U,.038),.021,.009,'#aaa69e')
        g.quad(top(82,sg*(width/2+.12)),top(82,sg*U),
               (82*side,-.127,z+sg*U),(82*side,-.127,z+sg*(width/2+.12)),'#9c9c94')
        # Terminate the straight curb before the line swings into the court.
        g.box(side*(end-.16),.086,z+sg*(width/2+radius+.24),.32,.36,.278,'#afada5')
    return width/2+radius


def _lamp(s,side):
    # The same offset moves its pole and its two flags.
    xy=(-92.28,33.) if side<0 else (89.71,34.)
    for name in ('Street standard','Campus banners'):
        poses=s.places[name]
        match=[i for i,(x,y,z,a,k) in enumerate(poses)
               if abs(x-xy[0])<.02 and abs(z-xy[1])<.02]
        assert len(match)==1,(name,xy)
        i=match[0];x,y,z,a,k=poses[i]
        poses[i]=(x,y,27.15,a,k)
    # Small raised footing at the verge of the stone fan.
    s.static.box(x,.059,27.15,.593,.241,.582,'#a5a49a')


def _lanes(s):
    g=s.static
    g.begin('Hangzhou | four curved junctions at the suspended court')
    # The survey lane used a flat colour. Its two extensions and the centre
    # now use the same material and grain through both tangency points.
    g.flat(0,37.62,164.,8.04,.48,'road:#747777')
    for side,end,axis in ROADS:
        N,S=-37.5255,37.62
        r0=_apron(g,side,end,N,2.983,.398,2.51)
        r1=_apron(g,side,end,S,8.04,.48,2.83)
        for z,Z in ((-227.50,N-r0-.277),(N+r0+.277,S-r1-.277),(S+r1+.277,251.50)):
            g.box(side*axis,.148,(z+Z)/2,.348,.534,Z-z,'#bdb9ae')
        _lamp(s,side)
        # Fill the narrow leftover strips at the two pavement edges.
        for z,Z in ((-43.24,N-5.485),(N+5.485,-31.95),(28.04,S-8.431),(S+8.431,46.614)):
            if z>=Z:continue
            g.poly(rect(*sorted_x(side,82.,end-.361,z,Z)),.171,'lawn:#839c63',.268)
        # One paired group of bollards set back from each forecourt.
        for z in (N+3.05,N-3.05):
            for d in (84.24,85.66):
                h=.398+(.102-.398)*(d-83.73)/(end-83.73)+.031
                g.post(d*side,z,h-.011,h+.635,.077,'steel:#98a4a6')
                g.post(d*side,z,h+.42,h+.481,.079,'#384649')


def _corner(g):
    g.begin('Hangzhou | paving return at C7')
    # Respect the existing four treads by the gallery and the adjacent
    # taller strip over the plinth. Meet the north footway without a jump.
    x0,x1=79.632,85.71
    def surface(x,z):
        return (x,1.19+(.414-1.19)*(z+43.27)/(43.27-39.14),z)
    z0,z1=-43.27,-39.14
    g.quad(surface(x0,z0),surface(x0,z1),surface(x1,z1),surface(x1,z0),'tile:#c6c1b5')
    for x in (x0,x1):
        g.quad(surface(x,z0),surface(x,z1),(x,.285,z1),(x,.285,z0),'#b6b2aa')
    for x in np.linspace(x0+.15,x1-.15,7):
        a,b=surface(x,z0),surface(x,z1)
        g.beam(a,b,.017,.012,'#a29e92')
    for z in np.linspace(z0,z1,6)[1:-1]:
        g.beam(surface(x0,z),surface(x1,z),.022,.013,'#b2ac9f')
    # The upper return of the C7 forecourt is a short strip, never an
    # extension of the central asphalt above the gallery thresholds.


def sorted_x(side,a,b,z,Z):
    return min(side*a,side*b),z,max(side*a,side*b),Z


def catalog(byid,add,ref,pose):
    a,b=byid['C5'],byid['C7']
    a['roof']='展厅屋面呈鞍形，四面用斜折铝板收边。玻璃前室低角和高角相邻。'
    a['limits']+='折边宽度、安装件与玻璃反射按照片近似。'
    b['facade']='面向涟漪园的玻璃面西端有浅金色竖带。幕墙下排明显较高，最东端收成一条窄窗。校史馆的低门廊向广场伸出。'
    b['limits']+='玻璃分格和横梁标高参照中庭照片，开窗角度、反射与阴影按外观估计。'
    b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),'四号楼南立面','校史馆前庭']))
    byid['HZ-RIPPLES']['limits']+='中庭通道与两侧环路按实景及航拍近似衔接，转弯半径与坡度未实测。'


def build(s):
    if s.key!='hangzhou':return []
    g=s.static
    g.begin('Hangzhou | C5 exterior glass')
    cuts=_cut(s)
    _teaching(g)
    _gallery(g)
    _lanes(s)
    _corner(g)
    s.notes.append(dict(section='Hangzhou | canopy square',evidence=FILE,retired=cuts,
                        c7Levels=list(C7_LEVELS),curbOpenings=4,foldedSides=4))
    rows=[
     ('C7','c7','教学四号楼南面幕墙',[53.12,11.07,-46.92],[47.4,4.91,13.75],43.2,1.47,
      '面向中庭的落地窗一共四排。最低一排较高，浅色的横梁延伸至西侧金色墙面。校史馆在右下方。'),
     ('C7','edge','校史馆上方的开启扇',[65.15,13.84,-47.26],[70.28,9.33,-32.88],43.5,1.41,
      '窄框玻璃后能看到深色的层间带，几扇小窗向外支开。上方白色檩条的反射会随视角改变。'),
     ('C5','fold','展厅的银色折边',[21.64,3.59,-16.31],[47.55,3.42,-35.01],35.5,1.4,
      '科教美育中心的东北角很低，沿玻璃向两侧看，屋顶都在升高。金属折边和相邻的竖缝在角部相接。'),
     ('C5','court','从南向北看中庭',[46.7,11.27,-36],[47,3.93,51.2],48,1.44,
      '左侧是科教美育中心，远处为教学四号楼。地面的弧形石带从下沉广场旁经过，通往圆形座墙。'),
     ('HZ-RIPPLES','junction','涟漪园东南街角',[83,1.7,36.3],[99.11,6.14,37],46,1.38,
      '南侧车道从屋盖下接到东侧环路。两条横向通道宽度不同，转角按现场照片与竖直航拍估计。'),
     ('ROOF','slats','从中庭东侧沿檩条西望',[1.67,11.52,-36.84],[96.28,3.59,-37.67],50.4,1.48,
      '从这边可以沿悬挂屋面的长梁望向西侧。左边是展厅的低角，右边的教学楼幕墙映出横向的檩条。')]
    return [dict(id=k,title=title,code='refine-obs-courtglass-'+code,target=t,eye=e,
                 fov=f,aspect=aspect,description=desc,url=SOURCES['sbp']['url'],sourceTitle=SOURCES['sbp']['title'])
            for k,code,title,t,e,f,aspect,desc in rows]
