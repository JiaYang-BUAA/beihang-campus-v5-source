"""Photographic correction of the immobile silver exhibit and its lawn.

Only visible museum surfaces are described. Dimensions and the obscured
side are approximate; no operating equipment or interiors are represented.
"""
from pathlib import Path
from math import sin,cos,pi
import json
import numpy as np
import observed_park as park
from sight_sh import archive,unplace,photos,silk,trace,fillet,decal,GREY,WHITE,SEAL

FILE='evidence/sight-sh3.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
ALU='skin:#bec7c6'
RIM='steel:#c7c7b9'
DARK='#3d4648'


def _glass(g):
    # Match the old rim and then roll forward to the visibly slanted end
    # face. The lower surround is opaque except for the front and flanks.
    shape=[(14.93,3.43,1.247,1.29,0),(15.601,3.437,1.158,1.196,.021),
           (15.884,3.469,1.138,1.147,.031),(16.409,3.485,1.1,1.084,.066),
           (17.092,3.49,.949,.941,.25),(17.388,3.492,.832,.794,.396),
           (17.519,3.48,.711,.651,.456)]
    def color(k,y,j):
        if k<2 or (k==2 and y<-.05) or (y<-.745 and k<5):return ALU
        if k==5:return RIM
        if y<-.055:return 'pane:#5b7277'
        return ('pane:#4f606c','pane:#445361','pane:#586d7b')[min(2,k-2)]
    rows=silk(g,shape,color)
    for k,r in ((2,.025),(3,.045),(5,.048),(6,.065)):
        a=rows[k]
        fillet(g,a,r,'skin:#c6c8be')
    for i in (0,6,12,18):trace(g,[a[i]for a in rows[2:6]],.042,RIM,6)
    for i in (22,32):trace(g,[a[i]for a in rows[3:6]],.029,RIM,6)
    p=rows[-1]
    for i in range(36):
        x,y,z=shape[-1][:3]
        g.raw([p[i],p[(i+1)%36],(x+.008,y,0)],[[0,1,2]],'pane:#354f5d'if i<18 else 'pane:#495e62')
    trace(g,[p[0],p[18]],.024,'#acafa7')
    g.orb(12.959,2.093,0,1.649,.459,.922,'skin:#dbdacc',28,9)
    # Several dark slivers are legible ahead of the broad upper glazing.
    f=[(.31,3.43,1.46,1.50),(10.88,3.43,1.51,1.54),(14.93,3.43,1.247,1.29),
       (15.601,3.437,1.158,1.196),(15.884,3.469,1.138,1.147)]
    decal(g,f,9.43,3.716,4.62)
    for j in range(3):park.porthole(g,f,14.953+.288*j,3.836,.081,.124)
    for side in (-1,1):
        def p(x,y,z):return(x,y,side*z)
        a=[p(11.169,4.161,1.355),p(12.009,4.205,1.283),p(12.892,4.224,1.209),
           p(13.861,4.251,1.053),p(14.64,4.314,.692),p(14.858,4.389,0)]
        b=[p(11.365,4.977,.742),p(12.083,5.081,.722),p(12.844,5.064,.719),
           p(13.421,4.986,.676),p(13.992,4.892,.468),p(14.176,4.861,0)]
        for j in range(5):
            g.quad(a[j],a[j+1],b[j+1],b[j],('pane:#3e5661','pane:#465c6a')[j%2])
            g.pipe(a[j],b[j],.036,'#b1bbb6',7)
            r=b[j];u=b[j+1]
            if j<4:g.quad(r,u,(u[0],u[1]+.028,0),(r[0],r[1]+.028,0),ALU)
            else:g.raw([r,u,(r[0],r[1]+.028,0)],[[0,1,2]],ALU)
        if side>0:g.pipe(a[-1],b[-1],.038,RIM,7)
        trace(g,a,.039,'#b2bcbd');trace(g,b,.041,RIM)
        # Exterior lip around the two dark circular faces in the photograph.
        z=side*2.063
        for h,r,Y in [(5.337,.808,3.741),(5.44,.762,3.734),(5.507,.672,3.724),(5.475,.611,3.718)]:
            a=np.arange(36)*pi/18
            pts=np.c_[np.full_like(a,h),Y+r*np.sin(a),z+.976*r*np.cos(a)]
            if h!=5.337:
                for k in range(36):g.quad(prev[k-1],prev[k],pts[k],pts[k-1],RIM if h>5.448 else ALU)
            prev=pts
        g.raw(np.vstack((pts,[5.459,3.719,z])),[(36,i,(i+1)%36)for i in range(36)],'#263137')
        g.pipe((5.488,3.298,z-.34),(5.495,3.701,z+.488),.043,'#a73b2c',6)
    g.quad((11.169,4.161,-1.355),(11.169,4.161,1.355),(11.365,4.977,.742),(11.365,4.977,-.742),ALU)


def _tyre(g,x,y,z,r,w):
    def sleeve(a,b,d,t,n=24):g.pipe((x,y,z+a),(x,y,z+b),d,t,n)
    sleeve(-w,w,r,'#383c3d',28)
    for s in (-1,1):
        sleeve((w-.012)*s,(w+.021)*s,r*.69,'#232c31')
        sleeve((w+.015)*s,(w+.039)*s,r*.564,'#799391')
        sleeve((w+.032)*s,(w+.054)*s,r*.324,'#5c7874')
        sleeve((w+.052)*s,(w+.073)*s,r*.159,'#a4afaa')
        for a in np.arange(7)*2*pi/7:
            xx=x+r*.432*cos(a);yy=y+r*.432*sin(a)
            g.pipe((xx,yy,z+(w+.033)*s),(xx,yy,z+(w+.052)*s),.017,'#465753',5)


def _lower(g):
    # The static casting sits above a pair of wheels on a low rectangular
    # plinth. The old single wheel and overlapping pads are removed together.
    x=11.683
    for sign in (-1,1):
        _tyre(g,x,.652,.284*sign,.548,.159)
        g.pipe((x,.649,.139*sign),(x,1.051,.069*sign),.067,'#606b6c',7)
        g.box(11.027,1.893,sign*.328,1.646,.298,.068,'#b8bdb9')
        g.box(11.119,1.967,sign*.348,1.594,.041,.026,'#798784')
        z=sign*4.879
        g.box(-3.054,.025,z,2.406,.118,1.646,'#b4a58c')
        for i in (-1,1):
            X=-3.047+i*.481
            for j in (-1,1):_tyre(g,X,.544,z+j*.264,.461,.167)
            g.pipe((X,.543,z),(X-.013,1.62,z),.081,'#626c70',8)
        g.box(-3.033,2.86,z,1.062,.689,1.283,'#5c6260')
        g.pipe((-3.033,1.119,z),(-3.047,3.504,z),.131,'#5e7172',9)
        g.beam((-3.56,1.444,z),(-2.538,1.444,z),.122,.158,'#697578')
    g.box(x,.031,0,1.873,.151,1.48,'#9a9a8d')
    g.box(x,.026,0,1.859,.166,.083,'#555d5c')
    g.pipe((x,.684,0),(x,2.111,0),.106,'#65757b',10)
    for h in (1.027,1.282,1.533,1.786):
        g.post(x,0,h-.045,h+.045,.152,'#859393',10)


def _silver(g):
    _glass(g);_lower(g)


def catalog(byid,add,ref,pose):
    b=byid['SH-AIR02']
    b['facade']='机头下部是向后斜收的分格玻璃，银灰色外壳有一道较浅的下缘。前方的成对黑轮落在矩形浅色垫上。'
    b['limits']+=' 玻璃分色、可见轮面和低矮垫板取现场斜照的近似。被遮挡的一侧按轮廓延续。'
    b['latestChange']='按冬季低角度照片校正外露圆窗、银色包边和成对轮面，清理了旧模型重叠的轮子。'
    b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),'银灰色展机','沙河馆银色展机']))


def build(s):
    if s.key!='shahe':return []
    old=archive(s,2,lambda lo,hi,tone:(lo[:,0]>14.925)|tone('090a0a','404642','090d0d','2f3330','31332e','5d0e09'))
    assert old==3748,old
    n=unplace(s,2,park.silver,.229)
    park.exhibit(s,2,_silver,.229)
    for j,(x,z,y)in enumerate([(344.074,72.436,.227),(342.786,71.694,.227),
                                (341.726,79.341,.227),(338.951,82.115,.227),(347.116,87.447,.227)]):
        s.place('Museum low broadleaf clusters',x,y,z,.624*j,1.39+.286*sin(3.8*j))
    s.notes.append(dict(section='Shahe | silver exhibit on the west lawn',evidence=FILE,
        retired=[old,n],note='保留银灰展机的展位和两翼。只参照公开实拍补能从地面看见的外观。'))
    at=lambda p:park.orient(2,p,.229)
    return photos(3,SRC,[
        (2,'从草坪看银灰色展机','lawn',at([8.58,2.773,.278]),at([25.267,.817,-7.033]),50,'front',
         '低处可以看到展机向两边展开的轮廓。银色包边、成对的前轮和几丛细长叶片来自同一张冬季照片。'),
        (2,'前端的斜面和银色窗框','glass',at([16.711,3.61,.042]),at([20.926,1.788,-4.528]),38,'front',
         '最前端的玻璃向后斜收，宽银边绕过上方，再与侧面的窄框接在一起。下方露出一段浅色弧面。'),
        (2,'矩形垫上的成对车轮','pair',at([11.681,1.172,-.181]),at([15.633,.735,-1.907]),42,'front',
         '两只黑色前轮分别露出较浅的圆形侧面，落在一块低矮的矩形垫上。遮挡处按照片近似。'),
        (2,'从树带看展机侧面','side',at([9.797,3.389,.812]),at([16.218,6.157,19.219]),43,'over',
         '绕到公寓一侧看，侧面能看到一排小窗，银灰色外壳的下沿比上面浅。近处有遮挡部分展机的树木。'),
        (2,'两架展机之间的草坪','between',[370.471,2.639,72.752],[363.118,20.099,47.972],46,'over',
         '草地中间有几棵较高的树。两件大型展品之间留着一段开敞草坪，旁边的浅色步道向北弯曲。')])
