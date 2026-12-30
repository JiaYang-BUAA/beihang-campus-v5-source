"""Hangzhou wetland park, west garden between the two pedestrian bridges."""
import numpy as np
from math import pi, sin, cos
from sitekit import Point, Polygon, LineString, rect, sh, smooth, parts
from observed_verges import vertical_groups
from observed_crossings import _original_colour
from ground_hz import retire
from sight_hz import shots, WALKS, western
from site_bridges import link, LINKS

FILE='evidence/sight-hz2.json'
END=.639
H=.658
WEST=(-48.9205,56.74)
STONE=(-261.77,2.428)
ARC=(-226.36,51.307,9.152,-2.62,-.59)
ARCHES=((-242.,-16.,0.,9.71),(-213.,-33.45,pi/2,8.84),(-209.13,39.54,pi*.61,8.84))


def _road(s):
    """Clip the old straight road in z. Preserve both original remote ends."""
    g=s.static
    g.begin('hz-west-garden-canal')
    saved=[]
    count=[0]
    def select(m,t,lo,hi,c):
        x,y,z=lo.T
        X,Y,Z=hi.T
        if m==11:
            hit=(x>-282.2)&(X<-278.9)&(z>-55.1)&(Z<64.0)&(
                abs(abs(t[:,:,1]-.112)-.008)<.0001).all(1)
            count[0]+=int(hit.sum())
            return hit
        hit=(x>-290.30)&(X<-271.13)&(z>-233.59)&(Z<254.16)&(
            abs(abs(t[:,:,1]-.0698)-.035)<.0001).all(1)
        if hit.any():saved.extend(t[hit].astype(float))
        return hit
    s.edit({11,12},select,'Wetland | omit former through road between the two footbridges')
    if len(saved)!=12 or count[0]!=204:raise ValueError(('West garden clipping',len(saved),count))
    color='road:'+_original_colour(s,12)
    for side,bound in zip((-1,1),WEST):
        ends=[]
        for tri in saved:
            out=[]
            for a,b in zip(tri,np.roll(tri,-1,axis=0)):
                first=side*(a[2]-bound)>0
                if first:out.append(a)
                if first!=(side*(b[2]-bound)>0):
                    v=a+(b-a)*((bound-a[2])/(b[2]-a[2]))
                    out.append(v)
                    ends.append(v)
            if out:g.raw(out,[[0,j-1,j]for j in range(2,len(out))],color)
        x,y,_=np.min(ends,axis=0)
        X,Y,_=np.max(ends,axis=0)
        g.quad((x,y,bound),(X,y,bound),(X,Y,bound),(x,Y,bound),color)
        # The photographic record stops at the bridge rails. Carry the
        # remaining old street up to the outside of the bridge landing.
        u=bound+side*5.53
        def level(x):return END+(.86-END)*(-272.048-x)/19.372 if side<0 else END+(.862-END)*(-272.029-x)/16.461
        g.quad((x-.25,Y+.003,u),(X+.25,Y+.003,u),(X+.18,level(X+.18),bound),
               (x-.18,level(x-.18),bound),'walk:#bdbdb2')
        for a,b in ((x-.25,x-.18),(X+.25,X+.18)):
            g.quad((a,Y+.003,u),(b,level(b),bound),(b,-.068,bound),(a,-.068,u),'#8d8b7e')
    return count[0]+len(saved)


def _approaches(s):
    # The canal spans retain the old centres, widths and crowns. Raise the
    # garden-side end of BOTH ramps and their rails in the same operation.
    rows=[q for q in LINKS if q[0] in ('HZ-W2','HZ-W3')]
    assert len(rows)==2
    g=s.static
    def old(g):
        for row in rows:link(g,*row)
    n=retire(g,old,'HIC | west bank, north and east crossings')
    g.begin('hz-west-through-footbridges')
    for row in rows:
        link(g,*row[:-2],END,row[-1])
        _,_,z,_,x,_,_,w,*_=row
        # Taper each stone bridge apron to the narrower garden walk.
        points=[(x,END,z-w/2),(x,END,z+w/2),(x+2.655,H,z+1.583),(x+2.655,H,z-1.583)]
        g.quad(*points,'walk:#cecec1')
        for a,b in zip(points,np.roll(points,-1,axis=0)):
            g.quad(a,b,(b[0],-.066,b[2]),(a[0],-.066,a[2]),'#a4a39a')
    return n


def _garden(g):
    g.begin('hz-west-garden-loop')
    # Shore rises towards the loop. The outer canal and both existing
    # ramps are retained. No new grass or walk extends into the canal.
    def land(A,B):
        (x,h),(X,H)=A,B
        g.quad((x,h,-41.9075),(x,h,49.51),(X,H,49.51),(X,H,-41.9075),'lawn:#87a452')
    land((-288.513,.193),(-278.35,.53))
    land((-278.35,.53),(-270.591,.548))
    # Small groups of low bank shrubs sit along the path at the canal.
    for z,w in ((-45.414,7.013),(53.125,7.23)):
        g.poly(rect(-272.018,z-w/2,-260.639,z+w/2),.511,'lawn:#829e4a',.599)
    # The western walk shares its top and paving edge with the main garden.
    west=western()
    for j,c in enumerate(WALKS[:2]):
        route=LineString(smooth(c,3)).simplify(.025)
        for u in np.arange(.81,route.length-.55,2.089):
            a,b=route.interpolate(u-.024),route.interpolate(u+.024)
            norm=np.array([a.y-b.y,b.x-a.x])
            norm/=np.linalg.norm(norm)
            mid=np.array(route.interpolate(u).coords[0])
            if mid[0]<-269.3 and abs(mid[1])>41.:continue
            g.stroke(*(mid-norm*(1.125+j*.145)),*(mid+norm*(1.125+j*.145)),H+.004,.029,'#a6a89f')
    # A single low horizontal pale stone, profile fitted to the oblique
    # photograph. The carving cannot be resolved, so no lettering is drawn.
    X,Z=STONE
    g.box(X,.633,Z,1.312,.215,13.41,'#867d6a')
    g.box(X,.757,Z,1.089,.071,13.118,'#a69886')
    front=np.array([[.05,.779],[.415,1.668],[.741,1.944],[1.078,2.044],
                   [2.429,2.145],[6.815,2.11],[10.16,2.167],[12.287,2.052],
                   [12.794,1.86],[13.113,1.432],[13.176,.779]])
    front[:,0]+=Z-6.61
    a=[(X-.414,h,z) for z,h in front]
    b=[(X+.389,h-.019,z-.039)for z,h in front]
    ix=[[0,j-1,j]for j in range(2,len(front))]
    g.raw(a,ix,'#c6c5bb')
    g.raw(b,np.array(ix)[:,::-1],'#b1aca0')
    for j in range(1,len(a)):
        g.quad(a[j-1],a[j],b[j],b[j-1],'#dedbc8'if 3<=j<=7 else'#b1ada1')
    for i,(x,z,r,k)in enumerate(((-265.7,-10.82,3.27,5.92),(-265.385,14.185,3.67,6.026))):
        def ell(r,k):
            return Polygon([(x+r*cos(a),z+k*sin(a))for a in np.linspace(0,pi*2,33)[:-1]])
        g.poly(ell(r+.113,k+.123),.666,'#a5a192',.153)
        g.poly(ell(r,k),.706,'#746954',.069)
    return west



def _island(g):
    g.begin('hz-white-bridge-island')
    # The pale fan adjoins the east quadrant of the old annular walk.
    # Retain the central tree, grass disk and the dark crescent on the bank.
    centre=Point(-219.73,-8.21)
    fan=Polygon(smooth([(-219.428,-19.55),(-212.217,-21.203),(-205.967,-19.24),
                       (-203.24,-16.057),(-205.48,-12.426),(-206.1,-7.4),
                       (-204.537,-3.66),(-204.98,-1.256),(-208.064,1.925),
                       (-212.815,3.003),(-219.89,3.18),(-219.428,-19.55)],3))
    drum=centre.buffer(8.737,quad_segs=24)
    finish=fan.difference(drum)
    g.poly(finish.buffer(.106,quad_segs=3),.674,'#b6b7aa',.168)
    g.poly(finish,.684,'walk:#dedbc8')
    for j,x in enumerate(np.arange(-219.017,-203.,1.409)):
        joint=rect(x,-22.,x+.025,4.).intersection(finish)
        g.poly(joint,.688,'#bdbbad')
    for z in np.arange(-20.,3.021,2.39):
        g.poly(rect(-220.,z,-202.,z+.018).intersection(finish),.69,'#c7c6b9')
    g.arc(-219.73,-8.21,8.729,.699,.203,'#b6b5aa',n=96)
    # Crescent planting left in the fan has a stone curb, visibly below
    # the open panorama of the lawn. It stays on the dry side of the pond.
    bed=Polygon(smooth([(-203.33,-16.165),(-205.273,-12.793),(-205.979,-8.053),
                        (-204.973,-4.648),(-204.055,-3.164),(-202.898,-6.633),
                        (-202.137,-10.98),(-203.33,-16.165)],3))
    g.poly(bed,.73,'#939489',.226)
    g.poly(bed.buffer(-.164,quad_segs=3),.758,'#788345',.043)


def _arch(g):
    g.begin('hz-white-bridge-walk')
    for x,z,phi,L in ARCHES:
        def p(u,v,y):return x+u*cos(phi)-v*sin(phi),y,z+u*sin(phi)+v*cos(phi)
        # The actual arches and the light solid parapets remain. Mark out
        # light transverse stone courses on the walking surface only.
        for i in range(2,40,2):
            u=(i/40-.5)*L
            h=.835+1.009*(1-(u*2/L)**2)
            slope=-8*1.009*u/L**2
            g.quad(*[p(u+d,v,h+.008+slope*d)for d,v in
                     ((-.013,-1.142),(-.013,1.142),(.013,1.142),(.013,-1.142))],'#a9aca4')
        for k in (-1,1):
            # The last abutment is ~.10 above the old horizontal path.
            # Each hand-off is a supported slope, not a hanging line.
            a,b=k*(L*.5+.874),k*(L*.5+2.445)
            feet=[p(a,-1.331,.771),p(a,1.331,.771),p(b,1.48,.673),p(b,-1.48,.673)]
            g.quad(*feet,'walk:#cbcbbf')
            for u,v in zip(feet,np.roll(feet,-1,axis=0)):
                g.quad(u,v,(v[0],.493,v[2]),(u[0],.493,u[2]),'#b1b0a4')


def _shelf(s):
    g=s.static
    g.begin('hz-white-bridge-curved-deck')
    x,z,r,a,b=ARC
    def q(d,u):return np.array([x+d*cos(u),z+d*sin(u)])
    def p(d,u,h):return (x+d*cos(u),h,z+d*sin(u))
    arc=np.linspace(a,b,57)
    # A low dark curved shelf visible to the right of the bridge. Two
    # tails connect to the low path behind the half-round planted centre.
    edge=np.array([q(r,u) for u in arc])
    inside=np.array([q(r-2.715,u)for u in arc[::-1]])
    front=Polygon(np.vstack([edge,[(-217.834,48.759),(-220.991,48.878)],inside,
                              [(-231.718,49.015),(-234.926,48.942)]]))
    assert front.is_valid
    g.poly(front,.789,'#674539',.316)
    for j,u in enumerate(np.arange(x-r,x+r,.221)):
        slab=rect(u+.003,z-r-.036,u+.211,z-.1).intersection(front)
        g.poly(slab,.81,('#906048','#925e46','#a16a51','#93674d')[j%4])
    for u,h in ((r-.132,.824),(r-2.611,.83)):
        g.arc(x,z,u,h,.184,'#744934',a,b,56)
    for u in np.linspace(a,b,12):
        g.post(*q(r-.297,u),.784,1.795,.041,'#aeb4b3',6)
        g.post(*q(r-.297,u),.808,.874,.067,'#7e847f',6)
    for h,R,col in ((.997,.014,'#888d87'),(1.249,.014,'#8d948a'),(1.492,.016,'#a1a69f'),(1.791,.037,'#ae9a81')):
        for u,v in zip(arc[::2],arc[2::2]):
            # Small straight-sided horizontal ribbons avoid hundreds
            # of tiny tube caps on the three inner rails.
            for d in (r-.297-R,r-.297+R):
                g.quad(p(d,u,h-R),p(d,v,h-R),p(d,v,h+R),p(d,u,h+R),col)
            g.quad(p(r-.297-R,u,h+R),p(r-.297-R,v,h+R),
                   p(r-.297+R,v,h+R),p(r-.297+R,u,h+R),col)
    for l,r,z1,z2 in ((-234.803,-231.822,48.498,50.248),(-220.938,-217.894,48.479,50.316)):
        g.quad((l,.823,z1),(r,.823,z1),(r,.675,z2),(l,.675,z2),'walk:#ae8365')
        for X in (l,r):
            g.quad((X,.823,z1),(X,.675,z2),(X,.514,z2),(X,.514,z1),'#855d46')
        g.quad((l,.675,z2),(r,.675,z2),(r,.524,z2),(l,.524,z2),'#8f654a')
    # Only remove complete earlier blades that actually hit the shelf.
    def reeds(m,t,lo,hi,c):
        u,h,v=lo.T
        U,H,V=hi.T
        hit=(u>-237.)&(U<-214.)&(v>40.)&(V<49.41)&(abs(h-.599)<.00008)&(H>.636)
        if hit.any():hit[hit]=sh.intersects(sh.polygons(t[hit][:,:,[0,2]]),front.buffer(.031))
        return hit
    s.edit({70},reeds,'Wetland | old grass at the southern landing')
    return front

def _plant(s,west,front):
    # One original tree obstructed the visible open lawn in front of the
    # stone. Place the intact stem/crown pair in the south planted tip.
    for members in vertical_groups(s.key,s.inst):
        if members[0]==(3,642):
            assert np.linalg.norm(s.inst[3][642,[0,2]]-[-267.719,-3.3363])<.001
            for n,j in members:s.inst[n][j,[0,2]]=[-265.91,13.946]
            break
    else:raise ValueError('West garden tree pair missing')
    g=s.static
    g.begin('hz-west-garden-planting')
    # Four low independent bushes cross the recovered paths. The four
    # earlier shrubs in the middle of the circular island move to its
    # eastern crescent, leaving the lawn around the tree clear.
    shifts={(5,305):(-276.414,-4.496),(6,310):(-275.957,-5.934),
            (4,311):(-260.209,34.496),(5,307):(-260.191,33.059),
            (4,309):(-204.661,-11.949),(5,303):(-205.07,-10.457),
            (5,304):(-205.145,-8.97),(6,309):(-205.013,-7.524)}
    for (n,i),(x,z) in shifts.items():
        X,y,Z=s.inst[n][i]
        assert abs(y-.78)<.001
        assert west.distance(Point(X,Z))<.05 or np.hypot(X+219.73,Z+8.21)<8.669
        s.inst[n][i]=[x,.96 if x>-215. else .751,z]
    for x,z,r,k in ((-265.7,-10.82,3.27,5.92),(-265.385,14.185,3.67,6.026)):
        for j,u in enumerate(np.arange(31)*2.399):
            a=np.sqrt((j+.33)/31.)
            X=x+(r-.58)*a*cos(u)
            Z=z+(k-.628)*a*sin(u)
            s.place('Privet',X,.697,Z,u,1.428+.389*cos(u*6.27))
        for j,u in enumerate(np.linspace(0,pi*2,26,endpoint=False)):
            s.place('Tuft',x+(r-.12)*cos(u),.683,z+(k-.128)*sin(u),u,1.719)
    for j,u in enumerate(np.arange(21)*2.399):
        x=-203.699+.767*cos(u)
        z=-9.77+4.63*sin(u)
        s.place('Privet',x,.731,z,u,.929+.333*sin(u*4.084))
    rng=np.random.default_rng(325174)
    for i,z in enumerate(np.linspace(-40.14,47.17,62)):
        x=-286.109+.418*sin(i*.213)+rng.uniform(-.701,.928)
        z+=rng.uniform(-.216,.117)
        y=.193+.337*((x+288.513)/10.163)
        s.place('Privet',x,y-.018,z,i*.752,1.84+.418*cos(i*1.838))
        s.place('Tuft',x+1.028,y+.019,z-.36,i,1.865+.274*cos(i))
        if i%5 in (1,3):
            s.place('Privet',x+1.343,y+.028,z+.736,i,.93+.328*cos(i*3.453))
    # The light garden lamps have slim pale shafts and paired short arms.
    def light(g):
        g.post(0,0,-.019,.302,.091,'#a7a59c')
        g.post(0,0,.291,2.872,.054,'#cecdc7')
        for k in (1,-1):
            g.box(0,2.786,k*.146,.084,.072,.239,'#a9adac')
            g.box(0,2.806,k*.291,.249,.133,.283,'#efead9')
            g.box(0,2.884,k*.291,.262,.028,.301,'#9d9b92')
    kit=s.kit('West garden | short garden lamp',light)
    for x,z in ((-271.752,-3.694),(-271.011,11.952),(-265.846,19.786),(-265.056,-17.497)):
        assert west.distance(Point(x,z))>.12,(x,z)
        s.place(kit,x,.536,z)
    # Existing low path lamps seat on land outside new paths / platforms.
    lamps=s.places['Low path light']
    for i,(x,z) in {13:(-254.042,-13.374),19:(-229.98,47.436),
                    29:(-203.055,-13.373),30:(-206.176,2.554)}.items():
        u,y,v,a,k=lamps[i]
        assert np.hypot(x-u,z-v)<6.59
        assert front.distance(Point(x,z))>.2 and west.distance(Point(x,z))>.188,(i,x,z)
        lamps[i]=(x,.754 if i==29 else .538,z,a,k)


def build(s):
    if s.key!='hangzhou':return []
    g=s.static
    removed=_road(s)
    rebuilt=_approaches(s)
    west=_garden(g)
    _island(g)
    _arch(g)
    front=_shelf(s)
    _plant(s,west,front)
    s.notes.append(dict(section='Hangzhou | west garden and wetland bridges',evidence=FILE,
        roadAndPaintRemoved=removed,canalEnd=END,updatedApproaches=['HZ-W2','HZ-W3'],
        reissuedBridgeFaces=rebuilt,tree=[642],note='按西向航拍恢复两座长桥间的绿地环路、浅石和种植岛，衔接三座白色小桥，补南岸弧形亲水台。'))
    return shots(FILE,[
        ('HZ-WET','garden',[-245.387,1.987,2.18],[-332.495,24.138,5.052],41,1.65),
        ('HZ-WET','stone',[-257.338,1.448,1.648],[-296.947,6.269,3.131],39,1.65),
        ('HZ-W3','arrive',[-266.663,1.117,-33.808],[-291.502,8.537,-48.391],51,1.52),
        ('HZ-W2','loop',[-263.979,.837,29.378],[-290.742,42.103,58.231],55,1.56),
        ('HZ-WET','island',[-216.641,.801,-9.361],[-222.499,48.771,8.482],50,1.6),
        ('HZ-WET','white',[-208.082,1.726,39.479],[-237.839,2.567,34.627],46,1.61),
        ('HZ-WET','pier',[-225.691,1.144,46.068],[-234.384,10.706,29.324],51,1.57)])


def catalog(byid,add,ref,pose):
    for key,title in (('HZ-W2','西2门进园步道'),('HZ-W3','西3门桥头步道'),('HZ-WET','湿地园西侧环路')):
        b=byid[key]
        text=('恢复过河桥头之间的滨水庭院和浅色景石，补白桥引道、树岛扇形铺地与南岸弧形木台。'if key=='HZ-WET' else
              '接顺西侧人行桥靠湿地园的引坡，循浅色步道可绕过草地。')
        b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
                 limits=b.get('limits','')+'步道和浅石按航拍近似定位，桥头高程按模型地面衔接。')
        aliases=[title]+(['湿地园景石','湿地园白桥','湿地园树岛','湿地园南岸木台']if key=='HZ-WET'else[])
        b['aliases']=list(dict.fromkeys([*aliases,*b.get('aliases',[])]))
