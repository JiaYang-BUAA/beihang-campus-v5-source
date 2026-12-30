"""C3 public entrance, as seen from the covered outdoor lane."""
from math import sin,cos
from collections import Counter
import numpy as np
from sitekit import rect,sh
from second_hz import _Face
from entry_hz import _vestibule, _south_plinth
from ground_hz import retire
from sight_hz import shots

FILE='evidence/sight-hz3.json'
CX=-35.9
FRONT=49.825
HEAD=4.105
H=1.255
BASE=41.64
CREST=46.697
AL='#e0e9ec'
SILVER='#c2c9c9'
FRAME='#798889'
DARK='#344143'
INK='#3070c1'
GLASS='caseglass:#94b5c5'
# Existing short roof, three lines of text and their supports are distinct
# from the duplicated opaque doorway, terrace balustrade and old step run.
CUT={14:48,16:12,20:72,21:12,22:420,70:292,71:12}


def _retire(s):
    counts=Counter()
    def hit(m,t,lo,hi,c):
        x,y,z=lo.T
        X,Y,Z=hi.T
        def box(a,b,u,v,h,k):
            return (x>a)&(X<b)&(z>u)&(Z<v)&(y>h)&(Y<k)
        if m==14:q=box(-39.,-32.,49.4,49.8,2.34,2.46)
        if m==16:q=box(-51.,-21.,49.9,54.4,1.14,4.61)
        if m==20:q=box(-50.41,-21.39,45.75,50.38,.246,1.3)
        if m==21:q=box(-50.19,-21.61,49.8,54.53,4.56,5.3)
        if m==22:q=box(-50.15,-21.63,49.4,54.2,1.1,6.31)
        if m==70:
            q=box(-39.,-32.7,49.3,49.81,1.154,4.15)
            q|=box(-50.04,-21.76,50.1,54.11,5.27,6.27)
            q|=box(-40.01,-31.78,37.575,37.665,.4959,.4961)
        if m==71:q=box(-50.02,-21.79,49.8,49.98,1.19,4.58)
        counts[m]+=int(q.sum())
        return q
    s.edit(set(CUT),hit,'C3 | recessed door infill, obsolete steps and open terrace')
    if dict(counts)!=CUT:raise ValueError(('Unexpected C3 surface',counts))
    def old(g):
        _vestibule(g,'C3',-50.,-21.8,50.14,-1)
        _south_plinth(g,CX,28.2,46.697)
        # These two translations were already replaced in observed_studyhall.
        for colour in ('#56646b','#e2e5e0'):g.parts.pop(colour)
    n=retire(s.static,old,'hz-C3')
    return n+sum(counts.values())


def height(z):
    return np.interp(z,(BASE,CREST,48.883),(.491,1.205,H))


def _forecourt(g):
    g.begin('hz-services-walk')
    x0,x1=-50.595,-21.15
    def surf(shape,color,dy=0.):
        from sitekit import parts,tri
        for a,b in zip((BASE,CREST,48.883),(CREST,48.883,50.16)):
            for p in parts(shape.intersection(rect(x0,a,x1,b))):
                v,f=tri(p)
                g.raw(np.c_[v[:,0],height(v[:,1])+dy,v[:,1]],f[:,::-1],color)
    # Keep the marked street flat, and meet the existing podium along the
    # rear. Three planar facets give a continuous grade without a riser.
    slab=rect(x0,BASE,x1,50.115)
    east=rect(-33.066,43.59,x1,49.728)
    west=rect(-49.927,43.59,-38.734,49.728).difference(rect(-50.,43.,-43.167,46.991))
    beds=east.union(west)
    pitch=slab.difference(beds)
    surf(pitch,'walk:#cfc9bb')
    surf(beds,'lawn:#86ad3b',.028)
    surf(beds.buffer(.165,join_style=2).difference(beds),'#918779',.009)
    for x,z,b in ((x0,BASE,46.698),(x1,BASE,46.698)):
        g.quad((x,height(z),z),(x,height(b),b),(x,.192,b),(x,.192,z),'#a7a090')
    for poly in (west,east):
        for (x,z),(X,Z)in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
            if z==Z:g.quad((x,height(z),z),(X,height(z),z),(X,height(z)+.029,z),(x,height(z)+.029,z),'#857850')
    # Rectangular paver joints are cut around the two green beds.
    surf(rect(x0,41.651,x1,41.976),'#b6b8b7',.007)
    for z,t in ((42.063,.177),(43.44,.158),(49.55,.104)):
        surf(rect(x0,z-t/2,x1,z+t/2).intersection(pitch),'#9c9488',.012)
    surf(rect(x0,43.59,x0+2.47,46.991).boundary.buffer(.045).intersection(pitch),'#a19686',.013)
    for x in np.arange(x0+.119,x1,.408):
        seam=rect(x-.008,41.99,x+.008,49.765).intersection(pitch)
        surf(seam,'#aea699',.004)
    for z in np.arange(42.777,49.41,.729):
        surf(rect(x0,z-.008,x1,z+.008).intersection(pitch),'#aaa396',.005)
    for side in (-1,1):
        x=CX+2.746*side
        surf(rect(x-.081,43.422,x+.081,49.711),'#8e8379',.014)
    # The perpendicular yellow sides are visible in both road-facing
    # directions. Keep existing kerb lines, without inferring new text.
    for x in (-40.754,-31.032):
        g.flat(x,37.62,.162,7.267,.499,'#e7b738')
    # One two-compartment receptacle visible beside the nearer grass tip.
    x,z=-28.997,43.014
    y=height(z)
    g.box(x,y+.314,z,1.031,.679,.475,'#443831')
    for k in (-1,1):
        g.box(x+k*.257,y+.319,z-.254,.491,.65,.046,'#504b4a')
        g.box(x+k*.263,y+.753,z-.095,.452,.164,.295,'#28282b')
        g.box(x+k*.505,y+.421,z,.052,.892,.591,'#82523e')
    g.box(x,y+.886,z,1.068,.067,.636,'#895640')
    g.box(x,y+.771,z,.042,.194,.553,'#895640')


def _lower(g,f):
    g.begin('hz-services-door-reveal')
    # Dark shallow rebate visible behind the open glazed pairs. The model
    # stops at the threshold and represents no lobby or room layout.
    f.box(0,2.701,-1.633,5.304,2.936,.068,'#746354')
    # A softly banded recessed glass plane catches the visible dark / warm
    # tonal break behind the open leaves. No space past this screen is built.
    for a,b,col in ((1.261,1.689,'#83786d'),(1.689,2.248,'#815444'),
                    (2.248,2.661,'#72584b'),(2.661,3.594,'#536066'),(3.594,4.051,'#9ca7a6')):
        f.pane(0,(a+b)/2,-1.571,5.091,b-a,col)
    for u in (-2.046,-1.288,0.,1.288,2.046):
        f.box(u,2.64,-1.543,.032,2.737,.021,'#7b827f')
    f.pane(0,2.635,-1.517,5.071,2.737,GLASS)
    for u in (-2.576,2.576):
        f.box(u,2.709,-.754,.086,2.939,1.727,'#808983')
        f.box(u,2.675,.209,.116,2.89,.268,AL)
    f.box(0,1.226,-.696,5.158,.079,1.772,'#746357')
    f.box(0,4.088,-.802,5.126,.054,1.704,'#515659')
    for i in range(-9,10):
        f.box(i*.268,4.034,-.752,.049,.064,1.595,'#b7bcba'if i%5 else'#e4e1d2')
    f.box(0,1.276,.215,5.177,.028,.335,'#858680')
    f.box(0,1.288,.119,5.181,.023,.074,'#dae0dc')
    g.flat(CX,49.076,4.966,.776,1.266,'#6d6d69')
    for z in np.arange(48.77,49.438,.108):
        g.flat(CX,z,4.915,.018,1.271,'#484c4d')
    # Shown open only as photographed. Four actual rotated leaves replace
    # the old single opaque blocker and all of its superposed panels.
    for k in (-1,1):
        for i in (0,1):
            pivot=k*(.112 if i==0 else 2.496)
            a=1.426 if i==0 else 1.493
            sign=k*(1 if i==0 else -1)
            def pos(u,h,d=0):
                return f.point(pivot+sign*(u*cos(a)-d*sin(a)),h,.176+u*sin(a)+d*cos(a))
            for v in (.015,1.174):
                g.beam(pos(v,1.287),pos(v,4.027),.058,.055,AL)
            for y,d in ((1.343,.103),(4.003,.063)):
                g.beam(pos(.032,y),pos(1.152,y),.058,d,AL)
            g.quad(pos(.038,1.394),pos(.038,3.978),pos(1.159,3.978),pos(1.159,1.394),GLASS)
            g.quad(pos(.031,2.46,.008),pos(.031,2.602,.008),
                   pos(1.159,2.602,.008),pos(1.159,2.46,.008),INK)
            g.pipe(pos(1.028,1.934,.095),pos(1.028,2.929,.095),.023,AL,7)
            for y in (2.057,2.809):
                g.pipe(pos(1.028,y,-.007),pos(1.028,y,.085),.021,AL,6)
        f.box(k*.06,2.676,.154,.089,2.806,.157,AL)
    f.box(0,4.075,.168,5.182,.073,.213,AL)
    f.box(0,4.408,-.11,5.241,.54,.043,'#87a2a4')
    f.box(0,4.316,.121,.088,.431,.091,SILVER)
    # The short cantilever and trilingual raised lettering are retained.
    f.box(0,4.569,-.465,28.617,.322,1.017,'#c8cdce')
    f.box(0,4.391,-.289,28.509,.041,.726,'#68797a')
    for k in (-1,1):
        # Seven bays flank the door. The two nearest ones have a short
        # upper vent, and the blue marker band stops at each vertical post.
        edges=np.linspace(2.647,14.094,8)
        for i,(a,b) in enumerate(zip(edges,edges[1:])):
            u=k*(a+b)/2
            w=b-a-.058
            col=('#769195','#bfcac5','#47636a','#48616a','#57747b','#435c66','#6c8586')[i]
            f.box(u,2.819,-.298,w+.048,3.186,.129,col)
            f.pane(u,2.81,-.044,w,3.118,GLASS)
            f.box(k*b,2.814,.021,.082,3.228,.205,AL)
            f.box(u,1.313,.036,w,.079,.124,'#909893')
            f.box(u,3.728,.061,w,.054,.088,AL)
            if i in (1,3,5):
                f.box(u,3.001,.038,w-.035,1.327,.033,'#52737c')
                f.box(u,3.665,.092,w-.064,.035,.079,'#26373a')
                f.box(u,2.342,.057,w,.053,.084,'#2d4043')
                for q in (-1,1):
                    f.box(u+q*(w/2-.047),3.005,.074,.031,1.341,.055,'#475858')
            if i<=4 or k<0:
                f.box(u,2.526,.082,w-.056,.145,.021,INK)
            else:
                f.box(u,2.535,.054,w,.058,.103,AL)
    for k in (-1,1):
        f.box(k*14.083,2.797,-2.141,.109,3.246,4.286,'#81969a')
        for j in (1,2):
            f.box(k*14.141,2.836,-1.427*j,.156,3.229,.079,AL)


def _upper(g,f):
    g.begin('hz-services-glass-corner')
    # The real entrance is flush with a multi-level curtain. Extend the
    # existing glass courses to the head of the entrance, keeping the old
    # building shell and the original terminal datum below the main canopy.
    a,b=-14.202,12.667
    r=(a+b)*.5
    w=b-a
    base,head=4.719,22.412
    f.box(r,(head+base)/2,-.497,w,head-base,.155,'#415e68')
    lines=np.linspace(a,b,19)
    for j,(l,h)in enumerate(zip(lines,lines[1:])):
        mid=(l+h)/2
        colors=('#899fa6','#849fa9','#8ea5ab','#849da4','#8faab0','#9db3b8')
        # Bronze-tinted horizontal bands are behind the fine silver grille.
        for i,(lo,hi)in enumerate(zip((4.726,9.1625,13.575,17.9875),(9.1625,13.575,17.9875,22.412))):
            tint=colors[(j//3+i)%len(colors)]
            f.pane(mid,(lo+hi)/2,-.263,h-l-.017,hi-lo-.022,tint)
            f.pane(mid,(lo+hi)/2,-.091,h-l-.051,hi-lo-.055,GLASS)
            if i>0:
                f.pane(mid,lo+.431,-.244,h-l-.025,.818,'#9bafb1')
        f.box(mid,4.779,-.252,h-l-.081,.112,.531,'#6a7777')
        # Pale horizontal bands at the height of the canopy reflection.
        for q in range(5):
            y=6.235+.317*q
            f.pane(mid,y,-.226,h-l-.041,.073+.014*q,'#a7baba')
        if j<6:
            for q in range(2):
                f.pane(mid,6.46+.414*q,-.203,h-l-.076,.021,'#758f95')
    for u in lines:
        f.box(u,(base+head)/2,.024,.077,head-base,.221,AL)
    for y in (8.02,9.1625,13.575,17.9875,22.412):
        f.box(r,y,.021,w+.102,.091,.133,AL)
    for y in (9.188,13.599,17.999):
        f.box(r,y+.121,-.132,w+.011,.219,.089,'#909e9e')
    # Two visible pairs of top-hung vents, one pair in each upper course.
    # The top pivots remain on the glass; a short lower lip tilts outward.
    for i,pair in enumerate(((4,7),(9,12))):
        for idx in pair:
            u,v=lines[idx]+.135,lines[idx+1]-.131
            Y=10.804+i*4.4125
            y=Y-.884
            def p(x,y0):return f.point(x,y0,.053+(Y-y0)*.269)
            f.box((u+v)/2,y+.376,.008,v-u+.051,1.057,.086,'#293c41')
            g.quad(p(u,y),p(v,y),p(v,Y),p(u,Y),'#93a5a9')
            for a0,b0 in ((p(u,y),p(u,Y)),(p(v,y),p(v,Y)),
                          (p(u,y),p(v,y)),(p(u,Y),p(v,Y))):
                g.beam(a0,b0,.058,.067,AL)
    # Warm stone return, top fascia and side reveals. No internal floors.
    for x in (-14.147,14.036):
        f.box(x,13.641,-2.354,.167,17.955,4.435,'#8399a1')
        for d in (.203,1.546,3.011,4.428):
            f.box(x,13.599,-d,.224,18.011,.08,AL)
        for y in (9.1625,13.575,17.9875):
            f.box(x,y,-2.169,.193,.098,4.371,SILVER)
    f.box(.257,23.065,-2.284,29.638,1.29,4.639,'#ceb38b')
    f.box(.294,23.725,-2.312,29.857,.089,4.907,'#c5c5bb')
    f.box(13.968,13.564,-.136,2.534,17.685,.378,'#d0b58e')
    f.box(14.681,2.8,-.381,1.104,3.341,.642,'#b8b9b5')
    for y in np.arange(5.639,22.42,1.208):
        f.box(13.978,y,.067,2.508,.018,.035,'#b29977')
    for u in np.linspace(-13.12,13.62,13):
        f.box(u,23.071,.041,.021,1.279,.022,'#a99171')


def _return(g):
    g.begin('hz-services-side-door')
    # Short side return at right angles to the main entrance, as seen
    # looking towards the west end of the canopy from the road.
    f=_Face(g,-49.634,47.137,2)
    f.box(0,3.021,-1.438,5.323,3.574,2.664,'#70909c')
    f.box(0,.804,-1.447,5.318,1.037,2.696,'#adaba1')
    f.box(0,4.981,-1.298,5.542,.632,3.018,'#b8b3a9')
    f.box(0,4.609,-1.333,5.453,.141,2.835,'#696b68')
    for i in range(5):
        u=-2.128+i*1.064
        f.box(u,2.932,-.054,1.04,3.091,.068,'#52717d')
        f.pane(u,2.704,.005,1.026,2.554,'#a5babc')
        if i!=2:f.box(u,2.532,.016,1.041,.127,.014,INK)
        f.box(u-.528,2.97,.041,.071,3.231,.121,AL)
        f.box(u,3.984,.039,1.024,.069,.106,AL)
        f.box(u,1.393,.039,1.028,.067,.093,SILVER)
    f.box(0,2.647,.081,1.931,2.614,.049,'#a9bfc2')
    for side in (-1,1):
        f.box(side*.956,2.674,.122,.06,2.692,.099,AL)
        f.box(side*.094,2.467,.188,.038,.628,.091,'#6e7473')
    f.box(0,2.664,.12,.046,2.618,.094,SILVER)
    f.box(0,3.995,.138,1.968,.078,.103,SILVER)
    f.box(-.175,1.24,.46,2.592,.22,.994,'#c3bfb1')
    f.box(-.169,1.128,.869,2.813,.156,.659,'#b3afa1')
    # Glass parapet along the roof of the return.
    f.pane(0,5.794,.153,5.369,1.04,GLASS)
    f.box(0,6.318,.144,5.415,.045,.062,'#887f76')
    for u in np.linspace(-2.685,2.685,5):
        f.box(u,5.776,.153,.035,1.065,.043,SILVER)
    for t in (-1,1):
        f.box(t*2.668,3.001,-1.409,.12,3.419,2.891,'#879a9c')
    r=_Face(g,-51.007,44.404,-1)
    for i in (-1,1):
        r.box(i*.653,2.706,.026,1.269,2.527,.034,'#a6bec4')
        r.box(i*.653,4.225,.029,1.249,.427,.031,'#57717a')
        r.box(i*.653,2.511,.053,1.232,.127,.026,INK)
    for i in (-1,0,1):
        r.box(i*1.306,2.893,.047,.058,3.281,.077,SILVER)
    r.pane(0,5.796,.029,2.845,1.05,GLASS)
    r.box(0,6.315,.039,2.859,.046,.074,'#837970')
    r.box(-1.37,5.757,.021,.036,1.101,.048,SILVER)


def build(s):
    if s.key!='hangzhou':return []
    n=_retire(s)
    _forecourt(s.static)
    f=_Face(s.static,CX,FRONT,-1)
    _lower(s.static,f)
    _upper(s.static,f)
    _return(s.static)
    s.notes.append(dict(section='Hangzhou | C3 public entrance',evidence=FILE,
        retired=n,remainingLabels='三语题字和雨棚沿用原位。',
        note='去除挡住入口的旧玻璃、栏板和两套叠放台阶，补连续铺地、两侧草地、外开玻璃门、蓝色防撞条和侧门。'))
    return shots(FILE,[
        ('C3','entry',[-35.912,3.644,49.538],[-35.419,2.713,35.828],51,1.64),
        ('C3','court',[-35.925,1.669,48.615],[-32.149,3.447,36.295],46,1.62),
        ('C3','pairs',[-35.987,3.596,49.491],[-37.982,2.667,41.938],45,1.51),
        ('C3','glass',[-39.401,7.998,49.737],[-32.241,3.017,32.881],58,1.62),
        ('C3','return',[-45.195,2.927,48.728],[-35.413,2.529,37.93],47,1.65)])


def catalog(byid,add,ref,pose):
    b=byid['C3']
    text='按服务大厅全景接平两片草地间的铺地，重建并排的外开玻璃门、薄雨棚上方的连续幕墙和西侧短翼。'
    b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
             facade='师生服务大厅三语题字位于短檐上方。门边有蓝色防撞条，草坪让开通往入口的浅色铺地，西侧另有一扇门。',
             limits=b.get('limits','')+'檐边位置和三语字沿用原模型。门扇呈全景中打开的样子。侧翼深度、上层窗扇和地面坡度按图估计。')
    b['aliases']=list(dict.fromkeys(['服务大厅北门','师生服务大厅门前草坪','教学一号楼北门',*b.get('aliases',[])]))
