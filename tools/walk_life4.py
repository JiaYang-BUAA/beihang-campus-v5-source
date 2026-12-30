"""Observed exterior details at student residences 12 and 16, Xueyuan.

The original signs, wing outlines, arches and registered door locations
remain. No alterations south of the existing north-side sidewalk.
"""
from math import cos,sin,pi
from types import SimpleNamespace
import numpy as np
from shapely.geometry import box
from shapely.ops import unary_union
from refine_xy import Face
from sitekit import Geometry,ROOT,read
from walk_life import replace_detail,views,register
from second_xy import _twelve_gate,_sixteen,_clear_window

FILE='evidence/walk-life4.json'
DATA=read(ROOT/FILE)
GRILLE='#354552'
BRIGHT='#dfdfd3'
OCHRE='stone:#cfae91'
METAL='#b3bdc2'
TREAD='stone:#b2b0a9'


class _Old(Geometry):
    """Select exact existing bracket, step and ramp batches from second_xy."""
    def raw(self,coords,indices,col):
        if self.section=='xy-dorm-12':
            if col not in ('#9aabb0','#303e4d','#36454e'):return
        elif self.section=='xy-dorm-16':
            a=np.asarray(coords)
            x,y,z=a.min(0)
            X,Y,Z=a.max(0)
            if not (Y<1.59 and z>-419.1 and x>36.1 and X<43.8):return
            if col=='#a5a9a8':return  # threshold on the existing door
        super().raw(coords,indices,col)


def _retire(s):
    old=_Old('xueyuan')
    temp=SimpleNamespace(static=old,protect=lambda *a:None)
    _twelve_gate(temp)
    _sixteen(temp)
    # Only the upper rectangle in each of the four side arches. The flat
    # glass would otherwise stick through the intrados near both haunches.
    pane=Geometry('xueyuan')
    pane.begin('xy-dorm-12')
    f=Face(pane,18.,-373.,0,1)
    for k in (-3.5,-2.5,2.5,3.5):
        _clear_window(f,k*3.506,5.057,.25,2.872,1.695)
    return [replace_detail(s.static,old,796),replace_detail(s.static,pane,40)]


def _grille(f,u,y,d,size):
    # The photograph has one small square in the middle, four diagonal
    # corners and an outer border. These remain open above the spandrel.
    a,b=size*.5,size*.131
    for s in (-1,1):
        f.pane(u+a*s,y,d,.028,size+.024,GRILLE)
        f.pane(u,y+a*s,d+.005,size,.028,GRILLE)
        f.pane(u+b*s,y,d+.007,.024,2*b+.023,GRILLE)
        f.pane(u,y+b*s,d+.012,2*b,.024,GRILLE)
        for k in (-1,1):
            f.beam((u+s*b,y+k*b,d-.017),(u+s*a,y+k*a,d-.017),.04,.026,GRILLE)


def _fanlight(f,u):
    base,spring,rad,rise=4.112,4.956,1.452,1.383
    def p(k,d):
        a=k*pi/24.
        return f.p(u+rad*cos(a),spring+rise*sin(a),d)
    # Close the reveal up to the original stepped arch. The fan shares the
    # horizontal edge of the lower window, avoiding a rectangular overlay.
    f.pane(u,(base+spring)/2,.254,2*rad,spring-base,'pane:#324e5f')
    for k in range(24):
        f.g.raw([p(k,.254),p(k+1,.254),f.p(u,spring,.254)],[(0,1,2)],'pane:#364f60')
        f.g.quad(p(k,.253),p(k+1,.253),p(k+1,.634),p(k,.634),'#a68570')
        a=k*pi/24
        b=(k+1)*pi/24
        f.beam((u+rad*cos(a),spring+rise*sin(a),.295),
               (u+rad*cos(b),spring+rise*sin(b),.295),.069,.062,BRIGHT)
    for dx in (-rad,rad):
        f.fin(u+dx,base,spring,.25,.687,'#b79176')
        f.pane(u+dx,(base+spring)*.5,.309,.072,spring-base,BRIGHT)
    for dx in (-.683,.678):
        top=spring+rise*(1-(dx/rad)**2)**.5
        f.pane(u+dx,(base+top)/2,.32,.062,top-base,BRIGHT)
    f.pane(u,5.327,.333,2.784,.088,BRIGHT)
    f.box(u,4.071,.408,2.956,.115,.426,'#b3b4aa')
    f.box(u,4.132,.464,2.975,.059,.532,BRIGHT)
    # The wall-mounted outdoor unit occupies one end of the sill.
    center=u+(.381 if u>0 else -.381)
    _grille(f,center,3.756,.368,.528)
    f.box(center,3.452,.292,.589,.111,.194,'#997c65')


def _outdoor_unit(f,u,y,d,w=.871):
    # Open guard over the outer fan and short braces below the two feet.
    x=u-w*.12
    for k in range(12):
        t=k*pi/6
        T=(k+1)*pi/6
        def r(a,s):
            return f.p(x+s*cos(a),y+s*sin(a),d+.307)
        for radius in (.122,.208):
            f.g.quad(r(t,radius-.008),r(t,radius+.008),
                     r(T,radius+.008),r(T,radius-.008),'#aeb5b3')
        if k%2==0:
            f.beam((x,y,d+.318),(x+.209*cos(t),y+.209*sin(t),d+.318),
                   .012,.019,'#bdc3bd')
    f.bar((x,y,d+.291),(x,y,d+.331),.046,'#acb3b0',8)
    for side in (-1,1):
        a=u+side*w*.367
        f.beam((a,y-.348,d+.069),(a,y-.571,d-.422),.044,.047,'#797f7c')


def _twelve(g):
    g.begin('No. 12 | arched lights, full-width door trim and window guards')
    f=Face(g,18,-373,0,1)
    for k in (-3.5,-2.5,2.5,3.5):
        _fanlight(f,k*3.506)
        _outdoor_unit(f,k*3.506-np.sign(k)*.92,4.198,.651,.907)
    # The centre pair of guard panels is seen below each angled light.
    for sign in (-1,1):
        p=Face(g,18+sign*3.506*.5,-372.234,sign*.328,1)
        # A 10 mm slit between the inherited angled panels exposed the flat
        # elevation behind. Seat a narrow batten at the three floor joints.
        for j in range(3):
            p.box(0,10.382+j*3.424,.058,3.666,.041,.169,'#c29e89')
        for j in range(4):
            y=8.756+j*3.424
            if j<3:
                _outdoor_unit(p,sign*.901,y-.792,.46)
                for k in (1.5,2.5,3.5):
                    _outdoor_unit(f,sign*(k*3.506-.862),y-.781,.637)
            p.box(-sign*.691,y-.907,.163,1.555,.717,.153,'#b7afa5')
            for off in (-.396,.396):
                _grille(p,off-sign*.69,y-.861,.31,.681)
            for off in (-1.441,.051):
                p.box(sign*off,y-.858,.239,.044,.797,.206,'#53606a')
            p.box(-sign*.691,y-1.218,.25,1.521,.053,.157,GRILLE)
            p.pane(0,y-.921,.136,3.208,.081,'#d7ded7')
    for j in (-1.5,-.5,.5,1.5):
        x=3.506*j
        _outdoor_unit(f,x+.61,4.285,.646)
        f.pane(x,6.008,.299,2.985,.125,'#d2c1af')
        f.box(x,4.204,.371,2.883,.069,.393,'#bcbdb7')
    for x in (-1.992,-1.178):_grille(f,x,3.758,.589,.669)
    f.box(-1.591,3.392,.422,1.646,.056,.397,GRILLE)
    for x in (-2.379,-.803):
        f.box(x,3.738,.433,.043,.745,.363,GRILLE)
    # Under the stone lintel, the left opening is a green glazed leaf.
    # Narrow bars above the adjacent tan door are visible, but the small
    # printed labels alongside it are not transcribed.
    f.pane(1.59,1.65,.399,1.47,2.143,'pane:#27413e')
    for x in (.949,2.261):
        f.box(x,1.655,.437,.057,2.244,.062,'#728181')
    f.box(2.603,1.862,.325,.367,.526,.263,'#554c40')
    f.pane(2.605,1.849,.465,.242,.318,'#383c39')
    f.pane(5.136,2.608,.444,1.437,.263,'#684d35')
    f.lines(5.14,1.373,2.473,2.743,.46,16,.024,'#b18f69')
    f.box(3.502,3.092,1.905,6.995,.079,.51,'#d9caaa')
    # Red equipment cabinet in the leftmost bay, no vendor logos.
    f.box(-5.255,2.79,1.524,2.043,.163,.45,'#a44736')
    f.box(-5.255,2.623,1.628,1.973,.314,.058,'#ba5140')
    f.box(-4.768,1.519,1.469,.778,1.782,.125,'#b4b3a4')
    f.pane(-4.76,1.948,1.542,.612,.572,'#43535b')
    f.pane(-4.761,1.983,1.55,.507,.381,'#709297')
    f.pane(-4.767,.996,1.557,.412,.083,'#4b4b47')
    # Broad pale highlights returning over the warm stone piers.
    for x in (-7.046,-3.502,0.,3.502,7.046):
        f.pane(x,.656,2.062,.499,.049,'#967e6d')
        f.box(x,6.556,1.875,.57,.147,.414,OCHRE)
    f.box(0,7.12,2.218,14.714,.084,.302,'#9b8065')
    f.pane(0,7.392,2.162,14.432,.047,'#ae9382')


def _planter(g,x,z,w=4.326):
    # Flush slatted timber boxes flanking the outer ends of the steps.
    # Their bright rims are interrupted at the corner and middle posts.
    depth=1.053
    g.box(x,.456,z,w-.141,.703,depth-.106,'#795132')
    g.box(x,.813,z,w-.207,.131,depth-.212,'#66533b')
    for f,span in ((Face(g,x,z+depth/2,0,1),w),(Face(g,x,z-depth/2,0,-1),w),
                   (Face(g,x+w/2,z,1,0),depth),(Face(g,x-w/2,z,-1,0),depth)):
        count=round((span-.113)/.111)
        for i,u in enumerate(np.linspace(-span*.5+.103,span*.5-.103,count)):
            f.box(u,.515,-.025,.071,.688,.101,('#ae7840','#ab7038','#b78246')[i%3])
        for y in (.276,.695,.86):
            f.box(0,y,.027,span-.019,.085,.096,'#bd8b51')
        if span>2.:
            for u in (-span/2+.019,0,span/2-.019):
                f.box(u,.526,.045,.134,.796,.121,'#a1743c')
                f.box(u,.95,.04,.164,.056,.154,'#d2a868')
    for i in range(22):
        u=x+(i-10.5)*.181
        v=z+sin(i*2.39)*.214
        g.orb(u,.913+.036*cos(i*.841),v,.226,.137,.218,
              ('#657039','#657b38','#738747')[i%3],6,3)
        for side in (-1,1):
            g.orb(u+side*.071,1.03+.044*sin(i),v+.032*side,.054,.045,.063,
                  ('#cb7738','#d6ae4b','#d0b275')[(i+side)%3],5,2)


def _approach(s):
    g=s.static
    g.begin('No. 12 | timber flower boxes and a clear paved approach')
    # Keep every roadside trunk and its canopy together on the north verge.
    # Leave the island of paving in front of the central steps unobstructed.
    for idx,v in ((54,5.461),(55,8.346),(56,32.973)):
        for node in (3,4):
            xyz=s.inst[node][idx]
            assert abs(xyz[2]+367.2)<.01 and 9.4<xyz[0]<30.05
            xyz[0]=v
    g.poly(box(2.819,-372.767,34.287,-368.501),.18,'walk:#a9a8a2',.339)
    for x in np.arange(3.617,33.976,.876):
        if not 13.989<x<16.731:g.flat(x,-369.066,.017,.943,.189,'#928e83')
    for x in (7.863,28.609):
        _planter(g,x,-370.389)
    # The pair of shallow metal drain grilles is visible in the foreground.
    for x in (14.658,16.055):
        g.box(x,.145,-368.922,1.161,.086,.324,'#777871')
        for dx in np.linspace(-.493,.493,10):
            g.flat(x+dx,-368.924,.057,.243,.197,'#464b47')
    for x,z,X in [(-4.1,-372.994,2.817),(34.29,-372.992,63.98)]:
        g.poly(box(x,z,X,-368.502),.073,'lawn:#819453',.218)

def _ramp(g):
    g.begin('No. 16 | supported landing and returning rail ends')
    # One continuous landing under all 21 louvres, instead of a base only
    # below the leftmost blades. Paved apron level is 0.129 in this model.
    a,b=41.204,42.642
    z0,z1=-416.378,-412.183
    g.box(39.541,.296,-417.577,6.226,.448,2.398,TREAD)
    g.box(38.796,.282,-416.191,4.816,.475,.376,TREAD)
    g.box(38.774,.192,-415.811,4.861,.265,.386,TREAD)
    for h,z in ((.51,-416.032),(.314,-415.656)):
        g.flat(38.796,z,4.731,.021,h+.02,'#7e8586')
    # A ruled, opaque wedge resting on the same surface as both legs.
    def h(t):
        return .52+(.129-.52)*(t-z0)/(z1-z0)
    g.quad((a,.52,z0),(a,.129,z1),(b,.129,z1),(b,.52,z0),TREAD)
    for x in (a,b):
        g.quad((x,.061,z0),(x,.061,z1),(x,.129,z1),(x,.52,z0),'#929994')
        for z in np.linspace(z0+.084,z1-.192,4):
            g.pipe((x,h(z)-.026,z),(x,h(z)+.931,z),.029,'#98a4a7',8)
            g.post(x,z,h(z)-.018,h(z)+.046,.065,'#7c878c',8)
        for lift in (.631,.923):
            g.pipe((x,.52+lift,z0),(x,.129+lift,z1),.034,'#b5bdbd',8)
        # Photo shows rounded closed returns at the outer ends of the rails.
        last=(x,.129+.631,z1)
        for i in range(1,9):
            angle=pi*i/8
            pt=(x,.129+.777-.146*cos(angle),z1+.146*sin(angle))
            g.pipe(last,pt,.034,'#b5bdbd',8)
            last=pt
    for z in np.linspace(z0+.336,z1-.421,7):
        g.quad((a+.094,h(z)+.009,z),(b-.094,h(z)+.009,z),
               (b-.094,h(z+.019)+.009,z+.019),(a+.094,h(z+.019)+.009,z+.019),'#a0a29c')
    # Two joints return over the face of the entrance header into the soffit.
    f=Face(g,39.5,-419.,0,1)
    for u in (-2.232,0.,2.232):
        f.pane(u,3.721,2.172,.024,.33,'#6d767b')
    for u in (-1.309,1.313):
        f.pane(u,3.879,2.308,.021,.31,'#606969')
    for u in (-3.243,3.243):
        f.pane(u,2.157,2.032,.344,.027,'#778083')
        f.pane(u,4.249,2.032,.344,.027,'#778083')
    # The darker louvers return along both jambs, stopping below the four
    # existing downlights. No change to the entry, blade spacing or sign.
    for d in (.781,1.017,1.246,1.474,1.697,1.914):
        f.box(-3.049,2.014,d,.115,3.031,.063,'#828e93')
    f.box(1.014,.571,.813,4.241,.109,.414,'#9ca5a6')
    f.box(0,5.691,1.263,1.718,.379,1.69,'#8c9495')
    f.pane(0,5.687,2.117,1.594,.32,'#5c6972')
    for k in range(3):
        f.box(0,5.584+k*.104,2.134,1.622,.036,.094,METAL)
    for u,w in ((-2.716,.401),(-1.946,.933)):
        f.pane(u,1.92,.656,w,2.568,'pane:#24363b')
        f.pane(u,.617,.673,w,.074,'#6c7776')
        f.pane(u,3.184,.671,w,.058,'#5c6668')
    for u in (-3.826,3.826):
        f.box(u,5.698,.488,1.358,.422,.605,'#bac5c8')
        f.pane(u,5.72,.806,1.309,.024,'#778086')


def _red(g,x,z,X,Z):
    # A thin band of clipped burgundy shrubs runs beside the west wall and
    # along the outside of the small lawn in the autumn panorama.
    length=((X-x)**2+(Z-z)**2)**.5
    ax=(X-x)/length
    az=(Z-z)/length
    rng=np.random.default_rng(round(abs(z*17.41+x*1.18)))
    points=[]
    for k in np.linspace(0,length,round(length/.229)+1):
        v=.606+.025*np.cos(2.916*k)+rng.uniform(-.024,.032)
        point=[]
        for off,y in ((-.311,.147),(-.391,.309),(-.33,v-.06),(-.146,v),
                      (.141,v+.018),(.328,v-.034),(.378,.326),(.339,.148)):
            dx=k+rng.uniform(-.029,.024)
            t=off+rng.uniform(-.017,.016)
            point.append((x+dx*ax-t*az,y+rng.uniform(-.019,.022),z+dx*az+t*ax))
        points.append(point)
    for p,q in zip(points,points[1:]):
        for i in range(7):
            shades=('#8e4e31','#984e31','#8e5634','#846437') if 1<i<5 else (
                '#754331','#763e2a','#68422a','#6f5330')
            g.quad(p[i],q[i],q[i+1],p[i+1],shades[int(rng.integers(4))])
    for p in (points[0],points[-1]):
        g.raw(p,[(0,k,k+1)for k in range(1,len(p)-1)],'#765338')
    for i,k in enumerate(np.linspace(.025,length-.025,round(length/.237))):
        off=rng.uniform(-.348,.348)
        u=x+k*ax-off*az
        v=z+k*az+off*ax
        s=rng.uniform(.149,.221)
        g.orb(u,.54+rng.uniform(-.039,.052),v,s,.118+rng.uniform(-.02,.039),s*.914,
              ('#915537','#985f37','#865735','#76452d','#72512d','#77552e')[i%6],7,3)


def _west(g):
    g.begin('No. 16 | west wall hedge, clipped lawn and saucer lamps')
    lawn=unary_union([box(1.26,-441.045,11.986,-413.768),box(11.278,-441.045,62.962,-438.331)])
    lawn=lawn.difference(box(11.241,-418.861,13.,-415.632))
    g.poly(lawn,.137,'lawn:#829954',.293)
    g.poly(lawn.difference(lawn.buffer(-.18,join_style=2)),.174,'stone:#bdbbb2')
    # Close the narrow recess between the ground and the existing end cap.
    g.box(11.92,.037,-428.5,.794,.216,19.176,'#8c969a')
    g.box(37.468,.059,-438.265,51.064,.238,.706,'#959da1')
    for x,z,X,Z in [(10.863,-437.981,10.863,-419.364),
                    (2.046,-440.13,2.046,-414.713),
                    (2.437,-414.564,11.096,-414.564),
                    (2.463,-440.184,61.768,-440.184)]:
        _red(g,x,z,X,Z)
    # Simple disc-shaped heads and narrow dark poles in the west lawn.
    for x,z in [(9.957,-431.448),(9.989,-421.382)]:
        g.post(x,z,.067,.286,.148,'#666a64',8)
        g.post(x,z,.25,3.143,.053,'#4d5450',8)
        g.post(x,z,3.084,3.143,.21,'#b4b3a8',12)
        g.post(x,z,3.133,3.215,.346,'#4c5153',16)
    # Slim panel joints across the two darker vertical returns.
    f=Face(g,37.5,-438.,0,-1)
    for u in (-15.03,15.033):
        for k in range(1,12):
            f.pane(u,.245+k*1.603,1.422,.684,.028,'#4c5d63')
    # Low green hedge beside the ramp as seen in the university close-up.
    for x,X in [(30.884,35.277),(43.666,47.849)]:
        g.poly(box(x,-418.688,X,-417.724),.205,'stone:#b9b9aa',.171)
        g.poly(box(x+.094,-418.602,X-.094,-417.815),.215,'lawn:#65794a')
        for i,xx in enumerate(np.linspace(x+.262,X-.242,13)):
            g.orb(xx,.382+sin(i*2.48)*.036,-418.231,.309,.264,.337,
                  ('#536b3c','#637846','#5b713d')[i%3],7,4)


def build(s):
    assert s.key=='xueyuan'
    old=_retire(s)
    _twelve(s.static)
    _approach(s)
    _ramp(s.static)
    _west(s.static)
    s.notes.append(dict(section='North campus residences | photo-backed entrance details',
         replaced=old,rampLevels=[.52,.129],eastRampWidth=1.438,source=FILE))
    return views(DATA,'walklife4')


def catalog(byid,add,ref,pose):
    # Keep registered footprints, the existing spelling of both buildings
    # and the original two entrance views.
    register(byid,ref,DATA,'WALKLIFE4',{k:byid[k]['foot'][0]['shell']for k in DATA['buildings']})
