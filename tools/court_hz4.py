"""C8/C9 north landing and the exterior of the glazed hall.
The freestanding wordmark records the panorama, not a permanent fixture.
"""
from collections import Counter
import numpy as np
from shapely.affinity import translate, scale
from sitekit import Geometry, ROOT, read, parts, tri, rings, sh
from observed_forum import _north_stairs, TOE, LAND, LOW, HIGH
from second_hz import _Face, _doors
import td_signs

FILE='evidence/court-hz4.json'
SRC=read(ROOT/FILE)['sources']['gallery']
METAL='steel:#a6b8b9'
PIER='#c8d1d2'
INK='#6a8187'
DOOR='#345c7d'


def _retire(s):
    # Retain the source transparent curtain. The old four opaque doors had
    # one canopy each, overlapping at three seams. Remove complete profiles.
    def choose(m,v,lo,hi,mid):
        x,y,z=lo.T
        X,Y,Z=hi.T
        if m==44:
            frame=((z>-171.884)&(Z<-171.711)&(x>-20.747)&(X<20.687)&
                   (y>6.10)&(Y<37.77))
            # The legacy cross braces sat farther back than the mullions.
            # Remove all 22 of them before fitting the new triangular bays.
            braces=((z>-171.425)&(Z<-171.275)&(x>-20.395)&(X<20.395)&
                    (y>35.13)&(Y<37.78))
            return frame|braces
        return ((x>-14.25)&(X<14.25)&(z>-173.096)&(Z<-171.839)&(y>6.18)&(Y<9.49))
    start=len(s.strip)
    s.edit({6,14,22,44,70},choose,'Hangzhou | north entrance canopy and curtain frames')
    counts={str(r['mat']):r['removed'] for r in s.strip[start:]}
    if counts!={'6':48,'14':192,'22':432,'44':576,'70':240}:
        raise ValueError(('Unexpected north canopy survey',counts))
    # Match only the centre treads, risers and their joint lines. Keep the
    # original flanking flights, landing, planter crowns and cheek walls.
    g=s.static
    old=Geometry(s.key)
    _north_stairs(old)
    removing=Counter()
    for c,rows in old.parts.items():
        for t in rows:
            x,_,z=t.min((0,1))
            X,_,Z=t.max((0,1))
            if x>-1.852 and X<1.852 and X-x>.006 and Z-z<1.92:
                removing[(c,t.tobytes())]+=1
    count=0
    for c in sorted(set(k for k,t in removing)):
        keep=[]
        for t in g.parts[c]:
            k=c,t.tobytes()
            if removing[k]:
                removing[k]-=1
                count+=len(t)
            else:
                keep.append(t)
        if keep:
            g.parts[c]=keep
        else:
            g.parts.pop(c,None)
    if sum(removing.values()) or count!=144:
        raise ValueError(('Unexpected wide central stair',count))
    g.stats['hz-forum-north-stairs']-=count
    counts['centreStair']=count
    return counts


def _portal(g):
    """Three groups of leaves, two broad intermediate stiles and one hood."""
    g.begin('hz-north-glazed-portal')
    f=_Face(g,0,-171.721,-1)
    # The glazing has no new room or walkable region behind it. Count
    # the visible leaves from the near oblique view across the open well.
    ext=[(-8.571,-3.768,4),(-3.419,3.419,6),(3.768,8.571,4)]
    for a,b,n in ext:
        u,w=(a+b)/2,b-a
        _doors(f,u,HIGH,.168,w,2.631,n,True)
        f.pane(u,9.047,.147,w-.025,.421,'caseglass:#9bbcbf')
        f.box(u,8.883,.228,w+.044,.066,.14,'#b9c5c6')
        for k in np.linspace(a,b,n+1):
            f.box(k,9.087,.207,.057,.387,.108,'#9baeb0')
    for u in (-3.594,3.594):
        f.box(u,7.752,.241,.316,3.074,.464,PIER)
        for k in (-.108,.108):
            f.box(u+k,7.754,.483,.038,3.056,.043,'#e3e8e3')
        f.box(u,7.749,.485,.021,3.052,.033,'#75868d')
    for side in (-1,1):
        f.box(side*8.67,7.757,.206,.109,3.062,.37,'#a6b7ba')
        f.box(side*9.171,7.751,.129,.083,3.078,.231,'#a3b7b5')
        # The horizontal blue line continues to both ends of the glass.
        edges=np.linspace(8.76,19.944,5)
        for a,b in zip(edges,edges[1:]):
            f.pane(side*(a+b)/2,7.321,.142,b-a-.104,.101,DOOR)
            for x in np.linspace(a+.36,b-.36,3):
                f.pane(side*x,7.323,.152,.128,.021,'#94b1bf')
        f.box(side*14.28,6.263,.114,11.337,.091,.152,'#8ba1a4')
    # A single metal fascia. The roof is set near the glass and projects
    # towards the opening; the well starts farther north at z=-176.95.
    g.box(0,9.336,-172.761,18.412,.139,2.156,'#839293')
    g.box(0,9.338,-173.841,18.431,.157,.087,'#c3cfd0')
    for j in range(16):
        x=(j-7.5)*1.15
        g.flat(x,-172.751,1.133,2.06,9.414,'#bec5c4' if j%3 else '#b6c1c0')
        g.flat(x,-172.726,1.119,2.077,9.257,'#aebbbb')
        if j%2:
            g.flat(x,-173.347,.224,.096,9.246,'#d5dacb')
    for x in np.linspace(-9.197,9.197,17):
        g.box(x,9.248,-172.759,.051,.056,2.072,'#a0aeb0')
    for x in np.linspace(-7.96,7.96,5):
        g.beam((x,9.446,-173.41),(x,9.779,-171.85),.044,.036,METAL)
        g.box(x,9.435,-173.379,.117,.062,.223,INK)
        g.box(x,9.74,-171.809,.1,.37,.223,INK)


def _frame(g):
    """Transparent north screen with a braced top edge below the skylight."""
    g.begin('hz-north-curtain-grid')
    a,b=-20.663,20.602
    z=-171.782
    # The side profiles stop on the source structural columns.
    spans=np.linspace(a,b,19)
    levels=np.linspace(9.543,37.693,12)
    for i,x in enumerate(spans):
        y=HIGH if abs(x)>9.225 else 9.399
        g.box(x,(y+37.701)/2,z,.099,37.701-y,.165,'#90a9aa')
        g.box(x,(y+.008+37.692)/2,z-.097,.051,37.684-y,.048,'#bfcfce')
        # Glazing clips on the centre joint. Clear of the wide side columns.
        if 0<i<len(spans)-1:
            for j,Y in enumerate(levels[1:-1]):
                g.box(x,Y,z-.132,.142,.103,.074,'#778f94')
    for j,y in enumerate(levels):
        w=.102 if j in (0,11) else .071
        g.box(-.03,y,z-.004,41.374,w,.142,'#52676b')
        g.box(-.03,y,z-.083,41.353,w*.58,.047,'#7f8e90')
    # The diagonal members are visible against the underside of the roof.
    for i,(u,v) in enumerate(zip(spans,spans[1:])):
        y,Y=levels[-2],levels[-1]
        if i%2==0:
            y,Y=Y,y
        g.beam((u+.06,y+(Y-y)*.02,-171.617),
               (v-.06,Y+(y-Y)*.02,-171.617),.109,.139,'#779392')
    for y in (levels[-2],levels[-1]):
        g.box(-.03,y,-171.592,41.312,.133,.211,'#8ba5a4')
    return [len(spans)-1,len(levels)-1]


def _steps(g):
    """Restore the block bonds and seams, each broad tread spanning three
    shallower ones. Keep original landing coordinates and flower boxes."""
    g.begin('hz-north-steps-stonework')
    flight=(LAND-TOE-2.1)/2
    rise=(HIGH-LOW)/36
    pitch=flight/18
    for index,(z0,y0) in enumerate(((TOE,LOW),(TOE+flight+2.1,(HIGH+LOW)*.5))):
        for j in range(6):
            z=z0+3*j*pitch
            h=y0+j*rise*3
            H=h+3*rise
            g.quad((-1.85,h,z),(1.85,h,z),(1.85,H,z),(-1.85,H,z),'#7c8c94')
            # Six individual stone faces and fewer seams on the tread.
            for k in range(6):
                u=-1.85+k*3.7/6
                v=u+3.7/6
                shade=('#afb9bf','#bcc5ca','#a8b2bb','#b8c1c6')[(k+3*j+index)%4]
                g.quad((u+.008,h+.008,z-.016),(v-.008,h+.008,z-.016),
                       (v-.008,H-.039,z-.016),(u+.008,H-.039,z-.016),shade)
            g.tile((-1.85,z,1.85,z+pitch*3),H,'#dee1df')
            g.flat(0,z+.036,3.69,.054,H+.009,'#acb8b9')
            g.box(0,H-.026,z-.02,3.694,.052,.034,'#d4dcdb')
            for u in (-.941,0,.941):
                g.flat(u,z+pitch*1.5,.017,pitch*3-.027,H+.012,'#a0aaaa')
        for j in range(18):
            z=z0+pitch*j
            y=y0+(j+1)*rise
            for side in (-1,1):
                # Frequent fine joints across both wide flights. No
                # horizontal overlay on the existing dark nosing band.
                for u in np.arange(2.405,15.762,1.015):
                    x=side*u
                    g.flat(x,z+.548*pitch,.016,pitch-.103,y+.011,'#9aa2a4')
                    g.quad((x-.008,y-rise+.007,z-.009),(x+.008,y-rise+.007,z-.009),
                           (x+.008,y-.007,z-.009),(x-.008,y-.007,z-.009),'#898e92')
    # Narrow grate at the toe, before the first stone riser.
    g.box(0,.273,TOE-.137,31.672,.047,.211,'#90999d')
    for x in np.arange(-15.751,15.766,.128):
        g.flat(x,TOE-.137,.042,.137,.304,'#56686e')
    for u in np.arange(-15.925,16.04,.455):
        if abs(u/1.82-round(u/1.82))>.14:
            g.flat(u,-221.963,.012,3.707,.276,'#978777')
    for z in np.arange(-223.577,-220.202,.438):
        if min(abs(z-p)for p in (-223.57,-221.82,-220.07))>.14:
            g.flat(0,z,32.886,.014,.279,'#9a8875')


def _well(g):
    """Add the two courses on the far wall, a narrow upper grate and the
    silver shoes of the existing rail. Keep the whole well open."""
    g.begin('hz-north-well-edge')
    g.box(0,5.669,-177.524,22.214,1.02,.067,'#7b8d95')
    for j in range(17):
        u=(j-8)*1.306
        for k in range(2):
            h=5.418+k*.502
            g.box(u,h,-177.569,1.292,.486,.049,'#aeb9bd' if k else '#a1aeb5')
    g.box(0,6.217,-189.663,22.707,.074,.192,'#909b9b')
    for x in np.arange(-11.274,11.312,.121):
        g.flat(x,-189.663,.036,.124,6.263,'#485b62')
    for j in range(1,13):
        u=-11.23+22.46*j/13
        for z in (-189.231,-176.82):
            g.box(u,6.376,z,.098,.117,.129,'#8a9c9d')
            g.box(u,7.291,z,.069,.076,.126,METAL)
    for a,b in ((-20.,-11.48),(11.48,20.)):
        for z in np.arange(-195.41,-171.644,.801):
            g.flat((a+b)/2,z,b-a,.013,6.244,'#9ba4a5')
    # The visible low strip at the head of the stairs is outside the glass.
    g.flat(0,-195.521,31.547,.149,6.251,'#909c9f')


def _solid(g,shape,x,y,z,w,h,depth,face,edge):
    """Extrude centred lettering with the counters left open.
    The camera looks south, so reading order runs towards negative x."""
    a,b,A,B=shape.bounds
    shape=translate(shape,-(a+A)/2,-b)
    shape=scale(shape,-w/(A-a),h/(B-b),origin=(0,0))
    for p in parts(shape):
        v,f=tri(p)
        g.raw(np.c_[x+v[:,0],y+v[:,1],np.full(len(v),z)],f,face)
        g.raw(np.c_[x+v[:,0],y+v[:,1],np.full(len(v),z+depth)],f[:,::-1],face)
        for ring in rings(p):
            for (u,v),(U,V) in zip(ring,np.roll(ring,-1,axis=0)):
                g.quad((x+u,y+v,z),(x+U,y+V,z),
                       (x+U,y+V,z+depth),(x+u,y+v,z+depth),edge)


def _heart():
    # A continuous red loop with rounded shoulders and a shallow notch.
    arcs=(((0.,.037),(.116,.116),(.555,.397),(.555,.673)),
          ((.555,.673),(.555,.907),(.302,.993),(.106,.876)),
          ((.106,.876),(.052,.844),(.034,.833),(0.,.833)))
    pts=[]
    for a,b,c,d in arcs:
        a,b,c,d=map(np.asarray,(a,b,c,d))
        for t in np.arange(14)/14:
            pts.append(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3)
    curve=[*pts,[0.,.833],*[[-x,y]for x,y in pts[:0:-1]],pts[0]]
    result=sh.LineString(curve).buffer(.077,quad_segs=3).simplify(.0018)
    if len(result.interiors)!=1:
        raise ValueError('Heart must have exactly one opening')
    return result


def _mark(g):
    # Separate exterior object. Neither the location nor permanence is
    # inferred from older pictures in which the mark cannot be resolved.
    g.begin('hz-north-pano-wordmark')
    z=-221.806
    g.box(0,.397,z,4.578,.254,.625,'#e5e7e4')
    g.box(0,.527,z,4.591,.041,.638,'#f1f2ef')
    g.box(2.008,1.092,z,.174,1.117,.201,'#f4f5f0')
    _solid(g,_heart(),1.111,.537,z-.106,1.361,1.102,.215,'#e5262b','#b61f27')
    for name,x,w in (('北',-.296,1.136),('航',-1.578,1.149)):
        char=td_signs.contour(name)[0].buffer(6.8,quad_segs=2).simplify(2.4)
        _solid(g,char,x,.532,z-.097,w,1.124,.21,'#f5f5f0','#c3cecf')
        # Short rear ties join the detached top of 亢 to the lower strokes.
        if name=='航':
            for dx in (-.424,-.124):
                g.box(x+dx,1.291,z+.079,.031,.239,.062,'#c1cac9')
    # A small inscription on the left end of the base. No invented seal.
    g.label('北京航空航天大学',(1.615,.409,z-.319),.727,'#36557b','north')


def build(s):
    if s.key!='hangzhou':
        return []
    cuts=_retire(s)
    g=s.static
    _portal(g)
    spans=_frame(g)
    _steps(g)
    _well(g)
    _mark(g)
    s.notes.append(dict(section='Hangzhou | central stair and glazed north entrance',
                        evidence=FILE,retired=cuts,curtainGrid=spans,doorGroups=[4,6,4],
                        centralTreads=[6,6],sideTreads=[18,18],wellDeckY=HIGH,
                        wordmark='招生全景拍摄时的独立字牌，未核实长期陈设。',
                        note='保留原玻璃和高台开口，补通长雨篷、三组玻璃门的外观、幕墙上缘斜撑及宽阶石材分块。'))
    rows=[
        ('全景里的北航红心字牌','mark',[.01,1.332,-221.749],[-.724,2.397,-226.736],42,1.54,
         '宽阶前的白色底座上，白色字母和“北航”两字之间有一颗镂空的红心。字牌按招生全景拍摄时的样子复原，未确认是否一直陈设。'),
        ('宽阶和两旁的密阶','steps',[.412,3.111,-210.4],[-6.059,5.311,-222.79],49,1.52,
         '中轴上的一级宽阶约跨过两侧的三级密阶。浅色宽阶的正面能看到石材分块，到了休息平台又与两侧的踏步齐平。'),
        ('雨篷下的三组玻璃门','portal',[.005,8.384,-171.9],[1.8,9.76,-188.05],46,1.58,
         '通长雨篷下有两根较宽的立柱，把门面隔成三组。玻璃上的蓝色横条延伸到左右两侧的长窗。'),
        ('下沉空间边缘的两道栏杆','edge',[1.99,5.963,-178.177],[-14.24,12.339,-194.267],47,1.55,
         '平台上的玻璃栏杆围着下沉空间，长边能望见对面的浅色挂板、两根白柱和下方的一排暗窗。'),
        ('玻璃幕墙顶端的连续斜撑','frame',[1.27,34.438,-171.772],[-10.871,27.442,-192.004],46,1.5,
         '幕墙竖梃一直向上接到屋盖。透过上端的玻璃，可以看到斜杆同上下两道横梁组成的一排三角形。')]
    return [dict(id='HZ-CN-N',title=t,code='refine-obs-courthz4-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=SRC['url'],sourceTitle=SRC['title'],description=d)
            for t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    b=byid['HZ-CN-N']
    old=read(ROOT/FILE)['sources']['earlier']
    ref('HZ.NORTH.OLD',old['title'],old['url'],old['observation'],old['date'])
    b.update(geometryUpdated=True,
        facade='北广场中轴是上下两段宽阶，两旁是密阶和花箱。高平台环着下沉空间，尽头的玻璃幕墙下有一道长雨篷。',
        review='从北区食堂一侧向南望，医务中心在左边，音乐厅在右边。中央门面由两根宽立柱分为三组，两侧是通长的玻璃窗。',
        work='按招生全景补中央宽阶的石材分块、铺地和独立字牌，重做门前雨篷、三组玻璃门、上部幕墙分格与下沉空间的收边。',
        latestChange='补上全景里的红心字牌和宽阶分块，按图调整玻璃门架、幕墙斜撑和平台下的立面。',
        limits='红心字牌按同一组招生全景的两个机位复原。拍摄日期不详，较早航拍也未能证实它长期存在。门扇数量、台阶分块、结构节点和尺寸按图估计。门与连廊只表示室外可见的外观，通行条件未核实。')
    b['sourceIds']=list(dict.fromkeys(['HZ.C8','HZ.C9','HZ.SN','HZ.NORTH.OLD',*b['sourceIds']]))
    b['aliases']=list(dict.fromkeys(['北广场中央台阶','北广场玻璃门架','北广场红心字牌',*b.get('aliases',[])]))
