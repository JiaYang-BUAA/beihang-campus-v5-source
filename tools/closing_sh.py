"""Western residence approaches and the map-only eastern collection point.

Registered to the horizontal coordinate system of Shahe. The intake map
shows the western road north of the 05–07 worksite. Its surviving fence
and the low electric-cycle shelter east of the cafeteria stay untouched.
"""
from math import pi
import numpy as np
import shapely as sh
from shapely.geometry import box,LineString,Polygon,Point
from refine_sh import _Face,_glazing
from second_sh import _surface_color
from site_courts import asset_plants

MAP='https://www.buaa.edu.cn/xygk/xydt1/shxq.htm'
SITE='https://zwb.buaa.edu.cn/info/1358/3964.htm'
WORKS='https://news.buaa.edu.cn/info/1004/56500.htm'
NORTH='https://zwb.buaa.edu.cn/info/1250/3496.htm'
TILE='#bfc0b7'
PALE='#d8d9d3'
GLASS=['#394c58','#445767','#475e68','#364955','#526879']
BARS='#657276'
LOUVER='#89928f'
HALL='#284250'
GREEN='#7c944d'
COURT=.143
STREET=-97.71


def _stale(mat,t,l,h,c):
    # Remove the ornamental faces on the *east* stair wall, and only the
    # southern window grid of 11. Original masses and roof edges survive.
    if mat in (12,35,38,53):
        east=((l[:,0]>-356.183)&(h[:,0]<-355.62)&(l[:,2]>-155.914)&(h[:,2]<-105.49))
    else:
        east=np.zeros(len(t),dtype=bool)
    if mat in (12,16,35,39,53):
        east|=((l[:,0]>-318.715)&(h[:,0]<-249.882)&(l[:,2]>-322.571)&
               (h[:,2]<-321.88)&(h[:,1]<24.303))
    if mat in (5,6,24):
        east|=((l[:,0]>-442.24)&(h[:,0]<-369.57)&(l[:,2]>-142.72)&
               (h[:,2]<-105.73)&(h[:,1]<.71))
    if mat==6:
        east|=((l[:,0]>-320.05)&(h[:,0]<-301.82)&(l[:,2]>-161.09)&
               (h[:,2]<-154.45)&(h[:,1]<.12))
    return east


def _corners(path,r=.34):
    return path.buffer(-r,join_style='mitre').buffer(r,quad_segs=4)


def _paths(g,lines,y,color=TILE,depth=.169):
    union=sh.union_all([LineString(coords).buffer(width/2,join_style='round',cap_style='flat',quad_segs=4)
                        for coords,width in lines])
    g.poly(union,y,color,depth)
    return union


def _curb_cut(mat,t,l,h,c):
    # Three separate kerbs with a single opening reconstructed in each.
    return (((l[:,0]>-470.06)&(h[:,0]<-274.54)&(l[:,2]>-180.625)&(h[:,2]<-180.39))|
            ((l[:,0]>-469.201)&(h[:,0]<-463.861)&(l[:,2]>-194.751)&(h[:,2]<48.371))|
            ((l[:,0]>-308.76)&(h[:,0]<-279.64)&(l[:,2]>-155.24)&(h[:,2]<-86.281)))


def _road(s):
    g=s.static
    g.begin('sh-dorm10-links')
    s.edit({23},_curb_cut,'sh-dorm10-three-kerb-openings')
    curb=_surface_color(s,23)
    for a,b in ((-470.036,-342.735),(-335.962,-274.564)):
        g.box((a+b)/2,.161,-180.505,b-a,.201,.22,curb)
    # Leave the construction hoarding at z=-94.0. This is a T-intersection,
    # and the longitudinal lane does not pass through the worksite.
    west=lambda z:-469.081+(z+194.74165)*5.1/243.1
    east=lambda z:-308.655+(z+86.3348)*(-28.90/68.85)
    for fn,z0,z1 in ((west,-194.74165,48.35834),(east,-155.18485,-86.33484)):
        segments=[(z0,STREET-2.75),(STREET+2.75,z1)]
        if fn is west:
            segments[:1]=[(z0,-186.839),(-180.355,STREET-2.75)]
        for a,b in segments:
            g.beam((fn(a),.1614,a),(fn(b),.1614,b),.219,.198,curb)
    # The width of the north leg tapers towards the more compact block.
    spine=Polygon([(-342.741,-181.303),(-335.955,-181.303),(-337.42,-173.47),
                   (-337.74,-100.61),(-337.11,-99.727),(-342.922,-99.727),
                   (-342.309,-100.915),(-341.99,-173.768)])
    strip=LineString([(-468.23,STREET),(-301.716,STREET)]).buffer(2.636,cap_style='flat')
    road=spine.union(strip).buffer(1.643,quad_segs=4).buffer(-1.643,quad_segs=4)
    g.poly(road,.128,_surface_color(s,2),.166)
    walk=road.buffer(1.088,join_style='round',quad_segs=3).intersection(
        box(-465.974,-179.998,-304.663,-94.359))
    g.poly(walk.difference(road.buffer(.011)),.115,_surface_color(s,1),.177)
    g.box(-404.152,.184,STREET+2.759,116.571,.211,.196,curb)
    for z,Z in ((-177.94,-166.07),(-158.31,-151.57),(-143.84,-109.89)):
        for x in (-342.36,-337.367):
            g.box(x,.159,(z+Z)*.5,.145,.177,Z-z,curb)
    s.protect(road,'sh-10-south-street',.392)


def _ten_windows(g):
    g.begin('sh-dorm10-east-elevation')
    f=_Face(g,-356.10,-105.50,'east')
    # Seen from the street, from south to north: three broad window banks,
    # stair glazing bracketed by two ochre bays, one bank, vertical slit,
    # and a solid north return with the apartment number.
    spans=[(1.132,6.934),(8.124,13.847),(14.952,20.548),
           (21.291,25.684),(26.22,30.683),(31.193,35.682),(36.743,42.375)]
    for j,(a,b) in enumerate(spans):
        w=b-a
        u=(a+b)/2
        orange=j in (3,5)
        if j==4:
            f.block(u,15.947,.101,w+.182,31.372,.234,HALL)
            for v in (-.477,-.18,.18,.477):
                f.block(u+v*w,15.947,.248,.086,31.325,.121,'#1e3441')
        if orange:
            f.block(u,16.027,.047,w+.261,31.472,.129,'#a56639')
            for side in (-1,1):
                f.block(u+side*(w/2+.086),16.182,.416,.278,32.194,.854,PALE)
            f.block(u,32.181,.423,w+.423,.303,.867,'#dededb')
        for k in range(10):
            y=1.713+3.14*k
            if j==4:
                f.pane(u,y,.223,w,2.904,('#385362','#264459','#496979')[k%3])
                f.pane(u,y-.679,.255,w,.116,'#192d38')
                for p in (-.331,0,.331):
                    f.pane(u+w*p,y,.274,.063,2.833,'#293737')
                f.block(u,y+1.416,.318,w,.103,.169,'#203641')
                continue
            f.pane(u,y+.139,.164,w,1.987,'#283536')
            count=6 if orange else 4
            for n in range(count):
                f.pane(a+(n+.5)*w/count,y+.133,.196,w/count-.061,1.927,
                       GLASS[(k*2+j+n//2)%5])
            f.pane(u,y+.15,.21,w,.047,'#27333c')
            # Thin pale balcony ledge and a recessed perforated cover.
            f.block(u,y-1.015,.32,w+.056,.682,.617,'#afb3ae')
            f.block(u,y-1.373,.325,w+.096,.114,.673,'#d3d5ce')
            f.block(u,y-.661,.325,w+.104,.087,.681,'#dfdfd9')
            for n in range(3):
                v=u+(n-1)*w/3
                f.pane(v,y-1.009,.648,w/3-.102,.497,'#919a95')
            for h in (-.15,0,.15):
                f.pane(u,y-1.011+h,.662,w-.099,.022,'#afb4ae')
    f.pane(43.414,15.776,.057,1.22,31.406,'#243440')
    for k in range(10):
        f.pane(43.414,1.727+3.14*k,.086,.98,2.488,GLASS[(k+1)%5])
    for j in range(20):
        f.pane(47.183,.529+j*1.543,.039,6.161,.021,'#b5b8b1')
    for j in range(1,7):
        f.pane(44.016+j*.902,15.682,.046,.019,31.236,'#c4c6be')
    g.label('10',f.p(46.715,6.781,.117),1.34,'#243b61','east')
    g.label('公寓',f.p(47.938,6.563,.121),.788,'#263d5a','east')


def _short_door(f,width=1.281,top=2.913,floor=.165):
    _glazing(f,width,floor,top,.207,2,2)
    for sign in (-1,1):
        f.block(sign*(width*.5+.093),(floor+top)/2,.165,.131,top-floor+.142,.38,PALE)
    f.block(0,floor+.013,.448,width+.297,.061,.612,'#a1a6a1')


def _court10(s):
    g=s.static
    g.begin('sh-dorm10-garden')
    # The 2022 handover image and both the map and 2026 photograph contain
    # a rectangular loop with a chamfer, rather than an isolated diagonal.
    area=box(-442.328,-142.83,-369.364,-100.463)
    west=box(-437.551,-137.49,-427.445,-100.463)
    east=box(-383.921,-137.49,-373.821,-100.463)
    lobby=box(-437.557,-137.961,-373.818,-128.103)
    walks=sh.union_all([west,east,lobby,box(-407.78,-142.863,-403.721,-136.1),
                        box(-442.429,-130.36,-435.361,-127.48),
                        box(-375.11,-130.36,-369.184,-127.38)])
    loop=Polygon([(-421.201,-123.408),(-401.248,-123.408),(-395.736,-117.84),
                  (-392.683,-117.84),(-392.683,-104.226),(-421.201,-104.226)])
    loop=_corners(loop,2.162)
    path=loop.buffer(.717,quad_segs=4).difference(loop.buffer(-.717,quad_segs=4))
    path=sh.union_all([path,box(-414.209,-130.677,-412.696,-122.986),
                       box(-407.774,-104.578,-406.281,-100.283),
                       box(-393.522,-118.439,-381.715,-116.961),
                       box(-428.891,-114.562,-421.057,-112.991)])
    walks=walks.union(path).simplify(.003,preserve_topology=True)
    g.poly(area,.052,GREEN,.148)
    g.poly(walks,COURT,'#c4c5bc',.114)
    s.protect(walks,'sh-dorm10-court-walk',.437)
    for x in (-436.753,-374.643):
        for z in np.arange(-136.722,-102.271,1.58):
            g.flat(x,z,1.336,.031,COURT+.008,'#adafa6')
    # A stepped hedge follows the outside of the walk with gaps at each
    # branch. Reuse the garden plants from the earlier campus courtyards.
    inner=box(-427.223,-127.996,-384.065,-100.568)
    hedge=inner.boundary.buffer(.75,join_style='round',quad_segs=4).difference(walks.buffer(.323))
    g.poly(hedge,.318,'#668042',.289)
    for x,z in [(-424.422,-124.77),(-424.551,-107.424),(-415.466,-125.613),
                (-405.771,-125.631),(-394.193,-125.344),(-387.297,-122.874),
                (-387.565,-111.116),(-388.962,-104.391),(-414.34,-101.71)]:
        s.place('Braced sapling',x,.042,z,angle=x*.431,scale=1.613)
        s.place('Privet',x-.675,.05,z+.544,angle=x*.177,scale=1.287)
    # Existing shallow hoods and the '10公寓' panels on both end walls stay.
    for x in (-450.5,-361.2):
        f=_Face(g,x,-105.5,'south')
        _short_door(f)
        g.box(x,.076,-102.894,2.142,.162,5.237,'#bbbbb2')
        s.protect(box(x-1.193,-105.612,x+1.193,-100.376),'sh-dorm10-end')
    _glazing(_Face(g,-405.85,-142.484,'south'),6.353,.372,3.095,.129,6,4)


def _north10(s):
    g=s.static
    g.begin('sh-dorm10-north-branch')
    # At grade the garden between 09 and 10 has staggered, angular walks.
    # Keep the 09 apron and the 10 north wall clear.
    p=_paths(g,[
        ([(-447.66,-180.735),(-437.351,-172.188),(-419.034,-172.188),
           (-415.875,-169.804),(-400.124,-169.804),(-395.624,-165.817),
           (-377.978,-165.817),(-373.671,-162.334),(-344.869,-162.334)],1.443),
        ([(-408.832,-180.721),(-400.132,-169.805)],1.39),
        ([(-437.642,-172.172),(-437.642,-168.661),(-450.284,-168.661),(-450.284,-165.194)],1.31),
        ([(-364.45,-180.875),(-355.836,-172.735),(-354.628,-162.288)],2.124),
        ([(-344.543,-179.483),(-344.913,-100.397)],4.778),
        ([(-371.632,-155.964),(-371.632,-162.381)],6.163),
    ],.138,'#babdb3')
    g.poly(box(-455.626,-179.76,-346.855,-156.123),.033,'#799245')
    g.poly(box(-356.117,-155.941,-346.925,-105.492),.051,'#77904b',.151)
    g.box(-355.055,.223,-130.714,.843,.362,46.414,'#5e773c')
    s.protect(p,'sh-dorm10-north-walk',.374)


def _service(s):
    g=s.static
    g.begin('sh-eight-south-apron')
    # Existing gridded window wall, long entry canopy, building name and
    # ten glazed leaves are already in place. Their apron ended in grass.
    plateau=Polygon([(-333.265,-161.206),(-288.422,-161.206),(-288.422,-155.741),
                     (-300.831,-155.741),(-300.831,-146.568),(-333.265,-146.568)])
    beds=[(-331.723,-158.721,-316.038,-155.651),
          (-306.631,-158.742,-292.488,-155.662),
          (-329.772,-152.032,-316.476,-149.187),
          (-309.756,-151.588,-303.371,-149.063)]
    g.poly(plateau,.148,TILE,.237)
    for j,(x,z,X,Z) in enumerate(beds):
        inner=_corners(box(x,z,X,Z),.221)
        g.poly(inner,.314,'#a3a9a2',.189)
        g.poly(inner.buffer(-.193),.403,'#839449',.09)
        g.poly(inner.buffer(-.527),.559,'#64813d',.183)
        for a in np.arange(x+.818,X-.497,1.304):
            s.place('Privet',a,.493,(z+Z)/2,a*.723,1.486)
    for j in range(4):
        g.flat(-311.314,-158.716+j*.823,9.069,.031,.157,'#a1a49c')
    for a in (-314.471,-307.641):
        g.flat(a,-153.642,.035,10.786,.163,'#adafa5')
    # A short arm goes west to the north-south street. The longer branch
    # bends SW, joining the same street by the southern end of the grass.
    path=_paths(g,[
        ([(-337.975,-151.582),(-330.811,-151.582)],4.207),
        ([(-312.198,-149.284),(-312.198,-122.76),(-326.735,-107.514),
          (-337.932,-107.514)],2.582),
        ([(-312.173,-126.423),(-292.052,-126.423)],1.91),
        ([(-300.862,-152.344),(-281.231,-152.344)],2.497)
    ],.123,'#bebeb7')
    # Keep the beds exposed and reserve the pieces of paved path, including
    # the branch between them. Preserve the existing original door steps.
    s.protect(plateau.union(path),'sh-service-walk',.111)
    for x,z,k in [(-331.096,-143.89,1.539),(-319.127,-139.712,1.632),
                  (-325.335,-127.154,1.667),(-331.656,-112.342,1.608)]:
        s.place('Braced sapling',x,.012,z,angle=x*.53,scale=k)


def _lights(s):
    # The handover image shows silver poles with a short bent arm and
    # a horizontal head, both along the ten-storey wing and by the garden.
    def fixture(g):
        g.box(0,.063,0,.34,.293,.34,'#8e9997')
        g.post(0,0,.13,.92,.097,'#a1a9a4')
        g.post(0,0,.819,5.879,.069,'#bdc6c2')
        a=(0,5.835,0)
        for x,y in ((.033,6.035),(.119,6.183),(.263,6.275),(.455,6.319),(.908,6.327)):
            g.pipe(a,(x,y,0),.067,'#bcc6c1',6)
            a=(x,y,0)
        g.box(1.228,6.323,0,.743,.118,.245,'#929f9f')
        g.box(1.253,6.247,0,.645,.054,.213,'#fff8e1')
    s.kit('Residence curved arm light',fixture)
    for x,z,a in [(-342.812,-157.13,0.),(-342.983,-122.954,0.),
                  (-438.281,-101.645,pi/2),(-411.228,-101.688,pi/2),
                  (-385.073,-101.706,pi/2)]:
        if any((x-u)**2+(z-v)**2<64 for u,v in getattr(s,'lamps',())):
            continue
        s.place('Residence curved arm light',x,.107,z,a)
        s.protect(Point(x,z).buffer(.318,quad_segs=3),'sh-ten-light')


def _eleven(s):
    g=s.static
    g.begin('sh-dorm11-front')
    # Both of the 2022 oblique views show eight pairs of dark lights.
    # Keep the existing seven-storey shell, west door and roof arrays.
    f=_Face(g,-284.30,-322.40,'south')
    pitch=4.189
    for j in range(16):
        u=(j-7.5)*pitch
        for k in range(7):
            if k==0 and j in (10,11):
                continue
            y=1.765+3.382*k
            f.pane(u,y,.052,2.914,2.091,'#26363d')
            for i in (-1,1):
                f.pane(u+i*.707,y+.054,.075,1.341,1.911,GLASS[(i+k+2*j)%5])
            f.pane(u,y-.462,.095,2.794,.066,'#51626a')
        if j%2==1 and j!=15:
            x=u+pitch/2
            for k in range(7):
                y=1.765+k*3.382
                if k==0 and j in (9,11):
                    continue
                f.pane(x,y,.052,.941,2.956,'#656f6f')
                for v in (-1.252,-.841,-.427,0,.427,.841,1.252):
                    f.pane(x,y+v,.073,.927,.083,'#a7aeaa')
                f.block(x+.501,y,.148,.112,3.291,.298,PALE)
    for y in np.arange(3.512,24.08,3.382):
        f.pane(0,y,.036,68.766,.029,'#b6b9b7')
    # South-facing cover is directly over the two middle-right ground bays.
    u=pitch*3
    door=_Face(g,-284.30+u,-322.4,'south')
    _glazing(door,8.265,.162,3.054,.201,8,4)
    door.block(0,3.269,1.489,10.284,.234,3.103,'#d2d3cc')
    door.block(0,3.136,1.487,10.134,.058,3.013,'#758083')
    for n in range(-4,5):
        door.block(n*1.046,3.107,1.52,.067,.072,2.91,'#b3b9b5')
    for v in (-4.506,4.506):
        door.block(v,1.626,.203,.423,3.024,.526,PALE)
    # The east end is photographically legible from above the cafeteria.
    side=_Face(g,-249.9,-330.034,'east')
    _short_door(side,1.332,2.94,.151)
    side.block(0,3.158,.721,2.574,.195,1.459,'#e0dfd5')
    side.block(0,3.034,.693,2.391,.066,1.361,'#929b99')
    for x in (-8.28,-6.49,-4.69,-2.85,2.63,4.47,6.29,8.126):
        side.pane(x,12.115,.029,.024,24.047,'#b5bbb7')
    for y in np.arange(.923,24.213,1.28):
        side.pane(0,y,.016,14.936,.023,'#bdc0bb')
    # Short paved landing, bed, and the path to the broad walk by the road.
    walk=sh.union_all([box(-276.982,-322.395,-265.855,-313.995),
                       box(-266.375,-322.25,-258.073,-320.298),
                       box(-260.461,-320.711,-258.066,-314.028),
                       box(-276.16,-317.985,-259.142,-314.011),
                       box(-249.981,-330.597,-232.437,-329.489),
                       box(-235.325,-352.684,-230.649,-314.09),
                       box(-294.497,-352.169,-232.138,-347.577),
                       box(-275.375,-348.017,-268.521,-341.234),
                       box(-235.183,-344.977,-225.371,-342.568),
                       box(-237.127,-317.902,-222.916,-314.128)])
    # Radius at the inside corner where the path turns from the end door
    # towards the existing, separate garden. Keep the full court aperture.
    walk=walk.union(Polygon([(-241.481,-347.729),(-232.779,-347.729),
                             (-232.779,-339.597),(-235.285,-339.597),
                             (-235.928,-342.161),(-237.93,-345.453)]))
    g.poly(walk,.15,'#c5c4bd',.214)
    g.poly(box(-265.849,-320.235,-260.542,-318.021),.231,'#79924d',.283)
    for a in (-264.914,-263.803,-262.694,-261.579):
        s.place('Privet',a,.22,-319.16,a,1.497)
    for x,z in [(-256.56,-318.725),(-249.332,-319.874),(-245.623,-325.168)]:
        s.place('Braced sapling',x,.052,z,x*.155,1.577)
    s.protect(walk,'sh-dorm11-steps',.285)


def _delivery(s):
    # The October site plan fixes this address but does not establish
    # individual doors, parcel cabinets, signage, roof profile or height.
    # Preserve the existing schematic cover. Add only the hard standing,
    # leaving the road and the low charging shelter to its south intact.
    g=s.static
    g.begin('sh-collection-apron')
    apron=Polygon([(481.912,-184.629),(501.043,-184.629),(501.074,-106.453),
                   (482.743,-106.453)])
    g.poly(apron,.165,'#b7b9b5',.239)
    for z in np.arange(-181.434,-107.031,3.397):
        g.flat(491.844,z,18.063,.019,.173,'#a3a7a4')
    for x in (483.625,486.683,489.743,492.792,495.852,498.915):
        g.flat(x,-145.54,.021,78.116,.178,'#a9aaa4')
    s.protect(apron,'sh-collection-forecourt',.129)


def build(s):
    asset_plants(s)
    s.edit({5,6,12,16,24,35,38,39,53},_stale,'sh-dorm10-11-retired-edges')
    _road(s)
    _ten_windows(s.static)
    _court10(s)
    _north10(s)
    _service(s)
    _eleven(s)
    _delivery(s)
    _lights(s)
    return [
        dict(id='SS210',code='refine-sh-10-east',title='东翼玻璃梯间',
             description='沿公寓东侧向西看，蓝玻璃楼梯间两侧有赭色凹槽。北端留一条窄竖窗，楼号位于浅色实墙上。',
             eye=[-318.452,8.532,-131.46],target=[-356.023,12.352,-132.86],fov=54,url=SITE),
        dict(id='SS210',code='refine-sh-10-court',title='开口庭院与入户路',
             description='南向庭院里是一圈折角小路。北边台阶接门厅，两侧铺地绕过中心草坪，一直通向南侧道路。',
             eye=[-416.97,16.575,-101.955],target=[-406.19,1.965,-132.562],fov=57,url=WORKS),
        dict(id='SS210',code='refine-sh-10-tip',title='南端小门',
             description='端墙的窄玻璃带一直落到小门上方。挑檐下的短步道接到南边的横路，前方是五至七号楼施工围挡。',
             eye=[-366.166,1.865,-97.012],target=[-361.196,2.074,-105.312],fov=49,url=WORKS),
        dict(id='L208',code='refine-sh-service-south',title='八号楼南侧广场',
             description='八号楼南门为浅色长雨篷，平台两侧有条形花坛。铺地从门前伸向西路，并沿草坪边缘折向西南。',
             eye=[-323.421,4.672,-136.91],target=[-311.12,2.386,-159.71],fov=52,url=SITE),
        dict(id='NORTH-COMPLEX',code='refine-sh-11-south',title='学生11公寓南门',
             description='西区食堂北边的长楼是学生11公寓。朝南一面有成对方窗，入口挑檐靠东，外面接小花坛和铺装。',
             eye=[-280.786,3.164,-305.856],target=[-271.92,2.383,-322.28],fov=51,url=WORKS),
        dict(id='NORTH-COMPLEX',code='refine-sh-11-east',title='学生11公寓东端',
             description='东侧窄窗下有一个小门，浅色雨篷正对横穿草坪的短步道。东边的圆角玻璃楼是学术会议中心。',
             eye=[-236.858,2.662,-335.396],target=[-249.581,2.492,-330.024],fov=47,url=NORTH),
        dict(id='SH-DELIVERY-EAST',code='refine-sh-east-collection',title='东区快递点方位',
             description='校图将快递服务中心标在东区食堂东边、充电车棚北边。场地和顶棚只示意位置，门位及取件区布置尚未核实。',
             eye=[481.942,10.031,-97.754],target=[492.134,2.865,-143.405],fov=53,url=MAP),
    ]
