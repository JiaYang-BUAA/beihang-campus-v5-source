"""Vision Hotel exterior, using the lobby photo and the campus roof panorama."""
from collections import Counter
from math import cos,sin,pi
from shapely.geometry import box,Polygon
from shapely.ops import unary_union
import numpy as np
from sitekit import Geometry,read,ROOT
from refine_xy import Face,_vision
from walk_street import surface,replace,views,attach

REC=read(ROOT/'evidence/walk-vision.json')
MULL='#576874'
LIGHT='#bbc5c4'
BORDER='#839093'
WARM='#b8aa8d'
X=452.337
BASE=.184


def _retire(s):
    # Recreate the previous base frontage only. Its upper window strips and
    # the corner belt are retained byte for byte. Match complete pieces.
    former=Geometry('xueyuan')
    class Old:
        static=former
    _vision(Old())
    removed=0
    for col,parts in former.parts.items():
        reject=Counter(p.tobytes()for p in parts if p[:,:,1].max()<14.9)
        if not reject:continue
        keep=[]
        for p in s.static.parts[col]:
            key=p.tobytes()
            if reject[key]:
                reject[key]-=1
                removed+=len(p)
            else:keep.append(p)
        assert not +reject
        if keep:s.static.parts[col]=keep
        else:del s.static.parts[col]
    assert removed==360,removed
    s.static.stats['xy-r-KJ103']-=removed

    def glass(axis,p):
        def select(l,h,c):
            a=l[:,axis]
            offsets=np.array([.04,.082,.118,.119])
            return (a==h[:,axis])&(np.min(abs(a[:,None]-p-offsets),axis=1)<.00031)
        return select
    bounds=(435.56,296.91,514.68,333.19,-.11,92)
    edits=replace(s,{'east':(bounds,1760,glass(0,514.)),
                     'south':(bounds,3872,glass(2,332.))},
                    'Vision | retire old gridded east and south window inserts')
    return dict(front=removed,**edits)


def _bands(f,a,b,bottom,top,n,m,depth,shade):
    """Dark glazed bays with staggered reflected tints, not an image decal."""
    mid=(a+b)/2
    f.pane(mid,(bottom+top)/2,depth,b-a,top-bottom,'#283e4c')
    p,q=(b-a)/n,(top-bottom)/m
    for row in range(m):
        y=bottom+(row+.5)*q
        for k in range(n):
            tone=shade[(row+3*k+int(k>n//2)+int(k%6==0))%len(shade)]
            f.pane(a+(k+.5)*p,y,depth+.024,p-.061,q-.079,tone)
        f.pane(mid,y+q*.496,depth+.049,b-a,.057,'#364957')
    for k in range(n+1):
        f.pane(a+k*p,(bottom+top)/2,depth+.065,.056,top-bottom,'#526878')


def _facades(s):
    g=s.static
    g.begin('Vision | east curtain wall and return bands')
    east=Face(g,514,315,1,0)
    west=Face(g,437,315,-1,0)
    north=Face(g,475.5,298,0,-1)
    south=Face(g,475.5,332,0,1)
    shades=('#2b495f','#34566c','#395d75','#33586d','#2d5064')
    # The short face overlooking Xueyuan Road is dark glass through its
    # full height. Do not mirror the west-facing square window grid here.
    _bands(east,-17.66,17.76,.164,87.31,20,24,.228,shades)
    for i,u in enumerate(np.linspace(-17.69,17.76,21)):
        east.box(u,43.71,.375,.105 if i%4 else .147,87.263,.251,'#283f53')
    for j in range(7):
        east.box(0,14.408+j*10.367,.361,35.525,.102,.236,'#4d6270')
    east.box(.053,87.359,.303,35.69,.384,.631,'#354857')
    east.box(17.627,43.73,.238,.302,87.131,.584,'#546c7b')
    for side in (-1,1):
        east.box(side*17.528,7.418,.498,.19,14.515,.53,'#485f68')
    _bands(west,-17.27,17.127,.159,14.561,22,6,.813,shades)
    west.box(0,14.656,.855,34.63,.392,.863,'#b6bdb9')
    for u in np.linspace(-16.9,16.83,19):
        west.box(u,7.273,.964,.132,14.347,.236,'#718580')
    _bands(south,-38.7,38.741,.172,14.711,42,5,.861,shades)
    south.box(0,14.74,.879,77.583,.394,1.176,'#babeb8')
    for u in np.linspace(-38.514,38.532,24):
        south.box(u,7.398,1.042,.122,14.485,.273,'#6b7d81')
    # The western end turns the raised middle belt around the corner.
    south.box(0,47.295,.676,77.199,65.31,.209,'#d7d8d1')
    for top,count,lo,hi in ((False,8,14.932,44.732),(True,7,50.164,79.613)):
        pitch=70.418/16
        for j in range(count):
            y=lo+(j+.5)*(hi-lo)/count
            w,h=pitch*.719,(hi-lo)/count*.672
            for k in range(16):
                u=-37.799+(k+.5)*pitch
                south.pane(u,y,.808,w+.174,h+.176,'#77888c')
                south.pane(u,y,.835,w,h,'#4b6977'if (j+2*k)%5 else '#426177')
                south.pane(u+w*.208,y,.862,.093,h-.04,'#2c485b')
                south.pane(u,y+.244*h,.863,w-.02,.079,'#385166')
                south.blade(u,y-h/2-.01,.799,1.053,w+.159,'#c2c3bd')
                south.fin(u-w/2-.038,y-h/2-.021,y+h/2+.06,.784,1.046,'#8b9694')
            south.pane(0,lo+(j+1)*(hi-lo)/count,.786,76.693,.036,'#a3a8a5')
    _bands(south,32.953,38.629,14.938,79.701,4,24,.866,shades)
    _bands(south,-17.51,32.813,44.816,50.113,24,2,.84,shades)
    for y in (44.921,49.931):
        south.box(-27.939,y,1.013,21.58,.445,1.193,'#778685')
    _bands(south,-38.603,-17.36,45.021,49.934,17,2,1.389,shades)
    south.box(-38.483,47.415,.923,.524,5.321,1.482,'#456173')
    _bands(south,-38.728,38.688,79.801,87.23,48,3,.688,shades)
    # Retain the earlier cut lettering on the south parapet. Add the small
    # rear braces along its length instead of stacking another sign.
    for x in np.linspace(450.06,500.96,18):
        g.box(x,88.492,331.643,.078,2.211,.086,'#878981')
        g.beam((x,87.395,330.66),(x,89.211,331.64),.063,.078,'#707b7d')
    _bands(north,-38.488,38.673,.152,14.763,43,6,.879,shades)
    for u in np.linspace(-38.402,8.474,24):
        north.box(u,7.518,1.069,.168,14.177,.351,'#697e84')
    north.box(-14.987,1.401,1.001,46.899,2.454,.148,'#2b4757')
    for u in np.linspace(-38.25,8.19,14):
        north.box(u,1.407,1.125,.076,2.488,.214,'#9ba4a0')
    north.box(-15.084,3.096,1.343,46.572,.265,1.187,'#8a9089')
    north.box(0,14.723,.832,77.575,.59,1.172,'#b8c2c1')
    # One narrow end enclosure is visible beside the west curtain wall.
    g.box(431.21,2.009,322.295,7.18,3.918,5.986,'#acaea9')
    g.box(431.21,3.935,322.295,7.446,.268,6.243,'#d4d2c7')
    for j in range(5):
        g.box(427.572,2.002,320.144+j*1.074,.113,3.26,.837,'#61707a')
    g.poly(box(430.04,324.65,434.894,332.273),.312,'stone:#a8a59c',.397)
    for j in range(7):s.place('Privet',430.36+j*.591,.256,330.851,j,.842+.061*cos(j))
    # Rooftop setbacks, a long centre structure and two pale roof domes.
    g.begin('Vision | roof spine and paired domes')
    g.box(477.074,87.32,315.028,75.871,.094,32.747,'stone:#bca48e')
    g.box(478.414,88.74,314.762,42.442,2.849,9.726,'#aaa695')
    g.box(478.414,90.242,314.762,42.994,.183,10.054,'#ccc5b3')
    for j in range(8):
        x=460.21+5.157*j
        g.flat(x,314.76,.094,10.001,90.343,'#9c9a90')
        g.box(x,88.732,309.831,3.581,1.204,.177,'#565d5e')
        for y in np.arange(88.23,89.247,.17):g.box(x,y,309.711,3.629,.064,.098,'#8b9492')
    for x in (441.984,448.11):
        g.box(x,87.975,311.15,4.521,1.227,4.442,'#aea493')
        g.orb(x,88.427,311.15,2.495,2.467,2.495,'carved:#e5e3d7',22,10)
    for k in range(7):
        g.box(439.172+2.243*k,87.764,323.287,1.837,.791,4.459,'#94958c')
        for z in (322.143,324.429):
            g.disk(439.172+2.243*k,z,.729,88.182,'#5f6968',14)
            g.arc(439.172+2.243*k,z,.745,88.192,.087,'#b5b6a8',n=14)

def _entrance(s):
    g=s.static
    g.begin('Vision | photographed hotel frontage')
    f=Face(g,X,298,0,-1)
    for u in (-13.616,-6.947,0,6.969,13.563):
        f.box(u,7.399,1.103,.673,14.497,1.144,'#808c8b')
        for y in (6.33,9.147,11.982,14.162):
            f.pane(u,y,1.681,.669,.036,'#657174')
    f.box(0,14.485,1.397,28.082,.524,1.133,'#aab4b4')
    f.box(0,2.32,1.712,12.614,4.409,.338,'#343e42')
    for u in (-4.357,4.357):
        f.box(u,2.478,2.089,1.119,4.702,1.081,'stone:#aaa08f')
        for j in range(7):
            f.pane(u,.398+j*.629,2.638,1.116,.018,'#796d61')
            for sign in (-1,1):
                f.fin(u+sign*.565,.394+j*.629,.419+j*.629,1.579,2.651,'#857963')
        for i in range(6):
            f.pane(u-.516+i*.204,2.373,2.658,.036,4.209,'#c4bba9')
    for sign in (-1,1):
        u=sign*2.562
        f.box(u,1.577,1.982,2.41,2.771,.182,'#1f3541')
        for x in (-1.191,0,1.191):
            f.box(u+x,1.588,2.141,.073,2.763,.124,'#b5beb9')
        for y in (.313,1.377,2.713):
            f.box(u,y,2.149,2.439,.057,.108,'#a7b0aa')
        f.box(u+.157*sign,1.412,2.241,.048,.873,.062,'#d2cdc1')
    f.box(0,3.721,2.037,7.775,1.343,.474,'#2c3030')
    f.box(0,3.003,2.014,7.768,.248,.638,'#9b988c')
    # No event-specific greeting from the hotel photo.
    for j in range(3):f.pane(0,3.538+j*.193,2.29,7.497,.073,'#413532')
    for i in range(14):
        a,b=i*pi/14,(i+1)*pi/14
        def ring(r,y,t):return f.p(r*cos(t),y,2.12+r*sin(t))
        for lo,hi,tone in [(.181,.315,'#9a988a'),(.315,2.57,'#2b4551'),(2.57,3.057,'#b4b4a7')]:
            g.quad(ring(1.416,lo,a),ring(1.416,lo,b),ring(1.416,hi,b),ring(1.416,hi,a),tone)
        if i%2==0:g.pipe(ring(1.446,.192,a),ring(1.446,2.599,a),.038,'#a0a8a9',7)
        g.beam(ring(1.432,1.335,a),ring(1.432,1.335,b),.062,.059,'#979991')
    for y in (2.601,3.076):
        g.arc(X,295.88,1.443,y,.17,'#cdc6b0',-pi,0,24)
    # Thick bronze fascia, recessed soffit grid, perimeter glass strip
    # and a stainless outer frame on cables. All roof letter supports land.
    f.box(0,4.864,4.237,14.874,.811,5.358,'#827f73')
    f.box(0,4.987,6.936,14.939,.684,.184,'#919389')
    f.pane(0,4.997,7.041,14.93,.046,'#515b57')
    for u in np.linspace(-7.231,7.231,8):
        f.box(u,4.408,4.165,.136,.214,5.44,'#a09379')
        f.pane(u,4.953,7.043,.031,.733,'#66685e')
    for d in np.linspace(1.579,6.875,5):
        f.box(0,4.386,d,14.87,.155,.123,'#92846d')
        for u in np.linspace(-7.231,7.231,8):
            f.box(u,4.304,d,.155,.043,.149,'#f0dfbc')
    f.box(0,5.339,7.486,16.622,.058,1.018,'#80a3a4')
    for u in np.linspace(-8.38,8.38,11):
        f.box(u,5.391,7.493,.109,.159,1.329,'#9d967e')
    f.box(0,5.46,8.103,16.904,.161,.131,'#888473')
    for sign in (-1,1):
        f.box(sign*7.895,5.341,4.245,.854,.048,5.431,'#759293')
        f.box(sign*8.38,5.459,4.812,.118,.153,6.579,'#898674')
        for j in range(5):f.box(sign*7.902,5.435,1.656+j*1.302,.986,.139,.097,'#a6a490')
        f.bar((sign*6.715,8.071,1.427),(sign*6.715,5.512,7.853),.058,'#a7aeaa')
    for u in np.linspace(-7.338,7.338,12):
        f.box(u,6.253,7.617,.049,1.548,.061,'#777875')
        f.bar((u,6.412,7.583),(u,5.387,6.937),.024,'#8a938a')
    for y in (5.627,6.111,6.979):f.box(0,y,7.658,14.894,.044,.067,'#747973')
    g.label('唯实国际文化交流中心',f.p(.072,6.654,7.747),13.083,'#f2f0e4','north')
    g.label('VISION HOTEL',f.p(.141,5.787,7.761),4.742,'#e4e0d3','north')
    f.box(0,.189,4.614,9.659,.028,1.764,'#676964')


def _parked(g,body):
    # A small, unbranded static car. The longitudinal axis follows z.
    rings=[]
    for y,w,back,front in [(.224,.784,-1.967,1.964),(.434,.896,-2.157,2.185),
                         (.797,.902,-2.147,2.031),(.916,.862,-1.731,1.252),
                         (1.46,.681,-.888,.481),(1.502,.602,-.806,.414)]:
        rings.append([(x,y,z) for x,z in [(-w+.162,back),(w-.162,back),(w,back+.226),
                     (w,front-.221),(w-.167,front),(-w+.167,front),(-w,front-.221),(-w,back+.226)]])
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        for k in range(8):
            n=(k+1)%8
            col='#2b4350' if j==3 and not k%2 else body
            g.quad(a[k],b[k],b[n],a[n],col)
    g.raw(rings[-1],[[0,k,k+1]for k in range(1,7)],body)
    for sign in (-1,1):
        for z in (-1.352,1.431):
            g.pipe((sign*.708,.314,z),(sign*.927,.314,z),.314,'#303337',10)
            g.pipe((sign*.923,.314,z),(sign*.932,.314,z),.189,'#a7aaac',9)
        g.box(sign*.487,.651,-2.161,.359,.124,.071,'#a53934')
        g.box(sign*.493,.65,2.096,.32,.098,.198,'#d0d5c9')
        g.beam((sign*.877,.905,-.19),(sign*.676,1.467,-.224),.056,.051,'#363a41')
    g.box(0,.515,2.157,.598,.197,.093,'#343f47')


def _plaza(s):
    g=s.static
    g.begin('Vision | hotel apron and parking groups')
    approach=box(427.08,244.063,533.04,297.031)
    apron=box(436.37,288.285,514.664,297.891)
    paving=unary_union([apron,box(435.124,288.64,438.521,334.668),
                        box(436.167,333.076,518.601,337.401),box(513.892,288.366,518.606,334.073)])
    lanes=unary_union([approach,box(421.671,276.32,435.228,338.1),
                        box(514.823,246.197,537.559,344.693),box(426.79,337.185,528.009,345.806)])
    surface(g,paving,BASE,'#b7b2a7',2.077)
    g.poly(lanes.difference(paving.buffer(-.018)),.072,'#7a7d7f',.277)
    g.poly(box(529.102,276.52,539.216,284.044),.087,'#888784',.263)
    g.poly(box(429.15,241.724,518.487,245.266),.142,'walk:#b6b3a9',.297)
    for z in (286.263,281.138):
        g.flat(476.726,z,89.938,.116,.09,'#d6d3c2')
    for x in (441.622,464.946):
        for i in range(8):
            g.flat(x+.578*i,286.031,.318,5.712,.108,'#e0ded1')
    for j in range(8):
        x=438.007+j*4.227
        if 447.16<x<458.09:continue
        g.post(x,288.599,.172,.914,.088,'#7d878a')
        g.post(x,288.599,.739,.828,.091,'#d6d2bc')
    for j,col in enumerate(('#dfdfd8','#49535c','#a1a4a2','#ddd8cb','#353a41')):
        s.kit('Vision | car %d'%j,lambda part:_parked(part,col))
    for row,z in enumerate((251.014,262.904,268.064,277.505)):
        start=438.023 if row<2 else 445.842
        n=25 if row<2 else 22
        for j in range(n+1):
            x=start+2.556*j
            g.flat(x,z,.076,4.897,.089,'#cecdbc')
            if j==n:continue
            g.flat(x+1.261,z+(-2.337 if row%2==0 else 2.337),2.333,.08,.091,'#c9c6b6')
            if (13*j+row*7+j*j)%11 in (2,3,4,9):continue
            kit=(j*7+row*row+row+j//3)%5
            s.place('Vision | car %d'%kit,x+1.281+.072*cos(j+.54),.072,z+.068*sin(j+row),
                    (0 if row%2 else pi)+.019*sin(j*2.216),.958+.039*cos(7*j+row))
    for x in (432.181,508.181,522.207):
        bed=box(x-1.34,248.637,x+1.34,278.688)
        g.poly(bed,.212,'#758048',.264)
        g.poly(bed.buffer(.136,join_style=2).difference(bed),.259,'#bbb6a9',.259)
        for i in range(4):s.place('Way tree',x,.205,251.612+i*7.748,1.3*i,.768+.043*cos(i+x))
    s.protect(paving,'Vision lobby and sidewalks')

def build(s):
    assert s.key=='xueyuan'
    changes=_retire(s)
    _facades(s)
    _entrance(s)
    _plaza(s)
    s.notes.append(dict(section='Vision Hotel | front and returns',replaced=changes,
                        evidence='evidence/walk-vision.json'))
    return views(REC,'walkvision')


def catalog(byid,add,ref,pose):
    b=attach(byid,ref,REC,'KJ103',['hotel','roof','property','garden','overhead'],'HOTEL')
    b.update(top=90.912,status='门廊与转角有实景',geometryUpdated=True,
             facade='北面雨篷有中英两排字和格状底板，西北角白框下面是深色门厅。靠学院路的短边为通高蓝灰玻璃。',
             roof='长条屋面有一组中部凸起和相邻的两处白色半球。背面可见楼顶字架。',
             limits='入口参照酒店图片及校园高点视角。玻璃分格、门扇、东南面和屋顶高度按比例估计。车辆仅作尺度示意。',
             latestChange='补北侧雨篷、石柱、转门与停车前场，调整东面玻璃和南面窗格。')
    b['aliases']=list(dict.fromkeys(b.get('aliases',[])+['唯实酒店','唯实国际文化交流中心','Vision Hotel','唯实大厦门廊']))
