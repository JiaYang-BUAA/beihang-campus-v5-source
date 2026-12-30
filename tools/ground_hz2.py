"""South gate 2. Canal bridge and the junction at the south end."""
import numpy as np
from sitekit import ROOT, read, rect, LineString, sh, tri, parts
from ground_hz import retire, WHITE, YELLOW
from site_bridges import LINKS,link
from second_hz import _Face

FILE='evidence/ground-hz2.json'
C=102.9
A=414.84
N=441.833
S=469.858
B=488.431
TOP=1.569
OUT=7.813
EDGE=5.
DARK='#546264'
H=TOP+.154
ISLAND=448.78


def _remove(s):
    # The first bridge was a sloping solid plus rails of constant height.
    # A later pass added a second deck. Retire both and keep the two streets.
    start=len(s.strip)
    def match(m,v,lo,hi,c):
        x,y,z=lo.T
        X,Y,T=hi.T
        if m in (15,16):
            return (x>109.09)&(X<114.91)&(z>428.84)&(T<433.16)&(Y<3.64)
        zone=(x>94.89)&(X<110.91)&(z>429.45)&(T<488.56)&(Y<1.608)
        if m==12:
            return zone&(x>97.89)&(X<107.91)&(y>.1124)&(Y<.2576)
        return zone
    expected={12:12,15:12,16:12,20:732,22:1152}
    s.edit(set(expected),match,'Hangzhou | south canal crossing and former off-axis kiosk')
    counts={p['mat']:p['removed']for p in s.strip[start:]}
    if counts!=expected:raise ValueError(('Unexpected South 2 approach',counts))
    spec=next(row for row in LINKS if row[0]=='HZ-S2')
    n=retire(s.static,lambda g:link(g,*spec),'HIC | west bank, north and east crossings')
    return {**{str(k):v for k,v in counts.items()},'earlierOverlay':n}


def y(z):
    if z<N:return .24+(TOP-.24)*(z-A)/(N-A)
    if z>S:return TOP+(.157-TOP)*(z-S)/(B-S)
    return TOP


def _span(g,x,X,z,t,dy,c):
    for a,b in ((A,N),(N,S),(S,B)):
        start=max(a,z)
        end=min(b,t)
        if end-start<.0005:continue
        g.quad((x,y(start)+dy,start),(x,y(end)+dy,end),
               (X,y(end)+dy,end),(X,y(start)+dy,start),c)


def _side(g,x,d,h,z,t,c):
    for a,b in ((A,N),(N,S),(S,B)):
        start=max(a,z)
        end=min(b,t)
        if end-start<.0005:continue
        g.quad((x,y(start)+d,start),(x,y(end)+d,end),
               (x,y(end)+h,end),(x,y(start)+h,start),c)


def _deck(g):
    g.begin('hz-south2-deck-and-piers')
    _span(g,C-EDGE,C+EDGE,A,B,0.,'road:#555c63')
    _span(g,C-OUT,C+OUT,A,B,-.429,'#909998')
    for sign in (-1,1):
        edge=C+EDGE*sign
        outer=C+OUT*sign
        _span(g,edge,outer,A,B,.137,'tile:#b8bdbe')
        _side(g,edge,0.,.137,A,B,'#e5e3d9')
        _side(g,outer,-.429,.137,A,B,'#a1a29c')
        _span(g,edge,edge+.256*sign,A,B,.146,'#e1e1d9')
        _span(g,outer,outer-.369*sign,438.28,482.291,.258,'#dad9d0')
        for x in (outer,outer-.369*sign):
            _side(g,x,.137,.258,438.28,482.291,'#c4c5bc')
        for z in (438.28,482.291):
            u=outer-.369*sign
            g.quad((outer,y(z)+.137,z),(outer,y(z)+.258,z),
                   (u,y(z)+.258,z),(u,y(z)+.137,z),'#c6cac2')
        _span(g,outer+.009*sign,outer+.073*sign,439.244,482.31,-.271,'#b4b3a8')
        _side(g,outer+.067*sign,-.268,-.176,439.244,482.31,'#b7b4a7')
        for z in np.arange(A+.517,B-.092,.869):
            _span(g,edge+.281*sign,outer-.421*sign,z,z+.019,.145,'#999e9f')
        for x in (EDGE+.822,EDGE+1.625):
            _span(g,C+x*sign,C+(x+.022)*sign,A,B,.147,'#969b9e')
    # End faces lead down to the surfaces that remain on both banks.
    for z in (A,B):
        for side in (-1,1):
            a,b=C+side*EDGE,C+side*OUT
            g.quad((a,y(z)-.429,z),(b,y(z)-.429,z),(b,y(z)+.137,z),(a,y(z)+.137,z),'#abaea8')
        g.quad((C-EDGE,y(z),z),(C+EDGE,y(z),z),(C+EDGE,y(z)-.429,z),(C-EDGE,y(z)-.429,z),'#a4a9a3')
    # Two independent pier lines with a crosshead, two shafts each.
    for z in (454.019,467.428):
        g.box(C,.979,z,15.293,.349,1.655,'#b3b1a7')
        for sign in (-1,1):
            x=C+sign*5.192
            g.box(x,.309,z,1.119,1.057,1.038,'#989b90')
            g.box(x,.691,z,1.554,.371,1.436,'#b9b7aa')
            g.box(x,.526,z,1.346,.074,1.304,'#8c918b')
            g.box(x,.311,z,1.144,.148,1.065,'#898e83')
    # Solid approach cheeks terminate at the canal. Keep the shadow gap
    # above the two low waterside paths between the abutments.
    for a,b in ((A+.071,442.862),(479.102,B-.078)):
        for sign in (-1,1):
            x=C+sign*(OUT-.073)
            g.quad((x,-.296,a),(x,-.296,b),(x,y(b)-.388,b),(x,y(a)-.388,a),'#a4a59d')
        z=b if b<N+2 else a
        g.box(C,(y(z)-.714)/2,z,15.463,y(z)-.225,.62,'#a7a89c')


def _rail(g):
    g.begin('hz-south2-inlaid-rails')
    grid=np.r_[438.416,N,np.linspace(N,S,14)[1:],np.linspace(S,482.139,7)[1:]]
    for sign in (-1,1):
        x=C+sign*(OUT-.185)
        for i,z in enumerate(grid):
            h=y(z)
            end=i in (0,len(grid)-1)
            w=.344 if end else .225
            g.box(x,h+.818,z,w,1.161,w,'#e2e2dc')
            g.box(x,h+1.412,z,w+.041,.102,w+.047,'#ebebe3')
            g.box(x,h+.33,z,w+.052,.189,w+.063,'#d0d2cc')
        # Alternating amber inlays shorten in opposite directions on
        # neighbouring bays. The thin silver rails carry the small pieces.
        for i,(a,b) in enumerate(zip(grid,grid[1:])):
            for j in range(7):
                h=.371+j*.14
                g.beam((x,y(a+.049)+h,a+.049),(x,y(b-.049)+h,b-.049),.061,.023,'#c9d1d1')
            g.beam((x,y(a+.058)+1.279,a+.058),(x,y(b-.058)+1.279,b-.058),.088,.081,'#dbdddd')
            for j in range(5):
                p,q=((.046,.552),(.224,.927),(.483,.951),(.082,.761),(.056,.48))[j]
                if i%2==1:p,q=1-q,1-p
                u,v=a+p*(b-a),a+q*(b-a)
                h=.442+j*.14
                g.beam((x,y(u)+h,u),(x,y(v)+h,v),.053,.118,'#d7a350' if j%2 else '#dfa445')
    return len(grid)


def _island(g):
    g.begin('hz-south2-island')
    # The small hut is an exterior volume on the centre island. No
    # operating state, temporary parasol or road barrier is inferred.
    island=LineString([(C,445.461),(C,451.189)]).buffer(.921,quad_segs=7)
    g.poly(island,H,'#d0c8b2',.221)
    g.poly(island.difference(island.buffer(-.104)),H+.014,YELLOW)
    g.box(C,H+.38,ISLAND,1.548,.788,2.864,'#596871')
    g.box(C,H+1.434,ISLAND,1.495,1.382,2.823,'#374f59')
    g.box(C,H+2.18,ISLAND,1.606,.174,2.922,'#657481')
    g.box(C,H+2.32,ISLAND,1.754,.143,3.131,'#c4cccf')
    g.box(C,H+2.411,ISLAND,1.674,.062,3.044,'#e6e6e0')
    for side in (-1,1):
        for x in (C-.748,C+.748):
            g.box(x,H+1.423,ISLAND+side*1.399,.064,1.342,.069,'#8a999d')
        for off in (-.658,.439):
            g.box(C+side*.764,H+1.438,ISLAND+off,.054,1.344,.059,'#839499')
        g.box(C+side*.77,H+1.829,ISLAND,.043,.049,2.746,'#8fa6ab')
        f=_Face(g,C,ISLAND+side*1.412,side)
        f.box(-.116,H+1.422,.024,.056,1.357,.071,'#809498')
        f.box(0,H+1.836,.039,1.417,.048,.053,'#809095')
        for j in range(4):
            f.pane(0,H+.147+j*.163,.031,1.504,.026,'#465863')


def _paint(g):
    g.begin('hz-south2-junction')
    # Sections are broken at each grade change. Short marks follow the
    # exact same slope as the roadway.
    for z in np.arange(415.53,443.1,4.673):
        _span(g,C-.078,C+.078,z,min(z+2.052,444.427),.014,YELLOW)
    _span(g,C-.078,C+.078,452.124,482.687,.015,YELLOW)
    for z in (443.889,478.936):
        _span(g,C-4.986,C+4.986,z-.147,z+.148,.017,'#e9e8df')
        for k in (-1,1):
            _span(g,C-4.993,C+4.993,z+k*.189-.021,z+k*.189+.021,.019,'#9b9e9c')
    # Box and diagonal lines at the south end, cut off at the blank centre.
    band=rect(C-2.777,476.566,C+2.777,478.478)
    inside=rect(C-1.443,476.958,C+1.443,478.092)
    colour=band.difference(band.buffer(-.084)).union(inside.buffer(.076,join_style=2).difference(inside))
    strips=[]
    for i in range(2):
        k=1 if i else -1
        for x in np.arange(C-5,C+6,.864):
            line=LineString([(x,476.543),(x+k*1.986,478.502)])
            strips.append(line.buffer(.034,cap_style='flat'))
    yellow=colour.union(sh.union_all(strips).intersection(band.difference(inside)))
    for p in parts(yellow):
        q,idx=tri(p)
        g.raw([[x,y(z)+.029,z] for x,z in q],idx[:,::-1],YELLOW)
    for sign in (-1,1):
        x=C+2.483*sign
        z=481.387
        _span(g,x-.087,x+.087,z-.656,z+.658,.021,WHITE)
        g.raw([(a,y(b)+.026,b) for a,b in [(x-.283,z-.39*sign),
               (x+.283,z-.39*sign),(x,z-.965*sign)]],[[0,1,2]],WHITE)
    for x in np.arange(C-7.156,C+7.31,.858):
        _span(g,x-.164,x+.164,483.621,485.18,.026,'#e4e2dc')


def _banks(s):
    # The southern gate panorama shows narrow stone walks below planted
    # banks. Leave the two bridge cheeks in place at the ends of the walks.
    g=s.static
    g.begin('hz-south2-low-banks')
    for x,X in ((25.19,95.054),(110.743,188.929)):
        # The old water outline is oblique, so the grass and stone verge
        # need different depths on the two sides of the bridge.
        front=lambda u:473.01465+(286.14856-u)*.009625
        g.quad((x,.208,front(x)-.032),(X,.208,front(X)-.032),
               (X,.286,478.858),(x,.286,478.858),'lawn:#7a9a42')
        for u in np.arange(x+1.19,X-.734,3.531):
            h=front(u)
            g.orb(u,.289,h+.193,.674,.279,.426,'#ac9e81',7,3)
            for j in range(3):
                g.orb(u+.851+.514*j,.364,h+.426+.123*j,.458,.301,.339,'#729041',6,3)
        z=478.883
        g.poly(rect(x,z,X,483.291),.211,'lawn:#78a24f',.35)
        g.poly(rect(x+.007,z-.026,X-.006,z+1.512),.375,'walk:#c0bfb3',.376)
        g.quad((x,.376,z+1.51),(X,.376,z+1.51),(X,.217,z+1.943),
               (x,.217,z+1.943),'lawn:#85a64e')
        for v in np.arange(x+.64,X-.601,1.28):
            g.flat(v,z+.744,.026,1.429,.385,'#999d97')
        for v in np.arange(x+1.477,X-1.437,6.192):
            s.place('Braced sapling',v,.206,z+2.982,v*.47,1.283+.153*np.sin(v))
        for v in np.arange(x+.68,X-.568,.834):
            off=2.182+.266*np.sin(v*.396)
            g.orb(v,.414,z+off,.644,.244,.491,'#89a53e' if np.sin(.211*v)>.04 else '#7c7942',7,3)
        for v in np.arange(x+2.178,X-1.002,7.427):
            g.orb(v,.374,z+.035,.527,.314,.414,'#bba484',7,3)
    # The northern edge is separate from the black access road to L2.
    g.poly(rect(24.911,438.591,95.062,443.088),.338,'lawn:#88a654',.459)
    g.poly(rect(24.937,441.372,95.069,443.096),.392,'walk:#bdbfb4',.327)
    g.quad((24.938,.352,443.091),(95.069,.352,443.091),
           (95.069,.21,444.369),(24.938,.21,444.807),'lawn:#82994d')
    for x in np.arange(25.936,94.91,1.198):
        g.flat(x,442.264,.026,1.587,.399,'#9a9b93')
    for x in np.arange(26.351,94.623,.748):
        z=439.323+.167*np.sin(x*.527)
        g.orb(x,.511,z,.512,.284,.481,'#789339' if np.cos(x*.577)>.09 else '#72873e',7,3)
    for x,X,z,base in ((77.377,95.015,442.961,.392),(77.786,95.039,478.941,.375),
                       (110.812,125.761,478.941,.375)):
        for u in np.linspace(x,X,round((X-x)/1.519)+1):
            g.box(u,base+.432,z,.046,.908,.052,'#7e8987')
        for h in (.174,.352,.538,.737,.916):
            g.box((x+X)/2,base+h,z,X-x+.052,.051 if h>.8 else .024,.033,'#85918f')


def build(s):
    if s.key!='hangzhou':return []
    old=_remove(s)
    g=s.static
    _deck(g)
    posts=_rail(g)
    _island(g)
    _paint(g)
    _banks(s)
    s.notes.append(dict(section='Hangzhou | south gate 2',evidence=FILE,retired=old,
                        postsPerSide=posts,pierRows=2,
                        note='保留原桥轴线与原机位。按校门航拍侧视与实验组团南望两图，统一旧桥的三层路面，补两道桥墩、浅灰桥缘、白柱金饰栏和中央小亭。'))
    src=read(ROOT/FILE)['sources']['gallery']
    rows=[
        ('从南门桥侧望南二门','piers',[102.74,1.911,460.733],[48.372,3.335,460.476],34,1.55,
          '隔着河道向东望，白色栏柱下有两道桥墩，桥面两端向岸边降低。'),
        ('南二门桥上的白柱和金色嵌条','rails',[95.293,2.582,454.636],[97.121,3.293,450.109],48,1.52,
          '步道外侧是浅色方柱和细横杆。相邻两格的金色短条错开，能透过栏杆看到西边的南门。'),
        ('过桥向南看','south',[102.875,2.36,455.411],[103.135,7.484,428.399],46,1.53,
          '实验楼西侧的大路接到桥上，黄色虚线在中央小亭前收住。桥面两边是浅色人行道。'),
        ('南端的横道和黄框','crossing',[102.839,1.394,477.737],[111.117,9.463,489.042],52,1.55,
          '桥南端的黄色方框与横道在全景里前后相邻。模型按照片表现当时的路面，现场标线可能已经变化。'),
        ('桥头向北回看小亭','hut',[102.914,2.897,448.489],[100.029,3.125,458.407],42,1.52,
          '浅色小岛托着方形小亭，深灰色壁板和成排的窗格上盖着一块浅色平顶。')]
    return [dict(id='HZ-S2',title=t,code='refine-obs-groundhz2-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=src['url'],sourceTitle=src['title'],description=d)
            for t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    b=byid['HZ-S2']
    text='从南门和实验组团两个方向对照南二门桥面，校正桥墩、栏杆、中央小亭和南端横道。'
    b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
             facade='南二门跨过校园南侧的河道。桥侧有两道桥墩，两侧步道外缘是白色方柱和金色嵌条，靠校园的一端有中央小亭。',
             top=4.165,limits=b.get('limits','')+'桥下净空和坡度为模型衔接值。小亭与标线按全景当时的外观表示。')
    b['aliases']=list(dict.fromkeys(['南二门桥','南2门跨河桥','实验楼西侧桥',*b.get('aliases',[])]))
    b['sourceIds']=list(dict.fromkeys(['HZ.VRP',*b['sourceIds']]))
