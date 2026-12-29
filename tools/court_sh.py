"""Public west street, Shahe laboratory no. 2.

The older pair of panorama rotations represents one viewpoint. Match the
relative depth of the entrance, not the lettering on the tiny plaque.
"""
from collections import Counter
from pathlib import Path
import json
import numpy as np
import extra_sh
from sitekit import Geometry, rect
from refine_sh import _Face

FILE='evidence/court-sh.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
STONE='#d3d3ca'
LIMESTONE='#c7c8c0'
JOINT='#8e9697'
METAL='steel:#858681'
LIP='steel:#adaba1'
BASALT='#818583'
FLOOR=.659
OLD='JK208 | south-west corner porch and four rows of windows'


def _retire(s):
    # Compare whole primitives from the previous corner operation. Never
    # search other campus buildings by colour or clip their index buffers.
    class Reference:
        static=Geometry('shahe')
        def edit(self,*args):pass
        def protect(self,*args):pass
        def place(self,*args):pass
    donor=Reference()
    extra_sh.western_two(donor)
    discard=set(('#c2c5c2 #969f9f #9aa2a2 #bec5c7 #8d9493 #939996 #60717b '
                 'pane:#445867 #849098 #bac1c1 pane:#516979 #c2c7c6 #d3d6ce '
                 '#c0c5c1 #9ba19c #b6b6b2 #384651 pane:#47616f pane:#5c737b '
                 '#9aa49f #bec1b8 #859495 #aaa89f #abaea6 #c3c3b9 '
                 '#909789 #6b604e tile:#b6b4ad #808f92 #9da5a6').split())
    g=s.static
    count=0
    for mat,blocks in donor.static.parts.items():
        if mat=='#c9cfcc':
            # The 20 west-window sills and full backing stay in place.
            blocks=[v for v in blocks if v[:,:,2].min()>284]
        elif mat in ('#999f98','#9ea29d'):
            blocks=[v for v in blocks if v[:,:,2].min()>282.14]
        elif mat not in discard:
            continue
        matches=Counter(v.tobytes() for v in blocks)
        keep=[]
        for v in g.parts[mat]:
            key=v.tobytes()
            if matches.get(key,0):
                count+=len(v)
                matches[key]-=1
            else:
                keep.append(v)
        assert not +matches,mat
        if keep:
            g.parts[mat]=keep
        else:
            del g.parts[mat]
    g.stats[OLD]-=count
    return count


def _wall(f,u,U,b,h,d,t,material,nu=1,nv=1,joint=JOINT):
    # Unitised cladding with real reveals. Thin joint courses are split
    # at the vertical seals to avoid coplanar paint at a crossing.
    cx,y=(u+U)/2,(b+h)/2
    f.block(cx,y,d-t/2,U-u,h-b,t,material)
    for i in range(1,nu):
        f.pane(u+(U-u)*i/nu,y,d+.009,.021,h-b,joint)
    for j in range(1,nv):
        f.pane(cx,b+(h-b)*j/nv,d+.013,U-u,.023,joint)


def _glass(g):
    f=_Face(g,0,287,'south')
    # The visible left cheek runs along the existing return. Fixed glass
    # and doors on the right sit behind both the slab edge and end pier.
    _wall(f,-160.99,-156.468,.217,4.156,.535,.598,'#a7a8a2',4,3,'#7f8786')
    f.block(-158.737,.821,.567,4.522,.339,.129,BASALT)
    f.block(-156.441,2.403,.36,.158,3.556,.409,'#717976')
    a,b=-156.366,-153.018
    f.block((a+b)/2,2.403,.143,b-a,3.533,.252,'#283d41')
    # Two central glazed leaves between fixed lights. Their division,
    # transom height and pulls are estimates from the oblique view.
    xs=(a,a+.694,(a+b)/2,b-.694,b)
    for i,(p,q) in enumerate(zip(xs,xs[1:])):
        mid=(p+q)/2
        leaf=i in (1,2)
        dep=.353 if leaf else .328
        f.pane(mid,3.669,dep-.052,q-p-.023,.862,'pane:#374c50')
        f.pane(mid,2.497,dep-.026,q-p-.032,1.309,'pane:#476467' if leaf else 'pane:#536965')
        f.pane(mid,1.259,dep-.026,q-p-.032,1.048,'pane:#405d60' if leaf else 'pane:#475a59')
        for u in (p+.026,q-.026):
            f.block(u,1.924,dep,.049,2.477,.063,METAL)
            f.pane(u+.009,1.933,dep+.038,.012,2.468,LIP)
        for y,w in ((.731,.096),(1.812,.109),(3.142,.073)):
            f.block(mid,y,dep+.012,q-p-.044,w,.083,METAL)
            f.pane(mid,y+w/2-.013,dep+.062,q-p-.048,.014,'#bcb8aa')
        if leaf:
            u=mid+(.377 if i==1 else -.377)
            for y in (1.59,2.17):
                g.pipe(f.p(u,y,dep+.012),f.p(u,y,dep+.151),.017,LIP,7)
            g.pipe(f.p(u,1.486,dep+.147),f.p(u,2.276,dep+.147),.022,'steel:#c3beab',9)
    for x in xs:
        f.block(x,3.689,.349,.059,1.018,.101,METAL)
    for h in (3.224,4.05):
        f.block((a+b)/2,h,.367,b-a+.096,.092,.103,LIP)
    f.block((a+b)/2,.687,.381,b-a+.05,.054,.491,'#8c8c84')
    # One broad return at the right. The small plaque is left unlettered.
    _wall(f,-153.019,-152.132,.21,4.144,2.733,2.808,'#bfc1ba',1,3)
    f.block(-152.576,.708,2.748,.889,.424,.063,'#8c8c84')
    f.block(-152.575,3.168,2.766,.646,.274,.079,'#696f6e')
    f.pane(-152.576,3.17,2.815,.611,.248,'#d6d3c5')
    for k in range(3):
        f.pane(-152.576,3.232-.059*k,2.826,.426 if k!=2 else .303,.019,'#737d81')
    q=_Face(g,-153.019,287,'west')
    for y in (1.524,2.832):
        q.pane(1.421,y,.012,2.623,.022,JOINT)
    q.pane(1.43,2.403,.014,.019,3.482,JOINT)


def _canopy(g):
    g.begin('JK208 | folded southwest fascia and shaded door')
    _glass(g)
    # Wrap the horizontal fascia around two façades. The underside joins
    # both arms in a single notched plate, including the west stair return.
    plate=rect(-162.386,286.97,-152.014,290.077).union(
          rect(-162.386,282.284,-160.137,287.172))
    g.poly(plate,5.519,'#c5c6bf',1.397)
    # The soffit faces downward. The outer side is capped by a lighter drip.
    for x,X,z,Z in ((-162.38,-152.022,286.97,290.071),(-162.38,-160.138,282.294,286.966)):
        g.quad((x,4.122,z),(X,4.122,z),(X,4.122,Z),(x,4.122,Z),'#aaa99f')
    for h,d,w,col in ((4.136,.049,.074,'#888d88'),(5.519,.076,.073,'#d7d6cd')):
        g.box(-157.205,h,290.077,10.416,w,d,col)
        g.box(-162.392,h,286.16,d,w,7.79,col)
    for i in range(1,8):
        x=-162.386+1.2965*i
        g.box(x,4.813,290.084,.023,1.278,.027,'#929895')
        g.flat(x,288.51,.018,3.07,4.11,'#878c87')
    for k in range(1,6):
        z=282.284+k*1.299
        g.box(-162.391,4.811,z,.027,1.281,.023,'#939b98')
        g.flat(-161.32,z,2.062,.018,4.101,'#858785')
    for z in (287.937,289.031):
        g.flat(-156.558,z,8.652,.022,4.094,'#91928c')
    # Steps run around the exposed outside corner. Model the rise and
    # tread as a single nested ring at each level, not intersecting arms.
    for i in range(3):
        x=-162.273-.363*i
        z=289.984+.363*i
        h=FLOOR-.156*i
        def ring(d):
            return rect(x-d,286.912,-152.994,z+d).union(rect(x-d,284.018-d,-160.033,287.142))
        g.poly(ring(-.012),h-.054,'#919188',.117 if i<2 else .201)
        g.poly(ring(.018),h,'tile:#c1bfb4',.058)
        g.flat((x-152.994)*.5,z-.074,-152.994-x-.146,.026,h+.006,'#888a86')
        g.flat(x+.074,(z+284.018)*.5,.025,z-284.151,h+.007,'#8e8e88')
        for j in range(1,8):
            g.flat(-153.023-1.114*j,z-.207,.018,.205,h+.01,'#8b8e89')
    for x in np.arange(-161.786,-153.329,1.097):
        g.flat(x,288.48,.016,2.332,FLOOR+.007,'#a2a299')
    for z in (287.991,288.914):
        g.flat(-157.503,z,8.947,.016,FLOOR+.012,'#a0a09b')


def _end(g):
    g.begin('JK208 | recessed stair lights and light-panel return')
    f=_Face(g,0,287,'south')
    _wall(f,-161.022,-151.964,5.383,20.92,.328,.374,'#c7cbc9',9,14)
    # Fill the backed return. The previous tile screen projected past
    # the body with a visible daylight gap at its southern free edge.
    g.box(-150.47,10.575,293.445,3.58,20.875,3.324,'#b9bfbd')
    g.box(-148.794,10.523,293.497,4.33,20.861,3.236,'#bdc3c1')
    f=_Face(g,-152,0,'west')
    _wall(f,289.129,295.12,.199,20.889,.418,.55,'#d3d4cc',5,17)
    f.block(292.117,.49,.427,6.006,.662,.081,'#989990')
    f.block(288.186,12.721,.063,1.956,16.265,.166,'#646969')
    last=4.622
    for i,y in enumerate((6.224,10.439,14.652,18.864)):
        low,high=y-.954,y+.954
        _wall(f,287.222,289.138,last,low,.368,.367,'#c4c6bf',2,2)
        f.block(288.185,y,.167,1.923,1.927,.109,'#525a5b')
        for k in (-1,1):
            f.pane(288.185+k*.459,y,.228,.874,1.778,'pane:#42545a' if k==1 else 'pane:#52656a')
        f.block(288.185,y,.237,.049,1.835,.069,METAL)
        f.block(288.185,y+.414,.233,1.816,.054,.092,METAL)
        f.block(288.185,low,.265,1.945,.055,.379,'#858e8f')
        last=high
    _wall(f,287.222,289.138,last,20.884,.317,.313,'#c4c6bf',2)
    _wall(f,287.211,289.145,.139,4.735,.301,.341,'#b4b7b3',2,4)
    end=_Face(g,0,295.12,'south')
    _wall(end,-152.412,-146.613,.129,20.88,.058,.197,'#c2c7c4',5,16)
    end.block(-149.52,.535,.09,5.797,.765,.109,'#8e9089')
    g.box(-149.518,20.992,293.466,5.913,.219,3.563,'#c8cbc4')
    # Continue the stone grid around the east edge without inventing a
    # second row of windows on the concealed face of the stair tower.
    q=_Face(g,-146.633,0,'east')
    _wall(q,-295.142,-292.554,.212,20.889,.062,.088,'#c0c5bf',2,16)


def _west(g):
    # Keep all twenty original west windows and their individual muntins.
    # Recess them visually by bringing forward only the surrounding stone
    # courses and the grey panels beside the central mullions.
    g.begin('JK208 | deep stone reveals around the four west rows')
    f=_Face(g,-160,0,'west')
    _wall(f,282.061,287.315,.174,20.901,1.016,1.048,'#c8cbc5',5,18)
    _wall(f,253.91,254.512,.145,20.864,.942,.917,STONE,1,16)
    _wall(f,254.43,282.096,.237,1.302,.816,.525,'#b9bbb3',18,2)
    f.block(268.239,.36,.854,27.629,.362,.143,'#91958f')
    for row in range(4):
        y=2.742+5.024*row
        lo,hi=y+1.301,y+3.671 if row<3 else 20.902
        _wall(f,254.412,282.112,lo,hi,.997,.611,STONE,20,2,'#adb0aa')
        f.block(268.255,lo-.011,.853,27.717,.065,.356,'#9da19a')
        f.block(268.255,hi-.041,.957,27.717,.074,.133,'#c3c3b9')
        for i in range(5):
            u=256.92+i*5.623
            # Flat outer face, paired lights and grey, jointed side panel.
            f.block(u+.907,y+.046,.708,1.359,2.572,.242,'#a4aaa7')
            f.pane(u+.928,y+.038,.838,.019,2.544,'#858d8a')
            for e in (-.529,.475):
                f.pane(u+.913,y+e,.845,1.316,.021,'#777f7f')
            for d in (-2.437,1.651):
                f.block(u+d,y+.042,.642,.073,2.542,.197,'#5e6360')
            f.block(u,y-1.314,.775,5.038,.138,.489,'#b7b9ae')
            f.block(u,y+1.282,.654,5.072,.076,.299,'#787f7e')
            # These edge reveals are separate from the window frame.
            if i:
                _wall(f,u-3.086,u-2.528,y-1.464,lo+.049,1.016,.688,'#d1d0c7',1,3)
            for d in (-2.505,2.514):
                f.block(u+d,y,.727,.129,2.632,.529,'#a4a59c')
    f.block(268.529,20.941,.807,29.27,.106,.541,'#d8d8d0')
    f.block(284.703,20.948,.469,5.364,.111,1.178,'#d5d6cc')


def _walk(g):
    g.begin('JK208 | stone apron and west garden tree verge')
    # This is an outside forecourt, not a straight line through the return.
    apron=rect(-173.322,282.147,-151.965,295.437).difference(
          rect(-160.154,282.109,-151.9,286.995))
    g.poly(apron,.183,'tile:#a5a7a1',.243)
    # The old walk ended short of the kerb, leaving two slits of grass
    # between the granite apron and the paved approach.
    edge=rect(-174.018,280.201,-173.303,295.448).union(
         rect(-174.018,295.427,-170.251,298.757)).union(
         rect(-174.018,280.201,-168.724,282.173))
    g.poly(edge,.157,'walk:#acafa8',.274)
    g.poly(rect(-174.018,295.451,-170.243,298.748),.169,'tile:#b0b2ac',.025)
    for z in (283.149,291.513,294.677):
        xmax=-160.786 if z<286 else -152.161
        g.flat((xmax-173.974)/2,z,173.974+xmax,.57,.197,'#d2d0c3')
        for x in np.arange(-172.715,xmax,1.173):
            g.flat(x,z,.016,.559,.206,'#a4a29a')
    for i in range(3):
        x=-173.241+4.238*i
        g.flat(x,288.817,.102,12.895,.205,'#cacabe')
    for i in range(1,13):
        z=282.129+i*1.019
        xmax=-161.071 if z<287 else -152.349
        g.flat((xmax-173.293)/2,z,173.293+xmax,.023,.19,'#939690')
    for i in range(1,14):
        x=-173.31+i*1.42
        z=282.261 if x<-161.06 else 287.062
        g.flat(x,(z+295.325)/2,.019,295.325-z,.193,'#858b89')
    # The trees are the four previous instances, now seated in a continuous
    # green strip. Do not add a second trunk in the same opening.
    g.poly(rect(-168.317,254.789,-163.122,281.824),.253,'#b6b7ae',.146)
    g.poly(rect(-168.162,254.927,-163.26,281.695),.266,'#819154',.027)
    for z in (256.2,263.97,270.73,278.45):
        g.disk(-166.83,z,.695,.272,'#706248',13)
    for z in np.arange(255.93,281.58,1.272):
        for x in (-168.237,-163.198):
            g.flat(x,z,.138,.017,.259,'#969995')
    for z in (255.903,263.587,272.101,279.645):
        g.flat(-162.213,z,1.769,.053,.197,'#b5b4ab')


def catalog(byid,add,ref,pose):
    lab=byid['JK208']
    lab['facade']='西面有四排内收的窗，南端的雨棚绕过墙角。玻璃门在檐下偏右，靠东的窄墙上排列着小窗。'
    lab['entryInfo']='从西区花园旁的路看，浅色横檐向南折回。宽台阶沿墙角转弯，门前留出一块有顶平台。'
    lab['limits']='根据路口、花园、指向实验楼4至7的路牌和校图转角推定为二号实验楼。窗排仅对应西立面，平台进深、分缝、门扇和树带宽度为估计。'
    # Match the silhouette used for centring the model to the new return.
    lab['foot'].append(dict(shell=[[-162.386,282.284],[-160.137,282.284],
        [-160.137,286.97],[-152.014,286.97],[-152.014,290.077],[-162.386,290.077]]))
    lab['bounds'][0]=min(-162.386,lab['bounds'][0])


def build(s):
    if s.key!='shahe':
        return []
    count=_retire(s)
    assert count==1608,count
    _canopy(s.static)
    _end(s.static)
    _west(s.static)
    _walk(s.static)
    s.notes.append(dict(section='Shahe | laboratory two west street',evidence=FILE,
        previousCornerRetired=count,retainedWestWindowGroups=20,
        note='保留西侧四排窗框、原树木、校园路牌和主楼体。向东移回玻璃门，补齐檐下转折平台和窗间侧墙。'))
    views=[
      ('west-turn','从西区花园看转角横檐',[-158.183,6.484,283.072],[-175.927,2.066,301.623],51,1.45,
       '西侧四排窗带在浅色端墙收住。首层横檐沿街转到南面，门前的几级台阶也沿墙角转弯。'),
      ('landing','檐下的侧墙与折角台阶',[-156.195,2.361,288.131],[-165.396,1.832,296.841],43,1.49,
       '檐下左半边是浅灰墙板，右半边是内收的玻璃门。台阶沿门前平台的两边展开，右端止于宽墙垛。'),
      ('glass','门上的横窗与两侧固定玻璃',[-154.707,2.375,287.318],[-156.533,1.874,293.034],44,1.37,
       '门组退到雨棚深处，上方留一排横窗。中间两扇玻璃门和拉手按照片估计，右侧墙牌的小字无法辨认。'),
      ('bays','西立面的灰色窗间板',[-160.603,12.74,271.865],[-171.942,9.284,279.953],46,1.37,
       '窗框退在浅色横梁后面，灰色窗间板与竖向石材交替。树冠遮住的窗格沿用同一面墙的间距。'),
      ('return','两道浅色端墙间的窄窗',[-152.615,12.477,288.589],[-164.212,8.127,298.804],52,1.45,
       '前后错开的墙面之间有一列小窗。窗台、伸出墙面的边线和板缝间距按路口的全景估计。')]
    src=SRC['west']
    return [dict(id='JK208',title=title,code='refine-obs-courtsh-'+code,
           target=target,eye=eye,fov=fov,aspect=aspect,url=src['url'],
           sourceTitle=src['title'],description=desc)
           for code,title,target,eye,fov,aspect,desc in views]
