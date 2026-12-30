"""Clinic entrance at the south end of the east canteen.

Keep the inherited arc, roof, columns, gold screens and upper lights. The
steps share one mitred outline at each level. The reference image has a
paved forecourt with dark bands, not grass between the street and the door.
"""
from pathlib import Path
import json
import numpy as np
from shapely.geometry import Polygon,LineString,box
from sitekit import parts
from refine_sh import _Face

FILE='evidence/walk-sh.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
CURVE=np.array([[438.07,-45.91],[438.06,-39.49],[439.47,-33.23],[442.62,-27.73],
                [447.39,-23.34],[452.87,-19.98],[459.08,-18.36],[465.47,-18.09]])
V=np.diff(CURVE,axis=0)
V/=np.linalg.norm(V,axis=1)[:,None]
N=np.column_stack((-V[:,1],V[:,0]))
C=(CURVE[1:]+CURVE[:-1])/2.


class _Bow(_Face):
    def __init__(self,g,i):
        self.g,self.i=g,i

    def p(self,u,y,d):
        x,z=C[self.i]+u*V[self.i]+d*N[self.i]
        return x,y,z

    def block(self,u,y,d,w,h,t,col):
        self.g.beam(self.p(u-w/2,y,d),self.p(u+w/2,y,d),t,h,col)


def _retire(s):
    lettering=[]
    counts=dict(stairs=0,glass=0,entrance=0)
    def cut(mat,t,lo,hi,mid):
        near=(lo[:,0]>434)&(hi[:,0]<466.01)&(lo[:,2]>-47.14)&(hi[:,2]<-13.71)&(hi[:,1]<4.429)
        if not near.any():return
        a=t[near]
        xz=a[:,:,[0,2]]
        y=a[:,:,1]
        bottom,top=y.min(1),y.max(1)
        # Old stair boxes overlap at all six joints.
        steps=np.zeros(len(a),dtype=bool)
        if mat==53:
            for level in (.0845,.1935,.3025):
                steps|=((abs(y-level)<.0012)|(abs(y-level-.141)<.0012)).all(1)
        openings=np.zeros(len(a),dtype=bool)
        for i in range(7):
            u=(xz-C[i])@V[i]
            d=(xz-C[i])@N[i]
            if i!=3:
                openings|=(np.abs(u)<2.56).all(1)&(d>.035).all(1)&(d<.23).all(1)&(bottom>.85)&(top<3.35)
                continue
            front=(np.abs(u)<3.157).all(1)&(d>.065).all(1)&(d<1.346).all(1)&(bottom>.36)
            entry=front&((top<3.746)|((bottom>3.68)&(bottom<4.032))|
                         ((bottom>=4.032)&(top>4.28)&(d.max(1)<1.)&(d.min(1)>.56)))
            glyph=front&(abs(d-.909)<.007).all(1)
            entry|=glyph
            if glyph.any():lettering.append(a[glyph].copy())
        counts['stairs']+=int(steps.sum())
        counts['glass']+=int(openings.sum())
        counts['entrance']+=int(entry.sum())
        near[near]=steps|openings|entry
        return near
    s.edit({53,54},cut,'walk-sh-clinic-old-steps-and-lower-infill')
    assert counts==dict(stairs=252,glass=62,entrance=426),counts
    letters=np.concatenate(lettering)
    assert len(letters)==204
    return counts,letters


def _entrance(g,letters):
    g.begin('Shahe | clinic dark lobby and sign')
    f=_Bow(g,3)
    # Reuse the three original red characters, now below the centre louvre.
    f.block(0,3.612,.718,5.29,.637,.284,'#525b5b')
    f.block(0,3.611,.861,5.211,.574,.067,'#eeeee6')
    q=letters.astype(float).reshape(-1,3)
    u=(q[:,[0,2]]-C[3])@V[3]
    letters_x=np.where(u<-.36,-1,np.where(u>.4,1,0))
    offset=(u-.004-.787*letters_x)*.691+1.053*letters_x
    xz=C[3]+offset[:,None]*V[3]+.913*N[3]
    pts=np.c_[xz[:,0],3.613+(q[:,1]-4.055)*.624,xz[:,1]]
    g.raw(pts,np.arange(len(pts)).reshape(-1,3),'#922d38')
    # Narrow lintel over a recessed four-leaf entrance. Side lights and a
    # deeper ceiling continue to the existing stone piers.
    f.block(0,3.221,.528,5.578,.125,.928,'#5b615e')
    f.block(0,3.157,.446,5.363,.05,.831,'#82908c')
    for u in (-1.662,0.,1.662):
        f.block(u,3.122,.586,.215,.037,.131,'#ddd7bf')
    f.block(0,1.796,.028,5.515,2.771,.104,'#18212a')
    for sign in (-1,1):
        f.block(sign*2.72,1.825,.356,.168,2.784,.711,'#b5b8b6')
        f.block(sign*2.659,1.801,.385,.082,2.773,.622,'#75838a')
        f.block(sign*2.606,1.838,.175,.063,2.77,.19,'#4f575b')
    cuts=(-2.587,-1.96,-.98,0.,.98,1.96,2.587)
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        u,w=(a+b)*.5,b-a
        f.pane(u,2.864,.104,w-.03,.516,'pane:#50646c')
        f.pane(u,1.488,.099,w-.054,1.998,'pane:#233744' if j in (0,3,5) else 'pane:#2d424f')
        if 0<j<5:
            f.block(u,.559,.139,w-.036,.108,.066,'#7b807d')
            h=u+(.371 if j%2 else -.371)
            f.block(h,1.499,.286,.049,.569,.061,'#adb5b3')
            for y in (1.25,1.736):
                f.block(h,y,.218,.047,.037,.133,'#737f82')
    for i,u in enumerate(cuts):
        f.block(u,1.815,.145,.062 if i%2 else .051,2.67,.083,'#525d60')
    for y in (.482,2.545,3.094):
        f.block(0,y,.156,5.272,.083,.079,'#82898a')
    f.block(0,.462,.276,5.458,.052,.41,'#8c8b81')


def _lower(g):
    g.begin('Shahe | curved ground floor windows')
    for i in range(7):
        f=_Bow(g,i)
        for u in (-1.965,0.,1.965):
            f.block(u,9.143,.651,.145,.124,.092,'#4f5151')
        if i==3:continue
        # The bay to the right of the door is partly blank. Keep the actual
        # opening at its right-hand end instead of one wide blank rectangle.
        if i==4:
            f.block(-1.061,2.068,.142,3.073,3.226,.327,'#b9bdba')
            f.pane(-1.126,2.086,.331,2.767,1.877,'#d8dad6')
            for y in (1.077,3.099):
                f.block(-1.118,y,.34,2.922,.061,.084,'#afb3b0')
            windows=[(1.549,1.943)]
        else:
            windows=[(-1.365,2.037),(1.284,1.979)]
            f.block(-.023,2.082,.135,.611,3.26,.302,'#b7bcb8')
        f.block(0,.759,.157,5.395,.647,.35,'#aeb1ac')
        f.block(0,3.435,.152,5.409,.607,.361,'#adb1af')
        for u in (-1.72,-.578,.578,1.72):
            f.pane(u,.765,.346,.014,.56,'#969e9a')
            f.pane(u,3.473,.342,.014,.484,'#969e9a')
        for u,w in windows:
            f.pane(u,2.115,.071,w,2.098,'pane:#385260')
            for k in (-1,1):
                v=u+k*(w/2-.031)
                f.block(v,2.111,.122,.077,2.104,.153,'#a2adb0')
                f.block(v+k*.105,2.12,.181,.139,2.077,.32,'#a4aba9')
            f.block(u,2.094,.114,.065,2.075,.104,'#a8b3b5')
            f.block(u,2.597,.143,w,.061,.079,'#a7b0b2')
            f.block(u,1.077,.213,w+.135,.082,.381,'#d1d1ca')
            f.block(u,3.114,.21,w+.131,.066,.319,'#7c8889')


def _offset(distance):
    # Intersection of adjacent offsets, including the straight end returns.
    pts=[CURVE[0]+distance*N[0]]
    for i,p in enumerate(CURVE[1:-1]):
        pts.append(p+distance*(N[i]+N[i+1])/(1.+N[i]@N[i+1]))
    pts.append(CURVE[-1]+distance*N[-1])
    return np.array(pts)


def _stairs(g):
    g.begin('Shahe | mitred entrance steps')
    def strip(a,b,ya,yb,col):
        for i in range(7):
            pts=[(v[0],y,v[1]) for v,y in
                 ((a[i],ya),(a[i+1],ya),(b[i+1],yb),(b[i],yb))]
            g.quad(*pts,col)
    line=_offset(-.018)
    for d,h,bottom in ((2.488,.444,.293),(2.9,.293,.119)):
        a,b=_offset(d-.053),_offset(d)
        strip(line,a,h,h,'tile:#c6b8a7')
        strip(a,b,h,h,'#dbcebe')
        strip(b,b,h,h-.044,'#a69787')
        strip(b,b,h-.044,bottom,'#968778')
        for i in (0,7):
            g.quad(*[(v[0],y,v[1])for v,y in ((line[i],h),(b[i],h),
                    (b[i],bottom),(line[i],bottom))],'#a19181')
        line=b
    for i,(x,z) in enumerate(CURVE[:-1]):
        w=np.linalg.norm(CURVE[i+1]-CURVE[i])
        for u in (-w*.25,w*.25):
            f=_Bow(g,i)
            g.stroke(*f.p(u,.444,.71)[::2],*f.p(u,.444,2.411)[::2],.45,.012,'#a29587')
    return line


def _forecourt(s,edge):
    g=s.static
    g.begin('Shahe | eastern plaza from the bridge')
    # The corner at x=425.72 joins the existing walk under the canteen
    # bridge. Interlock the new paving slightly below the road kerb.
    plot=Polygon([(425.456,-53.55),(435.651,-53.55),(435.651,-45.91),*CURVE,
                  (465.47,-15.86),(473.35,-15.86),(473.35,-12.071),
                  (434.042,-12.071),(430.864,-13.563),(425.456,-13.563)])
    assert plot.is_valid
    g.poly(plot,.132,'tile:#c1b6a6',.16)
    apron=plot.difference(Polygon([*CURVE,*edge[::-1]])).buffer(-.089,join_style='mitre')
    # Broad bands run normal to the building. Narrow stones divide their
    # sand-coloured fields. Clip both sets at the same step outline.
    def band(u,v,d,e,w,y,col):
        points=[C[3]+U*V[3]+D*N[3]for U,D in ((u,d),(v,e))]
        p=LineString(points).buffer(w*.5,cap_style='flat').intersection(apron)
        for q in parts(p):
            if q.area>.001:g.poly(q,y,col)
    for u in np.arange(-34.66,34.7,6.302):
        band(u,u,-12.,36.,1.052,.143,'tile:#a0998e')
        for k in (-1,1):
            a=u+k*.549
            band(a,a,-12.,36.,.052,.147,'#8d867c')
    for u in np.arange(-33.86,33.9,1.5755):
        band(u,u,-12.,36.,.016,.151,'#998e81')
    for d in np.arange(-6.48,31.5,1.545):
        band(-37.,37.,d,d,.014,.155,'#ada293')
    # The small clipped bed is visible near the left edge in the handbook.
    g.box(429.3,.216,-27.32,2.561,.22,4.272,'#9a9588')
    g.box(429.3,.325,-27.32,2.46,.047,4.163,'#726957')
    g.box(429.3,.578,-27.32,2.299,.54,4.067,'#576d39')
    g.box(429.3,.834,-27.32,2.23,.089,3.98,'#768747')
    for i in range(2):
        for j in range(5):
            s.place('Privet',428.756+i*1.045,.754,-28.932+j*.797,angle=i*1.28+.686*j,scale=.874)
    s.protect(plot,'sh-clinic-front')
    return round(plot.area,2)


def catalog(byid,add,ref,pose):
    b=byid['PT202']
    b['facade']='沿食堂连桥南行，弧形外墙前是带灰色条带的浅色铺地。两级石阶在门前展开，白底红字门牌下是后退的玻璃门，右边留一片实墙和短窗。二层有七处金色百叶。'
    b['limits']+=' 门牌沿用手册照片里的“校医院”。广场边界、路边花池和台阶尺寸按照片与屋面位置估计。'


def build(s):
    if s.key!='shahe':return []
    counts,letters=_retire(s)
    _entrance(s.static,letters)
    _lower(s.static)
    area=_forecourt(s,_stairs(s.static))
    s.notes.append(dict(section='Shahe | clinic entrance and paving',evidence=FILE,retired=counts,
        apronArea=area,note='保留七处楼上百叶和弧形轮廓，沿用原三个字的笔画。外墙转角与台阶作近似处理。'))
    shots=[
      ('square','从铺地望向门诊部',[444.966,4.363,-25.394],[431.589,1.796,-12.762],40,1.42,'clinic',
       '门前有浅色石板和深色镶条，石阶随弧墙转折。二楼的悬挑百叶在门牌上方。'),
      ('front','门诊部弧面与两级台阶',[444.39,2.456,-24.788],[436.589,1.748,-17.965],42,1.41,'clinic',
       '两级石阶从各个窗间延续到入口。白色牌匾上的红字按手册照片保留。'),
      ('door','门诊部门楣和玻璃门',[444.761,2.354,-25.296],[440.491,1.977,-21.609],43,1.37,'clinic',
       '玻璃门在两根石柱之后，门边有较窄的固定窗。门扇分格和拉手的样式按照片近似。'),
      ('sill','弧墙下的短窗与浅色墙',[450.813,2.531,-20.827],[447.051,1.725,-15.563],45,1.46,'clinic',
       '门右侧有局部封闭墙面，靠另一旁开窄窗。上方可见金色百叶的底边。'),
      ('side','沿弧形窗台看连桥',[437.136,2.468,-39.052],[432.866,1.721,-24.771],52,1.39,'clinic',
       '门前多组短窗沿弧面布置，北端铺地接向东区食堂连桥。铺装连接位置参考俯视影像。'),
      ('turn','食堂与门诊部间的铺地',[437.682,1.226,-37.491],[419.123,24.091,-59.224],45,1.44,'aerial',
       '浅色地面沿连桥下方向南延伸至门诊部。台阶下的石材花色和西侧花池范围为估计。')]
    return [dict(id='PT202',title=name,code='refine-obs-walksh-'+code,target=p,eye=e,fov=fov,
        aspect=aspect,url=SRC[key]['url'],sourceTitle=SRC[key]['title'],description=desc)
        for code,name,p,e,fov,aspect,key,desc in shots]
