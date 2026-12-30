"""Four directional floodlight arrays, the north clock and two infield ends."""
from math import atan2, cos, sin, pi, radians
import numpy as np
from sitekit import ROOT, read, Geometry
from refine_xy import Face
from site_sports import WHITE
from ground_life import _drinks, extend_entries
from walk_life import replace_detail, views

FILE='evidence/ground-life2.json'
DATA=read(ROOT/FILE)
AXES=DATA['anchors']['towerAxes']
SILVER='#b2bebe'
GREY='#78878a'
WIRE='#415c55'
TOWER='Track | inclined floodlights'


def _retire(s):
    def old(m,t,lo,hi,c):
        keep=np.zeros(len(t),dtype=bool)
        for x,z in AXES:
            keep|=(lo[:,0]>x-.32)&(hi[:,0]<x+.32)&(lo[:,2]>z-4)&(hi[:,2]<z+4)
        return keep&(lo[:,1]>.04)&(hi[:,1]<28.58)
    i=len(s.strip)
    s.edit({59},old,'Track | four blank light panels and poles')
    removed=sum(e['removed'] for e in s.strip[i:])
    assert removed==4*96,removed
    # Remove the two identical placeholder markings, retaining every lane,
    # label and drain. Only this campus uses the edited model.
    a=Geometry(s.key)
    a.begin('Athletics')
    for k in (-1,1):
        a.flat(0,k*68,24.2,2.75,.012,'#6897ab')
        for z in (-1.2,1.2):
            a.flat(0,k*68+z,24.2,.088,.021,WHITE)
        a.flat(14.86,k*68,5.65,2.66,.019,'#dfc99f')
    return removed+replace_detail(s.models['Athletics'],a,16)


def _lamp(g,x,y,heading,tilt):
    # Local +Z faces the infield. Lens and body share a pair of axes so
    # the lamp tilts about its own hinge instead of a common billboard.
    a,b=radians(heading),radians(tilt)
    right=np.array([cos(a),0.,-sin(a)])
    normal=np.array([sin(a)*cos(b),-sin(b),cos(a)*cos(b)])
    up=np.cross(normal,right)
    origin=np.array([x,y,.806])
    def p(dx,dy,d):
        return origin+right*dx+up*dy+normal*d
    def corners(w,h,d):
        return [p(i*w/2,j*h/2,d)for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    back=corners(.638,.317,-.17)
    rim=corners(.773,.446,.142)
    for j in range(4):
        g.quad(back[j-1],back[j],rim[j],rim[j-1],GREY if j!=3 else SILVER)
    g.quad(*back,'#59686c')
    g.quad(*rim,'#303d42')
    g.quad(*corners(.678,.352,.152),'#dee3d9')
    g.beam((x,y,.106),(x,y,.786),.067,.067,GREY)
    for side in (-1,1):
        g.beam((x+side*.387,y,.277),p(side*.385,0,0),.047,.043,SILVER)
    g.box(x,y,.277,.817,.053,.055,GREY)


def _tower(g):
    g.post(0,0,-.14,.186,.474,'#b7b6ab',10)
    g.post(0,0,.171,.269,.364,GREY,12)
    g.post(0,0,.248,24.749,.229,SILVER,12)
    for i in range(8):
        theta=i*pi/4
        g.post(.315*cos(theta),.315*sin(theta),.25,.32,.029,'#626f73',6)
    g.box(0,3.61,.279,.494,1.747,.285,'#c0bfb6')
    g.box(0,3.61,.437,.446,1.674,.033,'#d3d4ca')
    g.box(.14,3.62,.467,.026,.205,.042,GREY)
    for u in (-.169,.169):
        g.box(u,15.8,-.338,.039,17.802,.052,GREY)
    for y in np.linspace(7.03,24.548,50):
        g.box(0,y,-.336,.357,.036,.039,GREY)
    for y in (7.131,10.123,13.142,16.173,19.222,22.343,24.59):
        g.box(0,y,-.267,.36,.064,.155,GREY)
    for y in (9.403,15.964,22.638):
        for dy in (0,.589,1.181,1.753):
            g.box(0,y+dy,-.666,.601,.035,.036,GREY)
            for u in (-.293,.293):
                g.box(u,y+dy,-.484,.039,.038,.384,GREY)
            g.box(0,y+dy,-.301,.599,.036,.035,GREY)
        for u in (-.29,0,.29):
            g.box(u,y+.87,-.663,.038,1.806,.037,GREY)
    # Open service platform, two rails per row and four cross-braces.
    for d in (-.631,.567):
        g.box(0,24.697,d,4.443,.088,.093,GREY)
    for u in np.linspace(-2.165,2.165,15):
        g.box(u,24.714,-.03,.083,.089,1.235,SILVER)
    for u in (-1.423,1.423):
        g.beam((0,24.181,0),(u,24.664,0),.078,.077,GREY)
        g.box(u,26.403,.114,.094,3.434,.098,SILVER)
    for u in (-.478,.478):
        g.box(u,26.446,.113,.085,3.558,.086,SILVER)
    for j,y in enumerate((25.33,26.153,26.977,27.802)):
        g.box(0,y,.111,4.212,.083,.083,GREY)
        for k in range(-2,3):
            _lamp(g,k*.929,y,k*12.,(34,25,18,13)[j])
    g.post(0,.102,27.754,29.376,.026,SILVER,6)


def _clock(g,x,z):
    dark='#3d3733'
    g.box(x,.15,z,2.84,.341,2.72,'#af9177')
    g.box(x,.451,z,2.51,.27,2.436,'#a4856b')
    g.box(x,1.182,z,1.609,1.211,1.635,'#956946')
    g.box(x,3.565,z,1.528,3.582,1.53,'#d6c4a7')
    g.box(x,6.352,z,1.993,2.092,1.994,dark)
    g.box(x,7.448,z,2.083,.105,2.081,'#5d524b')
    for dx,dz in ((1,0),(0,1),(-1,0),(0,-1)):
        f=Face(g,x,z,dx,dz)
        f.pane(0,3.572,.772,1.371,3.314,'#e5d9c6')
        f.box(0,6.353,1.007,1.856,1.914,.047,'#bcb8ac')
        f.pane(0,6.353,1.034,1.759,1.817,'#faf8ec')
        def pos(a,r,d):
            return (sin(a)*r,6.354+cos(a)*r,d)
        for i in range(12):
            a=i*pi/6
            f.beam(pos(a,.596,1.046),pos(a,.76,1.046),.033,.069,dark)
        # Fixed hands, matching the early panorama. No live-time display.
        for a,r,d,w in [(2.47,.444,1.061,.079),(4.23,.631,1.079,.049)]:
            f.beam(pos(a,-.085,d),pos(a,r,d),.029,w,dark)
        f.bar((0,6.354,1.052),(0,6.354,1.126),.081,dark,10)


def _cage(g,x,z):
    g.disk(x,z,1.514,.075,'#bebdb3',32)
    g.arc(x,z,1.507,.083,.066,'#e3e3d6',n=32)
    # Opening towards the grass, carried on inclined exterior struts.
    angles=[43,78,112,146,180,214,248,282,317]
    p=[]
    for k,angle in enumerate(angles):
        a=radians(angle)
        u,v=sin(a),cos(a)
        X,Z=x+u*4.147,z+v*4.147
        p.append((X,Z))
        g.post(X,Z,.056,5.364,.064,WIRE,6)
        g.box(X,.199,Z,.441,.269,.398,'#9b9f92')
        g.beam((X,3.11,Z),(X+u*.947,.107,Z+v*.947),.066,.058,WIRE)
        g.box(X+u*.947,.134,Z+v*.947,.329,.139,.321,'#a0a499')
    for i,((u,v),(U,V)) in enumerate(zip(p,p[1:])):
        g.mesh(u,v,U,V,.19,5.165)
        for y in (.216,2.859,5.186):
            g.beam((u,y,v),(U,y,V),.054,.063,WIRE)


def _blue(g,x,z):
    g.box(x,.488,z,7.497,.884,3.885,'#275c93')
    # Shallow blue cover and an independent open tubular protector.
    section=[(-1.946,.92),(-1.766,1.194),(-1.519,1.347),(1.519,1.347),
             (1.766,1.194),(1.946,.92)]
    for (v,h),(V,H) in zip(section,section[1:]):
        g.quad((x-3.75,h,z+v),(x+3.75,h,z+v),(x+3.75,H,z+V),(x-3.75,H,z+V),'#378ac9')
    for side in (-1,1):
        X=x+side*3.75
        g.raw([(X,h,z+v) for v,h in section],[[0,i,i+1] for i in range(1,5)],'#286798')
    for u in (-4.363,-1.446,1.446,4.363):
        for d in (-2.198,2.198):
            g.post(x+u,z+d,.045,2.446,.046,WIRE,6)
            g.box(x+u,.178,z+d,.221,.248,.227,'#80898a')
        g.box(x+u,2.412,z,.064,.069,4.386,WIRE)
    for d in (-2.198,2.198):
        for y in (.311,1.977,2.428):
            g.box(x,y,z+d,8.781,.058,.059,WIRE)


def _south(g):
    # Keep the T and two distinct areas entirely inside the existing turn.
    x=-111.6
    g.tile([x-24.762,186.879,x+19.094,188.51],.077,'#638399')
    g.tile([x+19.094,185.617,x+23.358,189.76],.077,'#96978e')
    g.tile([x-1.707,188.51,x+1.707,212.645],.077,'#557c98')
    for k in (-1,1):
        g.raw([(x+k*u,.097,z) for u,z in [(3.896,191.529),(22.702,191.529),
            (20.785,195.622),(16.75,200.105),(11.46,204.199),(8.123,205.574)]],
            [[0,i,i+1] for i in range(1,5)],'#788b5d' if k==1 else '#738757')


def build(s):
    assert s.key=='xueyuan'
    n=_retire(s)
    s.kit(TOWER,_tower)
    for x,z in AXES:
        s.place(TOWER,x,0,z,atan2(x+111.6,133.2-z))
    g=s.static
    g.begin('Track | north field equipment and clock')
    a=DATA['anchors']
    _clock(g,*a['clock'])
    _blue(g,*a['cover'])
    _cage(g,*a['cage'])
    x,z=a['machine']
    g.box(x,.109,z,.966,.174,1.249,'#a4a49c')
    _drinks(g,x,z)
    g.begin('Track | south infield')
    _south(g)
    s.notes.append(dict(section='Track | four directional arrays and infield',
                         source=FILE,retired=n,towers=len(AXES),rows=4,columns=5))
    return views(DATA,'groundlife2')


def catalog(byid,add,ref,pose):
    b=extend_entries(byid,ref,pose,DATA,'groundlife2','GROUNDLIFE2','XY-SPORT')
    b['facade']+='四角各有一座投光灯塔，北端可见方钟、投掷护网和蓝色罩垫。'
    b['limits']+=DATA['limits']
    b['latestChange']='校正灯头阵列与检修台，区分南北两端的田赛设施和地面。'
    b['geometryUpdated']=True
    b['aliases']=list(dict.fromkeys([*b['aliases'],'体育场方钟','体育场灯塔','投掷护网']))
