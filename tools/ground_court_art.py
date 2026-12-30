"""Small cast garden monument at the lower level of New Main.

The photograph fixes the relative silhouette. Position in the northeast
court follows the handrail return, column and bridge; it is approximate.
The plinth and planting are part of the same garden study.
"""
from math import cos,sin,pi
import numpy as np
from scipy.interpolate import PchipInterpolator,CubicSpline
from sitekit import ROOT,read
from observed_art import Studio
from walk_street import views

DATA=read(ROOT/'evidence/ground-court-art.json')
ID='XY-FLIGHT-ART'
X,Y,Z=434.6,.368,114.58
AZ=-1.755
METAL='patina:#526840'
TOP='patina:#7f895e'
DARK='patina:#38482e'
RIM='glint:#919a68'


def _stem(g):
    # Oval metal drum and two tapering feet ending in a narrow arch.
    g.box(0,.115,0,.951,.289,.583,'stone:#6d7567')
    g.box(0,.262,0,.964,.039,.59,'stone:#888f78')
    for h,w,d in [(.208,.211,.126),(.21,.199,.112)]:
        g.box(0,h,.311 if w>.2 else .325,w,d,.019,'#8f8254'if w>.2 else '#645b3b')
    # A small metal plate is visible; no legible donor names in this view.
    for sign in (-1,1):
        for y in (.171,.246):g.round((.073*sign,y,.337),(.004,.004,.004),RIM,6,3)
    ellipse=lambda r,h,z:[(r*cos(a),h,z*sin(a))for a in np.arange(40)*pi/20]
    body=[ellipse(.329,.273,.219),ellipse(.337,.29,.222),ellipse(.333,.438,.212),
          ellipse(.321,.454,.202)]
    g.surface(body,TOP,True)
    g.raw(body[-1],[[0,j+1,j]for j in range(1,39)],TOP)
    def arc(points,rx,rz,n=23,c=METAL,ends=14):
        t=np.linspace(0,1,n);k=np.linspace(0,1,len(points))
        points=CubicSpline(k,points,bc_type='natural')(t)
        g.band(points,PchipInterpolator(k,rx)(t),PchipInterpolator(k,rz)(t),c,sides=ends)
    arc([(-.177,.446,0),(-.106,.506,.009),(.012,.68,.019),(.067,.941,.016),
         (.048,1.124,-.015),(-.002,1.303,-.011)],
        [.018,.053,.094,.124,.149,.181],[.035,.068,.096,.093,.114,.132])
    arc([(.137,.448,-.02),(.152,.495,-.017),(.145,.622,-.007),(.14,.741,-.006),
         (.102,.879,.004)],[.024,.038,.048,.058,.077],[.027,.045,.054,.062,.091])
    # Two tiers to either side. The reverse has real depth and returning tips.
    for sign in (-1,1):
        for k in range(2):
            v=.872+.16*k;u=.683-.063*k
            arc([(.046,v,0),(sign*.169,v-.022,-.02),(sign*u*.664,v-.006,-.07),
                 (sign*u*.933,v+.053,-.112),(sign*u,v+.121,-.109)],
                [.048,.078,.072,.046,.008],[.036,.096,.105,.062,.012],19)
            arc([(.041,v+.037,.018),(sign*.183,v+.046,.042),(sign*u*.611,v+.051,.017),
                  (sign*u*.88,v+.079,-.071),(sign*u*.969,v+.107,-.106)],
                [.015,.018,.013,.012,.004],[.015,.015,.014,.011,.006],17,TOP,7)
    for y in (.905,1.008):
        g.band([(-.012,y,.117),(.044,y+.009,.126),(.114,y,.107)],.009,.009,TOP,sides=8)
    for u in (-.012,.114):g.pipe((u,.905,.108),(u,1.008,.112),.007,TOP,6)


def _groundcover(g):
    rng=np.random.default_rng(1971)
    tones=['#5f8543','#64804c','#405e36','#4b743c','#77934d']
    for i in range(470):
        u=rng.uniform(-1.97,2.2);d=rng.uniform(-1.592,1.532)
        edge=(u/2.093)**2+(d/1.487)**2
        if edge>rng.uniform(.813,1.094) or (abs(u)<.509 and abs(d)<.338):continue
        y=.129-.069*edge+rng.uniform(-.026,.026)
        if i%3==0:g.orb(u,.046,d,.261,max(y*.739,.074),.225,'carved:#466b39',7,3)
        for j in range(6):
            a=rng.uniform(0,2*pi)
            x,z=cos(a),sin(a);r=rng.uniform(.087,.148)
            g.quad((u,.027,d),(u+x*r*.587+z*.037,y*.877,d+z*r*.587-x*.037),
                   (u+x*r,y+.027,d+z*r),(u+x*r*.566-z*.035,y*.78,d+z*r*.566+x*.035),tones[(i*2+j)%5])


def _cast(g):
    # Irregular lobes follow the raised edges on the copper ornament.
    ring=np.arange(48)*pi/24
    section=np.array([[1.21,.075,.069],[1.241,.186,.128],[1.297,.313,.194],
           [1.349,.427,.237],[1.416,.5,.267],[1.507,.525,.291],
           [1.595,.472,.267],[1.695,.331,.21],[1.769,.189,.126],[1.797,.013,.019]])
    profile=PchipInterpolator(section[:,0],section[:,1:])
    ys=np.linspace(1.21,1.797,29)
    def p(a,h,offset=0):
        r,d=profile(h);x=sin(a)*(r+offset)
        H=h-.035*x+.021*cos(3*a)*np.exp(-((h-1.39)/.077)**2)
        return np.array([x-.034,H,.013+cos(a)*(d+offset)])
    grid=[[p(a,y)for a in ring]for y in ys]
    g.surface(grid,METAL,True)
    g.raw(grid[-1],[[0,i,i+1]for i in range(1,47)],METAL)
    for sign in (-1,1):
        a=sign*1.025
        if sign>0:a+=.033
        def roll(t,r,forward):
            return p(a+.337*r*cos(t),1.591+.067*r*sin(t),forward)
        g.surface([[roll(t,r,d)for t in ring[:]]for r,d in ((1.1,-.019),(.96,.015),(.84,.024),
                                                            (.711,.028),(.51,.015),(.201,.014),(.014,.026))],TOP,True)
        g.round(p(a,1.593,.022),(.034,.031,.031),METAL,11,7)
        arc=np.linspace(-.015,1.135,16)
        g.band([p(sign*(.027+.393*t),1.457+.064*t*t,.005)for t in arc],
               .006+.008*np.sin(arc*pi),.011,TOP,sides=9)
        stem=[(.151*sign,1.732,-.006),(.208*sign,1.842,-.016),(.269*sign,1.908,-.027),
              (.363*sign,1.937,-.047)]
        g.band(CubicSpline(np.linspace(0,1,4),stem)(np.linspace(0,1,14)),.009,.009,TOP,sides=7)
        g.round(stem[-1],(.023,.019,.019),RIM,9,5)


def build(s):
    assert s.key=='xueyuan'
    g=Studio(s.static,'COURT-ART',(X,Y,Z,AZ),'New Main garden | casting, oval base and ground cover')
    _stem(g);_cast(g)
    _groundcover(g)
    # The trees in the photo stand beyond the plinth, on the grass.
    for x,z,a,sc in ((430.97,115.837,.392,1.243),(428.017,111.144,1.886,1.23),
                      (435.891,111.992,.633,1.157)):
        s.place('Way tree',x,Y,z,a,sc)
    s.notes.append(dict(section='New Main | garden exhibition by the low court',
                   source='evidence/ground-court-art.json',placement='estimated'))
    return views(DATA,'groundcourtart')


def catalog(byid,add,ref,pose):
    codes=[]
    for k,src in DATA['sources'].items():
        sid='GROUND.COURTART.'+k.upper()
        ref(sid,src['title'],src['url'],src['note'],src['date'])
        codes.append(sid)
    v=DATA['views'][0]
    b=add(ID,'飞翔宝宝雕塑（位置推定）',[X-.414,Z-.539,X+.414,Z+.539],
        v['target'],v['eye'],v['fov'],'新主楼下层庭院。东北侧为照片构件比对后的推定位置。',
        '第十一届“挑战杯”吉祥物雕塑。墨绿色金属表面，椭圆座下有一层矩形石台。',
        codes,aliases=['飞翔宝宝','挑战杯雕塑','新主楼花园雕塑','挑战杯吉祥物','蜻蜓雕塑'],
        kind='art',limits='照片只确认在新主楼。依据圆柱、金属网栏及梯段推定在东北庭院。具体位置、朝向、背面和现状未核实。',top=2.324,level='direct')
    b.update(status='位置推定',stage='地标',geometryUpdated=True,placement='新主楼，具体位置待核')
