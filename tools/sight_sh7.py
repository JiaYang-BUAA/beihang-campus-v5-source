"""Public plaza at the east end of the fourth west residence court."""
import json
from pathlib import Path
from math import pi,cos,sin
import numpy as np
from shapely import Polygon,Point,box
from refine_sh import _Face,_glazing
from sight_sh6 import views,register,border,SHRUB

FILE='evidence/sight-sh7.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
LEVEL=.18
STONE='#d6d1c5'
GROUT='#a6a59c'
FRAME='#3b484c'


def _north(g):
    # Keep the original narrow glazed bay behind the central double pier.
    # The two faces do not project as far as the open passage on no. 8.
    f=_Face(g,-374.625,-213.47,'north')
    for side in (-1,1):
        mid=side*2.083
        f.block(mid,16.09,.521,1.93,31.98,1.232,STONE)
        for x in (-.381,.358):
            f.pane(mid+x,16.146,1.151,.015,31.805,'#aeaea4')
        for j in range(1,31):
            h=j*1.062
            f.pane(mid,h,1.153,1.919,.016,GROUT)
            for a in (-.961,.961):
                f.block(mid+a,h,.54,.021,.016,1.215,GROUT)
        f.block(mid,.365,.564,1.947,.392,1.192,'#9b9a91')
    for j in range(1,10):
        h=3.2*j
        f.block(0,h+.245,.201,2.284,.806,.391,STONE)
        f.pane(0,h+.242,.406,2.225,.023,GROUT)
        f.pane(0,h+1.885,.152,2.274,2.353,'pane:'+('#56778b','#63818f')[j%2])
        for u in (-1.061,0,1.061):
            f.block(u,h+1.877,.215,.072,2.458,.123,FRAME)
        for y in (.76,2.347,3.029):
            f.block(0,h+y,.212,2.225,.072,.137,FRAME)
    # A dark, shallow framed vestibule, viewed only from the plaza.
    _glazing(f,2.201,LEVEL+.014,2.895,.689,4,2)
    for s in (-1,1):
        f.block(s*1.162,1.546,1.078,.134,2.769,1.299,'#3e4745')
        f.block(s*1.134,1.663,1.712,.078,2.627,.114,'#283639')
    f.block(0,2.998,1.196,2.911,.228,1.443,'#76776f')
    f.block(0,3.038,1.919,2.948,.154,.039,'#cccbc0')
    f.block(0,.199,.995,2.756,.057,1.752,'#9f9c92')
    f.block(0,.247,1.263,2.446,.045,1.261,'#727777')
    # Blue letters are indistinct in the panorama. The building identity
    # is taken from the existing plan. Do not transcribe unreadable text.
    f.block(1.834,3.187,1.167,.706,.192,.059,'#e1ddd4')
    for k,w in enumerate((.125,.087,.091,.128)):
        f.pane(1.617+.144*k,3.184,1.213,w,.104 if k else .153,'#234c7a')
    # Bands now turn across a neutral-coloured opening, without changing
    # any of the original strips or window edges outside the observed side.
    for n in range(-3,4):
        if n==0:continue
        u=6.25*n
        for j in range(10):
            h=3.2*j
            for sign in (-1,1):
                f.pane(u+sign*1.904,h+1.645,.132,.586,1.594,'#46545a')
                f.block(u+sign*1.611,h+1.645,.156,.067,1.645,.077,FRAME)
            for v in (-1.9,-.924,0.,.978,1.9):
                f.pane(u+v,h+.721,.587,.037,.694,'#dedace')
            f.block(u,h+2.598,.231,4.967,.226,.433,'#c0bdae')


def _board(g,u,y,z,scale=1.):
    # Flat colour swatches echo the printed layout. No floor plans, codes,
    # or inferred wayfinding details are copied from the photographed sign.
    f=_Face(g,u,z,'east')
    def patch(x,h,w,t,c,d=.068):
        f.pane(x*scale,y+h*scale,d*scale,w*scale,t*scale,c)
    f.block(0,y+.943*scale,0,2.802*scale,1.886*scale,.091*scale,'#e4e6e2')
    patch(0,1.652,2.801,.041,'#366397')
    patch(0,.283,2.801,.021,'#5b7592')
    for a,h,w in [(-.896,1.752,.659),(.784,1.748,.871),(-.95,.174,.422),(.15,.174,.671)]:
        patch(a,h,w,.031,'#4c6982')
    cols=('#5887aa','#81a08d','#72aec2','#dfac68','#c18a9c','#8eb9bc')
    for j,u in enumerate((-.853,.142)):
        for k in range(4):
            x=u+.086*sin(k*4.816)
            patch(x,1.442-.263*k,.548+.051*cos(.732+k),.157,cols[(k+2*j)%6])
            patch(x-.25,1.296-.263*k,.084,.116,cols[(k+2*j)%6])
            patch(x+.097,1.442-.263*k,.224,.053,'#f1eee0',.076)
    for k in range(8):
        patch(.89,1.494-.129*k,.061,.06,cols[k%6])
        patch(1.104,1.494-.129*k,.271,.025,'#9ca9b3')


def _round_light(g,x,z,y,r=1.):
    g.post(x,z,y-.002,y+.093,.144*r,'#686e68',9)
    g.post(x,z,y+.072,y+2.791*r,.048*r,'#888e87',8)
    g.post(x,z,y+2.746*r,y+2.961*r,.093*r,'#7f8980',9)
    for k in range(3):
        a=k*2*pi/3
        g.pipe((x,y+2.903*r,z),(x+.236*r*cos(a),y+3.177*r,z+.236*r*sin(a)),.021*r,'#888e84',5)
    top=y+3.217*r
    circle=Point(x,z)
    ring=circle.buffer(.366*r,quad_segs=6).difference(circle.buffer(.191*r,quad_segs=6))
    g.poly(ring,top,'#899088',.065)
    g.poly(ring,top-.067,'#d7d3ab')

def _yard(s):
    g=s.static
    g.begin('Shahe | apartment 8 and 9 entrance paving')
    # Maintain the previous slab and stairs around the opening. The base
    # meadow ended 24 cm below the court plaza and continued to both doors.
    top=.211
    p=box(-374.024,-249.694,-351.124,-213.505).union(box(-390.254,-220.34,-373.97,-213.505))
    g.poly(p,top,'#c5c5bd',.28)
    # Join the existing sidewalk with a shallow fall. Its edge runs on a
    # slight bearing. Give the outdoor terrace a small overlap at this join.
    def plane(a,b,c,d,col,bias=.0):
        def v(x,z):
            h=(top+.006)+(x+351.124)/6.01*(.087-top)
            return (x,h+bias,z)
        g.quad(v(a,b),v(a,d),v(c,d),v(c,b),col)
    plane(-351.124,-249.69,-345.011,-213.503,'#c3c4bd')
    for j in range(30):
        z=-249.405+j*1.213
        g.flat(-362.562,z,22.84,.016,top+.009,'#a0a5a1')
        plane(-351.125,z-.008,-345.011,z+.008,'#9fa4a0',.012)
        if z> -220.25:g.flat(-382.108,z,16.242,.016,top+.009,'#a0a5a1')
    for j in range(37):
        x=-390.137+j*1.08
        if x< -374.024:g.flat(x,-216.932,.017,6.722,top+.01,'#adb1ab')
        elif x< -351.124:g.flat(x,-231.554,.017,35.992,top+.01,'#adb1ab')
        else:plane(x-.008,-249.59,x+.008,-213.62,'#a3a7a1',.013)
    for z,a,b in [(-232.866,-374.014,-361.044),(-238.056,-374.007,-351.133),(-227.79,-374.007,-351.133)]:
        g.flat((a+b)/2,z,b-a,.462,top+.018,'#939791')
    _board(g,-373.88,top,-232.866)
    for z in (-237.73,-236.677):
        _board(g,-374.021,.497,z,.333)
    # The narrow side walk follows the edge of apartment 9.
    g.flat(-374.606,-217.93,.462,4.583,top+.018,'#989994')
    g.flat(-374.605,-222.006,.462,3.469,.197,'#959993')
    # The five displaced trunks and crowns originally crossed the plaza.
    # Preserve the trees, bringing them to the planted pockets south of the
    # canteen, clear of the white paving in this scene.
    for i,(x,z) in enumerate(((-295.7,-236.84),(-291.47,-211.588),(-285.5,-217.92),
                              (-278.7,-216.2),(-268.5,-233.4)),1042):
        for n in (1,2):
            assert abs(s.inst[n][i,2]+239.)<1.4
            s.inst[n][i,[0,2]]=[x,z]
    # Two existing solid-head lamps stood directly in front of the small
    # signs. Keep them on the outer planted corners of the same court.
    for i,x,z in [(26,-367.957,-245.592),(27,-367.812,-216.655)]:
        a,b,c,angle,scale=s.places['Garden disc lights'][i]
        assert abs(a+373.60)<.002 and abs(abs(c+232.42)-5.89)<.005
        s.places['Garden disc lights'][i]=(x,.313,z,angle,scale)
    for sign,pts in [
            (1,[(-371.323,-214.194),(-352.102,-214.194),(-351.505,-217.619),(-364.176,-219.315),(-370.053,-218.395)]),
            (-1,[(-369.257,-249.624),(-351.509,-249.624),(-351.512,-244.072),(-362.709,-242.461),(-369.257,-244.504)])]:
        bed=Polygon(pts).buffer(-1.024,join_style=2).buffer(1.024,quad_segs=5)
        g.poly(bed,.313,'lawn:#789549',.121)
        edge=box(-371.43,-216.532,-352.,-215.075) if sign>0 else box(-369.55,-248.874,-351.534,-247.325)
        strip=bed.intersection(edge)
        border(s,strip,.313,.706,[(-366.252 if sign>0 else -366.12, -215.752 if sign>0 else -247.946),
               (-363.136,-215.792 if sign>0 else -248.103),(-357.823,-215.764 if sign>0 else -247.91)],81+sign)
        for i in range(5):
            x=-365.806+i*2.933
            z=-217.226+.121*i if sign>0 else -245.124-.218*i
            if bed.contains(Point(x,z)):s.place('Privet',x,.313,z,2.478*i,1.237+.21*cos(i))
    # Rounded end facing the directory. The two paths continue either
    # side, with medium-green turf between the lower perimeter plantings.
    green=Polygon([(-362.27,-234.275),(-355.162,-237.048),(-351.333,-237.372),
                   (-351.333,-224.186),(-357.512,-225.005),(-362.541,-229.912)])
    green=green.buffer(-1.858,join_style=2).buffer(1.858,quad_segs=9)
    g.poly(green,.283,'lawn:#739446',.093)
    for i in range(2):
        strip=green.difference(green.buffer(-1.384)).intersection(
            box(-363.,-237.31,-353.763,-234.831) if i else box(-361.317,-229.63,-351.442,-224.208))
        border(s,strip,.283,.658,(),83+i)
    for i,(x,z) in enumerate(((-360.37,-230.19),(-355.22,-235.821),(-355.94,-227.301))):
        if green.contains(Point(x,z)):s.place(SHRUB,x,.326 if i==1 else .283,z,.676*i,1.16)
    for x,z,y,r in [(-361.867,-232.433,.283,1.02),(-354.004,-243.669,top,.98),(-359.84,-217.93,.313,.94)]:
        _round_light(g,x,z,y,r)


def _strip(s):
    def ochre(m,t,lo,hi,mid):
        return (lo[:,0]>-383.6)&(hi[:,0]<-365.7)&(lo[:,2]>-213.749)&(hi[:,2]<-213.32)
    s.edit({38},ochre,'Shahe | north courtyard ochre surrounds')


def catalog(byid,add,ref,pose):
    b=byid['SS209']
    b['facade']='朝第四院一侧，玻璃门上有一道短檐。两侧的浅色墙垛向上延伸，夹住分层的窄窗。'
    b['latestChange']='在第四院旁恢复朝北门廊外观。旧图中的橙色窗套在全景可见的两列窗边改为浅色。'
    b['limits']+=' 门扇数和檐深按全景比例估计，不转写模糊字样。'
    b=byid['SH-WEST']
    b['latestChange']='第四院东边有一块白色导览牌，路面由原来的断面低地改为浅灰石板广场，环形灯旁留出草坪。'
    b['limits']+=' 广场板缝和坡度按临近尺寸估计，白色立板只表示外观。'
    byid['SS208']['latestChange']='架空过厅前的广场延伸到临街步道。转角有绿篱、草坪和环形灯。'


def build(s):
    if s.key!='shahe':return []
    register(s)
    _strip(s)
    g=s.static
    g.begin('Shahe | north entrance of apartment 9')
    _north(g)
    _yard(s)
    s.notes.append(dict(section='Shahe | fourth court east terrace and apartment 9',evidence=FILE,
        note='仅地面铺装和门廊外观。东端楼梯口与既有架空过厅保留。立板用色块概括，图例、内部分区和二维码不复刻。'))
    return views(7,SRC,[
        ('SH-WEST','第四院前的导览牌','directory',[-374.21,2.014,-232.89],[-365.789,1.809,-232.811],58,'front',
         '白色导览牌在临空栏杆前，与铺装中间的深灰带对齐。视线往左是下行台阶，往右是通往架空过厅的广场。'),
        ('SS209','9 公寓朝向第四院的门廊','nine',[-374.645,5.414,-213.973],[-366.483,1.85,-232.872],48,'front',
         '沿广场看向九公寓，浅色墙垛夹着一列较窄的窗。首层玻璃门前有一段短檐，附近的窗边为浅色。'),
        ('SS209','窄窗下的玻璃门','door',[-374.625,2.446,-214.751],[-373.165,1.807,-222.473],42,'front',
         '下方深色玻璃与上方分层窗共用一条中线。蓝色小标记只表现轮廓，没有填写看不清的文字。'),
        ('SS208','从广场看架空过厅','pass',[-379.164,4.164,-249.912],[-365.081,1.872,-232.704],51,'front',
         '从栏杆旁向斜前方看，先经过深浅相间的石板路，再到绿篱和浅色过厅。门洞与临空楼梯分开。'),
        ('SH-WEST','环形灯和弧形草坪','garden',[-355.458,2.718,-232.161],[-366.337,1.733,-232.88],58,'front',
         '背对导览牌，路面在圆头绿岛两侧展开。草边是一盏中间镂空的环形灯，对面能看见西区食堂。'),
        ('SS208','转角绿地与玻璃竖带','edge',[-359.365,5.046,-248.623],[-366.136,1.942,-232.202],51,'front',
         '低矮草坪沿楼前转向东侧，深色细框玻璃两旁有橙色凹边。左侧连着 8 公寓的架空过厅。')])
