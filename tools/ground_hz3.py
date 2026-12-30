"""Water garden between student block 1 and laboratory 4, Hangzhou.

The open reach, stone margin and eastern bridge can be seen together from
the southern residence panorama. The campus diagram locates the western end.
"""
import numpy as np
from sitekit import ROOT, read, rect, Polygon, LineString, sh, smooth, parts, rings
from second_hz import _Face, _doors
from final_hz import _south_labs
from ground_hz import retire, WHITE, YELLOW
from observed_verges import vertical_groups

FILE='evidence/ground-hz3.json'
WEST=122.12
X=246.86
FIRST=265.22
LAST=279.25
WIDTH=2.68
BRIDGE=(((X,FIRST),(X,LAST)),WIDTH)
WATER=.021
LAWN=.167
PATH=.212
DARK='#53585d'
CYAN='#329da7'
STEEL='#919e9d'


def _channel():
    # Fit the long pool to the pale trace in the campus diagram. Shape the
    # short head around the boulder line seen behind the footbridge.
    north=[(WEST,272.786),(122.656,269.859),(127.047,268.409),(144.24,267.62),
           (163.4,266.742),(179.475,267.217),(192.23,268.489),(207.,268.08),
           (221.53,267.439),(238.,267.89),(247.,267.61),(254.31,267.153),
           (257.827,268.008),(260.114,270.861)]
    south=[(259.682,273.6),(258.617,276.613),(254.127,277.231),
           (246.874,276.457),(237.1,276.344),(223.7,277.013),(205.246,276.422),
           (192.877,276.766),(180.728,277.213),(169.2,278.774),
           (158.726,278.633),(140.597,276.393),(127.479,277.2),
           (124.253,276.145),(WEST,274.87)]
    return Polygon(smooth(north+south,2)).buffer(.231,quad_segs=2).simplify(.044)


def _water(g):
    g.begin('hz-lab-north-channel-and-sloping-banks')
    water=_channel()
    g.poly(water,WATER,'gardenwater:#557561')
    # Close the entire rim with a sloping bank. The low edge stays below
    # path height, so a level lawn never cuts across the bridge opening.
    ring,=rings(water)
    delta=np.roll(ring,-1,axis=0)-np.roll(ring,1,axis=0)
    n=np.c_[delta[:,1],-delta[:,0]]
    n/=np.linalg.norm(n,axis=1)[:,None]
    if not water.exterior.is_ccw:n*=-1
    outer=ring+n*(.891+.123*np.cos(ring[:,0]*.38))[:,None]
    assert Polygon(outer).is_valid
    site=sh.union_all((rect(113.918,257.027,267.43,296.948),
                       rect(114.24,296.89,132.941,321.431),rect(261.01,296.92,267.61,306.253)))
    lawn=site.difference(Polygon(outer))
    g.poly(lawn,LAWN,'lawn:#8ba754',.258)
    for i,(a,b) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        m=outer[i]
        t=outer[(i+1)%len(outer)]
        for p,q,l,r,col in ((0.,.284,WATER,.053,'#8c8952'),
                            (.284,1.,.053,LAWN,'lawn:#90a657')):
            def v(a,m,y,d):return (a[0]+(m[0]-a[0])*d,y,a[1]+(m[1]-a[1])*d)
            g.quad(v(a,m,l,p),v(b,t,l,p),v(b,t,r,q),v(a,m,r,q),col)
    rng=np.random.default_rng(3024)
    # The far end has a short uneven line of stones and smaller reeds.
    for i in range(24):
        z=267.278+i*.415
        x=255.004+.974*np.cos(i*.296)+rng.uniform(-.57,.57)
        size=rng.uniform(.279,.611)
        g.orb(x,.164,z,size*1.24,size*.69,size,
              ('#beac85','#c0a989','#c5b597','#8d8774')[i%4],7,3)
    # Reeds occur in sparse groups, some almost horizontal on the water.
    for x,z,r in [(150.39,273.46,1.19),(151.12,274.301,.88),(166.55,271.71,.88),
                  (196.724,274.237,.79),(197.17,274.106,1.01),(213.013,272.89,1.21),
                  (212.394,272.813,1.093),(212.51,273.296,.931),(215.726,270.663,.61),
                  (223.344,269.786,.49),(228.737,269.731,.61),(231.74,269.369,.58),
                  (253.51,269.11,.71),(257.294,274.193,.552)]:
        for j in range(27):
            xp=x+rng.uniform(-.244,.246)*r;zp=z+rng.uniform(-.233,.233)*r
            h=r*rng.uniform(.141,.411)
            a=rng.uniform(-.633,.633);L=r*rng.uniform(.147,.861)
            dx=L*np.cos(a);dz=L*np.sin(a)
            c=('#80994a','#729145','#77914d','#637c3c')[j%4]
            p=np.array([xp,.004,zp]);m=np.array([xp-.32*dx,h,zp+.32*dz])
            b=np.array([xp-dx,.029+h*.214,zp+dz])
            v=np.array([.012,.007,.027])*r
            g.quad(p-v,p+v,m+v*.57,m-v*.57,c)
            g.raw([m-v*.57,m+v*.57,b],[[0,1,2]],c)
    return water


def _bridge(g):
    g.begin('hz-lab-crosswater-white-bridge')
    ends=np.linspace(FIRST,LAST,19)
    w=WIDTH/2
    def h(z):return PATH+.433*np.sin(np.pi*(z-FIRST)/(LAST-FIRST))
    # Use exactly coincident edge coordinates for adjoining deck patches,
    # instead of repeating box end caps at every change of gradient.
    for i,(z,t) in enumerate(zip(ends,ends[1:])):
        a,b=h(z),h(t)
        for q,c in ((0.,'walk:#b3b8b9'),(-.219,'#86918d')):
            g.quad((X-w,a+q,z),(X+w,a+q,z),(X+w,b+q,t),(X-w,b+q,t),c)
        for side in (-1,1):
            x=X+side*w
            g.quad((x,a-.219,z),(x,a,z),(x,b,t),(x,b-.219,t),'#d7d4c8')
            for r,p,col in ((.143,.056,'#e7e7e1'),(.421,.019,'#a7a8a0')):
                l=x-r*side
                g.quad((l,a+.006,z),(l+p,a+.006,z),(l+p,b+.006,t),(l,b+.006,t),col)
    for z in (FIRST,LAST):
        g.quad((X-w,h(z)-.219,z),(X-w,h(z),z),
               (X+w,h(z),z),(X+w,h(z)-.219,z),'#c4c0b5')
    for z in (FIRST+.591,LAST-.591):
        g.box(X,.079,z,WIDTH+.23,.249,.784,'#989c95')
    for side in (-1,1):
        x=X+side*(w-.081)
        for z in ends:
            g.box(x,h(z)+.446,z,.084,.908,.067,WHITE)
        for z,t in zip(ends,ends[1:]):
            for q,y,thick,p,col in ((.047,.039,.078,.17,'#d7dad6'),
                                    (.042,.208,.048,.062,'#d3d8d8'),
                                    (.027,.861,.081,.093,'#f1efe4')):
                g.beam((x,h(z+q)+y,z+q),(x,h(t-q)+y,t-q),p,thick,col)
    for a,b in ((256.518,FIRST),(LAST,288.197)):
        g.tile((X-w,a,X+w,b),PATH,'walk:#909593')
        for d in (-1,1):
            g.flat(X+d*(w-.159),(a+b)/2,.119,b-a-.019,PATH+.012,'#dcdfd7')



def _paint(g):
    """Two rows face along the lane. Characters run east to west, as
    seen looking south from the dorm. Only the two legible panels are marked."""
    from sitekit import Geometry
    paint='#eaba43'
    for centre in (203.415,234.06):
        for text,z in (('消防登高',283.657),('严禁占用',291.328)):
            for i,ch in enumerate(text):
                x=centre+(1.5-i)*2.093
                glyph=Geometry('hangzhou')
                glyph.label(ch,(0,0,0),.858,paint,'south')
                for q in glyph.parts[paint]:
                    u=q.reshape(-1,3)
                    p=np.stack([x+u[:,1],np.full(len(u),.225),z+u[:,0]],axis=1)
                    g.raw(p,np.arange(len(u)).reshape(-1,3),paint)
    for a,b in ((194.202,212.613),(225.61,242.48)):
        for z in (282.731,285.71):
            g.flat(.5*(a+b),z,b-a,.052,.214,'#8c9190')
    # Small paired yellow squares on the strip in front of the blue bend.
    for j in range(2):
        x=218.982+j*2.107
        for z in (288.078,290.016):
            g.flat(x,z,.356,.331,.223,paint)
    g.flat(217.017,289.036,.116,3.26,.22,paint)


def _windows(s):
    from second_hz import _tilt
    counts={}
    def replace(m,t,l,h,c):
        side=(l[:,0]>133.15)&(h[:,0]<260.845)
        old=side&(l[:,2]>296.235)&(h[:,2]<296.999)&(l[:,1]>.12)&(h[:,1]<4.42)
        tilt=side&(l[:,1]>4.428)&(h[:,1]<23.7)&(l[:,2]>296.271)&(l[:,2]<296.701)&(h[:,2]<296.99)
        for key,mask in [('ground',old),('sash',tilt)]:
            k=key+str(m)
            counts[k]=counts.get(k,0)+int(mask.sum())
        return old|tilt
    s.edit({70,71},replace,'Lab 4 | north curtain wall and outward opening sashes')
    assert counts==dict(ground70=126,ground71=236,sash70=168,sash71=28),counts
    g=s.static;g.begin('Lab 4 | lower transoms, including upper lights over the two glass entrances')
    f=_Face(g,0,297.,-1)
    edge='#72868d'
    # The photo shows a tall glazed base with a central transom, fine top
    # lights and a silver base shoe. Preserve the short stone entrance block.
    spans=[(133.26,154.078,10),(173.678,176.661,2),(179.968,206.968,13),
           (210.258,211.498,1),(214.754,260.77,22)]
    for a,b,n in spans:
        gap=(b-a)/n
        for i in range(n):
            u=a+(i+.5)*gap
            for h,H,colors in [(.259,1.766,('#55767e','#53717c','#526f77')),
                              (1.766,3.412,('#3c5861','#405e6a','#365367')),
                              (3.412,4.246,('#4e6873','#536e79','#47656f'))]:
                f.pane(u,(h+H)*.5,.121,gap-.022,H-h-.018,colors[i%3])
            if (u<148 or u>215) and i%4==1:
                # Narrow internal turnover of the floor pane.
                f.pane(u,1.191,.152,gap-.036,.041,'#8ca0a3')
        for j,u in enumerate(np.linspace(a,b,n+1)):
            f.box(u,2.257,.165,.071,4.028,.182,edge)
            f.pane(u-.014,2.262,.268,.032,4.003,'#98a8a8')
        for y,h,w,color in [(.307,.116,.202,'#8a9698'),(1.772,.079,.184,'#758b92'),
                             (3.412,.071,.182,'#75888f'),(4.222,.093,.2,'#647680')]:
            f.box((a+b)*.5,y,.207,b-a,h,w,color)
    for x in (178.32,208.62,213.129):
        for k in (-1,1):f.pane(x+k*.817,3.686,.129,1.606,1.176,'#486572')
        f.box(x,3.725,.163,.073,1.108,.196,edge)
        f.box(x,3.418,.206,3.233,.075,.19,'#87959b')
        f.box(x,4.201,.211,3.237,.086,.191,'#7c878c')
    # Angles and the instantaneous pattern of open windows are examples.
    # The existing fins, lower guards and perimeter rails remain in place.
    order=((8,13,16,17,20,38,39,49,52),
           (6,9,10,14,17,19,26,27,33,42,44,47,56),
           (3,8,14,17,23,24,28,29,34,36,41,54,55),
           (9,13,14,18,19,24,31,35,38,39,48,53),
           (10,14,17,21,26,27,35,37,38,51,56))
    for j,row in enumerate(order):
        for i in row:
            u=133.32+(i+.5)*(260.68-133.32)/63
            h=4.45+3.766*j+2.457
            f.pane(u,h,.215,1.574,.843,'#2f4652')
            _tilt(f,u,h,.242,1.517,.865,.436+.109*((i+j)%3))
            for sign in (-1,1):
                g.beam(f.point(u+sign*.738,h+.28,.239),f.point(u+sign*.738,h-.308,.53),
                       .028,.021,'#bfc3bd')
    return counts


def _bank(s):
    # Planted gaps and three-rail tree supports remain clear of the shore walk.
    g=s.static;g.begin('Lab 4 | waterside margin, covers and low planting')
    for u,v in ((151.69,280.263),(215.267,280.369),(240.676,280.266)):
        for j in range(5):
            x=u+(j-2)*.611
            g.flat(x,v,.533,1.313,.236,'#ddd1bb'if j%2 else '#d4c6ac')
            for side in (-1,1):g.flat(x,v+side*.411,.089,.043,.245,'#927957')
    # Covers visible in the planting at the foot of the curtain wall.
    for x,z in ((189.779,294.472),(196.713,294.177),(217.176,294.222),(231.578,294.279)):
        g.disk(x,z,.347,.22,'#a59f88',14)
        g.arc(x,z,.302,.228,.016,'#706e5f',n=14)
    for x,z in ((192.288,284.21),(216.471,284.08),(225.081,282.476)):
        g.disk(x,z,.102,.187,'#319caa',12)
    # Three staggered bank-side saplings. Model a braced trunk and the
    # hanging leaf sprays visible in the aerial close-up.
    def willow(q):
        rng=np.random.default_rng(4623)
        q.post(0,0,-.097,3.236,.084,'#665037',8)
        for j in range(3):
            a=j*2.0944
            q.beam((.81*np.cos(a),-.082,.81*np.sin(a)),(0,1.627,0),.054,.061,'#846b48')
        q.post(0,0,1.547,1.672,.13,'#4c4d37',8)
        for j in range(13):
            a=j*2.39996;dx=np.cos(a);dz=np.sin(a)
            r=.819+.277*np.cos(j*1.33)
            y=3.103+.513*np.sin(j*.89)
            q.pipe((0,2.34+.231*np.sin(j),0),(r*dx,y,r*dz),.034,'#69553b',5)
            q.orb(.393*r*dx,y+.027,.391*r*dz,.287,.368,.279,'carved:#7e9c49',7,4)
            for k in range(13):
                s0=r+rng.uniform(-.057,.172);a0=a+rng.uniform(-.524,.511)
                x=s0*np.cos(a0);z=s0*np.sin(a0)
                p=np.array([r*dx,y+.082,r*dz])
                length=rng.uniform(.916,1.795)
                for m in range(3):
                    t=(m+1)/3
                    h=length
                    Q=np.array([x+dx*.284*t,y+.146-h*t*t,z+dz*.237*t])
                    v=np.array([-.047*dz,0,.047*dx])
                    q.quad(p-v,p+v,Q+v*.711,Q-v*.711,('#839d48','#94a843','#93ae51','#65893a')[k%4])
                    side=1 if (k+m)%2 else -1
                    A=p*.58+Q*.42
                    q.raw([A-.42*v,A+.42*v,A+side*v*2.8+[dx*.067,-.166,dz*.055]],[[0,1,2]],
                          ('#8aa946','#98b459','#6e8b36')[(m+j)%3])
                    p=Q
    s.kit('Lab shore | willow',willow)
    for x,z,a,k in [(218.471,278.348,.79,.973),(221.037,278.884,-.312,1.098),(222.77,279.028,1.93,1.012)]:
        s.place('Lab shore | willow',x,.165,z,a,k)
    # Leaf variation is concentrated inside the low linear beds.
    for a,b in ((153.46,158.714),(166.569,176.571),(179.95,206.01),(215.763,240.689)):
        for i in range(round((b-a)/.596)):
            x=a+i*.596
            if any(abs(x-k)<.546 for k in (189.779,196.713,217.176,231.578)):continue
            for j in range(3):
                z=293.02+j*1.371+.165*np.sin(i*1.067)
                if 238.816<x<242.02:continue
                s.place('Privet',x,.191,z,i*2.389+.143*j,.783+.137*np.sin(i*2.314))
    def bedding(part):
        rng=np.random.default_rng(24716)
        for j in range(29):
            u,v=rng.uniform(-.38,.38),rng.uniform(-.51,.51)
            h=rng.uniform(.173,.265)
            for k in range(3):
                t=(2*k+j)*2.37;dx,dz=np.cos(t),np.sin(t)
                part.raw([[u-.061*dz,.015,v+.061*dx],[u+.061*dz,.015,v-.061*dx],[u+.157*dx,h,v+.157*dz]],
                          [[0,1,2]],('#739145','#7a983d','#93a453')[(k+j)%3])
    s.kit('Lab shore | low bed',bedding)
    for a,b in [(154.18,158.581),(166.681,176.62),(179.99,205.936),(215.935,238.896)]:
        for i,x in enumerate(np.arange(a,b,.859)):
            if any(abs(x-k)<.677 for k in (189.779,196.713,217.176,231.578)):continue
            for j,z in enumerate((293.451,294.56,295.644)):
                s.place('Lab shore | low bed',x,.191,z,(i%2)*np.pi,.909+.089*np.sin(i*2.419+j))


def _yellow_box(g,x,z,X1,t):
    g.border((x+X1)/2,(z+t)/2,X1-x,t-z,.226,.099,YELLOW)
    g.stroke(x,z,X1,t,.231,.104,YELLOW)
    g.stroke(x,t,X1,z,.238,.104,YELLOW)



def _side_entries(g):
    """The higher shore view shows a pale single door close to the corner,
    then a second canopy beyond it. Estimate their centres from the bend."""
    f=_Face(g,0,297.,-1)
    g.begin('Lab 4 | corner doors, short steps and individual lights')
    x=240.363
    f.box(x,1.71,.263,1.68,2.94,.209,'#4b5757')
    f.box(x,1.706,.389,1.526,2.654,.07,'#adbfc3')
    f.box(x+.503,1.571,.456,.044,.543,.041,'#45494b')
    for y in (1.32,1.794):f.box(x+.503,y,.436,.051,.034,.091,'#525e62')
    f.awning(x,3.175,.21,2.18,1.38,2)
    for sign in (-1,1):
        f.pane(x+.879*sign,1.24,.246,.064,2.144,'#84999a')
        f.box(x+sign*.643,3.225,1.169,.087,.051,.422,'#bdc3bf')
    for j,(h,d) in enumerate(((.438,296.302),(.349,295.866),(.264,295.534))):
        depth=.572 if not j else .343
        g.box(x,(h+.133)*.5,d,1.995,h-.133,depth,'tile:#c6c1b7')
        g.flat(x,d-depth/2+.041,1.916,.042,h+.009,'#906d4d')
    g.tile((239.381,292.43,241.351,295.398),.22,'walk:#a39e93')
    for i in range(9):
        g.flat(x,292.579+i*.311,1.962,.044,.229,'#777776')
    g.box(242.213,.169,294.872,1.083,.091,1.044,'#c6ba9c')
    g.border(242.213,294.872,.927,.894,.224,.032,'#98795c')
    # Glass opening by the blue turning strip.
    f.awning(251.21,3.118,.245,3.865,1.211,2)
    _doors(f,251.21,.239,.327,3.401,2.79,4)
    g.tile((249.119,292.339,253.451,296.757),.217,'walk:#b4afa5')
    for i in range(12):
        g.flat(251.284,292.535+i*.363,4.222,.034,.229,'#777572')
    for u in (208.62,213.129,251.21):
        # Dark red oval caps visible at the wall side of each deep hood.
        g.orb(u+.375,3.196,296.422,.565,.033,.175,'#ab463d',14,4)
    # Slender street lights on the building-side verge. A pair of pale
    # banners hangs from the eastern pole. No invented text.
    for x,z in ((199.307,292.979),(229.167,292.985)):
        g.post(x,z,.162,.324,.161,'#abaea6',9)
        g.post(x,z,.31,5.925,.057,'#a4a9a6',8)
        g.pipe((x,5.751,z),(x,5.833,z-1.291),.041,'#b5b8b2',6)
        g.pipe((x,5.424,z),(x,5.788,z-.844),.024,'#959897',6)
        g.box(x,5.825,z-1.121,.33,.069,.633,'#c6c8be')
        g.box(x,5.78,z-1.153,.295,.047,.477,'#eee8d4')
        if x>220:
            for a in (-1,1):
                g.box(x+a*.319,3.166,z,.529,1.126,.016,'#9abebd')
                g.box(x+a*.319,2.877,z-.014,.513,.531,.021,'#efede1')
                g.box(x+a*.319,3.767,z,.636,.032,.046,'#909692')
                for i in range(3):g.box(x+a*.319,3.592-i*.132,z-.014,.282,.056,.027,'#e7efd9')
    # One small red object in the grass between the side doors.
    g.post(244.931,293.414,.139,.926,.126,'#af4938',9)
    g.post(244.931,293.414,.864,.929,.17,'#bd523c',9)
    g.pipe((244.695,.721,293.414),(245.154,.721,293.414),.081,'#ae3d27',9)
    g.post(244.931,293.414,.898,.981,.119,'#c04e37',9)
    for u in (244.712,245.123):
        g.pipe((u-.024,.72,293.414),(u+.024,.72,293.414),.094,'#bd5138',8)
    for j in range(5):
        u=244.931+.103*np.cos(j*1.257)
        v=293.414+.103*np.sin(j*1.257)
        g.post(u,v,.927,.958,.019,'#92382e',6)
    g.tile((242.006,292.542,249.031,296.532),.193,'lawn:#7d9f43')


def _lab_walk(g):
    g.begin('hz-lab-north-approach-paths')
    # The light lane and dark strip stay on the dry side. The blue band
    # begins only at the curved eastern end of the light paving.
    g.tile((133.514,287.362,244.524,292.492),.191,'walk:#c3c3bb')
    g.tile((133.521,290.701,244.533,292.487),.201,'walk:#57595b')
    for z in (287.428,290.721):
        for a,b in ((133.53,133.874),(150.793,194.14),(212.688,225.573),(242.554,244.514)):
            g.flat((a+b)/2,z,b-a,.089,.216,YELLOW)
    for x in np.arange(133.868,244.398,.971):
        g.flat(x,289.013,.018,3.217,.205,'#a0a39d')
    for z in (287.919,290.214):
        g.flat(189.,z,110.964,.022,.209,'#949894')
    for a,b in ((133.834,150.822),(194.116,212.714),(225.534,242.586)):
        g.tile((a,282.006,b,287.392),.192,'tile:#bdbdb8')
        for x in np.arange(a+.671,b-.015,.946):
            g.flat(x,284.709,.017,5.263,.207,'#9ca19f')
        _yellow_box(g,a+.05,282.062,b-.05,292.426)
    approaches=((159.493,166.133,295.571,.179,'#897e72'),
                (177.181,179.46,296.724,.237,'#c9c1af'),
                (206.436,215.269,296.928,.254,'#b5b2ac'))
    for a,b,end,v,c in approaches:
        g.quad((a,.202,292.484),(b,.202,292.484),(b,v,end),(a,v,end),'walk:'+c)
        for x in np.linspace(a+.16,b-.16,round((b-a)/.553)):
            g.quad((x,.211,292.52),(x+.018,.211,292.52),(x+.018,v+.007,end-.01),
                   (x,v+.007,end-.01),'#92958f')
    # Bed behind the two visible side doors. Stone joints stop at the
    # jambs and do not continue across the existing narrow lights.
    for y in np.arange(.57,3.74,.582):
        for a,b in ((154.093,154.885),(159.631,160.914),(164.949,165.771),(168.611,170.877),(172.041,173.639)):
            _Face(g,0,297.,-1).pane((a+b)/2,y,.469,b-a,.019,'#959794')
    for x in (161.726,164.13):
        _Face(g,0,297.,-1).box(x-.124,1.492,.593,.042,.344,.087,'#8d8982')
        _Face(g,0,297.,-1).box(x+.124,1.492,.593,.042,.344,.087,'#8d8982')
    # The second adjacent canopy is visible separately in the oblique and
    # overhead views. Retain the existing central, narrow and west entrances.
    f=_Face(g,0,297.,-1)
    _doors(f,213.129,.27,.288,3.169,2.751,4)
    f.awning(213.129,3.121,.222,4.026,1.167,2)
    for x in (208.62,213.129):
        f.pane(x,3.251,.368,1.057,.137,'#9f4940')
    for u,v in ((151.69,280.263),(215.267,280.369),(240.676,280.266)):
        g.box(u,.145,v,3.422,.136,1.729,'#c8bfb0')
        g.border(u,v,2.882,1.42,.219,.053,'#998c7e')
        for k in (-1,1):g.flat(u+k*.517,v,.057,1.368,.223,'#8b7867')
    for x,X1 in ((150.437,159.422),(166.159,177.125),(179.483,206.397),(215.318,242.121)):
        g.tile((x,292.519,X1,296.438),.194,'lawn:#7d9f43')
    for x in np.arange(134.71,155.,3.086):
        g.flat(x,293.555,2.826,.918,.211,'#aca69a')


def _bend(g,coords,width,ink,h):
    route=LineString(smooth(coords,3))
    poly=route.buffer(width/2,quad_segs=4,cap_style='flat')
    g.poly(poly,h,ink)
    return route


def _turns(g):
    # West end comes out at the beginning of the L2 approach. The far
    # bend on the other shore is seen behind the white bridge.
    g.begin('hz-lab-channel-turns')
    east=[(244.51,289.912),(251.82,289.912),(258.457,289.912),
          (263.649,292.176),(265.009,298.23),(265.009,306.24)]
    west=[(133.533,289.901),(125.732,289.901),(119.744,292.133),
          (119.744,302.613),(119.744,324.168)]
    _bend(g,east,5.118,'walk:#c2c2bd',.197)
    _bend(g,west,5.668,'walk:#bdbfba',.193)
    dark=_bend(g,[(133.509,291.601),(125.972,291.601),(121.755,294.593),
                  (121.642,300.815),(121.642,324.166)],1.696,'walk:#5d5e5f',.206)
    blue=_bend(g,[(244.523,291.622),(255.81,291.622),(261.082,291.773),
                  (263.211,295.397),(263.243,306.229)],1.657,'walk:'+CYAN,.207)
    g.tile((111.404,254.858,238.131,256.717),.184,'walk:#bfc0b7')
    g.tile((111.404,253.072,238.131,254.864),.186,'walk:#545858')
    for z in (253.121,254.852):
        g.flat(174.768,z,126.648,.091,.197,YELLOW)
    north=[(238.115,254.887),(253.811,254.887),(265.712,254.887),
           (268.295,251.151),(268.316,245.281)]
    _bend(g,north,3.639,'walk:#bfc1b9',.189)
    _bend(g,[(238.121,253.98),(240.367,253.98),(243.224,253.98)],1.729,'walk:#56595a',.198)
    blue2=_bend(g,[(243.219,253.983),(262.428,253.983),(266.789,252.913),
                   (267.428,248.042),(267.43,245.303)],1.742,'walk:'+CYAN,.204)
    for r in (blue,blue2,dark):
        for sign in (-1,1):
            g.poly(r.offset_curve(sign*.807).simplify(.003).buffer(.033,cap_style='flat',join_style=2).simplify(.001),.221,
                   YELLOW if sign>0 else '#e0e3dc')
        if r is dark:continue
        for s in np.arange(.671,r.length-.343,1.337):
            a=r.interpolate(s-.297)
            b=r.interpolate(s+.297)
            g.stroke(a.x,a.y,b.x,b.y,.223,.094,'#eeeee6')
    g.tile((188.605,250.555,209.301,252.883),.195,'tile:#a58e7c')
    for u in np.arange(188.814,209.227,.318):
        g.flat(u,251.668,.021,2.196,.212,'#857561')



def _plant(s,water):
    g=s.static
    g.begin('hz-lab-north-planted-margins')
    # The old second row lay in the new reach. Shift the paired crown and
    # trunk together. No model trees are added to the water footprint.
    destination={887:(124.898,264.072),888:(135.467,280.445),
        889:(147.769,264.317),890:(156.73,281.992),891:(168.922,264.105),
        892:(172.991,281.465),893:(186.378,280.453),894:(199.437,264.183),
        895:(208.834,263.549),896:(219.675,264.21),897:(228.927,280.318),
        898:(238.676,264.449),899:(250.055,264.32)}
    moved=[]
    for members in vertical_groups(s.key,s.inst):
        node,i=members[0]
        if node!=3 or i not in destination:continue
        x,_,z=s.inst[node][i]
        assert sh.intersects_xy(water,float(x),float(z)),(i,x,z)
        x,z=destination[i]
        assert not sh.intersects_xy(water.buffer(1.24),x,z)
        for n,j in members:s.inst[n][j,[0,2]]=x,z
        moved.append(i)
    assert set(moved)==set(destination)
    # These are the two existing poles beside the north path. Both retain
    # their horizontal locations and face in the original direction.
    standards=s.places['Street standard']
    raised=[]
    for k,(x,h,z,a,b) in enumerate(standards):
        if 120.<x<259. and abs(z-258.356)<.002:
            standards[k]=(x,LAWN,z,a,b)
            raised.append(k)
    for x in (152.174,169.33,184.31,191.81,201.672,219.719,227.322,238.223):
        s.place('Braced sapling',x,.189,294.372,x*.218,1.066)
    for x in (125.47,143.10,163.91,181.44,209.522,218.25,238.28,244.72):
        g.orb(x,.324,263.142,.611,.305,.554,'#7f923b',6,3)
    for x,z in ((251.617,281.557),(253.699,282.296),(251.318,263.429),
                (263.442,276.864),(264.379,267.981)):
        s.place('Braced sapling',x,LAWN,z,x*.188,1.422)
    for x in np.linspace(216.,237.,15):
        u=294.26+.411*np.sin(x*.327)
        s.place('Privet',x,.196,u,x*.81,.922)
        s.place('Privet',x+.612,.196,u+.209,x*.55,1.053)
    for x,z in [(246.288,294.811),(254.725,294.686)]:
        s.place('Braced sapling',x,.191 if x<249 else LAWN,z,x*.571,.854)
    for x in np.arange(242.763,248.724,.722):
        for z in (293.181,294.729,295.85):
            if np.hypot(x-244.931,z-293.414)>.47:
                s.place('Privet',x,.192,z,(x+z)*.598,.651+.102*np.sin(x*2.94))
    return moved,raised


def build(s):
    if s.key!='hangzhou':return []
    def old(p):
        x,y,z=p.min(0)
        X1,Y,t=p.max(0)
        return (x>132.34 and X1<260.99 and z>289.62 and t<296.509 and
                Y-y<.0001 and min(abs(Y-h) for h in (.17,.181,.209))<.0001)
    removed=retire(s.static,_south_labs,'hz-final-L1-L4',old)
    assert removed==12,removed
    g=s.static
    water=_water(g)
    _bridge(g)
    _lab_walk(g)
    _paint(g)
    _side_entries(g)
    curtain=_windows(s)
    _bank(s)
    _turns(g)
    trees,poles=_plant(s,water)
    assert len(poles)==2,poles
    s.notes.append(dict(section='Hangzhou | water garden by the south residences',
                  evidence=FILE,retiredPadFaces=removed,curtain=curtain,trees=trees,poles=poles,
                  waterArea=round(water.area,2),bridge=[[X,FIRST],[X,LAST],WIDTH],
                  note='对照校图和南区生活组团全景恢复两栋楼间水面、弧桥与浅滩，另接回原先门前短路和台阶。'))
    src=read(ROOT/FILE)['sources']['gallery']
    rows=[
        ('L4','实验四号楼北侧的水道','reach',[237.886,2.556,273.288],[205.307,17.566,272.801],55,1.61,
         '从南区食堂和实验四号楼之间向东看，水道尽头有一座小桥，桥后浅滩上散着石头。'),
        ('L4','北岸看白色小桥','arch',[246.86,.864,273.12],[232.161,2.738,267.397],44,1.57,
         '朝东南看，窄桥接在两岸的步道之间。桥面中部略抬起，两端的白色栏杆随桥面缓缓降低。'),
        ('L4','桥南的蓝色弯道','turn',[247.81,1.437,292.619],[235.365,7.746,282.452],49,1.54,
         '深色窄条在转弯前变为蓝色。临水玻璃墙上，一处短梯通向浅色单门，再往东能看到另一道短檐。门位按弯道和铺地关系估计。'),
        ('L4','并排短檐和临水黄框','doors',[205.18,1.612,289.53],[210.414,15.468,273.311],50,1.59,
         '首层玻璃前有两道浅色短檐。面前的铺地加宽，黄色交叉线两边可读“消防登高”和“严禁占用”。'),
        ('L4','短阶前的窄路和草坡','steps',[165.117,1.472,294.657],[170.418,4.668,283.775],48,1.5,
         '沿临水步道西行，两组浅色门前各有一段短阶。台阶下的深色铺地和路边的黄色细线相接。'),
        ('D1','从一号楼沿岸望向实验楼','shore',[220.446,2.715,290.811],[213.883,2.236,264.691],53,1.53,
         '一号楼南边的步道经过食堂外的台阶。水边的树和浅滩之间，能看见实验楼北侧的玻璃分格和成组外开窗。')]
    return [dict(id=id,title=t,code='refine-obs-groundhz3-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=src['url'],sourceTitle=src['title'],description=d)
            for id,t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    for id in ('L4','D1'):
        b=byid[id]
        text=('补实验四号楼北侧的水道、两岸步道和东端白色小桥，接回西侧门前铺地和双短檐。' if id=='L4'
              else '从一号楼南边可以隔着水道看实验四号楼，东侧小桥连接两岸步道。')
        b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
            review=b.get('review','')+text,limits=b.get('limits','')+'岸线按校图和南区生活组团全景估计。桥面、浅滩和门前铺地尺寸未实测，水面仅表示可见范围。')
        aliases=(['南实验楼水道','实验四号楼北桥','实验楼白桥','南区水道'] if id=='L4'
                 else ['一号楼南侧步道','南区宿舍水道'])
        b['aliases']=list(dict.fromkeys([*aliases,*b.get('aliases',[])]))
        b['sourceIds']=list(dict.fromkeys(['HZ.VRP','HZ.M',*b['sourceIds']]))
