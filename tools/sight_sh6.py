"""West dining hall. Measured against public photographs in projection only."""
import json
from math import pi,sin,cos
from pathlib import Path
import numpy as np
from shapely import Polygon,Point,box
from refine_sh import _Face
from final_sh import PAVING

FILE='evidence/sight-sh6.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
SHRUB='West campus | spreading shrub'
PRIVET='West campus | lime hedge'


def views(number,src,poses):
    return [dict(id=bid,title=title,code='refine-obs-sightsh'+str(number)+'-'+slug,
                 target=target,eye=eye,fov=fov,aspect=1.452,url=src[key]['url'],
                 sourceTitle=src[key]['title'],description=detail)
            for bid,title,slug,target,eye,fov,key,detail in poses]


def _privet(g):
    for j in range(6):
        a=j*pi/3
        x,z=cos(a)*.216,sin(a)*.192
        g.orb(x,.213+.024*sin(j),z,.226,.236,.222,
              ('#869e3f','#8fa544','#859936','#84983b','#869f46','#769138')[j],5,4)
    g.orb(0,.319,0,.334,.182,.278,'#98ac40',6,4)
    for j in range(28):
        a=j*2.401
        x,z=cos(a)*(.314-.061*cos(7*a)),sin(a)*(.318-.073*sin(9*a))
        y=.383+.071*sin(17*a)
        g.quad((x,y,z),(x+.066,y+.032,z-.042),(x+.097,y+.092,z+.023),
               (x+.039,y+.044,z+.036),('#a8b950','#9cb138','#819b2b')[j%3])


def _shrub(g):
    for j in range(7):
        a=j*2.398
        x,z=cos(a)*(.258+.132*(j%2)),sin(a)*(.262+.12*(j%2))
        y=.897+.314*(j%3)/2+.102*cos(4*a)
        g.pipe((.09*x,-.019,.06*z),(x,y,z),.014,'#73583b',5)
        for k in range(2):
            h=y-.317*k
            xx=x*(1-.17*k)
            zz=z*(1-.18*k)
            g.orb(xx,h,zz,.191+.038*cos(a),.178,.19,
                  ('#608542','#7b9646','#749441','#849842')[(j+2*k)%4],5,4)
            for p in range(6):
                b=p*pi/3+.19*j+.302*k
                u,v=cos(b)*.267,sin(b)*.25
                g.quad((xx,h+.062,zz),(xx+.61*u+.235*v,h+.146,zz+.61*v-.235*u),
                       (xx+u,h+.154+.106*cos(p),zz+v),
                       (xx+.61*u-.235*v,h+.146,zz+.61*v+.235*u),
                       ('#86a747','#74953b','#87a155','#6c8f3c','#9ab74e','#8aa947')[p])


def register(s):
    s.kit(PRIVET,_privet)
    s.kit(SHRUB,_shrub)


def border(s,patch,y,spacing=.62,tall=(),seed=62):
    rng=np.random.default_rng(seed)
    g=s.static
    g.poly(patch,y+.043,'#917256',.051)
    inside=patch.buffer(-.175,quad_segs=3)
    x,z,X,Z=patch.bounds
    n=max(1,round((X-x)/spacing))
    m=max(1,round((Z-z)/spacing))
    for i in range(n):
        for j in range(m):
            u=x+(i+.5)*(X-x)/n+.061*rng.normal()
            v=z+(j+.5)*(Z-z)/m+.061*rng.normal()
            if inside.contains(Point(u,v)):
                s.place(PRIVET,u,y+.037,v,float(rng.uniform(0,2*pi)),float(rng.uniform(.947,1.134)))
    for i,(u,v) in enumerate(tall):
        assert patch.contains(Point(u,v))
        s.place(SHRUB,u,y+.043,v,i*2.312+seed,float(rng.uniform(.884,1.113)))


def _entrance(s):
    g=s.static
    g.begin('Shahe | west canteen approach')
    # The northern and southern railings belong to different open courts.
    # The walkway flares out under the canopy on the side of the plaza.
    core=box(-334.35,-273.683,-316.22,-266.747)
    end=box(-316.22,-279.62,-309.719,-260.90)
    p=core.union(end)
    g.poly(p,PAVING+.012,'#b2a39a',.018)
    rng=np.random.default_rng(771)
    tint=('#c6b8aa','#c1b4a9','#c8bbaf','#c9bfb4','#c9bcaf')
    for i in range(26):
        x=-334.27+.948*i
        for j in range(8 if i<19 else 20):
            z=-273.882+.921*j if i<19 else -279.41+.921*j
            tile=box(x,z,min(x+.935,-309.738),z+.906).intersection(p)
            if tile.area>.03:g.poly(tile,PAVING+.019,tint[int(rng.integers(5))])
    for side in (-1,1):
        z=-270.215
        if side==1:
            edge=[(-333.50,z+1.671),(-331.808,z+1.49),(-320.396,z+1.49),
                  (-316.563,z+3.006),(-316.55,z+3.421),(-333.46,z+3.421)]
        else:
            edge=[(-333.50,z-1.671),(-331.808,z-1.49),(-317.763,z-1.49),
                  (-316.46,z-1.747),(-316.46,z-3.421),(-333.46,z-3.421)]
        patch=Polygon(edge).buffer(-.362,join_style=2).buffer(.362,quad_segs=5)
        border(s,patch,.174,.585,[(u,z+side*(2.48+.148*sin(j)))for j,u in enumerate(
            (-332.628,-330.814,-327.897,-325.876,-324.717,-322.437,-320.571))],67+side)
    for edges,points in [
        ([(-316.02,-294.85),(-313.15,-294.53),(-313.39,-289.58),(-311.63,-286.08),
          (-312.68,-281.71),(-315.631,-279.543)], [(-314.394,-288.82),(-313.724,-284.34)]),
        ([(-316.03,-260.087),(-312.751,-256.48),(-315.702,-246.46)], [(-314.196,-255.455)])]:
        border(s,Polygon(edges).buffer(-.386,join_style=2).buffer(.386,quad_segs=5),PAVING,.618,points,71)
    # Pale metal top rail and cap brackets over the green glass.
    for z in (-273.78,-266.65):
        g.pipe((-333.019,1.268,z),(-316.259,1.268,z),.029,'#a1a99e',7)
        for i in range(10):
            x=-332.99+i*1.851
            g.box(x,1.213,z,.042,.084,.11,'#9ba39b')

def _upper(s):
    g=s.static
    g.begin('Shahe | west canteen curtain wall')
    # Match the 19 original bays. The intermediate dark bars and pale
    # projecting blades were missing from this elevation alone.
    f=_Face(g,-311.319,0,'west')
    for i,u in enumerate(np.linspace(-285.125,-246.216,20)):
        f.block(u,12.526,.359,.161,6.596,.637,'#dfdbce')
        f.pane(u,12.526,.686,.152,6.587,'#f0e8d8')
        for h in (10.83,12.482,14.192):
            f.pane(u,h,.697,.151,.021,'#9d9d90')
        if i==19:continue
        # Tint changes only slightly between panels, with a cooler top
        # reflection. No image of the opposite buildings is printed on it.
        for j in (0,1):
            a=u+.512+j*1.024
            colors=(('#547883','#607e88','#567986'),('#507f99','#568498','#52839a'),
                    ('#497fa2','#4d80a4','#5388ab'),('#356e99','#427aa2','#447da2'))
            for k,(lo,hi) in enumerate(((9.295,11.025),(11.075,12.509),(12.577,14.059),(14.126,15.738))):
                f.pane(a,(lo+hi)/2,.059,.948,hi-lo,'pane:'+colors[k][(i+j+k)%3])
        f.block(u+1.024,12.503,.089,.061,6.526,.081,'#222f35')
    for h in (9.818,11.05,12.544,14.091,15.217):
        f.block(-265.6705,h,.096,38.96,.073,.097,'#21343d')
    # Shallow, pale fascia and the rails over the rounded leading edge.
    for h in (8.91,16.158):
        g.box(-312.039,h,-266.102,.088,.198,39.516,'#d8d3c7')
        for u in np.linspace(-285.626,-246.261,29):
            g.box(-312.087,h,u,.019,.199,.023,'#8e9289')
            g.box(-311.048,(8.838 if h<10 else 15.854),u,1.918,.017,.025,'#8e948e')
    line=[(-311.525,float(v))for v in np.linspace(-286.14,-246.06,25)]
    line+=[(-310.14-1.385*cos(a),-246.06+1.385*sin(a))for a in np.arange(1,9)*pi/16]
    line+=[(float(x),-244.675)for x in np.linspace(-308.62,-294.946,10)]
    for i,(x,z) in enumerate(line):
        if i<25 or i%3==0 or i>=33:
            g.post(x,z,16.324,16.986,.024,'#656a68',6)
    for a,b in [(0,24),*((j,j+1)for j in range(24,32)),(32,len(line)-1)]:
        for y in (16.728,16.993):
            g.pipe((line[a][0],y,line[a][1]),(line[b][0],y,line[b][1]),.025,'#697473',6)
    f=_Face(g,-309.995,0,'west')
    f.block(-267.612,5.475,.104,41.83,.328,.312,'#cecac0')
    for i,u in enumerate(np.linspace(-288.441,-246.892,22)):
        f.pane(u,5.476,.266,.029,.319,'#8c918d')
    # A vertical glazed strip separates the stair enclosure and the fins.
    left=_Face(g,-310.45,0,'west')
    left.block(-287.088,7.758,0,3.526,15.243,1.043,'#233945')
    for i in range(3):
        for k in range(9):
            left.pane(-288.268+i*1.174,1.066+k*1.68,.541,1.077,1.609,
                      'pane:'+('#476374','#53788c','#5283a3')[(k//3)%3])
    # Reuse the original portal and canopy without changing its location.
    f=_Face(g,-314.007,-270.236,'west')
    f.pane(0,3.836,.054,17.153,.438,'#e5dfd3')
    for u in np.linspace(-8.49,8.49,15):
        f.pane(u,3.841,.067,.024,.43,'#9da199')
    for u in (-7.964,-6.18,-4.393,-2.588,-.879,.879,2.588,4.393,6.18,7.964):
        f.block(u,3.526,-2.353,.882,.034,.114,'#dad6bb')


def catalog(byid,add,ref,pose):
    b=byid['ST202']
    b['facade']='西门雨篷前有一条石板路，两边种有绿篱。向上看可见伸出玻璃幕墙的浅色竖肋。北端为圆角实墙，东面低露台南北延伸。西侧有四处采光院，东侧有两处。'
    b['latestChange']='按步道与高处两处全景补入路旁绿篱、分色玻璃、浅色竖肋和屋沿细栏。'
    b['limits']+=' 竖肋间距取模型原窗跨。树种、铺装颜色和玻璃反光按照片近似。'


def build(s):
    if s.key!='shahe':return []
    register(s)
    # The two panoramas show the glass return free of tree trunks.
    # Retain both parts of each affected instance on the lawn to the south.
    for k,x,z in [(554,-310.203,-234.553),(555,-302.432,-220.285),(556,-297.,-231.23)]:
        for m in (1,2):
            assert abs(s.inst[m][k,0]+314.437)<.148 and abs(s.inst[m][k,2]+252.123)<6.175
            s.inst[m][k,[0,2]]=[x,z]
    _upper(s)
    _entrance(s)
    s.notes.append(dict(section='Shahe | west dining hall entrance and lime hedges',evidence=FILE,
        note='两处公开全景显示入口步道向雨篷前展开，南、北两侧绿篱宽度不同。西面上层窗框之间有浅色竖肋。'))
    return views(6,SRC,[
        ('ST202','从绿篱间看西门','walk',[-310.86,6.902,-268.091],[-334.638,1.762,-270.247],59,'door',
         '石板路将两片绿篱分开，向前可以看见白色雨篷和整面玻璃。高处的浅色竖肋在玻璃前形成一道道细影。'),
        ('ST202','雨篷下的玻璃门','canopy',[-311.276,2.91,-270.33],[-324.917,1.689,-270.964],45,'door',
         '沿铺地走到雨篷前，右侧绿篱先收窄。浅色檐口分成短段，下面是多扇玻璃门。'),
        ('ST202','上层幕墙的竖肋','ribs',[-311.684,12.158,-271.852],[-319.576,8.943,-262.327],46,'door',
         '上层玻璃前隔一条深色窗框就有一道浅色竖肋，两端连接上下两层挑檐。'),
        ('ST202','圆角墙和玻璃转接处','join',[-311.313,8.302,-284.109],[-329.611,1.891,-278.437],53,'door',
         '圆角实墙和玻璃幕墙之间有一条窄玻璃带。下方横向的浅色边框从门廊上方穿过。'),
        ('ST202','两座采光院之间的石路','above',[-316.007,1.865,-270.212],[-347.312,27.382,-270.706],59,'above',
         '从上方看，两座采光院之间留出一条石路通向西门。绿篱在路的两侧展开，临门一端较窄。'),
        ('ST202','路口的花灌木','hedge',[-326.036,.921,-272.057],[-331.522,1.723,-270.253],44,'door',
         '沿路缘先看到一层修剪过的矮篱，上方露出零散枝叶。玻璃栏杆在绿篱后面。')])
