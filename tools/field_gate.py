"""College Road east entrance. Two exterior faces of each gatehouse.

The entrance and exit panoramas show different window counts on the inner
facades. Keep the existing stone and lettering, the good corner glazing and
accordion gates. No inferred text, interior rooms, or access information.
"""
from math import pi,sin,cos
import numpy as np
from shapely import union_all
from shapely.geometry import box,Point,LineString
from sitekit import ROOT,read
from refine_xy import Face

REC=read(ROOT/'evidence/field-gate.json')
REF=REC['sources']['panorama']
C=-279.6
WALL='stone:#d7b779'
SURROUND='#e4c990'
SAND='#d1b477'
TRIM='#8f8468'
STEEL='steel:#626766'
METAL='steel:#929b99'
ICE='pane:#3d535c'
BLUE=['#526b74','#486572','#526770','#587681','#48616b']


def _remove(s):
    start=len(s.strip)
    def match(m,t,l,h,c):
        z=abs(t[:,:,2]-C)
        inn,out=z.min(1),z.max(1)
        area=(inn>12.618)&(out<29.247)
        if m==17:
            return ((abs(abs(t[:,:,0]-522.)-14.5)<.001)&
                    (abs(z-31)<.001)&(abs(abs(t[:,:,1]-.105)-.065)<.001)).all(1)
        if m==38:
            # Rounded shell up to 3.80 m. Keep the hip and overhang above.
            return area&(l[:,0]>501.96)&(h[:,0]<514.001)&(h[:,1]<3.801)
        if m in (35,36):return area&(l[:,0]>501.77)&(h[:,0]<502.117)
        if m==60:return area&(l[:,0]>513.86)&(h[:,0]<514.34)&(inn>16.38)
        east=(l[:,0]>513.77)&(h[:,0]<514.333)&(l[:,1]>.185)&(h[:,1]<3.652)&((inn>16.32)|(h[:,1]<1.265))
        west=(l[:,0]>501.8)&(h[:,0]<502.126)&(l[:,1]>.18)&(h[:,1]<1.116)&(inn>12.958)&(out<29.16)
        grid=(l[:,0]>507.42)&(h[:,0]<536.3)&(out<31.08)&(abs(t[:,:,1]-.174)<.0001).all(1)
        line=(l[:,0]>516.772)&(h[:,0]<516.981)&(out<23.56)&(inn>23.39)&(l[:,1]>.176)&(h[:,1]<.198)
        return (area&(east|west)) | grid | line
    s.edit({17,35,36,38,59,60},match,'East Gate | rear strips and front punched openings')
    groups={i:sum(a['removed']for a in s.strip[start:]if a['mat']==i)for i in (17,35,36,38,59,60)}
    assert groups=={17:12,35:24,36:192,38:216,59:2688,60:64},groups
    return {str(k):v for k,v in groups.items()}


def _base(f,u,w):
    f.box(u,.658,.011,w,.958,.083,'#94a0a2')
    for j in range(3):
        left,right=u-w/2,u+w/2
        edges=[left,*np.arange(left+(.457 if j%2 else .903),right-.103,.964),right]
        for k,(a,b) in enumerate(zip(edges,edges[1:])):
            f.box((a+b)*.5,.353+j*.278,.066,b-a-.016,.262,.075,BLUE[(k*3+j)%5])
    f.box(u,1.061,.063,w,.121,.148,'#b69f7f')
    f.box(u,1.172,.069,w,.132,.183,'#e9d3a5')


def _door(f,u,w,ground):
    # The glazed headlight is separate and recessed above the opaque leaf.
    top=3.272
    f.box(u,(ground+top)/2,-.17,w,top-ground,.118,'#393f40')
    f.pane(u,(ground+2.832)/2,-.099,w-.149,2.782-ground,'#575954')
    f.pane(u,(ground+2.772)/2,-.085,w-.197,2.669-ground,'#62615c')
    f.pane(u,3.046,-.09,w-.147,.277,'pane:#2d393b')
    for v in (-1,1):
        f.box(u+v*(w*.5-.043),(ground+top)/2,-.059,.086,top-ground,.188,TRIM)
        f.box(u+v*(w*.5+.034),(ground+top)/2,.028,.087,top-ground+.077,.109,'#dac48f')
    for y in (2.872,3.237):
        f.box(u,y,-.052,w-.157,.071,.154,'#494d4a')
    f.box(u,top+.041,.091,w+.211,.094,.197,SURROUND)
    f.box(u,ground+.027,.015,w+.09,.058,.364,'stone:#afa797')
    f.box(u+w*.362,ground+1.081,-.035,.102,.247,.116,STEEL)
    f.box(u+w*.309,ground+1.129,.044,.217,.042,.049,'#cbc7b6')


def _light(f,u,w,i):
    f.box(u,2.241,-.161,w,2.033,.108,'#363f41')
    for sign in (-1,1):
        f.pane(u+sign*w*.225,2.034,-.092,w*.415,1.483,'pane:'+['#2a4046','#344a51','#3e545a'][(i+sign)%3])
        f.box(u+sign*(w*.5-.037),2.243,-.055,.071,2.037,.175,STEEL)
        f.box(u+sign*(w*.5+.044),2.28,.035,.086,2.166,.116,SURROUND)
    f.pane(u,3.028,-.085,w-.175,.341,ICE)
    f.box(u,2.054,-.042,.046,1.527,.061,METAL)
    f.box(u,2.847,-.067,w-.073,.086,.119,STEEL)
    f.box(u,1.264,.022,w+.231,.118,.387,'#e6cfa1')
    f.box(u,3.284,.046,w+.189,.158,.269,'#debe82')


def _elevation(g,side,direction):
    inside=C+13*side
    east=direction>0
    f=Face(g,514. if east else 502.,inside,direction,0)
    # Local t always increases from the gate opening towards the trees.
    right=-side*direction
    if east:
        specs=[(4.342,1.299,'door'),(7.323,1.339,'glass'),
               (10.495,1.368,'glass'),(13.715,1.331,'glass')]
    elif side<0:
        specs=[(1.899,1.211,'door'),(5.39,1.508,'glass')]
    else:
        specs=[(1.931,1.273,'door'),(5.42,1.224,'door'),
               (10.756,1.406,'glass'),(14.022,1.392,'glass')]
    def full(a,b):
        if b-a<.021:return
        u=right*(a+b)/2
        f.box(u,1.953,-.137,b-a,3.722,.274,WALL)
        for v in np.arange(a+1.33,b-.246,1.377):
            if east and v<3.238:continue
            f.pane(v*right,2.472,.011,.014,2.442,'#bd9e6f')
    # Course continuously under the windows. Only door jambs break the
    # blue stone; segmented sills leave coincident end faces at each joint.
    a=0.
    for t,w,kind in specs:
        if kind=='door':
            b=t-w*.5
            _base(f,right*(a+b)/2,b-a)
            a=t+w*.5
    _base(f,right*(a+16.)*.5,16.-a)
    a=0.
    for i,(t,w,kind) in enumerate(specs):
        u=right*t
        full(a,t-w/2)
        if kind=='glass':
            f.box(u,.675,-.144,w,1.175,.288,WALL)
            _light(f,u,w,i)
        else:
            _door(f,u,w,.372 if east else .399)
        f.box(u,3.537,-.135,w,.554,.27,WALL)
        a=t+w/2
    full(a,16.)
    for t in ((14.862,) if east else (3.713,14.981 if side<0 else 8.516)):
        u=t*right
        for h in (.612,1.58,2.628,3.442):
            f.box(u,h,.069,.136,.056,.173,'steel:#746f5e')
        x,_,z=f.p(u,.153,.19)
        g.post(x,z,.34,3.768,.071,'#b39b69',9)
        g.pipe((x,.541,z),(x+direction*.207,.361,z),.072,'#ab9463',9)


def _hut(g,side):
    g.begin('East Gate | recesses '+str(side))
    z=C+side*21.
    # End surfaces finish at the old soffit and side windows. The wall is
    # set back at both ends so each new opening has a solid reveal.
    g.box(508,1.906,z,11.552,3.799,16.,WALL)
    g.box(508,3.779,z,12.09,.079,16.134,'#dbc58e')
    for sign in (-1,1):_elevation(g,side,sign)
    for t in (13.19,28.65):
        zz=C+t*side
        g.box(501.614,3.663,zz,.817,.145,.177,SAND)
    # High edge and the thin shadow below the yellow canopy on the garden side.
    for x,y,l,h,c in ((501.676,3.719,.68,.164,'#ba9d67'),
                      (501.396,3.813,.846,.073,'#c9ac73'),
                      (501.004,4.107,.078,.118,'#e6cf98')):
        g.box(x,y,z,l,h,17.481,c)
    # Short projecting steps in front of the street door, and a larger,
    # paved apron inside, with staggered joints parallel to the wall.
    g.box(515.033,.263,C+side*15.923,2.61,.213,6.674,'walk:#c4bcb2')
    g.box(515.704,.207,C+side*15.928,1.414,.221,6.955,'#b6ac9f')
    for x in (514.443,515.237,515.959):
        g.flat(x,C+side*15.897,.018,6.625,.384,'#afa69c')
    for t in np.arange(13.22,19.14,.927):
        g.flat(515.096,C+side*t,2.366,.019,.391,'#9f9689')
    g.box(500.13,.235,z,3.857,.306,16.213,'walk:#b7b3aa')
    for t in range(14,29):
        g.flat(500.087,C+t*side,3.676,.016,.396,'#9e9b92')
    for x in (498.735,499.774,500.793):
        g.flat(x,z,.017,16.089,.402,'#a19f92')
    # Timber edging in front of the low clipped shrub beds.
    for i in range(3):
        g.box(518.619,.383+i*.132,C+side*23.372,.137,.112,4.486,'#8d6342')
    for i in range(4):
        g.box(518.666,.498,C+side*(21.445+i*1.265),.133,.658,.086,'#694a32')


def _rail(g):
    # Two rounded bays, small feet, two horizontal bars. The bars are
    # parallel to College Road rather than the front of the name stone.
    c='steel:#e3e2d9'
    y=.121
    g.box(0,y+.078,-1.024,.421,.156,.239,'#bebdb5')
    g.post(0,-1.024,y+.077,y+.946,.034,c,8)
    for h in (.206,.597):
        g.box(0,y+h,0,.038,.033,2.06,c)
    for z in (-.768,-.256,.256,.768):
        for j in (-1,1):
            g.post(0,z+j*.171,y+.17,y+.718,.014,c,5)
        for j in range(6):
            a,b=j*pi/6,(j+1)*pi/6
            g.pipe((0,y+.718+.17*sin(a),z+.171*cos(a)),
                   (0,y+.718+.17*sin(b),z+.171*cos(b)),.014,c,5)


def _apron(g):
    # The old road extended through both tree rows. Replace the solid,
    # including its hidden underside. The pavement now meets the curb.
    lane=box(507.50,C-31.,514.62,C+31.).union(
         box(513.571,C-22.58,536.5,C+22.58))
    g.poly(lane,.17,'road:#8b8883',.13)
    # Clip the diamond marking to the forecourt, including the two covers.
    grid=box(516.955,C-22.447,535.684,C+22.447)
    for sign in (-1,1):
        grid=grid.difference(box(516.05,min(C+sign*19.298,C+sign*23),518.81,max(C+sign*19.298,C+sign*23)))
    for x,z in ((519.88,C-7.34),(522.74,C+2.33)):
        grid=grid.difference(Point(x,z).buffer(.397,quad_segs=8))
    strips=[]
    for sign in (-1,1):
        for dz in np.arange(-37.94,38,3.884):
            line=LineString([(504.,C+dz-22*sign),(548.,C+dz+22*sign)])
            strips.append(line.buffer(.061,cap_style='flat'))
    ink=union_all(strips).intersection(grid).simplify(.002)
    g.poly(ink,.18,'#dfb64a')
    g.flat(535.764,C,.159,44.974,.184,'#deb141')
    g.flat(516.923,C,.142,38.594,.182,'#deb23f')


def _street(s):
    g=s.static
    g.begin('East Gate | sidewalk and intercepting rail')
    _apron(g)
    # The yellow box stopped 4.50 model metres short of the street surface.
    # A continuous, gently sloping crossing meets both existing elevations.
    x0,x1=536.418,541.112
    def h(x):return .174-.071*(x-x0)/(x1-x0)
    def patch(x,X,z,Z,offset,col):
        g.quad((x,h(x)+offset,z),(x,h(x)+offset,Z),(X,h(X)+offset,Z),(X,h(X)+offset,z),col)
    patch(x0,x1,C-30.95,C+30.95,0.,'walk:#8a8983')
    for sign in (-1,1):
        z=C+sign*30.95
        g.quad((x0,h(x0),z),(x0,-.212,z),(x1,-.212,z),(x1,h(x1),z),'#7b7667')
    for j in range(-25,26):
        z=C+j*1.126
        patch(536.69,540.231,z-.222,z+.222,.009,'#e5dfce')
        if j%2:
            g.post(536.206,z,.162,.196,.083,'#665844',8)
            g.post(536.206,z,.193,.205,.068,'#bc9456',8)
    s.kit('Low white pavement rail',_rail)
    for i in range(-10,10):
        s.place('Low white pavement rail',540.635,-.014,C+2.048*(i+.5))
    g.box(540.635,.179,C+20.48,.421,.156,.239,'#bebdb5')
    g.post(540.635,C+20.48,.189,1.049,.034,'steel:#e3e2d9',8)
    # Shaded edge strips and the paired low green fences. Keep the view
    # along the centre line unbroken.
    for sign in (-1,1):
        z=C+sign*26.615
        paving=box(514.5895,z-3.9955,536.1325,z+3.9955)
        holes=[box(x-.691,z+sign*1.58-.675,x+.691,z+sign*1.58+.675)
               for x in (521.428,527.351,533.274)]
        paving=paving.difference(union_all(holes))
        g.poly(paving,.3445,'walk:#b4afa0',.356)
        g.box(525.317,.272,C+sign*22.591,21.679,.313,.163,'#b7a99a')
        g.box(536.133,.145,z,.425,.254,8.088,'#b7afa0')
        g.box(516.37,.336,C+sign*24.419,4.377,.176,9.809,'lawn:#698541')
        for i in range(12):
            for j in range(2):
                s.place('Privet',516.607+1.155*j,.389,C+sign*(20.438+i*.76),i*.64+j*.148,1.924+j*.19)
        for i in range(13):
            u=519.118+1.31*i
            g.poly(paving.intersection(box(u-.008,z-3.944,u+.008,z+3.944)),.356,'#a49f96')
        for j in range(5):
            q=C+sign*(23.86+j*1.358)
            g.poly(paving.intersection(box(518.604,q-.009,535.627,q+.009)),.362,'#a19f95')
        x=528.27
        tz=C+sign*25.266
        for y in (.529,1.206):
            g.box(x,y,tz,15.037,.056,.067,'steel:#2f5a4c')
        for i in range(11):
            g.box(x+(i-5)*1.49,.787,tz,.078,.944,.088,'steel:#315343')
        for i in range(10):
            for k in (-1,1):
                X=x+(i-4.5)*1.49
                g.beam((X-.681,.874-.323*k,tz+k*.017),(X+.681,.874+.323*k,tz+k*.017),
                       .022,.035,'steel:#40765d')
        for j in range(3):
            x=521.428+5.923*j
            tz=C+sign*28.195
            s.place('Way tree',x,.259,tz,j*.642,1.845-.102*j)
            g.box(x,.089,tz,1.396,.493,1.369,'lawn:#84785f')
            g.border(x,tz,1.443,1.409,.389,.082,'#d0c9b7')
        for j in range(3):
            x=510.31+8.134*j
            s.place('Way tree',x,.042,C+sign*(34.807+j*1.463),j*.469,1.714+.147*j)
    # Slender single curved light on the tree line, after the panorama.
    for sign in (-1,1):
        x,z=534.012,C+sign*27.989
        g.post(x,z,.271,.522,.181,'#606962',10)
        g.post(x,z,.501,7.605,.082,'#858883',8)
        for a,b in [((x,7.573,z),(x+.215,8.43,z)),((x+.215,8.43,z),(x+.768,9.144,z)),
                    ((x+.768,9.144,z),(x+1.067,9.268,z))]:
            g.pipe(a,b,.054,'steel:#858883',7)
        g.orb(x+1.328,9.284,z,.519,.087,.169,'steel:#626863',9,4)
        g.orb(x+1.337,9.246,z,.47,.075,.157,'#eae3d1',9,4)


def build(s):
    assert s.key=='xueyuan'
    counts=_remove(s)
    for n in (-1,1):
        _hut(s.static,n)
    _street(s)
    s.notes.append(dict(section='Old East Gate',evidence='evidence/field-gate.json',removed=counts,
                        rearDoors=[1,2],frontDoors=[1,1],crossing=[536.418,541.112]))
    views=[
        ('north','北门房转角与侧门',[514.06,2.218,-296.732],[521.037,2.361,-290.65],50,1.35,
         '蓝灰勒脚在门前断开，侧门上方有窄亮窗。转角是原有的两面玻璃。'),
        ('south','南门房临街面',[514.034,2.072,-258.724],[525.097,2.459,-265.319],50,1.462,
         '校名石南侧，门房外墙从转角窗过渡到单门和三处独立窗洞。'),
        ('garden','北门房背面',[502.,1.735,-298.469],[491.057,1.89,-287.912],46,1.45,
         '在校内面向学院路，左手北门房西墙可见一门一窗，靠近伸缩门的一段是浅黄实墙。'),
        ('rear','南门房背面',[502.,1.763,-259.116],[490.66,2.38,-261.187],56,1.47,
         '门房朝向小路的一面有两处深色门扇和窄窗。两侧的浅灰步道沿墙铺开。'),
        ('road','学院路一侧的白色护栏',[537.726,1.916,-284.21],[548.,2.02,-280.19],51,1.43,
         '外侧有白色条纹、低护栏和路边树列。相接的道路和人行道沿用模型原有范围。'),
        ('full','东门与校名石',[510.463,2.531,-279.635],[535.21,2.591,-279.601],53,1.548,
         '从学院路朝西看，蓝色校名字样两边是浅黄色门房和折叠门，后面沿树阵望向老主楼。')]
    return [dict(id='XY-EAST',title=t,code='refine-obs-fieldgate-'+k,target=p,eye=q,fov=f,aspect=a,
                 description=n,url=REF['url'],sourceTitle=REF['title'])for k,t,p,q,f,a,n in views]


def catalog(byid,add,ref,pose):
    gate=byid['XY-EAST']
    # The label belongs on the name stone, clear of the opening.
    gate.update(target=[512.416,1.32,C],facade='两侧门房保留玻璃转角。临街单门往外接三扇独立窗，校内一侧南北门窗不对称。石面蓝字位于主楼轴线上。',
                limits='门房外观来自校门内外两处全景，门窗宽度、沿街铺地和护栏范围是估计。模型保留拍摄时外观，通行情况请看现场。')
    gate['aliases']+=['学院路老东门','东门门房','老东门校名石']
