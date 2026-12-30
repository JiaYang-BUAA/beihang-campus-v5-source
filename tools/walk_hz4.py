"""South face of the library, two offset terrace crests and the east bank."""
import numpy as np
from sitekit import ROOT,read,array,rect,Polygon,sh
from second_hz import _Face
from walk_hz3 import _grille

FILE='evidence/walk-hz4.json'
W,E=20.57,79.71
Z=194.07
LEFT=19.95
TURN=57.81
END=79.817
SILL=6.22
HORIZONTAL=9.621
HEAD=13.418
LOW=.267
EDGE=222.27
PLAIN='#c2cacc'
DARK='#495961'
SILVER='#b3c0c2'
LIGHT='#e4e5dd'
STEEL='steel:#aebabc'


def _screen(mat,l,h):
    x,y,z=l.T
    X,Y,Z1=h.T
    here=(x>20.33)&(X<80.001)&(z>193.94)&(Z1<195.417)&(Y<33.26)
    if mat==70:
        # Include the full return of the long projecting fascia.
        return here&((y>9.6)|((y>9.33)&(Y<9.67)&
                    ((abs(x-20.36)<.002)|(abs(X-79.92)<.002))))
    return here&(y>9.6)


def _finish(mat,rgb):
    col=np.asarray(rgb,dtype=float)/255.
    col=np.where(col<=.0031308,12.92*col,1.055*col**(1/2.4)-.055)
    return ('steel:' if mat in (22,72) else 'pane:' if mat==71 else '')+'#'+''.join(
        '%02x'%round(x*255)for x in col)


def _screen_above_glass(s):
    # The two rows of windows rise from the high landing. The old fascia
    # crossed the upper row. Preserve the upper screen's footprint, top
    # datum, aperture rhythm, returns and tilted windows. Work on a copy
    # of each complete profile so shared or retained vertices never move.
    g=s.static
    g.begin('hz-library-adjusted-south-screen')
    want={22:60,70:1904,71:314,72:516}
    counts={}
    for pi,p in enumerate(s.d['meshes'][0]['primitives']):
        mat=p['material']
        if mat not in want:continue
        if pi not in s.cache:
            v=array(s.d,s.b,p['attributes']['POSITION'])
            idx=array(s.d,s.b,p['indices']).reshape(-1,3)
            s.cache[pi]=v,idx,np.ones(len(idx),bool)
        v,idx,keep=s.cache[pi]
        live=np.flatnonzero(keep)
        tri=v[idx[live]]
        chosen=live[_screen(mat,tri.min(1),tri.max(1))]
        counts[mat]=len(chosen)
        mask=np.zeros(len(keep),bool)
        mask[chosen]=True
        if np.intersect1d(idx[keep&~mask],idx[chosen]).size:
            raise ValueError(('Shared south screen vertices',mat))
        piece=v[idx[chosen]].astype(float)
        piece[:,:,1]=HEAD+(piece[:,:,1]-9.3325)*((33.191-HEAD)/(33.191-9.3325))
        if 'COLOR_0'in p['attributes']:
            rgb=array(s.d,s.b,p['attributes']['COLOR_0'])[idx[chosen],:3]
            if np.ptp(rgb,axis=1).any():
                raise ValueError('The wing now has nonuniform triangle colours')
            rgb=rgb[:,0]
        else:
            base=s.d['materials'][mat]['pbrMetallicRoughness']['baseColorFactor'][:3]
            rgb=np.tile(np.rint(np.asarray(base)*255),(len(chosen),1))
        for color in np.unique(rgb,axis=0):
            q=piece[(rgb==color).all(1)]
            g.raw(q.reshape(-1,3),np.arange(q.size//3).reshape(-1,3),_finish(mat,color))
        keep[chosen]=False
        s.strip.append(dict(tag='Hangzhou | south screen of the library',mat=mat,
                            removed=len(chosen),primitive=pi))
    if counts!=want:
        raise ValueError(('Check the library screen',counts))
    return counts


def _retire(s):
    def select(m,v,lo,hi,mid):
        x,y,z=lo.T
        X,Y,Z1=hi.T
        bank=(x>20.55)&(X<79.72)&(z>193.75)&(Z1<212.495)&(y>.11)&(Y<8.05)
        if m in (8,17):return bank
        if m==18:return bank&(y>.179)&(Y<7.923)&(Z1-z>18.)
        if m==20:return (x>20.8)&(X<79.37)&(z>213.36)&(Z1<215.82)&(Y<1.18)&(y>-.01)
        if m==70:return (x>20.54)&(X<79.747)&(z>194.21)&(Z1<194.41)&(y>1.159)&(Y<9.44)
    want={8:32,17:4,18:8,20:60,70:480}
    start=len(s.strip)
    s.edit(set(want),select,'Hangzhou | former library lawn breaks and obsolete platform flight')
    cuts={r['mat']:r['removed']for r in s.strip[start:]}
    if cuts!=want:
        raise ValueError(('Check the existing library podium',cuts))
    return cuts


def _stone(f,a,b,y,Y,count,rows,depth):
    f.box((a+b)/2,(y+Y)/2,depth,b-a,Y-y,.184,PLAIN)
    for u in np.linspace(a,b,count+1)[1:-1]:
        f.pane(u,(y+Y)/2,depth+.101,.018,Y-y-.024,'#909da0')
    for h in np.linspace(y,Y,rows+1)[1:-1]:
        f.pane((a+b)/2,h,depth+.106,b-a-.006,.015,'#939fa2')


def _glazing(g):
    g.begin('hz-library-banded-glass')
    f=_Face(g,0,Z,1)
    # As viewed across the staircase, the westmost lower panes are replaced
    # by six courses of light stone. Glazing continues above the stone.
    count=37
    xs=np.linspace(W-.027,E+.009,count+1)
    edge=xs[11]
    _stone(f,xs[0],edge,6.155,HORIZONTAL,11,6,.279)
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        u=(a+b)*.5
        w=b-a
        f.pane(u,11.504,.289,w-.014,3.748,
               ('#618393','#668692','#537686','#587b8b','#587a8a')[i%5])
        if i in (2,6,9,14,18,23,27,31,35):
            for h in (10.84,12.127):
                f.box(u,h,.341,w-.061,.077,.134,'#475967')
            for x in (a+.071,b-.071):
                f.box(x,11.482,.344,.035,1.237,.124,DARK)
        if i>=11:
            f.pane(u,7.903,.287,w-.009,3.411,
                   ('#3e626c','#496976','#496778','#426575')[i%4])
            f.pane(u,6.764,.301,w-.041,1.054,'#486969')
        f.box(u,13.326,.288,w-.008,.119,.182,'#83989f')
    for i,x in enumerate(xs):
        low=HORIZONTAL-.014 if i<11 else 6.169
        f.box(x,(low+13.417)/2,.364,.066,13.417-low,.204,'#aebdbf')
        f.box(x,(low+13.397)/2,.47,.036,13.381-low,.035,'#d5dcda')
    f.box((W+E)*.5,9.627,.344,59.185,.126,.208,'#d7dedd')
    f.box((W+E)*.5,13.389,.562,59.356,.114,1.056,'#c3d0cf')
    f.box((edge+E)*.5,6.291,.388,E-edge+.016,.152,.158,'#9babad')
    # Recessed western return. The two grilles and projecting cap face the
    # high platform. Retain the original hall and library entrance farther in.
    wall=_Face(g,20.041,0,-2)
    end=194.48
    _stone(wall,182.417,end,6.167,9.621,8,6,.075)
    for u,v in zip(np.linspace(182.417,end,9),np.linspace(182.417,end,9)[1:]):
        wall.pane((u+v)/2,11.511,.073,v-u-.016,3.742,'#496a72')
        wall.box(u,11.503,.109,.067,3.792,.127,SILVER)
    wall.box(end-.018,11.539,.118,.082,3.753,.159,SILVER)
    wall.box(188.44,9.617,.129,12.096,.102,.171,'#c0cbcc')
    wall.box(188.427,13.412,.077,12.123,.126,.255,'#a8b9ba')
    for h in (10.743,12.129):
        wall.box(187.696,h,.172,1.407,.069,.093,DARK)
    # Return the little stone pier to the recessed south glazing.
    g.box(20.232,7.867,194.421,.673,3.479,.156,'#b4c1c4')
    g.box(20.235,11.512,194.406,.654,3.768,.081,'#496e79')
    g.box(20.231,13.349,194.347,.721,.178,.201,'#b0babe')
    for h in np.linspace(6.19,9.622,7)[1:-1]:
        g.box(20.242,h,194.503,.661,.013,.016,'#8f9ba4')
    # Keep the jamb closed at the west end of the side strip.
    g.box(20.224,9.843,182.431,.558,7.241,.062,'#9ba8a9')
    _grille(g,19.885,-1,192.044,8.201,2.213,1.843,18)
    _grille(g,19.885,-1,189.79,8.254,1.413,1.153,11)
    wall.box(187.692,7.588,.184,1.411,2.759,.124,'#405564')
    for u in (187.008,187.687,188.378):
        wall.box(u,7.601,.235,.06,2.773,.079,'#b1c1c0')
    wall.box(187.697,8.726,.738,2.484,.095,1.347,'#a7baba')
    wall.box(187.703,8.743,1.409,2.51,.135,.055,'#d6dfdd')
    for u in (186.614,188.747):
        wall.box(u,8.654,.691,.047,.068,1.31,'#889693')
    return count,round(edge,3)


def _rail(g,a,b):
    # A recessed shoe, individual vertical joints and a thin silver cap.
    x,y,z=a
    X,Y,Z1=b
    size=np.hypot(X-x,Z1-z)
    n=round(size/1.692)
    g.beam(a,b,.181,.196,'#b9c3c3')
    g.beam((x,y+1.047,z),(X,Y+1.047,Z1),.072,.068,STEEL)
    g.quad((x,y+.073,z),(X,Y+.073,Z1),(X,Y+1.031,Z1),(x,y+1.031,z),'caseglass:#91b5b7')
    for i in range(n+1):
        u=i/n
        p,q,r=x+(X-x)*u,y+(Y-y)*u,z+(Z1-z)*u
        g.box(p,q+.547,r,.053,.974,.047,'#aababc')
        g.box(p,q+.157,r,.122,.099,.076,'#839396')
        g.box(p,q+.974,r,.095,.047,.068,STEEL)
    return n


def _lawns(g):
    g.begin('hz-library-terraced-lawn')
    # Two crests, with a continuous lower slope in front. The west edge
    # meets the new stair cheek at both the crest and the foot of the wall.
    t0,t1=202.16,206.875
    def crest(u):
        return t0+(t1-t0)*min(1.,(u-LEFT)/(TURN-LEFT))
    outline=Polygon([(20.012,194.34),(TURN,194.34),(TURN,t1),(LEFT,t0),
                     (LEFT,199.758),(20.012,199.758)])
    g.poly(outline,SILL,'tile:#cbd1d0',5.193)
    for i in range(22):
        x=21.096+1.699*i
        z=crest(x)
        g.flat(x,(z+194.657)/2,.013,z-194.657,SILL+.012,'#97a3a6')
    for z in np.arange(195.13,t1-.097,1.147):
        g.poly(outline.intersection(rect(20.038,z-.008,TURN-.016,z+.008)),
               SILL+.017,'#a2aead')
    g.box((TURN+END)/2,5.01,195.804,END-TURN-.018,9.776,2.903,'#adbbbb')
    g.tile((TURN,194.349,END,197.258),9.916,'#c1cace')
    g.quad((TURN,9.916,197.258),(END,9.916,197.258),
           (END,SILL,t1),(TURN,SILL,t1),'lawn:#7e9f42')
    g.quad((TURN,SILL,194.38),(TURN,9.915,194.38),
           (TURN,9.915,197.258),(TURN,SILL,t1),'#b2bdc3')
    for y in np.arange(6.79,9.90,.599):
        z=t1-(t1-197.258)*(y-SILL)/(9.916-SILL)
        g.quad((TURN-.016,y,194.421),(TURN-.016,y,z-.063),
               (TURN-.016,y+.017,z-.063),(TURN-.016,y+.017,194.421),'#929da5')
    for z in np.arange(195.098,206.676,1.366):
        h=min(9.89,SILL+(9.916-SILL)*(t1-z)/(t1-197.258))
        g.quad((TURN-.012,SILL,z),(TURN-.012,h,z),(TURN-.012,h,z+.013),(TURN-.012,SILL,z+.013),'#95a3a9')
    g.beam((TURN,9.939,197.258),(TURN,6.254,t1),.237,.081,LIGHT)
    # Main planted surface. The east return includes a short stone-edged
    # recess, whose purpose cannot be read from the photographs.
    g.quad((LEFT,SILL,t0),(TURN,SILL,t1),(TURN,LOW,EDGE),(LEFT,.342,EDGE),'lawn:#80a445')
    def h(z):
        return LOW+(SILL-LOW)*(EDGE-z)/(EDGE-t1)
    a,b,c=75.13,77.536,216.151
    for x,X,z,Z1 in ((TURN,a,t1,EDGE),(a,b,t1,c),(b,END,t1,EDGE)):
        g.quad((x,h(z),z),(X,h(z),z),(X,h(Z1),Z1),(x,h(Z1),Z1),'lawn:#7b9e40')
    g.quad((a,h(c)-.04,c),(b,h(c)-.04,c),(b,LOW,EDGE),(a,LOW,EDGE),'#838f92')
    g.quad((a,h(c)-.04,c),(a,h(c),c),(b,h(c),c),(b,h(c)-.04,c),'#9ca7a6')
    for x in (a,b):
        g.beam((x,h(c)+.017,c),(x,LOW+.037,EDGE),.159,.162,'#c9d2d0')
    for y,z,Y,Z1 in ((9.916,197.258,SILL,t1),(SILL,t1,LOW,EDGE)):
        g.quad((END,-.071,z),(END,y,z),(END,Y,Z1),(END,-.071,Z1),'#b9c3c1')
    # Keep the east return outside the old stone substructure. Its
    # joints stop at the sloping profile instead of crossing the grass.
    for y in np.arange(.652,9.89,.624):
        stop=(EDGE-(EDGE-t1)*(y-LOW)/(SILL-LOW) if y<SILL else
              t1-(t1-197.258)*(y-SILL)/(9.916-SILL))
        g.quad((END+.012,y,197.285),(END+.012,y,stop-.085),
               (END+.012,y+.016,stop-.085),(END+.012,y+.016,197.285),'#98a4ac')
    for z in np.arange(197.938,221.923,1.387):
        y=h(z) if z>t1 else SILL+(9.916-SILL)*(t1-z)/(t1-197.258)
        g.quad((END+.016,.084,z),(END+.016,.084,z+.018),
               (END+.016,y-.06,z+.018),(END+.016,y-.06,z),'#9aa6ae')
    g.quad((LEFT,-.068,EDGE),(LEFT,.342,EDGE),(TURN,LOW,EDGE),(TURN,-.068,EDGE),'#acb9ad')
    g.quad((TURN,-.068,EDGE),(TURN,LOW,EDGE),(END,LOW,EDGE),(END,-.068,EDGE),'#a5b1a9')
    lower=_rail(g,(20.057,6.265,crest(20.057)-.087),(57.68,6.265,t1-.087))
    upper=_rail(g,(TURN+.147,9.981,197.108),(END-.139,9.981,197.108))
    return [lower,upper]



def _forecourt(s):
    g=s.static
    g.begin('hz-library-south-footpath')
    # Keep the end of the striped apron and the grass verge put in by
    # the previous stair pass. The walkway meets both at their old levels.
    outline=rect(34.003,222.252,79.676,247.211).difference(rect(33.93,234.611,36.986,247.216))
    g.poly(outline,.225,'lawn:#87a748',.348)
    for z in (225.689,233.036):
        g.box(56.886,.169,z,45.669,.142,1.868,'walk:#c0bdb4')
        for x in np.arange(34.628,79.51,.81):
            g.flat(x,z,.015,1.849,.251,'#a7a6a0')
    for x in (46.95,68.76):
        for z in (229.256,238.645):
            g.box(x,.413,z,17.361,.395,.584,'#b3b9b8')
            g.box(x,.624,z,17.416,.066,.608,'#dadcd7')
            for a in np.arange(x-7.94,x+8.45,1.461):
                g.flat(a,z,.018,.589,.665,'#a6aeb0')
    g.box(58.12,.152,235.736,1.928,.164,17.914,'walk:#c7c3bb')
    for x,X,z,Z1 in ((36.986,57.064,244.68,247.239),(57.064,79.639,244.68,247.239)):
        g.tile((x,z,X,Z1),.241,'walk:#c9c9bc')
    for a,b,z,h in ((34.008,36.986,246.836,.244),(36.986,79.66,247.235,.241)):
        g.quad((a,h,z),(b,h,z),(b,.103,247.343),(a,.103,247.343),'#c6c6bf')
    for x,z in ((42.932,246.283),(53.935,246.03),(63.577,246.825),(75.028,245.853)):
        g.flat(x,z,1.198,1.176,.254,'lawn:#798944')
        g.border(x,z,1.219,1.216,.262,.067,'#dadad4')
    lamps=s.places['Street standard']
    idx=next(i for i,(x,y,z,a,k) in enumerate(lamps)if abs(x-73.14)<.05 and abs(z-246.324)<.02)
    x,y,z,a,k=lamps[idx]
    lamps[idx]=(x,.24,z,a,k)


def build(s):
    if s.key!='hangzhou':
        return []
    retired=_retire(s)
    recast=_screen_above_glass(s)
    count,edge=_glazing(s.static)
    spans=_lawns(s.static)
    _forecourt(s)
    s.notes.append(dict(section='Hangzhou | library outer south terraces',evidence=FILE,
                        oldPodium=retired,upperScreen=recast,upperLights=count,
                        wallBreakX=edge,glassRails=spans,
                        note='保留原图书馆内向入口和屋顶标高。南面高台恢复两层窗排、两道玻璃栏杆和连续草坡，移除旧版横跨草地的整排踏步。'))
    src=read(ROOT/FILE)['sources']['gallery']
    rows=[
        ('图书馆南侧的两层草坡','wing',[45.116,7.511,204.911],[6.871,10.414,246.749],47,1.6,
         '大台阶往东，大片草地一直抬高到玻璃栏杆边。东端另有一道较高的坡顶，后面的窗带伸到浅色竖片下方。'),
        ('从大台阶看西端百叶','wall',[20.151,8.957,190.777],[11.539,8.44,194.881],51,1.5,
         '从高台向东看，图书馆转角处的浅色石墙上有两处深色百叶。窄窗旁有一道短挑檐，楼上是转角长窗。'),
        ('石板墙上方的长窗','windows',[31.698,10.137,194.452],[24.515,9.377,207.482],46,1.54,
         '长窗沿着石板墙上缘展开，几格玻璃有深色横框。下层的浅色石板到中段收住，往东转为整排玻璃窗。'),
        ('高低平台交会的转角','turn',[59.817,8.717,201.752],[47.011,13.788,216.847],45,1.57,
         '较高的草坡沿石墙斜落，在低处接上横向的长栏杆。两道栏杆之间可以看到窗格和石板分缝。'),
        ('从东南面望向草坡东端','east',[71.257,4.937,211.567],[87.412,6.828,228.938],45,1.47,
         '靠近东端，草坡边有一条带浅色石边的短斜槽。这里只按照片保留轮廓，没有推断它通向何处。')]
    return [dict(id='C2',title=t,code='refine-obs-walkhz4-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=src['url'],sourceTitle=src['title'],description=d)
            for t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    b=byid['C2']
    change='按图重建图书馆南侧连续草坡、两道高低栏杆、转角百叶与窗带，调整上部竖片的起始高度。'
    b.update(geometryUpdated=True,latestChange=change,work=b.get('work','')+change,
        facade=b.get('facade','')+'南面长窗和石板墙临着高平台，斜向的草地从平台下方一直铺到大台阶东侧。',
        review=b.get('review','')+'从大台阶望向东边，可见转角的两处百叶和短挑檐。玻璃栏杆沿两道不同高度的坡顶展开。',
        limits=b.get('limits','')+'南面坡顶和窗带高度按影像比例推估。东端短斜槽和局部栏杆受视角遮挡，未核实用途或通行条件。')
    b['aliases']=list(dict.fromkeys(['图书馆南侧草坡','图书馆南侧平台','大台阶东翼',*b.get('aliases',[])]))
    b['sourceIds']=list(dict.fromkeys(['HZ.CT','HZ3.CAMP','HZ.M',*b['sourceIds']]))
