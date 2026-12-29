"""JK112 east elevation and approach. See evidence/frontage-xueyuan.json."""
from collections import Counter
from math import pi, sin, cos
import numpy as np
from sitekit import rect,ROOT,read
from shapely.geometry import Polygon
from site_mobility import parked

FILE='evidence/frontage-xueyuan.json'
SRC=read(ROOT/FILE)['sources']
A,B,C=66.6,139.5,212.4
ROAD='road:#717677'
PAVER='stone:#c0bcb1'
METAL='steel:#a6aaa6'


def remove(s):
    stats=Counter()
    def mask(m,t,lo,hi,mid):
        def clip(x,X,z,Z,y,Y):
            return ((lo[:,0]>x-.001)&(hi[:,0]<X+.001)&(lo[:,2]>z-.001)&(hi[:,2]<Z+.001)
                    &(lo[:,1]>y-.001)&(hi[:,1]<Y+.001))
        if m==0:
            q=clip(502.8,510.8,231.02,231.38,.09,.35)
            stats['southKerb']+=int(q.sum())
            return q
        if m==11:
            q=clip(503.99,512.45,85,189,.11,.25)
            stats['buriedBeds']+=int(q.sum())
            return q
        q=np.zeros(len(mid),dtype=bool)
        if m==59:
            q|=clip(496.855,516.57,50.45,228.51,.15,.39)
            stats['flatApron']+=int(q.sum())
        for z,k in zip((A,B,C),'ABC'):
            f=clip(496.54,496.76,z-7.69,z+7.69,9.72,17.1)
            stats[k+('Frame' if m==59 else 'Glass')]+=int(f.sum())
            q|=f
        return q
    s.edit({0,11,59,60},mask,'New Main | eastern louvres and street')
    assert stats==dict(southKerb=48,buriedBeds=24,flatApron=528,
                       AFrame=214,BFrame=220,CFrame=214,AGlass=8,BGlass=8,CGlass=8),stats
    return dict(stats)


def blades(g):
    # Four frames above a double portal. Twin banks of blades are physically tilted
    # above and below the contrasting light spandrel. No overlaid glass remains.
    g.box(-.238,3.60,0,.058,7.248,3.003,'#333c40')
    for k in (-1,0,1):
        g.box(-.108,3.6,k*1.403,.178,7.207,.082 if k else .113,METAL)
    for y in (.044,3.387,4.338,7.152):
        g.box(-.112,y,0,.191,.081,2.954,'#9ca7ad')
    g.box(-.174,3.856,0,.081,.925,2.81,'#a4b3bd')
    for a,b,n in [(.09,3.337,19),(4.379,7.103,16)]:
        for j in range(n):
            y=a+(j+.5)*(b-a)/n
            g.quad((-.2,y+.051,-1.416),(-.2,y+.051,1.416),
                   (-.093,y-.028,1.416),(-.093,y-.028,-1.416),'steel:#828889')
            g.quad((-.093,y-.028,-1.416),(-.093,y-.028,1.416),
                   (-.093,y-.052,1.416),(-.093,y-.052,-1.416),'#737979')
    g.box(-.108,.026,0,.264,.064,2.973,'#c2c6c3')


def double_light(g):
    g.post(0,0,0,.203,.174,'#656f70',9)
    g.post(0,0,.175,6.33,.089,METAL,9)
    g.post(0,0,6.32,7.36,.064,METAL,8)
    for s in (-1,1):
        g.pipe((0,6.99,0),(0,7.35,s*.58),.053,METAL,7)
        g.pipe((0,7.35,s*.58),(0,7.667,s*1.66),.043,METAL,6)
        g.beam((0,7.643,s*1.483),(0,7.788,s*2.735),.417,.151,'#939da1')
        g.beam((0,7.541,s*1.528),(0,7.687,s*2.676),.347,.064,'#e2e3d7')


def shrub(g):
    # Small modules break up the outline without instantiating a forest of meshes.
    g.box(0,.356,0,.737,.60,3.015,'hedge:#486334')
    for k in range(9):
        for a in (-1,1):
            g.orb(a*.199,.594+.046*cos(k*13+a),k*.341-1.36,.308,.248+.048*sin(k+a),.326,
                  ('hedge:#60804b','hedge:#537445','hedge:#698650','hedge:#637f47')[(k+a)%4],6,3)


def curb(g,x,z,Z,top=.322):
    g.box(x,(top-.14)/2,(z+Z)/2,.171,top+.14,Z-z,'stone:#aba99f')
    for u in np.arange(z+.976,Z-.01,1.01):
        g.flat(x,u,.166,.014,top+.007,'#777c77')


def lamp_and_lawn(s):
    g=s.static
    lights=s.kit('New Main | shallow Y lamp',double_light)
    hedge=s.kit('New Main | clipped hedge',shrub)
    # The narrow rows and two breaks line up with the middle forecourt and
    # the path visible in both the school photograph and the winter orthophoto.
    for z,Z in ((50.5,125.78),(153.22,171.75),(179.43,228.49)):
        g.poly(rect(510.77,z,538.97,Z),.029,'lawn:#97ab69',.249)
        g.poly(rect(510.77,z,514.09,Z),.253,'lawn:#7c9854',.251)
        curb(g,510.79,z,Z)
        curb(g,514.109,z,Z,.274)
        for u in np.arange(z+1.72,Z-1.2,3.017):
            s.place(hedge,511.504,.254,u,0 if int(u)%2 else pi)
        for side in (z+.083,Z-.083):
            g.box(512.46,.12,side,3.183,.309,.161,'#aaa99e')
    for z in (55.9,76.56,103.28,125.131,153.719,169.25,194.,218.51):
        s.place(lights,512.76,.253,z)
    # A small apron in line with B. Three broad steps terminate in the planted strip.
    g.poly(rect(510.69,125.78,514.56,153.22),.219,'tile:#b8b6ac',.416)
    for z in np.arange(126.07,153.16,.784):
        g.flat(512.644,z,3.794,.017,.228,'#898981')
    width=(515.77-514.56)/3
    for j in range(3):
        h=.219-(j+1)*(.219-.029)/4
        g.box(514.56+(j+.5)*width,(h-.144)*.5,B,width,h+.144,27.44,PAVER)
    g.poly(rect(515.77,125.78,538.97,153.22),.029,'lawn:#98ac6b',.245)
    for z in (125.95,153.05):
        g.box(513.349,.214,z,5.138,.37,.336,'#b3b1a3')
    # A compact bay in the archived north-east photograph.
    g.poly(rect(514.221,69.164,517.26,87.78),.126,'tile:#a5a49b',.219)
    g.box(517.24,.136,78.44,.136,.167,18.55,'#a67f44')
    parked(s,515.618,78.37,22,pi/2,.133,.784,2,(1,8,13,17))
    for x in np.linspace(503.52,509.32,5):
        g.post(x,61.216,.22,1.081,.088,'#2b3537',9)
        for y in (.443,.8):g.post(x,61.216,y,y+.149,.092,'#dbaf42',9)


def grade(g,x,z,X,Z,y,Y,col):
    g.quad((x,y,z),(x,y,Z),(X,Y,Z),(X,Y,z),col)
    for q in (z,Z):g.quad((x,-.138,q),(X,-.138,q),(X,Y,q),(x,y,q),'#9c9a90')


def spur(s):
    g=s.static
    # A short break in the verge survives in the most recent aerial. The
    # archive shows a turning lane and a pair of narrow stopping islands.
    grade(g,510.69,171.75,538.985,179.43,.216,.048,ROAD)
    def y(x):return .216-.168*(x-510.69)/28.295
    for x in (510.69,538.985):
        for z in (171.864,179.316):
            g.box(x,y(x)-.033,z,.205,.197,.225,'#a3a49c')
    for z in (171.86,179.32):
        g.beam((510.77,.148,z),(538.88,-.012,z),.19,.268,'#adaca4')
    g.beam((510.9,.231,175.59),(538.9,.067,175.59),.078,.008,'#d9b662')
    for x,z,sign in ((531.83,173.66,-1),(531.8,177.5,1),(519.2,173.66,-1),(519.23,177.5,1)):
        g.beam((x-1.37*sign,y(x-1.37*sign)+.019,z),
               (x+.721*sign,y(x+.721*sign)+.019,z),.151,.007,'#e5e2cf')
        g.raw([(u,y(u)+.024,v) for u,v in [(x+sign*.684,z-.434),(x+sign*.684,z+.434),(x+sign*1.826,z)]],
              [[0,1,2]],'#e1deca')
    # Keep the original number and scale of all trees. One in the regular
    # avenue previously stood in the middle of this approach.
    a=s.inst[12]
    i=np.where((abs(a[:,0]-522.4)<.002)&(abs(a[:,2]-176.25)<.002))[0]
    assert len(i)==1
    a[i[0],[0,2]]=[526.68,183.62]
    return int(i[0])


def street(s):
    g=s.static;g.begin('New Main | eastern service street')
    g.poly(rect(502.874,42.061,510.69,231.44),.217,ROAD,.373)
    # Keep a continuous stone apron, inclining it down to the kerb only opposite doors.
    for z in (A,B,C):
        grade(g,496.86,z-7.616,502.874,z+7.616,.324,.219,'stone:#c2bfb5')
        for u in np.linspace(z-7.616,z+7.616,13)[1:-1]:
            g.beam((496.875,.333,u),(502.863,.228,u),.018,.005,'#8d8c85')
    for z,Z in ((42.061,A-7.616),(A+7.616,B-7.616),(B+7.616,C-7.616),(C+7.616,231.021)):
        g.poly(rect(496.86,z,502.717,Z),.314,'tile:#b1afa7',.47)
        curb(g,502.789,z,Z,.344)
        for u in np.arange(z+.81,Z-.04,1.57):
            g.flat(499.786,u,5.794,.017,.322,'#95968f')
        for x in np.arange(497.55,502.41,1.431):
            g.flat(x,(z+Z)/2,.018,Z-z,.327,'#99968f')
    # Gently rounded turn-in marking, outside the south edge of the middle apron.
    for k in range(17):
        a=pi*.5+pi*.5*k/17;b=pi*.5+pi*.5*(k+1)/17
        g.stroke(510.691+3.91*cos(a),171.68+3.91*sin(a),
                 510.691+3.91*cos(b),171.68+3.91*sin(b),.234,.096,'#d8b852')
    g.stroke(506.781,169.28,506.781,171.68,.234,.096,'#d8b852')
    for z in (79.32,114.2,141.038,167.31,201.4,222.849):
        g.disk(503.55,z,.332,.226,'#3d4542',20)
        g.disk(503.55,z,.277,.234,'#666968',20)
        for d in np.arange(-.17,.22,.081):
            g.flat(503.55,z+d,2*(.267**2-d*d)**.5,.019,.24,'#4d5756')
    lamp_and_lawn(s)
    idx=spur(s)
    return idx

def catalog(byid,add,ref,pose):
    b=byid['JK112']
    b['facade']+='东侧每个双开间门廊上方各有四组百叶，中间横带横贯两扇格栅。'
    for code in ('lane','spur'):
        row=SRC[code];k='MAIN.'+code.upper()
        ref(k,row['title'],row['url'],row['observation'])
        if k not in b['sourceIds']:b['sourceIds'].append(k)
    b['limits']+='东面沿楼路与横支路按实景和道路资料近似复原，标线、阻车桩和停车以图集为参照，不代表通行状态。'


def build(s):
    if s.key!='xueyuan':return []
    cuts=remove(s)
    key=s.kit('New Main | double louvre',blades)
    for z in (A,B,C):
        for k in (-1.5,-.5,.5,1.5):
            s.place(key,496.85,9.83,z+4.05*k)
    relocated=street(s)
    s.notes.append(dict(section='New Main | east frontage',evidence=FILE,
                        masks=cuts,numberOfScreens=12,relocatedTree=[12,relocated]))
    views=[
     ('a','A 座东北角的双臂灯',[497,8.5,67.24],[518.25,4.6,53.84],55,1.44,'zwb',
      '从东北角望去，A 座东立面向后接上横向玻璃带。门廊上方的四扇双列百叶和楼前双臂路灯取自校方照片。'),
     ('b','B 座门廊上方的四组百叶',[496.7,9,139.5],[518.2,7.59,146.01],51,1.27,'school',
      '楼门上方四组百叶各有宽横带。石柱两旁的玻璃门向内退，门前铺地缓降到沿楼的窄路。'),
     ('cycles','A 座东侧的自行车与绿篱',[512.5,1.28,77.17],[520,2.3,67.34],50,1.34,'zwb',
      '双臂灯立在绿篱里。沿着自行车望去，玻璃带下方有一处高度较低的内凹开口。车辆与摆放参照旧照片。'),
     ('road','东立面与楼前树带',[502,6.07,142.87],[551.57,32.31,194.22],51,1.37,'school',
      '沿楼路从北往南串起 A、B、C 三座。靠学院路的一侧是分段绿篱、窄平台和树带。')]
    return [dict(id='JK112',title=title,code='refine-obs-eastmain-'+code,target=t,eye=e,
                 fov=f,aspect=a,description=desc,url=SRC[k]['url'],sourceTitle=SRC[k]['title'])
            for code,title,t,e,f,a,k,desc in views]
