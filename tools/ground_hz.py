"""Hangzhou southern laboratories. West court and opening under the skywalk."""
from collections import Counter
import numpy as np
from sitekit import ROOT, read, Geometry, sh, Polygon, LineString, rect
from final_hz import _south_labs
from second_hz import _Face
from observed_verges import vertical_groups

FILE='evidence/ground-hz.json'
Z=374.87
HALF=1.657
ROAD=107.9
GRASS=.184
PAVER=.251
YELLOW='#d6a32e'
WHITE='#e1e4df'


def retire(g,source,section,select=lambda p:True):
    """Unwind complete earlier objects only. Verify all selected arrays exist."""
    old=Geometry('hangzhou')
    old.begin(section)
    source(old)
    total=0
    for col,rows in old.parts.items():
        keys=Counter(t.tobytes() for t in rows if select(t.reshape(-1,3)))
        if not keys:continue
        kept=[]
        for t in g.parts[col]:
            key=t.tobytes()
            if keys[key]:
                keys[key]-=1
                total+=len(t)
            else:kept.append(t)
        if sum(keys.values()):raise ValueError((section,col,'missing earlier part'))
        if kept:g.parts[col]=kept
        else:g.parts.pop(col)
    g.stats[section]-=total
    assert total and g.stats[section]>=0
    return total


def _pads(p):
    x,y,z=p.min(0)
    X,Y,T=p.max(0)
    return (z>320.99 and T<403.41 and Y<.79 and
            (X<133.06 or x<107.7))


def _shoulder(sign):
    r=6.455
    a=np.linspace(0,np.pi/2,15)
    x=ROAD+r*(1-np.cos(a))
    z=Z+sign*(HALF+r-r*np.cos(a))
    return np.c_[x,z[::-1]]


def _pavement(g):
    g.begin('hz-lab-west-paving')
    # An asphalt stem flares towards the campus road. East of the columns
    # its unpainted end meets the original central courtyard paving.
    left,right=(_shoulder(i)for i in (-1,1))
    join=159.962
    stem=Polygon([*left,(join,Z-HALF),(join,Z+HALF),*right[::-1]])
    wings=sh.union_all([rect(110.254,361.489,122.581,388.251),
                        rect(116.82,324.164,122.583,409.138),
                        rect(112.576,332.315,122.579,350.04),
                        rect(112.573,354.671,122.582,369.281),
                        rect(112.575,387.956,122.579,405.144)])
    shoulder=rect(ROAD,321.438,110.259,410.479)
    lawn=rect(ROAD+.002,321.417,132.923,410.481)
    g.poly(lawn,GRASS,'lawn:#8eac54',.287)
    g.poly(stem,.242,'road:#505459')
    for a in (left,right):
        # Both edges follow the flare at the mouth. The paint continues
        # in the straight part of the passage below the bridge.
        line=LineString([*a,(join-.037,float(a[-1,1]))])
        g.poly(line.buffer(.051,quad_segs=3,cap_style='flat').intersection(stem),.254,YELLOW)
    g.quad((join,.242,Z-HALF),(join,.242,Z+HALF),
           (161.352,.157,Z+1.4485),(161.352,.157,Z-1.4485),'#666c6b')
    g.tile((161.352,Z-1.4485,207.3935,Z+1.4485),.157,'#6f7575')
    # A narrow crossing on the west side and the two different types of tile.
    g.poly(shoulder.difference(stem),.249,'walk:#aaa79d',.128)
    g.poly(wings.difference(stem),PAVER,'tile:#bcc0c2',.125)
    for u in np.arange(110.587,122.5,.858):
        strip=wings.intersection(rect(u-.077,320.,u+.077,410.)).difference(stem)
        g.poly(strip,.258,'#838c93')
    for z in np.arange(322.22,409.9,1.517):
        g.poly(wings.intersection(rect(110.23,z-.012,122.601,z+.012)).difference(stem),.262,'#979ea3')
        g.poly(shoulder.intersection(rect(ROAD,z-.019,110.25,z+.019)).difference(stem),.256,'#858c8d')
    for a,b,z,t in ((112.82,122.308,332.571,349.82),
                    (112.81,122.309,354.918,368.973),
                    (112.837,122.307,388.181,404.89)):
        g.border((a+b)/2,(z+t)/2,b-a,t-z,.266,.093,YELLOW)
        for p,q,h in ((z,t,.27),(t,z,.274)):
            g.stroke(a,p,b,q,h,.112,YELLOW)
        for u in (a+.85,b-.85):
            for y in np.arange(z+2.,t-1.,1.941):
                g.flat(u,y,.176,.517,.279,YELLOW)
    # Two small yellow boxes occupy the paving and asphalt respectively.
    g.border(116.402,Z,4.188,2*HALF-.124,.268,.104,YELLOW)
    g.border(121.087,370.975,2.598,3.667,.269,.108,YELLOW)
    for z,T in ((324.163,354.948),(368.973,Z-HALF),(Z+HALF,388.19),(404.9,409.14)):
        g.flat(122.539,(z+T)/2,.073,T-z,.282,YELLOW)
    for z,T in ((324.169,332.353),(349.972,354.693),(405.132,409.131)):
        g.flat(116.874,(z+T)/2,.072,T-z,.283,YELLOW)
    for u in (353.017,356.374,359.146):
        g.tile((122.584,u-.756,132.836,u+.756),.246,'walk:#85878a')
        for i in (-1,1):
            g.flat(127.69,u+i*.741,10.183,.056,.254,'#d7d9d4')
        for x in np.arange(122.87,132.57,.713):
            g.flat(x,u,.019,1.409,.252,'#6f767a')
    for x in np.arange(123.07,132.19,.645):
        g.orb(x,.429,357.762,.459,.249,.49,'#749044',6,3)
    for z in np.arange(323.07,409.37,4.673):
        g.flat(102.9,z,.131,2.052,.252,YELLOW)


def _beds(s):
    g=s.static
    g.begin('hz-lab-west-seats')
    # Three strips on the north and four on the south. A stone return
    # encloses just one end of the long southern planting bed.
    rows=((111.47,365.626,4.457),(114.294,363.753,2.782),
          (114.313,369.129,2.743),(111.491,383.328,4.552),
          (114.286,380.205,2.737),(114.291,385.633,2.687),
          (116.613,382.648,6.138))
    for j,(x,z,w) in enumerate(rows):
        g.flat(x,z,.789,w,.293,'lawn:#63793c')
        g.border(x,z,.819,w+.025,.302,.048,'#6c6f67')
        for q in np.linspace(z-w/2+.31,z+w/2-.31,round(w/.542)):
            s.place('Privet',x,.288,q,1.901*q,.725 if j%3 else .825)
    for x,z,l,i in ((112.15,365.827,4.972,1),(112.172,383.077,4.966,-1),
                    (116.0,382.587,6.701,1)):
        g.box(x,.454,z,.472,.432,l,'#c4cbc8')
        g.box(x,.692,z,.533,.056,l+.043,WHITE)
        a=z+i*(l/2-.177)
        if x>115:
            g.box(x+.406,.472,a-.008,.88,.476,.354,'#dbe0db')
            g.box(x+.889,.463,a-.863,.394,.453,2.036,'#d6dbd8')
    for x,z in ((109.026,336.48),(109.133,344.884),(109.029,352.799),
                (109.134,360.861),(109.121,388.958),(109.094,397.545),
                (109.115,405.939)):
        g.flat(x,z,1.015,1.155,.272,'lawn:#739047')
        g.border(x,z,1.059,1.197,.279,.059,'#e1dfd8')
        s.place('Braced sapling',x,.259,z,x+z,1.211)
    # Move the retained planted specimens with their crowns to the edge
    # of the paved areas. Leave the line towards the three doorways clear.
    dest={815:(113.592,329.182),816:(126.24,341.253),817:(126.2,349.011),
          818:(113.615,351.961),819:(126.613,363.91),820:(126.331,383.925),
          821:(126.518,396.412),822:(113.623,407.53)}
    moved=[]
    for members in vertical_groups(s.key,s.inst):
        n,i=members[0]
        if n!=3 or i not in dest:continue
        a,b=s.inst[n][i,[0,2]]
        assert 110<a<124 and 327<b<401, (i,a,b)
        for j,k in members:s.inst[j][k,[0,2]]=dest[i]
        moved.append(i)
    assert set(moved)==set(dest)
    return moved




def _clear_glass(s):
    # Reuse the existing mullions. Replace the two dark skins between them
    # with the transparent glass already used by the terrace balustrade.
    g=s.static
    g.begin('hz-lab-west-transparent-sides')
    start=len(s.strip)
    def pick(m,t,lo,hi,c):
        x,y,z=lo.T
        X,Y,T=hi.T
        mask=(z>359.147)&(T<390.003)&(y>4.788)&(Y<12.722)&(X-x<.0001)
        mask&=(abs(x-133.322)<.0002)|(abs(x-159.308)<.0002)
        if mask.any():
            q=t[mask]
            g.raw(q.reshape(-1,3),np.arange(q.size//3).reshape(-1,3),'cover:#72939f')
        return mask
    s.edit({71},pick,'Hangzhou | laboratory west bridge transparent sides')
    assert sum(r['removed'] for r in s.strip[start:])==240


def _opening(g):
    g.begin('hz-lab-west-passage')
    # Retain the actual projected stone piers and align the floor to the
    # existing courtyard, with a narrow strip of lawn only south of the path.
    g.poly(rect(132.871,359.28,161.064,Z-HALF),.213,'tile:#c3beb3',.302)
    g.poly(rect(132.918,Z+HALF,161.021,389.903),.173,'lawn:#91ab54',.275)
    for x in np.arange(133.137,161.0,1.096):
        g.flat(x,366.258,.024,13.868,.219,'#9c9e9a')
    for z in np.arange(359.822,372.997,1.217):
        g.flat(146.931,z,27.875,.026,.223,'#a5a39b')
    for z in (362.94,386.21):
        for x in (136.24,156.39):
            g.box(x,2.277,z,.729,4.137,.772,'#ccc7bd')
            for i in range(1,6):
                g.box(x,.206+i*.695,z,.74,.015,.779,'#9a9e99')
            # The upper supports are visible through both long sides.
            g.box(x,8.74,z,.694,7.943,.732,'#d2d3c8')
    # Only the outside of the short flight is shown. Nothing represents
    # circulation inside the building.
    for j in range(6):
        h=.213+(j+1)*.151
        g.box(133.991+j*.313,(h+.156)/2,360.773,.312,h-.156,2.109,'#afa99f')
        g.flat(133.862+j*.313,360.775,.046,2.061,h+.009,'#dedbd3')
    g.box(136.61,.644,360.515,1.8,.954,2.641,'#bcb7b0')
    for z in (359.748,361.811):
        a=(133.852,1.219,z)
        b=(135.731,2.121,z)
        g.beam(a,b,.052,.056,'#646e72')
        if z<360:continue
        g.beam(b,(137.491,2.122,z),.053,.056,'#6e777a')
        for j in range(6):
            g.box(133.881+j*.313,.778+j*.151,z,.036,.935,.041,'#758289')
        for j in range(8):
            g.box(135.811+j*.232,1.619,z,.036,1.013,.042,'#66737a')
    for z in np.linspace(359.33,361.745,9):
        g.box(137.478,1.62,z,.041,1.018,.037,'#66737a')
    g.beam((137.48,2.113,359.23),(137.48,2.113,361.789),.056,.054,'#596970')
    # White fascia below the dark transom and the pale return of the roof
    # court. The cladding has its own width and covers only the north face.
    f=_Face(g,133.19,0,-2)
    f.box(374.561,4.523,.201,30.503,.725,.465,WHITE)
    f.box(374.541,12.904,.214,30.408,.767,.494,'#d5d8d4')
    f.box(374.476,11.342,.152,30.298,.126,.282,'#8f9ea1')
    for z in np.arange(360.731,389.385,3.085):
        f.pane(z,4.518,.439,.025,.702,'#afb4b4')
    # The projected fins of the old envelope are retained behind the
    # solid return. Its continuous stone shell ends at the inner opening.
    f=_Face(g,0,360.18,1)
    f.box(146.451,19.265,.017,26.602,11.867,.227,'#b5babe')
    for y in np.arange(13.489,25.204,.864):
        f.pane(146.471,y,.138,26.54,.017,'#9da2a3')
    for x in np.arange(133.345,159.7,1.795):
        f.pane(x,19.278,.144,.016,11.81,'#a1a8aa')
    # Square stone pier by the terrace opening in the panorama.
    f.box(150.858,14.04,.425,1.156,1.421,.75,'#c3c5c1')
    f.box(150.853,14.347,.803,.681,.357,.042,'#68787b')
    for z in (378.11,378.856,379.643,380.314,381.012):
        g.orb(141.011,.337,z,.804,.211,.525,'#789047',6,3)


def build(s):
    if s.key!='hangzhou':return []
    removed=retire(s.static,_south_labs,'hz-final-L1-L4',_pads)
    assert removed==642,removed
    _clear_glass(s)
    _opening(s.static)
    _pavement(s.static)
    moved=_beds(s)
    s.notes.append(dict(section='Hangzhou | west laboratory court',evidence=FILE,
                  removedPads=removed,changedGlassFaces=240,trees=moved,
                  note='保留入口、桥梁和连廊钢网架。校正北侧墙、柱脚、两片铺地和八字形路口。'))
    src=read(ROOT/FILE)['sources']['gallery']
    rows=[
        ('实验二号楼前的条纹铺地','court',[125.315,1.631,374.338],[96.73,23.92,368.57],59,1.64,
         '从西侧俯看，黑色通道两侧是带深灰细条的浅色铺地，靠大路一端向两边张开。'),
        ('沿黑色通道看向玻璃连桥','bridge',[133.327,6.617,374.113],[111.054,3.56,374.578],55,1.53,
         '通廊底下，左侧浅色步道和右侧草地分列在黑色路面两边，抬头能透过玻璃看到浅色方柱。'),
        ('连廊下的短梯和门前小路','stairs',[133.212,1.692,359.263],[124.252,2.213,360.847],55,1.53,
         '靠近门边的短梯下端装有细栏杆。门前两条小路之间留了一道窄窄的绿篱。'),
        ('南侧两道矮墙和种植带','seats',[114.244,.734,383.177],[106.317,3.496,379.532],54,1.54,
         '南侧铺地的两道浅色矮墙方向相反，较长的一道在尽头转了个角，围住低矮的绿篱。'),
        ('连桥北墙与南侧竖窗','terrace',[142.633,16.861,371.42],[107.26,19.973,384.837],44,1.55,
         '西侧连桥的露台两边并不相同。往北是一整面浅墙，南边是细密的窗肋，顶上横跨一排浅色钢梁。')]
    return [dict(id='L2',title=t,code='refine-obs-groundhz-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=src['url'],sourceTitle=src['title'],description=d)
            for t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    b=byid['L2']
    text='校正连廊两侧墙窗、桥下短梯和门前通道，按俯视全景重做两片条纹铺地、带绿篱的矮墙和路口。'
    b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
        facade='实验二号楼西面有一座架空玻璃连廊，顶部是钢梁格架。下方通道连接西侧大路，入口两侧的浅色铺地上有几段矮墙和绿篱。',
        limits=b.get('limits','')+'台阶进深、玻璃通透度和铺地尺寸按照片估计，短梯只表现可见的外侧一段。')
    b['aliases']=list(dict.fromkeys(['实验楼西连廊','实验二号楼西侧通廊','实验二号楼前场',*b.get('aliases',[])]))
    b['sourceIds']=list(dict.fromkeys(['HZ.VRP',*b['sourceIds']]))
