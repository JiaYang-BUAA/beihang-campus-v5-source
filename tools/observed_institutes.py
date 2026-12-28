"""Low roofs behind Teaching Building 4, and the historic Hall 8 frontage.

The northern doorway of Hall 8 is an archival view only. Preserve the road
edge and row of mature trees from the earlier teaching precinct pass.
"""
from collections import Counter
from math import cos, sin, pi
import numpy as np
from shapely.geometry import box
from shapely.ops import unary_union

from sitekit import ROOT, read, Geometry, array
from refine_xy import Face
from site_landscape import rowtree
import final_xy

DATA = ROOT / 'evidence' / 'observed-institutes.json'
DOOR2 = -453.9375
DOOR8 = 447.86
NORTH = -134.
CURB = -138.283
PALE, EDGE = '#d0d0c8','#afb2ad'
REVEAL, GLASS = '#6e7879','#354950'


def _retire(site):
    # The southern wall previously carried an additional ten generic bays
    # over the underlying V4 windows. Match complete pieces, not a box of
    # nearby vertices. In particular, retain the adjacent G107 projection.
    former = Geometry('xueyuan')
    final_xy._seven_eight_archive(former)
    old = site.static
    n = 0
    for color,items in former.parts.items():
        need = Counter(t.tobytes() for t in items if t[:,:,2].max() < -100.)
        if not need:
            continue
        keep = []
        for piece in old.parts[color]:
            key = piece.tobytes()
            if need[key]:
                need[key] -= 1
                n += len(piece)
            else:
                keep.append(piece)
        if +need:
            raise ValueError(('Hall 8 archive source changed',color,sum(need.values())))
        if keep:
            old.parts[color] = keep
        else:
            del old.parts[color]
    assert n == former.stats['xy-f-G108-archive'] == 800
    old.stats['xy-f-G108-archive'] -= n
    cnt = Counter()

    def select(mat,tri,lo,hi,mid):
        # Keep the two historic outlines, their plinths and every original
        # ground-floor bay except the one at the documented east entry.
        second = ((lo[:,0]>304.85) & (hi[:,0]<346.15) &
                  (lo[:,2]>-493.15) & (hi[:,2]<-421.85) &
                  (lo[:,1]>.05) & (hi[:,1]<17.12))
        second &= ((hi[:,1]>3.3) | ((lo[:,0]>328.01)&(hi[:,0]<328.12)&
                                   (abs(mid[:,2]-DOOR2)<.09)))
        # The original eighth hall shell is retained. Only two rows of
        # north-facing window inserts, the visible return bay, and a single
        # ground-floor bay on the east annex are exchanged.
        windows = (lo[:,1]>1.12) & (hi[:,1]<8.51)
        north = (windows & (lo[:,0]>427.) & (hi[:,0]<462.) &
                 (lo[:,2]>-134.1) & (hi[:,2]<-134.01))
        side = (windows & (lo[:,0]>462.01) & (hi[:,0]<462.1) &
                (lo[:,2]>-133.35) & (hi[:,2]<-130.65))
        east = (windows & (lo[:,0]>474.01) & (hi[:,0]<474.1) &
                (hi[:,1]<3.78) & (abs(mid[:,2]+102.5)<.05))
        for key,q in [('G102',second),('north',north),('return',side),('east',east)]:
            cnt[key] += int(q.sum())
        return second | north | side | east

    site.edit({59},select,'Observed institutes | second hall height and eighth hall window openings')
    assert cnt == {'G102':738,'north':64,'return':8,'east':4},cnt
    return dict(cnt,archive=n)


def _hip(g,x,z,X,Z,y,rise):
    """Roof planes meeting on a short ridge, with no flat lid above it."""
    corners = [(x,y,z),(x,y,Z),(X,y,Z),(X,y,z)]
    reach = .43*min(X-x,Z-z)
    if X-x >= Z-z:
        peaks = [(x+reach,y+rise,(z+Z)*.5)]*2 + [(X-reach,y+rise,(z+Z)*.5)]*2
    else:
        peaks = [((x+X)*.5,y+rise,u) for u in (z+reach,Z-reach,Z-reach,z+reach)]
    g.beam(peaks[0],peaks[2],.101,.071,'#e4e6e0')
    for i,col in enumerate(('#ced1cb','#e0e1d9','#e8e9e2','#b7c1c2')):
        a,b = corners[i-1],corners[i]
        c,d = peaks[i],peaks[i-1]
        if c == d:
            g.raw([a,b,c],[[0,1,2]],col)
        else:
            g.quad(a,b,c,d,col)
        g.beam(b,c,.077,.067,'#d9dcd6')
        g.beam(a,b,.103,.164,EDGE)


def _passage(f,u,foot,width):
    # Plain, low-detail entrance markers. Map nodes locate these bays;
    # there is no known photograph of their door leaves or signage.
    f.box(u,foot+1.358,.055,width+.191,2.716,.098,REVEAL)
    f.pane(u,foot+1.313,.113,width,2.626,GLASS)
    for h in (foot+.308,foot+2.237):
        f.box(u,h,.135,width+.026,.061,.044,EDGE)
    f.box(u,foot+1.134,.138,.047,2.208,.046,EDGE)
    f.box(u,foot+.148,.126,width,.29,.016,'#849092')


def _casements(site):
    # Retain the pane extents in the original low row. Project a shallow
    # reveal, transom and two small joints over each existing glass quad.
    # These indicative subdivisions are not used to infer room or floor counts.
    ix,p=next((i,p) for i,p in enumerate(site.d['meshes'][0]['primitives']) if p['material']==59)
    v,f,live=site.cache[ix]
    rgba=array(site.d,site.b,p['attributes']['COLOR_0'])
    x,y,z=v.T
    region=(x>304.85)&(x<346.15)&(z>-493.15)&(z<-421.85)&(y>.95)&(y<3.12)
    pane=region&(rgba[:,0]==16)&(rgba[:,1]==25)&(rgba[:,2]==31)
    faces=v[f[live & pane[f].all(1)]].astype('d')
    bounds=np.unique(np.c_[faces.min(1),faces.max(1)],axis=0)
    assert len(bounds)==59 and len(faces)==118
    for x,y,z,X,Y,Z in bounds:
        alongZ=X-x<.001
        if alongZ:side=(np.sign(x-round(x)),0.)
        else:side=(0.,np.sign(z-round(z)))
        wall=Face(site.static,(x+X)*.5,(z+Z)*.5,*side)
        width=(Z-z) if alongZ else (X-x)
        height=Y-y
        wall.pane(0,(y+Y)*.5,.008,width-.012,height-.012,'pane:#405660')
        for sign in (-1,1):
            wall.box(sign*(width*.5+.023),(y+Y)*.5,.013,.058,height+.132,.089,'#bfc5bd')
            wall.box(sign*width/6,(y+Y)*.5,.03,.042,height,.042,'#9ba7a5')
        wall.box(0,Y-height*.26,.045,width,.041,.035,'#b1bcb6')
        wall.box(0,Y+.025,.02,width,.058,.079,'#c9c9c2')
        wall.box(0,y-.066,.028,width+.246,.104,.224,'#a6a7a0')
        wall.box(0,y-.121,.041,width+.136,.023,.161,'#7d827e')


def _second(site):
    g = site.static
    g.begin('G102 | hipped end roofs and east court')
    # The low row of original window inserts is still in the GLB. Keep the
    # campus map's detached northern wing and the full three-metre slot.
    footprint = [(311,-473),(311,-439),(305,-439),(305,-422),
                 (346,-422),(346,-439),(328,-439),(328,-473)]
    buildings = [(footprint,4.173),([(321,-493),(321,-476),(345,-476),(345,-493)],3.793)]
    for ring,y in buildings:
        for (x,z),(X,Z) in zip(ring,ring[1:]+ring[:1]):
            g.quad((x,-.145,z),(X,-.145,Z),(X,y,Z),(x,y,z),'#bebbb0')
            g.beam((x,y-.097,z),(X,y-.097,Z),.126,.197,PALE)
    _casements(site)
    # Long pale central slope and narrow raised seam visible in the January
    # image. Twin hips at the ends are interrupted by dark valley gutters.
    z,Z = -473.162,-439.19
    low,apex = 4.214,5.533
    for a,b,c,d,col in [(310.858,low,316.247,apex,'#bdc6c6'),
                        (316.247,apex,328.146,low,'#e1e4de')]:
        g.quad((a,b,z),(a,b,Z),(c,d,Z),(c,d,z),col)
        for v in np.arange(z+1.956,Z-.51,1.951):
            g.beam((a,b+.012,v),(c,d+.012,v),.023,.019,'#b4c1c1')
    for v in (z,Z):
        g.raw([(310.858,low,v),(328.146,low,v),(316.247,apex,v)],[[0,1,2]],'#c7cbc4')
        g.box(319.502,4.131,v,17.292,.23,.155,PALE)
    g.box(316.247,apex,-456.176,.201,.127,33.992,'#899693')
    for x in (310.856,328.146):
        g.box(x,4.119,-456.176,.147,.225,33.992,'#99a5a3')
    g.box(319.50,4.111,-439.078,17.307,.177,.265,EDGE)
    for x,z,X,Z,y,rise in [(304.857,-439.169,322.665,-421.834,4.216,1.294),
                            (322.804,-439.169,346.149,-421.834,4.216,1.657),
                            (320.844,-493.169,330.656,-475.831,3.835,1.122),
                            (330.787,-493.169,345.15,-475.831,3.835,1.378)]:
        _hip(g,x,z,X,Z,y,rise)
    for x,z,y in [(322.734,-430.50,4.179),(330.722,-484.50,3.798)]:
        g.box(x,y,z,.152,.117,17.354,'#7a8284')

    # 2026 campus map shows the transverse paths and short internal spine.
    # The long path on the east meets the existing Alumni House road.
    f = Face(g,328,DOOR2,1,0)
    _passage(f,0,.187,2.604)
    f.box(0,.126,.613,3.454,.124,1.235,'#a7a9a1')
    for u in (-.128,.128):
        f.bar((u,1.052,.223),(u,1.565,.223),.015,'#c9c8bf',8)
        for y in (1.083,1.534):
            f.bar((u,y,.105),(u,y,.219),.014,'#969f9c',6)
    paths = unary_union([box(350.316,-495.337,353.161,-413.863),
                         box(335.872,-475.979,338.095,-439.08),
                         box(328.018,-465.138,350.348,-463.052),
                         box(328.057,-450.809,336.026,-448.791),
                         box(328.031,DOOR2-1.673,336.718,DOOR2+1.674),
                         box(328.102,DOOR2+1.10,330.201,-449.51),
                         box(345.009,-475.855,351.376,-473.887),
                         box(300.867,-414.001,389.301,-411.692)])
    g.poly(paths,.112,'walk:#bbb9ad',.264)
    for z in np.arange(-494.5,-414.052,2.564):
        if -465.15<z<-463 or -475.87<z<-473.88:
            continue
        g.flat(351.739,z,2.813,.019,.119,'#96988e')
    site.protect(paths,'G102 court',.126)
    # Winter imagery shows crowns in the court and along the west side
    # of Hall 4. Reuse the existing tree kit. Leave both footways open.
    site.kit('Way tree',rowtree)
    for i,(x,z,k) in enumerate([(355.431,-486.23,.768),(355.527,-467.46,.62),
                                (355.63,-452.34,.608),(343.18,-469.114,.91),
                                (340.83,-442.536,.795)]):
        site.place('Way tree',x,-.041,z,i*2.398,k)


def _old_window(f,u,y,w,h,lower,bars=False,open_leaf=False):
    f.pane(u,y,.083,w+.168,h+.155,'#78817f')
    f.pane(u,y,.114,w,h,'#455250')
    for edge in (-1,1):
        f.box(u+edge*(w*.5-.035),y,.139,.063,h,.053,'#c8c9c1')
    f.box(u,y,.149,.064,h,.052,PALE)
    if lower:
        f.box(u,y+h*.255,.146,w,.072,.059,PALE)
    if open_leaf:
        f.pane(u+w*.23,y,.153,w*.424,h-.148,'#222828')
        f.box(u+w*.045,y,.205,.039,h-.045,.078,'#b8c1b7')
    f.box(u,y-h*.5-.066,.143,w+.345,.12,.334,'#aaa79a')
    if bars:
        # The two projecting grilles at the garden end have a slatted
        # upper return. Keep their shadows open, not a dark opaque panel.
        bottom,top=y-h*.5-.091,y+h*.5+.081
        for line in [bottom,y-.487,y+.621,top]:
            f.box(u,line,.485,w+.328,.031,.041,'#67685d')
        for j in range(14):
            v = u+(j/13-.5)*(w+.298)
            f.box(v,y,.486,.018,h+.191,.023,'#56584e')
            f.box(v,top,.293,.018,.023,.406,'#62645c')
        for sign in (-1,1):
            for v in (.211,.343):
                f.box(u+sign*(w*.5+.149),y,v,.02,h+.191,.023,'#56584e')
            for line in (bottom,y+.146,top):
                f.box(u+sign*(w*.5+.149),line,.289,.026,.034,.445,'#6a6c61')


def _historic_face(g):
    g.begin('G108 | archival north entrance')
    f = Face(g,444.5,NORTH,0,-1)
    # Two photos show the same pipe pair and the same group of towers
    # from opposite directions. The small upper windows and tall lower
    # ones are different in both width and pitch. Positions follow the
    # perspective fit in observed-institutes.json.
    f.pane(0,4.438,.056,34.968,8.862,'#d0cbc0')
    f.pane(0,.514,.067,34.996,.988,'#b6b2a8')
    for y in (1.966,4.839,5.795,7.329):
        f.pane(0,y,.073,34.972,.037,'#a29f96')
    for u in (-16.331,-9.26,-5.266,1.953,8.857,15.052):
        f.pane(u,4.885,.078,.034,7.892,'#aaa89f')
    for u,w in [(-14.196,2.036),(-10.38,1.972),(-5.891,2.061),(-2.422,1.895),
                (2.035,1.981),(5.489,1.963),(9.751,2.032),(14.021,1.986)]:
        _old_window(f,u,6.526,w,1.407,False,open_leaf=u in (-2.422,5.489))
    for u,w in [(-14.196,2.207),(-10.38,2.134),(2.035,2.112),(5.489,2.178),(14.021,2.106)]:
        _old_window(f,u,3.371,w,2.789,True,bars=u<-8)
    # The photograph shows a narrower, light service door under the last
    # short brow. Its opening is not a navigation waypoint.
    f.box(9.724,1.856,.109,1.979,3.288,.119,'#979c93')
    f.pane(9.728,1.818,.181,1.784,3.19,'#c7c7bb')
    f.box(9.72,3.693,.536,2.582,.149,1.142,'#929588')
    f.box(9.205,1.454,.206,.211,.044,.039,'#605f55')
    for u in (7.079,7.489):
        f.bar((u,.218,.205),(u,7.099,.205),.098,'#dfdfd5',8)
        f.bar((u,7.099,.205),(u,7.266,.058),.101,'#deddd3',8)
        for y in (1.003,4.404,6.791):
            f.box(u,y,.151,.235,.063,.274,'#878880')
    for u in (-16.707,-.437,11.937,16.336):
        f.box(u,4.361,.144,.139,8.534,.167,'#d7d8d0')
        for y in (1.255,4.747,7.72):
            f.box(u,y,.158,.179,.044,.196,'#a3a49b')
    f.box(0,7.263,.097,34.82,.065,.143,'#a5a69a')
    # The short return on the east is visible only up to the long wing.
    side = Face(g,462.,-132.,1,0)
    side.pane(0,4.436,.051,3.992,8.868,'#c5c1b6')
    for v in (-.947,.947):
        _old_window(side,v,6.526,1.374,1.407,False)
        _old_window(side,v,3.371,1.378,2.789,True,bars=True)

    # The photograph shows a projecting canopy with clear space around
    # the open leaves. No freestanding front columns are visible.
    u = 444.5-DOOR8
    f.box(u,2.217,.146,4.286,4.082,.157,'#92998b')
    f.pane(u,2.124,.231,3.872,3.925,'#282e2d')
    f.box(u-.897,2.085,.272,.064,3.844,.067,'#cecfc4')
    f.pane(u-1.412,2.691,.283,.917,1.846,'#839189')
    f.box(u,4.332,.304,5.515,.193,.624,'#808880')
    for sign in (-1,1):
        f.box(u+sign*2.022,2.168,.342,.18,4.047,.391,'#b0afa4')
    f.box(u,4.411,1.182,5.492,.086,2.143,'cover:#aac5bf')
    f.box(u,4.357,2.252,5.613,.12,.099,'#5c6760')
    for dx in (-2.695,-1.17,.128,1.345,2.695):
        f.box(u+dx,4.285,1.279,.088,.155,2.034,'#4e5852')
        f.beam((u+dx,4.086,.319),(u+dx,4.214,1.604),.077,.082,'#444e47')
    for hinge,sign,col in [(u-.834,-1,'#613b38'),(u+1.909,1,'#b3b4a4')]:
        # Open outwards; leave a clear central passage.
        end = hinge+sign*.293
        f.beam((hinge,2.07,.335),(end,2.07,1.671),.087,3.702,col)
        f.bar((end-sign*.064,1.573,1.487),(end-sign*.064,1.928,1.487),.022,'#5d5a51')
    f.box(u+.523,.185,.372,2.862,.188,.667,EDGE)
    # The small, sloped concrete apron and separate access covers are
    # visible in the near foreground. Leave the approach flush with grade.
    f.g.quad(f.p(u-2.804,.204,.428),f.p(u-1.316,.204,.428),
             f.p(u-1.316,.136,2.482),f.p(u-2.804,.136,2.482),'#c3bfae')
    f.box(u-4.652,.169,3.245,1.892,.106,1.154,'#9e9f8f')
    f.box(u-4.652,.228,3.245,1.628,.048,.916,'#8e7261')
    for dx in (-.482,.482):
        f.box(u-4.652+dx,.255,3.245,.038,.026,.904,'#786453')


def _vessel(g,x,z,y,r,h,gold):
    # Lathed exteriors only. Alternating panels and the dark gaps under
    # the shell keep the squat lower louvres legible on phone screens.
    n=16
    colors = (['#bba979','#b3a67c','#c8b98b','#b6ab81'] if gold else
              ['#b9bcb3','#c4c6bc','#bfc2b7','#b3b9b1'])
    def band(y1,y2,r1,r2,c):
        def p(i,Y,R):
            return x+r*R*cos(i*2*pi/n),y+h*Y,z+r*R*sin(i*2*pi/n)
        for j in range(n):
            g.quad(p(j,y1,r1),p(j,y2,r2),p(j+1,y2,r2),p(j+1,y1,r1),
                   c if c else colors[(j*7+(j//3))%4])
    band(.06,.315,.794,.81,'#484a45')
    for y0 in (.077,.143,.209,.277):
        band(y0,y0+.033,.992,.947,'#919383')
    for j in range(8):
        a=j*pi/4
        g.box(x+.982*r*cos(a),y+.193*h,z+.982*r*sin(a),.041,h*.305,.041,'#6d7065')
    band(.308,.361,1.017,.989,'#8a8777')
    band(.361,.803,.988,.953,None)
    band(.803,.899,.953,.701,None)
    band(.899,.977,.713,.71,'#c6bd9a' if gold else '#b0b3af')
    band(.977,1.,.78,.78,'#999a8c')
    band(1.,1.,.78,.654,'#b1b0a4')
    band(1.,.916,.654,.654,'#63675f')
    g.disk(x,z,r*.654,y+h*.916,'#4a4e4c',n)
    g.post(x,z,y-.016,y+h*.072,r*.942,'#74796c',n)


def _equipment(g):
    g.begin('G108 | old equipment plinth and small shed')
    # At the viewer's right when facing the north wall. The archive does
    # not establish whether these machines are still present.
    g.box(437.229,.518,-136.289,8.412,1.256,2.876,'#999282')
    g.box(437.255,1.14,-136.289,8.467,.113,2.914,'#b8b5ac')
    for j in range(10):
        y=.188+j*.087
        g.box(438.78,y,-137.739,5.235,.014,.031,'#77776c')
        for x in np.arange(436.363+.125*(j%2),441.21,.256):
            g.quad((x,y,-137.754),(x+.01,y,-137.754),
                   (x+.01,y+.075,-137.754),(x,y+.075,-137.754),'#7d7b70')
    for x,r,h,gold in ((439.989,1.151,2.946,False),(437.221,.808,2.516,True),
                       (434.654,1.017,3.694,True)):
        _vessel(g,x,-136.33,1.199,r,h,gold)
    g.pipe((434.637,1.522,-137.508),(441.416,1.522,-137.508),.083,'#d1d2c4',8)
    # The small grey hut and single sliding window can also be seen in
    # the opposite oblique shot. The east end of the brickwork stays exposed.
    g.box(431.798,1.229,-136.703,2.439,2.592,2.318,'#858c89')
    g.box(431.798,2.504,-136.703,2.629,.18,2.563,'#727b77')
    f = Face(g,431.798,-137.862,0,-1)
    f.box(.091,1.509,.032,.999,.806,.069,PALE)
    for v in (-.116,.31):
        f.pane(v,1.509,.074,.391,.705,'#283232' if v>0 else '#a5aea2')
    g.box(430.553,1.127,-136.567,.063,2.042,1.001,'#bfc2b7')
    g.box(430.508,1.217,-136.567,.035,.074,.554,'#707873')


def _eight(site):
    g = site.static
    _historic_face(g)
    _equipment(g)
    g.begin('G108 | archival approach')
    # Stop at the back of the existing teaching lane kerb, without replacing
    # the road or routing to the historic entrance. The eastern annex is on
    # the G108 record too, but the photo of the north door does not show it.
    g.box(444.5,-.036,-120.50,34.977,.199,26.969,'#969384')
    g.box(468.,-.036,-102.50,11.981,.199,54.974,'#969384')
    garden = box(426.917,CURB,463.9,-133.995)
    paved = unary_union([box(442.172,CURB,450.573,-133.984),
                         box(430.003,-135.56,442.182,-133.975),
                         box(427.118,CURB,430.412,-134.06)])
    g.poly(garden.difference(paved),.09,'lawn:#809657',.232)
    g.poly(paved,.142,'stone:#afac9f',.288)
    g.quad((443.896,.203,CURB),(443.896,.144,-137.424),
           (450.192,.144,-137.424),(450.192,.203,CURB),'stone:#bdb9a9')
    for x in (443.614,445.286,446.958,448.63):
        g.tile((x,-137.408,x+.017,-134.11),.149,'#969485')
    for z in (-136.768,-135.873):
        g.tile((442.375,z,449.993,z+.017),.154,'#999689')
    # A few plants seen outside the grilles and against the low plinth.
    for i,(x,z,h) in enumerate([(452.318,-134.848,1.411),(456.283,-134.912,2.053),
                                (458.87,-134.963,1.567),(460.593,-134.822,1.374),
                                (441.752,-135.093,1.694),(441.811,-136.844,1.921)]):
        g.post(x,z,.079,h*.782,.029,'#76684d',5)
        for j in range(6):
            t=j*2.398+i
            X,Z=x+cos(t)*(.279+.021*j),z+sin(t)*.264
            y=h*(.573+.078*j)
            g.pipe((x,h*.327,z),(X,y,Z),.013,'#74634d',4)
            site.place('Privet',X,y-.128,Z,t,.521+.046*cos(i+2*j))
    site.protect(garden,'G108 historic north')
    f = Face(g,474.,-102.5,1,0)
    _passage(f,0,.181,2.685)
    f.box(0,.097,.619,3.373,.179,1.241,EDGE)
    g.poly(box(474.011,-104.198,475.254,-100.796),.061,'stone:#aba89e',.202)
    g.quad((475.254,.061,-104.198),(475.254,.061,-100.796),
           (477.056,-.12,-100.796),(477.056,-.12,-104.198),'stone:#aba89e')
    site.protect(box(474.,-104.208,477.15,-100.71),'G108 east bay')


def build(s):
    if s.key!='xueyuan':
        return []
    data = read(DATA)
    changes = _retire(s)
    _second(s)
    _eight(s)
    s.notes.append(dict(section='G102, G108 | institute study',source='evidence/observed-institutes.json',
                        replaced=changes,retainedWindowsG102=59,historic=['G108']))
    views = []
    for v in data['views']:
        source = data['sources'][v['source']]
        views.append(dict(id=v['id'],title=v['title'],code='refine-obs-institutes-'+v['key'],
                          target=v['target'],eye=v['eye'],fov=v['fov'],aspect=v['aspect'],
                          url=source['url'],sourceTitle=source['title'],description=v['description']))
    return views


def catalog(byid,add,ref,pose):
    data = read(DATA)
    for bid,sources in [('G102',['name','court','alley']),('G108',['name','north','annex','east','map8'])]:
        b=byid[bid]
        for key in sources:
            src=data['sources'][key]
            code='XY.INST.'+key.upper()
            ref(code,src['title'],src['url'],src['observation'],src.get('date','公开资料'))
            if code not in b['sourceIds']:
                b['sourceIds'].append(code)
    b=byid['G102']
    b.update(top=5.946,level='aerial',status='低屋轮廓与院路近似',
             position='四号楼以北，校友之家以南，东面的步道把第二馆与第四馆分开。',
             facade='第二馆旧称“四号楼后平房”。东侧内院有纵横相接的步道，西边一排低窗中间留有一处门口。',
             roof='南侧横屋和南北向长屋相连，北侧另有一座浅色小屋。两片屋面之间留有窄缝。',
             limits='校图和年初影像可辨认屋面和步道。东侧门位参考开放地图。缺少正面实拍，屋高、坡度和门扇为示意。窗框沿原模型底层窗洞细分。',
             latestChange='按校图分出内院步道，按年初影像表现浅色坡顶和两端横向体量。',
             target=[325.5,2.365,-457.5],view=[[325.5,2.365,-457.5],[382.61,51.87,-431.16]],
             siteLens=dict(fov=56,aspect=1.17),geometryUpdated=True)
    b['distance']=round(float(np.linalg.norm(np.subtract(*b['view']))),2)
    b['aliases']=list(dict.fromkeys([*b['aliases'],'二馆','四号楼后平房','第二馆东侧小院']))
    b=byid['G108']
    b.update(status='档案外观',position='原址在一号楼南侧、第七馆北面。校图已将这一带标为规划中。',
             facade='旧照中的两层浅灰色楼有两排不同高度的窗，入口前是薄玻璃雨棚。墙外一角有三座圆筒状设备和灰色小屋。',
             roof='低平灰顶，东侧还有一条南北向的长屋面。',
             limits='此处展示历史外观。门廊朝向和设备位置为照片与开放地图对位推定，继教楼东侧门窗仅示意。楼体存续与通行情况未确认。',
             latestChange='对照两张档案照片，复原门前雨棚、窗外护栏及一侧的旧设备平台。',geometryUpdated=True)
    b['aliases']=list(dict.fromkeys([*b['aliases'],'八馆','非晶态楼','继续教育楼','继教楼','非晶态实验楼']))
