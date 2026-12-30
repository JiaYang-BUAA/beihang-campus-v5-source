"""Shahe west stand, using the original oblique direction and five colour blocks.

The count of rows and chairs is retained from the inherited model, not
estimated capacity. The public campus panorama and 2023/2026 campus images
constrain the raised stand, individual shell seats and openings in its rails.
"""
import json
from pathlib import Path
from math import atan2,cos,sin
import numpy as np
from sitekit import Geometry

FILE='evidence/ground-sh.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
A=np.array([350.57,269.06])
SCALE=.936
ANGLE=atan2(14.24,60.92)
ROT=np.array([[cos(ANGLE),sin(ANGLE)],[-sin(ANGLE),cos(ANGLE)]])
AISLES=(-18.81,-6.297,6.215,18.728)
ROWS=(-25.066,-12.554,-.041,12.472,24.984)
GRADE=.147
PLATFORM=1.911
PLINTH=6.263
RISER=.364
WHITE='#e8e9e3'
PAINT='#dcded6'
STONE='#b8b6aa'
DECK='#767d7b'
PROFILE={'blue':('#198cd0','#155988'),'amber':('#efad28','#b57318'),'red':('#db293b','#a22229')}


def coord(u,h,v):
    x,z=A+np.array([u,v*SCALE])@ROT
    return [round(float(x),4),round(float(h),4),round(float(z),4)]


def commit(g,local):
    for col,blocks in local.parts.items():
        if not blocks:continue
        tri=np.concatenate(blocks).astype(float)
        tri[:,:,[0,2]]=A+(tri[:,:,[0,2]]*[1.,SCALE])@ROT
        g.parts[col].append(tri.astype('f'))
        g.stats[g.section]+=len(tri)
    for quad,width,height in local.net:
        g.net.append(([coord(*p)for p in quad],width,height))


def _clear(s):
    def match(mat,t,l,h,c):
        return ((l[:,0]>339.91)&(h[:,0]<365.88)&(l[:,2]>243.154)&(h[:,2]<307.18)
                &(l[:,1]>.07)&(h[:,1]<4.77))
    start=len(s.strip)
    s.edit({53},match,'ground-sh-west-stand-blocks-and-closed-front-rail')
    count=sum(r['removed'] for r in s.strip[start:])
    assert count==11934,count
    return count


def _chairs(g,tone):
    # A shallow transverse scoop is deepest at the joint between the
    # seat pan and back. The turned-down front lip covers the support.
    col,edge=PROFILE[tone]
    for j in range(-10,11):
        centre=.521*SCALE*j
        rows=[]
        for x,y,w,d in ((-.205,.725,.174,.012),(-.194,.685,.213,.029),
                        (-.155,.437,.226,.049),(-.123,.388,.228,.042),
                        (.118,.369,.229,.031),(.218,.393,.208,.012),(.236,.329,.186,.001)):
            rows.append([(x+(d*a*a if x<-.15 else 0.),y+(d*a*a if x>=-.15 else -.015*a*a),
                          centre+w*a) for a in (-1.,-.52,0.,.52,1.)])
        for a,b in zip(rows,rows[1:]):
            for k in range(4):g.quad(a[k],a[k+1],b[k+1],b[k],'skin:'+col)
        # Return lips are visible through the gap between adjacent seats.
        for k in (0,4):
            for i,(a,b) in enumerate(zip(rows,rows[1:])):
                off=np.array([-.029,0.,0.])if i<2 else np.array([0.,-.029,0.])
                g.quad(a[k],b[k],b[k]+off,a[k]+off,edge)
        for k in range(4):
            a,b=rows[0][k:k+2]
            g.quad(a,b,b+np.array([-.029,0.,0.]),a+np.array([-.029,0.,0.]),col)
        g.box(.023,.182,centre,.096,.36,.088,'#464e50')
        g.box(.023,.034,centre,.199,.064,.132,'#626c6f')
        g.box(.022,.34,centre,.308,.058,.156,edge)
    # Use one material per row. The supports keep hard edges at right angles.
    for mat in list(g.parts):
        if mat.startswith('#'):g.parts['skin:'+mat].extend(g.parts.pop(mat))


def _rows(s,g):
    colors=('blue','amber','red','amber','blue')
    for key in PROFILE:
        s.kit('Shahe stand '+key,lambda a:_chairs(a,key))
    for i in range(9):
        y=PLATFORM+RISER*i
        east=4.918-i*1.035
        x=east-.655
        for name,z in zip(colors,ROWS):
            s.place('Shahe stand '+name,*coord(x,y,z),angle=ANGLE)
        if i:
            # Each vertical face sits under its own tread, including the
            # two return ends. Adjacent steps do not overlap.
            west=east-1.035
            g.quad((west,y,-31.32),(east,y,-31.32),(east,y,31.24),(west,y,31.24),DECK)
            g.quad((east,y-RISER,-31.32),(east,y,-31.32),(east,y,31.24),(east,y-RISER,31.24),'#696f70')
            for v in (-31.32,31.24):
                g.quad((west,PLATFORM,v),(east,PLATFORM,v),(east,y,v),(west,y,v),'#9da29f')
            for v in AISLES:
                g.box(east+.262,y-.279,v,.524,.194,1.428,'#a4a7a4')
                g.box(east+.498,y-.194,v,.064,.039,1.431,'#c7c9c1')
                g.box(east-.045,y+.001,v,.087,.028,1.437,'#bec2b9')
    g.box(-4.442,PLATFORM+RISER*4,-.04,.104,RISER*8,62.56,'#b5b5aa')


def _rails(g):
    # Both the front curb and rail stop at the four lower flights. A
    # continuous straight run would close the stairs seen in the panorama.
    spans=[(-31.278,AISLES[0]-.837),*((a+.837,b-.837)for a,b in zip(AISLES,AISLES[1:])),
           (AISLES[-1]+.837,31.196)]
    for start,stop in spans:
        z=(start+stop)*.5;L=stop-start
        g.box(6.125,PLATFORM+.128,z,.244,.264,L,'#c2c4be')
        g.box(6.125,PLATFORM+.266,z,.261,.04,L+.005,'#dfdfd4')
        for v in np.linspace(start+.041,stop-.041,8):
            g.post(6.121,v,PLATFORM+.25,PLATFORM+1.135,.029,WHITE,6)
        for h in (.504,.818,1.129):
            g.pipe((6.121,PLATFORM+h,start),(6.121,PLATFORM+h,stop),.036 if h>1 else .022,WHITE,7)
    top=PLATFORM+8*RISER
    g.box(-4.413,top+.065,-.039,.192,.181,62.559,STONE)
    for z in np.linspace(-31.23,31.15,34):
        g.post(-4.411,z,top+.119,top+1.12,.035,WHITE,7)
    for h in (.421,.741,1.103):
        g.pipe((-4.411,top+h,-31.265),(-4.411,top+h,31.185),.04 if h>1 else .027,WHITE,7)
    for v in (-31.235,31.153):
        for i in range(9):
            x=4.335-i*1.035
            h=PLATFORM+RISER*i
            g.post(x,v,h-.012,h+1.133,.037,WHITE,7)
        for h in (.419,.742,1.106):
            r=.04 if h>1 else .024
            g.pipe((-4.414,top+h,v),(-3.945,top+h,v),r,WHITE,7)
            g.pipe((-3.945,top+h,v),(4.335,PLATFORM+h,v),r,WHITE,7)
            g.pipe((4.335,PLATFORM+h,v),(6.126,PLATFORM+h,v),r,WHITE,7)


def _stairs(g):
    # Only the visible exterior wall and its low lights are represented.
    # There is no interior or indication of access beneath the seats.
    g.box(.909,(PLATFORM-.079)*.5,-.04,10.708,PLATFORM+.079,62.56,'#cdc9bb')
    g.box(6.274,1.755,-.04,.183,.167,62.583,'#e0ded2')
    g.box(6.277,.268,-.04,.115,.296,62.587,'#9a9c92')
    for v in AISLES:
        # White trim, paired light and thin diagonal grille next to the stair.
        z=v+1.653
        g.box(6.309,.919,z,.151,.709,.998,'#e1dfd2')
        g.box(6.384,.937,z,.049,.611,.887,'pane:#344e59')
        g.box(6.422,.929,z,.063,.647,.039,'#a7afb0')
        for shift in np.linspace(-.541,.541,7):
            lo=max(-.295,(-.434-shift)/.648)
            hi=min(.295,(.434-shift)/.648)
            if hi-lo<.012:continue
            for sign in (-1,1):
                g.beam((6.455,.936+lo,z+sign*(shift+.648*lo)),
                       (6.455,.936+hi,z+sign*(shift+.648*hi)),.011,.011,'#879192')
        g.box(6.409,.568,z,.177,.077,1.038,PAINT)
        rise=(PLATFORM-GRADE)/11.
        for j in range(11):
            u=PLINTH+.292*(j+.5)
            h=PLATFORM-j*rise
            g.flat(u,v,.292,1.631,h,'#a29f95')
            edge=u+.146
            g.quad((edge,h-rise,v-.8155),(edge,h,v-.8155),(edge,h,v+.8155),(edge,h-rise,v+.8155),'#86877f')
            g.flat(edge-.032,v,.056,1.625,h+.006,'#d0cbbd')
            for k in (-1,1):
                w=v+k*.8155
                g.quad((u-.146,.108,w),(edge,.108,w),(edge,h,w),(u-.146,h,w),'#bdbbae')
        for k in (-1,1):
            b=v+k*.792
            for j in (0,5,10):
                u=PLINTH+(j+.5)*.292;h=PLATFORM-j*rise
                g.post(u,b,h-.007,h+.949,.032,WHITE,6)
            for h in (.549,.935):
                g.pipe((PLINTH+.11,PLATFORM+h,b),(PLINTH+3.117,GRADE+rise+h-.011,b),.031,WHITE,7)
            g.pipe((6.123,PLATFORM+1.129,v+k*.857),(6.389,PLATFORM+.94,b),.033,WHITE)
        g.box(8.012,.044,v,3.692,.203,2.086,'#a29e96')


def catalog(byid,add,ref,pose):
    b=byid['SPORT-STAND']
    b['facade']='西侧露天看台共有五个色块，从北到南依次是蓝、黄、红、黄、蓝。弧面座椅下可见独立支腿。靠近跑道的一侧是浅色矮墙、低窗和通向前沿的台阶，白栏杆在梯口断开。'
    b['limits']='沿用模型中的九排与每段每排二十一席，只作外观示意。前沿标高、四个梯口的间距和低窗数量根据影像估计，不能据此推断实际座位数和出入口状态。'
    b['top']=5.99
    b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),'沙河体育场看台','田径场西看台','沙河看台','东南操场看台']))
    b['foot']=[dict(shell=[coord(u,0,z)[::2]for u,z in
        [(-4.48,-31.32),(6.264,-31.32),(6.264,31.24),(-4.48,31.24)]])]
    for v in AISLES:
        b['foot'].append(dict(shell=[coord(u,0,z)[::2]for u,z in
            ((6.264,v-.817),(9.479,v-.817),(9.479,v+.817),(6.264,v+.817))]))
    b['area']=round(SCALE*(62.56*10.744+4*3.215*1.634),1)
    pts=np.array([p for a in b['foot']for p in a['shell']])
    b['bounds']=[*map(float,pts.min(0)),*map(float,pts.max(0))]


def build(s):
    if s.key!='shahe':return []
    removed=_clear(s)
    g=Geometry('shahe')
    g.begin('stand')
    _stairs(g);_rows(s,g);_rails(g)
    s.static.begin('Shahe | open west stand and lower stair flights')
    commit(s.static,g)
    s.notes.append(dict(section='Shahe | stadium stand',evidence=FILE,retired=removed,
        note='沿用原有五段配色和看台朝向，按足球场边框对齐。抬高前沿，四处通道的前栏杆在梯口处断开。'))
    views=[
      ('along','蓝色座区望向南端',(.045,3.244,-6.054),(-3.286,6.078,-29.249),58,'panorama',
       '从北端较高一排看过去，成排的弧形椅背沿阶梯向上抬升，后侧是三道白色栏杆。'),
      ('shell','蓝色弧面座椅',(-2.93,4.849,-26.166),(-.688,5.025,-25.049),42,'panorama',
       '坐面向中部收低，靠背两端有圆角。前后两排各有独立支腿，后排离白栏杆较近。'),
      ('centre','中部红椅与排间台阶',(-.543,3.878,-4.574),(4.28,3.192,-7.398),45,'meet',
       '中段是红色座椅。台阶夹在相邻色区之间，浅色踏步边线与较暗的座席平台相邻。'),
      ('entry','面向跑道的台阶和低窗',(6.156,1.789,-18.231),(14.231,1.714,-15.047),49,'front',
       '看台和跑道之间有一段带白色扶手的外阶。墙脚的低窗有浅色边框，栏杆在梯口处留出开口。'),
      ('steps','从前沿看席间通道',(2.276,3.176,6.25),(8.337,3.141,6.207),53,'meet',
       '前沿通向黄红两区之间的台阶。入口位置参照影像中的栏杆转折，梯段宽度与级数按模型近似。'),
      ('colours','五段座区和白色栏杆',(1.29,2.878,-.405),(43.959,9.38,5.228),51,'across',
       '蓝色座区在看台两端，中部是红色座区，两边各有一段黄色座区。露天看台后方有成排树木。')]
    return [dict(id='SPORT-STAND',title=title,code='refine-obs-groundsh-'+tag,target=coord(*t),
        eye=coord(*e),fov=fov,aspect=1.42,url=SRC[k]['url'],sourceTitle=SRC[k]['title'],description=note)
        for tag,title,t,e,fov,k,note in views]
