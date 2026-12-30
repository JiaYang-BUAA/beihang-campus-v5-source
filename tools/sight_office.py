"""East office wing facing Haitang Garden.

Only this side can be counted in the reverse panorama. Keep the central
five-storey elevation, its pediment and the opposite wing. Cut legacy faces
at the junction so that a continuous upper strip cannot hang over the wing.
"""
from math import pi,tau,sin,cos
import numpy as np
from shapely.geometry import box
from sitekit import ROOT,read
from sight_cafe import Z
from sight_garden import bush,tree

EDGE='#a9a697'
WALL='#626f7e'
ASH='stone:#b5a693'
CREAM='#d0c9b8'
PALE='#e0decf'
PANE='#354b58'
IRON='#56616b'
BRASS='#867354'
TOP=16.413

def trim(site):
    # The archive had a north-facing portal with three aligned layers.
    # Remove all three layers within this building's actual bounds only.
    # The three old sign characters were already retired by final_xy.
    def pick(m,t,lo,hi,mid):
        return ((lo[:,0]>87.78)&(hi[:,0]<198.24)&(lo[:,2]>-131.254)&(hi[:,2]<-91.742)&
                (lo[:,1]>-.008)&(hi[:,1]<21.267)&
                ~((lo[:,2]==-113.)&(hi[:,2]==-113.)&(lo[:,0]>140.)&(hi[:,0]<146.)))
    first=len(site.strip)
    site.edit({59,60,61},pick,'L106 | central entry originally on the wrong side')
    assert {x['mat']:x['removed']for x in site.strip[first:]}=={59:7223,60:164,61:6},site.strip[first:]

def air(g):
    # Outdoor casing, shadows at the louvre and the shallow round grille.
    g.box(0,0,0,.36,.606,.936,'#bec4c2')
    g.box(.183,0,-.289,.038,.539,.289,'#a8b3b4')
    g.pipe([.178,0,.116],[.205,0,.116],.233,'#425260',16)
    for j in range(-4,5):
        v=.049*j
        width=2*(.23**2-v*v)**.5
        g.box(.217,v,.116,.014,.013,width,'#858b8b')
    for sign in (-1,1):
        g.box(-.044,-.332,.289*sign,.565,.052,.063,IRON)
        g.box(-.291,-.187,.289*sign,.065,.327,.07,IRON)

def eastlight(g):
    g.box(.028,0,0,.055,2.377,1.986,CREAM)
    g.box(.066,.046,0,.046,2.129,1.823,PANE)
    g.box(.102,-.989,0,.062,.342,1.902,'#c8c8be')
    for k in range(4):
        g.box(.121,.101,(k-1.5)*.603,.047,1.998,.053,PALE)
    for y in (-.79,.559,1.111):
        g.box(.118,y,0,.056,.061,1.854,PALE)
    g.box(.124,-1.143,0,.339,.068,2.08,'#b4af9e')
    for j in range(3):
        g.box(.096,.837,.603*(j-1),.025,.464,.549,'#46616e')

def end(g,x,y,z,sign):
    g.box(x,y,z+sign*.051,2.117,2.242,.089,CREAM)
    g.box(x,y+.015,z+sign*.12,1.986,2.046,.037,PANE)
    for j in (-1,1):
        g.box(x+j*.326,y,z+sign*.154,.055,2.095,.053,PALE)
    g.box(x,y+.525,z+sign*.155,1.982,.054,.046,PALE)
    g.box(x,y-1.081,z+sign*.108,2.206,.063,.285,EDGE)


def body(site):
    g=site.static
    g.begin('Office | lower east wing, four visible ranks of windows')
    g.box(191.,1.975,-111.5,14.0,4.182,39.,ASH)
    g.box(191.,9.861,-111.5,14.,11.594,39.,WALL)
    g.box(191.,15.912,-111.5,14.429,.543,39.395,'stone:#b7a48b')
    g.box(191.,16.208,-111.5,14.601,.087,39.606,CREAM)
    g.box(191.,16.285,-111.5,13.892,.084,38.798,'#858980')
    for sign in (-1,1):
        g.box(191.+sign*6.966,16.339,-111.5,.125,.148,39.117,'#c8bda9')
        g.box(191.,16.339,-111.5+sign*19.481,13.79,.148,.127,'#c8bda9')
    g.box(198.036,.389,-111.5,.157,.914,38.982,'stone:#8a7d71')
    g.box(198.079,4.045,-111.5,.174,.095,39.01,'#a3957f')
    for j in range(1,28):
        for y in (1.63,3.294):
            g.box(198.011,y,-131.+j*39/28,.034,1.494,.021,'#998b7b')
    for y in (.859,2.476):
        g.box(198.018,y,-111.5,.036,.023,38.93,'#9c8e80')
    site.kit('East office light',eastlight)
    site.kit('East office external box',air)
    for j in range(10):
        z=Z+(j-7)*3.761
        for k,y in enumerate((2.33,6.169,10.019,13.869)):
            if j==7 and k==0:continue
            site.place('East office light',198.,y,z)
            for h in range(2 if j==7 and k==1 else 1):
                if k>0 and (k<3 or j in (1,3,6,9)):
                    site.place('East office external box',198.379,y-.904,z+.44-.92*h)
    for j in range(7):
        z=-128.83+j*3.454
        for y in (2.34,6.169,10.019,13.869):
            site.place('East office light',184.,y,z,pi)
    for sign in (-1,1):
        for x in (185.974,189.27,192.665,196.003):
            for y in (2.34,6.169,10.019,13.869):
                end(g,x,y,-111.5+19.5*sign,sign)
    for z in (-130.527,-116.682,-105.738,-92.416):
        g.post(198.131,z,.201,15.72,.052,'#b1aa96',7)
        for y in (1.69,4.116,7.374,11.183,14.916):
            g.box(198.095,y,z,.185,.055,.141,'#a7a49e')

def entry(g):
    g.begin('Office | east steps, side plaque and rectangular canopy')
    g.box(198.138,1.952,Z,.357,3.13,2.324,'#8e8170')
    g.box(198.339,1.909,Z,.119,2.897,2.073,'#bcbbae')
    for sign in (-1,1):
        g.box(198.418,1.874,Z+.481*sign,.053,2.508,.896,'#21323a')
        for y in (.713,2.905):
            g.box(198.465,y,Z+.481*sign,.034,.056,.889,IRON)
        for y in (1.43,1.982):
            g.pipe([198.442,y,Z+.087*sign],[198.582,y,Z+.087*sign],.014,PALE)
        g.post(198.59,Z+.087*sign,1.413,1.993,.021,PALE)
    g.box(198.613,3.541,Z,1.426,.161,2.851,'#967c61')
    g.box(198.623,3.665,Z,1.502,.091,2.918,'#d2bda3')
    g.box(198.061,2.328,Z+1.823,.112,.599,1.034,'#c6c6bf')
    # Do not infer the small text or identify an office from an unreadable sign.
    g.box(198.119,2.016,Z+1.823,.044,.07,1.054,'#6a7798')
    g.box(198.77,.222,Z,1.544,.787,2.671,'stone:#a09286')
    for i in range(3):
        x=199.711+i*.345
        h=.61-i*.145
        g.box(x,(h-.092)/2,Z,.349,h+.092,2.731,'stone:#90857a')
        g.box(x+.156,h-.011,Z,.066,.048,2.767,EDGE)

def apron(site):
    from site_mobility import parked
    from field_main import _cedar
    g=site.static
    g.begin('Office | garden-facing threshold and bicycle row')
    site.kit('Office cedar',_cedar)
    g.poly(box(197.871,-131.523,204.832,-91.81),.157,'tile:#b8b2a6',.359)
    g.poly(box(204.52,Z-1.873,205.383,Z+1.873),.131,'tile:#b7b3af',.196)
    # The east garden path ends on the opposite side of the campus road.
    g.poly(box(212.603,Z-1.594,213.192,Z+1.594),.134,'tile:#a7a69f',.206)
    site.protect(box(198.028,Z-2.04,205.134,Z+2.04),'Office | east door and steps',.336)
    for k,(z,L)in enumerate(((-96.617,7.336),(-116.193,23.91))):
        g.box(203.091,.178,z,1.758,.247,L,'stone:#9e9183')
        g.box(203.091,.274,z,1.649,.148,L-.09,'lawn:#708548')
        for i in range(int(L/.424)):
            a=z-L/2+.28+.424*i
            site.place('Privet',202.821,.333,a,k+i,.747)
            site.place('Privet',203.394,.319,a+.067,i+.714,.746)
        for j in range(int(L/2.48)):
            a=z-L/2+.25+j*2.28
            x=204.167
            for dz in (0.,1.921):
                g.post(x,a+dz,.117,.856,.032,'#e9e9df',7)
                g.post(x,a+dz,.143,.207,.078,'#717777',8)
            for y in (.237,.808):
                g.pipe([x,y,a],[x,y,a+1.921],.029,'#e5e6de',7)
            for t in range(1,9):
                g.post(x,a+t*.214,.236,.813,.014,'#d6dddb',5)
    for i,(x,z)in enumerate(((203.21,-97.158),(203.139,-105.72),(203.108,-113.183),
                  (203.127,-120.218),(203.106,-126.066))):
        site.place('Braced sapling',x,.344,z,.831*i,1.276+.117*sin(i))
    site.place('Office cedar',201.217,.153,-110.946,.467,.874)
    parked(site,200.922,-98.422,4,pi/2,.161,.77,2)
    parked(site,200.623,-106.921,6,pi/2,.161,.778,True)
    parked(site,200.612,-117.926,9,pi/2,.161,.805,True,(3,))
    for i,(x,z) in enumerate([(201.016,-129.743),(201.002,-124.723),
                 (215.282,-118.367),(215.319,-85.571)],637):
        for n in (3,4):
            assert 198.16<site.inst[n][i,0]<200.03
            site.inst[n][i,[0,2]]=[x,z]
    # Keep the eastern sidewalk visible all the way from the garden side.
    for x,z in [(202.956,-103.942),(202.983,-99.994)]:
        g.post(x,z,.149,.864,.067,'#555b60',8)
        g.post(x,z,.722,.793,.069,PALE,8)
    site.place('Haitang lamp',202.689,.347,-104.862,0,1.06)

def build(site):
    trim(site)
    body(site)
    entry(site.static)
    apron(site)
    return views()

def catalog(byid,add,ref,pose):
    b=byid['L106']
    b['aliases']=list(dict.fromkeys([*b['aliases'],'办公楼东门','六号楼东门','办公楼东侧','办公楼东配楼','行政办公楼']))
    b.update(geometryUpdated=True,stage='实景精校',
             position='求是广场南侧。正门朝南，东侧入口隔路正对海棠园。',
             facade='正面中段有五排窗，门廊上方是浅色山花。面向海棠园的一面为四排窗，浅色墙裙上有一道窄门篷。',
             review='正面按五排窗保留，东面约四排。用公开全景反向核对办公楼门口与海棠园步道的关系。',
             limits='窗数、翼楼接缝、雨篷宽度及门口标高由照片估计。树冠遮挡处和背立面未实测。')

def views():
    doc=read(ROOT/'evidence/sight-office.json')
    return [dict(id=v['id'], code='refine-obs-sightoffice-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
