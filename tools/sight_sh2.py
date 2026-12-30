"""The missing length of the lane between the air museum and the east reserve.

Only an outdoor backdrop. The bus in the distance in the photograph is
shown as a parked vehicle, not a route or a boarding point.
"""
from pathlib import Path
import json
import numpy as np
from math import sin,cos,pi
from shapely.geometry import Polygon,LineString,box
from sitekit import smooth
from sight_sh import photos

FILE='evidence/sight-sh2.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
STONE='#d6d5c9'
ROAD='road:#7c8383'
WALK='tile:#c2bdb0'
EDGE='#b7ac9e'
PAINT='#edebd9'


def _join(s):
    # Three original curbs run across the existing horizontal streets as
    # single spans. Clip at the new mouths only; retain all outer coordinates.
    g=s.static
    from shahe_lanes import SOUTH,MOUTH
    def clip_edge(t,u,sign):
        result=[]
        for a,b in zip(t,np.roll(t,-1,axis=0)):
            ia=(a[0]-u)*sign>=0
            ib=(b[0]-u)*sign>=0
            if ia:result.append(a)
            if ia!=ib:result.append(a+(b-a)*(u-a[0])/(b[0]-a[0]))
        return np.asarray(result)
    def side(t,u,sign):
        cut=clip_edge(t,u,sign)
        if len(cut)<3:return
        # Leave space on the same street for the SS201/SS202 approach.
        if sign<0 and u==416.714:
            pieces=(clip_edge(cut,SOUTH[0]-MOUTH,-1),clip_edge(cut,SOUTH[1]+MOUTH,1))
        else:pieces=(cut,)
        for row in pieces:
            if len(row)>2:g.raw(row,[[0,i,i+1]for i in range(1,len(row)-1)],STONE)
    def clip(mat,t,l,h,c):
        q=(l[:,0]<415)&(h[:,0]>430)&(l[:,2]>24)&(h[:,2]<128)&(h[:,1]<.29)
        for v in t[q]:
            high=v[:,2].max()
            u,w=(418.38,429.27)if high>110 else (414.96,426.953)if high>34 else(416.714,423.38)
            side(v.astype(float),u,-1);side(v.astype(float),w,1)
        return q
    tag='Shahe | missing east park lane curb joints'
    s.edit({23},clip,tag)
    assert sum(r['removed']for r in s.strip if r['tag']==tag)==24
    # The old stub east of the tee was suspended 25 cm above the lawn.
    # Reuse its axis for the faint track visible over the reserve. It ends
    # there; nothing on the planning parcel is treated as a finished building.
    s.edit({25},lambda m,t,l,h,c:(l[:,0]>425.72)&(h[:,0]<461.21)&(l[:,2]>97.7)&
           (h[:,2]<104.292)&(l[:,1]>.178)&(h[:,1]<.281),'Shahe | isolated eastern slab')
    link=LineString([(426.081,98.892),(442.781,100.941),(459.892,103.003)]).buffer(1.139,quad_segs=8)
    g.poly(link,.073,'#a49e75',.159)
    # North end lines up with the road between the dorms and the dining hall.
    # The centre shifts slightly east to avoid cutting the existing ring.
    west=[(416.925,26.329),(416.86,29.031),(415.003,36.211),(414.96,37.211),(416.638,37.433),
          (418.156,38.412),(418.804,39.779),(419.288,42.635),(419.791,50.27),
          (420.413,73.3),(420.63,96.812),(420.637,123.55),(420.249,124.782),
          (419.63,125.235),(418.382,125.929),(418.38,126.956)]
    east=[(422.875,26.386),(423.816,30.102),(426.742,36.418),(426.953,37.375),
          (426.012,38.317),(425.638,40.495),(425.776,46.597),(426.551,73.306),
          (426.817,96.829),(426.822,123.732),(427.176,124.856),(428.175,125.457),
          (429.271,125.93),(429.27,126.956)]
    surface=Polygon(west+east[::-1])
    assert surface.is_valid
    g.poly(surface,.15,ROAD,.229)
    # The paths along the foot of the displays return around the corners.
    path=surface.buffer(1.59,quad_segs=4).difference(surface).intersection(box(410.,37.511,432.,125.48))
    g.poly(path,.146,WALK,.223)
    for edge in (west[3:],east[3:]):
        for a,b in zip(edge,edge[1:]):
            g.stroke(*a,*b,.157,.098,STONE)
    for z in np.arange(48.7,120.4,6.659):
        x=422.787+.0163*(z-48.7)
        g.stroke(x,z,x+.037,z+2.76,.158,.092,'#ece8cd')
    for sign in (-1,1):
        for z in (47.428,64.504,81.58,98.656,115.732):
            x=423.03+sign*2.934+.00965*(z-47.428)
            g.stroke(x,z,x+.128,z+15.17 if z<110 else 123.38,.157,.073,PAINT)
    for j in range(6):
        x=419.988+.959*j
        g.flat(x,43.879,.483,2.504,.158,PAINT)
        g.flat(x+.969,120.053,.483,2.487,.158,PAINT)
    # Keep the paired trunk/canopy away from the new south mouth.
    for n in (1,2):
        p=s.inst[n][863]
        assert np.linalg.norm(p[[0,2]]-[421.262,122.285])<.005,p
        p[[0,2]]=(415.697,119.885)


def _connect(s):
    g=s.static
    # Carry the grass verge right up to the roadway rather than leaving a
    # vertical seam at the north edge of the old rectangular lawn.
    g.quad((359.81,.071,39.073),(359.81,.081,47.556),(418.696,.081,47.556),
           (418.696,.071,40.216),'lawn:#8ba153')
    g.tile([409.913,109.875,419.845,123.338],.071,'lawn:#879f55')
    # Bridge the old rounded end to the existing north footway. The
    # relative bearing is taken from the winter orthophoto.
    north=LineString(smooth([(395.539,48.398),(395.79,46.335),(397.738,44.657),
                             (400.781,43.418),(402.378,41.27),(402.814,39.686)],2)).buffer(.968,quad_segs=5)
    north=north.intersection(box(393.,40.612,407.,50.))
    band=north.buffer(-.121,quad_segs=3)
    g.poly(north.difference(band),.143,'#ad9279',.218)
    g.poly(band,.143,'tile:#c7c3ad',.218)
    # Lower the short contact strip into the inherited sidewalk.
    g.quad((401.936,.143,40.617),(403.629,.143,40.617),
           (403.716,.079,37.854),(402.049,.079,37.854),WALK)
    g.poly(box(412.201,95.821,420.373,97.74),.142,'tile:#c7c3ad',.215)
    g.poly(Polygon([(412.147,97.331),(412.183,96.632),(413.327,96.116),
                    (416.7,96.193),(419.51,97.71),(419.45,121.704),(419.61,124.034),
                    (418.579,125.043),(417.911,124.282),(416.777,121.907),
                    (416.533,99.548),(415.33,97.917)]),.136,'tile:#c2bbaa',.218)
    # Keep the greenery outside the paving and preserve sightlines from the ring.
    for j,(x,z,scale)in enumerate([
        (404.467,47.972,.983),(412.51,53.134,1.103),(410.78,88.974,1.143),
        (405.949,86.973,.89),(415.219,101.455,1.016),(430.92,87.08,1.101),
        (431.884,48.372,.981),(431.712,113.878,1.138),(386.967,44.915,1.044),
        (381.386,43.749,.913),(396.357,41.667,1.13),(415.919,43.691,.933)]):
        if min((x-a)**2+(z-b)**2 for a,_,b,_,_ in s.places['Way tree'])<11.58:continue
        h=.061 if z>=47.556 and x<421.25 else -.052
        s.place('Way tree'if j%4!=0 else 'Braced sapling',x,.071 if x<418.6 else h,z,j*1.147,scale)
    for j,(x,z)in enumerate([(415.98,56.18),(408.83,87.672),(411.13,92.346),(391.61,46.193),
                              (405.625,46.787),(384.757,45.1),(403.133,48.61),(411.29,51.46)]):
        h=.077 if z>=47.556 else .071
        for a in np.linspace(0,5.721,9):
            s.place('Privet',x+1.208*cos(a),h,z+.678*sin(a),j+.6*a,.998+.274*abs(cos(3*a+j)))
    for x,z,h in ((384.293,52.896,.082),(409.518,50.191,.082),(417.116,80.23,.082),
                  (414.836,103.16,.082),(376.434,60.919,.082)):
        s.place('Garden disc lights',x,h,z,0,1.118)
    # One inherited lamp had its centre on the outer rim.
    for i,(x,y,z,a,k)in enumerate(s.places['Garden disc lights']):
        if abs(x-407.314)<.003 and abs(z-85.497)<.003:
            s.places['Garden disc lights'][i]=(407.578,.082,86.826,a,k)


def _coach(g):
    # White and blue coach visible behind the displayed aircraft. Omit
    # destinations, plate, branding and passenger details.
    x,z=424.497,55.36
    def piece(dx,y,dz,w,h,d,material):
        g.box(x+dx,.15+y,z+dz,w,h,d,material)
    white='#e5e6e1';dark='#354b57';blue='#217ab4';pale='#6bb1c8';rim='#c6c9c5'
    piece(0,1.507,0,2.403,2.202,10.152,white)
    piece(0,2.56,0,2.453,.377,10.054,white)
    piece(0,2.796,0,2.208,.204,9.915,white)
    piece(0,2.927,.981,1.623,.229,3.612,'#d5d9d3')
    for s in (-1,1):
        # Rounded upper corners along the white roof shoulder.
        g.pipe((x+.972*s,2.708,z-5.015),(x+.972*s,2.708,z+5.015),.267,white,12)
        piece(1.218*s,1.996,-.108,.052,1.029,9.546,dark)
        for j in range(8):
            p=-4.289+1.193*j
            piece(1.255*s,2.011,p,.027,.918,1.111,'pane:#446478')
            piece(1.278*s,2.012,p+.557,.023,.973,.042,'#425359')
        def pt(dz,h):return (x+1.217*s,h+.15,z+dz)
        a=[(-5.01,.552),(-3.618,.551),(-2.907,.685),(-1.879,1.051),(2.7,1.014),(4.967,.612)]
        for (j,y),(k,Y)in zip(a,a[1:]):
            for start,stop,col in ((0,.246,blue),(.274,.362,pale)):
                g.quad(pt(j,y+start),pt(k,Y+start),pt(k,Y+stop),pt(j,y+stop),col)
        for dz in (-3.241,3.03):
            def cyl(start,end,r,c):
                g.pipe((x+start*s,.611,z+dz),(x+end*s,.611,z+dz),r,c,24)
            cyl(1.016,1.304,.461,'#35393a')
            cyl(1.303,1.322,.267,rim);cyl(1.321,1.345,.131,'#606964')
        piece(1.265*s,1.476,-3.99,.077,2.13,1.13,'#334d56')
        for u in (-4.268,-3.722):
            piece(1.321*s,1.815,u,.044,1.365,.485,'pane:#425d6a')
        for p in (-1,1):
            piece(.944*s,.72,5.117*p,.307,.182,.031,'#d89b66'if p<0 else'#b64c3e')
    for end in (-1,1):
        piece(0,1.783 if end<0 else 2.026,end*5.096,2.235,1.419 if end<0 else .834,.055,'pane:#384d58')
        piece(0,.452,5.052*end,2.332,.226,.141,blue)
        piece(0,.527,5.128*end,.516,.072,.014,'#c2bb82')


def catalog(byid,add,ref,pose):
    b=byid['SH-AIR01']
    b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),'展区东侧道路','运八东侧小路','沙河馆东侧园路']))
    b['limits']+=' 东侧支路按校图和俯视照片衔接。停靠客车只示意历史图像的场景，不代表站点或班次。'


def build(s):
    if s.key!='shahe':return []
    g=s.static;g.begin('Shahe | return path and park road')
    _join(s);_connect(s);_coach(g)
    s.notes.append(dict(section='Shahe | park lane to TD corridor',evidence=FILE,
        note='接齐地图上航空馆东面的南北支路和环道外的小路。保留东侧规划区，不新增建筑。'))
    return photos(2,SRC,[
        (1,'展机草坪东侧的南北路','lane',[422.98,1.247,74.336],[469.417,53.16,102.895],52,'aerial',
         '运八的环路靠近展区东端。其东侧的小路向南通到体能锻炼走廊一侧，向北接东西向的道路。'),
        (1,'从东侧路口回望校园','corner',[420.738,1.206,34.223],[428.633,7.546,47.083],50,'aerial',
         '原来从食堂一侧过来的道路越过路口，沿展机草坪继续向南。斑马线和铺地按航拍比例近似。'),
        (1,'从运八环路走向公寓','north',[398.351,.958,43.928],[395.513,1.891,53.652],54,'over',
         '环路北边的砖路接上公寓一侧人行道。靠近路口的绿地上有树和白色庭院灯，树数为估计。'),
        (1,'东侧园路与绿地','walk',[416.812,.978,96.832],[408.939,1.786,91.211],51,'aerial',
         '环路东南的园路穿过树丛接到南北支路，边上另有一条较窄的铺地通向运动区。'),
        (1,'从展机尾侧看白蓝客车','bus',[424.414,1.863,55.311],[411.394,1.944,64.035],46,'coach',
         '旧照中，白蓝客车停在展机后的路上。车身颜色按照片近似，车辆位置只表示拍摄时的环境。'),
        (1,'园路南端与锻炼走廊','south',[419.189,1.87,119.88],[431.456,16.918,138.065],49,'map',
         '靠近运动区的一端，道路沿着体能锻炼走廊东边转弯。这里保留走廊、树带和网球场原有相对位置。')])
