"""Shahe athletics oval, paved apron, track-side planting and north approach.

The previous straight, radii and pitch markings stay in the original track
coordinates. All additions concern the public exterior only.
"""
import json
from pathlib import Path
from math import pi,cos,sin,radians
from shapely.geometry import Polygon,LineString,box
import numpy as np
from sitekit import Geometry

FILE='evidence/ground-sh2.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
ORIGIN=np.array([412.65,282.4])
ANGLE=radians(12.77)
R=np.array([[cos(ANGLE),sin(ANGLE)],[-sin(ANGLE),cos(ANGLE)]])
FENCE='#476d60'
PALE='#d5d5c9'
TRACK='#b25840'
WEST=-57.13
DECK=.142
# Move both the trunk and its crown, never a stand-alone canopy. Coordinates
# are estimates relative to the retained pitch. The cadastral road stays put.
TREES={
    214:(36.37,-79.87),215:(42.72,-71.86),216:(48.85,-60.92),217:(51.23,-48.078),
    218:(51.63,-34.48),219:(51.49,-27.44),220:(51.583,-18.292),221:(51.81,-9.063),
    930:(55.375,16.489),931:(51.351,8.87),983:(52.146,39.838),984:(54.749,32.257),
    985:(51.315,25.681),986:(51.756,19.087),1367:(54.785,-3.775),
    1361:(-22.21,-92.478),1362:(-17.881,-92.033),1363:(-26.305,-90.001),
    1364:(-32.505,-84.762),1365:(-41.983,-81.277),1366:(-80.817,34.534),
    927:(-79.37,41.468),928:(-80.022,-16.033),929:(-79.683,-8.729),
    978:(-79.103,56.64),979:(-79.571,49.201),980:(-80.803,.464),981:(-79.353,7.885),
    982:(-79.756,15.87),1344:(-84.134,-24.954),1345:(-88.733,-20.128),
    1346:(-79.537,-23.156),1347:(-80.346,23.915),1348:(-84.387,13.371)
}


def point(x,y,z):
    u,v=ORIGIN+np.array([x,z])@R
    return [round(float(u),4),round(float(y),4),round(float(v),4)]


def _plant(s):
    for idx,(x,z)in TREES.items():
        p=s.inst[1][idx,[0,2]]
        assert p[0]>310 and 167<p[1]<354,(idx,p)
        assert np.allclose(s.inst[2][idx,[0,2]],p,atol=.001)
        for node in (1,2):
            s.inst[node][idx,[0,2]]=ORIGIN+[x,z]@R
    for i,p in ((1314,(311.85,240.64)),(1315,(316.483,248.46))):
        assert 315<s.inst[1][i,0]<319 and 220<s.inst[1][i,2]<235
        for n in (1,2):s.inst[n][i,[0,2]]=p
    # Close the thin southern and western sides of the photographed belt.
    # The loose spacing is deliberate. The panorama cannot identify species.
    coords=[(-87.864,z)for z in (-28.5,-20.6,-10.8,-2.6,5.85,16.61,24.48,33.6,43.35,58.4)]
    coords+=[(-79.631,62.93),(-80.884,69.05)]
    for a in np.linspace(.122,2.208,14):
        coords.append((54.225*cos(a),42.195+53.23*sin(a)))
    for v in np.arange(-36.5,46.,5.16):
        x=52.41+1.98*sin(.291*v)
        if (ORIGIN+[x,v]@R)[0]<472.469:coords.append((x,v))
    for a in np.linspace(.08,1.921,14):
        coords.append((52.94*cos(a),-42.195-52.94*sin(a)))
    for i,(x,z) in enumerate(coords):
        X,_,Z=point(x,.0,z)
        if min(np.linalg.norm(s.inst[1][:,[0,2]]-[X,Z],axis=1))<3.15:continue
        if any((X-u)**2+(Z-v)**2<11.5 for u,y,v,a,r in s.places['Way tree']):continue
        if any((X-u)**2+(Z-v)**2<9.0 for u,y,v,a,r in s.places['Stadium floodlights']):continue
        s.place('Way tree',X,.026,Z,i*.94,.833+.281*abs(sin(i*1.666)))
    for i,z in enumerate((-24.983,-11.007,-3.886,11.646,19.946,27.929,38.018)):
        s.place('Braced sapling',*point(-77.542,.039,z),angle=i*.747,scale=.986)
    for z in (-23.751,-7.712,8.922,25.617,41.787):
        s.place('Garden disc lights',*point(-75.886,.179,z),scale=1.074)


def _to_global(g,local):
    for col,blocks in local.parts.items():
        if not blocks:continue
        t=np.concatenate(blocks).astype(float)
        t[:,:,[0,2]]=ORIGIN+t[:,:,[0,2]]@R
        g.parts[col].append(t.astype('f'))
        g.stats[g.section]+=len(t)
    for quad,width,height in local.net:
        g.net.append(([point(*p)for p in quad],width,height))


def _apron(g):
    # Paving under and behind the seats. The rear path heads toward the
    # training court and stops before the existing strip at its southern end.
    rear=Polygon([(-76.246,-37.6),(-60.692,-40.682),(WEST,-40.395),(WEST,55.627),
                  (-69.375,56.816),(-76.246,36.31)])
    g.poly(rear,.154,'tile:#a9a59a',.249)
    for x in (-75.964,-72.053,-68.198):
        g.flat(x,-.828,.117,69.324,.164,'#c0b9ac')
    for z in np.arange(-37.012,35.17,1.515):
        g.flat(-71.653,z,9.133,.018,.169,'#8c8a81')
    for z in (-34.17,33.496):
        g.flat(-66.541,z,18.897,.395,.167,'#ded4bd')
    for z in (-21.546,-4.287,14.323,29.607):
        g.disk(-71.43,z,.352,.178,'#72736b',22)
        g.arc(-71.43,z,.313,.185,.023,'#555f5c',n=22)
    # The red shoulder lies outside the 400 m track. Continuous stone edge,
    # wire fence and a pair of inlaid west-side rectangles follow the photos.
    for side in (-1,1):
        g.flat(side*47.473,0,2.474,84.39,.116,'#a9533c')
        a=0 if side>0 else pi
        g.arc(0,42.195*side,47.472,.116,2.478,'#ac5844',a,a+pi,90)
    g.poly(box(WEST,-42.193,-48.612,42.193),.133,TRACK,.211)
    # Satellite limits outside the turns are approximate. Draw the edge as
    # a sequence of straight spans, as on the visible chain-link segments.
    for sign in (-1,1):
        end=[(WEST,42.19*sign),(WEST,69.318*sign),(-54.976,75.353*sign),
             (-39.562,75.353*sign),(-31.734,79.217*sign)]
        arc=[(-48.682*cos(a),sign*(42.195+48.682*sin(a)))for a in np.linspace(.867,.0,28)]
        g.poly(Polygon(end+arc),.126,TRACK,.199)
    for z in (-17.811,22.54):
        g.box(-51.948,.159,z,3.343,.076,8.94,'#8e513e')
        g.flat(-51.948,z,3.149,8.747,.214,'#528256')
        g.flat(-51.948,z-4.252,3.171,.128,.221,'#405a44')
    # North-end apron beyond the two field entrances.
    for z in (-32.586,32.373):
        g.flat(-57.546,z,3.195,3.356,.176,'tile:#aba08c')
        g.flat(-56.981,z,.133,3.256,.182,'#c9c3b0')


def _fences(g):
    def rails(a,b,posts=True):
        d=np.subtract(b,a)
        dist=np.linalg.norm(d)
        a=np.array(a)
        n=max(1,round(dist/3.48))
        for i in range(n):
            x,z=a+d*i/n
            g.post(x,z,.036,3.556,.054,FENCE,6)
            g.box(x,.261,z,.184,.271,.178,'#888e83')
        if posts:
            g.post(b[0],b[1],.046,3.577,.065,FENCE,6)
        g.mesh(a[0],a[1],b[0],b[1],.225,3.467)
        for y in (.224,3.481):
            g.beam((a[0],y,a[1]),(b[0],y,b[1]),.071,.07,FENCE)
    # No fence through the four aisles. Both photographed doorways are
    # represented by openings in the surrounding mesh, not blocking panels.
    line=[(WEST,-34.279),(WEST,-69.318),(-54.976,-75.353),(-39.562,-75.353)]
    line.extend([(-48.682*cos(a),-42.195-48.682*sin(a))for a in np.linspace(.867,pi,31)])
    line.extend([(48.682*cos(a),42.195+48.682*sin(a))for a in np.linspace(0.,pi-.867,31)])
    line.extend([(-39.562,75.353),(-54.976,75.353),(WEST,69.318),(WEST,34.066)])
    for i,(a,b)in enumerate(zip(line,line[1:])):
        rails(a,b,i==len(line)-2)
    for z,corner in ((-32.586,-28.441),(32.373,30.035)):
        side=-1 if z<0 else 1
        end=z-side*1.696
        rails((WEST,end),(WEST,corner))
        g.beam((WEST,3.525,z-1.695),(WEST,3.525,z+1.695),.104,.105,FENCE)
        for k in (-1,1):
            g.box(WEST,1.846,z+k*1.694,.172,3.418,.178,'#597767')
    # Keep notices schematic. Small pictograms, names and rules are omitted.
    for z,w in ((-36.118,2.398),(-38.334,1.499),(-30.039,.698)):
        g.box(-57.211,1.562,z,.087,1.18,w,'#82867e')
        g.box(-57.275,1.566,z,.059,1.065,w-.079,'#dfd9c5')
        g.box(-57.317,1.875,z,.025,.09,w*.756,'#9c6851')
        for u in range(4):
            g.box(-57.318,1.36+u*.097,z,.022,.027,w*.766,'#a89f8c')


def _infield(s,g):
    # Two generic horizontal sandboxes are absent in the current overhead
    # view. Remove only the tops and stripes belonging to those two boxes.
    obj=s.models['Athletics']
    removed=0
    for mat in ('#b59172','#dfc99f','#fbf8ec'):
        keep=[]
        for t in obj.parts[mat]:
            if mat!='#fbf8ec'or (len(t)==2 and np.ptp(t[:,:,0])>24.
                     and np.ptp(t[:,:,2])<.09 and abs(t[0,0,2])>61.):
                removed+=len(t)
            else:keep.append(t)
        if keep:obj.parts[mat]=keep
        else:del obj.parts[mat]
    assert removed==16,removed
    obj.stats[obj.section]-=removed
    # Green sector on the south turn, estimated from the pitch corners.
    sector=Polygon([(-25.39,58.34),(-3.851,58.34),(-4.509,62.408),(-6.716,69.483)])
    g.poly(sector,.145,'lawn:#4e804d')
    for (x,z),(u,v)in zip(sector.exterior.coords,list(sector.exterior.coords)[1:]):
        g.stroke(x,z,u,v,.158,.081,'#ece9d7')
    g.arc(-8.023,63.323,3.247,.164,.083,'#dbdcd3',pi*.54,pi*1.48,20)
    g.disk(24.068,63.601,1.137,.155,'#cdab90')
    g.arc(24.068,63.601,1.137,.164,.094,'#e8e3d6',n=24)
    # Rectangular low blue pad behind the north goal in the panorama.
    g.box(-7.044,.499,-58.729,6.56,.752,3.785,'#347ec4')
    for j in range(3):
        g.box(-9.232+2.182*j,.924,-58.732,2.154,.119,3.766,'#519ed5')
    # Four small portable goals on the sides. No net crosses the open face.
    for sign in (-1,1):
        for z in (-23.946,22.586):
            x=sign*33.742;back=sign*34.938
            for k in (-1,1):
                v=z+k*1.575
                g.post(x,v,.159,2.06,.039,PALE,7)
                g.pipe((x,2.053,v),(back,.209,v),.037,PALE,6)
                g.pipe((x,.213,v),(back,.213,v),.031,PALE,6)
            g.pipe((x,2.054,z-1.575),(x,2.054,z+1.575),.047,PALE,7)
            g.pipe((back,.207,z-1.575),(back,.207,z+1.575),.033,PALE,6)
            for k in range(1,15):
                v=z-1.576+.21*k
                g.beam((x,2.042,v),(back,.208,v),.012,.012,'#e3e2d4')
            for h in np.arange(.359,2.04,.218):
                u=x+(back-x)*(2.05-h)/1.841
                g.box(u,h,z,.012,.011,3.146,'#dadacd')
    return removed


def _equipment(s):
    # The photo shows several low blue/yellow forms in front of the tall
    # frames. Keep the original exercise-court footprint and main circulation.
    g=s.static
    counts={}
    for mat in ('#899b81','#9aa597','#347e94','#dde3dc','#ccd9da'):
        keep=[]
        count=0
        for t in g.parts[mat]:
            x,y,z=t[0,0]
            if 306.98<x<365.01 and 189.98<z<227.02 and -.075<y<2.619:
                count+=len(t)
            else:keep.append(t)
        if keep:g.parts[mat]=keep
        else:del g.parts[mat]
        counts[mat]=count
    assert list(counts.values())==[10,32,896,448,2352],counts
    g.stats['training-area']-=sum(counts.values())
    g.begin('Shahe | north exercise court and gate forecourt')
    base=Polygon(s.srcMeta['training']['shell'])
    g.poly(base,.158,'road:#6c7379',.226)
    g.flat(327.119,208.51,.18,36.901,.169,'#d9d2bd')
    steel='#234d84'
    trim='#d6ac3f'
    def rail(x,z,w,L,high):
        for a in (-1,1):
            g.post(x+a*w/2,z,.153,high,.064,steel,7)
            g.post(x+a*w/2,z,.157,.349,.111,'#59666a',6)
            g.pipe((x+a*w/2,.756,z),(x+a*w/2,.756,z+L),.039,trim,6)
        g.pipe((x-w/2,high,z),(x+w/2,high,z),.043,trim,6)
    for x in (334.83,342.38,349.623):
        for z in (194.588,201.578):
            rail(x,z,1.704,.662,2.392)
    for x in (334.32,341.56,348.51):
        for z in (208.077,214.07):
            rail(x,z,2.526,.519,1.061)
            rail(x,z+.984,2.526,-.427,1.077)
            for dx in (-.844,.844):
                for t in (.06,1.08):
                    g.box(x+dx,.198,z+t,.278,.119,.203,steel)
                g.box(x+dx,.273,z+.57,.391,.112,1.586,steel)
                g.box(x+dx,.34,z+.57,.318,.065,1.485,trim)
    for j in range(7):
        x=330.521+3.315*j;z=222.249
        rail(x,z,.886,.621,1.265)
        g.box(x,.553,z+.339,.696,.085,.583,trim)
        for a in (-.317,.317):
            g.beam((x+a,.477,z+.371),(x+a,1.221,z-.024),.053,.05,steel)
            g.beam((x+a,.561,z+.453),(x+a,.877,z+.403),.051,.05,steel)
            g.pipe((x+a,.845,z+.373),(x+a,.845,z+.736),.034,trim,6)
        for h in (.775,.939,1.103):
            g.box(x,h,z+.371-.532*(h-.477),.679,.078,.049,trim if h==.939 else steel)
        for k in (-1,1):g.post(x+.337*k,z+.462,.143,.547,.037,steel,6)
    # Short hedge separates the net-sport courts from the exercise pad.
    for x,X in ((307.3,342.58),(346.275,363.672)):
        g.box((x+X)*.5,.395,189.842,X-x,.67,.814,'#516c34')
        for j,u in enumerate(np.arange(x+.362,X-.223,.716)):
            s.place('Privet',u,.531,189.857,.528*j,.893)
    return sum(counts.values())


def _plaza(s):
    g=s.static
    g.begin('Shahe | west garden and paired strips at stadium gate')
    # Connect the grey exercise pad to the pale landing behind the stand.
    walk=Polygon([(307.02,226.99),(354.802,226.99),(364.052,230.066),
            (360.935,242.624),(351.726,242.099),(346.187,238.846),
            (330.383,237.792),(326.964,235.081),(307.052,235.081)])
    g.poly(walk,.148,'tile:#b9b2a4',.229)
    g.flat(338.75,231.507,22.331,.339,.162,'#ddd7c6')
    for j in range(11):
        g.flat(311.106+3.7*j,230.946,.023,7.706,.165,'#928d84')
    g.box(334.017,.177,234.907,12.418,.221,3.129,'#908d7d')
    g.flat(334.017,234.907,12.216,2.935,.308,'lawn:#7d8e51')
    for z in (233.759,236.04):
        g.box(334.017,.47,z,12.118,.518,.571,'#59743c')
        for j in range(16):
            s.place('Privet',328.391+.743*j,.583,z,.846*j,.847)
    for x in (327.548,340.496):
        s.place('Garden disc lights',x,.165,232.394)
    # Small information board at the end of the planted island.
    for x in (338.235,339.726):
        g.box(x,.816,232.945,.068,1.411,.068,'#9eaaa9')
    g.box(338.978,1.188,232.936,1.63,.814,.087,'#acb9b7')
    g.box(338.977,1.184,232.993,1.468,.693,.031,'#c9d6bc')
    for k in range(3):
        g.box(338.98,1.355-.112*k,233.023,1.254,.038,.012,'#709498')
    s.place('Twin bins',*point(-57.867,.157,-35.811),angle=ANGLE+pi/2)
    for j,z in enumerate((-39.543,-38.652,-37.771,-34.895)):
        s.place('Cycle blue'if j%2 else 'Cycle gold',*point(-58.479,.157,z),
                angle=ANGLE+.117*sin(j),scale=.942)


def catalog(byid,add,ref,pose):
    b=byid['SH-SPORT']
    b['facade']='西直道旁是露天看台、两块长方形绿色面层和白色边栏。深绿色围网沿跑道外侧转折。北端有一块低矮蓝垫，南弯道内有一片三角形绿地。'
    b['limits']+=' 西侧围网开口、花坛边缘和临时小球门位置取影像近似。器械区仅示意公开可见的外观。'
    b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),'沙河操场','体育场北入口','看台北侧健身区','东操场健身区']))
    b=byid['SPORT-STAND']
    b['facade']+=' 看台背面有连续的浅色铺地与树带，北端邻接健身区。'


def build(s):
    if s.key!='shahe':return []
    g=Geometry('shahe');g.begin('oval')
    _apron(g);_fences(g);retired=_infield(s,g)
    s.static.begin('Shahe | outlined athletics apron and outdoor fence')
    _to_global(s.static,g)
    fixtures=_equipment(s)
    _plant(s);_plaza(s)
    s.notes.append(dict(section='Shahe | stadium forecourt and track returns',evidence=FILE,
        fieldTrianglesRetired=retired,exerciseTrianglesRetired=fixtures,
        note='清理横卧弯道的模板沙坑，保留原跑道线位。补两侧围网、看台前后铺地与树带。'))
    views=[
       ('SPORT-STAND','lane','从看台望向跑道',point(-29.25,1.937,-10.19),point(-66.091,6.197,-26.221),62,'track',
        '坐在蓝色座区一端，可以看见跑道和草坪边的白色球门。栏杆沿着前沿转折，北端有一处围网开口。'),
       ('SPORT-STAND','trees','西看台后的林荫道',point(-71.734,1.559,4.),point(-72.663,1.837,-23.43),52,'back',
        '看台背后的浅色铺地沿树带向南。树下有低灯和有支撑的幼树，位置按图近似。'),
       ('SH-SPORT','opening','西侧围网的北端开口',point(-56.537,1.723,-32.647),point(-65.547,1.795,-32.218),52,'track',
        '场边的围网在看台以北留有开口，旁边有告示板和临时停放的自行车。小字和通行规则省略。'),
       ('SH-SPORT','garden','跑道旁的两行绿篱',[336.469,1.226,234.841],[344.765,3.498,238.435],49,'back',
        '在看台北侧，夹着低矮植物的两条绿篱沿着铺地展开，靠近路口有庭院灯和小型展板。'),
       ('SH-SPORT','court','看台旁的室外健身区',[340.183,1.202,207.2],[353.696,6.055,236.592],45,'area',
        '健身区的深灰地面上有多排蓝黄色器械，另一边接排球网与绿篱。只根据全景近似表现几组高低不同的外形。'),
       ('SH-SPORT','north','北端弯道与蓝垫',point(-5.851,1.154,-57.596),point(-20.017,2.698,-64.351),48,'track',
        '从跑道北端看过去，低矮蓝色方垫靠近球门后方。场边围网外是一排较密的树。'),
       ('SH-SPORT','south','南弯道内的三角草坪',point(-8.517,.759,62.91),point(-23.949,20.457,80.816),55,'aerial',
        '南端弯道内有一小块深绿色三角地，边缘有浅色线和一道短弧。具体边线按俯视图估计。'),
       ('SH-SPORT','goals','草坪边的小球门',point(-33.892,1.102,22.563),point(-40.326,1.734,17.971),50,'track',
        '小球门沿草坪边摆放，白色框架后方是斜网。可移动球门只表示实景拍摄时的布置。')]
    return [dict(id=bid,title=title,code='refine-obs-groundsh2-'+tag,target=t,eye=e,fov=fov,
        aspect=1.435,url=SRC[k]['url'],sourceTitle=SRC[k]['title'],description=note)
        for bid,tag,title,t,e,fov,k,note in views]
