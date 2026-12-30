"""Yuegang Pavilion. Single upturned blue tiled roof and painted eaves.

The roof and the steps sit on the same hexagon. The azimuth is estimated
from the path and the plaques. Dimensions are visual proportions, not a
conservation survey. See evidence/ground-pavilion.json.
"""
from math import sin,cos,pi,hypot,atan2
import numpy as np
from shapely.geometry import Polygon,LineString
from sitekit import ROOT,read
from refine_xy import Face
from walk_street import views

DATA=read(ROOT/'evidence/ground-pavilion.json')
CX,CZ=238.8,-320.4
R=2.185
HALF=pi/6
APOTHEM=R*cos(HALF)
DECK=2.128
EAVE=DECK+4.063
GOLD='#db9731'
TIP='#f1bd56'
SAPPHIRE='#246582'
VERMILION='#933e31'
CYAN='#278d97'
GREEN='#197668'
JADE='#34896d'
INK='#173657'
PALE='#c6c5ba'
STONE='stone:#b9ada0'


def centre(a,r=0):
    return CX+r*sin(a),CZ+r*cos(a)


def frame(g,a,r):
    return Face(g,*centre(a,r),sin(a),cos(a))


def hexagon(r):
    return Polygon([centre(j*pi/3,r)for j in range(6)])


def _cut(s):
    removed={0:0,59:0}
    def mask(mat,t,l,h,c):
        ok=(l[:,0]>233.79)&(h[:,0]<243.81)&(l[:,2]>-324.76)&(h[:,2]<-316.05)
        if mat==0:
            # Six square shafts, the old triangular fan and no other column.
            ok&=(l[:,1]>-.005)&(h[:,1]<5.006)
        else:ok&=(l[:,1]>1.918)&(h[:,1]<8.801)
        removed[mat]+=int(ok.sum())
        return ok
    s.edit({0,59},mask,'Yuegang | retire the conical floor and two overlapping roofs')
    assert removed=={0:78,59:6716},removed
    return removed


def _bracket(g):
    """Local +Z points from a column towards the end of the corner rafter."""
    f=Face(g,0,0,0,1)
    for k,(w,h,t,mat) in enumerate(((.455,.114,.57,JADE),(.507,.092,.716,INK),
                                   (.58,.098,.843,'#315696'),(.662,.102,1.037,INK))):
        f.box(0,k*.084-.213,t/2-.168,w,h,t,mat)
        f.pane(0,k*.084-.235,t-.16,w-.006,.015,'#dbca8e')
    g.box(0,.062,.514,.445,.326,1.034,INK)
    for x in (-.23,.23):
        for j in range(2):
            z=.44+.293*j
            for k in range(8):
                a=k*pi/4;b=a+pi/4
                g.beam((x,.054+.087*sin(a),z+.093*cos(a)),
                       (x,.054+.087*sin(b),z+.093*cos(b)),.014,.018,'#d5b27b')
    f.box(0,.035,1.043,.409,.267,.039,'#224b74')
    for k in range(2):
        r=.122-.05*k
        for i in range(10):
            t=2*pi*i/10
            f.bar((r*cos(t),.045+.82*r*sin(t),1.072),
                  (r*cos(t+.2*pi),.045+.82*r*sin(t+.2*pi),1.072),.009,'#ddce9a')
    f.box(0,.311,.625,.364,.274,1.685,GREEN)
    f.box(0,.465,.694,.422,.081,1.824,'#9d3627')
    for sign in (-1,1):
        g.beam((sign*.214,.254,-.201),(sign*.214,.254,1.488),.026,.038,'#e9c988')


def _lattice(f,w,y,h,d,col):
    # Thin bars have real depth and air between the openings.
    for t in (y-h/2,y+h/2):f.box(0,t,d,w,.047,.064,col)
    for sign in (-1,1):
        a=sign*w*.422
        f.box(a,y,d,.039,h,.067,col)
        f.box(sign*w*.259,y,d,.034,h,.048,col)
        for k in (0,1):
            r=h*(.238 if k else .062)
            f.box(sign*w*.34,y+sign*r,d+.032,w*.218,.033,.044,col)
        for u in (.31,.372):
            f.box(sign*w*u,y,d+.051,.026,h*.554,.041,col)
        f.box(sign*.089,y,d-.002,.034,h,.076,col)
        f.box(sign*w*.111,y+h*.099,d+.023,w*.215,.033,.046,col)


def _panel(g):
    # One decorated bay copied six times. The sign covers only the
    # entrance bay. The fretwork and painted spandrels continue behind it.
    f=Face(g,0,0,0,1)
    f.box(0,0,0,R+.021,.558,.346,INK)
    f.box(0,.284,.005,R+.023,.11,.414,GREEN)
    f.box(0,-.294,0,R+.054,.085,.409,GREEN)
    f.box(0,-.405,-.021,R+.022,.113,.284,'#acd0c0')
    for y in (-.231,.112,.238):
        f.pane(0,y,.185,R-.09,.024,'#72b18b')
        f.pane(0,y-.027,.187,R-.09,.016,'#c6a463')
    for sign in (-1,1):
        for u in (.286,.409,.549,.711,.843):
            x=sign*u
            for dy in (-1,1):
                f.bar((x,-.06+.131*dy,.188),(x+sign*.103,-.06,.188),.012,'#4b916e')
                f.bar((x+sign*.032,-.06+.101*dy,.191),(x+sign*.11,-.06,.191),.008,'#b79a55')
        for j in range(4):
            u=sign*(.126+.226*j)
            f.bar((u-.077,.208,.186),(u,.13,.186),.018,'#588d79')
            f.bar((u,.13,.186),(u+.077,.207,.186),.018,'#588d79')
    f.pane(0,-.059,.191,.561,.236,'#29735e')
    f.pane(0,-.053,.203,.436,.145,'#183965')
    f.box(0,-.526,0,R,.067,.168,VERMILION)
    _lattice(f,R-.197,-.734,.367,.048,'#38755f')
    for sign in (-1,1):
        for i in range(5):
            u=sign*.866
            a=i*pi/10;b=(i+1)*pi/10
            f.bar((u-sign*.313*cos(a),-.93-.271*sin(a),.063),
                  (u-sign*.313*cos(b),-.93-.271*sin(b),.063),.019,JADE)
        for j in range(2):
            x=sign*(.794-.095*j)
            f.bar((x,-.919,.082),(x,-1.034-.07*j,.082),.017,GREEN)
        f.box(sign*.901,-1.072,.014,.054,.287,.169,GREEN)



def _roof(g):
    """A radial sector facing +Z. Vary the edge lift, foot and tile roll
    along each sector instead of using intersecting straight roof slabs."""
    S=3.489
    def point(u,t,dy=0):
        corner=abs(u)**3.27
        offset=.373*corner*(1-t)**2.51
        y=1.473*t**1.71+offset+dy
        return np.array([u*S*.5*(1-t*.963),y,S*cos(HALF)*(1-.963*t)])
    # Tile fields, soffit and red eave board.
    for j in range(20):
        u=-1+j/10;U=(j+1)/10-1
        for k in range(8):
            t=k/8;T=(k+1)/8
            g.quad(point(u,t),point(U,t),point(U,T),point(u,T),
                   '#1d789b'if j%2 else '#267694')
        for k in range(3):
            t=k/3;T=(k+1)/3
            g.quad(point(u,T,-.152),point(U,T,-.152),point(U,t,-.152),point(u,t,-.152),
                   '#286575' if k==0 else '#235d68')
        g.quad(point(u,0,-.143),point(U,0,-.143),point(U,0,.03),point(u,0,.03),VERMILION)
        for h,r,color in [(-.114,.016,TIP),(-.014,.034,'#efb94c')]:
            g.beam(point(u,0,h),point(U,0,h),.044,r,color)
    # Fifteen radial rolls. Their centres meet the curved fascia at the
    # raised corners. The small gold caps sit outside the blue roof field.
    for j in range(15):
        u=(j-7)/7.76
        def roll(t):
            return point(u,t,.036)+np.array([0,0,.039*(1-t)])
        for k in range(8):
            t=k/8;T=(k+1)/8
            g.pipe(roll(t),roll(T),.065*(1-.883*t),'#28a0ad' if j%3 else '#288fa7',6)
        pt=roll(0)
        for lo,hi,r,col in [(-.316,.057,.076,'#cf8c2e'),(.057,.093,.089,TIP),
                            (.093,.104,.068,'#cb832c'),(.104,.111,.039,'#f1bc53')]:
            a=pt+[0,0,lo];b=pt+[0,0,hi]
            if lo<0:a[1]+=.029
            g.pipe(a,b,r,col,10)
    # One gold hip at the right of each bay, with a pale bedding course.
    for k in range(14):
        p=point(1,k/14);q=point(1,(k+1)/14)
        g.beam(p+[0,.065,0],q+[0,.065,0],.292,.143,'#b37527')
        g.beam(p+[0,.159,0],q+[0,.159,0],.269,.047,'#f1bd56')
        g.pipe(p+[0,.244,0],q+[0,.244,0],.091,'#dda02e',9)
        if k%2==0:g.pipe(p+[0,.244,0],p*.81+q*.19+[0,.244,0],.112,'#edb144',9)
    tip=point(1,0,.243)
    g.orb(*tip,.119,.116,.141,'#eaae37',9,5)


def _structure(s):
    g=s.static
    g.begin('Yuegang | granite deck, six square posts and open seats')
    g.poly(hexagon(2.876),DECK-.137,STONE,.518)
    g.poly(hexagon(2.948),DECK,'stone:#c4b6a5',.158)
    g.poly(hexagon(2.641),DECK+.019,'stone:#b8b2a4',.036)
    for i in range(6):
        a=pi*i/3
        x,z=centre(a,R)
        f=frame(g,a,R)
        # Keep bases inside the platform; align rails with the inner posts.
        f.box(0,DECK+1.779,0,.324,3.569,.332,'stone:#dad8d0')
        f.box(0,DECK+.079,0,.383,.174,.391,'stone:#b7b3a8')
        f.box(0,DECK+3.457,0,.375,.232,.391,'#cfc9ba')
        if i in (0,1,4,5):
            g.pipe(f.p(0,DECK+2.916,.241),f.p(0,DECK+3.135,.241),.078,'#c6ccca',10)
            f.box(0,DECK+3.023,.195,.065,.085,.079,'#888e8c')
        x0,z0=centre(a,2.626)
        g.stroke(CX,CZ,x0,z0,DECK+.023,.019,'#a1998d')
        face=frame(g,a+HALF,APOTHEM)
        if i not in (2,5):
            face.box(0,DECK+.521,-.008,1.998,.128,.471,'stone:#d6d2c8')
            _lattice(face,1.869,DECK+.294,.278,.04,'#4f9a83')
            for sign in (-1,1):
                face.box(sign*.786,DECK+.244,-.112,.086,.449,.153,'stone:#9d9b90')
                face.box(sign*.873,DECK+.267,.078,.038,.388,.052,GREEN)
            face.box(0,DECK+.268,.042,.062,.402,.062,GREEN)
    for name,fn in [('Yuegang rafters',_bracket),('Yuegang fret',_panel),('Yuegang roof',_roof)]:s.kit(name,fn)
    for j in range(6):
        a=j*pi/3
        x,z=centre(a,R)
        s.place('Yuegang rafters',x,EAVE-.456,z,-a)
        x,z=centre(a+HALF,APOTHEM)
        s.place('Yuegang fret',x,EAVE-.499,z,-a-HALF)
        s.place('Yuegang roof',CX,EAVE,CZ,-a-HALF)
    # The underside has a flat six-sided painted ceiling and a central boss.
    for r,h,col in [(R+.021,-.221,'#22546a'),(R-.115,-.246,'#a1bec8'),
                    (R-.366,-.269,'#cfad68'),(R-.429,-.29,'#326786'),
                    (R-.53,-.311,'#963a2d'),(R-.862,-.336,'#ae7746')]:
        g.poly(hexagon(r),EAVE+h+.048,col,.121)
        for k in range(6):
            a=k*pi/3;b=a+pi/3
            x,z=centre(a,r);X,Z=centre(b,r)
            g.beam((x,EAVE+h-.067,z),(X,EAVE+h-.067,Z),.049,.059,col)
    # Finish the downward-facing surface of the lowest inner panel.
    g.poly(hexagon(R-.856),EAVE-.411,'#984d38')
    g.disk(CX,CZ,.427,EAVE-.422,'#327c83',28)
    g.arc(CX,CZ,.291,EAVE-.436,.047,'#d8b875',n=26)
    g.orb(CX,EAVE-.457,CZ,.151,.079,.151,'#c58532',12,5)
    g.begin('Yuegang | entrance plaque and finial')
    front=frame(g,-HALF,APOTHEM)
    front.box(0,EAVE-.492,.241,1.207,.502,.08,'#976622')
    front.box(0,EAVE-.492,.289,1.165,.451,.039,'#412919')
    for sign in (-1,1):
        for y in (-.181,.175):
            front.box(sign*.545,EAVE-.492+y,.315,.049,.048,.024,TIP)
    # The lettering faces the short stair, not a cardinal axis.
    from sitekit import Geometry
    plate=Geometry('xueyuan')
    plate.label('粤港亭',(0,0,0),.871,'#e8b757','south')
    for colour,groups in plate.parts.items():
        for tri in groups:
            points=np.asarray([front.p(u,EAVE-.495+y,.336)for u,y,_ in tri.reshape(-1,3)])
            g.raw(points,np.arange(len(points)).reshape(-1,3),colour)
    for h0,h1,r,col in [(1.372,1.641,.214,GOLD),(1.638,1.726,.251,TIP),
                        (1.702,1.872,.151,'#c37d1c'),(1.851,1.914,.179,TIP)]:
        g.post(CX,CZ,EAVE+h0,EAVE+h1,r,col,18)
    # Rounded yellow ceramic crest, broadened above its neck.
    outline=[(.116,1.88),(.154,2.013),(.197,2.226),(.172,2.333),(.098,2.405),(.027,2.431)]
    for (r,y),(R2,Y)in zip(outline,outline[1:]):
        for k in range(20):
            a=k*pi/10;b=a+pi/10
            def pt(rr,yy,t):return CX+rr*sin(t),EAVE+yy,CZ+rr*cos(t)
            g.quad(pt(r,y,a),pt(r,y,b),pt(R2,Y,b),pt(R2,Y,a),'carved:#daa02c')
    g.disk(CX,CZ,.032,EAVE+2.431,'#e4ad43',20)


def paths(dawn):
    rows=dawn['paths'][:]
    assert rows[3]['name']=='接亭' and dawn['features'][0]['name']=='现有六角亭'
    rows[2]=dict(rows[2],points=[[233.84,-307.902],[235.05,-309.87],[238.82,-310.35],
                               [245.91,-311.17],[249.52,-311.83],[253.3,-307.4],
                               [255,-300],[253,-294],[249,-290]])
    rows[3]=dict(rows[3],width=1.998,points=[[249.18,-311.667],[249.15,-318.224],
                        [249.503,-324.556],[247.92,-327.411],[244.421,-327.87],[241.79,-325.73]])
    # The old circular red plaza no longer passes through the foot of the hill.
    return rows,dawn['features'][1:]


def _height(x,z):
    u,v=x-CX,z-CZ
    a=atan2(u,v)
    r=hypot(u,v)
    end=(6.612+1.318*cos(a)**2+.272*sin(3*a+.9)+.13*cos(5*a))
    t=max(0,min(1,(r-2.78)/(end-2.78)))
    y=.066+1.667*(1-t**1.23)+(.11*sin(4*a+1.74)+.048*cos(9*a))*sin(t*pi)
    # Cut down both stair runs. Their ends join the red footpath at y=.348.
    d=abs(v*cos(HALF)-u*sin(HALF))
    across=abs(u*cos(HALF)+v*sin(HALF))
    limit=max(.087,1.766-.497*(d-2.56))+.535*max(across-1.336,0)
    return min(y,limit)


def _slope(s):
    g=s.static
    g.begin('Yuegang | planted mound and two stone approaches')
    def vertex(k,r):
        x,z=centre(k*pi/36,r)
        return (x,_height(x,z),z)
    for j in range(72):
        for k in range(20):
            lo=1.36+k*.361;hi=lo+.361
            g.quad(vertex(j,lo),vertex(j,hi),vertex(j+1,hi),vertex(j+1,lo),
                'lawn:#879551')
    # Two opposed open bays lead out to the path. The intermediate treads
    # have pale nosings, dark risers and alternating slab joints.
    for a in (-HALF,pi-HALF):
        f=frame(g,a,0)
        for k in range(10):
            top=DECK-(DECK-.348)*k/10
            r=2.491+.349*k
            w=1.951+.033*k
            f.box(0,(top+.039)*.5,r+.123,w-.037,top-.039,.355,STONE)
            f.box(0,top-.021,r+.128,w,.067,.351,'stone:#cabbab')
            f.pane(0,top-.031,r+.311,w-.033,.027,'#d5cbbf')
            g.stroke(*xz(f.p(.297*(-1)**k,0,r-.033)),
                     *xz(f.p(.297*(-1)**k,0,r+.287)),top+.015,.015,'#968e82')
        if a<0:
            p=LineString([(231.04,-316.6),(232.593,-316.591),(233.566,-316.461),
                          (234.605,-315.918),(235.499,-314.831),(235.906,-315.538)]).buffer(1.112,quad_segs=5,cap_style='flat')
            p=p.union(Polygon([xz(f.p(i,0,r))for i,r in
                [(-1.164,5.57),(1.164,5.57),(1.163,6.221),(-1.146,6.511)]]))
        else:
            p=Polygon([xz(f.p(i,0,r))for i,r in
                   [(-1.189,5.28),(1.189,5.28),(1.185,6.212),(.797,6.632),(-.676,6.642),(-1.19,6.233)]])
        g.poly(p,.396,'tile:#b8aa99',.33)
        for i in (-1,1):
            for j in range(3):
                xx,zz=xz(f.p(i*1.147,0,2.69+1.097*j))
                g.orb(xx,_height(xx,zz)+.05,zz,.217,.193,.291,'#b4a591',8,4)
        s.protect(LineString([centre(a,2),centre(a,6.02)]).buffer(1.26),'Yuegang steps')
    s.protect(hexagon(3.316),'Yuegang deck')
    # Low shrubs follow the contour and stop before either stair.
    for k in range(54):
        a=k*2.39996;r=3.25+3.023*(.5+.497*sin(12.63*k+2.1))
        x,z=centre(a,r)
        if abs(sin(a+HALF))*r<1.83 or (-2.264<x-CX<1.698 and z>CZ):continue
        if z>CZ+1.263 and x<CX+2:continue
        s.place('Privet',x,_height(x,z)-.019,z,k*.692,1.12+.391*cos(k*1.87))
    for x,z,k in [(244.156,-319.2,.833),(236.203,-324.178,.643),(232.53,-320.5,.85),
                  (241.78,-317.91,.338),(244.29,-324.61,.565)]:
        s.place('Way tree',x,_height(x,z)-.021,z,1.94*k,k)


def xz(point):
    return (point[0],point[2])


def _stonework(s):
    """A dry bed with a depressed centre and individually instanced cobbles.
    It stops at both path edges. No open drain crosses the walking surface."""
    g=s.static
    g.begin('Yuegang | dry runnel, raised stone lips and timber enclosure')
    def cobble(g):
        # Low irregular stones with smooth normals and a darker buried edge.
        def point(i,r,y):
            a=(i%8)*pi/4
            w=1+.073*sin(3*a+.849)
            return (.163*r*w*cos(a),y+.011*r*sin(a-1),.137*r*sin(a))
        for i in range(8):
            g.quad(point(i,.979,-.113),point(i,.971,-.009),point(i+1,.971,-.009),point(i+1,.979,-.113),
                   'carved:#94897f')
            g.quad(point(i,.971,-.009),point(i,.628,.038),point(i+1,.628,.038),point(i+1,.971,-.009),
                   'carved:#bfb5a5')
            g.raw([point(i,.628,.038),point(0,0,.053),point(i+1,.628,.038)],[[0,1,2]],'carved:#bfb5a5')
    s.kit('Yuegang cobble',cobble)
    rng=np.random.default_rng(4162)
    def bed(rows,columns,centre=False):
        def p(i,u):
            x,z,w,angle,level=rows[i]
            X=x+u*w*cos(angle);Z=z+u*w*sin(angle)
            base=level+.196*abs(u)**2
            # A shallow stony swale on a bank, with its high lip buried in grass.
            if centre:base=max(_height(X,Z)+.054,base)
            return np.array([X,base,Z])
        for i in range(len(rows)-1):
            for k in range(columns):
                u=-1+2*k/columns;v=-1+2*(k+1)/columns
                a,b,c,d=p(i,u),p(i+1,u),p(i+1,v),p(i,v)
                g.quad(a,b,c,d,'stone:#998979')
                t=rng.uniform(.29,.71);m=rng.uniform(.28,.72)
                x,y,z=(a*(1-t)+b*t)*(1-m)+(d*(1-t)+c*t)*m
                s.place('Yuegang cobble',x,y-.001,z,rng.uniform(0,pi),rng.uniform(.772,1.159))
            for sign in (-1,1):
                a,b=p(i,sign),p(i+1,sign)
                if sign<0:g.quad(a,b,(b[0],.062,b[2]),(a[0],.062,a[2]),'stone:#ada18a')
                else:g.quad(b,a,(a[0],.062,a[2]),(b[0],.062,b[2]),'stone:#afa28d')
                if (i+sign)%4==0:
                    x,y,z=a
                    g.orb(x,y-.037,z,.209+rng.random()*.143,.176,.272,
                          ('#ad9f8c','#aba09a','#908877')[(i//4+sign)%3],7,4)
        for i in [0,-1]:
            for k in range(columns):
                a,b=p(i,2*k/columns-1),p(i,2*(k+1)/columns-1)
                g.quad(a,b,(b[0],.08,b[2]),(a[0],.08,a[2]),'stone:#9d9180')
    def densify(a,n):
        t=np.linspace(0,len(a)-1,n+1)
        return np.array([np.interp(t,np.arange(len(a)),p)for p in np.array(a).T]).T
    bed(densify([(239.635,-317.985,.805,0,1.552),(239.99,-316.54,.955,.10,1.119),
                 (240.212,-314.96,1.145,.129,.677),(239.69,-313.396,1.797,.085,.323),
                 (238.262,-312.778,2.704,.043,.212),(237.968,-311.924,3.054,-.08,.161)],33),16,True)
    bed(densify([(236.266,-308.21,.803,-.185,.144),(237.825,-306.978,1.215,-.321,.17),
                 (240.173,-305.162,1.712,-.393,.161),(243.672,-303.281,2.202,-.286,.149),
                 (246.699,-302.483,2.196,-.041,.178),(248.92,-301.963,1.71,.23,.177)],47),18)
    # Timber rail with broad flat copings and closely spaced vertical slats.
    rail=[(238.789,-308.445),(241.294,-306.839),(244.613,-305.867),(249.003,-305.613),
          (251.062,-303.191),(251.156,-299.99),(248.99,-298.515),(244.721,-298.89),
          (241.835,-299.676),(239.796,-301.793),(237.513,-305.179)]
    for i,((x,z),(X,Z))in enumerate(zip(rail,rail[1:])):
        length=hypot(X-x,Z-z)
        for width,h,y,col in [(.192,.093,1.151,'#805031'),(.101,.115,.426,'#815537'),
                              (.109,.074,1.062,'#6a4129')]:
            g.beam((x,y,z),(X,y,Z),width,h,col)
        steps=round(length/.218)
        for j in range(steps):
            u,v=x+(X-x)*j/steps,z+(Z-z)*j/steps
            if j==0 or j==steps//2:
                g.box(u,.608,v,.151,1.124,.151,'#6c452d')
                g.box(u,1.191,v,.198,.057,.201,'#946545')
                g.box(u,.216,v,.276,.314,.267,'stone:#949182')
            else:g.box(u,.753,v,.063,.658,.065,'#805232')
    g.box(rail[-1][0],.609,rail[-1][1],.144,1.126,.155,'#72462d')
    # Let the hollow run up to, but not onto, the red path.
    s.protect(LineString(rail).buffer(.263),'Yuegang timber rail')
    for j,(x,z,sc) in enumerate([(235.078,-312.772,.782),(242.667,-314.315,1.11),
                                   (247.888,-303.852,1.09),(243.442,-300.731,1.21),
                                   (241.352,-302.329,.82),(241.309,-313.646,.795)]):
        if j==1:s.place('Low path light',x,.216,z)
        else:s.place('Privet',x,_height(x,z)+.038,z,.31*j,sc)
    # The small lawn notice seen beside the cobbled bed.
    x,z=238.158,-315.199
    y=_height(x,z)+.49
    g.box(x,y-.304,z,.039,.72,.046,'#635649')
    g.box(x,y,z,.55,.352,.044,'#816651')
    for j,line in enumerate(('注意安全','严禁攀爬')):
        g.label(line,(x,y+.076-.151*j,z+.037),.411,'#b9d6e1','south')
    # The mature planting at the back of the hollow and low bluegrass
    # beside the plaque leave the central gravel bed open.
    for i,(x,z)in enumerate([(244.12,-300.08),(248.43,-299.315),(249.588,-304.126)]):
        s.place('Way tree',x,.126,z,i*1.731,.739+i*.086)
    for i in range(28):
        x=237.728+.741*sin(i*3.125)*cos(i*.76)
        z=-315.054+.256*cos(i*1.53)
        h=_height(x,z)
        for j in range(4):
            t=i*2.399+j*1.55
            g.beam((x,h-.046,z),(x+.153*cos(t),h+.193+.099*sin(t),z+.139*sin(t)),.035,.026,
                   ('#819f50','#6c9143','#91a952')[j%3])


def build(s):
    assert s.key=='xueyuan'
    old=_cut(s)
    _structure(s)
    _slope(s)
    _stonework(s)
    s.notes.append(dict(section='Yuegang | garden mound and painted pavilion',
                  retired=old,deck=DECK,postRadius=R,peak=8.622,
                  source='evidence/ground-pavilion.json'))
    return views(DATA,'groundpav')


def catalog(byid,add,ref,pose):
    from walk_street import metadata
    b=byid['XY-PAVILION']
    desc='粤港亭坐落在晨读园北侧的土坡上。六根浅色方柱托起蓝绿彩梁，石凳下有绿色透空花格。'
    lim='亭名、单檐和沟岸关系按实景。沿用原亭心，匾额朝向、台阶、木栏走向和坡度均为估计。'
    metadata(b,hexagon(3.634),8.622,desc,lim,['晨读园六角亭','粤港亭','晨读园亭子','六角亭'],
             roof='单层六角攒尖顶，蓝绿色筒瓦、金黄脊饰和向上翘起的檐角。',
             name='粤港亭（晨读园六角亭）',position='晨读园北段，红色步道旁的缓坡上。',
             work=desc,latestChange='按秋景全景与竣工实拍重做单檐、匾额、阶坡和卵石沟。',
             review=desc+lim)
    src=DATA['sources']['garden']
    ref('XY.XP',src['title'],src['url'],src['note'],src['date'])
    for key,source in DATA['sources'].items():
        code='GROUND.YUEGANG.'+key.upper()
        ref(code,source['title'],source['url'],source['note'],source['date'])
        # Use the pavilion observations in place of per-camera duplicates.
        b['sourceIds']=[code,*(i for i in b['sourceIds']if not i.startswith('SITE.XY.OBS-GROUNDPAV-'))]
