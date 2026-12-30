"""Feng Ru in the Reading Garden. Outdoor bust, plinth and grey brick pad.

The cross sections follow the frontal portrait and two oblique photographs
of the public sculpture. The depth distribution, head profile at the rear,
grain, pavement extent and current hedge are estimates.
"""
from math import pi,cos,sin
import numpy as np
from scipy.interpolate import PchipInterpolator
from shapely.geometry import Polygon
from sitekit import ROOT,read,Geometry
from observed_art import Studio,orient
from field_venue import _subset
from walk_street import views,metadata

DATA=read(ROOT/'evidence/ground-feng.json')
X,Z=222.13,-260.16
Y=.409
ANGLE=-.4
CAP=2.135
SCALE=.00216
BRONZE='patina:#5a646c'
POLISH='patina:#737273'
EDGE='patina:#656665'
DARK='patina:#454a4c'
HAIR='patina:#45494d'


class Local(Studio):
    def __init__(self,s):
        super().__init__(s.static,'FENG',(X,0.,Z,ANGLE),'Feng Ru')

    def badge(self,text,y,z,width,col):
        sample=Geometry('xueyuan')
        sample.label(text,(0,y,z),width,col,'south')
        for color,groups in sample.parts.items():
            q=np.concatenate(groups).reshape(-1,3)
            self.raw(q,np.arange(len(q)).reshape(-1,3),color)

    def shape(self,w,d):
        pts=self.xyz([[a,0,b]for a,b in [(-w,-d),(w,-d),(w,d),(-w,d)]])
        return Polygon(pts[:,[0,2]])

    def drawing(self,x,y,depth):
        return np.array([SCALE*x,CAP+(531.-y)*SCALE,SCALE*depth])


def _cut(s):
    removed={59:0,65:0}
    def old(m,t,l,h,c):
        pick=_subset(l,h,220.781,223.48,.139,3.17,-261.416,-258.89)
        removed[m]+=int(pick.sum())
        return pick
    s.edit({59,65},old,'Feng Ru | former base buried by garden paving and simplified bust')
    assert removed=={59:165,65:3906},removed
    return removed


# Height in the local frontal drawing increases downwards. Width, projected
# cheek/forehead depth and rear cranium are constrained independently.
PROFILE=PchipInterpolator([48,53,65,80,102,125,151,174,189,209,230,251,264,275,281,284],[
    [3,6,-5],[29,33,-29],[55,57,-51],[68,74,-67],[77,83,-81],[79,86,-89],
    [78,85,-91],[76,85,-85],[74,82,-78],[70,82,-68],[68,84,-54],
    [62,81,-35],[51,77,-26],[33,69,-12],[19,58,8],[5,48,31]])


def _sculpt(x,y,front,back):
    # Rounded but broad planes across the cheekbones with separate brow,
    # orbit, lower lid, nose bridge, nostril, mouth and chin transitions.
    w=PROFILE(y)[...,0]
    t=np.clip(abs(x)/w,0,1)
    z=(front+back)*.5+(front-back)*.5*(1-t**2.57)**.462
    u=abs(x)
    def swell(a,b,c,d,h):
        return h*np.exp(-.5*(((u-a)/c)**2+((y-b)/d)**2))*(1-t**6)
    z+=swell(52,182,21,14,9.4)+swell(54,210,13,17,-5.83)+swell(32,231,7.,9,-3.18)
    z+=swell(35,152,18,12,-16.6)+swell(36,132,17.,7.2,9.5)
    z+=swell(28,167,17,4.8,3.95)+swell(53,151,13.,16,3.7)
    z+=swell(0,166,8.7,24,15.5)+swell(0,142,10.5,13,4)
    z+=swell(0,188,10,8,20)+swell(13.2,193,6.35,5.34,16.3)
    z+=swell(9.1,199,6.8,2.73,-6.6)+swell(0,206,3.87,5,-1.8)
    z+=swell(0,217,26,12,6.2)+swell(0,223,19.5,3.67,5.3)+swell(0,229,18,2.3,-3.8)
    z+=swell(0,233,19,3.93,6.6)+swell(0,244,18,4.,-4.2)+swell(0,260,26,9.6,9.8)
    z+=swell(0,196,3.87,4.17,7.4)
    return z


def _head(g):
    g.host.begin('Feng Ru | cast portrait and swept hair')
    P=g.drawing
    # More rings around the eyes, nose and lips than at the back.
    ys=np.unique(np.r_[np.linspace(48,119,13),np.arange(120,171,3),np.arange(171,249,2.5),
                       np.linspace(250,284,9)])
    az=np.r_[np.linspace(-pi/2,pi/2,61),np.linspace(pi/2,1.5*pi,24)[1:-1]]
    W,F,R=PROFILE(ys).T
    u=W[:,None]*np.sin(az)
    y=np.broadcast_to(ys[:,None],u.shape)
    z=np.where(np.cos(az)[None,:]>=0,_sculpt(u,y,F[:,None],R[:,None]),
               (F+R)[:,None]*.5+(F-R)[:,None]*.5*np.cos(az))
    # Keep the forehead's side part and swept crown gently asymmetric.
    hairline=78+8*np.sin(az)+66*np.abs(np.sin(az))**6+np.where(np.cos(az)<0,56*(-np.cos(az)),0)
    lift=np.clip((hairline[None,:]-y)*.116,0,1)
    u+=4.13*lift*np.sin(az)-4.68*np.exp(-((y-70)/20)**2)
    z+=4.15*lift*np.cos(az)
    y=y-2.2*lift
    grid=np.stack([u,531-y,z],axis=-1)*SCALE+[0,CAP,0]
    # Split exactly along the hairline, without floating cap geometry.
    h,w=u.shape
    ix=np.arange((h-1)*w).reshape(h-1,w)
    j=np.roll(ix,-1,axis=1)
    mask=(lift[:-1]+lift[1:])>.97
    tri=np.stack([ix,ix+w,j+w,ix,j+w,j],axis=-1)
    for chosen,col in ((mask,HAIR),(~mask,BRONZE)):
        g.raw(grid.reshape(-1,3),tri[chosen].reshape(-1,3),col)
    for i in (0,-1):
        g.raw(grid[i],[[0,k,k+1]for k in range(1,w-1)],HAIR if not i else BRONZE)
    def depth(x,y):
        _,f,b=PROFILE(y)
        return float(_sculpt(np.array(float(x)),np.array(float(y)),f,b))
    def detail(points,r,col,offset=.85,n=7):
        q=[P(x,y,depth(x,y)+offset)for x,y in points]
        g.band(q,r*SCALE,r*SCALE*.774,col,sides=n)
    for sign in (-1,1):
        # Eyebrows and the rim of each eyelid sit against the relief, with
        # an inset dark iris. There is no separate white eyeball material.
        xx=[sign*t for t in (16,21,28,35,42,48,53)]
        detail(list(zip(xx,[135,132,129,127,127,129,132])),2.23,DARK)
        detail(list(zip(xx,[138,134,132,131,131,132,135])),1.136,EDGE)
        g.round(P(35*sign,153,75.563),(.031,.0144,.0122),DARK,15,8)
        g.round(P(sign*35,152.31,81.57),(.0097,.0108,.0061),'patina:#222c2e',12,7)
        for lid,shade in (([156,152,148,146,147,150,155],EDGE),([156,158,160,160,159,157,155],BRONZE)):
            q=[P(x,y,max(77.8-abs(abs(x)-35)*.198,depth(x,y)+1.8))for x,y in zip(xx,lid)]
            g.band(q,np.array([1,1.85,2.15,2.5,2.24,1.7,1])*SCALE,2.1*SCALE,shade,sides=8)
        # Ear, tragus, recessed concha, ala and slight turn of the mouth.
        g.round(P(76*sign,185,1),(.0271,.054,.0182),BRONZE,12,9)
        g.round(P(77*sign,182,8.011),(.0124,.0331,.0058),DARK,11,7)
        ear=[(73,166,10),(84,161,4),(88,171,5),(86,182,9),(80,198,10),(76,204,6)]
        g.band([P(a*sign,b,c)for a,b,c in ear],.0058,.0057,EDGE,sides=8)
        g.round(P(11.22*sign,197.3,depth(11.22,197.3)+1.23),(.0118,.0054,.0051),DARK,10,6)
        detail([(20*sign,197),(25*sign,204),(30*sign,213),(35*sign,224)],.799,BRONZE,.17)
    detail([(-34,230),(-23,227.6),(-12,226.),(-4,227),(0,227.9),(4,227),
            (12,226),(22,226.6),(33,230)],1.651,DARK,1.127)
    # A few fine grooves under the swept hair, following its volume.
    for k in range(4):
        idx=np.arange(10+3*k,51-k)
        t=az[idx]
        yy=55+8.527*k+(.414+.4*k)*np.sin(t)+np.abs(t-.33)**2*(13.-k*1.15)
        profile=PROFILE(yy);xx=profile[:,0]*np.sin(t)
        pat=[]
        for xq,yq,a in zip(xx,yy,t):
            if yq>76+8*sin(a)+64*abs(sin(a))**6:continue
            pat.append(P(xq+4.12*sin(a)-4.68*np.exp(-((yq-70)/20)**2),yq-2.2,depth(xq,yq)+4.08*cos(a)))
        if len(pat)>2:g.band(pat,.00234,.00252,'patina:#5c6468',sides=5)


def _coat(g):
    g.host.begin('Feng Ru | lapels, collar, knot and shoulders')
    P=g.drawing
    # Front shoulder spreads out just below the narrow turned collar.
    # The backward taper is also visible from the avenue.
    def loft(profile,col,steps=36):
        rings=[]
        for y,w,r,d in profile:
            ring=[]
            for a in np.arange(steps)*2*pi/steps:
                value=cos(a);s=sin(a)
                ring.append(P(w*np.sign(s)*abs(s)**.831,y,d+r*np.sign(value)*abs(value)**.665))
            rings.append(ring)
        g.surface(rings,col,True,True)
        for k in (0,-1):g.raw(rings[k],[[0,j,j+1]for j in range(1,steps-1)],col)
    loft([(229,58,64,-4),(246,56,65,-4),(267,52,62,-1),(284,53,60,0),
          (311,67,66,1),(353,76,63,1)],BRONZE)
    loft([(293,61,65,0),(306,72,64,1),(324,102,64,-2),(340,151,67,-5),(359,199,69,-6),
          (382,186,68,-6),(407,158,66,-4),(449,129,65,-3),(483,110,61,-2),(524,91,54,-2),
          (532,87,53,-2)],BRONZE,44)
    def shape(points,z,d,col):
        ring=Polygon([(SCALE*x,CAP+(531.-y)*SCALE)for x,y in points])
        g.relief(ring,z*SCALE,d*SCALE,col,DARK)
    for sign in (-1,1):
        # Edges are cut as thin relief and continue into the jacket.
        def side(points,z,d,col):
            shape([(sign*x,y)for x,y in points],z,d,col)
        side([(6,319),(45,301),(58,282),(70,309),(44,357),(35,347)],73,28,EDGE)
        side([(0,326),(9,320),(28,331),(42,352),(23,360)],72,12,DARK)
        side([(46,337),(13,365),(19,405),(0,478),(35,432),(56,366)],68,27,EDGE)
        side([(65,295),(92,315),(118,354),(84,345),(116,374),
              (81,412),(54,450),(17,507),(28,441),(47,362),(57,334)],68.6,37,EDGE)
        line=[(116,375),(91,403),(66,436),(37,478),(20,503)]
        g.band([P(sign*x,y,69.34)for x,y in line],.00245,.001978,'patina:#4b5055',sides=6)
        g.band([P(sign*x,y,69.53)for x,y in [(84,345),(95,347),(112,352)]],.00231,.00235,DARK,sides=7)
        g.band([P(sign*x,y,69.4)for x,y in [(56,331),(45,372),(29,433),(17,489)]],.00242,.0026,BRONZE,sides=6)
    shape([(-27,341),(0,324),(26,340),(11,361),(-11,361)],78,18,BRONZE)
    shape([(-11,363),(11,363),(23,416),(0,431),(-22,416)],72,13,BRONZE)
    g.band([P(x,y,73)for x,y in [(-32,410),(-20,417),(-6,421),(10,421),(25,416)]],.0025,.003,EDGE,sides=7)
    g.round(P(-13.6,444,66),(.0093,.0091,.0081),POLISH,9,5)
    g.box(0,CAP+.005,0,.405,.026,.264,DARK)


def _base(s,g):
    g.host.begin('Feng Ru | pink stone, name and brick pad')
    # The 2017 photographs show grey rectangular setts and two seats beside
    # the hedge. Limit the paving change to the immediate base. The rest of
    # the garden retains the later red paths.
    w,d=2.741,2.304
    pad=g.shape(w,d)
    g.host.poly(pad,Y,'tile:#a7a39e',.148)
    for k in range(-5,6):
        g.flat(0,k*.395,w*2-.059,.015,Y+.005,'#777775')
        for j in range(-3,4):
            x=.752*j+.368*(k%2)
            g.flat(x,k*.395+.196,.012,.373,Y+.006,'#7e7f7b')
    for sign in (-1,1):
        g.flat(0,sign*(d-.064),w*2,.128,Y+.013,'#c3b8a7')
        g.flat(sign*(w-.062),0,.124,d*2-.265,Y+.014,'#c3b8a7')
    # A pale polished stone face and a narrower two-stage cap.
    stone='stone:#bc9282'
    g.box(0,Y+.056,0,1.231,.147,1.147,'stone:#b38e7a')
    g.box(0,1.244,0,.963,1.468,.862,stone)
    g.box(0,1.989,0,.947,.038,.849,'stone:#c5a091')
    g.box(0,2.062,0,.804,.145,.777,'stone:#b98f7b')
    g.badge('冯  如',1.507,.438,.396,'patina:#dbb275')
    # Small mineral flecks on the polished stone. Use geometry for the small
    # fraction of the plinth seen at close range.
    rng=np.random.default_rng(8310)
    for i in range(873):
        u=rng.uniform(-.474,.474);y=rng.uniform(.56,1.972)
        if abs(u)<.226 and abs(y-1.507)<.122:continue
        k=(i*3+i//7)%5
        r=.0019+rng.uniform(.0001,.00341)
        g.raw([(u-r,y-r*.38,.432),(u+r*.06,y+r*.917,.432),(u+r,y,.432)],
              [[0,2,1]],['#93705f','#c9a896','#ac7f6e','#b69383','#ddbeb1'][k])
    # Lower hedge and backless stone seats frame the memorial. The path to
    # the red garden loop remains open on either side.
    for q in (-1,1):
        g.box(q*1.791,Y+.402,-1.546,1.233,.106,.444,'stone:#bcb8ad')
        for i in (-1,1):
            g.box(q*1.791+.411*i,Y+.191,-1.546,.205,.379,.357,'stone:#a6a093')
    for j in range(12):
        x,y,z=g.xyz([.504*(j-5.5),.35,-2.717])
        s.place('Privet',x,y,z,j*2.092,1.309+.216*sin(j*1.86))
    s.protect(pad,'Feng Ru | stone pad and plinth')


def build(s):
    assert s.key=='xueyuan'
    n=_cut(s)
    g=Local(s)
    _base(s,g)
    _coat(g)
    _head(g)
    s.notes.append(dict(section='Feng Ru | bust, stone and grey setts',
                   retired=n,source='evidence/ground-feng.json'))
    return views(DATA,'groundfeng')


def catalog(byid,add,ref,pose):
    b=byid['XY-FENG']
    desc='粉色石座上刻着金色的“冯如”二字。铜像梳侧分短发，西装翻领在领带两侧展开。'
    limit='头像与衣领按公开雕塑正面及斜照近似，侧后轮廓未见完整资料。沿用园中原点位，铺砖范围和树篱按比例估计。'
    pts=np.array([[a,0,b]for a,b in [(-.617,-.574),(.617,-.574),(.617,.574),(-.617,.574)]])@orient(ANGLE)
    metadata(b,Polygon(pts[:,[0,2]]+[X,Z]),3.183,desc,limit,['冯如铜像','冯如半身像','中国航空之父'],
             work=desc,latestChange='校正半身像、粉色石座和灰砖铺地。',review=desc+limit)
    for key,src in DATA['sources'].items():
        code='GROUND.FENG.'+key.upper()
        ref(code,src['title'],src['url'],src['note'],src['date'])
        b['sourceIds']=[code,*(i for i in b['sourceIds']if not i.startswith('SITE.XY.OBS-GROUNDFENG-'))]
