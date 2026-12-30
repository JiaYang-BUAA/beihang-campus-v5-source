"""External envelope and south forecourt, North District management building."""
from types import SimpleNamespace
import numpy as np
from shapely.geometry import box
from shapely.ops import unary_union
from sitekit import ROOT, read, Geometry
from refine_xy import Face
from walk_life import replace_detail, views, sheet
from sight_life import refs, stamp

FILE='evidence/sight-life2.json'
DATA=read(ROOT/FILE)
BID='XY-N-WY'
Z=-460.
W=18.654
H=9.73
LOW=4.357
RECESS=2.451
GROUND=.188
Y=.608
DOOR=(3.33,8.185)
METAL='#aeb4b7'
PANEL='#b7bbbd'
SEAM='#7d8281'
DARK='#4d5456'
SILL='#b5b2a8'
TRANSOM='#3c525a'
GLASS=('pane:#305560','pane:#36606a','pane:#37525e','pane:#395d64')


class _Old(Geometry):
    """Match only the two doors, roof lights and trim of the superseded box."""
    def raw(self,v,f,mat):
        x,y,z=np.asarray(v).T
        if min(x)>-.92 and max(x)<48.056 and min(z)>-475.51 and max(z)<-459.52 and min(y)>.03:
            super().raw(v,f,mat)


def _retire(s):
    from site_north_lane import kiosk
    old=_Old('xueyuan')
    kiosk(SimpleNamespace(static=old,place=lambda *a:None,protect=lambda *a:None))
    removed=replace_detail(s.static,old,1188)
    def cut(m,v,a,b,c):
        return ((a[:,0]>-.21)&(b[:,0]<47.2)&(a[:,2]>-475.21)&
                (b[:,2]<-459.79)&(a[:,1]>-.141))
    k=len(s.strip)
    s.edit({59},cut,'North property office | continuous two-storey glazing and roof')
    n=sum(x['removed'] for x in s.strip[k:])
    assert n==276,n
    return n,removed


def _skin(f,w,n,top=H,door=False):
    # The two upper bands are roughly twice the pitch of the lower courses.
    v=[-.16,1.223,2.229,3.247,4.259,5.274,7.505,top] if top==H else [-.16,1.196,2.248,3.296,top]
    for j,(a,b) in enumerate(zip(v,v[1:])):
        for i in range(n):
            p,q=i*w/n,(i+1)*w/n
            if door and b<=4.26:
                if p<DOOR[0]:sheet(f,p,min(q,DOOR[0]),a,b,.0,PANEL)
                if q>DOOR[1]:sheet(f,max(p,DOOR[1]),q,a,b,.0,PANEL)
            else:
                sheet(f,p,q,a,b,.0,PANEL if (i+3*j)%7 else '#b5babc')
            if i and (not door or b>4.26 or p<DOOR[0] or p>DOOR[1]):
                f.pane(p,(a+b)/2,.008,.023,b-a,SEAM)
        if j:
            for p,q in ([(0,DOOR[0]),(DOOR[1],w)] if door and a<4.259 else [(0,w)]):
                f.pane((p+q)/2,a,.017,q-p,.034 if j!=5 else .055,SEAM)
    if top==H:
        f.box(w/2,H-.017,.001,w,.063,.111,'#737b7d')
    for p,q in ([(0,DOOR[0]),(DOOR[1],w)] if door else [(0,w)]):
        f.pane((p+q)/2,.281,.024,q-p,.204,'#909492')


def _volumes(g):
    _skin(Face(g,0,-475.,-1,0),15.,17)
    _skin(Face(g,0,Z,0,1),W,19,door=True)
    _skin(Face(g,W,-475.,0,-1),W,19)
    _skin(Face(g,W,Z,1,0),15.,16)
    _skin(Face(g,47.,-475.,0,-1),47.-W,29,LOW)
    _skin(Face(g,47.,Z-RECESS,1,0),15.-RECESS,13,LOW)
    g.tile((0,-475.,W,Z),H,'#b5b7b4')
    g.tile((W,-475.,47.,Z-RECESS),LOW,'#bdc0bd')
    # Restrained roof plant. Only the tops are seen from the service road.
    g.box(3.888,H+.689,-465.283,5.121,1.395,3.944,'#afb5b9')
    g.box(3.888,H+1.421,-465.283,5.23,.081,4.049,'#838a8f')
    for k in range(1,4):
        g.box(1.322,H+.693,-467.242+k*.979,.036,1.401,.028,SEAM)
    for i in range(6):
        x=1.461
        z=-473.246+i*.948
        g.box(x,H+.382,z,1.357,.794,.883,'#e4e6de')
        g.box(x,H+.812,z,1.024,.107,.666,'#e9eee6')
        g.box(x-.689,H+.38,z,.028,.495,.626,'#c1c9c5')
    for k in range(3):
        g.box(11.778+k*2.207,H+.187,-463.943,1.959,.41,1.662,'#9da9ae')
        g.box(11.778+k*2.207,H+.405,-463.943,2.01,.061,1.714,'#c9d0ca')
    g.post(5.861,-466.276,H+1.393,H+1.742,.113,'#686f71')
    g.post(5.861,-466.276,H+1.714,H+1.787,.237,'#484f53')
    # Low flat strips on the lower roof, matching the aerial view. No
    # rooflight openings or access assumed on either part.
    for x in (25.71,39.62):
        g.box(x,LOW+.064,-468.975,11.68,.145,4.787,'#9aa4a5')
        for r in np.arange(-5.532,5.593,1.082):
            g.box(x+r,LOW+.154,-468.975,.041,.048,4.741,'#c3cac5')


def _door(g):
    f=Face(g,0,Z,0,1)
    a,b=DOOR
    m=(a+b)/2
    d=-.623
    for x in (a,b):
        f.fin(x,-.12,4.259,d,.0,'#828b8d')
    f.blade(m,4.259,d,.0,b-a,'#889395')
    f.pane(m,2.056,d,b-a,4.412,TRANSOM)
    # Shaded reveal, tall side lights and a white double leaf. Closed,
    # with no vestibule behind it.
    center=m-.318
    left,right=center-.912,center+.912
    edges=(a+.052,left-.493,left,center,right,right+.786,b-.056)
    for i,(u,v) in enumerate(zip(edges,edges[1:])):
        if i not in (2,3):
            f.pane((u+v)/2,(Y+2.862)/2,d+.021,v-u-.053,2.862-Y-.057,GLASS[i%4])
        f.pane((u+v)/2,3.529,d+.034,v-u-.053,1.244,'pane:#2f4657')
    for x in edges:
        f.box(x,2.413,d+.059,.063,3.697,.108,'#93a4a1')
    for y in (Y+.016,2.868,4.187):
        f.box(m,y,d+.077,b-a,.092,.116,'#9ea9a8')
    for i in (-1,1):
        x=center+i*.455
        f.box(x,1.716,d+.114,.899,2.232,.113,'#dfe2db')
        f.pane(x,1.726,d+.182,.703,1.997,GLASS[1+(i>0)])
        for y in (1.684,2.244):
            f.box(x,y,d+.201,.744,.052,.04,'#d1d8d3')
        x=center+i*.115
        f.bar((x,1.409,d+.273),(x,2.076,d+.273),.026,'#c7cac7')
        for y in (1.45,2.021):
            f.bar((x,y,d+.157),(x,y,d+.272),.019,'#b1b7b3')
    for x in (a+.721,b-.821):
        f.box(x,2.422,-.162,.611,3.695,.559,'#adb1b3')
        for y in (1.223,2.229,3.247):
            f.pane(x,y,.128,.614,.034,SEAM)
    f.box(m,4.339,.688,b-a+.292,.169,1.879,'#808687')
    f.box(m,4.426,.676,b-a+.335,.093,1.976,'#c2c4c1')
    for x in np.linspace(a+.107,b-.124,6):
        f.box(x,4.256,.68,.046,.065,1.842,'#646d70')


def _ramp(g):
    a,b=DOOR
    x0=b+.501
    x1=13.733
    z0,z1=-459.675,-458.258
    g.poly(box(a-.18,Z-.67,x0,z1),Y,'#c1bcb2',.465)
    for i in range(2):
        z=z1+i*.324
        height=Y-(i+1)*.14
        g.poly(box(a-.18,z,b+.136,z+.324),height,SILL,height-.157)
        g.tile((a-.177,z+.277,b+.13,z+.319),height+.006,'#deded6')
    g.tile((a-.177,z1-.053,b+.13,z1-.012),Y+.006,'#deded6')
    def height(x):
        return Y+(GROUND+.008-Y)*(x-x0)/(x1-x0)
    for z in (z0,z1):
        g.quad((x0,.162,z),(x1,.162,z),(x1,height(x1),z),(x0,Y,z),SILL)
        for offset in (.501,.885):
            g.pipe((x0,Y+offset,z),(x1,height(x1)+offset,z),.031,'#777f80',8)
            g.pipe((x0-.343,Y+offset,z),(x0,Y+offset,z),.031,'#9ca19f',8)
            g.pipe((x1,height(x1)+offset,z),(x1+.236,height(x1)+offset,z),.031,'#8d9597',8)
        for x in np.linspace(x0,x1,5):
            y=height(x)
            g.post(x,z,y-.047,y+.901,.035,'#858f91',8)
            g.post(x,z,y-.031,y+.067,.079,'#7a7a77',8)
        for x,y in ((x0-.343,Y),(x1+.236,height(x1))):
            g.post(x,z,y+.5,y+.895,.03,'#898f91',8)
    g.quad((x0,Y,z0),(x0,Y,z1),(x1,height(x1),z1),(x1,height(x1),z0),'#bcbcaf')
    for x in np.arange(x0+.237,x1-.064,.283):
        dx=.019
        g.quad((x,height(x)+.004,z0),(x,height(x)+.004,z1),
               (x+dx,height(x+dx)+.004,z1),(x+dx,height(x+dx)+.004,z0),'#a0a29b')


def _gallery(g):
    base=Face(g,0,Z-RECESS,0,1)
    front=Face(g,0,Z,0,1)
    start=W
    length=47.-W
    # Three shadowed bays under a continuous low beam.
    g.box((start+47)/2,LOW-.491,Z-RECESS*.5,length,.982,RECESS,'#a8aeb1')
    for i in range(1,29):
        front.pane(start+length*i/29,LOW-.486,.009,.021,.972,SEAM)
    for k in range(3):
        a,b=start+length*k/3,start+length*(k+1)/3
        base.pane((a+b)/2,1.621,0,b-a,3.572,TRANSOM)
        for i in range(7):
            x=a+(b-a)*(i+.5)/7
            base.pane(x,1.747,.011,(b-a)/7-.052,3.147,GLASS[(k+i)%4])
            for y in (1.527,1.823,2.31):
                base.pane(x,y,.026,(b-a)/7-.048,.087,'#9aaea8')
            base.box(a+(b-a)*i/7,1.826,.046,.051,3.174,.093,'#7c9094')
        for y in (.316,2.682,3.28):
            base.box((a+b)/2,y,.074,b-a-.017,.069,.109,'#98a6a6')
        p=b-.623
        front.box(p,1.724,-.659,1.246,3.407,1.318,'#b1b6b8')
        for y in (1.175,2.24,3.306):
            front.pane(p,y,.019,1.248,.024,SEAM)
            for side in (-1,1):
                front.fin(p+side*.631,y-.015,y+.015,-1.314,.0,SEAM)
        if k<2:
            # Thin rails beneath the glazed side of the sheltered strip.
            f=Face(g,(a+b)*.5,Z-1.395,0,1)
            for u in np.linspace(-3.4,3.4,7):
                f.bar((u,GROUND-.015,0),(u,1.145,0),.025,'#929b9c')
            for y in (.432,.768,1.129):
                f.bar((-3.4,y,0),(3.4,y,0),.023,'#abb5b4')
    g.poly(box(W,Z-RECESS,47.,Z+.013),GROUND+.011,'#a9abad',.353)


def _lamps(g):
    for x in (-1.341,14.849,31.227,47.74):
        z=-443.079
        g.post(x,z,GROUND-.023,GROUND+.065,.168,'#797c75')
        g.post(x,z,GROUND+.038,GROUND+.712,.095,'#515655',10)
        g.post(x,z,GROUND+.547,3.639,.051,'#4a504f',8)
        g.post(x,z,GROUND+.697,GROUND+.757,.122,'#535857',8)
        g.post(x,z,3.532,3.781,.091,'#6c7372',8)
        g.post(x,z,3.698,3.79,.184,'#aeb5ae',12)
        g.post(x,z,3.777,3.846,.327,'#555a5d',16)


def _apron(s):
    g=s.static
    g.begin('Property office | plaza, short ramp and disc lamps')
    front=box(-10.841,-459.999,60.391,-441.045)
    bulk=unary_union([front,box(-15.257,-476.748,-10.819,-454.181)])
    g.poly(bulk,GROUND,'tile:#babbb5',.369)
    g.poly(box(-10.837,-475.,-.016,-459.965),GROUND-.011,'tile:#b9bcb5',.328)
    # Fine running bond on the approach. Alternate the joints in adjacent
    # courses, and carry the warm inlaid strip through the corner.
    for j,z in enumerate(np.arange(-459.623,-441.556,.528)):
        g.flat(24.757,z,71.162,.014,GROUND+.003,'#a2a6a2')
        offset=.426*(j%2)
        for i,x in enumerate(np.arange(-10.416+offset,59.932,.866)):
            g.flat(x,z+.26,.014,.508,GROUND+.003,'#a5aaa6')
            if (37*i+61*j)%79==4:
                g.flat(x+.207,z+.248,.348,.22,GROUND+.006,'#b58d79')
    for z in (-454.794,-442.075):
        g.flat(24.742,z,71.163,.193,GROUND+.012,'#ae7c6b')
    for x in (-2.071,57.388):
        g.flat(x,-450.52,.214,18.914,GROUND+.016,'#ae7b68')
    z=-441.481
    for x in np.arange(1.827,58.,6.448):
        g.flat(x,z,1.24,.441,GROUND+.008,DARK)
        for k in np.arange(-.563,.612,.103):
            g.flat(x+k,z,.046,.418,GROUND+.014,'#879090')
    # The kerb ends at the lawn and leaves the two cross paths clear.
    g.poly(box(1.262,-441.209,60.373,-441.046),.269,'#babbb1',.092)
    _lamps(g)
    _ramp(g)
    s.protect(bulk,'Property office | paved south forecourt',.13)
    return bulk


def build(s):
    assert s.key=='xueyuan'
    n,old=_retire(s)
    g=s.static
    g.begin('Property office | stepped volume and folded metal skin')
    _volumes(g)
    _door(g)
    _gallery(g)
    field=_apron(s)
    s.notes.append(dict(section='Property office | step in roof, south door and forecourt',source=FILE,
                        retired=n,detail=old,apron=round(field.area,2)))
    return views(DATA,'sightlife2')


def catalog(byid,add,ref,pose):
    b=byid[BID]
    stamp(b,box(0,-475.,47.,Z))
    b.update(top=round(H+1.787,4),facade='西端为高起的浅灰色金属板实墙，南面门洞内是浅色双扇门。靠校园东路一侧是低檐方柱和向内退的玻璃墙。',
             roof='西高东低，西部屋顶可看到浅色箱体和一排白色小构件。',
             work='北区物业用房在学生 16 公寓北面，东侧近校园东路。沿绿篱外的铺地可看到南面入口。',
             limits=DATA['limits'],latestChange='按生活区全景重排西墙、南门、短坡道、低廊和 16 公寓北侧铺地。')
    refs(b,ref,'SIGHTLIFE2',DATA)
