"""Photographic exterior corrections for the service tower and east dining hall.

The service tower (eight beside Dormitory 10) is distinct from Lab 8. The
survey marks for the roofs, grounds, traffic lanes and walkways are retained.
Detailed photo bounds and the interpolation policy are in exterior-sh2.json.
"""
from math import pi
from pathlib import Path
import json
import numpy as np
from refine_sh import _Face, _glazing

FILE = 'evidence/exterior-sh2.json'
SRC = json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
LIMESTONE = 'lining:#e0e0d7'
SHADOW = '#7d868a'
SUB = '#354454'
START = 3.858
PITCH = 3.371
BAY = 8.602
CENTRE = -310.90
NORTH,SOUTH = -180.5,-161.2


def _retire(s):
    # V4 repeated the vent on alternate floors and added a dark vertical
    # strip in the end walls. The roof slab starts at 44.31. Its equipment,
    # the forecourt, flower beds and the road do not belong to this cut.
    def service(mat,t,lo,hi,mid):
        return ((lo[:,0]>-333.445)&(hi[:,0]<-288.36)&(lo[:,2]>-180.77)&
                (hi[:,2]<-156.46)&(lo[:,1]>-.043)&(hi[:,1]<(44.43 if mat==13 else 44.26)))
    start = len(s.strip)
    s.edit({12,13,16,25,35,39,53,54},service,'sh-service08-old-cladding')
    removed = sum(p['removed'] for p in s.strip[start:])
    assert removed==4050,removed
    return removed


def _wall(f,a,b,lo,hi,depth=.242,mat=LIMESTONE):
    """One plane with returns to the recessed light, no duplicate corner."""
    f.pane((a+b)/2,(lo+hi)/2,0,b-a,hi-lo,mat)
    for v in (a,b):
        if abs(abs(v)-f.half)<.0001:
            continue
        f.g.quad(f.p(v,lo,0),f.p(v,hi,0),f.p(v,hi,-depth),f.p(v,lo,-depth),'#b5bcb9')


def _light(f,u,y,w,h,shade=0):
    # Thin vertical side lights are set back from the broad centre pane.
    layers = ('pane:#456682','pane:#587e98','pane:#51718a','pane:#456481')
    f.pane(u,y,-.171,w+.028,h+.041,'#3a4b55')
    f.pane(u,y,-.146,w-.087,h-.113,layers[shade%4])
    for sign in (-1,1):
        f.pane(u+sign*(w*.5-.24),y,-.127,.332,h-.173,'pane:#314d64')
        f.pane(u+sign*(w*.5-.46),y,-.106,.05,h-.042,'#4f5b60')
    f.pane(u,y-h*.5+.068,-.108,w-.039,.068,'#85959e')
    for q in (-1,1):
        Y = y+q*h/2
        f.g.quad(f.p(u-w/2,Y,-.181),f.p(u+w/2,Y,-.181),f.p(u+w/2,Y,.014),
                 f.p(u-w/2,Y,.014),'#868f93' if q==1 else '#b9bfbb')


def _pair(g,mode,offset):
    # Paired openings on each side of a full-height louvre. The upper row
    # of the topmost pair is taller. There are six pairs above the lobby.
    f = _Face(g,0,0,'south')
    height = PITCH*2
    glass = 2.561
    for sign in (-1,1):
        u = sign*BAY/4
        base = 0.
        for i,(y,h) in enumerate(((1.716,1.647),(4.889,2.484) if mode==2 else (5.084,1.673))):
            _light(f,u,offset+y,glass,h,(mode+i+sign)%4)
            lo = y-h*.5
            f.pane(u,offset+(base+lo)/2,-.086,glass,lo-base,'#d0d2d4')
            base = y+h*.5
        f.pane(u,offset+(base+height)/2,-.086,glass,height-base,'#d0d2d4')
    # Recessed off-white blades, divided by a small intermediate support.
    # The old single dark rectangle did not span both floors.
    f.pane(0,offset+height/2,-.186,1.358,height-.012,'#7f816f')
    for sign in (-1,1):
        f.pane(sign*.727,offset+height/2,-.046,.316,height-.007,'#c7c9c0')
        f.pane(sign*.585,offset+height/2,-.026,.053,height-.062,'#e0dfce')
    for j in range(34):
        y = offset+.108+.188*j
        g.quad((-.558,y-.053,-.044),(.558,y-.053,-.044),(.558,y+.08,-.174),
               (-.558,y+.08,-.174),'#bdbba4' if j%3!=1 else '#c9c8b6')
    for y in (offset+1.545,offset+4.911):
        f.pane(.132 if mode==1 else -.113,y,-.032,.438,.642,'#c5c4b6')
        f.pane(.132 if mode==1 else -.113,y,-.018,.368,.527,'#b4b59d')
    f.pane(0,offset+PITCH,-.026,1.129,.087,'#dfded3')
    for y in (offset+.30,offset+height-.30):
        f.pane(0,y,0.,6.861,.600,LIMESTONE)


def _stack(g):
    # The six pairs use three variations but are placed as one object.
    # Ten instances then share three material draws across both elevations.
    for k in range(6):
        _pair(g,2 if k==5 else k%2,k*PITCH*2)


def _service_long(s,f,front):
    f.half = 22.3
    # Ten lights, arranged as five groups. Reveal depth and individual
    # opening states are estimates from the south and south-west photos.
    edge = -f.half
    spans = []
    for i in range(5):
        u = (i-2)*BAY
        a,b = u-BAY/4-1.28,u+BAY/4+1.28
        _wall(f,edge,a,START,44.307)
        spans.extend((u-BAY/4,u+BAY/4))
        key = s.kit('Service tower | twin lights',_stack)
        s.place(key,*f.p(u,START,0),angle=0 if front else pi)
        edge = b
    _wall(f,edge,f.half,START,44.307)
    # The photograph shows three lights on each side of the canopy.
    edge = -f.half
    for i,u in enumerate(spans):
        if front and 3<=i<=6:
            if i==3:
                _wall(f,edge,-7.831,.025,START)
            edge=7.831
            continue
        a,b = u-1.284,u+1.284
        _wall(f,edge,a,.025,START)
        _light(f,u,1.928,2.568,2.266,2+i)
        f.pane(u,.407,-.076,2.568,.775,'#b0b4ae')
        f.pane(u,3.459,-.076,2.568,.797,LIMESTONE)
        edge=b
    _wall(f,edge,f.half,.025,START)
    f.pane(0,3.869,.017,44.58,.541,LIMESTONE)


def _service_end(g,west):
    # The 2022 signed west elevation has three distinct openings per
    # floor. The middle opening is screened, with stone between floors.
    f = _Face(g,-333.2 if west else -288.6,-170.85,'west' if west else 'east')
    f.half=9.65
    edge=-f.half
    for j,(u,w) in enumerate(((-3.723,1.691),(0.,1.938),(3.723,1.691))):
        _wall(f,edge,u-w/2,.018,44.307)
        edge=u+w/2
        level=.018
        for k in range(13):
            y=1.912 if not k else START+PITCH*(k-.5)
            h=2.218 if k!=12 else 2.494
            f.pane(u,(level+y-h/2)/2,-.014,w,y-h/2-level,LIMESTONE)
            if j==1:
                f.pane(u,y,-.169,w+.022,h+.041,'#58615e')
                for i in range(12):
                    f.pane(u,y+h*((i+.5)/12-.5),-.085,w-.051,h/21,'#92978b')
            else:
                _light(f,u,y,w,h,k%3)
                f.pane(u,y+.235,-.108,w-.068,.056,'#535d62')
            level=y+h/2
        f.pane(u,(level+44.307)/2,-.014,w,44.307-level,LIMESTONE)
    _wall(f,edge,f.half,.018,44.307)
    if west:
        g.label('八号楼',f.p(7.018,8.963,.041),3.01,'#2d4667','west')


def _service_front(g,f):
    # Wide glazed entrance below a pale, square-ended, double-edged canopy.
    _glazing(f,15.466,.362,3.626,-.145,10,4)
    for j in range(10):
        u = (j-4.5)*1.5466
        f.pane(u,1.557,-.122,1.427,2.221,'pane:#426070')
        f.pane(u,3.161,-.122,1.427,.699,'pane:#4b6979')
    for sign in (-1,1):
        f.block(sign*7.941,1.964,.093,.424,3.437,.648,'#b4b9b2')
        f.pane(sign*7.94,1.964,.431,.319,3.432,'#d0d0bf')
    for j in range(3):
        f.block(0,.186+.072*j,.728-.168*j,15.958-.153*j,.08,2.33-.36*j,'#babbb3')
    f.block(0,3.935,1.96,16.655,.52,4.585,'#d7d5c7')
    f.block(0,4.246,2.045,16.852,.125,4.633,'#eeeade')
    f.block(0,3.711,2.027,16.468,.162,4.559,'#c7c4ad')
    f.pane(0,3.999,4.272,16.61,.046,'#aaa99e')
    for j in range(-5,6):
        f.pane(j*1.457,3.965,4.272,.024,.359,'#b8b4a5')
        f.block(j*1.457,3.631,2.143,.022,.026,4.111,'#a5a599')
    # The close photograph has the bronze plate on glazing just to the
    # right of a door. Badge and small text are not copied from a bitmap.
    u=3.866
    f.block(u,2.019,.047,1.186,.888,.082,'#b67e53')
    f.pane(u,2.019,.112,1.139,.844,'granite:#725040')
    g.label('八号楼',f.p(u,1.946,.135),.904,'#dfab78','south')
    g.label('北京航空航天大学',f.p(u-.194,2.307,.135),.601,'#e1b18a','south')


def _flags(g):
    # Three bare poles, as in the south-facing photograph. The bases sit
    # along the southern edge of the forecourt, with the walkway left open.
    for x,h in ((-314.136,12.13),(-310.421,13.067),(-306.706,12.13)):
        z=-147.302
        g.box(x,.318,z,.866,.364,.907,'#c8c8c2')
        g.box(x,.552,z,.734,.123,.779,'#dad9d2')
        g.post(x,z,.594,.973,.156,'#89999e',10)
        g.post(x,z,.938,h,.076,'#a1adb1',10)
        g.orb(x,h+.067,z,.124,.146,.124,'#d5cbb3',8,4)
        g.post(x+.105,z,1.112,h-.243,.013,'#d1d5d3',5)
    for x,z in ((-303.38,-146.82),(-300.125,-154.573)):
        g.post(x,z,.00,3.727,.054,'#8b9390',8)
        g.post(x,z,3.719,3.888,.138,'#e3e6d8',10)
        g.post(x,z,3.878,3.936,.374,'#909791',14)


def _service(s):
    g=s.static
    g.begin('Shahe | L208 paired louvres and gables')
    # Behind the light openings the backing joins the retained roof slab.
    g.box(CENTRE,22.146,-170.85,43.96,44.378,18.66,SUB)
    f=_Face(g,CENTRE,SOUTH,'south')
    _service_long(s,f,True)
    _service_long(s,_Face(g,CENTRE,NORTH,'north'),False)
    _service_end(g,True)
    _service_end(g,False)
    g.begin('Shahe | L208 bronze sign and poles')
    _service_front(g,f)
    _flags(g)
    # Keep the screened rooftop plant. There is a separate fine guard above
    # the eastern parapet on the higher June view.
    for z in np.linspace(-179.734,-162.127,11):
        g.box(-289.39,45.161,z,.033,1.383,.037,'#929d9a')
    for y in (45.44,45.843):
        g.box(-289.39,y,-170.93,.043,.041,17.682,'#9aa5a0')


def _stairwall(s):
    # The dating of the handbook photo is unknown. Its two bridges over
    # the open ground identify the southern return, not the north stair.
    def old_landing_windows(mat,t,lo,hi,mid):
        south = ((lo[:,0]>435.84)&(hi[:,0]<437.31)&
                 (lo[:,2]>-84.84)&(hi[:,2]<-84.77))
        west = ((lo[:,0]>434.77)&(hi[:,0]<434.84)&
                (lo[:,2]>-87.06)&(hi[:,2]<-85.62))
        return (south|west)&(lo[:,1]>1.1)&(hi[:,1]<17.31)
    start = len(s.strip)
    s.edit({53,54},old_landing_windows,'sh-east-meal-stair-lights')
    removed = sum(p['removed'] for p in s.strip[start:])
    assert removed==48,removed
    g = s.static
    g.begin('East canteen | six landing lights')
    for side,x,z,u,w in (('south',439.,-85.,2.066,1.318),('west',435.,-94.5,7.646,1.159)):
        f = _Face(g,x,z,side)
        # The south-facing vertical on the photo is on the hall side of the
        # projection, a little over three quarters of the way across it.
        span = 8. if side=='south' else 19.
        f.pane(0,8.045,.044,span-.394,14.619,
               'lining:#d8d8d2' if side=='south' else 'greybrick:#acb0ae')
        f.pane(0,.433,.226,span-.23,.783,'greybrick:#656a6d')
        for y in (4.397,5.036,9.413,10.054,14.446,15.067):
            f.pane(0,y,.095,span-.17,.107,'#e8e7df')
        for j,(y,h) in enumerate(((3.064,1.838),(5.644,1.189),
                                  (7.914,1.738),(10.177,1.176),
                                  (12.458,1.627),(14.662,1.111))):
            # Short windows at half landings alternate with taller windows.
            f.block(u,y,.153,w+.208,h+.211,.177,'#c3c6bf')
            f.pane(u,y,.254,w+.026,h+.025,'#475056')
            f.pane(u,y,.278,w-.113,h-.101,'pane:#486270')
            f.block(u,y-h/2,.301,w+.162,.089,.263,'#a4a8a7')
            if not j%2:
                f.pane(u,y+.091,.293,w,.074,'#728184')
                f.pane(u-.103,y+.48,.316,.052,.771,'#839092')
            else:
                f.pane(u-.254,y,.301,.052,h-.012,'#849496')
    return removed


def _awning(s):
    # Only the two layered plates of the southern entrance. The rounded
    # outer edge reaches the stair line in the handbook photograph. Keep
    # the inner string of downlights, bases, doors and rooftop fittings.
    def plates(mat,t,lo,hi,mid):
        level = np.zeros(len(t),bool)
        for low,high in ((4.677,4.987),(4.989,5.411)):
            edges = ((abs(t[:,:,1]-low)<.00045)|(abs(t[:,:,1]-high)<.00045)).all(1)
            level |= edges
        return level&(lo[:,0]>437.73)&(hi[:,0]<442.86)&(lo[:,2]>-118.06)&(hi[:,2]<-104.049)
    start=len(s.strip)
    s.edit({53},plates,'sh-east-dining-south-canopy')
    removed=sum(k['removed'] for k in s.strip[start:])
    assert removed==184,removed
    from shapely.geometry import box
    g=s.static
    g.begin('East canteen | southern entrance canopy')
    r=box(435.267,-116.967,441.75,-105.153)
    lower=r.buffer(.992,quad_segs=8)
    upper=r.buffer(1.071,quad_segs=8)
    g.poly(lower,4.677,'#8d9597')
    g.poly(lower,4.992,'#9aa2a2',.315)
    g.poly(upper,5.423,'#c1c6c5',.438)
    g.poly(upper.difference(upper.buffer(-.106)),4.979,'#d8dcd6')
    f=_Face(g,434.196,-111.06,'west')
    f.pane(0,5.274,.019,11.814,.069,'#e0e2dd')
    for j in range(-4,5):
        f.block(j*1.274,4.657,-2.432,.042,.051,3.378,'#767f82')
        f.block(j*1.274,4.614,-1.189,.211,.059,.182,'#e6e5d9')
    for j in (-1,1):
        f.block(0,4.674,-2.472+j*1.351,10.864,.033,.043,'#a4aba5')
    return removed


def _forecourt(s):
    g=s.static
    g.begin('East canteen | bridge corner and apron')
    # The west approach continues across the gap in front of the bridge.
    # The original hard surface stopped abruptly at the south gable.
    from shapely.geometry import Polygon
    walk=Polygon([(425.72,-68.007),(442.94,-68.007),(450.972,-67.87),
                  (450.972,-53.509),(435.651,-53.55),(425.72,-53.55)])
    g.poly(walk,.118,'tile:#bcb7aa',.186)
    for x in (427.744,430.988,434.232,437.476,440.72):
        g.flat(x,-60.764,.048,14.35,.132,'#aba99f')
    # Four trees in the provisional west row overlapped the open apron
    # and the stair wall. Continue the opposite verge with these four
    # tree pairs. Their spacing is illustrative, not an inventory.
    for z,x,Z in ((-82.45,415.091,-97.219),(-92.42,415.297,-107.476),
                  (-102.39,415.513,-117.389),(-112.35,415.214,-127.238)):
        for node in (1,2):
            v=s.inst[node]
            mask=(abs(v[:,0]-433.5)<.014)&(abs(v[:,2]-z)<.016)
            assert mask.sum()==1
            v[mask,0],v[mask,2]=x,Z
    # Low blue sign at the end of the long wall, with an unreadable smaller
    # plate below. No invented street, destination or room numbers.
    f=_Face(g,443.,-85.,'west')
    f.block(15.681,5.976,.379,1.293,.699,.118,'#465b77')
    f.pane(15.681,5.976,.446,1.192,.599,'#657a96')
    f.pane(15.681,6.039,.457,.671,.062,'#d6d9d7')
    f.block(15.593,2.89,.368,.647,.422,.095,'#a79a8e')
    f.pane(15.593,2.89,.428,.556,.35,'#a6978b')
    # Low tile base and darker, fine brick around the end of the grey wall.
    for y in (2.497,7.313,12.055):
        f.pane(14.366,y,.251,5.178,3.631,'greybrick:#999c9d')
    for y in (2.562,7.558,12.469):
        f.pane(4.112,y,.221,6.273,2.722,'pane:#52717a')
        for v in (-1.889,-.613,.613,1.889):
            f.pane(4.112+v,y,.245,.086,2.776,'#535d62')
        for delta in (-.63,.42):
            f.pane(4.112,y+delta,.252,6.33,.067,'#525c5c')
        f.block(4.112,y+1.463,.258,6.631,.172,.274,'#a7aaa6')
    # Two rows of windows over the unobstructed clinic-side through passage.
    bridge = _Face(g,447.829,-68.,'west')
    for u in (3.526,10.886):
        for y in (6.371,10.159):
            bridge.pane(u,y,.248,5.384,2.16,'pane:#4b6877')
            for v in (-1.347,0.,1.347):
                bridge.pane(u+v,y,.267,.068,2.173,'#465156')
            bridge.pane(u,y+.414,.289,5.382,.061,'#656d70')
            bridge.block(u,y-1.113,.184,5.487,.103,.292,'#919592')
    # Match the white curved arm alongside the southern canopy. Its exact
    # offset from the corner is not recoverable from a single image.
    x,z = 437.911,-69.802
    g.box(x,.201,z,.564,.197,.564,'#b7b9b8')
    g.post(x,z,.301,1.651,.143,'#dedfdb',10)
    g.post(x,z,1.617,6.611,.101,'#d4d7d3',10)
    a=(x,6.601,z)
    for j in range(1,9):
        t=j*pi/16
        b=(x+1.137*(1-np.cos(t)),6.601+2.186*np.sin(t),z+1.391*(1-np.cos(t)))
        g.pipe(a,b,.083,'#dcded9',8)
        a=b
    g.beam(a,(x+1.805,8.804,z+2.179),.306,.137,'#636969')
    for j in range(3):
        g.box(x+1.314+j*.147,8.709,z+1.604+j*.168,.137,.092,.179,'#e3e4d8')
    # The photograph shows some bicycles between the approach and the
    # projecting stair wall. Keep a wide clear zone facing the doorway.
    for i,(a,b) in enumerate(((430.614,-98.587),(430.491,-97.703),
                              (430.664,-96.822),(430.761,-95.94),
                              (430.31,-94.885),(430.416,-94.043))):
        s.place('Cycle gold' if i%3 else 'Cycle blue',a,.121,b,angle=.172*i-.241)
    for j in range(7):
        s.place('Privet',441.962,.801,-73.128+j*.748,angle=.936*j,scale=.783)


def catalog(byid,add,ref,pose):
    byid['L208'].update(
        facade='八号楼南面每层有五组双窗，浅色百叶夹在两列窗之间。入口前有三根旗杆，门旁嵌着方形铜色楼牌。西边山墙有三列窄窗。',
        limits='南面与东西山墙按 2022 年照片复原。北面窗列按南面推定，门扇数、楼牌尺寸及旗杆位置未经实测。')
    byid['ST201'].update(
        facade='东区食堂西侧有两处外凸楼梯间。南楼梯间的高低窗靠近主墙，旁边的金色遮片一直排到三楼。架空连桥通向南侧。',
        limits='南楼梯间的窗列、连桥两排窗和门前灯杆按留学生手册照片估计。街角小牌内容无法辨认，车辆仅示意。')


def build(s):
    if s.key!='shahe':
        return []
    a = _retire(s)
    _service(s)
    b = _stairwall(s)+_awning(s)
    _forecourt(s)
    s.notes.append(dict(section='Shahe | service tower and east canteen',evidence=FILE,
                        removedL208=a,removedST201=b,
                        note='八号楼与八号实验楼分别记录。东区食堂保留南连桥下方通道和原入口位置。'))
    views = [
        ('L208','八号楼南面与旗杆','flag',[-310.9,21.087,-161.2],[-309.301,1.836,-113.491],56,1.33,'SH3.WA',
         '南面有五组双列窗，窗间的浅色百叶跨两层。三根旗杆在雨棚前方。'),
        ('L208','八号楼西面山墙','west',[-332.332,8.79,-165.47],[-346.357,2.442,-144.281],46,1.38,'SH3.WA',
         '向东北看，西面有三列竖向开口，深蓝楼号靠近南端。最高一排正面窗比下方高。'),
        ('L208','八号楼门侧铜牌','plate',[-307.039,2.018,-161.18],[-307.991,1.739,-157.372],33,1.37,'SH3.WA',
         '在入口玻璃门旁可以看到铜色八号楼铭牌，字形和尺寸按照片近似。'),
        ('L208','八号楼百叶与顶层窗','crown',[-309.482,35.068,-161.378],[-298.371,31.816,-136.445],42,1.47,'SH-WEST',
         '浅色框架把上下两层窗连成一组。楼层之间是灰色窗下墙，顶层窗向上加高。'),
        ('ST201','东区食堂南雨棚','canopy',[437.791,3.854,-110.85],[422.695,1.957,-101.615],46,1.38,'SH3.B',
         '靠南的入口有两道灰白色檐板，外侧转角收圆。旁边的楼梯间在金色遮片以北。'),
        ('ST201','东区食堂西南角','court',[436.981,3.581,-75.452],[425.389,1.87,-52.242],58.18,1.42,'SH3.B',
         '从南侧看，浅色楼梯间突出于主墙。金色遮片在右边，最南端的连桥下面留出通道。'),
        ('ST201','通向门诊部的连桥','link',[448.23,6.45,-61.57],[433.287,2.09,-60.98],56,1.36,'SH3.B',
         '从东区食堂南端看向门诊部，架空连桥有两排横窗。下方的地面从前场一直铺到桥下。'),
        ('ST201','食堂楼梯间的高低窗','stair',[440.941,8.585,-84.857],[429.22,2.563,-68.168],52,1.34,'SH3.B',
         '楼梯间朝南的小窗靠近主墙，上下两种窗高交错排列。往西转过墙角，能看见入口前的自行车。')
    ]
    return [dict(id=id,title=title,code='refine-obs-extsh2-'+code,
                 target=t,eye=e,fov=fov,aspect=aspect,url=SRC[src]['url'],
                 sourceTitle=SRC[src]['title'],description=note)
            for id,title,code,t,e,fov,aspect,src,note in views]
