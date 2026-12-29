"""Shahe no. 8. A two-sided court entrance and two visible returns.

The 2018 and 2020 doorway photographs are the same view. The arcade is
located by the cross-street panorama and the indexed corner fit. The
inner west court is visible from above only. No current occupier is named.
"""
from collections import Counter
from pathlib import Path
import json
import numpy as np
from sitekit import Geometry,rect
from site_southwest import Face
from refine_sh import _Face
import site_east_portico as original

FILE='evidence/court-sh3.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
PALE='#c8cec8'
PIER='greybrick:#858681'
RUST='#764337'
BRONZE='steel:#6b6057'
STEEL='steel:#969d9c'
COLD='pane:#30434a'
TERRACE=.994
ENTRANCE='JK214 | eastern portal, stair light, sheltered glass'
STAIRS='JK214 | south wing north-facing grid and steps'
WEST='JK214 | east bar and bridge'


def _retire(g):
    # Match every old part down to its vertex ordering. Retain the two
    # tilted upper windows, stone outer pier, original rail on the far
    # side of the flight, all 17 treads and every opening of the upper grid.
    old=Geometry('shahe')
    def collect(section,ref,keep):
        old.begin(section)
        for mat,parts in ref.parts.items():
            for t in parts:
                if keep(mat,t):
                    old.parts[mat].append(t)
                    old.stats[section]+=len(t)
    src=Geometry('shahe')
    original.front(src,Face)
    remove=set(('#a1a49d #744438 #384651 pane:#314553 pane:#5c737b #9aa49f '
                '#bec1b8 #82776c #967266 #874d3d #7b493c').split())
    # Only the middle pier obstructs the architrave in the street view.
    collect(ENTRANCE,src,lambda mat,t:mat in remove or
        (mat in (PIER,'#757e7d') and -201.37<t[:,:,0].min()<-200.98))
    src=Geometry('shahe')
    original.link(src,Face)
    collect(STAIRS,src,lambda mat,t:mat in ('#42555e','#617179') or
        (mat in ('#728085','#67787f') and t[:,:,0].min()>-197.44))
    old.begin(WEST)
    Face(old,-242.42,0,'w').bays(373.23,388.85,18.78,4,4)
    inset=Face(old,-219.7,0,'w')
    inset.glass(350.51,372.18,3.231,15.614,13,6,'#526b73','#c7cfcc')
    for y in (3.201,7.351,11.497,15.617):
        inset.line(350.3,372.55,y,.27)
    for mat,parts in old.parts.items():
        need=Counter(v.tobytes() for v in parts)
        left=[]
        for t in g.parts[mat]:
            key=t.tobytes()
            if need.get(key,0):
                need[key]-=1
            else:
                left.append(t)
        assert not +need,mat
        if left:
            g.parts[mat]=left
        else:
            del g.parts[mat]
    for name,n in old.stats.items():
        g.stats[name]-=n
        assert g.stats[name]>0
    return old.stats


def _glass(f,center,width,bottom,lintel,n,base,steel=BRONZE):
    # A fixed light and its door share one transom. The street image
    # supports the broad subdivisions, not the individual hinge sizes.
    a=center-width/2
    bar=min(bottom+2.36,lintel-.636)
    f.block(center,(bottom+lintel)/2,base-.036,width+.058,lintel-bottom,.095,'#283338')
    for i in range(n):
        u=a+(i+.5)*width/n
        active=i in (n//2-1,n//2)
        for j,(y,h) in enumerate(((bottom+.083,bar-.034),(bar+.032,lintel-.044))):
            f.pane(u,(y+h)*.5,base+.028,width/n-.048,h-y,
                   COLD if (i+j)%3 else 'pane:#384d54')
        if active:
            t=u+(.5*width/n-.135)*(1 if i<n//2 else -1)
            for h in (bottom+.927,bottom+1.529):
                f.g.pipe(f.p(t,h,base+.023),f.p(t,h,base+.19),.018,STEEL,7)
            f.g.pipe(f.p(t,bottom+.831,base+.185),f.p(t,bottom+1.616,base+.185),.024,STEEL,9)
            f.block(u,bottom+1.081,base+.063,width/n-.067,.082,.072,steel)
        else:
            f.block(u,bottom+.249,base+.047,width/n-.046,.324,.039,'#475256')
    for j in range(n+1):
        u=a+width*j/n
        f.block(u,(bottom+lintel)/2,base+.077,.078,lintel-bottom,.123,steel)
        f.pane(u+.016,(bottom+lintel)/2,base+.148,.015,lintel-bottom-.022,'#9e988b')
    for y in (bottom+.045,bar,lintel-.027):
        f.block(center,y,base+.095,width+.079,.077,.102,steel)
    f.block(center,bottom+.019,base+.137,width+.113,.045,.344,'#96938a')


def _portal(g):
    g.begin('JK214 | double return behind the north piers')
    # The two sides of one landing turn around the same jamb. Retain the
    # red cheek seen past the grey-brick column in the archive image.
    g.box(-201.277,2.971,343.112,4.486,4.272,7.476,'#713a33')
    g.box(-201.321,2.989,347.977,4.448,4.266,2.519,'#814339')
    n=_Face(g,-201.307,339.371,'north')
    e=_Face(g,-199.033,343.172,'east')
    _glass(n,.002,3.967,TERRACE,4.411,4,.114)
    _glass(e,.047,6.786,TERRACE,4.414,6,.127)
    for f,w in ((n,4.476),(e,7.381)):
        f.block(0,4.677,.292,w+.227,.477,.661,RUST)
        f.block(.012,4.446,.271,w+.19,.058,.637,'#432c27')
        f.block(.009,4.991,.06,w+.145,.183,.163,'#592e29')
        for sign in (-1,1):
            f.block(sign*(w/2-.079),2.731,.307,.319,3.616,.584,'#7d4138')
            f.block(sign*(w/2-.086),1.083,.334,.347,.236,.612,'#643b33')
    g.box(-198.695,2.689,339.021,.511,3.722,.574,'#83483d')
    g.box(-198.647,1.091,339.036,.558,.209,.627,'#593831')
    # Widened opening between the two remaining grey piers.
    g.box(-200.307,4.915,335.135,8.753,.554,1.226,PIER)
    g.box(-200.311,4.616,335.148,6.508,.069,1.257,'#615850')
    for x in (-196.497,-204.12):
        g.box(x,.252,335.159,1.336,.37,1.243,'#777b78')
        g.box(x,.406,335.159,1.363,.067,1.258,'#8e8f88')
        g.box(x,4.886,334.523,1.198,.118,.081,'#878982')
    # Unlettered marker. Both the current identification and the smaller
    # type in the original photographs are unresolved.
    n=_Face(g,-196.516,334.575,'north')
    n.block(0,3.431,.043,.756,.344,.066,'#8c8066')
    n.pane(0,3.434,.085,.676,.263,'#d1c8b0')
    n.pane(0,3.439,.097,.475,.047,'#79766a')
    # The beams project on the adjacent bay, clear of the main opening.
    for x in np.linspace(-214.3,-204.698,7):
        g.box(x,4.669,332.462,.145,.239,3.524,'#864536')
    for z in (330.747,331.894,333.112):
        g.box(-209.456,4.772,z,10.048,.135,.126,'#764035')
    for x in (-214.238,-209.462,-204.731):
        g.box(x,2.459,330.907,.191,4.417,.206,'#7c4335')
        g.box(x,.323,330.905,.306,.375,.354,'#77746b')
    g.box(-207.239,2.447,333.454,4.965,4.456,.558,'greybrick:#757572')
    g.box(-207.231,.404,333.429,4.993,.431,.617,'#898b85')
    g.box(-207.214,4.306,333.097,5.035,.149,.173,'#814737')
    g.poly(rect(-214.654,330.451,-204.241,334.46),.232,'tile:#aca89e',.214)
    for i in range(1,7):
        g.flat(-214.649+i*1.421,332.434,.019,3.802,.238,'#8c8a87')


def _steps(g):
    g.begin('JK214 | five turning treads between brick piers')
    # Grade changes from the pedestrian strip to the entrance are fitted
    # to the relative height in the panorama. Footings remain independent.
    g.poly(rect(-205.029,333.288,-192.319,350.368),.235,'tile:#b2b1a9',.218)
    g.poly(rect(-214.639,328.469,-196.033,333.352),.173,'tile:#b3b2a9',.318)
    for x in np.arange(-213.831,-196.141,1.513):
        g.flat(x,330.939,.018,4.823,.184,'#96968c')
    for z in (328.851,330.464,332.071):
        g.flat(-205.332,z,18.352,.021,.179,'#9a9a91')
    for i in range(1,9):
        g.flat(-204.976+i*1.394,341.825,.024,16.935,.242,'#918f88')
    for i in range(1,11):
        g.flat(-198.651,333.269+i*1.581,12.491,.019,.246,'#9a978d')
    for j in range(5):
        h=TERRACE-j*.152
        X=-197.675+.362*j
        z=337.376-.362*j
        Z=347.669+.362*j
        g.poly(rect(-203.722,z,X,Z),h,'tile:#b6b4aa',.171)
        g.flat((X-203.483)/2,z+.068,X+203.483,.057,h+.006,'#888880')
        g.flat(X-.065,(z+Z)/2,.055,Z-z-.224,h+.007,'#818580')
        g.flat((X-198.859)/2,Z-.064,X+198.859,.049,h+.006,'#878780')
        for x in (-202.687,-201.206,-199.725,-198.244):
            g.flat(x,z+.197,.015,.208,h+.009,'#93938f')
        for Z0 in np.arange(337.693,347.55,1.418):
            g.flat(X-.227,Z0,.214,.015,h+.009,'#92938d')
    for x in (-202.687,-201.206,-199.725,-198.244):
        g.flat(x,338.244,.017,1.663,TERRACE+.011,'#939790')
    for z in (340.165,341.887,343.609,345.331,347.053):
        g.flat(-198.26,z,.976,.019,TERRACE+.012,'#939790')
    # A narrow raised planter stops before the entry. Its green top runs
    # parallel to the pavement, as in the original street-level view.
    g.box(-193.521,.341,334.667,3.697,.369,1.678,'#9c9584')
    g.box(-193.54,.518,334.675,3.79,.092,1.749,'#beb6a3')
    g.box(-193.547,.753,334.677,3.483,.52,1.462,'hedge:#637843')
    for i in range(9):
        for k in (0,1):
            t=i*2+k
            g.orb(-195.087+i*.386,1.004+.047*np.sin(t),334.353+.624*k,
                  .297,.178+.043*np.cos(t),.427,'hedge:#6c8247' if t%3 else 'hedge:#758749',6,3)


def _south(g):
    g.begin('JK214 | solid stair cheek and glazed landing')
    n=_Face(g,-191.49,372.69,'north')
    # The top of the landing is 3.2325 in the existing model. Keep the
    # entire rise and run. The white cheek is continuous down the near edge.
    b=8.342
    start,end=3.249,.239
    p,q=3.202,3.597
    for u,colour in ((p,'#c7c9c2'),(q,'#aaada6')):
        g.quad(n.p(u,.172,1.661),n.p(u,.172,b),
               n.p(u,end+.655,b),n.p(u,start+.655,1.661),colour)
    n.block((p+q)/2,(.172+end+.655)*.5,b,q-p,end+.655-.172,.053,'#c0c1b8')
    n.beam(((p+q)/2,start+.662,1.661),((p+q)/2,end+.662,b+.083),q-p+.055,.117,'#b8bdb8')
    n.block((p+q)/2,2.036,1.212,q-p,3.722,.971,PALE)
    n.block((p+q)/2,start+.661,1.164,q-p+.045,.114,1.055,'#b8bdb8')
    for i in range(6):
        d=1.709+i*1.317
        y=start+(end-start)*(d-1.661)/(b-1.661)
        n.block(3.407,y+.789,d,.056,.323,.054,STEEL)
        lo=.219

        if i:
            g.quad(n.p(p-.009,lo,d-.009),n.p(p-.009,lo,d+.009),
                   n.p(p-.009,y+.59,d+.009),n.p(p-.009,y+.59,d-.009),'#979e9d')
    n.beam((3.407,start+.957,1.626),(3.407,end+.947,8.337),.074,.077,'steel:#667677')
    n.block(3.407,start+.953,1.156,.074,.079,1.013,'steel:#667677')
    n.block(3.407,start+.798,.756,.051,.349,.051,STEEL)
    # Reinstate deep glazing where the earlier steps ended against three
    # solid rectangles. The first bay continues the raised paved landing.
    for j,u in enumerate((5.481,9.204,12.664)):
        n.block(u,5.543,.406,3.159,4.573,.327,'#4c5357')
        if j==0:
            _glass(n,u,2.978,3.235,7.735,4,.587,'steel:#687376')
        else:
            for k in range(3):
                for r,(yy,Y) in enumerate(((3.368,5.323),(5.391,6.838),(6.918,7.721))):
                    n.pane(u+(k-1)*1.007,(yy+Y)/2,.576,.955,Y-yy,
                           'pane:#3a5966' if k%2 else 'pane:#466370')
            for x in (-1.495,-.506,.506,1.495):
                n.block(u+x,5.537,.612,.068,4.532,.113,'#667478')
            for y in (3.311,5.351,6.883,7.739):
                n.block(u,y,.632,3.056,.061,.113,'#687779')
        n.block(u,7.798,.756,3.17,.177,.5,'#aeb4b2')
        n.block(u+1.618,5.515,.73,.214,4.561,.767,'#d3d6cb')
    n.block(9.335,3.269,1.079,11.082,.078,1.926,'tile:#b7b8b2')
    # Outer guard at the end of the landing, with an unobstructed gap
    # at the top of the stair and a return against the end wall.
    n.block(11.422,3.571,1.944,5.854,.544,.173,PALE)
    for u in np.linspace(8.586,14.259,9):
        n.block(u,4.018,1.942,.052,.381,.058,STEEL)
    n.block(11.428,4.198,1.941,5.841,.072,.083,'steel:#697679')
    n.block(14.323,3.775,1.273,.142,.948,1.309,PALE)
    n.block(14.321,4.271,1.279,.194,.086,1.369,STEEL)

    g.begin('JK214 | lower street lights and supported upper balcony bars')
    for j in range(6):
        # The old slender uprights stopped 1.8 m above the paving.
        v=(-13.376+3.91*j-1.939) if j<5 else (-13.376+3.91*4+1.935)
        n.block(v,1.032,.728,.356,1.714,1.204,PALE)
        n.block(v,.324,.734,.369,.326,1.234,'#a4a7a0')
    for j in range(5):
        u=-13.376+j*3.91
        # The low slots on the west end are shorter in the street view.
        for r,(lo,hi) in enumerate(((.354,.83),(.866,1.404),(1.468,2.062),(2.112,2.474))):
            for k in range(3):
                n.pane(u+(k-1)*1.061,(lo+hi)/2,.721,1.004,hi-lo,
                       'pane:#45545a' if j<3 else 'pane:#405054')
        for y in (.343,.847,1.432,2.081,2.489):
            n.block(u,y,.886,3.544,.079,.076,'steel:#b3b6b1')
        for v in (-1.725,1.725):
            n.block(u+v,1.434,.827,.071,2.291,.128,STEEL)
        if j>=3:
            n.block(u,.737,1.014,3.366,.916,.419,'#bbbdb6')
            n.block(u,1.204,1.136,3.422,.083,.262,'#c6cbc5')
        for k,level in enumerate((3.361,8.044,12.794)):
            y=5.722+4.746*k
            bottom=level+.14
            hi=y-1.778
            n.block(u,(bottom+hi)/2,1.162,3.567,hi-bottom,.326,'#91958f')
            n.block(u,hi,1.181,3.656,.083,.392,'#b5bbb6')
            n.block(u,y-.839,1.201,3.61,.037,.079,'steel:#657077')
            for v in (-1.616,1.616):
                n.block(u+v,(y-.563+hi)*.5,1.213,.048,y-.55-hi,.073,'steel:#636d6e')
            # A narrow warm-grey spandrel and pale lower sill behind each
            # rail. Preserve the existing five-by-three window grid.
            n.block(u,y-1.389,.724,3.073,.538,.116,'#77776e')
            n.block(u,y-1.122,.778,3.088,.061,.113,'#9da49d')
            for v in (-1.479,1.479):
                n.block(u+v,y-.055,.577,.096,3.281,.225,'#6b7071')


def _rear(g):
    g.begin('JK214 | recessed west end and two-tone return')
    # Registered to the west end of the southern bar, not the eastern
    # staircase. It lies behind the two lines of skylights from the west.
    f=_Face(g,-242.42,0,'west')
    f.block(373.916,9.531,.414,2.478,18.884,.875,'#864d42')
    f.block(372.821,9.631,.874,.278,18.677,.129,'#ac694e')
    f.block(374.997,9.509,.859,.178,18.656,.178,'#754136')
    f.block(385.637,9.442,.207,7.362,18.634,.481,'#ccd0ca')
    for i in range(1,6):
        f.pane(381.976+i*1.214,9.419,.462,.022,18.474,'#a4adab')
    for y in np.linspace(.722,18.115,14):
        f.pane(385.658,y,.469,7.331,.023,'#a4adab')
    f.block(385.636,.486,.449,7.395,.617,.135,'#8f9897')
    f.block(378.55,9.504,.138,6.935,18.757,.306,'#3b474d')
    # Three dark bands can be seen above the roof in the foreground.
    # Carry the same module down the hidden part of the external façade.
    for j in range(4):
        a=.437+j*4.411
        for k in range(4):
            u=376.021+k*1.676
            for r,(b,h) in enumerate(((a+.24,a+1.273),(a+1.361,a+3.08),(a+3.17,a+3.945))):
                f.pane(u,(b+h)/2,.307,1.598,h-b,
                       ('pane:#425965','pane:#536976','pane:#485f68')[(r+j+k)%3])
        for i in range(5):
            f.block(375.182+1.676*i,a+2.13,.397,.081,3.948,.174,'#718187')
        for y in (a+.153,a+1.319,a+3.128,a+4.004):
            f.block(378.528,y,.418,6.753,.086,.153,'#8a9898')
        f.block(378.564,a+4.211,.526,6.953,.357,.612,'#abb9b7')
        f.block(378.536,a+.322,.524,6.828,.162,.593,'#657878')
    for z in (375.218,381.935):
        f.block(z,9.431,.546,.199,18.546,.576,'#839492')
    f.block(377.521,18.586,.473,9.763,.984,1.149,'#d2d5ca')
    f.block(377.651,18.104,.912,9.628,.077,.284,'#82928e')
    # On the short return, the rust coloured panel sits beside blue glass.
    n=_Face(g,-242.42,372.69,'north')
    n.block(-.352,9.445,.107,.704,18.592,.324,'#864e43')
    n.block(-.297,18.591,.134,1.188,.991,.379,'#cbd0c5')

    g.begin('JK214 | west courtyard glazing and frame')
    # Replace the flat 13-column overlay so no previous mullion can
    # show through a newly recessed pane when looking across the court.
    q=_Face(g,-219.7,0,'west')
    q.block(361.371,9.406,.088,22.011,12.839,.193,'#445c63')
    for i,u in enumerate(np.linspace(350.614,372.193,8)):
        q.block(u,9.349,.485,.216,12.443,.819,'#c9cdc8')
        for low,high in ((3.686,7.46),(7.699,11.414),(11.688,15.536)):
            for h in (low+.754,high-.788):
                q.block(u,h,.883,.249,.122,.192,'#aab5b4')
        if i==7:
            continue
        x=u+1.541
        for j,(y,Y) in enumerate(((3.547,7.191),(7.653,11.302),(11.765,15.416))):
            q.pane(x,(y+Y)*.5,.229,2.752,Y-y,
                ('pane:#506873','pane:#465e67','pane:#576c72')[(j+i)%3])
            q.block(x,(y+Y)/2,.287,.075,Y-y,.103,'#85989b')
            q.block(x,Y-.711,.329,2.806,.071,.115,'#a1b2af')
            q.block(x,y+.197,.394,2.811,.333,.263,'#789295')
        q.block(x,3.174,.603,3.06,.276,.936,'#c7ceca')
    for y in (7.405,11.55,15.647):
        q.block(361.393,y,.669,21.917,.218,.582,'#c2cbc9')
    # Ground beyond the low roof is only partly visible in the aerial.
    # Keep a continuous junction with the original grey court.
    g.poly(rect(-241.984,350.568,-219.974,371.947),.162,'tile:#bcb3a1',.125)
    for x in np.arange(-241.418,-220.118,2.348):
        g.flat(x,361.246,.021,21.242,.169,'#9e9f96')
    for z in np.arange(351.477,371.88,2.458):
        g.flat(-231.094,z,21.633,.022,.175,'#9f968c')
    for z in (351.345,370.924):
        g.flat(-230.922,z,21.668,.251,.184,'#d0c7b4')


def catalog(byid,add,ref,pose):
    lab=byid['JK214']
    lab['facade']='东院灰砖门廊的两根方柱之间是宽台阶，檐下玻璃门边有红棕色立框。南翼的成排格窗旁是带浅色侧墙的室外楼梯。西院南翼端墙由红色竖带、蓝灰窗和浅色墙板组成。'
    lab['limits']+=' 门廊内的折角、台阶级数与西院隐蔽的下层窗格按图像比例推定。'
    ref('SH8.2022',SRC['west']['title'],SRC['west']['url'],SRC['west']['observation'],'2022')
    if 'SH8.2022' not in lab['sourceIds']:
        lab['sourceIds'].append('SH8.2022')


def build(s):
    if s.key!='shahe':
        return []
    old=_retire(s.static)
    assert old=={ENTRANCE:516,STAIRS:276,WEST:1860},old
    for call in (_portal,_steps,_south,_rear):
        call(s.static)
    s.notes.append(dict(section='Shahe | eight ground arcade and west return',evidence=FILE,
       retired=old,note='保留原楼梯窗的两处开扇、十五组大窗和南翼十七级台阶。移除遮挡门廊的中柱，按全景复原宽台阶、门边立框和台阶侧墙。'))
    shots=[
        ('approach','砖柱间的五级台阶',[-199.842,2.575,337.403],[-194.054,1.792,326.18],43,1.46,'street',
         '灰砖柱之间的台阶通向檐内，左侧是花池，右边的红棕色挑架沿墙向西延伸。台阶级数和平台深度按全景估计。'),
        ('shaded','红棕色门框和转角平台',[-200.084,2.496,340.569],[-191.895,1.883,334.331],42,1.43,'street',
         '两面玻璃在转角相接，红棕色立框落到同一段台阶上。窄门框、上部横窗和把手的尺寸按照片近似。'),
        ('stair','南翼楼梯的浅色侧墙',[-197.034,2.611,368.78],[-188.122,1.89,360.793],44,1.47,'street',
         '沿台阶上行，左侧浅色矮墙随踏面升高，顶端接到玻璃门前的平台。梯段长度沿用模型，栏杆与压顶按照片估计。'),
        ('grille','南翼窗下横栏和低窗',[-184.918,3.644,371.481],[-184.466,2.028,364.639],56,1.43,'street',
         '楼梯边的长窗按白框分隔，深色窗台外有横栏。下边是带浅色横档的低窗，最靠台阶的两处窗下墙较高。'),
        ('return','西院南翼的红色竖带',[-242.71,12.725,380.04],[-260.812,22.751,373.137],49,1.38,'west',
         '隔着较低的屋面回望，南翼端墙一侧是红色竖带，紧接着是蓝灰色玻璃和浅色实墙。被前排屋顶挡住的窗格按上层近似。'),
        ('rear','从西院望向连体窗墙',[-220.241,9.553,360.765],[-244.768,3.419,362.113],47,1.44,'west',
         '南北两翼之间的玻璃窗墙面向西院，竖向浅色框架在窗前凸出。底层部分被遮挡，沿用原有轮廓。')]
    return [dict(id='JK214',title=name,code='refine-obs-courtsh3-'+tag,target=t,eye=e,
        fov=fov,aspect=aspect,url=SRC[src]['url'],sourceTitle=SRC[src]['title'],description=desc)
        for tag,name,t,e,fov,aspect,src,desc in shots]
