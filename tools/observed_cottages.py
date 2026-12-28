"""East and West Small Buildings, Xueyuan Road.

Keep each existing hip and ridge, the surveyed shell's plan and the two
original pavement termini. Replace only the previous template elevations.
Coordinates are in metres in the navigation viewer's frame.
"""
from collections import Counter
from math import cos, sin, pi
import numpy as np
from shapely.geometry import box, LineString
from shapely.ops import unary_union
from sitekit import ROOT, read, tri, parts
from refine_xy import Face
from site_landscape import rowtree
from site_courts import asset_plants

DATA = ROOT / 'evidence' / 'observed-cottages.json'
EAST, WEST = 171.75,108.75
SOUTH, NORTH = -64.25,-76.8
WIDTH, DEPTH = 14.5,12.55
EL, WL = -.1875,.3125
ROAD = .333
LANDING = 1.401
CREAM, LIME, SAND = '#e6e2d6','#c7c3b7','#bcae99'
BRONZE = '#6f573f'
WHITE = '#e3e7de'
GLASS = '#344b50'
EAVES = '#32685c'
WALL_E, WALL_W = '#ad5c3d','#994f35'


def _retire(site):
    counts = Counter()
    def select(m,v,lo,hi,mid):
        remove = np.zeros(len(v),dtype=bool)
        # Original hips have six sloping triangles and a 12-triangle ridge.
        # Their low edges register the new cream soffit and fascia.
        for name,x in [('east',EAST),('west',WEST)]:
            local = ((lo[:,0]>x-7.672)&(hi[:,0]<x+7.672)&
                     (lo[:,2]>-77.21)&(hi[:,2]<-62.031)&
                     (lo[:,1]>.04)&(hi[:,1]<10.012))
            hip = local & (lo[:,1]>8.15) & (hi[:,1]>9.84)
            counts[name] += int((local&~hip).sum())
            counts[name+' roof kept'] += int(hip.sum())
            remove |= local & ~hip
        # The old beam's full width sits in front of the threshold. No
        # generic low-face or road mask is used here.
        pts = ((np.minimum(abs(v[:,:,0]-82.),abs(v[:,:,0]-192.))<.002)&
               (abs(abs(v[:,:,2]+63.)-1.165)<.002)&
               (abs(abs(v[:,:,1]-.29)-.043)<.001)).all(1)
        counts['footway'] += int(pts.sum())
        return remove | pts
    site.edit({59},select,'JK109, JK110 | template bays and threshold strip')
    assert counts == {'east':676,'west':676,'east roof kept':18,
                      'west roof kept':18,'footway':12},counts
    return dict(counts)


def _cut(f,left,right,base,top,holes,col,d=0.):
    """True openings in a wall, rather than glass coplanar with plaster."""
    sheet = box(left,base,right,top)
    if holes:
        sheet = sheet.difference(unary_union([box(*r) for r in holes]))
    for p in parts(sheet):
        v,idx=tri(p)
        f.g.raw([f.p(u,y,d) for u,y in v],idx,col)


def _reveals(f,bounds,a=-.157,b=0.,col='#998472'):
    left,low,right,high = bounds
    for u in (left,right):
        f.fin(u,low,high,a,b,col)
    for y in (low,high):
        f.blade((left+right)*.5,y,a,b,right-left,col)


def _sash(f,edge,direction,low,top,w,turn):
    # A slightly opened side casement, hinged on the outer jamb.
    x,z = edge+direction*w*cos(turn),-.052+w*sin(turn)
    a,b = (edge,low,-.052),(x,low,z)
    c,d = (x,top,z),(edge,top,-.052)
    f.g.quad(*(f.p(*p) for p in (a,b,c,d)),'cover:#abc1bf')
    for p,q in ((a,b),(c,d)):
        f.beam(p,q,.044,.047,WHITE)
    for u,offset in [(edge,-.052),(x,z)]:
        f.box(u,(low+top)/2,offset,.048,top-low,.049,WHITE)


def _window(f,u,w,y,Y,layout='pair',opened=0,blind=False,shade=0):
    _reveals(f,(u-w*.5,y,u+w*.5,Y))
    t = Y-.278*(Y-y)
    left,right=u-w*.5,u+w*.5
    bars = {'wide':(-.249,.257),'pair':(0.,),'narrow':(),
            'row':(-.248,.006,.251),'triple':(-.151,.163)}[layout]
    edges = [left]+[u+w*x for x in bars]+[right]
    f.pane(u,(Y+y)/2,-.157,w,Y-y,'#5c7275')
    for k,(a,b) in enumerate(zip(edges,edges[1:])):
        c = (a+b)*.5
        glass=['#344947','#385155','#465c5c','#304644'][(k+shade)%4]
        f.pane(c,(t+y)*.5,-.135,b-a-.037,t-y-.027,glass)
        if opened and ((opened in (-1,2) and k==0) or
                       (opened in (1,2) and k==len(edges)-2)):
            _sash(f,a+.048 if k==0 else b-.048,1 if k==0 else -1,
                  y+.058,t-.043,b-a-.096,.789 if k==0 else 1.066)
    if blind:
        bottom = t-(t-y)*.451
        f.pane(u,(t+bottom)*.5,-.103,w-.115,t-bottom,'#8f9986')
        for yy in np.arange(bottom+.014,t-.03,.071):
            f.pane(u,yy,-.096,w-.128,.014,'#707d71')
    for a in edges:
        f.box(a,(Y+y)*.5,-.072,.064,Y-y+.045,.121,WHITE)
    for yy in (y,t,Y):
        f.box(u,yy,-.054,w+.075,.066,.124,WHITE)
    f.box(u,y-.071,.028,w+.295,.107,.339,'#d6c5b0')
    f.box(u,y-.026,.054,w+.341,.039,.331,'#e5d8c8')
    f.box(u,Y+.055,.002,w+.174,.064,.119,'#c7b3a2')


def _wall(f,width,first,second,door=None,upper=None,west=False):
    """Each elevation keeps its own pier positions and transom pattern."""
    low= -.151
    split=4.348
    foot= .737
    f.pane(0,(low+foot)*.5,0,width,foot-low,'#8c7663' if not west else '#856e5d')
    for i,rows in enumerate((first,second)):
        holes=[(u-w*.5,y,u+w*.5,Y) for u,w,y,Y,*_ in rows]
        opening = upper if i else door
        if opening:
            holes.append(opening)
        color = (WALL_W if i else '#875747') if west else ('#ba714d' if i else WALL_E)
        _cut(f,-width*.5,width*.5,split if i else foot,7.981 if i else split,holes,color)
        for k,row in enumerate(rows):
            _window(f,*row,shade=k+i)
    # A small expansion joint separates adjoining trims at the point
    # where the broad northern return meets the west end of the house.
    f.box(0,.743,.021,width-.017,.058,.064,'#aa9780')
    if west:
        f.box(0,4.339,.048,width-.017,.114,.139,'#d5cbbc')
    f.box(0,7.899,.02,width-.017,.127,.129,'#99674d')


def _fascia(g,cx,west):
    for angle,length,x,z in [(0,15.21,cx,NORTH-.291),(0,15.21,cx,SOUTH+.291),
                              (1,13.152,cx-7.527,-70.525),(1,13.152,cx+7.527,-70.525)]:
        def trim(y,w,h,col):
            g.box(x,y,z,w if angle else length,h,length if angle else w,col)
        trim(8.158,.165,.312,'#525f58' if west else EAVES)
        trim(8.325,.212,.059,'#505653')
        trim(8.037,.193,.059,'#8f9e8a' if west else '#447363')
    g.box(cx,7.981,-70.525,15.155,.067,13.224,CREAM)
    for sign in (-1,1):
        x=cx+sign*7.156
        g.post(x,SOUTH+.128,.221,7.872,.065,'#84644e' if west else '#a86e50',6)
        g.pipe((x,7.857,SOUTH+.128),(x,8.083,SOUTH+.287),.071,EAVES,6)


def _machine(f,u,y,w=.813,h=.584):
    """Pale casing, front grille and wall brackets. No brand or text."""
    f.box(u,y,.338,w,h,.428,'#cfcbbb')
    f.box(u-w*.086,y,.559,w*.681,h*.862,.023,'#7d837c')
    for j in range(8):
        f.pane(u-w*.086,y+(j-3.5)*h*.095,.577,.655*w,.013,'#b9bbac')
    for j in (-1,1):
        v=u+j*w*.312
        f.box(v,y-h*.52,.295,.05,.045,.606,'#73776c')
        f.beam((v,y-h*.851,.081),(v,y-h*.552,.487),.038,.043,'#73776c')
    f.bar((u+w*.5,y-.141,.319),(u+w*.543,y-.164,.095),.027,'#c0baa6',5)


def _rear(g,cx,west):
    # The 2026 plan shows two unequal northern projections on each house.
    # The rear windows, roof heights and internal connections are not surveyed.
    # Give these short returns their own caps rather than stretching the hip.
    for i,(u,width,depth) in enumerate([(-4.762,4.976,2.948),(1.947,3.074,2.925)]):
        x=cx+u
        f=Face(g,x,NORTH-depth,0,-1)
        if i==0:
            ws=[(-1.069,1.144),(1.069,1.144)]
        else:
            ws=[(0,1.312)]
        _wall(f,width,[(q,l,1.894,3.739,'pair') for q,l in ws],
                    [(q,l,5.665,7.301,'pair') for q,l in ws],west=west)
        g.box(x,7.997,NORTH-depth/2,width+.172,.166,depth+.162,'#9d9b8f')
        for sign in (-1,1):
            side = Face(g,x+sign*width*.5,NORTH-depth*.5,sign,0)
            _wall(side,depth,[],[],west=west)
            if sign==-1 and i==0:
                # White outlined panel below the upper blank wall, visible
                # from the road in the western view of Zhixing.
                for y in (4.514,5.109):
                    side.box(0,y,.072,depth-.137,.11,.145,'#ddd8c7')
                for d in (-1,1):
                    side.box(d*(depth/2-.124),4.816,.073,.106,.511,.144,'#ddd8c7')
    # Four low window inserts on the previous rectangle would have been
    # buried inside the added returns. Keep light only in the open recesses.
    f=Face(g,cx,NORTH,0,-1)
    for a,b in [(-7.25,-3.484),(-.41,2.274)]:
        u=(a+b)/2
        side=Face(g,cx-u,NORTH,0,-1)
        bay=1.47 if a<-6 else 1.205
        _wall(side,b-a,[(0,bay,1.836,3.687,'pair')],[(0,bay,5.772,7.312,'pair')],west=west)
    for u in (-5.691,1.821):
        f.bar((u,.271,.155),(u,7.94,.155),.063,'#aaa699',6)


def _sides(g,cx,west):
    # Slender paired casements with a common transom at both ends. The
    # western end visible from the road is particularly asymmetrical.
    for sign in (-1,1):
        side=Face(g,cx+sign*WIDTH/2,-70.525,sign,0)
        if west and sign==-1:
            first=[(-1.614,2.336,1.967,3.721,'row',1),
                   (3.076,2.026,1.967,3.721,'triple',1)]
            second=[(-1.614,2.279,5.697,7.401,'triple'),
                    (3.076,2.002,5.697,7.401,'pair')]
        else:
            # Only part of each return is visible behind the trees.
            first=[(-3.838,1.359,1.979,3.736,'pair'),
                   (-.195,1.412,1.979,3.736,'pair',-1),
                   (3.571,1.501,1.979,3.736,'pair')]
            second=[(u,w,5.721,7.384,'pair') for u,w,*_ in first]
        _wall(side,DEPTH,first,second,west=west)
        if west and sign==-1:
            for u,y in [(-.675,5.301),(2.615,5.262),(.061,2.438)]:
                _machine(side,u,y,.717,.553)
        if sign==(-1 if west else 1):
            for u in (-5.899,5.673):
                side.bar((u,.314,.104),(u,7.984,.104),.043,'#b19782',6)


def _pediment(f,x,y):
    # Low triangular hood with the fine symmetrical scroll motif in the
    # 2020 front picture. The old green joinery in the Shen photograph
    # belongs to an earlier date and is not applied to the current doorway.
    for d,col in [(.234,'#ae9579'),(.339,'#e0d9bd')]:
        f.g.raw([f.p(x-.874,y,d),f.p(x+.874,y,d),f.p(x,y+.637,d)],[[0,1,2]],col)
    for s in (-1,1):
        f.beam((x+s*.896,y,.294),(x,y+.645,.294),.183,.068,'#f2ecd4')
    f.box(x,y-.014,.254,1.967,.094,.276,'#e6dfcb')
    for s in (-1,1):
        for j,(center,h,r) in enumerate(((.195,.172,.119),(.41,.093,.068))):
            pts=[]
            for t in np.linspace(0,2.15*pi,14):
                a=t+pi
                radius=r*(1.-.112*t)
                pts.append((x+s*(center+radius*cos(a)),y+h+radius*sin(a),.371))
            for a,b in zip(pts,pts[1:]):
                f.bar(a,b,.014,'#594532',4)
        for a,b in [((.008,.073),(.153,.262)),((.173,.039),(.436,.048)),
                    ((.407,.048),(.538,.099)),((.008,.142),(.089,.331)),
                    ((.089,.331),(.005,.429))]:
            f.bar((x+s*a[0],y+a[1],.368),(x+s*b[0],y+b[1],.368),.012,'#584732',4)
    f.bar((x,y+.036,.37),(x,y+.433,.37),.014,'#574330',4)


def _door(f,u,east):
    """A real recess inside the portal, with both framed door leaves."""
    w=1.539 if east else 1.852
    y0,y1=LANDING,3.699
    _reveals(f,(u-w/2,y0,u+w/2,y1),-.272,0.,'#885438' if east else '#aa917b')
    if east:
        bronze='#95511e'
        for s in (-1,1):
            x=u+s*w*.25
            f.box(x,(y0+y1)*.5,-.184 if s<0 else -.238,w*.5-.016,y1-y0,.096,
                  '#995622' if s<0 else '#794322')
            for c,h in [(y0+.36,.486),(y0+1.253,1.095),(y0+2.036,.246)]:
                d=-.139 if s<0 else -.193
                f.pane(x,c,d+.01,w*.5-.163,h,'#ae682b' if s<0 else '#8b542c')
                for a in (-1,1):
                    f.box(x+a*(w*.25-.066),c,d+.019,.038,h+.079,.045,bronze)
                    f.box(x,c+a*(h*.5+.02),d+.017,w*.5-.095,.047,.041,bronze)
            f.box(u+s*.094,y0+.973,-.101 if s<0 else -.156,.035,.206,.067,'#ba9b5e')
            f.box(u+s*(w*.5+.068),2.542,.029,.156,2.357,.206,'#a15a26')
            f.box(u+s*(w*.5+.074),3.839,.073,.167,.348,.191,'#a56331')
        f.box(u,3.849,.082,1.848,.345,.239,'#9c5e29')
        f.box(u,3.694,.118,1.91,.066,.269,'#84481b')
        for i in range(16):
            a,b=i*pi/8,(i+1)*pi/8
            f.bar((u+.13*cos(a),3.854+.13*sin(a),.22),
                  (u+.13*cos(b),3.854+.13*sin(b),.22),.016,'#774119',4)
        _pediment(f,u,4.046)
        # Rectangular plaques are visible, but their text is too small to
        # read reliably. Do not put speculative names or logos on them.
        for k,col in enumerate(('#1f3940','#858266','#253944','#728051')):
            f.box(u+1.316,3.463-.29*k,.076,.612,.234,.077,col)
            f.box(u+1.049,3.463-.29*k,.12,.028,.197,.018,'#a99a69')
        f.box(u+1.291,3.833,.096,.095,.315,.175,'#735e41')
        f.box(u+1.291,3.841,.259,.174,.171,.126,'#eed9a2')
        f.box(u+1.291,3.956,.238,.237,.049,.201,'#76624e')
        f.box(u+1.291,3.737,.237,.181,.038,.158,'#63513e')
    else:
        # No frontal west photograph has been identified. A restrained
        # recessed pair of doors keeps the mapped bay and avoids copying
        # the east house's decoration, plaque text or open-door state.
        for s in (-1,1):
            x=u+s*w*.25
            f.box(x,(y1+y0)/2,-.171,w*.5-.021,y1-y0,.091,'#745241')
            f.pane(x,2.788,-.117,w*.5-.169,1.482,'#435451')
            f.box(x,3.154,-.105,w*.5-.166,.046,.032,'#a69c88')
            f.box(x,1.782,-.104,w*.5-.195,.341,.064,'#87654f')
            f.box(u+s*.118,2.406,-.061,.029,.516,.088,'#a6a18f')
            f.box(u+s*(w*.5+.057),2.541,.04,.134,2.354,.147,'#c5b59c')
        f.box(u,3.782,.056,2.233,.158,.198,'#d0c3b1')
        f.box(u,3.883,.165,2.46,.088,.398,'#ddd7c7')


def _pot(f,u,d,y,size,angle,tall=False):
    g=f.g
    x,_,z=f.p(u,y,d)
    earth=('#90785b','#b1aba1','#af8667')[int(angle*4)%3]
    g.post(x,z,y,y+.331*size,.162*size,earth,8)
    g.post(x,z,y+.31*size,y+.369*size,.196*size,'#c4b49c',8)
    g.disk(x,z,.16*size,y+.372*size,'#55432f',8)
    sprout=y+.369*size
    for j in range(6 if tall else 8):
        a=angle+j*2.399
        height=size*(.184+.15*(j%4))*(1.817 if tall else .605)
        r=size*(.177+.058*(j%3))
        pt=[x+r*cos(a),sprout+height,z+r*sin(a)]
        if tall:
            g.pipe((x,sprout,z),pt,.012*size,'#726a40',4)
            g.orb(*pt,.181*size,.239*size,.148*size,
                  ('#6e923c','#608343','#83a34d')[j%3],5,3)
        else:
            a0=[x,sprout,z]
            a1=[x+size*.106*cos(a)+.061*size*sin(a),sprout+height*.88,z+size*.106*sin(a)-.061*size*cos(a)]
            a2=[x+size*.106*cos(a)-.061*size*sin(a),sprout+height*.88,z+size*.106*sin(a)+.061*size*cos(a)]
            g.quad(a0,a1,pt,a2,('#4a773e','#6d924a','#759244')[j%3])


def _balcony(f,east):
    # A solid parapet pierced by actual horizontal openings; light passes
    # through the slot interiors even in an oblique close-up.
    a,b,reach = (-1.224,6.887,2.038) if east else (-4.919,4.919,1.639)
    center=(a+b)*.5
    bottom=4.756
    top=5.814
    f.box(center,bottom-.109,reach*.49,b-a+.171,.229,reach*1.026,CREAM)
    f.box(center,bottom-.026,reach*.498,b-a+.215,.066,reach*1.043,LIME)
    f.box(center,bottom+.019,reach*.451,b-a-.106,.064,reach*.889,'#aaa792')
    ends = np.linspace(a+.747,b-.705,6) if east else np.linspace(a+.802,b-.802,8)
    span=.683 if east else .558
    slots=[(u-span/2,bottom+.427,u+span/2,bottom+.637) for u in ends]
    for d in (reach-.194,reach):
        _cut(f,a,b,bottom,top,slots,'#e1e0d5',d)
    for q in slots:
        _reveals(f,q,reach-.194,reach,'#aba99b')
    for x in (a,b):
        f.box(x,(bottom+top)/2,(reach-.194)/2,.191,top-bottom,reach-.194,'#d9d9cf')
        f.box(x,top+.013,reach*.5,.234,.105,reach+.035,CREAM)
    for h,c in [(bottom+.139,'#d6d6ca'),(top+.032,CREAM)]:
        f.box(center,h,reach-.082,b-a+.234,.114,.267,c)
    for x in (a,b):
        f.fin(x,bottom,top,reach-.194,reach,'#cfcec1')
    if east:
        # The plants remain behind the handrail. The pale pillar supports
        # the far end, not the centre of the flight of steps.
        f.box(6.847,3.344,reach-.12,.277,2.66,.29,'#dcdacb')
        f.box(6.847,4.521,reach-.12,.35,.145,.353,CREAM)
        for i,x in enumerate((-.798,-.328,1.342,2.733,4.192)):
            _pot(f,x,1.271,bottom+.052,1.164+.129*cos(2*i),i*.914,True)


def _porch(f,u,east):
    d=2.162 if east else 1.768
    a,b=(-7.08,7.037) if east else (-4.38,4.671)
    lo=ROAD
    stair_w=2.255 if east else 2.188
    n=6
    riser=(LANDING-lo)/n
    tread=.347 if east else .331
    end=d+tread*n
    stepcolor='#d3c9b4' if east else '#beb5a6'
    f.box((a+b)/2,(LANDING-.138)*.5,d*.5,b-a,LANDING+.138,d,'#bda78d')
    f.box((a+b)/2,LANDING-.035,d*.502,b-a+.039,.07,d*1.016,stepcolor)
    for i in range(n):
        y=LANDING-(i+1)*riser
        v=d+tread*(i+.5)
        f.box(u,(y-.143)*.5,v,stair_w+.025,y+.143,tread,'#b2a38b')
        f.box(u,y-.006,v+.013,stair_w+.039,.043,tread+.021,stepcolor)
        f.box(u,y-.061,v+tread*.5,.985*stair_w,.067,.029,'#a39982')
    # Buff parapet returns and short stepping cheeks flank the six risers.
    for sign in (-1,1):
        outer=a if sign<0 else b
        inner=u+sign*stair_w/2
        c=(outer+inner)*.5
        w=abs(outer-inner)
        cap=LANDING+(.76 if east else .568)
        f.box(c,(cap-.142)*.5,d-.195,w,cap+.142,.397,'#b6a083')
        f.box(c,cap-.068,d-.182,w+.077,.158,.483,'#deceb8')
        f.box(c,cap-.176,d+.013,w,.034,.036,'#917965')
        for x in np.linspace(inner,outer,round(w/.942)+1)[1:-1]:
            f.pane(x,(cap+lo-.165)/2,d+.006,.014,cap-lo-.17,'#8e7f68')
        for i in range(4):
            q=u+sign*(stair_w*.5+.21)
            start=d+i*(end-d)/4
            high=cap-(i+1)*(cap-lo-.267)/4
            f.box(q,(high-.149)/2,start+(end-d)/8,.407,high+.149,(end-d)/4,'#b6a085')
            f.box(q,high,start+(end-d)/8,.46,.081,(end-d)/4+.055,'#dac9ac')
        if not east:
            f.box(outer,(cap-.139)/2,d*.403,.221,cap+.139,d*.806,'#b6a28d')
            f.box(outer,cap-.027,d*.403,.287,.1,d*.806,'#d2c6b2')
    if east:
        for i,x in enumerate((1.857,2.226,2.816,3.712)):
            _pot(f,x,1.971,LANDING+.773,.642+.134*sin(i),.734*i+.11,i==2)
    return end


def _front(g,cx,east):
    f=Face(g,cx,SOUTH,0,1)
    u=EL if east else WL
    doorwidth=1.539 if east else 1.852
    if east:
        first=[(-6.359,1.133,2.263,3.971,'pair'),
               (-3.29,2.772,2.289,4.069,'wide',2,True),
               (2.551,2.445,2.286,4.012,'wide',-1,True),
               (5.926,1.439,2.284,4.002,'pair',1)]
        second=[(-6.359,1.133,5.77,7.414,'pair'),
                (-3.29,2.768,5.696,7.424,'wide'),
                (2.551,2.445,5.659,7.403,'wide'),
                (5.926,1.439,5.661,7.396,'pair')]
    else:
        # The broad wall, narrow side windows and south entrance are
        # documented separately; details of this return remain approximate.
        first=[(-4.972,1.656,2.05,3.86,'pair'),(-2.302,1.602,2.052,3.86,'pair'),
               (2.915,1.698,2.051,3.861,'pair'),(5.521,1.332,2.051,3.861,'pair')]
        second=[(x,w,5.684,7.412,'pair') for x,w,*_ in first]
    _wall(f,WIDTH,first,second,door=(u-doorwidth*.5,LANDING,u+doorwidth*.5,3.699),
          upper=(u-.731,4.865,u+.731,7.389),west=not east)
    _reveals(f,(u-.731,4.865,u+.731,7.389))
    f.pane(u,6.127,-.152,1.462,2.524,GLASS)
    for s in (-1,0,1):
        f.box(u+.718*s,6.127,-.056,.061,2.536,.119,WHITE)
    for y in (4.883,5.596,6.933,7.373):
        f.box(u,y,-.049,1.472,.057,.128,WHITE)
    _door(f,u,east)
    _balcony(f,east)
    if east:
        _machine(f,4.493,6.978)
    return _porch(f,u,east)


def _walks(site,doors):
    g=site.static
    g.begin('Cottages | south footway')
    # The 2.33 m V4 footway occupied the entire lower platform. Retain
    # both existing endpoints, keep the full width through the bends and
    # register the long middle segment to the public path south of both
    # buildings. Union before triangulation closes the two stair junctions.
    center=LineString([(82.,-63.),(86.93,-63.),(97.77,-57.706),
                       (181.037,-57.493),(189.879,-63.),(192.,-63.)])
    main=center.buffer(1.165,cap_style=2,join_style=1,quad_segs=6)
    tees=[box(x-1.218,SOUTH+end,x+1.218,-57.8) for x,end in doors]
    pavement=unary_union([main,*tees])
    assert pavement.geom_type=='Polygon' and pavement.is_valid
    for x,end in doors:
        assert pavement.covers(LineString([(x,SOUTH+end),(x,-57.823)]))
    for x in (EAST,WEST):
        assert main.distance(box(x-WIDTH/2,NORTH,x+WIDTH/2,SOUTH+4.244))>.88
    g.poly(pavement,ROAD,'walk:#a8a99f',.476)
    # Keep the short approaches level with the last tread, including on
    # the south-east return where the footway is oblique to the step.
    for x,end in doors:
        for k in range(2):
            z=SOUTH+end+.274+k*.461
            g.flat(x,z,2.421,.019,ROAD+.006,'#888a7e')
    shoulder=pavement.buffer(.507,quad_segs=4,join_style=1)
    for x in (WEST,EAST):
        shoulder=shoulder.union(box(x-8.042,-64.378,x+8.042,-58.97))
    shoulder=shoulder.difference(pavement)
    g.poly(shoulder,.165,'lawn:#8b9c63',.31)
    site.protect(pavement,'small houses | south footway',.324)
    return center


def _greenery(site,doors,center):
    g=site.static
    g.begin('Cottages | planted terrace edges')
    site.kit('Way tree',rowtree)
    if 'Privet' not in site.models:
        asset_plants(site)
    for x,end in doors:
        east=x>140
        c=EAST if east else WEST
        # Low clipped beds are interrupted, never carried across the stairs.
        for sign in (-1,1):
            a,b=sorted([x+sign*1.828,c+sign*7.143])
            z0,z1=(-61.755,-59.294) if east else (-61.835,-59.341)
            g.box((a+b)*.5,.208,(z0+z1)*.5,b-a,.179,z1-z0,'#6f814b')
            for z in [z1,z0]:
                g.box((a+b)/2,.328,z,b-a,.212,.134,'#c8b9a2')
            for u in [a,b]:
                g.box(u,.329,(z0+z1)/2,.126,.226,z1-z0+.077,'#c8b9a2')
            for j,u in enumerate(np.linspace(a+.396,b-.396,max(3,round((b-a)/.734)))):
                site.place('Privet',u,.299,z1-.496,j*1.35,1.083+.113*sin(j*1.8))
                if (j+sign)%2:
                    site.place('Privet',u,.287,z0+.548,j*.97,.941+.084*cos(j))
            for j,u in enumerate(np.arange(a+.217,b-.173,.448)):
                site.place('Tuft',u,.304,(z0+z1)*.5,j*2.942,.966+.157*sin(3*j))
        site.protect(box(c-7.308,-79.87,c+7.308,-59.032),'small house and terrace')
    # Reuse the site's existing crown mesh. The two side trees of the
    # west house follow the panorama and frame rather than cover the bays.
    trees=[(163.783,-60.473,1.077),(181.816,-60.382,.913),
           (160.659,-69.92,1.076),(182.936,-74.84,.959),
           (183.674,-66.079,1.154),(97.362,-68.591,1.057),
           (97.784,-64.308,.963),(100.056,-60.685,.876),
           (117.245,-60.643,.904),(119.819,-74.873,1.052)]
    for i,(x,z,k) in enumerate(trees):
        assert center.distance(LineString([(x-.19,z),(x+.19,z)]))>1.479
        site.place('Way tree',x,.022 if z>-62 else -.045,z,i*2.127,k)


def build(site):
    if site.key!='xueyuan':
        return []
    data=read(DATA)
    changes=_retire(site)
    doors=[]
    g=site.static
    for cx,offset in ((EAST,EL),(WEST,WL)):
        east=cx==EAST
        g.begin('JK109 | east cottage' if east else 'JK110 | west cottage')
        _rear(g,cx,not east)
        _sides(g,cx,not east)
        _fascia(g,cx,not east)
        d=_front(g,cx,east)
        doors.append((cx+offset,d))
    center=_walks(site,doors)
    _greenery(site,doors,center)
    site.notes.append(dict(section='JK109 / JK110 | south terraces',replaced=changes,
                           entryXZ=[[x,SOUTH]for x,_ in doors],
                           approachXZ=[[x,round(SOUTH+end,4)] for x,end in doors],
                           route=[list(p)for p in center.coords],source='evidence/observed-cottages.json'))
    records=[]
    for view in data['views']:
        src=data['sources'][view['source']]
        records.append(dict(id=view['id'],title=view['title'],target=view['target'],eye=view['eye'],
                            fov=view['fov'],aspect=view['aspect'],description=view['description'],
                            code='refine-obs-cottages-'+view['key'],url=src['url'],sourceTitle=src['title']))
    return records


def catalog(byid,add,ref,pose):
    data=read(DATA)
    for bid,cx,keys in [('JK109',EAST,['eastNode','eastHistory','southPath','plan','office']),
                        ('JK110',WEST,['westNode','westOffice','westHistory','southPath','plan','office'])]:
        b=byid[bid]
        for key in keys:
            src=data['sources'][key]
            code='XY.COTTAGE.'+key.upper()
            ref(code,src['title'],src['url'],src['observation'],src.get('date','公开资料'))
            if code not in b['sourceIds']:
                b['sourceIds'].append(code)
        b.update(bounds=[cx-WIDTH/2,-79.748,cx+WIDTH/2,SOUTH],top=9.987,geometryUpdated=True)
        for u,w,d in [(-4.762,4.976,2.948),(1.947,3.074,2.925)]:
            a,B=round(cx+u-w/2,3),round(cx+u+w/2,3)
            shell=[[a,NORTH],[a,NORTH-d],[B,NORTH-d],[B,NORTH]]
            if not any(q['shell']==shell for q in b['foot']):
                b['foot'].append({'shell':shell})
        b['area']=round(WIDTH*DEPTH+4.976*2.948+3.074*2.925,2)
        v=next(r for r in data['views'] if r['id']==bid)
        # Keep the original map/label anchor inside the house. Only the
        # initial close view is aimed at its photographed face.
        b.update(view=[v['target'],v['eye']],siteLens=dict(fov=v['fov'],aspect=v['aspect']),
                 distance=round(float(np.linalg.norm(np.subtract(v['eye'],v['target']))),2))
    east,west=byid['JK109'],byid['JK110']
    east.update(position='六号楼以南、八号楼以北。沿两座小楼前的步道向东走，东小楼在路北。',
                facade='棕色木门上方有浅色三角门楣和深色卷纹。石阶两侧的矮栏逐级下降，二层阳台偏东，浅色栏板上有一排长方形开孔。',
                roof='坡顶下有深绿色檐边和浅色檐底，北侧有一宽一窄两段短翼。',
                limits='南面参照北航 2020 年照片。老照片中的绿色窗扇属于早期外观。北侧窗位、附房高度和植栽位置为近似，门旁标牌不推断文字。',
                latestChange='按校方照片区分上下层窗扇、开孔栏板、石阶和花池。')
    east['aliases']=list(dict.fromkeys([*east['aliases'],'沈元曾居住的东小楼','东小楼南门']))
    west.update(position='六号楼西翼以南、九号楼以北，隔校园东路与知行楼相望。南侧有步道通向东小楼。',
                facade='从校园东路看，西墙上有两组白框窗、浅色横带和窗下室外机。树木遮住了部分墙面，南侧入口朝向楼前步道。',
                roof='深色短坡顶，北侧伸出两段长短相近、宽度不同的附房。',
                limits='西端窗列和墙面参照校园全景，南门位置参考开放地图。未找到完整南立面近照，门扇、阳台开孔、台阶和背面开间为示意。',
                latestChange='核对西侧分格窗和机箱，按南侧门位衔接院前步道。')
    west['aliases']=list(dict.fromkeys([*west['aliases'],'国际合作部','西小楼南门','航空知识编辑部旧址']))
