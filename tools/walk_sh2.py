"""Public approach between the north wings of Shahe Dormitories 1 and 2.
The archived campus panorama and handover photos constrain the two different
gable treatments. Old plaques remain registered on the grey masonry.
"""
from pathlib import Path
from math import pi
import json
import numpy as np
from shapely.geometry import Polygon,box
from refine_sh import _Face,FLOORS

FILE='evidence/walk-sh2.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']


def _light(f,u,y,w,h,d,n=2):
    f.pane(u,y,d,w,h,'#604938')
    f.pane(u,y,d+.011,w-.075,h-.082,'#bbc1b9')
    f.pane(u,y,d+.025,w-.148,h-.167,'pane:#435969')
    for i in range(1,n):
        f.block(u+w*(i/n-.5),y,d+.043,.047,h-.093,.064,'#bdc4be')
    f.block(u,y-h/2+.029,d+.051,w+.034,.067,.113,'#e2d1ae')


def _arrow(f,u,h,d,sign,w):
    for k in (-1,1):
        f.beam((u+sign*w*.392,h,d),(u+sign*w*.287,h+k*.071,d),.013,.023,'#e3e6e8')
    f.pane(u+sign*w*.284,h,d-.005,w*.217,.022,'#e3e6e8')


def _retire(s):
    # Remove old warm gable infills, keeping the grey wall with all six
    # horizontal bands. Only the rightmost north-facing strip at No.2
    # occupies the square stair lights seen from across the street.
    total=[0,0,0,0]
    def cut(mat,t,lo,hi,mid):
        x,y,z=lo.T;X,Y,Z=hi.T
        end=(z>-50.1)&(Z<-38.96)&(y>.07)&(Y<22.206)
        west=end&(x>334.78)&(X<335.03)&(z>-44.5)
        east=end&(x>317.97)&(X<318.23)&(Z<-44.5)
        north=(x>313)&(X<317.4)&(z>-51.7)&(Z<-49.75)&(y>.095)&(Y<21.43)
        # V4 carried a 166 m strip through the entire pair at +0.333 m.
        # Its south edge cut the new centreline, the hall and the bicycle row.
        top=t[:,:,1]
        stale=(x>236.99)&(X<403.01)&(z>-14.89)&(Z<-11.11)
        stale&=((abs(top-.247)<.0001)|(abs(top-.333)<.0001)).all(1)
        for i,which in enumerate((west,east,north,stale)):
            total[i]+=int(which.sum())
        return west|east|north|stale
    s.edit({53,54},cut,'sh-one-two-north-end-and-stair-windows')
    assert total==[108,108,60,12],total
    return total


def _locate(g):
    # Keep both plaques intact. Bring them to the near end of the grey
    # wall, and place the existing swan-neck light by the corner hedge.
    moved=[0,0,0]
    for parts in g.parts.values():
        for v in parts:
            if not len(v):continue
            x,y,z=v[0,0]
            if not (329.3<x<335.15 or 317.95<x<318.25):continue
            if not (-46.55<z<-41.505 and -.06<y<7.31):continue
            for i,(X,Z,delta) in enumerate(((334.87,-45.83,-2.776),(318.13,-43.23,-5.327))):
                if abs(x-X)<.164 and abs(z-Z)<.648 and 3.987<y<4.705:
                    assert np.all(abs(v[:,:,2]-Z)<.648)
                    v[:,:,2]+=delta
                    moved[i]+=len(v)
            if 329.41<x<331.83 and -41.97<z<-41.51:
                assert np.all(abs(v[:,:,2]+41.74)<.23)
                v[:,:,0]-=.923
                v[:,:,2]-=12.691
                moved[2]+=len(v)
    assert moved==[223,240,252],moved
    return moved


def _gable(g,n):
    x,k=(335.,1)if n==1 else (318.,-1)
    f=_Face(g,x,-44.5,'west' if n==1 else 'east')
    warm='lining:#c18a60' if n==1 else 'lining:#bf8868'
    # One long plain wall, one narrow dark slot and one projecting return.
    f.block(-2.382*k,11.912,.008,6.234,20.606,.053,'lining:#aaa8a0')
    f.block(-2.382*k,.805,.007,6.232,1.495,.063,'#767c7d')
    f.block(.714*k,11.022,.112,.157,21.888,.267,'#aa9c89')
    # The two-pane basement light is especially clear on No. 2.
    _light(f,-2.195*k,1.067,1.193,.622,.052)
    f.block(1.522*k,11.176,.087,1.46,22.231,.186,'#724e45')
    f.block(1.533*k,.872,.179,1.314,1.596,.029,'#374954')
    f.block(1.572*k,22.349,.638,1.697,.18,1.335,'#cab392')
    f.block(3.867*k,11.146,.593,3.326,22.237,1.252,warm)
    f.block(3.867*k,22.304,.6,3.401,.143,1.345,'#986949')
    f.block(3.874*k,22.395,.623,3.425,.065,1.387,'#e3c596')
    for j,y in enumerate(FLOORS):
        _light(f,1.489*k,y,1.203,1.841,.19)
        f.pane(1.489*k,y+.51,.275,1.159,.07,'#cbd0c4')
        u=3.784*k
        _light(f,u,y,1.606,1.717,1.237)
        f.pane(u,y+.399,1.31,1.511,.059,'#d4c8ad')
        for r in (-1,1):
            f.block(u+r*.89,y,1.308,.176,1.929,.195,warm)
        f.block(u,y+.933,1.319,1.635,.144,.227,warm)
        f.block(u,y-.933,1.315,1.666,.139,.225,'#bd8968')
        # Thin, darker lintel in the return seen edge-on from the street.
        f.block(u,y+.84,1.324,1.621,.044,.215,'#614e41')
        f.pane(3.87*k,y-1.156,1.233,3.271,.014,'#9e735a')
    # Sloping orange parapets turn the corner toward the interior court.
    panels=[(5.48,.088),(7.98,.088),(7.98,1.409),(5.48,3.037)]
    def point(idx,d):
        u,y=panels[idx]
        return f.p(k*u,y,d)
    for d in (.982,1.212):
        g.quad(*(point(j,d)for j in range(4)),warm)
    for j in (1,2):
        g.quad(point(j,.982),point(j+1,.982),point(j+1,1.212),point(j,1.212),'#b68366')
    f.beam((5.488*k,3.064,1.098),(7.97*k,1.45,1.098),.296,.067,'#d8b694')
    for j in range(8):
        y=.29+.235*j
        end=7.98 if y<1.4 else 7.98-(y-1.4)/.65
        f.pane(k*(5.54+end)*.5,y,1.222,end-5.54,.011,'#9d674d')


def _north(g):
    # Four square lights per upper landing face the cross street, while
    # the two grey road-facing walls have ordinary paired windows.
    f=_Face(g,315.972,-50,'north')
    f.block(0,11.186,.184,4.287,22.432,.444,'lining:#c38d68')
    for j,y in enumerate(FLOORS[1:]):
        for k in (-1,1):
            for r in (-1,1):
                u=k*.538
                h=y+r*.504
                _light(f,u,h,.855,.757,.419,n=1)
                f.block(u,h+.407,.477,.932,.081,.153,'#9d7156')
                for side in (-1,1):
                    f.block(u+side*.46,h,.477,.056,.815,.147,'#b08467')
        for q in (-1.52,-.745,.0,.747,1.498):
            if abs(q)<.2 or abs(q)>1.4:
                f.pane(0,y+q,.417,4.215,.013,'#aa8068')
    # Thin return lights and projecting guards on No.1's north corner.
    f=_Face(g,335.,-49.537,'west')
    for y in FLOORS:
        _light(f,0,y,.856,2.194,.083,n=1)
        f.block(.006,y+.511,.142,.849,.063,.088,'#c2c3b7')
        x,z=335.359,-50.485
        g.box(x,y-1.326,z,1.599,.109,1.217,'#d8d0bf')
        for a in (-.703,.718):
            g.box(x+a,y-1.061,z-.546,.038,.485,.04,'#5a544b')
        for h in (-1.153,-.977,-.81):
            g.box(x,y+h,z-.544,1.497,.027,.038,'#574e46')
            g.box(x-.72,y+h,z-.053,.031,.03,.973,'#625b52')
        g.box(x-.705,y-1.061,z+.423,.038,.485,.04,'#655d54')


def _board(g,x,z,number):
    # Roofed notice cases. Use blank coloured panels instead of reproducing
    # photographs or putting names and events on tiny unreadable posters.
    f=_Face(g,x,z,'north')
    w=number*2.088
    f.block(0,1.592,0,w+.165,1.843,.119,'#4e5e61')
    f.block(0,2.517,.024,w+.278,.094,.334,'#879794')
    for j in range(number+1):
        u=(j-number*.5)*2.088
        f.block(u,1.284,.013,.086,2.512,.153,'#859494')
    for j in range(number):
        u=(j+.5-number*.5)*2.088
        f.pane(u,1.38,.094,1.975,1.282,'#cad9d6')
        f.pane(u,2.239,.096,1.977,.344,'pane:#769da2')
        f.pane(u,1.881,.112,1.861,.177,'#728f9f')
        for k in range(4):
            f.pane(u-.686+.458*k,1.349,.117,.391,.702,('#7ba3b5','#9db1b0','#8aa2a5')[(k+j)%3])
            f.pane(u-.686+.458*k,.874,.12,.393,.091,'#b0b7b3')


def _sign(g,x,z,sign):
    f=_Face(g,x,z,'north')
    g.post(x,z,.014,1.81,.046,'#8a9394')
    f.block(.542*sign,1.535,.035,1.087,.324,.071,'#264781')
    _arrow(f,.542*sign,1.531,.089,sign,1.071)
    g.label('学生公寓',f.p(.422*sign,1.534,.09),.574,'#e2e5e7','north')


def _street(s):
    g=s.static
    g.begin('Shahe | paired dormitory corner and road')
    # Keep the crosswalk and running track elsewhere. Fit the lanes to the
    # surviving edge of the university plan and the two existing dorm courts.
    stone='tile:#9a9d99'
    cross=box(242.331,-64.041,410.178,-58.941)
    arm=box(322.486,-58.99,329.655,9.473)
    surface=cross.union(arm)
    from shahe_lanes import LEFT,RIGHT,PAVEMENT
    g.poly(surface,.171,PAVEMENT,.098)
    g.quad((322.486,.171,9.473),(322.486,.151,11.881),
           (329.655,.151,11.881),(329.655,.171,9.473),PAVEMENT)
    # Along the main lane, the pale double border stops at the side road.
    for x,X in ((242.331,322.486),(329.655,410.178)):
        g.tile([x,-58.941,X,-56.223],.178,stone)
        g.flat((x+X)/2,-57.496,X-x,.254,.19,'#c1a167')
        g.flat((x+X)/2,-56.27,X-x,.101,.194,'#cdcabe')
        for z in (-58.976,-59.093):
            g.flat((x+X)/2,z,X-x,.061,.182,'#ecece4')
    # Keep the existing tree on the opposite side in its tree pit.
    north=box(242.331,-66.157,410.178,-64.041)
    g.poly(north.difference(box(343.239,-66.212,344.521,-65.207))
           .difference(box(LEFT,-66.2,RIGHT,-64.)),.174,stone)
    for z in (-63.856,-64.009):
        for a,b in ((242.331,LEFT),(RIGHT,410.178)):
            g.flat((a+b)/2,z,b-a,.068,.181,'#ebece3')
    for x0 in (242.331,329.655):
        end=322.486 if x0<300 else 410.178
        for u in np.arange(x0+.891,end,.891):
            g.flat(u,-57.585,.018,2.665,.185,'#808783')
    for j in (-1,1):
        x=326.07+j*3.585
        u=x+j*1.191
        g.flat(u,-46.206,2.382,25.471,.18,'tile:#838a88')
        g.flat(x+j*.32,-46.206,.631,25.471,.189,'#c7c5b8')
        g.flat(x+j*1.929,-46.206,.236,25.471,.191,'#c6a265')
        for z in np.arange(-58.835,-33.58,.937):
            g.flat(u,z,2.346,.014,.197,'#737a78')
    # Extend the side paths to the brick parapets, leaving green space
    # at the two photographed corners instead of grass across the footways.
    g.tile([317.987,-45.316,320.124,-33.286],.163,stone)
    g.tile([332.024,-43.92,335.018,-33.311],.166,stone)
    for x,z,L,B in ((333.621,-49.831,2.71,11.61),(319.013,-50.86,1.673,10.08),
                    (314.37,-54.71,7.632,1.207),(337.732,-54.83,5.872,1.19)):
        g.box(x,.257,z,L,.314,B,'#546635')
        g.box(x,.429,z,L-.043,.216,B-.061,'#637b40')
        n=int(max(L,B)/.738)
        for i in range(n):
            dx=(i-(n-1)/2)*.735
            for k in (-1,1):
                dh=.237*k
                s.place('Privet',x+(dx if L>B else dh),.394,z+(dx if L<B else dh),i*.771+dh,1.197+.084*k)
    _sign(g,333.422,-55.693,1)
    _sign(g,318.506,-55.81,-1)
    _board(g,336.308,-55.753,1)
    for x,n in ((304.813,4),(292.363,4),(355.751,4),(368.241,4)):
        _board(g,x,-55.497,n)
    # The old tree projected straight across the four squares and the
    # signpost. Keep its paired crown in the planted verge by the cases.
    for node in (1,2):
        poses=s.inst[node]
        take=(abs(poses[:,0]-317.397)<.004)&(abs(poses[:,2]+55.794)<.004)
        assert take.sum()==1
        poses[take,0],poses[take,2]=310.39,-52.975
    # Twin bins set back from the painted edge on the west side.
    g.box(316.112,.152,-56.045,1.351,.248,.662,'#393f42')
    for i in (-1,1):
        x=316.112+.296*i
        g.box(x,.623,-56.045,.558,.856,.509,'#738085')
        g.box(x,.663,-56.327,.457,.654,.033,'#c2c8c1')
        g.box(x,.816,-56.355,.166,.127,.018,'#426d69')
        g.box(x,1.145,-56.045,.555,.217,.419,'#26353c')
    g.box(316.112,1.296,-56.07,1.306,.081,.595,'#58656b')
    g.box(316.112,1.349,-56.069,1.359,.038,.627,'#97a39c')

def _court(s):
    g=s.static
    g.begin('Shahe | paired dormitory court threshold')
    for x,X,z in ((301.2,322.478,-20.),(329.665,349.978,-21.5)):
        g.tile([x,z-4.396,X,z+4.396],.176,'tile:#b6b0a6')
        g.flat((x+X)/2,z,X-x,1.746,.183,'tile:#d6d4c8')
        for v in (-1,1):
            g.flat((x+X)/2,z+v*3.901,X-x,.39,.185,'#9b9a91')
        for a in np.arange(x+.67,X-.01,1.482):
            g.flat(a,z,.018,8.723,.19,'#a09c94')
    # Small groups stand across the street from the No.1 steps in the old
    # photograph. Keep the centre clear. Reuse the existing cycle meshes.
    for x,z,sgn in ((332.222,-11.22,-1),(333.755,-30.221,1)):
        for i in range(4):
            s.place('Cycle blue' if i in (0,2,3) else 'Cycle gold',x+.884*i,.154,
                    z+.108*np.sin(i*3.4),angle=sgn*(1.449+.171*np.sin(i*4.5)),scale=.976)


def catalog(byid,add,ref,pose):
    for n in (1,2):
        b=byid['SS20'+str(n)]
        b['facade']+=' 北翼临路的灰色山墙上是白色分层线、楼号小牌与底层短窗。内院一端有较窄的砖色凸墙和深色后退窗带。'
        if n==2:b['facade']+=' 最靠路口的四格小窗朝北。'
        b['limits']+=' 北翼侧窗依据生活区全景，斜墙长度、牌面、绿篱及车的位置按可见比例近似。'


def build(s):
    if s.key!='shahe':return []
    retired=_retire(s)
    moved=_locate(s.static)
    s.static.begin('Shahe | asymmetric dormitory ends')
    for i in (1,2):_gable(s.static,i)
    _north(s.static)
    _street(s)
    _court(s)
    s.notes.append(dict(section='Shahe | facing gables at dormitories one and two',
        evidence=FILE,retired=retired,registered=moved,note='沿用原先两块楼号牌和弧臂灯，按楼间路全景调整位置。2公寓四格小窗转到北侧，门厅与台阶未动。'))
    shots=[
       ('SS201','street','从横路看两栋公寓',[326.094,5.016,-42.011],[326.284,1.754,-63.757],71,1.39,'panorama',
        '从横路朝南，左边是1公寓，右边是2公寓。路口两侧有灰色条纹山墙、短绿篱和带蓝色小牌的指示杆。'),
       ('SS201','one','1公寓北翼转角',[335.067,5.378,-48.969],[325.767,1.913,-61.275],56,1.44,'panorama',
        '楼号牌靠近窗带一端。向里看，砖色墙边有一列较深的窄窗，近处是曲臂路灯。'),
       ('SS202','two','2公寓朝北的四格小窗',[316.069,7.326,-49.97],[324.82,2.221,-61.217],56,1.43,'panorama',
        '四格小窗沿北墙上下排列，灰色山墙下另有一扇小窗。北面和侧面开窗方向按实景全景调整。'),
       ('SS202','two-bay','2公寓的凹窗与砖色矮墙',[318.546,3.391,-41.669],[326.709,1.648,-44.937],55,1.41,'panorama',
        '走进楼间路能看见内退的窄窗。砖色墙边向院内伸出一段带斜边的矮墙，墙后部分没有拍清。'),
       ('SS201','screen','1公寓路边的宣传栏',[355.496,2.317,-55.051],[341.072,1.866,-61.73],43,1.41,'panorama',
        '宣传栏沿树丛排布。它们的朝向参考路口全景与改造照片，栏内文字和图片省略。'),
       ('SS202','sign','2公寓楼号与近路口绿篱',[318.1,3.272,-48.006],[323.043,1.679,-51.347],49,1.42,'panorama',
        '浅色横缝穿过灰墙，白底小牌靠近路口。旁边可以看到底部的小窗和沿墙的低绿篱。'),
       ('SS201','court','通往1公寓台阶的铺地',[354.386,3.112,-21.556],[318.945,1.916,-21.347],47,1.41,'court',
        '宽台阶与楼间路之间有浅色铺地，自行车停在通道两侧。车辆和铺地分格参考历史照片，不表示现有停车安排。'),
       ('SS202','avenue','公寓北侧的行道与展板',[300.133,2.151,-56.362],[317.883,1.729,-61.503],44,1.38,'renovation',
        '沿公寓北侧可见成组宣传栏、横向窗带和较深的窗下板。展板位置按全景与改造对比图估计。')]
    return [dict(id=bid,title=title,code='refine-obs-walksh2-'+tag,target=t,eye=e,fov=fov,
       aspect=aspect,url=SRC[src]['url'],sourceTitle=SRC[src]['title'],description=desc)
       for bid,tag,title,t,e,fov,aspect,src,desc in shots]
