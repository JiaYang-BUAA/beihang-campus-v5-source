"""Xueyuan: two masonry links from the old main wings to the H-shaped halls.

The open walk is an exterior space. The upper storey is a closed shell.
See evidence/court-link.json for the public evidence and limits.
"""
from pathlib import Path
from math import sin, cos, pi
import json
import numpy as np
from shapely.geometry import box
from shapely import union_all
from refine_xy import Face

REC=json.loads((Path(__file__).resolve().parents[1]/'evidence/court-link.json').read_text('utf8'))
AX=337.8
LIME='stone:#d7cbb4'
ECRU='stone:#e6dcc8'
TAN='stone:#bcae97'
BASE='stone:#a39682'
PAVED='walk:#c3baab'
INNER='#b7a790'
SAND='#d8c9af'
GLASS='pane:#354852'
EDGE='#655747'
SHADE='#776f60'
# Each tuple describes the outer teaching range, the main building, the
# road edges and the actual extent of the cross wing in this revision.
ROWS=((-390.,-343.2,-366.2,-356.2,343.2),
      (-168.,-214.8,-190.1,-201.1,349.))


def _remove(s):
    def test(m,t,l,h,c):
        x,y,z=l.T
        X,Y,Z=h.T
        both=(x>331.832)&(X<343.265)&(((z>-392.677)&(Z<-341.978))|((z>-216.55)&(Z<-165.25)))
        if m==1:
            return (x>343.097)&(X<343.146)&(z>-186.6)&(Z<-151.82)
        if m==59:
            return both&(abs(abs(t[:,:,1]-6.984)-1.89)<.001).all(1)
        saved=(abs(t[:,:,1]-4.21)<.0005).any(1)|(abs(t[:,:,1]-8.485)<.0005).any(1)
        bridge=both&(y>-.02)&(Y<9.18)&((Y>.40)|np.isclose(y,0))&~saved
        detached=(x>343.042)&(X<343.38)&(z>-188.591)&(Z<-149.85)&((Z-z>37.9)|(Z<-187.)|(z>-150.))
        n=(abs(t[:,:,0]-337.4)<2.977).all(1)&(((z>-366.61)&(Z<-366.19))|((z>-356.29)&(Z<-355.72)))
        a=(abs(t[:,:,0]-337.6)<1.948).all(1)&(((z>-201.5)&(Z<-201.1))|((z>-190.17)&(Z<-189.7)))
        return bridge|detached|((n|a)&(Y<.35)&(y>.08))
    start=len(s.strip)
    s.edit([0,1,59],test,'courts | superseded bridge frames, suspended west windows and whole kerbs at the two walks')
    found={i:sum(q['removed'] for q in s.strip[start:] if q['mat']==i) for i in (0,1,59)}
    # field_main has already retired 68 of the 1,344 limestone faces
    # at the two main building returns. The rest belong to this pass.
    assert found=={0:1444,1:432,59:48},found


def _column(g):
    # Successive projecting and rebated square courses instead of one prism.
    for low,top,w,m in ((-.22,.29,1.019,BASE),(.29,.42,.935,TAN),(.42,.96,.798,LIME),
                        (.96,1.058,.863,TAN),(1.058,1.193,.989,ECRU),(1.193,1.237,.819,INNER),
                        (1.237,4.109,.686,LIME),(4.109,4.19,.785,ECRU),(4.19,4.313,.879,TAN),
                        (4.313,4.842,.76,LIME)):
        g.box(0,(low+top)/2,0,w,top-low,w,m)
    for a in (-.291,.291):
        for side in (-1,1):
            g.box(a,2.683,side*.346,.051,2.862,.033,ECRU)
            g.box(side*.346,2.683,a,.033,2.862,.051,ECRU)


def _arch(g):
    # Real continuous intrados, open down to the ground at the centre.
    # Short straight jambs are built into each pier. Two concentric bevels
    # run around each rim. No transparent or coplanar arch cutout.
    r=1.692
    def point(i,offset,z):
        a=pi*i/20
        return ((r+offset)*cos(a),2.693+(1.598+offset)*sin(a),z)
    for i in range(20):
        a=point(i,0,-.294)
        b=point(i+1,0,-.294)
        g.quad(a,b,point(i+1,0,.294),point(i,0,.294),INNER)
        for sign in (-1,1):
            z=.294*sign
            p=point(i,0,z)
            q=point(i+1,0,z)
            g.quad(p,(p[0],4.826,z),(q[0],4.826,z),q,LIME)
            for lo,up,d,e,m in ((0,.059,.294,.329,ECRU),(.059,.119,.329,.332,SAND),
                                               (.119,.176,.332,.296,TAN)):
                g.quad(point(i,lo,d*sign),point(i,up,e*sign),
                       point(i+1,up,e*sign),point(i+1,lo,d*sign),m)
    for i in (-1,1):
        for side in (-1,1):
            g.box(i*1.74,1.96,side*.306,.098,1.465,.064,ECRU)


def _window(g):
    # A recessed lower apron and a tall dark frame with two transoms.
    f=Face(g,0,0,0,1)
    f.box(0,6.856,.028,1.52,2.833,.063,TAN)
    f.box(0,7.193,.084,1.392,2.055,.075,EDGE)
    f.pane(0,7.206,.131,1.247,1.883,GLASS)
    for y in (6.739,7.751):
        f.box(0,y,.151,1.329,.076,.056,EDGE)
    f.pane(.013,7.196,.185,.043,1.856,'#7d7469')
    f.pane(-.307,7.257,.139,.582,.881,'pane:#526370')
    f.box(0,6.121,.163,1.647,.105,.241,ECRU)
    f.box(0,5.719,.059,1.337,.668,.066,'stone:#85867e')
    for sign in (-1,1):
        f.box(sign*.765,6.828,.114,.092,2.892,.146,LIME)
        f.pane(sign*.558,5.722,.102,.022,.503,'#a6a49c')
    for y in (5.482,5.965):
        f.pane(0,y,.113,1.095,.019,'#a6a49c')


def _envelope(s,row):
    z,main,near,far,end=row
    n=-1 if main>z else 1
    # Union of the two bars yields an uninterrupted roof even at the T.
    g=s.static
    def plan(h):
        return union_all((box(331.954,z-2.307-h,end+.054,z+2.307+h),
                   box(AX-2.341-h,min(z,main)-.041,AX+2.341+h,max(z,main)+.041)))
    for h,y,t,m in ((.115,5.12,.329,TAN),(.195,5.297,.177,ECRU),
                    (.014,8.43,3.133,LIME),(.136,8.544,.114,TAN),
                    (.228,8.819,.275,ECRU),(.302,8.897,.078,BASE),
                    (.084,8.932,.035,'stone:#a29987')):
        g.poly(plan(h),y,m,t)
    # The underside of the slab is visible along the entire passage.
    g.poly(plan(.114),4.792,INNER)
    for sign in (-1,1):
        f=Face(g,AX+sign*2.355,z,sign,0)
        # Each opening is contained between pilasters. The varying road
        # width must not move an outer pier in front of a window.
        edges=(z-n*2.342,near+n*.916,far-n*.907,main+n*3.707,main)
        for a,b in zip(edges,edges[1:]):
            count=max(1,round(abs(b-a)/2.782))
            for k in range(count):
                at=a+(b-a)*(k+.5)/count
                s.place('Court arcade | inset window',f.x,0,at,-sign*pi/2)
            for k in range(2,count,2):
                at=a+(b-a)*k/count
                f.box(-sign*(at-z),6.866,.074,.356,3.118,.187,ECRU)
        # Horizontal crosspiece. Only its two exposed returns carry
        # external finishes. The inside of the junction has no glass.
        spans=[(331.989,end)] if sign==n else [(331.989,AX-2.412),(AX+2.412,end)]
        for x0,x1 in spans:
            count=max(1,round((x1-x0)/2.632))
            for a in range(count):
                x=x0+(x1-x0)*(a+.5)/count
                s.place('Court arcade | inset window',x,0,z+sign*2.321,0 if sign==1 else pi)
    # The asphalt passes under a clear shallow span. Projecting string
    # courses and pilaster ends stop outside the clear carriageway.
    for at in (near+n*.916,far-n*.907):
        for sign in (-1,1):
            g.box(AX+sign*2.402,6.838,at,.249,3.524,.591,LIME)
            g.box(AX+sign*2.427,8.395,at,.283,.143,.758,ECRU)
    for sign in (-1,1):
        xx=AX+sign*2.085
        g.box(xx,4.506,(near+far)/2,.692,.614,abs(far-near)+1.918,TAN)
        g.box(xx,4.227,(near+far)/2,.719,.122,abs(far-near)+1.883,ECRU)
    # Occasional vertical rainwater pipes sit against the far reveals.
    for side in (-1,1):
        x=AX+side*2.715
        at=main+n*3.707
        g.pipe((x,.407,at),(x,8.833,at),.079,SHADE,9)
        g.pipe((x,.411,at),(x+.207*side,.26,at),.079,SHADE,9)
        for y in (1.25,3.92,5.714,8.051):
            g.box(x-.248*side,y,at,.69,.066,.183,BASE)

def _walk(s,row):
    z,main,near,far,end=row
    n=-1 if main>z else 1
    g=s.static
    # Continuous walkway: the surface on the main side already includes
    # the threshold. Only extend to the kerb on that side of the road.
    run=.753
    cutoff=near+run*n
    farRun=.34 if n<0 else .814
    stem=box(AX-1.586,min(cutoff,z+n*23.116),AX+1.586,max(cutoff,z+n*23.116))
    branch=box(331.98,z-2.484,end+.019,z+2.484)
    skirt=box(AX-2.59,min(z,cutoff),AX+2.59,max(z,cutoff))
    joined=union_all((stem,branch,skirt))
    g.poly(joined,.177,PAVED,.349)
    s.protect(joined,'Teaching links | column lines and through walks',.391)
    a,b=sorted([far-n*farRun,far-n*1.917])
    g.poly(box(AX-1.676,a,AX+1.676,b),.183,PAVED,.286)
    for sign in (-1,1):
        aa,bb=sorted([far-n*.273,main+n*2.227])
        xx=AX+sign*2.061
        g.poly(box(xx-.492,aa,xx+.492,bb),.169,TAN,.342)
    # Two low ramps end flush at the traffic lanes. The centreline
    # marking and road material between them stay intact.
    for edge,k,length,high in ((near,n,run,.177),(far,-n,farRun,.183)):
        mouth=edge-.019*k
        top=edge+length*k
        g.quad((AX-1.58,.111,mouth),(AX+1.58,.111,mouth),
               (AX+1.58,high,top),(AX-1.58,high,top),PAVED)
        for sign in (-1,1):
            x=AX+sign*1.58
            g.quad((x,.111,mouth),(x,high,top),(x,.012,top),(x,.012,mouth),BASE)
    for sign in (-1,1):
        for left,right in ((z+n*23.16,z+n*2.98),(z-n*2.86,near+n*.811),
                           (far-n*(farRun+.058),main+n*2.156)):
            x=AX+sign*1.596
            g.box(x,.052,(left+right)/2,.142,.409,abs(right-left),TAN)
            g.flat(x-sign*.145,(left+right)/2,.069,abs(right-left),.195,'#8f8474')
    # Low cheeks either side of the passage in the classroom link.
    for side in (-1,1):
        x0,x1=(332.,AX-1.625) if side<0 else (AX+1.625,end)
        a=(x0+x1)/2
        g.box(a,.429,z,x1-x0,.534,4.571,TAN)
        g.box(a,.69,z,x1-x0-.018,.091,4.746,ECRU)
        for d in (-1,1):
            g.box(a,.592,z+d*2.302,x1-x0-.181,.094,.105,BASE)
    for q in np.arange(2,abs(z-near)+22.45,1.423):
        g.flat(AX,z+n*(q-(abs(z-near))),2.964,.024,.191,'#9d9789')
    # Shadows are small contact patches at the moulding bases. We do
    # not use a separate depth-coincident floor below the shaded walk.
    cols=list(np.linspace(z-n*2.07,near+n*.916,5))+list(np.linspace(far-n*.907,main+n*3.707,3))
    cols.append(z+n*2.069)
    for at in cols:
        s.place('Court arcade | moulded arch',AX,0,at)
        for side in (-1,1):
            x=AX+side*2.042
            s.place('Court arcade | stepped pier',x,0,at)
            if abs(at-z)>3:
                g.flat(x,at,1.17,1.181,.187 if n*(at-near)>0 else .185,'#a99d89')
    # Side beams frame open rectangles below the aluminium windows.
    for i,j in zip(cols[:7],cols[1:8]):
        if abs(j-i)>7:continue
        for sign in (-1,1):
            x=AX+sign*2.041
            g.box(x,4.531,(i+j)/2,.625,.556,abs(j-i)+.056,LIME)
            g.box(x,4.201,(i+j)/2,.631,.142,abs(j-i)+.036,ECRU)
        # One recessed ceiling panel per bay, with a shallow octagonal light.
        g.flat(AX,(i+j)/2,2.932,abs(i-j)-.886,4.767,SAND)
        g.border(AX,(i+j)/2,2.852,abs(i-j)-.963,4.746,.098,ECRU)
        g.disk(AX,(i+j)/2,.412,4.73,TAN,8)
        g.disk(AX,(i+j)/2,.324,4.719,'#ede4ce',8)
    for sign in (-1,1):
        at=z+sign*2.067
        for x0,x1 in ((332.361,AX-2.042),(AX+2.042,end-.337)):
            count=max(1,round(abs(x1-x0)/2.611))
            for x in np.linspace(x0,x1,count+1):
                if abs(x-AX)>2.13:
                    s.place('Court arcade | stepped pier',x,0,at)
            g.box((x0+x1)/2,4.567,at,x1-x0+.213,.466,.621,LIME)
            g.box((x0+x1)/2,4.266,at,x1-x0+.238,.142,.637,ECRU)


def build(s):
    assert s.key=='xueyuan'
    _remove(s)
    s.kit('Court arcade | stepped pier',_column)
    s.kit('Court arcade | moulded arch',_arch)
    s.kit('Court arcade | inset window',_window)
    for row in ROWS:
        s.static.begin('Court links | '+('north' if row[0]<-300 else 'south'))
        _envelope(s,row)
        _walk(s,row)
    s.notes.append(dict(section='Main Building and teaching links',evidence='evidence/court-link.json',
                        eastEnds=[r[-1] for r in ROWS],clearRoads=[[min(a,b),max(a,b)] for _,_,a,b,_ in ROWS]))
    return entries()


def catalog(byid,add,ref,pose):
    for k,a in REC['sources'].items():
        ref('ARCADE.'+k,a['title'],a['url'],a['note'],a['date'])
    for name,label,aliases,row in (
        ('XY-ARCADE34','三、四号楼连廊',['三四号楼连廊','三四教连廊','主北连廊','北连廊'],ROWS[0]),
        ('XY-ARCADE12','一、二号楼连廊',['一二号楼连廊','一二教连廊','主南连廊','南连廊'],ROWS[1])):
        z,main,near,far,end=row
        n=-1 if z<main else 1
        corner=union_all((box(332,z-2.535,end,z+2.535),
                    box(AX-2.57,min(z,main),AX+2.57,max(z,main))))
        t=[AX,3.881,z+n*1.81]
        eye=[AX+.356,2.326,z+n*15.868]
        a=add(name,label,list(corner.bounds),t,eye,53,
            ('主北与三、四号楼之间。' if n<0 else '主南与一、二号楼之间。'),
            '横廊连起教学楼，地面留有连续拱洞。上层的窗下能看到深色裙板。',
            ['ARCADE.school','ARCADE.vr','ARCADE.hist','ARCADE.map'],aliases=aliases,kind='bridge',
            limits='按实拍与屋顶影像估读跨度。拱券数、柱间距和过路段净空为近似，通行以现场为准。',
            areas=[[list(pt) for pt in list(corner.exterior.coords)[:-1]]],top=8.932)
        a['area']=round(corner.area,2)
        for bid in (('L103','L104','JK102') if n<0 else ('L101','L102','JK104')):
            byid[bid]['aliases']=list(dict.fromkeys(byid[bid].get('aliases',[])+[label]))


def entries():
    shots=[
    ('34','arc','北廊连续拱券',[337.774,2.373,-367.415],[337.33,1.675,-392.752],54,1.195,'school',
     '从廊下望向主北。拱脚下有几道向外挑出的石线，柱间留空。'),
    ('34','end','三、四号楼间的横廊',[337.541,4.238,-390.48],[338.23,2.195,-405.822],53,1.32,'vr',
     '方柱之间留出穿行的拱洞，上层分格窗下有深色裙板。'),
    ('34','cross','主北连廊跨路段',[337.7,5.222,-361.774],[320.823,2.048,-358.924],49,1.35,'hist',
     '廊身横跨道路，柱脚停在车道两侧。'),
    ('12','walk','南廊步道与柱脚',[337.801,2.027,-188.349],[338.633,1.536,-166.06],55,1.19,'school',
     '从教学楼之间向主南看，步道两边的石座和拱脚沿路延伸。'),
    ('12','south','一、二号楼间的横廊',[339.691,4.795,-167.649],[338.143,2.485,-150.79],51,1.39,'school',
     '横廊向东接一号楼西翼，下面留有步行通道。'),
    ('12','span','主南连廊侧面',[338.24,5.08,-195.465],[360.45,3.449,-193.53],46,1.39,'hist',
     '外墙的石线绕过转角，上层开窄窗。过路一段下方没有立柱。')]
    return [dict(id='XY-ARCADE'+pair,title=title,code='refine-obs-courtlink-'+k,target=t,eye=e,fov=fov,
                 aspect=ratio,description=text,url=REC['sources'][src]['url'],
                 sourceTitle=REC['sources'][src]['title']) for pair,k,title,t,e,fov,ratio,src,text in shots]
