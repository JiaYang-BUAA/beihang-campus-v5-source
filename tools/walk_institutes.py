"""Halls 4, 5 and 11. Entrance locations and roof massing, not surveyed plans.

Storey bands follow the old model in the absence of separate elevation
drawings. The south shed at Hall 5 remains a separate mesh island.
"""
from math import atan2,cos,sin,pi,hypot
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
import numpy as np
from sitekit import ROOT,read
from refine_xy import Face
from walk_street import (place,replace,glazing,portal,inset,surround,course,
                         surface,metadata,attach,views)

REC=read(ROOT/'evidence/walk-inst.json')
H4=Polygon([(361.61,-479),(385,-479),(385,-469.43),(375.23,-469.43),
            (375.23,-431.818),(385,-431.818),(385,-421),(361.61,-421),
            (361.61,-431.059),(358,-431.059),(358,-468.18),(361.61,-468.18)])
H5=box(336,-135,355,-104)
H5S=box(337,-97,354,-80)
H11=Polygon([(29,445),(60,445),(60,463.674),(29,468.764)])
H4Z=-450.703
H5X=345.45
H11Z=455.68
SILL='#a39f96'
GREY='#949894'
TINT='#b8bcb6'
RIDGE='#646e70'


def _sash(g,k):
    # One mesh for every repeat of this window in a hall. Follow old
    # rhythms without overlaying new frames on the V4 dark rectangles.
    f=Face(g,0,0,0,1)
    w,h,frame,glass={4:(2.763,2.085,'#b4babe','#3c5869'),
                     5:(2.689,1.969,'#acaeaa','#405962'),
                     11:(2.663,1.924,'#a7b3b5','#3c5760')}[k]
    glazing(f,0,0,w,h,.028,frame,glass,k==5)
    if k!=5:
        for sign in (-1,1):f.pane(sign*w*.184,.016,.106,.059,h-.062,frame)
        f.pane(0,0,.132,w/3-.044,.053,'#b2bab8')
    else:
        for sign in (-1,1):
            f.pane(sign*w*.339,.622,.109,.044,h*.258,frame)
    f.box(0,h*.5+.132,.091,w+.413,.119,.242,'#c4c1b8')
    f.pane(0,-h*.5-.204,.042,w+.19,.088,'#98978b')


def _strip(s,k,start,end,n=0,omit=None,height=None):
    # Boundary runs clockwise on the x/z map. Front normal is (dz,-dx).
    x,z=start;X,Z=end
    length=hypot(X-x,Z-z)
    f=Face(s.static,(x+X)/2,(z+Z)/2,(Z-z)/length,(x-X)/length)
    storey={4:4.18,5:3.82,11:3.695}[k] if height is None else height
    count=4 if height is None else 2
    for j in range(count):
        y=storey*j+storey*.5+.169
        for i in range(n):
            u=(i-(n-1)/2)*((length-.978)/n)
            if j==0 and omit is not None and abs(u-omit)<2.78:continue
            if length/n>3.363:
                place(s,f,'Hall %d | window'%k,u,y)
            else:
                glazing(f,u,y,min(1.923,length/n-.513),1.8)
        if j:
            f.pane(0,y-.5*storey+.036,.021,length-.073,.067,'#a69f97')
        if k==4 and n>=5:
            for q in range(1,n):
                if q%2!=1:continue
                u=(q-n*.5)*(length-.978)/n
                if j==0 and omit is not None and abs(u-omit)<2.81:continue
                f.box(u,y-.062,.056,.218,storey-.136,.179,'#bdbbb3')
    return f


def _gutter(f,u,top):
    g=f.g
    g.pipe(f.p(u,.412,.207),f.p(u,top-.187,.207),.064,GREY,7)
    g.pipe(f.p(u,top-.195,.207),f.p(u,top-.012,.357),.072,GREY,7)
    g.pipe(f.p(u,.419,.207),f.p(u,.214,.491),.068,GREY,7)
    for y in np.linspace(.696,top-.521,7):
        f.box(u,y,.132,.166,.065,.302,'#747f81')


def _entry(f,grade,k):
    # Exterior landing only. Leaf count and canopy projection are indicative.
    g=f.g
    b=grade+.247
    portal(f,b,3.328,2.973,-.51,'#949f9e' if k!=11 else '#747e7d')
    f.box(0,b+3.137,-.232,3.483,.275,.513,'#9a9c93')
    f.box(0,b+3.115,.872,4.673,.183,1.922,'#c5c2b9')
    f.box(0,b+3.163,1.852,4.753,.151,.101,'#939c99')
    f.box(0,b+3.226,.922,4.43,.056,1.707,'#8f9ea0')
    for sign in (-1,1):
        u=sign*1.865
        f.box(u,(3.163+b)/2,.062,.265,3.154-b,.358,'#b1aca0')
        for y in np.linspace(1.019,2.756,4):
            f.pane(u,y,.249,.263,.023,'#97978d')
        g.beam(f.p(u,b+2.371,.178),f.p(u,b+3.045,1.517),.079,.077,'#7e8887')
        f.box(u,b+2.963,.899,.07,.127,1.594,'#8e9391')
    for i in range(2):
        y=b-.013-.122*i
        w=1.393 if not i else .391
        u=.603 if not i else 1.485
        f.box(0,(y-.153)/2,u,4.784+i*.237,y+.153,w,'stone:#ada99d')
        f.box(0,y-.02,u+w/2-.018,4.829+i*.229,.058,.078,'#c3bfb4')
    # Omit a sign and building number where the inscription is unknown.
    f.box(0,b+2.923,.904,.388,.063,.217,'#ebe5d2')


def _fourth(s):
    g=s.static
    g.begin('Fourth hall | setback, raised strip and west threshold')
    f=Face(g,358,H4Z,-1,0)
    inset(g,H4,f,3.446,.677,3.506,16.902,'stone:#c5c2b7',.587)
    points=list(H4.exterior.coords)
    lengths=[5,2,2,8,2,2,5,2,1,9,1,2]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        wall=_strip(s,4,a,b,lengths[i],H4Z-(a[1]+b[1])/2 if i==9 else None)
        if i in (0,3,6,9):
            for sign in (-1,1):_gutter(wall,sign*(hypot(b[0]-a[0],b[1]-a[1])/2-.342),16.91)
    # Preserve the cut-in facing the neighbouring high-rise. A pale
    # streak further east is too ambiguous to assert a separate building.
    course(g,H4,16.902,'#9d998e','#b1a998',.336)
    mid=box(358.781,-467.911,374.539,-431.657)
    course(g,mid,17.192,'#948d7d','#b6b1a6',.303)
    g.poly(mid,17.158,'stone:#aaa697',.256)
    g.poly(box(362.19,-478.537,384.155,-470.018),17.107,'#a7a18e',.183)
    g.poly(box(362.293,-431.122,384.365,-421.671),17.05,'#bcb6a6',.128)
    for x,z,X,Z,y,col in [(359.16,-465.383,360.88,-457.82,17.579,'#80949c'),
                           (360.887,-440.951,366.94,-432.333,17.333,'#868578'),
                           (366.834,-477.22,382.93,-473.37,17.237,'#96937e')]:
        g.poly(box(x,z,X,Z),y,col,y-17.031)
        g.poly(box(x-.058,z-.084,X+.063,Z+.068).difference(box(x+.128,z+.121,X-.117,Z-.119)),
               y+.046,'#b2b0a5',.136)
    for z in np.linspace(-464.891,-458.227,6):g.flat(360.04,z,1.494,.065,17.596,'#cbd1c9')
    # One of the old court trees was standing in the newly located
    # threshold. Keep the same object in the planted edge north of it.
    row=s.places['Way tree']
    ids=[i for i,(x,y,z,*_) in enumerate(row)if abs(x-355.63)<.001 and abs(z+452.34)<.001]
    assert len(ids)==1
    i=ids[0]
    x,y,z,angle,scale=row[i]
    row[i]=(x,y,-457.23,angle,scale)
    _entry(f,.148,4)
    surface(g,box(353.12,H4Z-2.797,357.994,H4Z+2.797),.148,'#bab8ae',1.326)
    for sign in (-1,1):
        z=H4Z+sign*3.387
        g.box(355.874,.106,z,4.008,.508,1.016,'stone:#aaa89e')
        g.flat(355.874,z,3.836,.852,.366,'#788450')
        for j in range(6):s.place('Privet',354.307+j*.602,.306,z,j,.559+.063*cos(j))
    s.protect(box(353.12,H4Z-3.944,358.156,H4Z+3.944),'Fourth hall west')

def _hip(g,corners,ridge,low,high,colours):
    """Four sloping planes, end flashings, seams and a raised ridge."""
    a,b,c,d=[(x,low,z)for x,z in corners]
    p,q=[(x,high,z)if not h else (x,h[0],z)for x,z,*h in ridge]
    g.quad(b,c,q,p,colours[0])
    g.quad(d,a,p,q,colours[1])
    g.raw([a,b,p,c,d,q],[[0,1,2],[3,4,5]],colours[2])
    for u,v in [(a,b),(b,c),(c,d),(d,a),(a,p),(b,p),(c,q),(d,q),(p,q)]:
        g.beam(u,v,.148,.15,RIDGE)
    for u,v in ((b,c),(a,d)):
        for t in np.linspace(.054,.946,17):
            left=np.array(u)+(np.array(v)-u)*t
            right=np.array(p)+(np.array(q)-p)*t
            # Parallel lines end on either a hip or the ridge. Do not
            # converge the entire metal sheet towards one apex.
            k=int(abs(p[2]-q[2])>abs(p[0]-q[0]))*2
            along=(left[k]-p[k])/(q[k]-p[k])
            if 0<along<1:
                right=np.array(p)+(np.array(q)-p)*along
            else:
                end,start=(p,u)if along<=0 else(q,v)
                right=np.array(start)+(np.array(end)-start)*((left[k]-start[k])/(end[k]-start[k]))
            g.beam(left+[0,.019,0],right+[0,.019,0],.037,.039,'#808685')


def _fifth(s):
    g=s.static
    g.begin('Fifth hall | north entry, hipped roof and south outbuilding')
    door=Face(g,H5X,-135,0,-1)
    inset(g,H5,door,3.442,.669,3.697,15.479,'stone:#cbc5b6')
    for a,b,n,skip in [((336,-135),(355,-135),5,.05),((355,-135),(355,-104),7,None),
                        ((355,-104),(336,-104),4,None),((336,-104),(336,-135),7,None)]:
        f=_strip(s,5,a,b,n,skip)
        if n==7:
            for sign in (-1,1):_gutter(f,sign*15.092,15.549)
    g.box(345.5,15.446,-119.5,19.767,.28,31.723,'#b8b5a6')
    g.box(345.5,15.612,-119.5,19.951,.158,31.892,'#747f7e')
    _hip(g,[(335.51,-135.451),(355.49,-135.451),(355.49,-103.549),(335.51,-103.549)],
         [(345.5,-130.806),(345.5,-108.066)],15.701,17.387,['#7b827c','#727b77','#8b8f84'])
    surround(g,H5S,8.074,'stone:#c3bcb0',.616)
    points=[(337,-97),(354,-97),(354,-80),(337,-80),(337,-97)]
    for a,b in zip(points,points[1:]):_strip(s,5,a,b,4,None,3.918)
    course(g,H5S,8.074,'#b1ab9b','#9b9b91',.244)
    for j,(x,z) in enumerate([(342.32,-94.231),(347.481,-92.32),(345.074,-89.13)]):
        if j==0:
            g.box(x,8.239,z,6.74,.297,3.625,'#9babae')
            for u in np.arange(-3.1,3.3,.801):g.flat(x+u,z,.064,3.597,8.404,'#c6cdc3')
        else:
            g.box(x,8.474,z,.693,.749,1.059,'#989a8c')
            g.box(x,8.894,z,.907,.101,1.294,'#d2cec0')
    _entry(door,.217,5)
    surface(g,box(342.404,-138.393,348.703,-135.017),.217,'#c0beb1',1.44)
    # A narrow strip between the two separate roofs, returning past the
    # east wall. No through-route or door is claimed in the south volume.
    q=Polygon([(355.516,-138.358),(358.148,-138.358),(358.148,-86.11),
               (354.179,-86.11),(354.179,-89.592),(355.516,-89.592),
               (355.516,-99.183),(341.5,-99.183),(341.5,-101.888),(355.516,-101.888)])
    surface(g,q,.126,'#b8b5a8',2.065)
    g.poly(box(341.12,-102.482,350.942,-102.03),.273,'stone:#b2afa4',.453)
    for j in range(14):s.place('Privet',341.68+.671*j,.159,-102.498,j,.616+.089*cos(j))
    s.protect(box(342.184,-138.4,348.718,-134.978),'Fifth hall return')
    s.protect(q,'Fifth hall alley',.124)


def _eleventh(s):
    g=s.static
    g.begin('Eleventh hall | oblique south bay and east step')
    east=Face(g,60,H11Z,1,0)
    inset(g,H11,east,3.44,.644,3.46,15.039,'stone:#c8c7bd',.637)
    points=list(H11.exterior.coords)
    for j,(a,b,n) in enumerate(zip(points,points[1:],(7,5,7,5))):
        f=_strip(s,11,a,b,n,(445+463.674)/2-H11Z if j==1 else None)
        if j in (0,2):
            for sign in (-1,1):_gutter(f,sign*(hypot(b[0]-a[0],b[1]-a[1])/2-.405),15.193)
    # Trapezoidal roof shares the same edge as the oblique wall, including
    # its reveal normals. The small light patch is left opaque.
    g.poly(H11.buffer(.287,join_style=2),15.107,'#b2afa8',.192)
    g.poly(H11.buffer(.404,join_style=2),15.257,'#636b6a',.163)
    south=lambda x:469.303-(x-28.542)*5.282/31.91
    def spine(x):
        half=(south(x)-444.573)/2
        return x,444.573+half,15.273+.122*half
    _hip(g,[(28.542,469.303),(28.542,444.573),(60.452,444.573),(60.452,464.021)],
         [spine(32.951),spine(56.772)],15.273,16.616,['#6d7273','#757875','#82827c'])
    def panel(u,v):
        x=28.542+31.91*u
        dz=(south(x)-444.573)*v/2
        return (x,15.273+.122*dz+.053,south(x)-dz)
    g.quad(panel(.552,.51),panel(.632,.51),panel(.632,.687),panel(.552,.687),'#a4a7a2')
    _entry(east,.115,11)
    surface(g,box(60.017,H11Z-2.811,66.491,H11Z+2.811),.115,'#bdb9ac',1.593)
    for sg in (-1,1):
        z=H11Z+sg*3.653
        g.poly(box(60.572,z-.61,65.98,z+.61),.198,'stone:#9b978b',.385)
        g.flat(63.278,z,5.201,.966,.209,'#758151')
        for k in range(8):s.place('Privet',60.956+k*.671,.154,z,k,.603+.083*sin(k))
    s.protect(box(60.01,H11Z-4.278,66.494,H11Z+4.278),'Hall eleven east')


def build(s):
    assert s.key=='xueyuan'
    removed=replace(s,{
        'G104':((357.81,-479.19,385.19,-420.81,.049,17.57),836,None),
        'G105':((335.81,-135.2,355.18,-79.8,.049,16.19),584,None),
        'G111':((28.81,444.81,62.3,469.17,.049,15.69),508,None),
    },'Xueyuan | three institute shells with corresponding open map points')
    for k in (4,5,11):s.kit('Hall %d | window'%k,lambda g:_sash(g,k))
    _fourth(s)
    _fifth(s)
    _eleventh(s)
    s.notes.append(dict(section='G104, G105, G111 | building returns and entrances',
                        evidence='evidence/walk-inst.json',replaced=removed))
    return views(REC,'walkinst')


def catalog(byid,add,ref,pose):
    for num,bid,shape,h,t,e,facade,roof,limits,names in [
        ('four','G104',H4,17.625,[366.38,7.4,-450.578],[319.77,33.42,-431.898],
         '西墙中段有入口，隔着南北步道与第二馆相望。两端向东伸出，东墙中段退入。',
         '中段有一片深色长屋面，靠西留有蓝灰色窄带，南北短翼颜色稍浅。',
         '白色长条与世宁大厦间的关系难确定，未据此封闭东侧凹口。',['第四馆西侧','704 楼']),
        ('five','G105',[H5,H5S],17.485,[345.496,7.39,-119.5],[368.119,29.602,-151.228],
         '主屋北面入口朝向一号楼，南侧小屋与主屋之间有间隔。','北段是灰色四坡顶，南段为较低的近方形浅色屋面。',
         '南段是否另有楼号尚待核实，仍按相邻体量显示。',['第五馆北面']),
        ('eleven','G111',H11,16.825,[44.5,6.92,455.6],[84.487,21.129,463.538],
         '入口在校园南门西侧的纵路旁，朝东。南墙向东逐渐收进，西端更深。','沿东西向延伸的深色坡面有一处较浅色块。',
         '冬季阴影重，南墙依据公开地图和春季影像近似定位。未指定浅色屋面块用途。',['第十一馆东面'])]:
        b=attach(byid,ref,REC,bid,[num+'Entry',num+'Plan',num+'Roof','plan'],'INST')
        metadata(b,shape,h,facade,limits+'入口方向参考地图节点。没有完整正面实拍，层高沿用旧模型估算，门窗、铺地仅示意。',
                 names,target=t,view=[t,e],siteLens=dict(fov=49,aspect=1.278),roof=roof,
                 level='aerial',status='入口方位与屋面近似',latestChange=facade)
