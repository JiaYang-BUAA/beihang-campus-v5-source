"""East court at Shahe Dormitories 3 and 4.

Preserve the two sets of stair treads and the different canopy profiles.
Rebuild the tall template doors as lower entrances with independent upper
glazing. Set the handrails on the side landings and keep the flights clear.
"""
from pathlib import Path
from math import pi
import json
import numpy as np
from shapely.geometry import Polygon,box
from refine_sh import _Face

FILE='evidence/walk-sh3.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
BEDS=((306.,313.9,322.5),(333.5,342.1,350.))
LIGHTS=((308.4,319.6),(336.4,347.6))
Z=(-141.,-139.)


def _retire(s):
    total=[0]*6
    def cut(mat,t,lo,hi,mid):
        x,y,z=lo.T;X,Y,H=hi.T
        a=(x>236.99)&(X<403.01)&(z>-178.)&(H<-111.1)&(Y<7.241)
        if not a.any():return
        x,y,z=x[a],y[a],z[a];X,Y,H=X[a],Y[a],H[a]
        lights=np.zeros(len(x),dtype=bool)
        for j,loc in enumerate(LIGHTS):
            for p in loc:
                for sign in (-1,1):
                    c=Z[j]+sign*5.23
                    lights|=(x>p-.28)&(X<p+.28)&(z>c-.50)&(H<c+.50)&(y>.12)&(Y<5.711)
        three=(x>296.326)&(X<296.682)&(z>-148.38)&(H<-133.62)&(y>2.35)&(Y<7.062)
        four=(x>359.318)&(X<359.674)&(z>-145.98)&(H<-132.02)&(y>2.35)&(Y<7.062)
        pier=(x>299.281)&(X<300.211)&(z>-137.184)&(H<-136.4)&(y>.09)&(Y<7.238)
        cheeks=(x>296.274)&(X<298.572)&(y>2.55)&(Y<3.629)
        xx=t[a,:,0]
        cheeks&=((abs(xx-296.291)<.002)|(abs(xx-298.561)<.002)).all(1)
        cheeks&=((z>-135.74)&(H<-135.62))|((z>-146.38)&(H<-146.26))
        h=t[a,:,1]
        strip=(z>-116.89)&(H<-113.11)&((abs(h-.247)<.0001)|(abs(h-.333)<.0001)).all(1)
        sets=(three,four,pier,cheeks,lights,strip)
        for i,mask in enumerate(sets):total[i]+=int(mask.sum())
        a[a]=np.logical_or.reduce(sets)
        return a
    s.edit({53,54},cut,'walk-sh-stair-clearance-door-lights-and-obsolete-strip')
    assert total==[298,298,24,24,544,12],total
    return total


def _portico(g,n):
    three=n==3
    f=_Face(g,296.,-141.,'east')if three else _Face(g,360.,-139.,'west')
    g.begin('Shahe | east dormitory '+str(n)+' stair portico')
    width=14.55 if three else 13.73
    floor=2.579 if three else 2.511
    # The old No.3 south post crossed the top four treads. Its replacement
    # lands outside the whole string and just inside the asymmetric fascia.
    if three:
        f.block(-5.909,3.668,3.749,.665,7.113,.844,'#c39666')
        f.block(-5.909,.721,3.749,.758,1.247,.912,'#88877d')
    # Continuous seating under the sloped (No.3) or flat (No.4) soffit.
    for u in ((-5.909,7.289)if three else (-6.785,6.785)):
        y=7.886+.07375*u+.053 if three else 7.94
        f.block(u,(7.183+y)/2,3.749,.661,y-7.183,.83,'#c39666')
        f.block(u,y-.114,3.749,.752,.148,.939,'#b6885c')
        f.block(u,.255,3.749,.932,.138,.964,'#aca597')
        for h in (1.529,3.672,6.039):
            f.pane(u,h,4.186,.651,.028,'#98714e')
    # Real landings behind the existing wing rails, including the outer
    # ends that previously hung above the grass.
    f.block(0,floor-.077,1.261,width+.03,.154,2.396,'#c8c4b7')
    f.block(0,floor-.157,2.412,width+.032,.109,.101,'#969890')
    for sign in (-1,1):
        u=sign*(width/2+5.25)*.5
        w=width/2-5.25
        f.block(u,(floor-.145)*.5,1.21,w,floor-.114,2.393,'#8e8f88')
        f.pane(u,1.388,2.424,w-.117,1.704,'pane:#31414a')
        f.block(u,1.388,2.453,.054,1.745,.075,'#747e80')
        f.block(u,2.027,2.459,w-.088,.048,.067,'#848e8b')
        if three:
            f.block(u,floor+1.019,2.362,w,.057,.082,'#b2b8b5')
            for v in np.linspace(5.354,width/2-.09,8):
                f.block(sign*v,floor+.539,2.354,.038,1.062,.041,'#b3b7b0')
            for y in (floor+.513,floor+1.023):
                f.block(sign*5.314,y,1.481,.065,.059,2.156,'#aab0ad')
            for d in (.478,1.397,2.314):
                f.block(sign*5.314,floor+.524,d,.05,1.058,.056,'#9ea6a6')
        else:
            f.block(sign*6.085,2.541,2.389,1.912,.099,.17,'#b1ada1')
        # Light grey stone at the exposed floor edge behind the rail.
        f.block(sign*(width/2-.026),floor+.514,1.421,.046,1.108,1.92,'#989d95')

    # Slate centre beam, lower door group and a separate row of tall lights.
    f.block(0,(floor+6.674)*.5,.268,width,6.674-floor,.139,'#263138')
    f.block(0,4.923,.421,width+.078,.507,.423,'#797e7b')
    f.block(0,4.653,.471,width+.094,.061,.443,'#b6b9b2')
    f.block(0,5.176,.481,width+.115,.05,.461,'#a8afab')
    for i in range(14):
        a=-width/2+i*width/14
        u=a+width/28
        f.pane(u,5.902,.362,width/14-.031,1.363,'pane:#3b5464' if i%3 else 'pane:#334a5b')
        f.pane(u,6.322,.397,width/14-.037,.049,'#919b9a')
        if i%2==0:
            f.pane(u,5.792,.408,.045,1.121,'#929a9a')
    for u in np.linspace(-width/2,width/2,15):
        f.block(u,5.907,.461,.059,1.491,.156,'#858f8e')
    bounds=np.linspace(-width/2,width/2,15)
    for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
        u=(a+b)/2
        w=b-a
        door=4<=i<10
        f.pane(u,(floor+4.581)*.5,.357,w-.031,4.581-floor,'pane:#293e49' if door else 'pane:#3b5462')
        if door:
            f.block(u,floor+.086,.408,w-.062,.131,.091,'#828780')
            f.pane(u,floor+.998,.477,w-.067,.074,'#345677')
            handle=u+(.349 if i%2==0 else -.349)
            f.block(handle,floor+1.024,.555,.044,.676,.043,'#b7bdb8')
            for h in (.766,1.286):
                f.block(handle,floor+h,.489,.041,.042,.127,'#a0aaa8')
        else:
            f.pane(u,4.194,.404,w-.038,.068,'#98a09c')
    for i,u in enumerate(np.linspace(-width/2,width/2,15)):
        f.block(u,(floor+4.612)*.5,.421,.085 if i in (4,10)else .056,4.63-floor,.112,'#a0a8a4')
    for u in (-width/2+.081,width/2-.081):
        f.block(u,(floor+6.609)*.5,.493,.175,6.63-floor,.521,'#999d99')
    f.block(0,floor+.015,.542,width*.444,.031,.431,'#a6a296')
    f.block(0,4.587,.49,width-.176,.078,.201,'#afafaa')
    # The two steep flights retain their original tread geometry.
    for u in (-4.956,-2.476,0.,2.476,4.956):
        f.block(u,6.584,1.582,.226,.048,.191,'#e1d8bb')


def _seats(g,x,z):
    # A pair of solid pale feet under a short seat of brown slats.
    for a in (-.92,.92):
        g.box(x+a,.356,z,.224,.417,.626,'#b5b1a5')
        g.box(x+a,.567,z,.235,.114,.661,'#d0ccbf')
    for j in range(5):
        g.box(x,.638,z-.246+.123*j,2.228,.063,.1,'#826249' if j%2 else '#8f6d52')


def _court(s):
    g=s.static
    from shahe_lanes import COURT,LEFT,RIGHT,trim_beds
    trim_beds(s)
    g.begin('Shahe | dormitory passage, seats and clipped beds')
    # No new surface over the treads. The far edges of both landings
    # are supported by the same paved aprons as their approaches.
    for x,X,z in ((296.015,324.926,-141.),(330.17,359.985,-139.)):
        g.poly(box(x,z-8.47,X,z+8.47).difference(COURT),.202,'tile:#b8b3a9',.31)
        for sign in (-1,1):
            edge=z+sign*7.967
            g.poly(box(x,edge-.1835,X,edge+.1835).difference(COURT),.216,'tile:#d1cec3')
    outline=Polygon([(303.49,-145.583),(324.9,-145.583),(330.2,-143.583),(349.881,-143.583),
                     (349.881,-134.417),(330.2,-134.417),(324.9,-136.417),(303.49,-136.417)])
    g.poly(outline.difference(COURT),.241,'tile:#97968e',.029)
    stations=((303.494,-141.),(324.9,-141.),(330.2,-139.),(349.871,-139.))
    for (x,z),(X,h) in zip(stations,stations[1:]):
        for a in (-1,0,1):
            w=1.91 if not a else .079
            u=3.577*a
            strip=Polygon([(x,z+u-w*.5),(X,h+u-w*.5),(X,h+u+w*.5),(x,z+u+w*.5)])
            g.poly(strip.difference(COURT),.253,'tile:#c7c2b5' if not a else '#b5b1a9')
        for xx in np.arange(x+.732,X-.019,1.172):
            if LEFT-.01<xx<RIGHT+.01:continue
            zz=z+(xx-x)/(X-x)*(h-z)
            g.flat(xx,zz,.018,9.092,.259,'#868783')
    for j,(z,row)in enumerate(zip(Z,BEDS)):
        for sign in (-1,1):
            for x in row:
                edge=z+sign*5.79
                inside=x in (333.5,342.1)
                width=2.49 if inside else 4.342
                g.box(x,.149,edge,width-.046,.234,1.839,'#898c7c')
                g.box(x,.267,edge,width,.058,1.871,'#b9b4a3')
                if inside:g.box(x,.587,edge,width-.102,.618,1.72,'#767450')
                # Surface supporting the feet of the existing low rack.
                g.box(x,.253,z+sign*4.707,2.259,.123,.344,'#96998f')
                for k,offset in enumerate(np.linspace(-.732,.732,4) if inside else np.arange(6)*.712-1.763):
                    s.place('Privet',x+offset,.703,edge+.153*np.sin(k*1.682),angle=k,scale=.838)
            # LIGHTS retains the original selection coordinates for _retire.
            for x in (LIGHTS[0] if j==0 else (331.14,347.6)):
                s.place('Garden disc lights',x,.216,z+sign*5.23,scale=1.032)
            for x in ((310.434,318.167)if j==0 else (332.425,345.985)):
                _seats(g,x,z+sign*7.43)
    # Parked groups do not block the centre marking or the main stair.
    for i,(x,z) in enumerate(((313.9,-141.),(322.5,-141.),(342.1,-139.),(333.5,-139.))):
        for sign in (-1,1):
            for offset in (-.48,.48):
                s.place('Cycle gold' if i==1 and offset<0 else 'Cycle blue',
                        x+offset,.243,z+sign*3.664,
                        angle=sign*pi/2+.144*np.cos(x+offset),scale=.949)
    # Fill the strips below the landings, outside the lowest treads.
    g.tile([303.478,-145.557,303.507,-136.443],.226,'#a8a59b')


def catalog(byid,add,ref,pose):
    for n in (3,4):
        b=byid['SS20'+str(n)]
        b['facade']+=' 门前有宽阶和两侧带栏杆的平台。檐下是一排较高的固定窗，和下方的入口以灰色横梁分开。'
        b['limits']+=' 门廊柱、玻璃门分扇与台阶高差为近似。前场铺地、路灯、座椅及停车只表示照片所示环境。'


def build(s):
    if s.key!='shahe':return []
    retired=_retire(s)
    for n in (3,4):_portico(s.static,n)
    _court(s)
    s.notes.append(dict(section='Shahe | separated porch lights and court walkway',evidence=FILE,retired=retired,
        note='保留两处雨棚轮廓、楼名和踏面。移开落入3公寓台阶的一根门柱，接实四根柱顶和两侧平台。'))
    views=[
      ('SS203','three','3公寓门廊与通长横窗',[296.74,4.892,-141.149],[311.448,1.928,-141.577],46,'three',
       '斜檐下面的灰色横梁分开上层窗和底下的玻璃门。靠南侧的立柱在梯段以外。'),
      ('SS203','pier','3公寓南侧门柱',[299.58,3.252,-135.107],[306.342,1.691,-139.56],50,'three',
       '靠近入口南端，立柱在楼梯扶手外侧。上方保留原来倾斜的门楣，柱距按实景近似。'),
      ('SS203','court','看向3公寓门前的林荫道',[296.681,4.294,-141.382],[339.373,1.972,-139.89],32,'three',
       '铺地中间是较浅的条带，路边有绿篱、矮灯和停放的自行车。两栋公寓门前的路中段略有转折。'),
      ('SS204','four','4公寓的门前平台和高窗',[359.476,4.127,-139.462],[345.485,1.813,-140.144],46,'four',
       '下方短阶经过平台接向主梯。顶端两侧设窄栏，平台后是玻璃门与独立的高窗。'),
      ('SS204','glass','4公寓檐下的玻璃门',[359.33,4.027,-138.919],[351.521,3.186,-137.836],40,'four',
       '窄立框之间是深色玻璃门和固定窗。横梁上方另设高窗，分扇与拉手按图像遮挡关系近似。'),
      ('SS204','path','从对面望向4公寓',[359.497,4.681,-139.219],[311.912,2.085,-140.437],31,'four',
       '门前两侧低绿篱和停放车辆夹着一段浅色铺地。座椅与灯柱置于两侧，台阶前留出一片开阔地。'),
      ('SS204','bench','4公寓绿篱旁的条凳',[343.484,1.296,-131.454],[337.179,1.533,-128.56],47,'four',
       '石色凳脚支起褐色坐面。靠路一侧是低绿篱和带圆形灯头的庭院灯，具体排布按照片近似。')]
    return [dict(id=bid,title=title,code='refine-obs-walksh3-'+code,target=t,eye=e,fov=f,
       aspect=1.416,url=SRC[key]['url'],sourceTitle=SRC[key]['title'],description=desc)
       for bid,code,title,t,e,f,key,desc in views]
