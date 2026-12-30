"""Three rows visible from the New Main Building looking across Weishi Garden.

The model represents silhouettes, repeated roof rings and screens only.
No equipment specification or concealed service arrangement is implied.
"""
from math import cos,sin,pi,tau
from shapely.geometry import box
from sitekit import ROOT,read
from sight_garden import tree

HEIGHT=.153
PITCH=2.246
# On the south side the two low covers interrupt the line of fans.
ROWS=[
    (252.71,[(349.825,2),(357.135,4),(366.811,4),(376.487,4)]),
    (261.22,[(349.825,2),(357.135,4),(366.811,4),(376.487,4)]),
    (268.95,[(350.973,3),(358.405,3),(377.714,3)])
]
SILVER='#b4b9ba'
EDGE='#989c9d'
DARK='#414950'
WARM='#d3cfbd'

def ring(g):
    # Hub, separated angled vanes, deep recess and rolled metal lip.
    g.disk(0.,0.,1.08,0.,'#2c343b',28)
    for i in range(8):
        a=tau*i/8
        def p(t,r,y):return [r*cos(a+t),y,r*sin(a+t)]
        g.quad(p(-.18,.171,.075),p(-.08,.91,.052),p(.251,.975,.076),p(.537,.225,.09),'#6d7777')
    g.post(0.,0.,.028,.168,.178,'#9d9f97',14)
    spans=[(1.011,.002),(1.011,.187),(1.094,.192),(1.084,.017)]
    for j in range(32):
        a,b=tau*j/32,tau*(j+1)/32
        def v(i,t):
            r,h=spans[i];return (r*cos(t),h,r*sin(t))
        for i,c in enumerate(('#4a5054',WARM,EDGE)):
            g.quad(v(i,a),v(i,b),v(i+1,b),v(i+1,a),c)
    # Side strap and central raised drive shield.
    for x in (-.316,.316):
        g.beam([x-.521,.209,-.866],[x+.521,.209,.866],.044,.046,EDGE)
    g.beam([-.625,.298,-.951],[.642,.298,.976],.327,.135,'#d0d1ca')
    g.beam([-.639,.375,-.966],[.373,.375,.561],.234,.024,SILVER)
    for k in (-1,1):g.post(.574*k,.917*k,.019,.291,.046,EDGE,7)

def group(site,x,z,n):
    g=site.static
    W=PITCH*n+.088
    for side in (-1,1):
        Z=z+side*1.406
        g.box(x,.342,Z,W+.302,.416,.393,'stone:#aba89f')
        g.box(x,.689,Z,W+.073,.199,.157,DARK)
        g.box(x,3.322,Z,W,.131,.117,EDGE)
        for y in (.872,1.16,3.102):
            g.box(x,y,Z+side*.229,W,.118,.087,SILVER)
        for j in range(n+1):
            X=x+PITCH*(j-n*.5)
            g.box(X,2.004,Z+side*.228,.108,2.711,.119,SILVER)
            g.box(X,.747,Z,.185,.403,.179,EDGE)
            if j%2==0:
                g.beam([X,.782,Z],[X,1.694,Z-side*1.19],.131,.113,EDGE)
        for y in (1.775,2.556):g.box(x,y,Z+side*.218,W,.029,.033,'#60707b')
        g.box(x,3.769,Z+side*.229,W,.052,.058,SILVER)
        for k in range(n):
            X=x+PITCH*(k-(n-1)/2)
            g.box(X,2.122,Z+side*.177,PITCH-.078,1.931,.055,'#263541')
            for t in range(1,8):
                g.box(X+(t-4)*.268,2.122,Z+side*.212,.018,1.922,.021,DARK)
        for j in range(n+1):
            g.box(x+(j-n/2)*PITCH,3.489,Z+side*.229,.052,.631,.056,EDGE)
        X=x+side*(W/2-.04)
        g.box(X,1.967,z,.103,2.196,3.052,'#909996')
        for i in range(-2,3):
            g.box(X+side*.062,1.976,z+i*.585,.061,2.223,.086,SILVER)
    g.box(x,2.041,z,W-.103,2.329,3.151,DARK)
    g.box(x,3.246,z,W,.14,3.465,SILVER)
    for i in range(n):
        X=x+PITCH*(i-(n-1)/2)
        site.place('Garden roof wheel',X,3.319,z,-.085)
    # Short returned end pieces and visible continuous line along the skirt.
    z0=z-1.946
    g.pipe([x-W/2+.217,.978,z0],[x+W/2-.217,.978,z0],.138,EDGE,9)
    for s in (-1,1):
        X=x+s*(W/2-.217)
        g.pipe([X,.983,z0],[X,.671,z0+.317],.119,EDGE,9)
        g.box(X,.502,z0+.31,.293,.688,.274,DARK)

def covers(g):
    g.box(366.082,1.669,268.985,5.416,3.127,4.94,'#949899')
    g.box(366.082,3.246,268.985,5.512,.109,4.99,'#65594a')
    for s in (-1,1):
        g.box(366.082+s*2.681,3.411,268.985,.124,.444,5.11,'#cbc7bd')
        g.box(366.082,3.414,268.985+s*2.466,5.491,.414,.114,'#c2c0b5')
    x,z=371.619,269.219
    g.box(x,1.228,z,3.449,2.217,4.765,'#a5a7a4')
    for sign in (-1,1):
        g.beam([x,2.639,z],[x+sign*1.914,2.305,z],5.087,.107,'#5189ad')
        for j in range(13):
            Z=z+(j-6)*.403
            g.beam([x,2.715,Z],[x+sign*1.917,2.375,Z],.045,.043,'#a6c8d3')
    g.box(x,2.71,z,.152,.108,5.112,'#7ba6be')

def border(g,x,z,X,Z,n):
    g.beam([x,1.99,z],[X,1.99,Z],.059,.078,SILVER)
    g.beam([x,.297,z],[X,.297,Z],.069,.066,EDGE)
    for i in range(6):g.beam([x,.544+i*.249,z],[X,.544+i*.249,Z],.015,.016,EDGE)
    for i in range(n):
        t=i/n
        g.box(x+(X-x)*t,1.09,z+(Z-z)*t,.084,1.866,.083,EDGE)
        for j in range(1,8):
            u=(i+j/8)/n
            g.box(x+(X-x)*u,1.143,z+(Z-z)*u,.016,1.69,.016,EDGE)

def build(site):
    g=site.static;g.begin('Weishi | three rows by the north edge')
    yard=box(346.181,248.861,382.722,272.462)
    site.protect(yard,'Weishi | outdoor boxes and pale border',.762)
    g.poly(yard,HEIGHT,'tile:#a19c95',.313)
    corners=list(yard.exterior.coords)
    for a,b in zip(corners,corners[1:]):border(g,*a,*b,14 if abs(a[0]-b[0])>25 else 9)
    site.kit('Garden roof wheel',ring)
    for z,row in ROWS:
        for x,n in row:group(site,x,z,n)
    covers(g)
    # Outer walk on the east side, ending at the existing park path.
    g.box(390.253,.015,265.482,1.991,.272,46.983,'walk:#afaaa0')
    site.protect(box(388.921,242.012,391.585,289.02),'Weishi | side walk',.391)
    for i,(x,z) in enumerate(((343.76,254.1),(343.15,263.35),(342.88,271.45),
                              (380.938,277.56),(365.557,275.609),(346.075,278.537))):
        tree(site,x,z,.811*i,.865+.181*sin(i),i%3,-.038)
    site.notes.append(dict(section='Garden rooftop circles',rows=[sum(n for x,n in r) for _,r in ROWS],
                           source='evidence/sight-fan.json'))
    return views()

def catalog(byid,add,ref,pose):
    b=byid['XY-WEISHI']
    b['aliases']=list(dict.fromkeys(b['aliases']+['唯实园北缘','唯实园北侧','新主楼南侧园景']))

def views():
    doc=read(ROOT/'evidence/sight-fan.json')
    return [dict(id=v['id'], code='refine-obs-sightfan-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
