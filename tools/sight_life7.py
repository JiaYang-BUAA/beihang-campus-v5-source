"""Open brick pad, sloping double row and gated shelter in the second precinct."""
import numpy as np
from shapely.geometry import box
from sitekit import ROOT, read
from refine_xy import Face
from walk_life import views
from sight_life import refs
from sight_life6 import GROUND,STEEL,TRIM,GLAZE,BID,retire,pad,scooters,arch,grille,rack

FILE='evidence/sight-life7.json'
DATA=read(ROOT/FILE)
OLD=[(-470.2,-230.17,14.86,3.95,2180),(-419.65,-256.5,5.72,14.28,4544),
     (-347.67,-324.62,9.69,2.71,204)]


def _light(g,x,z,base,h):
    g.post(x,z,base-.034,h,.045,'#414c4d')
    g.post(x,z,base-.021,base+.204,.116,'#46504d')
    g.post(x,z,h-.227,h+.187,.128,'#d1ccac',9)
    for a in np.arange(0,2*np.pi,.782):
        g.post(x+.121*np.cos(a),z+.121*np.sin(a),h-.254,h+.208,.014,'#666e68',5)
    g.post(x,z,h+.184,h+.238,.312,'#5e6969',14)
    g.post(x,z,h+.216,h+.349,.103,'#434c4f')


def _red(s):
    g=s.static
    g.begin('No. 211 | open terracotta parking bay with yellow perimeter')
    # Shift the strip northward off the existing raised east-west footway.
    f=Face(g,-347.67,-326.838,0,1)
    y=.266
    pad(s,f,-6.218,6.23,-2.978,2.625,.253)
    g.poly(box(-352.876,-328.852,-342.464,-324.737),y,'tile:#b77560',.015)
    for z in np.arange(-328.592,-324.754,.273):g.flat(-347.67,z,10.401,.013,y+.005,'#986557')
    for x in np.arange(-352.388,-342.483,.468):g.flat(x,-326.797,.012,4.082,y+.007,'#a77363')
    g.poly(box(-352.647,-328.635,-342.651,-324.949).difference(
        box(-352.521,-328.514,-342.789,-325.078)),y+.011,'#d7ad55')
    for x in (-4.541,0.,4.543):f.box(x,.948,-.034,.096,1.399,.085,'#566162')
    f.box(.0,1.524,-.042,9.185,.121,.116,'#9d9c88')
    for x in np.arange(-4.283,4.379,.889):
        f.box(x,1.518,.028,.222,.115,.122,'#adb5ac')
        f.pane(x,1.509,.099,.107,.077,'#55665d')
    f.box(4.438,1.118,.049,.488,.565,.284,'#c8c4b0')
    f.pane(4.438,1.145,.201,.428,.444,'#d9d8c7')
    f.pane(4.34,1.167,.214,.053,.11,'#555b51')
    scooters(s,f,[-3.252,-2.184,.024,1.414,2.481,3.574],.984,-1,y,seed=3)
    scooters(s,f,[-2.934,-.427,1.238,3.172],-1.037,1,y,seed=1)
    _light(g,-352.558,-325.577,y,2.704)
    g.poly(box(-352.86,-329.738,-342.611,-328.929),.359,'#5c7943',.492)
    for k,x in enumerate(np.arange(-352.39,-342.782,.579)):
        g.orb(x,.627+.057*np.sin(k),-329.342,.728,.446,.418,
              ('#748e3e','#80a647','#769740')[k%3],6,3)


def _flat(s):
    g=s.static
    g.begin('Nos. 203 and 204 | translucent single-slope roof and cantilever posts')
    f=Face(g,-470.2,-230.17,0,1)
    pad(s,f,-7.864,7.846,-2.428,2.692)
    pad(s,f,-8.325,8.525,2.693,9.295,.137)
    # Both long sides remain open. A single cantilever spine supports
    # the shallow sheet just above the central rail.
    def h(d):return 2.886+.113*d
    for j in range(12):
        a=-7.43+14.86*j/12
        b=-7.43+14.86*(j+1)/12
        g.quad(f.p(a,h(-2.04),-2.04),f.p(a,h(2.04),2.04),
               f.p(b,h(2.04),2.04),f.p(b,h(-2.04),-2.04),GLAZE[j%3])
    for d in (-2.035,-.675,.675,2.035):
        f.box(0.,h(d)-.047,d,14.912,.089,.079,TRIM)
    for i,u in enumerate(np.linspace(-7.377,7.377,13)):
        f.beam((u,h(-2.042)-.017,-2.042),(u,h(2.042)-.017,2.042),.066,.053,TRIM)
        if i%3:continue
        f.box(u,1.521,.022,.135,2.76,.115,STEEL)
        for d in (-1.123,1.123):
            f.beam((u,1.82,.023),(u,h(d)-.078,d),.059,.073,STEEL)
    rack(f,-7.168,7.167,.035,1)
    for side in (-1,1):
        scooters(s,f,[-6.488,-5.293,-3.753,-1.734,-.563,1.897,3.056,5.185,6.338],side*1.15,-side,seed=side+4)
    for u in np.arange(-7.778,7.833,.614):f.blade(u,.185,-2.421,2.676,.018,'#a7a8a1')
    for u in (-4.982,3.862):
        f.box(u,.549,2.411,.617,.759,.537,'#4e8674')
        f.box(u,.955,2.411,.675,.066,.584,'#4d7a6b')


def _gate(s):
    g=s.static
    g.begin('No. 205 | split entry, fixed cyan panel and framed end gate')
    f=Face(g,-419.65,-256.5,-1,0)
    pad(s,f,-7.481,7.315,-3.064,3.094)
    pad(s,f,7.316,13.69,-4.652,3.369,.149)
    arch(f,14.28,5.72,3.605,2.822,.686)
    for sign in (-1,1):
        grille(f,-6.982,6.988,2.759*sign)
        rack(f,-6.751,6.748,2.472*sign,-sign)
        scooters(s,f,[-5.917,-4.757,-3.808,-1.788,-.72,1.471,2.722,4.063,5.244],1.511*sign,sign,seed=sign+1)
    for z in (-249.354,-263.653):
        out=1 if z>-256 else -1
        end=Face(g,-419.65,z,0,out)
        grille(end,.307,2.711,0.)
        end.box(-.372,1.442,0,1.335,2.486,.083,'#5897a1')
        end.pane(-.36,1.468,.052,1.216,2.286,'#43a4b5')
        end.box(-.356,1.429,.057,1.357,.075,.056,TRIM)
        for x in (-1.038,.295,2.691,-2.694):
            end.box(x,1.498,.076,.079,2.682,.098,STEEL)
        if out>0:
            for h in (1.862,1.993):
                end.bar((.252,h+.137,.123),(2.716,h-.203,.123),.021,'#af4133')
            end.box(.782,1.856,.183,.244,.334,.082,'#b34336')
    # Public pavement edge and ground lamp. No occupation of the drive
    # west of the hedge and no closed gate across the pedestrian opening.
    _light(g,-422.431,-248.443,.148,2.931)
    g.poly(box(-422.927,-263.544,-422.606,-249.217),.628,'#5d7442',.771)
    for z in np.arange(-263.124,-249.3,.777):
        g.orb(-422.78,.654,z,.232,.324,.753,'#668046',6,3)


def build(s):
    assert s.key=='xueyuan'
    n=retire(s,OLD,'Second precinct | apron crossing the walk and older cycle proxies')
    for fn in (_red,_flat,_gate):fn(s)
    s.notes.append(dict(section='Second precinct | open, cantilevered and gated charging spaces',
                        source=FILE,retired=n))
    return views(DATA,'sightlife7')


def catalog(byid,add,ref,pose):
    for num,source,note in (
        ('13','brick','南侧的露天停车位用黄线圈出，浅红铺地一角有一盏深色庭灯。'),
        ('19','gate','西侧拱棚的青色隔板一侧是窄栅门，另一侧留出开口。'),
        ('21','flat','与 204 住宅之间有一处薄板车棚，中间一排支柱，两侧都有停放空间。')):
        b=byid[BID+num]
        refs(b,ref,'SIGHTLIFE7',DATA,[source,'plan'])
        b['work']+=note
        b['latestChange']=note
        b['limits']+=DATA['limits']
        b['geometryUpdated']=True
