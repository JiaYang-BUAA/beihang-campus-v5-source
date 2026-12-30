"""Apartment 8. Glazed corner, returning balcony strips and street garden."""
import json
from pathlib import Path
from math import sin,cos
import numpy as np
from shapely import Polygon,Point,box
from refine_sh import _Face
from sight_sh6 import views,register,border
from sight_sh7 import _round_light

FILE='evidence/sight-sh8.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
FRAME='#293c47'
CREAM='#dbd5c5'
LIGHT='#e3ddcf'
BRONZE='#ad552d'


def _glass(f,u,width,n=5):
    # One panel at each floor has a finer, dark inset. Match the adjacent
    # ten-storey frame rather than extending the previous uniform grid.
    pitch=width/n
    for j in range(10):
        h=.164+j*3.181
        f.block(u,h+1.575,.115,width,3.175,.156,'#3f545e')
        for i in range(n):
            x=u+(i+.5-.5*n)*pitch
            f.pane(x,h+1.604,.214,pitch-.058,2.910,
                   'pane:'+('#537594','#587d93','#5c7b8f','#53768a')[(i+j%2)%4])
            if (i+.5)/n>.425 and (i+.5)/n<.619:
                f.pane(x,h+1.604,.235,pitch-.134,1.761,'#3e4b50')
                f.pane(x,h+1.604,.249,pitch-.253,1.616,'#5a6463')
                for k in range(8):
                    f.pane(x,h+.901+k*.201,.26,pitch-.271,.037,'#92978c')
        for y in (.088,2.612):
            f.block(u,h+y,.261,width,.097,.083,FRAME)
        f.pane(u,h+.681,.24,width,.069,FRAME)
        f.block(u,h+3.054,.279,width,.143,.097,'#263949')
    f.block(u,16.01,.041,width,31.841,.308,'#304656')
    for x in np.linspace(u-width/2,u+width/2,n+1):
        f.block(x,16.043,.269,.068,31.922,.108,FRAME)


def _return(f,u,w):
    # Deep horizontal rails with separate slats, a light bottom return
    # and a pair of blue lights between the darker side panels.
    f.block(u,16.013,.064,w,31.81,.178,CREAM)
    for j in range(10):
        h=.081+3.196*j
        f.block(u,h+1.564,.157,w-.583,2.048,.092,'#3f4a4d')
        for i in range(4):
            t=(w-.626)/4
            x=u+(i-1.5)*t
            f.pane(x,h+1.561,.217,t-.043,1.879,
                   'pane:'+('#4d6473','#617f91','#60879d','#485f6d')[i])
        f.block(u,h+2.772,.244,w-.464,.325,.302,'#c5beaf')
        f.block(u,h+.318,.396,w-.437,.214,.654,'#cec9ba')
        f.pane(u,h+.711,.691,w-.492,.583,'#837f73')
        for k in range(6):
            f.block(u,h+.472+.097*k,.718,w-.474,.049,.057,'#d7d0bc')
        for x in np.linspace(u-w/2+.245,u+w/2-.245,5):
            f.block(x,h+.714,.728,.034,.612,.071,LIGHT)
        for s in (-1,1):
            f.block(u+s*(w*.5-.095),h+1.598,.271,.176,3.179,.331,'#ded7c6')


def _street(s):
    def remove(m,t,lo,hi,mid):
        return ((lo[:,0]>-350.22)&(hi[:,0]<-350.041)&(lo[:,2]>-258.99)&(hi[:,2]<-257.809)&
                (lo[:,1]>.71)&(hi[:,1]<31.35))
    s.edit({33,34},remove,'Shahe | apartment 8 former end slits')
    g=s.static
    g.begin('Shahe | apartment 8 glazed return')
    # The wall visible beyond the long seat was still a blank gable.
    f=_Face(g,-350.2,0,'east')
    _glass(f,253.163,4.701)
    _return(f,258.114,5.115)
    _return(f,263.409,5.385)
    _glass(f,294.7375,3.313,4)
    # Wrap the curtain wall around the south-eastern corner and articulate
    # the second glazed bay next to the orange recesses in the same view.
    fs=_Face(g,0,-250.75,'south')
    _glass(fs,-353.431,5.578,6)
    _glass(fs,-366.236,5.376,6)
    g.box(-350.217,16.021,-250.803,.432,31.883,.422,'#324553')
    g.box(-350.027,16.026,-250.556,.126,31.886,.125,'#a6aca6')
    for j in range(10):
        h=3.2*j
        for i in (0,1,2,3,5,6,7):
            u=269.2375+6.375*i
            if i in (3,5):
                # Continue the exposed orange lining into the two tall
                # recesses flanking the narrow stair window.
                f.block(u,h+2.542,.351,5.183,.211,.492,BRONZE)
                for v in (-2.516,2.516):
                    f.block(u+v,h+1.634,.353,.178,1.999,.482,'#ba6434')
            else:
                f.block(u,h+2.605,.279,4.981,.237,.408,'#c2bdad')
            for side in (-1,1):
                v=side*2.029
                f.pane(u+v,h+1.679,.136,.639,1.483,'#3e505a')
                f.pane(u+side*1.671,h+1.668,.162,.058,1.528,FRAME)
                f.pane(u+side*1.212,h+1.716,.144,.795,1.451,'pane:#54738b')
            for x in np.linspace(u-2.388,u+2.388,5):
                f.pane(x,h+.671,.704,.042,.598,'#d7d6ca')
            for y in (.496,.644,.785,.916):
                f.pane(u,h+y,.683,4.814,.037,'#ada896')
    g.begin('Shahe | apartment 8 pale sill seams')
    for x in (-363.135,-356.401,-350.528):
        for j in range(1,30):
            fs.pane(x,.073+j*1.069,.61,.267,.019,'#9c9d91')

def _seat(g):
    # In the photo both end walls slope down outside the long timber seat.
    # Build from a section in the plane of the white back, retaining the
    # full pedestrian strip and both characteristic sloping cheeks.
    x,X=-345.713,-345.357
    section=[(-276.423,.111),(-274.946,1.187),(-264.135,1.187),(-262.602,.111)]
    for xx,normal in ((x,1),(X,-1)):
        line=[(xx,h,z)for z,h in section]
        g.quad(*(line if normal==1 else line[::-1]),'#c8bfb1' if normal==1 else '#d7cabc')
    for (z,h),(Z,H) in zip(section,section[1:]):
        g.quad((x,h,z),(x,H,Z),(X,H,Z),(X,h,z),'#ddd4c6')
    g.box(-345.013,.459,-269.517,.666,.126,10.309,'#845643')
    for i in range(4):
        g.box(-345.224+.148*i,.535,-269.517,.138,.058,10.286,'#ad7152' if i%2 else '#b87b59')
    for z in np.linspace(-274.382,-264.629,6):
        g.box(-345.124,.291,z,.366,.392,.104,'#5d544c')
        g.box(-345.012,.391,z,.633,.063,.113,'#665546')
    for z in np.linspace(-274.59,-264.455,7):
        g.box(-345.339,.813,z,.012,.561,.017,'#a99c8e')


def _garden(s):
    g=s.static
    g.begin('Shahe | apartment 8 linear street garden and seat')
    # The original path on this side of the street stays in place.
    # Stone strips lap it along the curb, clear of the existing light pole.
    kerb=lambda z:-337.92-1.42*(z+330.)/146.4-3.661
    walk=lambda z:kerb(z)-3.227
    p=Polygon([(walk(-315.12),-315.12),(kerb(-315.12),-315.12),
               (kerb(-249.694),-249.694),(walk(-249.694),-249.694)])
    g.poly(p,.094,'#c6c1b6',.024)
    for z in np.arange(-314.854,-249.843,.965):
        g.flat(kerb(z)-1.606,z,3.21,.019,.105,'#a2a49e')
    for i in range(1,4):
        g.stroke(kerb(-315.12)-i*.802,-315.116,kerb(-249.694)-i*.802,-249.695,.107,.02,'#a2a49e')
    for z in (-276.556,-262.416):
        g.flat(kerb(z)-1.551,z,3.046,.397,.114,'#a19287')
    grass=Polygon([(-349.453,-315.13),(walk(-315.13)-.018,-315.13),
                   (walk(-249.719)-.013,-249.719),(-349.444,-249.719)])
    g.poly(grass,.135,'lawn:#719745',.211)
    # Form a broad low bank out of the existing narrow grass verge.
    a=Polygon([(-349.309,-313.671),(-346.935,-311.494),(-346.023,-299.33),
               (-347.991,-292.482),(-346.285,-284.564),(-345.86,-274.158),
               (-346.03,-263.977),(-346.998,-255.407),(-349.303,-252.266)])
    a=a.buffer(-.433,join_style=2).buffer(.433,quad_segs=4)
    g.poly(a,.271,'lawn:#7b9b48',.15)
    hedge=box(-349.016,-311.037,-347.886,-254.397).intersection(a.buffer(-.053))
    border(s,hedge,.271,.678,[(-348.269,z)for z in np.linspace(-307.,-258.,13)],113)
    for i in range(36):
        x=-347.441+.169*cos(i*.776)
        z=-310.68+1.535*i
        if a.contains(Point(x,z)):s.place('Privet',x,.271,z,2.397*i,1.012+.096*cos(i))
    for z in (-304.81,-285.221,-260.779):
        low=Polygon([(-347.947,z-1.228),(-346.768,z-2.104),
                     (-345.855,z+3.316),(-346.961,z+3.748)]).difference(a)
        if low.area>1.2:border(s,low,.135,.71,(),125)
    _round_light(g,-346.113,-255.452,.135,.968)
    _seat(g)


def catalog(byid,add,ref,pose):
    b=byid['SS208']
    b['facade']='广场一侧有架空过厅，往东是两道窄长的玻璃窗带。玻璃在街角折到东面，向北接上成排横窗和浅色栏板，下面是低绿篱与一条木面长凳。'
    b['latestChange']='把东南角原有的单列小窗改成转角玻璃和两列水平窗。浅色靠背的两端斜落到步道边。'
    b['limits']+=' 立面的层数和主窗跨沿用原模型。转角分格、座板颜色、座凳长度与种植坡度均为估计。'


def build(s):
    if s.key!='shahe':return []
    register(s)
    _street(s)
    _garden(s)
    s.notes.append(dict(section='Shahe | apartment 8 street corner and long seat',evidence=FILE,
        note='食堂和学生生活区两处室外全景分别拍到玻璃街角的两面和路边低篱。浅色长靠背以斜边收口。'))
    return views(8,SRC,[
        ('SS208','临街玻璃转角','corner',[-350.22,8.449,-256.137],[-337.829,1.687,-266.135],54,'side',
         '从食堂西边看向街角，左侧玻璃向南折回广场一侧。右侧两列横窗下有浅色栏板。'),
        ('SS208','朝向食堂的成排窗带','row',[-350.167,10.137,-281.843],[-331.121,1.813,-270.316],59,'side',
         '顺着木座上方的一排横窗向北看，橙色凹边之间夹着一道深色竖窗。伸出的浅色栏板沿窗下排列。'),
        ('SS208','人行道边的长木座','seat',[-345.302,.926,-269.582],[-334.336,1.521,-270.973],42,'side',
         '木色座板贴着浅色长靠背布置，靠背两头斜向地面。后面有连续的绿篱和零散较高的枝叶。'),
        ('SS208','从长座看绿篱和街角','slope',[-345.625,1.864,-260.776],[-342.809,1.685,-276.949],47,'side',
         '沿人行道看过去，矮墙尽头露出一块草坡。过了楼角，步道通向公寓前的广场。'),
        ('SS208','从广场看两道玻璃','glass',[-359.534,8.504,-250.659],[-370.094,2.918,-230.764],52,'other',
         '从过厅向右数，两道竖向玻璃被一列带橙色凹边的横窗隔开。长窗中的深色小格形成上下相接的竖带。')])
