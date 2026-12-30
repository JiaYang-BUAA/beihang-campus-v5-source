"""The south side of Zhizhen Tower facing Zhichun Road.

The low northern towers keep their English signs and measured-in-image
inserts. Detailed entrance canopies are modelled from the photographed
exterior; they are not a system of entrances or an interior layout.
"""
from math import cos,sin,pi
from shapely.geometry import box,Polygon
from shapely.ops import unary_union
import numpy as np
from sitekit import ROOT,read
from refine_xy import Face
from walk_street import surface,replace,views,attach

REC=read(ROOT/'evidence/walk-park.json')
TOWERS=(308.5,403.5)
SILVER='#c6cdce'
FRAME='#829096'
SHADOW='#354c5a'
ALU='#929c9e'
DECK=.192


def _retire(s):
    def old_fins(l,h,c):
        # Original continuous rails and 19 fins per tower. Keep the wall,
        # roof edges, substrates and every detail on the other elevations.
        def section(lo,hi):
            return (((abs(l[:,2]-lo)<.001)|(abs(l[:,2]-hi)<.001))&
                    ((abs(h[:,2]-lo)<.001)|(abs(h[:,2]-hi)<.001)))
        return section(502.555,503.105)|(section(502.54,503.12)&(h[:,1]-l[:,1]<.68))
    bounds=(282.71,432.72,429.31,503.21,-.11,103)
    def caps(l,h,c):
        top=np.where(c[:,2]<467,73.9,99.)
        origin=np.where(c[:,2]<467,433.,480.)
        return (l[:,1]>=top-.001)&(h[:,1]<top+3.6)&(l[:,2]>origin+4.55)&(h[:,2]<origin+17.55)
    return replace(s,{'old south strips':(bounds,552,old_fins),'old roof blocks':(bounds,288,caps)},
                   'Zhizhen | south fins, horizontal bars, four generic rooftop blocks')


def _front(g,x,outer):
    f=Face(g,x,502.5,0,1)
    g.begin('Zhizhen | street returns '+('west'if outer<0 else 'east'))
    # In the south-facing photograph, the setback is close to the outer
    # edge on each of the two tall towers.
    inner=outer*16.174
    pitch=50.984/24
    f.pane(0,49.58,.177,51.061,98.873,'#354859')
    for k in range(24):
        lo=.209+k*4.109
        y=lo+2.041
        tone=('#527389','#4a6679','#45647b','#506f85','#57758a')[k%5]
        f.pane(0,y,.203,50.997,3.129,tone)
        f.pane(0,y+.739,.222,50.977,.074,'#748d99')
        if k%2==0 and k>=4:f.pane(0,lo,.249,51.041,.149,'#9babb3')
    for k in range(49):
        u=(k-24)*pitch/2
        f.pane(u,47.917,.263,.063,94.573,'#253e51')
        if k%2:continue
        if abs(u-inner)<4.298:
            for lo,hi in ((13.327,39.527),(74.793,95.527)):
                f.box(u,(hi+lo)*.5,.673,.204,hi-lo,.893,SILVER)
        else:
            lo=13.237 if k not in (0,48) else .194
            f.box(u,(lo+95.673)*.5,.684,.219,95.673-lo,.914,SILVER)
    f.box(inner,57.19,.302,8.464,35.15,.101,'#2b4355')
    for j in range(9):
        f.pane(inner,41.607+j*3.902,.377,8.218,3.352,'#3c5a6c'if j%3 else '#426375')
        f.pane(inner,42.237+j*3.902,.389,8.206,.064,'#85949c')
    for k in range(-2,3):f.pane(inner+k*1.527,57.186,.409,.064,35.087,'#233e50')
    for k in (-1,1):
        f.box(inner+k*4.223,57.184,.842,.273,35.557,1.286,'#768389')
    for y in (39.578,74.802):
        f.box(inner,y,.869,8.812,.234,1.322,'#c5ccca')
    f.box(0,95.588,.691,51.381,.332,1.059,'#adbaba')
    f.box(0,97.508,.583,51.382,3.881,1.042,'#c0c6c5')
    for u in np.linspace(-25.437,25.437,37):
        f.pane(u,97.496,1.117,.068,3.727,'#919ca1')
    title='北京航空航天大学' if outer<0 else '北航致真'
    g.label(title,f.p(-2.13 if outer<0 else 12.681,97.52,1.241),26.617 if outer<0 else 13.309,
            '#a92c38','south')
    # Wings bearing full-height glass. Position the corona over the edge.
    for sign in (-1,1):
        sf=Face(g,x+sign*25.5,491.25,sign,0)
        sf.pane(0,49.583,.171,22.47,98.837,'#3b5567')
        for j in range(24):
            sf.pane(0,2.12+j*4.12,.201,22.416,3.372,'#486375' if j%3 else '#405d6e')
        for i,u in enumerate(np.linspace(-11.14,11.14,14)):
            sf.box(u,49.706,.397,.161 if i%2 else .218,99.113,.624,SILVER)
        sf.box(0,97.569,.227,22.352,3.733,.308,'#a9b1b0')
        f.box(sign*25.648,49.73,.433,.482,99.114,1.318,'#aab3b4')
    for u in np.linspace(-24.9,24.9,11):
        f.box(u,6.789,.609,.427,13.088,.975,'#a2afb2')
        f.box(u,14.618,.663,.298,2.439,.853,'#8d9c9e')
    f.box(0,13.111,.57,51.334,.467,1.212,SILVER)
    # Side returns have dark curtain glass below continuous silver blades.
    for y in (3.846,7.472,10.392):
        f.pane(0,y,.369,50.883,.108,'#b4bdbe')
    for u in np.linspace(-25.176,25.176,26):f.pane(u,6.32,.353,.067,12.196,'#748589')
    _portal(g,f)


def _portal(g,f):
    # The photographs show two cylindrical columns flanking a revolving
    # door. Side screens and joint lines stop where the drive canopy begins.
    f.box(0,5.953,1.229,24.189,11.721,.481,'#425663')
    for k in range(13):
        u=-10.718+k*1.7864
        f.pane(u,6.063,1.505,1.703,11.425,'#314d60' if k%3 else '#3d596a')
        f.pane(u,6.232,1.519,1.702,.069,'#889091')
    for k in range(-6,7):
        f.box(k*1.777,5.921,1.554,.074,11.389,.141,'#838f96')
    for u in (-11.977,-6.014,6.014,11.977):
        f.box(u,6.174,1.513,1.015,12.048,.985,'#a5adb0')
        for h in np.arange(1.179,12.106,1.472):f.pane(u,h,2.023,1.008,.034,'#737d84')
    for u in (-5.23,5.23):
        g.pipe(f.p(u,.169,3.076),f.p(u,11.823,3.076),.445,'patina:#b0b9bb',16)
        g.pipe(f.p(u,.196,3.076),f.p(u,.41,3.076),.491,'#919996',16)
    for u in np.linspace(-9.68,9.68,11):
        f.pane(u,7.441,1.526,1.892,3.038,'#3c5d71' if abs(u)<6.0 else '#3c5863')
    for u in (-9.034,9.034):
        for j in range(2):
            v=u+(j-.5)*1.74
            f.pane(v,1.738,1.594,1.607,2.766,'#3a5360')
            f.box(v,2.91,1.693,1.725,.097,.234,'#9aa7a9')
            f.box(v,1.503,1.682,.061,2.754,.132,'#74838c')
    for y in (3.548,5.667,8.958):
        f.pane(0,y,1.588,22.713,.107,'#a2aeaf')
    f.box(0,3.422,2.373,10.884,.585,1.581,'#b3bdbf')
    f.box(0,3.506,3.184,10.837,.266,.094,'#e0e1da')
    for u in (-4.231,-2.635,2.635,4.231):
        f.pane(u,1.779,2.288,1.502,3.053,'#2d4c5b')
        for sign in (-1,1):
            f.box(u+sign*.768,1.763,2.354,.065,3.083,.128,SILVER)
        f.box(u,1.311,2.366,1.478,.054,.076,'#c6c9c2')
    for i in range(20):
        a,b=i*pi/20,(i+1)*pi/20
        def pt(r,t,y):return f.p(r*cos(t),y,2.4+r*sin(t))
        for lo,hi,col in [(.187,.301,'#9fa6a6'),(.301,2.797,'#2f4755'),(2.797,3.211,'#b5bcb8')]:
            g.quad(pt(1.888,a,lo),pt(1.888,b,lo),pt(1.888,b,hi),pt(1.888,a,hi),col)
        if i%4==0:
            g.pipe(pt(1.91,a,.23),pt(1.91,a,2.871),.043,'#b6bebb',7)
        for h in (.355,1.316,2.801):g.beam(pt(1.901,a,h),pt(1.901,b,h),.047,.06,SILVER)
    f.box(0,.201,6.125,5.774,.031,3.409,'#737b7c')
    f.box(0,11.925,5.194,24.882,.54,8.851,'#8c969b')
    f.box(0,12.051,9.617,24.927,.824,.176,'#b8c1c2')
    f.box(0,12.207,5.115,24.864,.123,8.683,'#a6b6b8')
    for sign in (-1,1):f.box(sign*12.402,12.028,5.101,.174,.776,8.955,'#c3c9c8')
    for k in range(13):
        u=(k-6)*2.054
        f.box(u,11.577,5.431,.191,.321,8.444,'#a6b0b0')
        f.pane(u,12.061,9.726,.104,.804,'#7f898c')
    for j in range(4):
        f.box(0,11.58,2.01+j*2.366,24.707,.121,.108,'#7e8b92')
        for i in range(12):
            u=(i-5.5)*2.054
            a=f.p(u,11.605,2.686+j*1.899)
            g.pipe(a,(a[0],a[1]+.081,a[2]),.137,'#ebebde',8)

def _top(g,x,z,h,flip):
    # Long and short light strips follow the side-to-side pairs seen
    # in the overhead view. Duct and upstand heights are estimates.
    outer=1 if x>356 else -1
    def p(u,v):return x+u*outer,z+(v if not flip else 22.5-v)
    def r(u,v,w,d,y,t,c):
        X,Z=p(u,v)
        g.box(X,h+y,Z,w,t,d,c)
    r(0,11.25,50.332,21.821,.043,.071,'#a4a196')
    for u in (10.893,-.817,-18.182):
        r(u,11.231,.096,21.521,.092,.029,'#85867d')
    r(5.163,5.352,29.636,3.103,.69,1.285,'#c4c2b5')
    r(-4.745,11.252,3.067,9.561,.775,1.362,'#c9c7bb')
    r(4.451,15.701,21.55,2.634,.752,1.375,'#c6c5b6')
    r(16.852,11.123,6.88,8.368,.983,1.834,'#a3a59b')
    r(16.852,11.123,7.273,8.643,1.968,.187,'#ccc9b9')
    for u in (15.281,18.383):
        for v in (9.513,12.789):
            X,Z=p(u,v)
            g.disk(X,Z,1.247,h+2.078,'#60676a',16)
            g.arc(X,Z,1.29,h+2.115,.142,'#d3d0bf',n=16)
            for k in range(6):
                g.stroke(X,Z,X+1.18*cos(k*pi/3),Z+1.18*sin(k*pi/3),h+2.124,.073,'#bfc3b6')
    r(-15.166,12.918,11.849,10.551,.448,.739,'#999f97')
    r(-15.166,12.918,11.689,10.339,.853,.096,'#596e76')
    for u in np.linspace(-20.937,-9.351,10):r(u,12.918,.147,10.584,.959,.147,'#b7bcb2')
    for v in np.linspace(7.941,17.931,5):r(-15.132,v,11.873,.113,.953,.114,'#b7bbb5')
    for u in (1.548,8.231):
        r(u,9.571,4.341,4.244,1.706,3.285,'#b5b4aa')
        r(u,9.571,4.543,4.416,3.423,.156,'#d4d0c1')
        r(u,9.571,3.769,3.565,3.514,.055,'#878d89')


def _court(s):
    g=s.static
    g.begin('Zhizhen | recessed connector and two pavement returns')
    f=Face(g,356,497,0,1)
    f.box(0,7.752,.261,43.807,15.32,.197,'#415662')
    for j in range(3):
        f.pane(0,3.02+j*4.805,.395,43.677,4.326,'#446574')
        f.box(0,5.308+j*4.805,.552,43.921,.322,.837,SILVER)
    for u in np.linspace(-21.744,21.744,23):f.box(u,7.441,.45,.147,14.217,.151,'#93a7ac')
    for sign in (-1,1):
        f.box(20.974*sign,7.912,1.075,.919,15.656,1.676,'#b0b7b8')
        f.box(10.681*sign,7.912,1.074,.724,15.656,1.746,'#c0c4c0')
    f.box(0,9.586,1.193,43.847,.439,2.156,'#b5bbba')
    f.box(0,14.903,1.157,43.709,.722,2.106,'#c4c7bf')
    # The roof extension terminates at the existing skylight, keeping the
    # edge shadow without a see-through strip in the exported model.
    g.box(356,13.265,484.734,42.095,.48,1.187,'#959d9e')
    door=Face(g,356,439,0,-1)
    for u in np.linspace(-19.677,19.677,11):
        door.pane(u,2.726,.267,.082,4.352,'#788180')
    front=unary_union([box(280.65,502.487,431.271,515.347),box(334.068,497.025,377.93,504.14)])
    for x in TOWERS:
        for sign in (-1,1):
            xx=x+sign*18.636
            p=box(xx-3.58,504.193,xx+3.58,513.137)
            front=front.difference(p)
            g.poly(p,.289,'#859353',.509)
            g.poly(p.buffer(.211,join_style=2).difference(p),.471,'stone:#b2aea5',.687)
            for j in range(9):
                s.place('Privet',xx-3.121+.785*j,.215,512.624,1.371*j,.801+.087*cos(j))
            s.place('Way tree',xx,.269,508.479,xx,.817)
        for side in (-1,1):
            for z in (505.383,510.657):
                xx=x+side*18.636
                for j in range(10):s.place('Privet',xx-3.027+j*.67,.214,z,.809*j,.716+.126*cos(j))
        for k in range(-6,7):
            if abs(k)<3:continue
            u=x+.984*k
            g.post(u,514.746,.187,.882,.096,'steel:#909899')
            g.post(u,514.746,.706,.784,.101,'#d0cfc4')
    surface(g,front,DECK,'#bdbcb7',2.384)
    g.poly(box(277.281,515.227,433.711,523.255),.091,'#747878',.339)
    for x in np.linspace(278.516,432.383,28):g.flat(x,519.15,2.039,.121,.112,'#d5d3c7')
    for x in TOWERS:
        for k in range(-3,4):g.flat(x+k*.801,519.231,.411,7.646,.128,'#e0dfd1')
        surface(g,box(x-3.037,523.226,x+3.037,532.446),.144,'#b6b6b1',1.402)
        s.protect(box(x-2.725,523.166,x+2.725,532.443),'South frontage crossing')
    # The setback at the centre faces a diagonal cut across the grass
    # strip. Fit it between the retained tree trunks rather than through one.
    middle=Polygon([(353.283,523.119),(357.242,523.119),(353.241,532.501),(349.284,532.501)])
    surface(g,middle,.143,'#b6b8b3',1.971)
    s.protect(middle,'Zhichun Road centre walk',.126)
    for k in range(-2,3):g.flat(355.214+k*.783,519.231,.407,7.647,.128,'#dfddd0')
    # Existing street trees and the sidewalk form the outer boundary.
    # Patch the empty strip between the original lawn edge and road.
    surface(g,box(274.835,532.289,435.927,545.275),.116,'#b1b0a6',2.833,.028,-.647)
    for x in [272.901,439.198]:
        surface(g,box(x-1.747,418.365,x+1.746,533.033),.133,'#b6b7af',2.913)
        surface(g,box(min(277.286,x),515.462,max(433.706,x),522.91).difference(
            box(277.16,515.127,433.71,523.52)),.104,'#9e9d93',2.51)
        surface(g,box(min(277.196,x),418.293,max(432.71,x),421.427).difference(
            box(277.124,415.889,432.81,422.16)),.099,'#a09f96',2.43)
    for i in (0,1,2,3):
        x=(283.561,331.024,381.08,426.431)[i]
        g.box(x,.429,514.639,.42,.512,.414,'#7b8284')
        g.post(x,514.639,.608,7.443,.088,'#aab2ae',10)
        g.pipe((x,7.42,514.639),(x,7.961,515.721),.063,'#b4bab9',9)
        g.box(x,7.903,515.854,.397,.147,.728,'#777d80')
        g.box(x,7.821,515.923,.332,.035,.491,'#dfdac4')
    g.poly(box(277.16,416.186,432.757,421.474),.069,'#7c8181',.285)
    for x in TOWERS:
        surface(g,box(x-16.19,421.425,x+16.19,432.986),.169,'#b6b6b1',2.591)
        f=Face(g,x,433,0,-1)
        for u in (-7.11,-3.551,0,3.551,7.11):
            f.box(u,2.302,.876,.099,4.257,.195,'#60757d')
        f.box(0,4.532,1.388,15.178,.237,2.983,'#9aa4a7')
        f.pane(0,2.221,.806,14.429,4.145,'#325062')
        f.pane(0,1.387,.996,14.157,.077,'#a9b0ad')
    s.protect(box(280.683,502.413,431.296,515.364),'Zhizhen entrance forecourt')


def build(s):
    assert s.key=='xueyuan'
    change=_retire(s)
    g=s.static
    for x in TOWERS:
        _front(g,x,-1 if x<356 else 1)
        g.begin('Zhizhen | top units '+str(x))
        for z,h,flip in [(433,73.9,False),(480,99.,True)]:_top(g,x,z,h,flip)
    _court(s)
    s.notes.append(dict(section='Zhizhen | street side, stepped towers and forecourt',
                        evidence='evidence/walk-park.json',replaced=change))
    return views(REC,'walkpark')


def catalog(byid,add,ref,pose):
    b=attach(byid,ref,REC,'KJ104',['street','door','outer','north','roof','property'],'TECH')
    b.update(status='临街双塔与校园一侧有图像',geometryUpdated=True,
             facade='沿知春路可见两座高塔外侧的深色长窗，银色竖框延伸到红字顶带。门前有齐平挑篷，北面保留英文楼顶标志。',
             roof='两排塔楼分高低，低区由短廊相连。四处楼顶分别有转折的浅色条带和低矮突出物。',
             limits='门厅、楼顶和广场以实景近似。两侧雨篷取同一组图的形式，东段题字为低清图辨读。未核实楼座划分、现行门牌或通行状态。',
             latestChange='补临街竖框、侧向凹窗、入口挑篷和屋面折线，门廊接上知春路一侧的场地。')
    b['aliases']=list(dict.fromkeys(b['aliases']+['北航致真','致真大厦南侧','知春路致真大厦']))
