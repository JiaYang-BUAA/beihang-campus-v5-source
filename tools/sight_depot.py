"""Western edge of Weishi Garden. Open-sided steel shelter and plaza seats.

The notice documents the shelter in 2015. The more recent ground and roof
panoramas support the volume, not a live description of parcel operations.
"""
from math import pi,sin,cos
from shapely.geometry import box
from sitekit import ROOT,read
from sight_garden import bush,tree

TOP=.316
MID=308.22
WEST,EAST=266.42,276.65
NORTH,SOUTH=296.38,320.06
IRON='#727d86'
WHITE='#dfe5e3'
STEEL='#aab2ba'
BLUE='#23497c'
DARK='#434d57'
MIDDLE=(WEST+EAST)/2

def reserve(site):
    # Resolve trees and park furniture against the whole shed first.
    site.protect(box(265.86,295.53,277.55,328.79),'Weishi parcel shelter',.22)
    site.protect(box(266.02,257.26,270.17,294.18),'Plaza long seat and hedge',.23)

def support(g,z0):
    # One exposed, shallow pitched truss. The purlins overshoot the columns.
    for sign in (-1,1):
        x=MIDDLE+sign*4.433
        if sign>0 or abs(z0-MID)>1.:
            g.box(x,1.665,z0,.184,3.084,.189,IRON)
            g.box(x,.377,z0,.337,.148,.356,DARK)
        else:
            # The front portal spans the whole doorway.
            g.box(x,2.972,z0,.131,.2,7.698,IRON)
        g.box(x,3.074,z0,.338,.113,.349,STEEL)
        g.beam([MIDDLE,3.968,z0],[x+sign*.47,3.538,z0],.091,.108,IRON)
        for i in range(4):
            u=MIDDLE+sign*4.433*i/4
            v=MIDDLE+sign*4.433*(i+1)/4
            g.beam([u,3.162,z0],[v,3.968-.097*abs(v-MIDDLE),z0],.05,.073,STEEL)
            g.box(v,3.541-.04395*abs(v-MIDDLE),z0,.064,.86-.0878*abs(v-MIDDLE),.064,IRON)
    g.box(MIDDLE,3.117,z0,9.078,.119,.105,IRON)
    g.box(MIDDLE,3.54,z0,.07,.841,.076,IRON)

def shelter(g):
    g.begin('Weishi | steel canopy and cantilevered edges')
    g.box(MIDDLE,.068,MID,10.118,2*(TOP-.068),23.51,'tile:#c2b7a3')
    g.box(265.557,.031,MID,1.773,.302,24.19,'tile:#bfb8ab')
    g.box(266.36,.121,MID,.288,.258,23.789,'stone:#cebfaa')
    # Two small gradient changes at the counter apron.
    g.beam([264.879,.142,MID],[266.61,TOP-.038,MID],3.35,.083,'tile:#cfc7b9')
    for k in range(7):support(g,MID+(k-3)*3.802)
    for x in (MIDDLE-4.433,MIDDLE+4.433):
        for h in (3.126,3.517):
            g.box(x,h,MID,.104,.089,23.207,IRON)
        for k in range(-12,12):
            z=MID+k*.9505
            a,b=(3.152,3.52) if k%2 else (3.52,3.152)
            g.beam([x,a,z],[x,b,z+.9505],.047,.059,STEEL)
            if k%4:g.box(x,3.313,z,.062,.403,.073,IRON)
    for sign in (-1,1):
        u=MIDDLE+sign*5.115
        g.beam([MIDDLE,4.055,MID],[u,3.606,MID],23.68,.112,'#98a7b4')
        for j in range(46):
            z=MID+(j-22.5)*.5222
            g.beam([MIDDLE,4.121,z],[u,3.67,z],.024,.033,'#b6c3cb')
        g.box(u,3.611,MID,.114,.154,23.781,IRON)
        for k in range(4):
            t=1.203*(1+k)
            g.box(MIDDLE+sign*t,3.953-.0878*t,MID,.083,.121,23.59,IRON)
        for z in (NORTH,SOUTH):
            g.beam([MIDDLE,4.056,z],[u,3.607,z],.089,.173,STEEL)
        for j in range(4):
            z=MID+(j-1.5)*5.43
            g.box(MIDDLE+sign*2.45,3.601,z,.184,.085,1.231,WHITE)
    g.box(MIDDLE,4.148,MID,.172,.067,23.79,STEEL)
    # Lower blue return visible to the south through trees. No service labels.
    g.box(271.37,.041,324.26,8.51,.512,7.87,'tile:#b9b1a3')
    g.box(271.37,2.954,324.26,8.843,.129,8.04,'#3b7898')
    for k in range(16):g.box(267.227+.553*k,3.023,324.26,.043,.043,7.983,'#6395ac')
    for x in (267.418,275.322):
        for z in (320.521,324.26,328.):
            g.box(x,1.534,z,.157,2.83,.152,IRON)
        g.box(x,2.862,324.26,.134,.118,7.967,IRON)
    for z in (321.983,324.794,326.625):
        g.box(271.82,1.337,z,5.612,2.105,.639,'#909aa3')
        g.box(271.82,2.383,z,5.724,.126,.665,STEEL)

def booth(g):
    g.begin('Weishi | blue sill and enclosed counter')
    x=267.73
    for sign in (-1,1):
        z=MID+sign*2.6
        g.box(x+3.124,1.706,z,6.66,2.84,.142,'#d4d6cf')
        g.box(x+3.124,.942,z+sign*.082,6.62,1.256,.039,'#5890b7')
        z=MID+sign*2.199
        g.box(x,1.679,z,.188,2.757,.831,'#d6dcd9')
        g.box(x-.103,.927,z,.058,1.203,.844,'#6ba1c5')
        for j in range(14):
            g.box(x-.106,.509+j*.167,z,.088,.011,.823,'#568aae' if j<7 else '#bfc6c8')
    g.box(x+6.414,1.694,MID,.145,2.821,5.15,'#55717e')
    g.box(x+3.08,3.074,MID,6.38,.125,5.19,'#b3baba')
    g.box(x,2.933,MID,.211,.312,4.905,'#b2bfc8')
    g.box(x+.149,1.546,MID,.063,2.402,3.473,'#2c4858')
    for k in range(4):
        z=MID+(k-1.5)*.865
        g.box(x+.079,1.584,z,.037,2.313,.822,('#688d99','#406575','#335c6e','#6893a3')[k])
        g.box(x+.044,.745,z,.051,.757,.789,'#5f90aa')
        for y in (1.027,2.331):g.box(x+.018,y,z,.031,.029,.802,'#b9d1d2')
    for k in range(5):g.box(x,1.555,MID+(k-2)*.865,.091,2.482,.065,IRON)
    for y in (.369,2.765):g.box(x,y,MID,.101,.081,3.526,IRON)
    for a in (-1,1):
        g.post(x-.148,MID+a*.126,1.09,1.742,.016,WHITE)
        for y in (1.115,1.709):
            g.pipe([x-.145,y,MID+a*.126],[x+.118,y,MID+a*.126],.017,STEEL)
    g.box(266.963,3.277,MID,.129,.817,23.081,WHITE)
    g.box(266.871,3.274,MID,.072,.759,23.027,BLUE)
    for a in (-1,1):
        g.box(266.823,3.274,MID+a*4.297,.032,.751,1.762,'#448256' if a>0 else '#d9d8cc')
    g.label('校园快递收发服务中心',[266.82,3.313,MID],4.605,'#faf6e6','west')
    for sign in (-1,1):
        fill=BLUE if sign<0 else WHITE
        Z=MID+sign*4.297
        for dz in (-.225,.225):
            g.box(266.794,3.231,Z+dz,.018,.289,.028,fill)
            g.beam([266.794,3.377,Z+dz],[266.794,3.505,Z],.019,.026,fill)
            g.beam([266.794,3.377,Z+dz],[266.794,3.236,Z],.019,.026,fill)
            g.beam([266.794,3.097,Z+dz],[266.794,3.007,Z],.019,.026,fill)
        g.box(266.794,3.123,Z,.024,.223,.027,fill)
    # The old phone number, vendor and schedule are intentionally absent.
    for sign in (-1,1):
        for k in range(5):
            z=MID+sign*(5.845+k*1.132)
            g.box(267.151,2.806,z,.146,.088,.123,IRON)
            g.post(267.151,z,2.729,2.764,.043,WHITE)

def lockers(g):
    # Unlit display and shallow door splits on the cabinet fronts.
    w=.417
    g.box(0,1.075,0,17*w,2.144,.631,'#a4abb0')
    g.box(0,.07,0,17*w-.137,.14,.646,DARK)
    for side in (-1,1):
        def layer(x,y,z,w,h,c):
            g.box(x,y,side*z,w,h,.036,c)
        for i in range(-8,9):
            x=w*i
            if abs(i)==2 and i*side>0:
                layer(x,1.101,.331,w-.026,2.06,'#bcc0c0')
                layer(x,1.537,.36,.351,.878,'#546879')
                layer(x,1.456,.39,.307,.426,'#284758')
                layer(x,1.173,.39,.08,.095,'#c99259')
                layer(x,.812,.367,.157,.048,DARK)
                continue
            layer(x,2.043,.334,w-.017,.123,'#337757' if side<0 else '#547693')
            if (i+8)%5==0:layer(x-.124,2.046,.362,.072,.106,'#db8441')
            split=[.103,.403,.532,.661,.79,.919,1.048,1.21,1.38,1.584,1.969]
            col=['#d6d8d8','#d5d9de','#e0dfdb'][i%3]
            for a,b in zip(split,split[1:]):
                layer(x,(a+b)*.5,.331,w-.016,b-a-.014,col)

def trolley(g):
    # Wire cage and handle, four small wheels, all outside the service door.
    for x in (-.255,.255):
        for z in (-.413,.413):
            g.pipe([x-.025,.077,z],[x+.025,.077,z],.076,DARK,9)
            g.box(x,.138,z,.078,.142,.053,IRON)
    g.box(0,.21,0,.649,.056,.991,IRON)
    for sign in (-1,1):
        for k in range(8):
            y=.248+k*.097
            g.box(sign*.313,y,0,.013,.014,.972,STEEL)
            g.box(0,y,sign*.487,.627,.014,.013,STEEL)
        for k in range(-5,6):
            g.box(sign*.314,.585,k*.092,.014,.681,.018,STEEL)
        for k in range(-3,4):
            g.box(.098*k,.585,sign*.488,.018,.682,.013,STEEL)
        g.box(sign*.316,.933,0,.028,.034,1.016,WHITE)
        g.box(0,.933,sign*.489,.617,.034,.028,WHITE)
        g.beam([sign*.309,.923,.457],[sign*.309,1.031,.614],.03,.026,STEEL)
    g.pipe([-.324,1.031,.614],[.324,1.031,.614],.018,WHITE)

def furniture(site):
    g=site.static
    g.begin('Weishi | lockers and low stepped screens')
    site.kit('Blue and green parcel banks',lockers)
    site.kit('Weishi wire delivery cart',trolley)
    for side in (-1,1):
        for j in range(4):
            site.place('Blue and green parcel banks',271.694,TOP,MID+side*(3.795+2.284*j))
        for a in (-1,1):
            z=MID+side*(5.809+a*.696)
            site.place('Weishi wire delivery cart',265.726,.182,z,pi/2+.067*a)
        for j in range(4):
            x=268.35+j*2.179
            z=MID+11.316*side
            h=1.115 if j%2 else .554
            g.box(x,TOP+h*.5,z,2.173,h,.361,'stone:#bdc2be')
            g.box(x,TOP+h+.031,z,2.177,.079,.404,'#a0825a')
            if j<3:
                g.box(x+1.092,TOP+.846,z,.045,.634,.374,'#947553')
    for j in range(30):
        bush(site,276.368,297.285+.776*j,.935+.09*sin(j),j%2,.289)
    for j in range(12):
        bush(site,267.876+.701*j,295.843,1.03+.167*cos(j),j%2,.116)
    # Keep the original row of paired trunks and crowns, outside the door and ramp.
    for i,z in enumerate((259.363,268.225,277.776,287.637,304.584,311.801,318.961),1490):
        for part in (3,4):
            p=site.inst[part][i]
            assert 267.72<p[0]<270.14 and abs(p[2]-z)<5.
            p[[0,2]]=[264.997,z]

def gallery(site):
    g=site.static
    g.begin('Weishi | plaza tubular seats and pavement')
    g.box(268.348,.044,275.874,7.209,.408,38.299,'tile:#c8c1b5')
    g.box(272.18,.048,290.622,7.82,.398,8.996,'tile:#cec4b4')
    g.box(270.988,.078,295.742,12.269,.315,1.635,'tile:#b7afa0')
    for i in range(3):
        tree(site,266.942,263.489+i*9.532,i*2.37,.892+.058*sin(i),i%3,.237)
    for i in range(51):
        bush(site,268.454,257.956+.703*i,.941+.173*cos(i),i%2,.284)
    x=269.526
    for i in range(10):
        z=258.692+i*3.275
        for j in (0,1,2,3):
            g.box(x+.118*j,.712,z+1.468,.107,.059,2.96,'stone:#ad8d65')
        for a in (.041,2.892):
            g.post(x-.137,z+a,.228,1.042,.043,WHITE)
            g.post(x+.446,z+a,.225,.65,.041,WHITE)
            g.box(x+.183,.645,z+a,.653,.084,.079,STEEL)
        for h in (.793,1.047):
            g.pipe([x-.137,h,z+.036],[x-.137,h,z+2.894],.039,WHITE)
        if i%2==0:
            for a in (.047,2.891):
                g.pipe([x-.137,1.046,z+a],[x+.462,1.046,z+a],.034,WHITE)
                g.post(x+.462,z+a,.623,1.048,.034,WHITE)
    # Low white barrier adjacent to the final bench and the opening in the hedge.
    for j in range(8):g.post(269.702,291.53+j*.44,.24,1.342,.032,WHITE)
    for y in (.925,1.324):
        g.pipe([269.702,y,291.51],[269.702,y,294.626],.038,WHITE)

def build(site):
    shelter(site.static)
    booth(site.static)
    furniture(site)
    gallery(site)
    return views()

def catalog(byid,add,ref,pose):
    vs=views()
    ref('XY.PARCEL.S','北航新闻网 · 唯实园快递站旧照',vs[0]['url'],
        '图一可核对科技园路东侧站点，图二至图四为沿街门头和棚下的设施。','2015-10')
    b=add('XY-PARCEL-S','唯实园快递服务站',[WEST,NORTH,EAST,328.28],vs[0]['target'],vs[0]['eye'],vs[0]['fov'],
        '新主楼南侧，科技园路东侧，唯实园圆形广场南边。',
        '站房外侧是一道蓝色檐牌。中间是玻璃门，两侧透出灰色屋架和一排排快递柜。',['XY.PARCEL.S'],
        aliases=['唯实园快递','南区快递','南区快递站','科技园路快递','智能快递服务站','快递柜','校园快递收发服务站','快递站'],
        kind='service',level='direct',top=4.182,
        limits='按校方旧照和全景建模。棚长、柜列与南侧小顶按比例示意，服务情况请以现场为准。',
        areas=[[[WEST,NORTH],[EAST,NORTH],[EAST,SOUTH],[275.8,SOUTH],[275.8,328.28],[266.94,328.28],
                [266.94,SOUTH],[WEST,SOUTH]]])
    b.update(geometryUpdated=True,stage='服务设施')

def views():
    doc=read(ROOT/'evidence/sight-depot.json')
    return [dict(id=v['id'], code='refine-obs-sightdepot-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
