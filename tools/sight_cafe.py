"""Yiwen Yayuan and the open terrace at Haitang Garden, west-facing.

The two-storey shell follows the registered outline of the former placeholder.
Bay spacing and joinery are visual estimates. The 2014 and later views show
different awnings. Use what can actually be read in the admissions panorama.
"""
from math import cos,sin,pi,tau
import numpy as np
from shapely.geometry import box,Point
from sitekit import ROOT,read
from sight_garden import bush

ID='东部附属建筑-05'
X=251.5
Z=-102.25
Z2=-83.65
EAVE=8.18
LAND=.661
GROUND=.171
STONE='stone:#d9dad7'
TRIM='#55555e'
BLUE='#263e52'
WINDOW='#d7d9d5'
GLASS='#385469'
TOP='#92545e'
STEP='stone:#817c7c'
EDGE='#b3b3ad'

def remove_original(s):
    def pick(m,t,a,b,c):
        return ((a[:,0]>251.336)&(b[:,0]<260.164)&(a[:,2]>-110.162)&(b[:,2]<-78.837)&
                (a[:,1]>.054)&(b[:,1]<8.195))
    i=len(s.strip)
    s.edit({59},pick,'Haitang cafe | superseded white block and blank window strips')
    assert sum(x['removed'] for x in s.strip[i:])==196

def casement(g):
    # A square maze grille covers the broad light. The narrow opening sash
    # is glazed separately, as it is in both the bookshop and garden views.
    def bay(x,y,z,a,b,c,color):g.box(x,y,z,a,b,c,color)
    bay(-.019,0,0,.033,1.873,1.479,'#65747c')
    bay(-.048,0,-.243,.026,1.756,.903,BLUE)
    bay(-.048,0,.487,.034,1.764,.391,GLASS)
    for z in (-.706,.242,.711):bay(-.071,0,z,.073,1.856,.048,WINDOW)
    for y in (-.895,.895):bay(-.07,y,0,.061,.056,1.459,WINDOW)
    bay(-.078,.293,.491,.052,.041,.406,WINDOW)
    bay(-.089,-.913,0,.218,.058,1.505,'#aaaca9')
    for y in (-.859,0.,.859):
        bay(-.112,y,-.238,.048,.037,.952,'#daddd7')
    # Hand-set lattice links. Stop pieces at each T junction.
    for row in (-1.,1.):
        def line(x0,y0,x1,y1):
            x=(x0+x1)*.0566-.238
            y=(y0+y1)*.0536*row
            d=abs(x1-x0)*.1132+.025
            h=abs(y1-y0)*.1072+.022
            bay(-.113 if x0==x1 else -.117,y,x,.042,h,d,'#daddd7')
        for x in (-3,-1,1,3):
            a,b=(0,3) if x in (-3,1) else (0,1.63)
            line(x,a,x,b)
            line(-x,8-b,-x,8)
        for y,left,right in [(1.62,-4,-1),(1.62,1,4),(3,-3,3),(4,-4,0),
                              (4,1,4),(5,-3,3),(6.38,-4,-1),(6.38,1,4)]:
            line(left,y,right,y)
        for x in (-2,0,2):
            line(x,3,x,5)

def wall(g):
    g.begin('Haitang | two-storey body, white piers and low coping')
    # Recesses at both doors expose the rear wall of each reveal.
    g.box(256.306,3.974,-94.5,7.388,8.032,31.,STONE)
    for i in range(10):
        z=-108.45+3.1*i
        low=LAND+2.825 if i in (2,8) else -.072
        g.box(252.106,(low+7.987)*.5,z,1.223,7.987-low,3.097,STONE)
        if i not in (2,8):
            g.box(251.472,.529,z,.087,1.059,3.087,'#bbc0c0')
        else:
            g.box(251.986,2.064,z,.641,2.819,3.025,'#777575')
            for s in (-1,1):
                g.box(251.577,2.07,z+s*1.377,.333,2.805,.327,'#827d7a')
    for i in range(11):
        z=-110.+i*3.10
        g.box(251.406,3.938,z,.273,7.977,.217,TRIM)
        g.box(251.378,.489,z,.338,1.159,.251,'#696a70')
        g.box(251.361,7.761,z,.344,.213,.276,'#797d82')
    g.box(255.75,7.922,-94.5,8.974,.152,31.276,TRIM)
    g.box(255.75,8.047,-94.5,8.977,.121,31.384,'#8f9596')
    g.box(255.75,8.128,-94.5,8.339,.104,30.518,'#a7a8a3')
    for side in (-1,1):
        for i in range(3):
            x=253.126+2.5*i
            for y in (2.143,6.005):
                ze=-94.5+side*15.526
                g.box(x,y,ze,1.244,1.698,.058,EDGE)
                g.box(x,y,ze+side*.044,1.135,1.582,.047,GLASS)
                g.box(x,y,ze+side*.062,.047,1.634,.051,EDGE)
                g.box(x,y+.39,ze+side*.068,1.157,.044,.057,EDGE)
    # Keep the seven approximate rear bays of the old shell.
    for j in range(7):
        z=-107.357+j*30/7
        for y in (2.171,6.081):
            g.box(260.024,y,z,.092,1.782,1.977,WINDOW)
            for s in (-1,1):
                g.box(260.075,y,z+s*.466,.041,1.647,.889,GLASS)
            g.box(260.114,y+.411,z,.058,.049,1.938,WINDOW)
            g.box(260.062,y-.879,z,.171,.079,2.033,EDGE)
    # A vertical red screen finishes the southern corner. The lettering
    # belongs to the building, not to the service currently using the awning.
    g.box(251.007,4.021,-80.491,.178,8.032,3.111,'#713632')
    for i in range(29):
        g.box(250.867,4.101,-81.998+i*.108,.149,8.414,.041,
              ('#90403c','#803a32','#99433c')[i%3])
    g.box(250.755,6.317,-79.625,.119,3.649,.765,'#723a36')
    for i,c in enumerate('艺文雅苑'):
        g.label(c,[250.677,7.521-i*.764,-79.625],.501,'#f1ddbd','west')

def lantern(g,x,h,z):
    g.box(x-.042,h+.202,z,.263,.063,.055,TRIM)
    g.post(x-.19,z,h-.101,h+.214,.024,TRIM)
    g.post(x-.192,z,h-.14,h+.127,.094,'#dbceaf',8)
    for y in (h-.151,h+.134):
        g.post(x-.193,z,y-.024,y+.019,.122,TRIM,8)
    for s in (-1,1):
        g.box(x-.24,h,z+s*.073,.029,.298,.021,TRIM)
    g.orb(x-.195,h+.161,z,.152,.068,.15,TRIM,8,4)

def entrance(g,z,first):
    g.begin('Haitang | main entrance' if first else 'Haitang | small entrance')
    X0=251.559
    g.box(X0+.059,1.956,z,.102,2.613,1.489,'#9a948a')
    for s in (-1,1):
        u=z+s*.351
        g.box(X0-.011,1.783,u,.068,2.187,.664,'#908472')
        g.box(X0-.057,1.807,u,.049,2.045,.577,BLUE if s<0 else GLASS)
        g.box(X0-.094,.764,u,.047,.069,.61,'#a6a49d')
        g.box(X0-.088,2.841,u,.061,.062,.687,EDGE)
        g.post(X0-.192,z+s*.092,1.393,1.881,.015,'#c4b69d')
        for h in (1.412,1.867):
            g.pipe((X0-.192,h,z+s*.092),(X0,h,z+s*.092),.016,'#a9a59c')
        lantern(g,X0,2.403,z+s*1.059)
    g.box(X0-.023,3.064,z,.051,.321,1.307,'#354246')
    g.beam([251.52,4.241,z],[249.996,3.76,z],3.297,.072,'#b77279')
    g.box(249.982,3.528,z,.073,.523,3.298,TOP)
    for s in (-1,1):
        zz=z+s*1.642
        g.quad([251.527,4.229,zz],[249.955,3.778,zz],[249.955,3.273,zz],[251.529,3.287,zz],TOP)
        g.pipe([251.483,2.941,z+s*1.366],[250.097,3.511,z+s*1.366],.023,'#704042')
    g.label('海棠咖啡',[249.921,3.609,z],1.448,'#ffefdf','west')
    if first:
        g.label('HAI TANG CAFE',[249.918,3.386,z],1.266,'#f3d9c5','west')
        g.box(251.376,2.224,z-2.451,.078,.788,1.226,'#603328')
        g.box(251.31,2.324,z-2.451,.059,.022,1.131,'#d9cfba')
        g.label('艺文雅苑',[251.303,2.474,z-2.451],.621,'#eddecf','west')
    g.box(251.243,LAND-.019,z,1.082,.118,1.563,'stone:#898483')

def build(site):
    remove_original(site)
    g=site.static
    wall(g)
    site.kit('Haitang square lattice',casement)
    for i in range(9):
        z=-108.45+3.1*i
        for y in ((6.044,) if i in (2,8) else (2.181,6.044)):
            site.place('Haitang square lattice',251.481,y,z)
    for z in (Z,Z2):entrance(g,z,z==Z)
    site.protect(box(249.64,-110.22,260.24,-78.783),'Haitang | two doors and wall')
    return views()

def catalog(byid,add,ref,pose):
    b=byid[ID]
    ref('XY.YY','北航新闻网 · 艺文雅苑照片和花园','https://news.buaa.edu.cn/info/1002/18854.htm',
        '以博物馆和逸夫馆为方位参照。图中可见两层楼的白墙、红色格栅与院内的露台。','2014')
    ref('XY.HT','北航总务部 · 海棠园店面位置','https://zwb.buaa.edu.cn/info/1193/4622.htm',
        '海棠店的场地在六号楼东侧海棠园。','2024')
    ref('XY.HT2','北航生活指南 · 海棠店','https://www.thepaper.cn/newsDetail_forward_14607732',
        '海棠店位于办公楼东侧艺文雅苑一层。','2021')
    b['sourceIds']=list(dict.fromkeys(['XY.YY','XY.HT','XY.HT2',*b['sourceIds']]))
    b['aliases']=list(dict.fromkeys([*b['aliases'],b['name'],'海棠咖啡','艺文雅苑','海棠园','海棠花园',
                        '海棠店','海棠咖啡厅','悦读生活书房','海棠园旁低楼']))
    b.update(name='艺文雅苑（海棠咖啡）',position='六号楼东侧、逸夫科学馆北面。两处雨篷朝向海棠园。',
        facade='白墙上有两排方格花窗。两处暗红色雨篷之间是石板步道，南端有竖格栅。',
        floors=2,top=8.32,geometryUpdated=True,level='direct',stage='实景精校',
        review='校方图文与地面全景可互证艺文雅苑与海棠园。保留原有占地，重做西面。',
        limits='图中招牌沿用公开全景能看清的文字。店铺现状待确认。格栅、侧窗和沙龙旧照中的庭院设施均按比例估算。')

def views():
    doc=read(ROOT/'evidence/sight-cafe.json')
    return [dict(id=v['id'], code='refine-obs-sightcafe-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
