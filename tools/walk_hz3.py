"""Hangzhou west wing. Conference centre exterior on the south axis."""
from collections import Counter
import numpy as np
from sitekit import Geometry, ROOT, read, rect, sh
from second_hz import _Face,_PORTS,_portal,_doors
from observed_verges import vertical_groups

FILE='evidence/walk-hz3.json'
CX=-49.14
W,E=-61.19,-37.09
Z=185.5
HEAD=205.28
TOP=1.208
LOW=.247
SW,SE=-54.10,-44.18
PALE='#d7d9d7'
FRAME='#b5c2c4'
CAP='#ebebe3'
DARK='#4a5456'


def _pick(m,v,lo,hi,mid):
    x,y,z=lo.T
    X,Y,Z1=hi.T
    core=(x>-80.58)&(X<-19.69)&(z>185.18)&(Z1<204.645)&(y>.11)&(Y<8.05)
    if m==8:return core&(y>.248)&((y>7.69)|(Z1-z>18.))
    if m==17:return core
    if m==18:return core&(y>.179)&(Y<7.923)&(Z1-z>18.01)
    if m==20:return (x>-80.33)&(X<-20.04)&(z>204.79)&(Z1<207.25)&(Y<1.18)&(y>-.01)
    if m==70:return (x>-80.60)&(X<-19.66)&(z>185.645)&(Z1<185.841)&(y>1.159)&(Y<9.44)


def _retire(s):
    start=len(s.strip)
    want={8:32,17:4,18:8,20:60,70:492}
    s.edit(set(want),_pick,'Hangzhou | conference court banks, short flight and podium frames')
    cuts={r['mat']:r['removed']for r in s.strip[start:]}
    if cuts!=want:
        raise ValueError(('Original west wing changed',cuts))
    # A previous scene pass modelled the name on a solid panel. Use the
    # original helper to identify only its conference entrance pieces.
    prev=Geometry(s.key)
    _portal(prev,*next(t for t in _PORTS if t[0]=='conference'))
    n=0
    for col,rows in prev.parts.items():
        counts=Counter(t.tobytes()for t in rows)
        kept=[]
        for t in s.static.parts[col]:
            key=t.tobytes()
            if counts[key]:
                counts[key]-=1
                n+=len(t)
            else:
                kept.append(t)
        if sum(counts.values()):
            raise ValueError(('Cannot isolate conference face',col))
        if kept:s.static.parts[col]=kept
        else:s.static.parts.pop(col)
    s.static.stats['hz-detail-conference']-=n
    return {**{str(k):v for k,v in cuts.items()},'formerPortal':n}


def _glass(g):
    g.begin('hz-conference-curtain')
    f=_Face(g,CX,Z,1)
    # A vertical row of lights either side of the six narrow leaves.
    # The pale fascia covers their head. Keep the original supporting glass.
    lo,hi=-31.33,29.35
    stop=2.766
    for side in (-1,1):
        for a,b in zip(np.linspace(stop,12.05,8),np.linspace(stop,12.05,8)[1:]):
            x=side*(a+b)*.5
            f.pane(x,2.879,.315,b-a-.022,3.351,
                   '#46616c' if a<6.35 else '#3b5863')
            f.pane(x,2.391,.412,b-a-.05,.118,'#22528c')
            for p in (-.23,.18):
                f.pane(x+p,2.389,.421,.089,.022,'#c0c9d1')
        for x in np.linspace(stop,12.05,8):
            f.box(side*x,2.872,.317,.057,3.37,.253,'#c2cacb')
    # High continuous band across the three bays above the portal and the
    # two banks. The side parts of the first line are hidden by the lawns.
    for a,b,start,count in ((lo,-12.05,7.815,13),(-12.05,12.05,5.593,17),
                            (12.05,hi,7.815,12)):
        xgrid=np.linspace(a,b,count+1)
        for i,(u,v) in enumerate(zip(xgrid,xgrid[1:])):
            f.pane((u+v)/2,(start+8.84)/2,.266,v-u-.011,8.84-start,
                   ('#587784','#557686','#66828d','#608291')[i%4])
            if start<6:
                for h in (6.702,7.762):
                    f.box((u+v)/2,h,.32,v-u-.046,.068,.087,'#344d58')
                    f.box((u+v)/2,h+.033,.363,v-u-.08,.024,.026,'#8ea1a5')
        for x in xgrid[:-1]:
            f.box(x,(start+8.91)/2,.31,.077,8.91-start,.215,'#d7dfde')
    f.box(hi,8.361,.343,.081,1.118,.203,FRAME)
    f.box(-.99,9.103,.344,60.687,.598,.296,'#c9d1d3')
    f.box(0.,5.068,.332,24.186,1.051,.395,'#cad1d2')
    for x in np.linspace(-11.561,11.561,9):
        f.pane(x,5.064,.535,.019,1.014,'#a3abab')
    for x in np.arange(lo+1.04,hi-.213,2.838):
        f.pane(x,9.099,.498,.016,.574,'#a2aab0')
    for side in (-1,1):
        f.box(side*3.002,2.861,.293,.334,3.31,.164,'#b4c7c4')
    _doors(f,0.,TOP,.433,2*stop,3.326,6,True)
    g.box(CX,1.189,186.493,8.504,.092,1.121,'#6d6259')
    for x in (-1.,0.,1.):
        g.flat(CX+2.122*x,186.48,.02,1.101,1.243,'#b5a89b')
    # Glass panes have a visible projecting edge, with two depth courses
    # and seven longitudinal metal ribs carrying the three rows of letters.
    f.box(0.,5.724,1.394,9.868,.114,2.037,'cover:#9ebdbf')
    f.box(0.,5.727,2.406,9.995,.228,.168,'#cbd4d4')
    for x in np.linspace(-4.827,4.827,7):
        f.box(x,5.71,1.337,.119,.169,2.091,'#a8b5ba')
    for q in (.48,1.27,2.217):
        f.box(0.,5.688,q,9.751,.112,.082,'#8c999e')
    # The source shows continuous glazing behind the sign. Leave the
    # spaces between the letters open and connect them to the silver frame.
    for x in (-1.563,1.563):
        f.box(x,6.83,2.169,.049,2.19,.095,'#959fa0')
        f.box(x,5.844,2.154,.234,.118,.296,'#a3aeaf')
    for y,w in ((6.036,5.885),(6.583,7.093),(7.391,4.012),(7.835,3.908)):
        f.box(0.,y,2.227,w,.042,.106,'#abb4b2')
    for glyph,y,w,h in (('会议中心',7.522,4.085,.737),
                        ('CENTRE DE CONFÉRENCES',6.675,7.023,.46),
                        ('CONFERENCE CENTER',6.067,5.917,.389)):
        f.text(glyph,0.,y,2.307,w,h,'#f2f0e8')


def _grille(g,x,d,z,y,w,h,n):
    """Blade outlines and a dark inset for a visible exterior louvre."""
    f=_Face(g,x,z,2*d)
    f.box(0.,y,.037,w,h,.092,'#37464b')
    for s in (-1,1):
        f.box(s*w*.5,y,.084,.047,h+.039,.086,'#858f91')
        f.box(0.,y+s*h*.5,.081,w-.017,.041,.073,'#939b9c')
    for j in range(n):
        q=y-h*.5+(j+.5)*h/n
        f.box(0.,q,.102,w-.054,h/n*.492,.093,'#788284')
        f.box(0.,q+.016,.149,w-.067,.019,.022,'#9ea5a2')


def _pair(g,x,X,z,h,H,t=.252):
    # Retaining wall parallel to x, with a continuous stone cap.
    g.box((x+X)/2,.158,z,X-x-.011,.382,t-.012,'#a9aeac')
    for s in (-1,1):
        v=z+s*t/2
        g.quad((x,.279,v),(X,.279,v),(X,H,v),(x,h,v),'#aeb7ba')
        for u in np.arange(x+1.286,X-.14,1.286):
            e=h+(H-h)*(u-x)/(X-x)
            g.quad((u,.308,v+s*.011),(u,e-.014,v+s*.011),
                   (u+.016,e-.014,v+s*.011),(u+.016,.308,v+s*.011),'#858e90')
        for y in np.arange(.579,min(h,H)-.03,.494):
            g.quad((x,y,v+s*.017),(X,y,v+s*.017),(X,y+.016,v+s*.017),(x,y+.016,v+s*.017),'#7a8387')
    for u,y in ((x,h),(X,H)):
        g.quad((u,.241,z-t/2),(u,y,z-t/2),(u,y,z+t/2),(u,.241,z+t/2),'#a6b0b2')
    g.beam((x,h,z),(X,H,z),t+.042,.068,'#d2d8d6')


def _banks(g):
    g.begin('hz-conference-stone-banks')
    for side in (-1,1):
        x=W if side<0 else E
        outer=-80.362 if side<0 else -19.974
        # At the east end the grass climbs towards the parapet of the
        # central landing. The surface above the western ramp ends earlier.
        z1=185.909
        z2=205.284
        z3=222.226 if side>0 else 213.779
        h1,h2=7.821,2.281
        xs=(x,x+.31*side,outer-.31*side,outer)
        for j,(a,b) in enumerate(zip(xs,xs[1:])):
            def profile(u):
                t=(u-x)/(outer-x)
                h=h2+(2.998*t*t if side==1 else 0.)
                m=h1+(h-h1)*(199.81-z1)/(z2-z1)
                if side==1:m+=.362*t*(1-t)
                return [(u,h1,z1),(u,m,199.81),(u,h,z2),(u,.288,z3)]
            A,B=profile(a),profile(b)
            for i in range(3 if side>0 else 2):
                g.quad(A[i],B[i],B[i+1],A[i+1],('lawn:#86a846' if j==1 else CAP))
        g.box((outer+x)/2,7.821,185.919,abs(outer-x)-.021,.096,.319,'#e2e5df')
        # Inward side wall with square joints and a low return.
        g.quad((x,.12,z1),(x,h1,z1),(x,h2,z2),(x,.12,z2),'#b1b9bb')
        g.quad((outer,-.07,z1),(outer,h1,z1),
               (outer,h2+(2.998 if side>0 else 0.),z2),(outer,-.07,z2),'#bec5c4')
        if side<0:
            g.quad((outer,-.06,z2),(outer,h2,z2),(outer,.288,z3),(outer,-.06,z3),'#a9b4b5')
        else:
            g.quad((outer,-.061,z2),(outer,h2+2.998,z2),(outer,.288,z3),(outer,-.061,z3),'#c5c8c3')
        toe=x
        if side<0:
            # Pull back the front corner at the return of the ramp.
            toe=-65.412
            g.quad((toe,.062,z2),(toe,h2,z2),(x,h2,z2),(x,.062,z2),'#adb8b9')
            for a,b,c in ((outer,outer+.31,CAP),(outer+.31,toe-.31,'lawn:#86a846'),
                          (toe-.31,toe,CAP)):
                g.quad((a,h2,z2),(b,h2,z2),(b,.288,z3),(a,.288,z3),c)
        g.quad((toe,.128,z2),(toe,h2,z2),(toe,.288,z3),(toe,.128,z3),'#b5bdbe')
        g.quad((toe,-.068,z3),(toe,.288,z3),(outer,.288,z3),(outer,-.068,z3),'#b1b8aa')
        for z in np.arange(z1+1.548,z2-.142,1.542):
            h=h1+(h2-h1)*(z-z1)/(z2-z1)
            p=x-side*.009
            g.quad((p,1.136,z),(p,h-.01,z),(p,h-.01,z+.018),(p,1.136,z+.018),'#7f8b8d')
        for h in np.arange(1.846,7.81,.618):
            v=min(z2,z1+(h-h1)*(z2-z1)/(h2-h1))-.087
            p=x-side*.014
            g.quad((p,h,z1),(p,h,v),(p,h+.017,v),(p,h+.017,z1),'#757d81')
    # Close the narrow joint between the east lawn return and the original
    # outer edge of the central stair cheek, including its short level crest.
    def crest(z):
        return (7.821+(5.279-7.821)*(z-185.909)/(205.284-185.909)
                if z<205.284 else 5.279+(.288-5.279)*(z-205.284)/(222.226-205.284))
    def cheek(z):
        return min(6.22,.342+(6.22-.342)*(222.27-z)/(222.27-202.16))
    zs=(199.754,202.16,205.284,222.226)
    for z,t in zip(zs,zs[1:]):
        g.quad((-19.974,crest(z),z),(-19.95,cheek(z),z),
               (-19.95,cheek(t),t),(-19.974,crest(t),t),'#c6ceca')
    _grille(g,W,1,193.275,3.054,1.538,2.428,25)
    _grille(g,W,1,198.751,2.326,3.488,.95,10)
    _grille(g,E,-1,198.916,2.295,3.861,.982,10)


def _court(g):
    g.begin('hz-conference-stair-and-terrace')
    g.box(CX,.546,204.924,24.064,1.193,.782,'#a5acae')
    g.tile((W,185.66,E,HEAD),TOP,'tile:#d5d5cf')
    for x in np.arange(W+.591,E,.596):
        g.flat(x,195.452,.016,19.437,TOP+.007,'#b4b7b3')
    for z in np.arange(186.564,HEAD-.101,.607):
        g.flat(CX,z,24.005,.015,TOP+.011,'#b5b6ac')
    for x in (-59.68,-53.425,-44.855,-38.6):
        g.flat(x,195.481,.176,19.37,TOP+.02,'#77736e')
    for z in (190.956,196.544,202.137):
        g.flat(CX,z,24.044,.159,TOP+.024,'#706e69')
    g.box(CX,1.191,205.019,24.065,.077,.375,'#b4b8b8')
    for x in np.arange(W+.09,E-.081,.19):
        g.flat(x,205.019,.039,.234,1.24,'#536068')
    # New narrow stairs align to the striped walk. The old 32 m wide
    # stair extended beyond the two walls and stepped straight onto grass.
    n=6
    for j in range(n):
        z=HEAD+(n-j)*.482
        y=LOW+(TOP-LOW)*j/n
        h=LOW+(TOP-LOW)*(j+1)/n
        g.quad((SW,y,z),(SW,h,z),(SE,h,z),(SE,y,z),'#a0aaae')
        g.tile((SW,z-.482,SE,z),h,'#d1d3d2')
        g.box(CX,h-.024,z+.006,SE-SW-.01,.042,.027,PALE)
        for x in (SW,SE):
            g.quad((x,.167,z),(x,h,z),(x,h,z-.482),(x,.167,z-.482),'#97a2a4')
        for x in np.linspace(SW,SE,11)[1:-1]:
            g.flat(x,z-.24,.014,.459,h+.01,'#a9b2b2')
    _pair(g,SE-.005,E+.019,HEAD+.085,2.181,2.263,.297)
    _pair(g,W-.021,-56.817,HEAD+.085,2.275,2.205,.281)
    _pair(g,-55.023,SW+.012,HEAD+.085,2.213,2.186,.288)
    for x in (SW-.148,SE+.148):
        for side in (-1,1):
            q=x+side*.14
            g.quad((q,.12,205.506),(q,2.147,205.506),(q,.405,208.32),(q,.12,208.32),'#a9b2b4')
        g.beam((x,2.147,205.505),(x,.405,208.32),.307,.048,PALE)
        g.box(x,.237,208.336,.265,.346,.097,'#b6bcbb')


def _ramp(g):
    g.begin('hz-conference-west-return')
    # Only the upper interruption, parapet and handrail are visible from
    # the court. The return on the lower side is a geometric approximation.
    x0,x1,x2,x3=-65.196,-63.18,-56.98,-54.448
    z0,z1,z2=205.28,207.434,209.551
    mid=(LOW+TOP)/2
    g.box((x0+x1)/2,.318,(z0+z2)/2,x1-x0,.859,z2-z0,'#a6b1b4')
    g.tile((x2,z0,x3,z1),TOP,'#c9c8c2')
    g.box((x2+x3)/2,.546,(z0+z1)/2,x3-x2,1.203,z1-z0,'#afb5b3')
    g.tile((x2,z1,SW,z2),LOW,'#c2c5c2')
    for z,Z,h in ((z0,z1,TOP),(z1,z2,LOW)):
        g.quad((x1,mid,z),(x1,mid,Z),(x2,h,Z),(x2,h,z),'#bfc3bf')
        for j in range(1,10):
            x=x1+(x2-x1)*j/10
            y=mid+(h-mid)*j/10
            g.flat(x,(z+Z)/2,.014,Z-z-.16,y+.009,'#8e9a9b')
    _pair(g,x0-.019,x2+.181,z2,1.858,1.325,.24)
    _pair(g,x1-.054,x3+.009,z1,1.823,2.182,.227)
    for x,z,Z,h,H in ((x0-.053,z0+.017,z2-.097,2.248,1.864),
                      (x3+.067,z0+.21,z1-.078,2.155,2.181)):
        for d in (-1,1):
            v=x+d*.104
            g.quad((v,.088,z),(v,h,z),(v,H,Z),(v,.088,Z),'#b0b8bd')
        g.beam((x,h,z),(x,H,Z),.239,.057,'#d4d7d4')
    for z,a,b,h,H in ((205.574,x1,x2,mid,TOP),(207.272,x1,x2,mid,TOP),
                      (207.598,x1,x2,mid,LOW),(209.383,x1,x2,mid,LOW)):
        g.pipe((a,h+.767,z),(b,H+.767,z),.034,'steel:#a8b4b5',8)
        for k in range(4):
            i=(k+.133)/3.267
            x=a+(b-a)*i
            t=h+(H-h)*i
            g.post(x,z,t-.019,t+.765,.025,'steel:#9ba7a9',6)
    for z in (205.594,207.279):
        x2a=-56.979
        end=-55.187 if z>207 else -56.919
        g.pipe((x2a,TOP+.767,z),(end,TOP+.767,z),.034,'steel:#a8b6b7',8)
    g.box(-55.608,.064,210.718,3.061,.351,2.423,'#b1b6b4')
    g.tile((-57.143,209.551,-54.10,211.931),LOW,'#b7b6ad')


def _walk(s):
    g=s.static
    g.begin('hz-conference-strip-walk')
    # Meet the actual street, then the existing lower landing. Leave the
    # two sides of the approach open to the narrow walks between lawns.
    toe=HEAD+6*.482
    g.box(CX,.063,(toe+246.98)/2,SE-SW,.352,246.98-toe,'#a59f95')
    g.tile((SW,toe,SE,246.98),LOW,'#938e86')
    for i in range(9):
        w=(SE-SW)/9
        for k in range(3):
            x=SW+(i+(k+.5)/3)*w
            a=('#c7b9ac','#cabcaa','#cfc1b2') if i%2==0 else ('#897969','#8e7d6f','#938173')
            g.flat(x,(toe+246.98)/2,w/3-.014,246.98-toe-.002,LOW+.014,a[(k+i)%3])
            for z in np.arange(toe+.215+(k%3)*.321,246.93,1.21):
                g.flat(x,z,w/3-.018,.015,LOW+.02,'#766a61' if i%2 else '#aea093')
    g.flat(CX,212.005,SE-SW,.315,.275,'#d6d8d1')
    g.flat(CX,212.008,SE-SW,.033,.281,'#83837d')
    g.quad((SW,.259,246.969),(SW,.102,247.343),(SE,.102,247.343),(SE,.259,246.969),'#c3bdb0')
    for side in (-1,1):
        x=SW if side<0 else SE
        g.flat(x-side*.092,(toe+246.919)*.5,.175,246.919-toe,.278,'#d7d8d1')
    # Anchor the retained tree and standard on the flanks of the route.
    lamps=s.places['Street standard']
    k=next(i for i,(x,y,z,a,r) in enumerate(lamps)if abs(x+47.42)<.04 and abs(z-246.324)<.03)
    x,y,z,a,r=lamps[k]
    lamps[k]=(-43.028,.226,245.884,a,r)
    members=next(v for v in vertical_groups(s.key,s.inst)if (3,868)in v)
    if len(members)!=2 or not np.allclose(s.inst[3][868,[0,2]],[-49.212,246.301],atol=.01):
        raise ValueError(('Check the tree on the conference walk',members))
    for j,i in members:
        s.inst[j][i,[0,2]]=[-55.818,245.987]
    lawn=sh.union_all([rect(-80.522,205.141,-65.363,247.079),
                       rect(-65.39,209.549,SW+.014,247.079),
                       rect(SE-.014,205.118,-34.005,234.805),
                       rect(-34.053,205.121,-19.979,222.196),
                       rect(SE-.014,234.79,-36.983,247.079)])
    lawn=lawn.difference(rect(-57.144,209.537,SW+.005,211.94))
    g.poly(lawn,.224,'lawn:#86a751',.353)
    for x,X,z,Z in ((-80.48,SW-.012,225.554,227.412),
                     (SE+.011,-34.016,225.554,227.412),
                     (-80.486,SW-.01,244.565,247.067),
                     (SE+.012,-36.985,244.566,247.071)):
        g.tile((x,z,X,Z),.239,'walk:#cecbc0')
    # The old turf ends before the asphalt. Close the strip at the edge
    # of both footways and at the corner of the stair forecourt.
    for a,b,z,h in ((-80.487,SW,247.063,.239),(SE,-36.985,247.063,.239),
                    (-36.985,-34.008,246.836,.244)):
        g.quad((a,h,z),(b,h,z),(b,.103,247.344),(a,.103,247.344),'#c6c6bd')
    for x,z in ((-55.818,245.987),(-60.058,245.571),(-71.18,246.42),(-40.229,245.14)):
        g.flat(x,z,1.187,1.193,.255,'lawn:#718439')
        g.border(x,z,1.238,1.25,.261,.074,'#d4d4cb')
    for x,X in ((-77.66,-69.349),(-67.916,-59.122),(-43.055,-35.002)):
        for z in (222.85,229.437):
            g.box((x+X)/2,.421,z,X-x,.438,.638,'#c3c7c4')
            g.box((x+X)/2,.654,z,X-x+.031,.074,.692,'#e4e3da')
    return [k,members]


def build(s):
    if s.key!='hangzhou':
        return []
    cuts=_retire(s)
    _glass(s.static)
    _banks(s.static)
    _court(s.static)
    _ramp(s.static)
    moved=_walk(s)
    s.notes.append(dict(section='Hangzhou | conference centre and west court',evidence=FILE,
                        retired=cuts,treeAndLight=moved,bladesWest=[25,10],bladesEast=[10],
                        doors=6,entryRisers=6,note='按会议中心入口的正面与左右回看图调整六扇玻璃门、三行悬字、双侧挡墙和门前铺装。'))
    src=read(ROOT/FILE)['sources']['gallery']
    rows=[
        ('会议中心和西翼两道草坡','court',[-49.226,5.619,198.514],[-35.88,12.241,235.38],52,1.55,
         '从十字路一侧向北望，深浅相间的长条铺装通向短阶，草地从门前两侧逐渐抬高。'),
        ('透过三行馆名看长窗','letters',[-49.14,4.725,186.119],[-49.075,4.72,198.529],48,1.56,
         '馆名分成中文、法文和英文三行，金属支架落在分格玻璃挑檐上。字与字的空隙后面可以看到整排窗框。'),
        ('西墙一横一竖两处百叶','wall',[-61.126,2.93,196.266],[-52.878,2.983,198.546],57,1.53,
         '西侧挡墙随着草坡向门廊升高。较低的横百叶靠近院口，较高的竖百叶在门廊一侧。东侧挡墙只见一处横百叶。'),
        ('从门廊看条带小路','out',[-49.188,1.04,210.891],[-49.864,3.188,199.616],50,1.54,
         '从门廊向南看，短梯上沿有一道狭长的排水格栅。台阶前的小路由浅褐和深褐两种窄条拼成。'),
        ('西侧矮墙和回转坡道','turn',[-59.816,1.545,207.57],[-54.056,7.611,214.267],48,1.48,
         '台阶西侧矮墙在上平台留出一个窄口，旁边能看见扶手。低处有一段被墙挡住，模型按折返坡道衔接。')]
    return [dict(id='C1',title=t,code='refine-obs-walkhz3-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=src['url'],sourceTitle=src['title'],description=d)
            for t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    b=byid['C1']
    text='重做会议中心的六扇玻璃门、三行悬字和玻璃挑檐，修正两侧高低不同的百叶、前场短阶、坡道和条带小路。'
    b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
        facade='会议中心南面有三行银色馆名和一排玻璃门。西侧挡墙上有高低两处百叶，东墙有一处横百叶。行政中心入口朝向图书馆。',
        review=b.get('review','')+'会议中心门前是两面石墙夹出的平台，台阶对着南侧的深浅条带小路。',
        limits=b.get('limits','')+'入口门扇和百叶形态按招生全景复原。西侧坡道中段被遮挡，回转位置和坡度按高差估计，通行条件未核实。')
    b['aliases']=list(dict.fromkeys(['会议中心南入口','会议中心前庭','南区会议中心',*b.get('aliases',[])]))
    b['sourceIds']=list(dict.fromkeys(['HZ3.CAMP','HZ.VRP','HZ.M',*b['sourceIds']]))
