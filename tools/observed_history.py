"""Hall 9, Xueyuan Road. Reconstruct the exterior and visible atrium.
The three matching roof traces and the school's exterior and interior photographs
are indexed in evidence/observed-history.json. Coordinates are local estimates.
"""
from math import pi,cos,sin,atan2,hypot
import os
import numpy as np
from shapely import Polygon,union_all
from sitekit import ROOT,read,tri,parts,rect,td_signs
from observed_mesh import within,screen,curve,ringwalls
from site_entrance_paths import tile,bed

DATA=ROOT/'evidence/observed-history.json'
KAI=os.environ.get('CAMPUS_MOTTO_FONT','C:/Windows/Fonts/STXINGKA.TTF')
L,R,F=222.20,258.14,-25.
P,Q=235.04,251.41
SILL=0.428
TOP=20.58
BRICK='shaw:#b95a46'
REVEAL='shaw:#793d34'
FRAME='#9e8971'
GILT='hall:#ffd785'
GLASS='museumglass:#47727a'
SOFFIT='#c2a986'
LIT='hall:#f4f1e8'
CONCRETE='#bbb7ab'
CX=238.34
MZ=-47.58
W,E=229.38,247.30
N,S=-47.85,-36.29
PLAN=[(216.83,-65.83),(258.11,-65.83),(258.11,-48.55),(253.86,-48.55),
      (253.86,-45.32),*curve(255.42,-43.35,2.09,1.97,-pi/2,pi/2,12),
      (253.86,-41.38),(253.86,-36.98),(R,-36.98),(R,F),(L,F),(L,-36.63),
      (218.78,-36.63),(218.78,-46.77),(216.83,-46.77)]
FRONT_Y=(2.115,5.867,9.609,13.407,17.235)
FRONT_X=np.linspace(224.179,256.206,12)

def erase(site):
    # All selected triangles are in the old hand-modelled Hall 9. In particular
    # retain the neighbouring north-south street, its paint and all the hedges.
    region=(216.7,-62.31,261.28,-23.24)
    def block(m,v,a,b,c):
        return within(a,b,region)
    tag='G109 | archive shell and misplaced roof'
    site.edit({59,60,61},block,tag)
    counts={q['mat']:q['removed']for q in site.strip if q['tag']==tag}
    assert counts=={59:5348,60:750,61:2},counts
    return counts

def face(g,shape,z,col):
    for patch in parts(shape):
        pts,ids=tri(patch)
        g.raw(np.c_[pts,np.full(len(pts),z)],ids,col)

def xy(g,x,y,X,Y,z,col):
    screen(g,(x,z),(X,z),y,Y,col)

def line(g,a,b,base,top,col):
    # Vertical faces for long walls. The lower and upper ends stay open.
    screen(g,a,b,base,top,col)

def cornice(g,a,b,y,w,h,color):
    # End each short rail just inside the mullion. Coincident end caps
    # on adjoining panels would otherwise draw the same two triangles twice.
    dx,dz=b[0]-a[0],b[1]-a[1]
    t=.0018/hypot(dx,dz)
    g.beam((a[0]+dx*t,y,a[1]+dz*t),(b[0]-dx*t,y,b[1]-dz*t),w,h,color)

def ring(g,coords,y,w,h,c):
    for a,b in zip(coords,coords[1:]+coords[:1]):cornice(g,a,b,y,w,h,c)

def box(g,a,b,h,H,z,Z,c):
    assert b>a and H>h and Z>z
    g.box((a+b)/2,(h+H)/2,(z+Z)/2,b-a,H-h,Z-z,c)

def _window(g,x,y,col,open_sash=False):
    # An actual 26 cm reveal, with a dark head, return panels and a sill.
    a,b=x-.803,x+.803
    v,u=y-.841,y+.841
    z=F-.274
    for t in (a,b):line(g,(t,z),(t,F),v,u,REVEAL)
    g.tile((a,z,b,F),u,'#73392f')
    g.tile((a,z,b,F),v,'#b16d58')
    xy(g,a,v,b,u,z,col)
    for xx in (a+.027,b-.027):
        g.box(xx,y,z+.028,.054,1.661,.052,FRAME)
    for yy in (u-.024,y+.229,v+.035):
        g.box(x,yy,z+.041,1.487,.067,.076,FRAME)
    dx=x+(-.207 if x<CX else .207)
    g.box(dx,y-.313,z+.039,.051,.982,.073,FRAME)
    g.box(x,v-.012,F-.106,1.663,.038,.367,'#a15a45')
    if open_sash:
        g.quad((a,y+.199,z+.08),(b,y+.199,z+.08),(b,y-.79,F+.186),(a,y-.79,F+.186),'pane:#8aadb4')
        for xx in (a,b,dx):g.beam((xx,y+.19,z+.112),(xx,y-.79,F+.205),.052,.047,FRAME)
        g.box(x,y-.79,F+.219,1.66,.049,.067,FRAME)

def south(g):
    g.begin('Hall 9 | 44 south windows and the original sign')
    cuts=[rect(P,-.1,Q,6.768),rect(L-.1,-.1,P,2.873)]
    bays=[]
    for floor,y in enumerate(FRONT_Y):
        for i,x in enumerate(FRONT_X):
            if (floor==0 and i<10)or(floor==1 and 4<=i<=9):continue
            cuts.append(rect(x-.803,y-.841,x+.803,y+.841))
            bays.append((x,y,i,floor))
    assert len(bays)==44
    face(g,rect(L,.034,R,TOP).difference(union_all(cuts)),F,BRICK)
    palette=['pane:#2d474d','pane:#3a5660','pane:#47677a','pane:#55788e','pane:#5a8598']
    for x,y,i,floor in bays:
        _window(g,x,y,palette[floor],floor==0 and i==10)
    # Separate cast letters, on the same centreline as the whole facade.
    for x,c in zip([235.87,238.03,240.20,242.39,244.55],'逸夫科学馆'):
        for dx,dy,z,col in [(.033,-.045,.065,'#743829'),(0.,0.,.126,GILT)]:
            td_signs.text(g,c,(x+dx,7.713+dy,F+z),1.43,col,'south',KAI)
    g.box((L+R)/2,TOP-.033,F-.114,R-L,.072,.259,'#ae6450')

def grid(g,coords,y,Y,levels,colour=FRAME,glass=GLASS,width=.06,posts=slice(None)):
    # Vertical mullions, horizontal rails and individual glazing fields.
    for x,z in coords[posts]:g.box(x,(y+Y)/2,z,width,Y-y,width,colour)
    for a,b in zip(coords,coords[1:]):
        line(g,a,b,y+.028,Y-.027,glass)
        for h in [y+.028,*levels,Y-.028]:cornice(g,a,b,h,width+.02,.059,colour)

def downlight(g,x,z,y,r):
    g.post(x,z,y-.049,y-.004,r+.034,'#b69f82',10)
    g.disk(x,z,r,y-.052,'lamp:#fff6d3',12)

def lobby(g):
    g.begin('Hall 9 | bronze soffits and curved west curtain')
    # West glazing makes the actual corner. The glazed strip above the doors
    # is recessed, and only the right-hand portion carries a sloping canopy.
    g.tile((L,-36.54,P+.018,F),2.855,SOFFIT)
    for u in np.arange(L+.51,P,1.43):g.flat(u,-30.7,.018,11.4,2.846,'#887260')
    for v in np.arange(-35.48,-25.,1.242):g.flat((L+P)/2,v,P-L,.019,2.845,'#89715e')
    for x in (224.09,227.61,231.16,234.46):downlight(g,x,-25.754,2.842,.077)
    arc=[(223.52,-36.64),(223.52,-34.98),(223.52,-33.47),(223.52,-31.923),
         *curve(227.33,-30.46,3.81,3.99,pi,pi/2,10),
         *[(x,-26.47) for x in np.linspace(228.61,235.048,6)]]
    grid(g,arc,.427,2.845,[1.037],colour='#9c876c',width=.058)
    for a,b in zip(arc,arc[1:]):cornice(g,a,b,.483,.127,.128,'#685e50')
    # Deep two-storey reveal and top cornice. The left bay opens under a
    # lower canopy. No opaque rear wall is placed behind the entrance doors.
    line(g,(P,-29.733),(P,F),2.872,6.768,REVEAL)
    line(g,(Q,-29.79),(Q,F),.269,6.768,REVEAL)
    g.tile((P,-29.784,Q,F),6.766,SOFFIT)
    for x in np.linspace(P+.36,Q-.36,13):g.flat(x,-27.40,.022,4.768,6.755,'#7c6b59')
    for z in np.linspace(-29.19,-25.59,4):g.flat((P+Q)/2,z,Q-P,.021,6.751,'#7b6856')
    for x in np.linspace(P+1.42,Q-1.42,6):
        for z in (-26.035,-28.501):downlight(g,x,z,6.748,.108)
    curtain=[(x,-29.465)for x in np.linspace(P,250.615,18)]
    grid(g,curtain,2.711,6.758,[4.201,5.013,5.863],colour='#8d7c63',glass=GLASS,width=.054)
    grid(g,[(250.615,-29.465),(Q,-29.035)],.428,6.756,[1.23,2.735,4.201,5.013,5.863])
    g.box(243.03,2.723,-29.409,16.117,.113,.212,'#90795a')
    back=[(P,-26.467),(P,-27.542),(P,-28.467)]
    grid(g,back,.427,2.796,[1.191])
    grid(g,[(x,-28.467)for x in np.linspace(P,239.46,6)],.424,2.783,[.662],colour='#7e6e5d',glass=GLASS)
    grid(g,[(239.46,-28.467),(239.46,-29.464)],.426,2.783,[1.177],posts=slice(1,None))
    g.tile((P,-29.466,239.461,-28.467),2.789,SOFFIT)
    g.box(237.12,2.551,-28.381,3.543,.143,.208,'#493e36')
    g.post(239.864,-29.94,.428,3.101,.389,'hall:#d1d4ca',16)
    frame='#937b5b'
    for a,b in [(239.46,241.207),(243.044,245.80)]:
        grid(g,[(x,-29.462)for x in np.linspace(a,b,3 if a<240 else 4)],.427,2.701,[1.193],colour=frame)
    # Two central brass-framed leaves and paired pull handles.
    for i in range(2):
        x=241.207+.459+i*.918
        xy(g,x-.451,.428,x+.451,2.695,-29.343,GLASS)
        for dx in (-.43,.43):g.box(x+dx,1.565,-29.346,.056,2.264,.083,frame)
        for h in (.479,2.665):g.box(x,h,-29.337,.803,.078,.088,frame)
        u=x+(.322 if i==0 else -.322)
        g.post(u,-29.214,1.132,1.932,.022,'glint:#e7c595',8)
        for h in (1.231,1.823):
            g.pipe((u,h,-29.339),(u,h,-29.214),.016,'steel:#bea782',6)
    # Eastern vestibule. Each translucent roof lite slopes toward the plaza.
    path=[(x,-28.384)for x in np.linspace(245.765,250.66,7)]
    grid(g,path,.428,2.502,[1.345],colour=frame,glass=GLASS)
    for x in (245.762,250.643):
        grid(g,[(x,-29.467),(x,-28.388)],.428,2.493,[1.345],colour=frame)
    for (a,z),(b,_) in zip(path,path[1:]):
        g.quad((a,2.81,-29.493),(a,2.436,z-.018),(b,2.436,z-.018),(b,2.81,-29.493),'cover:#8badb2')
    for x,z in path:
        g.beam((x,2.817,-29.476),(x,2.456,z-.063),.055,.062,'steel:#b1ac9e')
    g.box(248.21,2.453,-28.362,4.983,.078,.152,'steel:#c0b39d')

def west_and_north(g):
    g.begin('Hall 9 | setbacks, side walls and inset vents')
    # Profiles along the north and side walls are inferred where the
    # official photos are obscured. Avoid a continuous band around corners.
    def row(a,b,y,count):
        x,z=a;X,Z=b
        ux,uz=X-x,Z-z
        length=hypot(ux,uz);ux/=length;uz/=length
        def p(t,d):return (x+ux*t+uz*d,z+uz*t-ux*d)
        for i in range(count):
            pos=length*(i+.5)/count;w=min(.805,length/count*.293)
            A,B=p(pos-w,.025),p(pos+w,.025)
            line(g,A,B,y-.81,y+.817,'pane:#455f70')
            for t in (pos-w,pos+.172,pos+w):
                xx,zz=p(t,.058)
                g.box(xx,y,zz,.051,1.636,.049,'#8e8072')
            for h in (y-.8,y+.251):cornice(g,p(pos-w,.079),p(pos+w,.079),h,.066,.044,FRAME)
            cornice(g,p(pos-w-.032,.084),p(pos+w+.032,.084),y+.812,.155,.115,'#72362c')
    segments=[
       ((L,F),(L,-36.63),2.856,TOP,4),
       ((L,-36.63),(218.78,-36.63),.02,TOP,1),
       ((218.78,-36.63),(218.78,-46.77),.02,20.66,3),
       ((218.78,-46.77),(216.83,-46.77),.02,20.66,0),
       ((216.83,-46.77),(216.83,-65.83),.02,20.87,6),
       ((216.83,-65.83),(258.11,-65.83),.02,20.87,14),
       ((258.11,-65.83),(258.11,-48.55),.02,17.59,5),
       ((258.11,-48.55),(253.86,-48.55),.02,17.59,1),
       ((253.86,-48.55),(253.86,-45.32),.015,20.852,1),
       ((253.86,-41.38),(253.86,-36.98),.015,20.852,1),
       ((253.86,-36.98),(R,-36.98),.055,TOP,1),
       ((R,-36.98),(R,F),.035,TOP,4)]
    for a,b,lo,hi,n in segments:
        line(g,a,b,lo,hi,BRICK)
        if not n:continue
        for y in FRONT_Y:
            if y-.84<=lo or y+.84>=hi:continue
            row(a,b,y,n)
        cornice(g,a,b,hi-.032,.134,.095,'#a76d52')
    coords=PLAN[4:19]
    for a,b in zip(coords,coords[1:]):
        line(g,a,b,.031,20.852,REVEAL)
        for y in [3.626,7.381,11.12,14.949,18.362,20.798]:
            cornice(g,a,b,y,.13,.1,'#b26046')

def atrium_roof(g):
    g.begin('Hall 9 | barrel skylight and stepped roofs')
    # Long edges run east-west. A raised north roof partially shades the well.
    cap=Polygon(PLAN)
    opening=rect(W,N,E,S)
    assert cap.is_valid and cap.contains(opening)
    south=cap.intersection(rect(214,S,261,-22.84))
    west=rect(216.823,-65.844,227.814,-47.001).difference(rect(223.15,-65.94,227.89,-64.52))
    north=rect(228.01,-65.856,253.974,-48.608)
    plant=rect(254.318,-63.383,257.316,-55.821)
    core=rect(219.514,-46.125,227.791,-38.059)
    pocket=rect(222.253,-44.988,226.907,-39.358)
    east=cap.intersection(rect(253.974,-65.83,258.11,-48.55))
    middle=cap.difference(union_all([south,opening,east,west,north,core]))
    g.poly(middle,19.945,'#ada695',.52)
    g.poly(south,TOP-.071,'#c6c1af',.427)
    g.poly(east,17.535,'#b7b1a4',.536)
    # A complete low deck closes the slots between neighbouring level changes.
    g.poly(cap.difference(opening),17.319,'#b6b1a4')
    for p,h,base,color in [(west,20.887,19.558,'#bdb6a4'),(north,22.338,19.751,'#c6c1af'),
                         (plant,18.91,17.52,'#b0aa9d'),(core,20.961,19.902,'#a59984')]:
        g.poly(p,h,color,h-base)
        ring(g,list(p.exterior.coords)[:-1],h+.119,.147,.289,'#afa698')
    g.poly(pocket,21.026,'#7a766b')
    ring(g,list(pocket.exterior.coords)[:-1],21.257,.178,.578,'#c1baad')
    for z in (-62.23,-60.26,-58.28,-56.84):
        g.box(255.43,19.088,z,1.763,.29,.784,'#9c9b8e')
        for x in np.arange(254.789,256.17,.216):
            g.flat(x,z,.098,.619,19.241,'#676a60')
    for x in (224.726,229.9,235.02,240.086,245.094,250.18,255.203):
        g.flat(x,-30.67,.025,11.171,TOP-.059,'#aba796')
    for z in (-28.125,-30.848,-33.652):
        g.flat(240.212,z,35.497,.032,TOP-.055,'#aba796')
    # This low sill separates the old flat roof and the glass without a
    # second opaque face under the atrium. Vertical glass slopes into the cap.
    ring(g,[(W,N),(E,N),(E,S),(W,S)],20.104,.286,1.574,'#c2bbaf')
    def section(t):return 20.949+1.894*4*t*(1-t)
    def point(x,t):return x,section(t),N+t*(S-N)
    def elbow(a,b,width,depth,col):g.beam(a,b,width,depth,col)
    for j in range(16):
        lo,hi=j/16,(j+1)/16
        g.quad(point(W,lo),point(W,hi),point(E,hi),point(E,lo),'skylight:#a7c6cf')
        for x in (W-.021,E+.021):
            line(g,(x,N+lo*(S-N)),(x,N+hi*(S-N)),19.74,20.958,LIT)
            g.quad((x,20.95,N+lo*(S-N)),point(x,lo),point(x,hi),(x,20.95,N+hi*(S-N)),LIT)
        for x in np.linspace(W,E,11):
            elbow(point(x,lo),point(x,hi),.102,.156,'hall:#c1c8c5')
    for j in range(0,17,2):
        a=point(W-.04,j/16);b=point(E+.04,j/16)
        elbow(a,b,.092,.112,'hall:#c0caca')
    # Corner vent panes visible from within, hinges follow the curved surface.
    for x in (W+2.54,E-2.54):
        for j in (2,14):
            a,y,z=point(x,j/16)
            g.beam((a-.516,y-.116,z),(a+.516,y-.116,z),.231,.049,'#465a60')

def rail(g,a,b,y):
    for X,Z in np.linspace(a,b,1+max(1,round(hypot(b[0]-a[0],b[1]-a[1])/1.684))):
        g.box(X,y+.5,Z,.031,1.01,.04,'#4e5651')
    for h in (.501,.99):cornice(g,a,b,y+h,.057,.046,'#484c49')

def hall(g):
    g.begin('Hall 9 | four galleries, curved balconies and entry lights')
    # Main patch and two corridors. Exterior estimates do not imply an indoor route.
    g.tile((218.811,-49.02,253.679,-29.411),.406,'marble:#97968f')
    g.tile((223.503,-36.87,235.035,-26.512),.411,'marble:#94928b')
    red=(229.11,-47.954,247.67,-36.637)
    g.tile(red,.424,'marble:#b54432')
    g.border(CX,-42.31,18.628,11.373,.429,.112,'hall:#8c3b2d')
    xy(g,218.85,.07,253.759,19.91,-48.68,LIT)
    for side in (-1,1):
        x=CX+side*9.56
        line(g,(x,-48.68),(x,-36.761),.412,19.397,'hall:#8d8b80')
        for y in FRONT_Y:
            g.box(x-side*.054,y,-42.54,.062,2.957,9.816,'hall:#756e65')
            for z in (-45.693,-42.597,-39.02):
                g.box(x-side*.098,y,z,.049,2.733,.475,'hall:#cdc8bb')
        # Four stacked gallery edges. The west side includes a half-round bay.
        for j,y in enumerate([4.394,8.181,11.965,15.749]):
            a=CX+side*8.275
            x1,x2=sorted([x,a])
            g.box((x+a)/2,y-.528,-42.58,x2-x1,1.093,11.782,LIT)
            rail(g,(a,-48.442),(a,-36.70),y)
            if side<0:
                section=curve(a+.025,-42.354,1.57,1.71,-pi/2,pi/2,14)
                g.poly(Polygon(section),y+.053,'hall:#e5dfd4',1.144)
                for p,q in zip(section,section[1:]):
                    cornice(g,p,q,y+.914,.063,.056,'#474e50')
                for xp,zp in section[::2]:g.post(xp,zp,y+.02,y+.927,.022,'#494d4f',5)
            else:
                for z in (-47.614,-43.251,-38.127):g.box(a+.251,y+1.396,z,.514,2.688,.428,LIT)
            # Small alternating leaf sprays break up the continuous fascia.
            for k in range(16):
                z=-47.976+.701*k
                xx=a-side*.182
                if side<0 and abs(z+42.354)<1.75:
                    xx+=1.57*(max(0,1-((z+42.354)/1.75)**2)**.5)
                g.orb(xx,y+.094,z,.174,.169,.441,'#557937',6,3)
                for d in (0.,.27):
                    ln=.191+.532*(.5+.5*sin(21*z+2*y+d*14))
                    g.orb(xx-.023*side,y+.09-ln*.473,z+d,.07,ln*.52,.089,
                          '#607c3d'if k%3 else'#6c8a4e',5,3)
        # Dark square openings, one on each side of the relief.
        for y in [5.89,9.62,13.415,17.233]:
            xp=CX+side*6.962
            xy(g,xp-.842,y-.74,xp+.842,y+.74,-48.594,'pane:#47606a')
            g.box(xp,y+.763,-48.563,1.81,.048,.119,'#555d59')
        for z in (-44.42,-40.371,-36.898):
            g.post(x,z,.419,3.565,.372,'hall:#afafa8',14)
    # Transverse gallery wall under the south roof.
    xy(g,226.812,3.812,250.108,19.914,-36.324,'hall:#dedbd3')
    for x in np.linspace(231.527,245.234,5):
        for y in (5.948,9.747,13.43,17.16):
            xy(g,x-.918,y-1.096,x+.918,y+1.016,-36.395,'pane:#566977')
            g.box(x,y-1.137,-36.492,2.004,.103,.288,LIT)
    g.tile((223.39,-36.589,251.29,-29.343),3.819,LIT)
    box(g,219.698,227.191,.213,18.91,-38.716,-37.69,'hall:#b3a892')
    box(g,249.314,252.131,.27,19.84,-38.723,-37.301,'hall:#a49b8c')
    for x in (229.683,235.551,241.437,247.262):
        g.post(x,-36.765,.419,3.836,.345,'hall:#bcbdb9',16)
        g.post(x,-36.765,.418,.522,.366,'#68635f',16)
        for z in (-31.854,-34.927):
            g.post(x,z,3.713,3.814,.88,'hall:#c4c2bb',18)
            g.disk(x,z,.728,3.707,'lamp:#fff6e5',20)
    # Stone paving, the translucent entrance air lock and the inward pair
    # of entrance rails can all be seen from the ground-floor photograph.
    for x in (240.217,244.023):
        grid(g,[(x,-29.376),(x,-28.469)],.431,2.736,[1.195],colour='#8e7658',posts=slice(None,1))
    grid(g,[(240.217,-31.481),(241.148,-31.481),(242.145,-31.481),(243.091,-31.481),(244.023,-31.481)],
         .421,2.85,[2.44],colour='#9b805a')
    for x in (240.217,244.023):
        grid(g,[(x,-31.481),(x,-30.39),(x,-29.376)],.424,2.856,[2.438],colour='#90734f',posts=slice(1,-1))
    g.tile((240.155,-31.492,244.101,-29.428),2.864,SOFFIT)
    for z in [-35.61,-32.274,-29.611]:
        g.flat(238.47,z,25.27,.132,.417,'marble:#646664')
    for x in (229.324,235.147,241.094,246.944):
        g.flat(x,-33.314,.129,6.467,.414,'marble:#666662')
    for x in (225.33,227.19,251.646):
        g.box(x,1.813,-34.069,.426,2.848,.429,'hall:#d9d2c0')

STONE='hall:#e1d4c2'
CREAM='hall:#eee2d0'
SHADE='hall:#bdac98'

def flag(g):
    w=7.91;h=2*w/3;u=w/30
    upper=19.34
    box(g,CX-w/2,CX+w/2,upper-h,upper,MZ+.082,MZ+.273,'hall:#c8212f')
    for a,b,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        turn=pi/2 if r==3 else atan2(b-5,5-a)
        points=[]
        for i in range(10):
            angle=turn+i*pi/5
            l=(1 if i%2==0 else .381966)*r*u
            points.append((CX+(a-15)*u+l*cos(angle),upper-b*u+l*sin(angle)))
        face(g,Polygon(points),MZ+.289,'hall:#ffdd41')

def crowd(g,x,foot,z,scale,kind,hand):
    # A stone frieze, not portraits. Flattened depth, two ranks on each side.
    def block(u,v,d,w,h,t,c):
        g.box(x+u*scale,foot+v*scale,z+d*scale,w*scale,h*scale,t*scale,c)
    def orb(u,v,d,w,h,t,c,n=7,m=4):
        g.orb(x+u*scale,foot+v*scale,z+d*scale,w*scale,h*scale,t*scale,c,n,m)
    def bar(a,b,r,c):
        p=lambda q:(x+q[0]*scale,foot+q[1]*scale,z+q[2]*scale)
        g.pipe(p(a),p(b),r*scale,c,6)
    for side in (-1,1):
        toe=side*(.099+.018*(kind%2))
        bar((toe,.071,.163),(side*.083,.926,.142),.083,STONE)
        orb(toe,.065,.188,.084,.069,.104,CREAM,6,3)
    orb(0,1.119,.119,.259,.435,.152,CREAM)
    block(0,.926,.102,.421,.367,.216,STONE)
    block(0,1.493,.12,.136,.131,.091,STONE)
    orb(.019*hand,1.658,.152,.117,.162,.107,CREAM)
    orb(.019*hand,1.766,.132,.128,.091,.093,STONE,6,3)
    orb(.047*hand,1.641,.253,.027,.035,.031,STONE,5,3)
    if kind%3==2:
        block(.017*hand,1.785,.172,.241,.069,.144,STONE)
    for side in (-1,1):
        bar((.177*side,1.382,.181),(.016*side,1.112,.276),.02,STONE)
        bar((.208*side,1.36,.12),(.28*side,1.065,.148),.066,STONE)
        lift=(kind%4==1 and side==hand)
        dest=(.057*side,1.089,.31)if lift else(.268*side,.812,.202)
        bar((.28*side,1.065,.148),dest,.063,CREAM)
        orb(*dest,.048,.093,.041,STONE,5,3)
        if lift:block(.055,1.04,.288,.242,.261,.039,STONE)

def relief(g):
    g.begin('Hall 9 | atrium frieze and flower border')
    # The central wall is framed by separate windows and four open galleries.
    box(g,CX-5.83,CX+5.83,1.05,19.571,-48.55,MZ,CREAM)
    for i in range(9):
        a=CX-5.82+i*1.295
        xy(g,a,1.381,a+1.288,19.497,MZ+.009,'hall:#e1d7c9'if i%3 else'hall:#e2d8c9')
    box(g,CX-6.153,CX+6.153,.422,1.503,MZ-.27,MZ+1.311,STONE)
    box(g,CX-6.251,CX+6.251,.423,.666,MZ+.121,MZ+1.483,'hall:#ad977b')
    for i,ch in enumerate('空天报国'):
        yc=12.917-i*1.947
        for dx,dy,z,col in [(.048,-.066,.047,'#906538'),(.021,-.032,.081,'#ba8039'),(0.,0.,.166,'hall:#d69126')]:
            td_signs.text(g,ch,(CX+dx,yc+dy,MZ+z),1.63,col,'south')
    flag(g)
    rng=np.random.default_rng(921)
    for hand in [-1,1]:
        x=CX+hand*3.427
        # Raised contour lines run behind the two groups of figures.
        for j in range(9):
            y=4.191+j*.845
            contour=[(CX+hand*(1.115+.527*k),y+.19*sin(.86*k+j)+.094*k) for k in range(10)]
            for k,(u,v) in enumerate(contour[:-1]):
                X,Y=contour[k+1]
                g.beam((u,v,MZ+.067),(X,Y,MZ+.071),.094,.116,STONE if j%2 else CREAM)
        for i in range(8):
            x0=CX+hand*(1.29+i*.622)
            crowd(g,x0,2.859+.54*rng.random(),MZ-.037,1.604+.281*rng.random(),i+3,hand)
        for i in range(5):
            x0=CX+hand*(1.563+i*.907)
            crowd(g,x0,1.62+.287*rng.random(),MZ+.287,1.651+.369*rng.random(),i,-hand)
        for j in range(14):
            u=CX+hand*(.37+j*.421)
            g.orb(u,1.475+.11*sin(j*2.87),MZ+.616,.654,.244+.316*rng.random(),.619,CREAM,7,3)
        for j in range(3):
            z=MZ+.213+j*.059
            if hand>0:
                # Three abstract flying silhouettes, in shallow relief.
                x0=x-.22+j*.36;y=10.428+j*1.334
                outline=[(-1.666,.319),(-.275,.083),(.266,.086),(.941,.41),(1.304,.342),(.668,.006),
                         (1.84,-.326),(.081,-.123),(-1.019,-.506),(-1.225,-.43),(-.693,-.03)]
                face(g,Polygon([(x0+u,y+v)for u,v in outline]),z,'hall:#c6b9a8')
            elif j!=2:
                h=(4.11,3.432)[j]
                u=CX-1.886-.762*j
                box(g,u-.198,u+.198,8.68,8.68+h,MZ+.108,z,CREAM)
                for v in np.arange(9.23,8.68+h-.064,.757):g.box(u,v,z+.041,.421,.075,.09,STONE)
                face(g,Polygon([(u-.193,8.68+h),(u,9.276+h),(u+.193,8.68+h)]),z,CREAM)
        # Potted trees either side of the stone plinth.
        x0=CX+hand*7.13
        g.post(x0,MZ+.814,.428,1.128,.381,'hall:#956442',10)
        for k in (-1,0,1):
            u=x0+hand*k*.511
            h=2.875+.413*(k==0)
            g.pipe((x0,.998,MZ+.813),(u,h,MZ+.821),.056,'#6e4930',6)
            for j in range(3):
                g.orb(u+.222*cos(j*2.09),h+.232*sin(2.09*j),MZ+.87+.096*j,.491,.346,.378,
                      '#548046' if j==1 else '#446633',7,3)
    for i,x in enumerate(np.linspace(CX-6.36,CX+6.36,53)):
        z=MZ+1.657
        g.post(x,z,.428,.698,.114,'hall:#944c2b',7)
        g.orb(x,.794,z,.206,.161,.246,'hall:#23532f',6,3)
        g.orb(x+.044,.924+.069*sin(i*5.21),z+.062,.086,.062,.081,'hall:#bb2e1f',5,3)

def approach(s):
    # Keep the three measured walking strips in the 2026 approach unobstructed.
    g=s.static
    g.begin('Hall 9 | granite approach and west forecourt')
    tile(g,(P-.23,-29.688,Q+.146,-24.689),.421,'#c3bfb2',1.089,1.002)
    tile(g,(L+.02,-36.441,P-.225,-24.711),.419,'#bdb9aa',1.084,1.016)
    tile(g,(231.603,-24.731,253.18,-10.743),.161,'#c1bcb1')
    # Continue the two low risers around the west return. No tall edge at the door.
    for y,n,zz in [(.253,1.201,-24.704),(.341,.569,-24.701)]:
        box(g,L-.061,Q+.422,.101,y,zz,zz+n,'walk:#b6af9e')
        g.flat((L+Q)/2+.183,zz+n-.053,Q-L+.481,.066,y+.007,'#e3dcc8')
    g.poly(rect(253.165,-24.724,255.27,-10.742),.15,'walk:#b5b29f',.311)
    g.poly(rect(214.463,-14.259,231.666,-10.749),.139,'walk:#b7b6aa',.337)
    g.poly(rect(229.109,-10.745,253.192,15.54),.144,'walk:#b8b9ae',.321)
    for x in [232.614,237.727,251.28]:g.flat(x,2.35,.297,26.167,.158,'#a3a398')
    for x in (234.236,250.426):
        g.flat(x,-17.927,.091,10.85,.178,'#838582')
        for z in np.arange(-23.18,-12.412,.456):g.flat(x,z,.109,.048,.183,'#aeb1a7')
    for z in (-22.25,-14.416):g.flat(242.483,z,20.57,.157,.176,'#a4a9a0')
    bed(s,(218.854,-20.646,230.679,-18.608))
    for x in np.arange(219.644,230.91,1.883):
        z=-19.67+.317*sin(x)
        for j in range(4):
            g.orb(x+.421*sin(4.37*j),1.13+.315*j,z+.348*cos(4.37*j),
                  1.379-j*.177,1.021-j*.115,1.043-j*.073,'hedge:#4b6d36'if j%2 else'hedge:#526f32',8,5)
    # A narrow path lamp stands just off the west edge of the plaza.
    x,z=230.945,-16.262
    g.post(x,z,.033,.542,.134,'#a6a89b',8)
    g.post(x,z,.531,3.191,.057,'#d3cfc2',9)
    g.post(x,z,3.206,3.612,.153,'#c7d1bd',10)
    g.post(x,z,3.162,3.23,.167,'#535f56',10)
    g.post(x,z,3.612,3.683,.286,'#69736b',10)
    s.protect(rect(231.484,-29.693,255.034,-10.676),'G109 doors',.79)
    s.protect(rect(229.008,-10.772,253.309,15.25),'G109 forecourt')
    s.protect(rect(214.301,-14.362,231.622,-10.617),'G109 crosswalk')

def lane(s):
    # The original ten-metre asphalt strip crossed the corner of the hall.
    # Clip just those horizontal faces. Keep its two remote ends intact.
    g=s.static
    g.begin('Hall 9 | pinch point between the two museums')
    boundary=Polygon([(251.71,-74.271),(257.322,-74.271),(259.856,-68.34),
                      (259.856,-23.21),(253.85,-15.76),(251.71,-15.76)])
    foot=Polygon(PLAN)
    cutwalk=foot.buffer(.01,quad_segs=3).union(rect(251.72,-25.01,253.478,-19.873))
    measured={}
    def clip(m,faces,low,high,mid):
        mask=(low[:,0]<260.4)&(high[:,0]>251.1)&(low[:,2]<-15.5)&(high[:,2]>-74.5)
        if m==15:
            return mask&(low[:,0]>258.95)&(high[:,0]<259.42)&(low[:,2]>-60.27)&(high[:,2]<-18.35)
        crop,col=(boundary,'road:#7c8383') if m==17 else (cutwalk,'walk:#cbcabd')
        change=np.zeros(len(mask),bool)
        for i in np.flatnonzero(mask & (high[:,1]-low[:,1]<.0001)):
            p=Polygon(faces[i][:,[0,2]])
            if p.area<.0001 or not p.intersects(crop):continue
            patch=p.difference(crop)
            if p.area-patch.area<.0001:continue
            change[i]=True
            g.poly(patch,float(mid[i,1]),col)
            measured[m]=measured.get(m,0.)+p.area-patch.area
        return change
    s.edit({8,15,17},clip,'Hall 9 | east lane')
    assert set(measured)=={8,17} and all(t>1 for t in measured.values()),measured
    strip=Polygon([(258.046,-66.94),(259.851,-68.34),(259.851,-23.21),
                   (254.51,-16.614),(253.16,-17.451),(253.16,-24.734),
                   (258.17,-24.734)])
    g.poly(strip,.153,'walk:#c4c2b6',.136)
    for a,b in [((259.841,-68.318),(259.841,-23.257)),((259.83,-23.213),(254.502,-16.649))]:
        cornice(g,a,b,.166,.126,.096,'#babbb2')
    for z in np.arange(-64.882,-26.042,1.357):
        g.flat(258.998,z,1.526,.022,.159,'#959891')
    for a,b in [((261.81,-61.24),(262.024,-58.23)),((262.024,-54.44),(262.024,-51.44)),
                ((262.024,-47.44),(262.024,-44.44)),((262.024,-40.44),(262.024,-37.44)),
                ((262.024,-33.44),(262.024,-30.44)),((262.024,-26.44),(262.024,-23.44)),
                ((261.37,-19.761),(259.69,-17.234))]:
        g.stroke(*a,*b,.121,.124,'#efe8d8')
    s.notes.append(dict(section='Hall 9 | lane',clippedSurface={k:round(a,3)for k,a in measured.items()},
                        evidence='evidence/observed-history.json'))

def build(s):
    if s.key!='xueyuan':return []
    counts=erase(s)
    g=s.static
    for fn in (south,lobby,west_and_north,atrium_roof,hall,relief):fn(g)
    approach(s)
    lane(s)
    data=read(DATA)
    s.notes.append(dict(section='Hall 9 | history museum',removed=counts,evidence='evidence/observed-history.json',
                        skylight=[W,N,E,S],frontBays=[2,6,12,12,12]))
    return [dict(id='G109',code='refine-obs-history-'+v['key'],title=v['title'],target=v['target'],eye=v['eye'],
                 fov=v['fov'],aspect=v['aspect'],description=v['description'],url=data['sources'][v['source']]['url'],
                 sourceTitle=data['sources'][v['source']]['title'])for v in data['views']]

def catalog(byid,add,ref,pose):
    b=byid['G109']
    ringcoords=[[round(x,4),round(z,4)]for x,z in PLAN]
    data=read(DATA)
    for name in ('exterior','opening','layout','official'):
        src=data['sources'][name]
        ident='XY.HALL9.'+name.upper()
        ref(ident,src['title'],src['url'],src['observation'],src['date'])
        b['sourceIds'].append(ident)
    b['aliases']=list(dict.fromkeys([*b['aliases'],'逸夫楼','校史馆','北航校史馆','学院路校史馆','第9馆','校史展',
        '北京航空航天大学校史馆','北航艺术馆','艺术馆','逸夫楼艺术馆','科技成果展','校史馆一层','空天报国主题雕塑']))
    b.update(bounds=[216.83,-65.83,R,F],foot=[dict(shell=ringcoords)],area=round(Polygon(PLAN).area,2),
             target=[240.2,9.016,-38.88],top=22.976,geometryUpdated=True,
             position='第九馆又称逸夫科学馆，在航空航天博物馆西侧。校史馆入口朝校园南路，五层设有艺术馆。',
             facade='砖红色铝板仿原先的面砖。上三层各十二个方窗，金字下方是两层高的凹廊。西端玻璃绕过转角，东端有斜玻璃雨棚。',
             roof='弧形天窗跨过中庭，南北屋面错层。南侧门廊可见暖色金属吊顶和小圆灯。',
             limits='天井造型、回廊与展陈参照开馆和改造照片。高度、侧墙、雕塑细节与树后位置按比例估算。近景只展示可辨认的局部。参观入口与开放范围以现场为准。')
    b['latestChange']='按校方正面照重排方窗与门廊，按四期影像重定位天窗，恢复可见的天井、回廊、门厅、圆形灯和花带。'
    front=next(n for n in b['near'] if n[3]['code']=='refine-obs-history-front')
    b.update(view=front[1:3],siteLens=dict(fov=front[3]['fov'],aspect=front[3]['aspect']))
