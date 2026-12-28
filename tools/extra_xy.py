"""Photo-registered public building details for the Xueyuan campus.

Preserve the stadium shell, municipal road data, schoolyard and the gym's
southwest parking apron. The corroborating photographs are in extra-xy.json.
"""
from math import cos,sin,pi,sqrt
from pathlib import Path
import json
import numpy as np
import td_signs
from shapely.geometry import box as rect
from refine_xy import Face

EVIDENCE=Path(__file__).resolve().parents[1]/'evidence'/'extra-xy.json'
STONE='#c2b7a7'
STEEL='#9ea8a7'
MULLION='#6a7b7f'
GLASS='#304b5b'


def _glass(f,u,y,d,w,h,n,tape=None):
    f.box(u,y+h/2,d,w,h,.099,GLASS)
    for c in np.linspace(-w/2,w/2,n+1):
        f.box(u+c,y+h/2,d+.096,.061,h,.129,STEEL)
    for b in (.064,h-.67,h-.033):
        f.box(u,y+b,d+.105,w+.104,.078,.134,'#aab1ad')
    if tape:
        f.pane(u,y+1.052,d+.173,w,.111,tape)
    for a in np.linspace(-w/2,w/2,n+1)[1::2]:
        for side in (-1,1):
            v=u+a+side*.122
            f.bar((v,y+.852,d+.236),(v,y+1.718,d+.236),.023,'#bdc6c0')
            for lift in (.954,1.614):
                f.box(v,y+lift,d+.175,.052,.046,.164,STEEL)


def _rail(f,p,q,n,height=.981):
    a=np.array(p);b=np.array(q)
    for pt in np.linspace(a,b,n+1):
        u,y,d=pt
        f.box(u,y+height/2-.019,d,.059,height+.057,.061,'#889393')
    for h in (.211,.453,.677,height):
        f.beam(a+[0,h,0],b+[0,h,0],.049 if h<height else .076,
               .043 if h<height else .08,'#aeb7b5')


def _pool_legacy(mat,t,lo,hi,mid):
    # The V3 stair, eleven overlapping floating boxes, occupied the entire
    # front. V4 then added three generic upper doors. Preserve the full arch.
    if mat==0:
        return ((lo[:,2]>59.694)&(hi[:,2]<64.81)&
                (lo[:,1]>.652)&(hi[:,1]<3.145)&
                (abs(abs(t[:,:,0]-109.2)-16.)<.0014).all(1))
    in_door=((lo[:,0]>100.866)&(hi[:,0]<118.054)&
             (lo[:,2]>63.632)&(hi[:,2]<63.791)&
             (lo[:,1]>4.303)&(hi[:,1]<7.734))
    shade=((abs(abs(t[:,:,0]-109.46)-8.7525)<.0016)&
           (abs(abs(t[:,:,1]-7.951)-.098)<.0016)&
           (abs(abs(t[:,:,2]-63.076)-1.178)<.0016)).all(1)
    return in_door|shade


def _pool(s):
    s.edit({0,59,61},_pool_legacy,'PT104-ground-doors-and-split-steps')
    g=s.static
    g.begin('xy-x-PT104')
    f=Face(g,109.46,65.3,0,-1)
    landing=4.366
    # Lower level used in the frontal photograph. The tops of the stepped
    # flanks join a broad deck under the existing second-level curtain wall.
    f.box(0,2.106,3.72,12.866,4.139,7.451,'#687575')
    f.box(0,3.812,4.053,12.899,1.106,8.302,'#bda996')
    f.box(0,4.323,4.134,13.096,.146,8.316,'#d2bdac')
    f.box(0,.188,4.293,13.073,.324,8.574,'#adaaa0')
    f.box(0,3.586,7.918,12.994,.692,.548,'#c8b7a7')
    f.box(0,3.233,7.939,12.973,.113,.58,'#7d7b71')
    f.box(0,4.176,2.121,35.197,.376,4.329,'#b4b6ac')
    for side in (-1,1):
        _glass(f,side*3.146,.345,7.501,5.277,2.792,6,'#1658a5')
        f.box(side*6.104,1.789,7.749,.758,3.127,.89,'#baaa99')
        f.box(side*3.135,3.177,7.855,5.541,.084,.634,'#969d98')
        for h in (1.01,1.684,2.358,3.032):
            f.pane(side*6.106,h,8.206,.749,.024,'#8b817c')
        # Two sets of upper glass doors are visible behind the rail.
        _glass(f,side*3.238,landing,1.656,5.737,2.951,4,'#2276a7')
        for dx in (-2.955,2.955):
            f.box(side*3.238+dx,5.856,1.775,.147,3.026,.291,'#b9b7aa')
        f.box(side*3.238,7.356,1.787,6.022,.157,.354,'#c9c8ba')
    f.box(0,1.854,7.829,.817,3.153,.775,'#bead9f')
    for h in (1.018,1.692,2.366,3.04):
        f.pane(0,h,8.228,.806,.021,'#847c74')
    # Stone spandrel, name lettering, and the distinct 2 + 4 lamp arrangement.
    f.lines(0,12.429,3.307,4.241,8.224,9,.023,'#917f78')
    f.pane(0,3.759,8.226,12.871,.022,'#928678')
    for j,ch in enumerate('游泳馆'):
        u=(j-1)*2.676
        td_signs.text(g,ch,f.p(u,3.786,8.251),.69,'#876127','north')
        f.box(u,4.284,8.306,.153,.085,.146,'#434849')
    _rail(f,(-5.992,4.374,7.948),(5.992,4.374,7.948),5,1.076)
    f.box(0,5.918,7.699,.092,3.106,.106,'#b9c1be')
    for y,n,span in ((6.316,4,2.376),(7.273,2,.894)):
        f.box(0,y,7.701,span+.431,.084,.098,STEEL)
        for u in np.linspace(-span/2,span/2,n):
            f.box(u,y+.209,7.787,.427,.368,.148,'#b6bfb8')
            f.pane(u,y+.214,7.876,.326,.263,'#e1ddca')
            f.box(u,y+.033,7.857,.304,.033,.137,'#777f7d')
    # Side flights, stone cheeks and four parallel horizontal rail lines.
    N=21
    back,run=2.411,.331
    for side in (-1,1):
        u=side*11.276
        for j in range(N):
            h=landing-j*(landing-.181)/N
            d=back+(j+.5)*run
            bottom=.048-j*.001
            f.box(u,(bottom+h)/2,d,9.153+.002*j,h-bottom,run+.008,'#aaa89e')
            f.box(u,h-.021,d+.026,9.168,.056,run-.036,'#c7c6bc')
            f.pane(u,h-.039,d+.177,9.126,.027,'#807e77')
        for v in (side*6.522,side*15.997):
            y1,y2=landing+.108,.553
            f.beam((v,y1,back),(v,y2,back+N*run),.271,.283,'#c4baa9')
            _rail(f,(v,y1,back),(v,y2,back+N*run),6,.882)
            # Vertical cheek panels are cut to the stair slope.
            a,b=back,back+N*run
            for offset in (-.116,.116):
                f.g.quad(f.p(v+offset,.071,a),f.p(v+offset,.071,b),
                         f.p(v+offset,y2,b),f.p(v+offset,y1,a),'#b8ac9e')
            f.box(v,y2*.5,b,.244,y2,.107,'#b9ac9b')
        # Short return at the upper landing; the outer stair clear width remains.
        _rail(f,(side*6.28,landing,7.863),(side*6.28,landing,2.704),4,.943)
    s.protect(rect(92.951,55.706,125.616,65.61),'PT104-stairs',.13)
    # The south end photo shows a continuous radius and full-height glazing.
    p=Face(g,109.2,149.149,0,1)
    p.pane(0,1.839,.048,39.745,2.579,'#395562')
    for u in np.linspace(-19.966,19.966,27):
        y=3.151+9.522*sqrt(max(0,1-(u/20.4)**2))
        p.box(u,(y+.428)/2,.135,.076,y-.428,.099,'#637983')
    for y in np.linspace(1.63,11.84,9):
        half=20.4*sqrt(max(0,1-(max(0,y-3.151)/9.522)**2))
        p.box(0,y,.171,half*2-.113,.062,.104,'#687982')


def _gym_side(f,sign):
    # Two open switchback flights visible beyond the outermost north entrance.
    # The rear diagonal roof brace already exists and is deliberately retained.
    x0,x1=25.366,31.137
    level=4.383
    landing=6.546
    top=8.711
    for n,(u,v,h,H,d) in enumerate(((x0,x1,level,landing,-5.593),
                                     (x1,x0,landing,top,-7.698))):
        N=13
        run=abs(v-u)/N
        for k in range(N):
            x=sign*(u+(v-u)*(k+.5)/N)
            y=h+(H-h)*(k+1)/N
            f.box(x,y-.115,d,run+.009,.202,1.914,'#b2b7b7')
            f.box(x,y-.019,d,run-.026,.047,1.937,'#cbcdca')
        for side in (-1,1):
            z=d+side*.944
            f.beam((sign*u,h-.125,z),(sign*v,H-.127,z),.112,.276,'#79868c')
            _rail(f,(sign*u,h+.026,z),(sign*v,H+.025,z),5,1.036)
    f.box(sign*32.184,landing-.157,-6.643,2.128,.308,4.068,'#a5adae')
    f.box(sign*31.778,5.452,-6.64,.184,2.134,.188,'#9ba8a9')
    _rail(f,(sign*33.171,landing,-8.591),(sign*33.171,landing,-4.69),3,1.017)
    f.box(sign*25.716,top-.137,-8.776,1.376,.289,2.443,'#a2adaf')
    # A short connection closes the turn against the return wall.
    f.box(sign*25.207,top-.135,-9.713,.682,.286,1.206,'#939f9f')
    # The upper return ties directly into a dark framed opening.
    p=Face(f.g,186+sign*25.05,80.713,sign,0)
    _glass(p,0,top+.019,.172,1.972,2.672,2)


def _gym(s):
    g=s.static
    g.begin('xy-x-PT103')
    f=Face(g,186,70.8,0,-1)
    # The arch profile, principal arms, nine openings, main stone, sculptures,
    # and fifteen broad stair treads belong to the retained V4 model.
    # The existing last tread stops at z=70.145, leaving a visible gap before
    # the main platform (z=70.8). Carry the landing through to the deck.
    g.box(186,2.209,70.471,32.049,4.369,.682,'#bbbbb6')
    for sign in (-1,1):
        _gym_side(f,sign)
    for k in range(9):
        u=(k-4)*50.1/9
        f.box(u,8.182,-5.587,.207,.119,.158,'#d5d3bb')
        for du in (-1.351,1.351):
            for side in (-1,1):
                for y in (5.584,6.177):
                    f.box(u+du+side*.126,y,-6.185,.059,.066,.113,'#7d8586')
        f.pane(u,5.489,-6.121,5.268,.066,'#628b98')
    # The five short lamps sit on the upper shoulder, with no new light source.
    for u in (-17.26,-8.633,0,8.633,17.26):
        f.box(u,18.979,-4.179,.102,.436,.139,'#657377')
        f.box(u,19.171,-4.056,.371,.258,.351,'#808888')
        f.pane(u,19.177,-3.867,.258,.149,'#d1d2c6')
    # Sloping rise with a glass upper rail between the side hall and main deck.
    for z in (74.7,83.3):
        for i in range(6):
            x=128.345+i*2.002
            g.quad((x,4.441,z+.048),(x+1.906,4.441,z+.048),
                   (x+1.906,5.273,z+.048),(x,5.273,z+.048),'cover:#91afb3')
    # North corner pads beneath the upper white diagonal, visible from the plaza.
    for sign in (-1,1):
        x=186+sign*44.68
        g.box(x,4.556,72.842,2.175,.379,2.242,'#a9afa9')
        g.box(x,4.791,72.854,1.826,.176,1.855,'#c5c9c5')
        for sx in (-.786,.786):
            for sz in (-.741,.741):
                g.post(x+sx,72.849+sz,4.822,4.939,.053,'#747d7d',6)


def _tennis(s):
    # End walls and entrances are not legible in the aerial. Only the repeated
    # transverse bands of the vaulted cover are visible in multiple captures.
    g=s.static
    g.begin('xy-x-PT105')
    def p(i,z,offset=0):
        a=i*pi/24
        return (108+(17.2+offset)*cos(a),5.27+(6.8+offset)*sin(a),z)
    for k,z in enumerate((167.61,183.67,187.241,199.837,203.367,214.749,219.357)):
        for i in range(24):
            g.beam(p(i,z,.034),p(i+1,z,.034),.152 if k%2 else .203,.082,'#a9aa9f')
    for sign in (-1,1):
        x=108+sign*17.144
        g.box(x,5.173,194.472,.137,.309,61.319,'#b5b7ac')
        for z in (167.61,183.67,187.241,199.837,203.367,214.749,219.357):
            g.box(x,2.722,z,.187,4.977,.169,'#aeb2aa')
    # Moderately raised rim, without making this provisional site a signed entrance.
    for z in (163.576,225.425):
        for i in range(24):
            g.beam(p(i,z,.072),p(i+1,z,.072),.174,.129,'#d3d5cb')


def _old_hospital_sign(mat,t,lo,hi,mid):
    text=((abs(t[:,:,2]-109.36)<.0011)&(t[:,:,0]>-305.139)&
          (t[:,:,0]<-294.865)&(t[:,:,1]>18.16)&(t[:,:,1]<20.639)).all(1)
    rail=((abs(abs(t[:,:,2]-109.19)-.115)<.0011)&
          (abs(abs(t[:,:,1]-18.82)-.08)<.0011)&
          (abs(t[:,:,0]+300)<6.021)).all(1)
    return text|rail


def _hospital(s):
    s.edit({59},_old_hospital_sign,'PT108-sign-on-fascia')
    g=s.static
    g.begin('xy-x-PT108')
    f=Face(g,-300,109,0,1)
    white='#d8d9d2'
    light='#afafa7'
    # The southern street front and entrance canopy are reconstructed from the
    # dated facade photograph. The pre-existing H-shaped plan is retained.
    f.box(-2.539,9.527,.244,28.493,18.59,.299,white)
    f.box(-12.839,6.997,.893,6.242,13.729,1.433,'#9c9f9c')
    f.box(-.21,11.479,.899,24.121,4.799,1.483,light)
    f.pane(-12.771,6.579,1.637,2.836,8.556,'#303f44')
    f.lines(-12.771,2.783,2.283,10.867,1.661,3,.049,'#667577')
    for y in np.linspace(2.324,10.851,8):
        f.pane(-12.762,y,1.679,2.786,.043,'#647173')
    for y in (4.167,8.238):
        f.box(-12.771,y,1.868,1.359,.108,.502,'#879293')
    for u in (-8.169,-5.291,-1.543,1.334,5.072,7.952):
        f.pane(u,11.354,1.662,1.552,1.543,'#707b80')
        f.pane(u,11.358,1.685,1.386,1.432,'#344753')
        f.pane(u-.187,11.353,1.701,.046,1.418,'#606e75')
    f.pane(-3.893,14.949,.413,28.412,2.107,'#304b57')
    f.lines(-3.912,28.325,13.914,15.984,.446,22,.058,'#51646d')
    f.pane(-3.893,15.342,.465,28.33,.048,'#172e3f')
    for u in (-15.837,-9.634,-3.437,2.751):
        f.box(u,15.104,.574,.187,2.189,.263,white)
        for du in (-.709,.709):
            f.box(u+du,15.058,.733,.131,.684,.163,white)
        for h in (14.713,15.411):
            f.box(u,h,.732,1.552,.108,.168,white)
    f.box(-3.317,17.309,.57,29.041,2.53,.497,white)
    f.box(-3.317,15.977,.654,29.118,.158,.627,'#afb7b9')
    for i,ch in enumerate('北航医院'):
        td_signs.text(g,ch,f.p(-2.582+2.041*i,17.301,.851),1.197,'#214a82','south')
    # White inset in the small red mark at the left of the historic lettering.
    f.box(-4.872,17.331,.849,.962,.451,.086,'#bb3e42')
    f.box(-4.872,17.331,.851,.456,.963,.088,'#bb3e42')
    f.pane(-4.872,17.331,.909,.713,.267,'#f0e6d9')
    f.pane(-4.872,17.331,.914,.267,.713,'#f0e6d9')

    # Dark glazed stair bay to the right of the entrance rises above the main
    # parapet. Its shallow returns are visible in the oblique photograph.
    p=Face(g,-285.54,109,0,1)
    p.box(0,10.982,-.742,9.126,21.733,5.208,'#d1d4d1')
    p.pane(0,11.376,1.884,8.459,20.308,'#364756')
    for i in range(6):
        for k in range(10):
            u=(i-2.5)*1.397
            y=2.224+k*2.024
            p.pane(u,y,1.907,1.338,1.957,
                   ('#314350','#334655','#2b4150','#3f4e61')[(i+2*k)%4])
    p.lines(0,8.397,1.211,21.53,1.935,6,.048,'#545f68')
    for y in np.linspace(1.226,21.501,11):
        p.pane(0,y,1.949,8.402,.052,'#626968')
    p.box(0,21.808,-.635,9.269,.287,5.163,'#dbddd8')

    # Recessed dark glass, double lobby and the five transverse cantilevers.
    f.box(0,4.691,.683,19.826,8.879,.535,'#32474c')
    f.lines(0,19.628,.452,9.047,.982,13,.092,'#c5c8c4')
    for h in (3.975,5.532,7.919,8.939):
        f.box(0,h,.978,19.794,.159,.164,'#c2c8c5')
    f.box(0,4.666,1.301,19.829,.894,.807,'#9ca6a9')
    for u in (-6.469,-3.463,3.463,6.469):
        f.box(u,2.46,1.32,.557,3.871,.741,'#b2b7b4')
    _glass(f,0,.564,1.18,6.39,3.272,4)
    f.box(-.614,5.531,3.014,14.826,.139,3.777,'cover:#8ca7aa')
    for u in (-7.841,-4.247,-.615,3.016,6.632):
        f.box(u,5.419,3.041,.156,.277,4.283,'#8e9697')
        f.box(u,5.209,5.033,.299,.283,.817,'#8d9997')
    for d in (1.317,2.628,3.844,4.978):
        f.box(-.607,5.526,d,14.886,.139,.126,'#b8bfbe')
    for u in (-4.267,3.018):
        f.bar((u,9.296,1.608),(u,5.623,4.543),.041,'#919e9e')
        f.box(u,9.291,1.692,.147,.296,.172,'#707c7c')
    f.box(0,.354,2.912,13.143,.446,3.786,'#a9a69e')
    for i in range(3):
        y=.555-i*.121
        base=.127-.004*i
        f.box(0,(y+base)/2,4.998+i*.346,13.497+.194*i,y-base,.362,'#b4b3aa')
        f.pane(0,y-.039,5.189+i*.346,13.518+.191*i,.027,'#737d80')
    for sign in (-1,1):
        u=sign*9.219
        f.box(u,.503,3.672,4.286,.639,1.932,'#b8b4aa')
        for k in range(5):
            g.orb(*f.p(u+(k-2)*.733,.936+.071*cos(k),3.631),
                  .585,.363,.726,'#617847',6,3)
    s.protect(rect(-307.289,109.248,-293.38,114.924),'PT108-front')

    # The small northern block and the low southern strip are visible on all
    # three orthophoto dates. Neither is assigned an unverified room use.
    for x,z,l,b,h in ((-309.812,59.617,10.709,6.894,1.919),
                      (-300.628,97.653,17.439,6.191,1.091)):
        g.box(x,18.644+h*.5,z,l,h,b,'#b1b2aa')
        g.box(x,18.701+h,z,l+.295,.162,b+.276,'#c4c3bc')
    for u in (-326.217,-319.414,-312.451,-282.428,-277.315):
        g.box(u,18.962,102.579,.744,.684,2.619,'#a4a6a0')
        g.box(u,19.354,102.579,.889,.145,2.87,'#c5c8bf')


def _music_old(mat,t,lo,hi,mid):
    # V4 landscape.xue produced a freestanding, forty-metre-wide portico across
    # both wings. Only that additive assembly, not the main hall, is superseded.
    front=((lo[:,0]>352.09)&(hi[:,0]<392.89)&
           (lo[:,2]>-12.655)&(hi[:,2]<-9.621)&(hi[:,1]<20.614))
    mass=(abs(abs(t-[372.5,8.18,-18.7])-[20.33,8.15,6.75])<.0015).all(axis=(1,2))
    return front|mass


def _arch(f,u,y,rx,ry,d1,d2,top):
    """Build a real open reveal, a recessed soffit and two stone archivolts."""
    def v(i,x,y0,d):
        a=i*pi/18
        return f.p(u+x*cos(a),y+y0*sin(a),d)
    for i in range(18):
        a,b=v(i,rx,ry,d2),v(i+1,rx,ry,d2)
        c,d=v(i+1,rx,ry,d1),v(i,rx,ry,d1)
        f.g.quad(a,b,c,d,'#9e8a71')
        def above(k,t):
            return f.p(u+rx*cos(k*pi/18),top,t)
        f.g.quad(a,b,above(i+1,d2),above(i,d2),'#cbb99f')
        f.g.quad(d,c,above(i+1,d1),above(i,d1),'#b5a28d')
        for r,h,c0 in ((.066,.046,'#d7c4a9'),(.166,.095,'#e0cdb1')):
            f.g.beam(v(i,rx+r,ry+r,d2+h),v(i+1,rx+r,ry+r,d2+h),
                     .116,.087,c0)
    # Backplane: a joint carries through the back of each deep opening.
    f.pane(u,7.002,.062,2*rx-.041,2.59,'#a8957d')
    for h in (6.138,7.327,8.021):
        f.pane(u,h,.083,2*rx-.07,.026,'#7b6856')


def _music(s):
    s.edit({59},_music_old,'PT102-registered-projection')
    g=s.static
    g.begin('xy-x-PT102')
    stone,band,shadow='#d0bfa9','#deceb6','#a29584'
    # Upper east slab and west shoulder, registered independently of the
    # retained high central box. Preserve the old east service entrance.
    g.box(389.374,16.832,-42.343,14.638,3.09,28.278,'#b0aaa1')
    g.box(389.374,18.478,-42.343,14.926,.269,28.658,'#c4beb3')
    for x in np.linspace(382.45,396.31,11):
        g.flat(x,-42.334,.043,28.464,18.628,'#a79f94')
    g.box(362.041,6.416,-21.658,30.436,12.691,7.091,'#c4b29b')
    g.box(362.032,12.849,-21.566,30.742,.302,7.302,'#d1c6b3')
    p=Face(g,362.041,-18.112,0,1)
    for h in np.linspace(.89,12.171,13):
        p.pane(0,h,.019,30.274,.029,'#ac9e8b')
    for u in np.linspace(-14.82,14.82,9):
        p.box(u,6.399,.297,.432,12.613,.666,'#d2c1ab')
        p.box(u,12.109,.338,.573,.234,.762,band)
        p.box(u,.713,.35,.571,.798,.794,'#b7a690')
    for u in np.linspace(-12.97,12.97,8):
        for y in (2.689,6.632,10.401):
            p.pane(u,y,.041,1.694,2.225,'#937f6d')
            p.pane(u,y,.063,1.493,2.026,'#3f505a')
            p.pane(u,y,.084,.054,2.02,'#958b7e')
            p.pane(u,y+.598,.099,1.476,.057,'#a89f91')
    p.box(0,12.645,.391,30.834,.279,1.006,'#c7b89f')

    # The orange pitched roof is offset to the east of the wider dark roof.
    # Keep the previous five openings as a proportional reconstruction. Their
    # horizontal spacing is not claimed to be a measured survey.
    cx=388.063
    f=Face(g,cx,-15.561,0,1)
    f.box(0,7.763,-4.984,23.283,15.478,10.046,'#b3a28f')
    pitch=3.366
    start=-11.214
    h=6.382
    top=9.164
    for i in range(5):
        u=start+(i+.5)*pitch
        _arch(f,u,h,1.405,1.956,.128,2.842,top)
        if i in (1,2,3):
            _glass(f,u,.632,.178,2.546,3.134,2)
            f.pane(u,4.633,.237,2.594,1.496,'#3b4548')
            f.pane(u,4.617,.255,.071,1.49,'#827765')
        else:
            f.pane(u,3.463,.177,2.412,5.132,'#464f51')
            f.lines(u,2.399,.91,6.009,.204,3,.066,'#9c9787')
        for y in (1.517,2.538,3.563,4.588,5.614):
            f.g.quad(f.p(u-1.394,y,.297),f.p(u-1.394,y+.023,.297),
                     f.p(u-1.394,y+.023,2.776),f.p(u-1.394,y,2.776),shadow)
    for j in range(6):
        u=start+j*pitch
        f.box(u,4.857,1.497,.564,8.641,2.765,stone)
        f.box(u,4.842,2.975,.556,8.596,.301,'#d7c5ac')
        for y in np.linspace(1.188,8.687,9):
            f.pane(u,y,3.136,.556,.028,shadow)
        for y,w,h1 in ((.743,.774,.285),(6.244,.801,.18),
                       (6.403,.844,.114),(8.792,.688,.158),(9.027,.784,.159)):
            f.box(u,y,2.924,w,h1,.58,band)
    f.box(-11.42,4.84,1.431,.507,8.674,2.814,stone)
    f.box(8.749,4.857,1.395,5.873,8.681,2.798,stone)
    for u in (6.122,10.987):
        f.box(u,4.766,2.89,.272,8.427,.252,'#d9c8b2')
    for h0 in np.linspace(1.399,8.679,9):
        f.pane(8.796,h0,2.809,5.613,.034,shadow)
    f.box(0,12.023,1.439,23.288,5.755,2.849,'#d0c1ae')
    f.lines(0,23.088,9.22,14.824,2.882,16,.026,'#b2a493')
    for y in np.linspace(9.961,14.402,6):
        f.pane(0,y,2.894,23.096,.023,'#b4a998')
    for y,t,thick in ((9.306,.255,.334),(9.689,.219,.236),
                      (14.782,.555,.457),(15.156,.349,.654),(15.491,.258,.889)):
        f.box(0,y,2.771,23.425+thick,t,.539+thick,band)
    # A narrow engraved roundel is visible above the vertical name. The exact
    # fine seal is unresolved, so only the border is represented.
    for i in range(24):
        a,b=i*pi/12,(i+1)*pi/12
        f.beam((8.577+.695*cos(a),7.882+.689*sin(a),2.874),
               (8.577+.695*cos(b),7.882+.689*sin(b),2.874),.069,.064,'#82776a')
    for j,ch in enumerate('晨兴音乐厅'):
        td_signs.text(g,ch,f.p(8.577,6.618-1.082*j,2.881),.896,'#46515b','south')
    for k in range(2):
        sign=(-1,1)[k]
        def slope(x,d):
            return f.p(sign*x,17.803-.19*x,d)
        g.quad(slope(0,3.634),slope(11.863,3.634),
               slope(11.863,-6.713),slope(0,-6.713),'#b77455')
        for x in np.linspace(.256,11.734,29):
            g.beam(slope(x,-6.712),slope(x,3.647),.069,.069,'#d59571')
        g.raw([f.p(0,15.479,3.356),f.p(sign*11.854,15.479,3.356),f.p(0,17.801,3.356)],
              [[0,1,2]],'#dbccb5')
        g.beam(slope(0,3.629),slope(11.894,3.629),.405,.331,'#d8c5a9')
    f.box(0,.363,1.982,23.399,.519,3.976,'#b3aca2')
    for i in range(3):
        h0=.626-i*.144
        base=.134-i*.004
        f.box(-2.797,(h0+base)/2,4.166+i*.392,17.537+i*.231,h0-base,.406,'#b9b4aa')
        f.pane(-2.797,h0-.04,4.383+i*.392,17.504+i*.224,.026,'#817a70')
    s.protect(rect(376.191,-18.507,399.914,-10.316),'PT102-front',.193)



def build(s):
    if s.key!='xueyuan':
        return []
    data=json.loads(EVIDENCE.read_text(encoding='utf-8'))
    _pool(s)
    _gym(s)
    _tennis(s)
    _hospital(s)
    _music(s)
    return [dict(id=v['id'],title=v['title'],description=v['description'],
                 url=data['sources'][v['source']]['url'],
                 sourceTitle=data['sources'][v['source']]['title'],
                 eye=v['eye'],target=v['target'],fov=v['fov'],code=v['code'])
            for v in data['views']]
