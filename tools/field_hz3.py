"""Hangzhou southern dining hall, looking west from the striped gallery.
Apertures are on the east face only. Interior views end at shaded back walls.
"""
from collections import Counter
import numpy as np
from sitekit import ROOT,Geometry,read,tri,rect,sh
from second_hz import _Face,_tilt,_doors

FILE='evidence/field-hz3.json'
SRC=read(ROOT/FILE)['sources']['gallery']
FLOOR=4.394
# The back of the existing east block is keyed to the TD base coordinates.
EAST=187.14285278
NORTH=209.8236389
SOUTH=246.87316895
WALL='#dddeda'
SIDE='#b3bec4'
HEAD='#7e898e'
SHADE='#3c545c'
FRAME='#73838b'
WHITE='#d2d7d6'
FINS='#613d36'


def _retire(s):
    """Replace exactly one east face, two dark strips and their fins.
    The north return, south square pattern and deck supports are retained.
    """
    first=len(s.strip)
    def choose(m,v,l,h,c):
        if m==34:
            return ((abs(l[:,0]-EAST)<.001)&(abs(h[:,0]-EAST)<.001)&
                    (abs(l[:,2]-NORTH)<.001)&(abs(h[:,2]-SOUTH)<.001)&
                    (abs(l[:,1])<.001)&(abs(h[:,1]-11.5)<.001))
        bars=(((l[:,2]>223.84)&(h[:,2]<224.16))|((l[:,2]>234.23)&(h[:,2]<234.57)))
        bars&=(l[:,0]>198.08)&(h[:,0]<209.92)&(l[:,1]>4.397)&(h[:,1]<4.415)
        return bars|((l[:,0]>186.92)&(h[:,0]<187.95)&
                (l[:,2]>211.598)&(h[:,2]<241.502)&
                (l[:,1]>4.549)&(h[:,1]<9.941))
    s.edit({34,70},choose,'Hangzhou | east canteen screen and service face')
    counts={str(r['mat']):r['removed'] for r in s.strip[first:]}
    # The earlier stair adjustment had already clipped several undersides.
    if counts!={'34':2,'70':728}:
        raise ValueError(('Unexpected east wall in the base survey',counts))

    # The preceding windows, door and paving were built after the base
    # survey. Match their complete, unmodified pieces instead of removing
    # unrelated details (roof boxes, balustrade or terrace) by proximity.
    tmp=Geometry(s.key)
    f=_Face(tmp,187,0,2)
    for z in (215.578,218.734,226.109,231.341,232.385,235.54,239.71):
        _tilt(f,z,9.256,.488,.74,.787,.421)
    for z in (218.736,223.981,227.12,229.221,230.272,233.425,235.53):
        _tilt(f,z,6.36,.49,.726,.737,.408)
    f.box(243.812,5.767,.361,3.693,2.736,.187,'#46586a')
    _doors(f,243.812,4.39,.481,3.22,2.51,4)
    for i in range(11):
        tmp.flat(187.618+.991*i,225.86,.961,32.247,4.393,
                 ('#babcbd','#d1d1cd','#a3a7a8','#c2c5c4','#d2d1cc')[i%5])
    for q in (216.683,231.97,238.126):
        tmp.flat(192.54,q,10.867,.209,4.409,'#777f83')
    missing=Counter((colour,a.tobytes())for colour,batches in tmp.parts.items()for a in batches)
    g=s.static
    n=0
    for colour in tmp.parts:
        kept=[]
        for a in g.parts[colour]:
            key=colour,a.tobytes()
            if missing[key]:
                missing[key]-=1
                n+=len(a)
            else:
                kept.append(a)
        if kept:
            g.parts[colour]=kept
        else:
            g.parts.pop(colour,None)
    if sum(missing.values()):
        raise ValueError('Old east gallery sashes no longer match')
    g.stats['hz-detail-south-canteen']-=n
    counts['earlierDetails']=n
    return counts


def _surface(f,poly,n,colour):
    """Tessellate the east plane with true openings, retaining each reveal."""
    for part in sh.get_parts(poly):
        if part.area<1.e-7:
            continue
        uv,faces=tri(part)
        f.g.raw(np.c_[np.full(len(uv),EAST+n),uv[:,1],uv[:,0]],faces[:,::-1],colour)


def _reveal(f,opening,depth):
    a,y,b,Y=opening
    def p(u,h,d):
        return f.point(u,h,-d)
    g=f.g
    for u,col in ((a,SIDE),(b,'#bac4c7')):
        g.quad(p(u,y,0),p(u,y,depth),p(u,Y,depth),p(u,Y,0),col)
    g.quad(p(a,Y,0),p(a,Y,depth),p(b,Y,depth),p(b,Y,0),HEAD)
    g.quad(p(a,y,0),p(b,y,0),p(b,y,depth),p(a,y,depth),
           '#d2d4d0' if y>FLOOR+.04 else '#929ca1')


def _screen(f,opening,tilted):
    """Timber-coloured fin bays set within a continuous white reveal."""
    a,y,b,Y=opening
    _reveal(f,opening,.629)
    h=Y-y
    pitch=(b-a)/15
    f.pane((a+b)*.5,(y+Y)*.5,-.629,b-a,h,'#293d45')
    for j in range(15):
        u=b-(j+.5)*pitch
        f.pane(u,y+(h-.531)*.5,-.609,pitch-.057,h-.577,
               ('#334c56','#3c5862','#405962','#334b55')[j%4])
        f.pane(u,Y-.255,-.601,pitch-.061,.471,'#45636e')
        f.box(u,Y-.511,-.581,pitch-.043,.046,.087,FRAME)
        if j in tilted:
            _tilt(f,u,Y-.233,-.536,pitch-.164,.457,.392)
    for j in range(1,15):
        u=b-j*pitch
        f.box(u,(y+Y)*.5,-.576,.127,h-.006,.096,SHADE)
        f.box(u,(y+Y)*.5,-.274,.117,h,.566,FINS)
        f.box(u,(y+Y)*.5,.018,.121,h-.023,.029,'#704238')
    for u in (a+.041,b-.041):
        f.box(u,(y+Y)*.5,-.571,.082,h-.023,.117,'#374451')
    # Distinct upper and lower flashings sit inside the recess.
    f.box((a+b)*.5,y+.019,-.306,b-a-.007,.038,.58,'#bfc6c4')
    f.box((a+b)*.5,Y-.026,-.301,b-a-.009,.052,.541,'#858d8e')


def _slot(f,opening):
    a,y,b,Y=opening
    h=Y-y
    u,v=(a+b)*.5,(y+Y)*.5
    _reveal(f,opening,.32)
    f.pane(u,v,-.32,b-a,h,'#253842')
    for j in range(4):
        q=a+(j+.5)*(b-a)/4
        f.pane(q,v,-.303,(b-a)/4-.053,h-.062,'#455b63' if j<2 else '#5f7579')
    for q in np.linspace(a,b,5)[1:-1]:
        f.box(q,v,-.271,.053,h-.001,.085,FRAME)
    f.box(u,y+.028,-.144,b-a-.008,.056,.333,'#c6cdcb')
    for q in (a+.024,b-.024):
        f.box(q,v,-.271,.047,h,.068,FRAME)


def _corner(f,opening):
    a,y,b,Y=opening
    d=min(.171,.11+(b-a)*.085)
    _reveal(f,opening,d)
    u,v=(a+b)*.5,(y+Y)*.5
    f.pane(u,v,-d,b-a,Y-y,'#41505a')
    f.pane(u,v,-d+.013,(b-a)*.84,(Y-y)*.84,
           '#43555b' if b-a<.31 else '#566e71')


def _service(f,opening,north=False):
    a,y,b,Y=opening
    d=.526 if north else .449
    h=Y-y
    u=(a+b)*.5
    _reveal(f,opening,d)
    f.pane(u,y+h*.5,-d,b-a,h,'#68767d')
    w=min(b-a-.13,1.821)
    for j in (-1,1):
        q=u+j*w*.25
        f.box(q,y+h*.488,-d+.041,w*.5-.019,h-.109,.075,'#c4cbcc' if north else '#b7c1c6')
        f.box(q,y+.106,-d+.084,w*.5-.028,.115,.018,'#9da9ab')
        f.box(u+j*.089,y+.942,-d+.121,.039,.284,.047,'#53616a')
        for level in (.829,1.052):
            f.box(u+j*.089,y+level,-d+.09,.037,.029,.049,'#788687')
        f.box(u+j*w*.5,y+h*.5,-d+.089,.052,h,.124,WHITE)
    f.box(u,Y-.044,-d+.097,w+.039,.075,.111,WHITE)
    f.box(u,y+.021,-d*.5,w+.022,.042,d-.011,'#879599')


def _passage(f,opening):
    # Only model the visible depth of the return. No interior layout.
    a,y,b,Y=opening
    d=2.78
    _reveal(f,opening,d)
    u=(a+b)*.5
    f.pane(u,(y+Y)*.5,-d,b-a,Y-y,'#3d505a')
    f.box(u,y+.231,-d+.048,b-a-.019,.462,.088,'#69777c')
    f.box(u,y+.483,-d+.064,b-a-.022,.047,.092,'#919e9e')
    f.box(u,Y-.119,-.362,b-a-.006,.237,.313,'#9ea6a8')
    f.box(u,Y-.157,-2.212,b-a-.009,.307,.281,'#868d90')
    f.box(u,y+.016,-1.388,b-a-.013,.032,2.762,'#8e9798')
    for q in (a+.312,(a+b)*.5,b-.302):
        f.box(q,y+.039,-1.383,.169,.019,2.741,'#747f85')


# Mark out the visible groups independently of the south face. The panorama
# cannot resolve the exact size of the smallest openings on the north end.
CORNER_PATTERN=(
    (0,0,3),(6,0,1),(8,0,1),(10,0,1),(13,0,3),(17,0,6),
    (10,2,1),(10,4,1),(6,4,1),(8,4,1),(13,4,3),
    (3,6,3),(7,6,5),(14,8,2),(19,8,3),(3,10,1),
    (14,11,1),(16,11,1),(18,12,3),(7,12,3),(13,13,3),
    (3,16,1),(0,18,1),(14,17,1),(16,17,1),(18,17,1),(20,17,1)
)


def _wall(g):
    g.begin('hz-food-east-punched-wall')
    f=_Face(g,EAST,0,2)
    screens=[(225.832,6.749,244.326,8.404),(225.832,9.012,244.326,10.716)]
    slots=[(219.488,y,224.018,y+.599) for y in (5.568,7.854,10.134)]
    doors=[(239.515,FLOOR,242.126,6.365),(214.865,FLOOR,217.386,6.452)]
    wide=(225.917,FLOOR,231.439,6.367)
    squares=[]
    for ix,iy,size in CORNER_PATTERN:
        x=214.037-.145*ix
        y=10.961-.121*iy
        d=.056+.099*size
        if size==1:
            d=.108
        squares.append((x-d,y-d,x,y))
    patches=[*screens,*slots,*doors,wide,*squares]
    cuts=sh.union_all([rect(*r) for r in patches])
    if len(sh.get_parts(cuts))!=len(patches):
        raise ValueError('An east wall opening cuts into its neighbour')
    wall=rect(NORTH,0.,SOUTH,11.50).difference(cuts)
    _surface(f,wall,0.,WALL)
    vertical=[rect(z-.006,FLOOR,z+.006,11.50)for z in np.arange(210.53,246.844,1.277)]
    horizontal=[rect(NORTH,y-.006,SOUTH,y+.006)for y in np.arange(4.94,11.39,.586)]
    seams=sh.union_all(vertical+horizontal).difference(cuts.buffer(.026,join_style='mitre'))
    _surface(f,seams,.011,'#c9cecc')

    g.begin('hz-food-east-screens')
    _screen(f,screens[0],{6,7,8,9})
    _screen(f,screens[1],{2,3,5,7,8,12})

    g.begin('hz-food-east-reveals')
    for r in slots:
        _slot(f,r)
    for r in squares:
        _corner(f,r)
    _service(f,doors[0])
    _service(f,doors[1],True)
    _passage(f,wide)

    # Pipe with a short return above the pale door. All points stop at the
    # edge of the photograph, so nothing is copied onto the north return.
    z0=219.083
    g.pipe(f.point(z0,4.65,.084),f.point(z0,6.556,.084),.029,'#74828b',7)
    g.pipe(f.point(z0,6.556,.084),f.point(209.954,6.556,.084),.029,'#73808b',7)
    for z in (210.311,212.438,214.719,217.59,219.079):
        f.box(z,6.56,.068,.055,.093,.153,FRAME)
    for y in (4.773,5.62):
        f.box(z0,y,.068,.093,.064,.153,FRAME)
    g.box(187.644,4.421,216.116,.944,.059,1.529,'#724239')
    g.flat(187.644,216.116,.865,1.447,4.459,'#783d34')
    return len(patches)



def _rooftop(g):
    """Retain the existing six cabinets. The low outer box run crosses in
    front of their bases, turns a corner and meets the low southern casing.
    """
    g.begin('hz-food-east-roof-edge')
    # Short edge posts follow a thin strip visible against the paving.
    g.box(186.934,11.723,228.297,.189,.103,36.592,'#d3d6d3')
    g.box(186.917,11.874,228.301,.032,.026,36.536,'#818d92')
    for z in np.linspace(210.063,246.528,29):
        g.box(186.917,11.819,z,.034,.134,.041,'#808b8c')
        g.box(186.917,11.784,z,.096,.032,.096,'#acb5b6')

    g.begin('hz-food-east-roof-ducts')
    lo,hi=212.631,238.512
    x=185.248
    y,Y=11.846,12.182
    z=(lo+hi)*.5
    g.box(x,(y+Y)*.5,z,.736,Y-y,hi-lo,'#b1bec0')
    for q in np.linspace(lo+.289,hi-.287,13):
        g.box(x,12.014,q,.768,.375,.048,'#88989c')
        g.box(x,11.826,q,.852,.075,.131,'#78878c')
        for u in (x-.307,x+.307):
            g.box(u,11.733,q,.064,.13,.078,'#747e81')
    for q in (214.127,218.619,223.106,227.591,232.082,236.576):
        g.box(184.742,11.938,q,.362,.161,.738,'#a0aeb1')
        g.box(184.816,11.938,q,.047,.197,.801,'#88999c')
    # Rectangular-section elbow with common edge vertices across the bend.
    def corner(a,r,h):
        return 184.48+r*np.cos(a),h,hi+r*np.sin(a)
    angles=np.linspace(0.,np.pi/2,7)
    for a,b in zip(angles,angles[1:]):
        for r in (.4,1.136):
            g.quad(corner(a,r,y),corner(b,r,y),corner(b,r,Y),corner(a,r,Y),'#bdc7c9')
        for h in (y,Y):
            g.quad(corner(a,.4,h),corner(a,1.136,h),
                   corner(b,1.136,h),corner(b,.4,h),'#c4ced0')
    g.box(183.485,12.014,239.28,1.99,.336,.736,'#b1bdc1')
    g.box(183.361,12.012,239.28,.047,.38,.774,'#8a979b')
    g.box(183.361,11.774,239.28,.111,.198,.613,'#858d90')
    # The inner run predates this correction. Add its missing short feet.
    for q in np.arange(218.711,238.014,2.42):
        g.box(181.684,11.774,q,.808,.212,.086,'#858e92')
    # Light caps, reveal and two pale raised returns on the existing housings.
    for z in (215.94,240.155):
        g.box(180.,12.671,z,5.084,.103,2.684,'#c7cccc')
        g.box(180.694,12.935,z,3.014,.447,2.167,'#d2d7d5')
        g.box(180.694,13.181,z,3.087,.072,2.234,'#e3e6e2')
        g.box(180.,12.149,z+1.304,4.337,.808,.034,'#72848a')
        for h in np.arange(11.847,12.543,.128):
            g.box(180.,h,z+1.342,4.389,.049,.081,'#b1babb')
        for u in (177.859,179.222,180.64,182.139):
            g.box(u,12.143,z+1.35,.059,.841,.082,'#bec7c6')


def _drains(g):
    # The first pass used thin, isolated top faces separated by cracks.
    # Seat the bands on the same slab, keeping both landing heights.
    g.begin('hz-food-east-stripes')
    low=187.144
    pitch=(198.044-low)/11
    for j in range(11):
        x=low+(j+.5)*pitch
        col=('#b6bdc1','#7a858d','#c4c7c5','#7c848e')[j%4]
        g.box(x,4.351,225.854,pitch-.005,.084,32.271,col)
        g.flat(x+pitch*.311,225.854,.013,32.256,4.404,'#8b9397')
    # Thin transverse drains cross the paving at the service apertures.
    # End before the west doorstep of D1. Do not alter its raised sill.
    g.begin('hz-food-east-drain')
    g.box(187.398,4.394,227.664,.226,.036,35.656,'#6e767b')
    for z in np.arange(209.947,245.409,.443):
        for x in (187.35,187.449):
            g.flat(x,z,.046,.206,4.423,'#444f57')
    for z in (216.116,231.448,240.169):
        g.box(198.031,4.393,z,21.039,.047,.231,'#67747b')
        for x in np.arange(187.636,208.501,.357):
            g.flat(x,z,.159,.067,4.429,'#485159')
    # Drain channel across the short southern landing meets the step rail.
    for x in (188.103,189.327,190.536):
        g.flat(x,243.756,.361,3.504,4.397,'#7b848b')


def build(s):
    if s.key!='hangzhou':
        return []
    cut=_retire(s)
    count=_wall(s.static)
    _drains(s.static)
    _rooftop(s.static)
    s.notes.append(dict(section='Hangzhou | south canteen east gallery',evidence=FILE,
                        retired=cut,apertures=count,
                        note='保留步道标高和南墙，在东墙上切出两层遮阳窗带、三道深条窗、方孔及步道层门洞。'))
    views=[
        ('东北角的条窗和方孔','corner',[187.16,7.069,215.32],[202.,6.836,213.],49,1.57,
         '食堂东墙靠北的一段是白墙，三道窄横窗上下对齐。靠近屋顶转角处还能看到一小组大小不同的方孔。'),
        ('条纹步道旁的凹口','recess',[187.01,6.49,228.64],[198.11,6.84,236.98],49,1.52,
         '褐色竖片下方有一处较宽的凹口，沿步道向北，窗带换成三道窄横窗。'),
        ('东侧窗带和上悬窗','blades',[186.93,7.57,235.9],[196.94,7.93,244.81],46,1.49,
         '透过两排红褐色竖片，可以看到深色窗框和几扇向外支开的上悬窗。下方的浅色门紧靠步道。'),
        ('食堂东侧屋面','roof',[183.61,11.88,227.8],[191.59,16.86,247.14],43,1.51,
         '沿东侧檐口向北看，成排设备前有一条浅色方管，转角处折向旁边低矮的浅色箱体。')
    ]
    return [dict(id='S-CANTEEN',title=title,code='refine-obs-fieldhz3-'+tag,target=target,eye=eye,
                 fov=fov,aspect=aspect,url=SRC['url'],sourceTitle=SRC['title'],description=note)
            for title,tag,target,eye,fov,aspect,note in views]


def catalog(byid,add,ref,pose):
    row=byid['S-CANTEEN']
    row.update(geometryUpdated=True,
               facade='南面有白色斜廊和一组方窗。东侧对着条纹步道，红褐色竖片在墙中段收住，北段白墙有三道窄横窗，转角上方散布着小方孔。',
               review='沿步道从南往北看，浅色门、凹口和窄窗分别在两排竖片下方及其北侧。东北角上沿另有一组小方孔。',
               work='按南区航拍校正东墙遮阳片和上悬窗，补北端三道条窗、转角小窗、步道层门洞、排水沟和屋面管道。',
               latestChange='重建食堂东墙的遮阳竖片、窄横窗、方孔及步道层退进的门洞。')
    row['limits']='东墙各组开口的高宽、竖片深度和小方孔数量按照片估计。保留原二层步道与屋面标高，门洞仅表达外观。屋面机组和管线按外轮廓简化。北墙细节及入口开放情况未确认。'
    row['sourceIds']=list(dict.fromkeys(['HZ3.WALK','HZ.M',*row['sourceIds']]))
