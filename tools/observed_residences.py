"""Southern east row in Hangzhou. See evidence/observed-residences.json.

Count window rows *inside* the projecting white frames. Retain the previous
survey heights, short-wall slits, gallery, doors, roof plant and name index.
"""
import numpy as np
from shapely.geometry import LineString, box as rect

from sitekit import Geometry
from second_hz import _Face, VR
from observed_dorm import _glass_belt
from observed_dormlinks import _Block, _long, _gable, BLUE, WHITE, JOINT, TILE

TANGERINE, GREEN = '#d57236', '#248283'
EXPECTED = {70:4668,71:924,72:360}
BLOCKS = (
    _Block('D3',210.85714,163.22668,269.14285,183.79068,3.30,29.50,.61,5,7,11.79333),
    _Block('D5',210.85714,104.962036,269.14285,125.52603,3.30,29.50,.39,8,6,11.79333),
    _Block('D7',210.85714, 46.697395,269.14285, 67.26139,3.30,29.50,.61,7,9,11.79333),
)


def _strip(s):
    # The two long skins and the short white cheeks end at distinct depths.
    # Keep the backing, narrow slit, door and canopy at the gallery end.
    def pick(mat,v,lo,hi,mid):
        take = np.zeros(len(v),bool)
        for b in BLOCKS:
            edge = (((lo[:,2]>b.z-.975)&(hi[:,2]<b.z-.010))|
                    ((lo[:,2]>b.Z+.010)&(hi[:,2]<b.Z+.975)))
            take |= (edge & (lo[:,0]>b.x-.024)&(hi[:,0]<b.X+.024)&
                     (lo[:,1]>b.base-.004)&(hi[:,1]<b.top+.064))
            if mat!=70:
                continue
            ends = ((((lo[:,0]>b.x-.761)&(hi[:,0]<b.x-.166))|
                     ((lo[:,0]>b.X+.166)&(hi[:,0]<b.X+.761)))&
                    (lo[:,2]>b.z-.004)&(hi[:,2]<b.Z+.004)&
                    (lo[:,1]>b.old_lip-.37)&(hi[:,1]<b.top+.034))
            ids = np.flatnonzero(ends)
            if len(ids):
                y = v[ids,:,1]
                cheek = (abs(y-b.old_lip)<.001)|(abs(y-b.top-.03)<.001)
                lip = (abs(y-b.old_lip+.367)<.001)|(abs(y-b.old_lip-.031)<.001)
                take[ids] |= cheek.all(1)|lip.all(1)
        return take
    start = len(s.strip)
    s.edit({70,71,72},pick,'hz-residences-former-skins')
    counts = {r['mat']:r['removed'] for r in s.strip[start:]}
    if counts != EXPECTED:
        raise ValueError(f'Recheck Hangzhou D3, D5, D7 cladding: {counts}')


def _faces(g,b,colour,step,rows):
    # The white frame and the stepped porcelain apron match D2/D4.
    # Reuse their construction on a temporary layer so the earlier blue
    # buildings and the global colour table cannot be changed by this pass.
    layer = Geometry(g.key)
    for wall,side in ((b.z,-1),(b.Z,1)):
        _long(layer,b,wall,side,step,rows)
    for mat,parts in layer.parts.items():
        g.parts[colour if mat==BLUE else mat].extend(parts)
        g.stats[g.section] += sum(len(p) for p in parts)
    _gable(g,b,False,step)
    if b.key=='D5':
        _gable(g,b,True,step)
    else:
        _return(g,b,colour,step)


def _return(g,b,colour,step):
    # The orange and green bands turn onto the west end above a narrow
    # glazed belt. The deep centre slit remains visible between them.
    f = _Face(g,b.x,0,-2)
    n,t = b.west,b.top-.72
    floor = t-n*step
    c,w = (b.z+b.Z)/2,b.Z-b.z
    for u in (b.z-.143,b.Z+.143):
        f.box(u,(floor+b.base)/2,.189,.622,floor-b.base,.484,TILE)
    # Retain the old centre panes. Continue the joints up to the glass belt.
    collar = floor-.363
    glass = collar-.394*step
    if glass>b.old_lip:
        for u in np.linspace(b.z+.18,b.Z-.18,round(w/1.26)):
            f.pane(u,(b.old_lip+glass)/2,.347,.027,glass-b.old_lip,JOINT)
        for y in np.arange(b.old_lip+.516,glass-.05,.754):
            f.pane(c,y,.354,w-.043,.024,JOINT)
    _glass_belt(g,b.x-.443,b.z+.014,b.Z-.014,glass,collar-glass,-1)
    f.box(c,floor+.166,.501,w+1.979,.998,1.052,WHITE)
    f.box(c,t+.385,.493,w+1.989,.786,1.065,WHITE)
    for u in (b.z+.087,b.Z-.087):
        f.box(u,(floor+t)/2,.49,2.147,t-floor+.056,1.053,WHITE)
    for a,d in ((b.z+.742,c-1.002),(c+1.002,b.Z-.742)):
        f.pane((a+d)/2,(floor+t)/2,.389,d-a,t-floor,'#a69c8f')
    for k in range(n):
        y=floor+k*step
        f.box(c,y+.223*step,.666,w-2.165,.452*step,.621,colour)
        f.pane(c,y+.456*step,.958,w-2.227,.059,'#829097')
        f.pane(c,y+.778*step,.421,1.926,.046,'#263a45')
    if b.key=='D7':
        # The end wall continues to the garden verge below the gallery.
        # A dark basal grille turns the corner behind the planted strip.
        f.box(c,1.646,-.651,w-.282,3.389,1.904,'#b3bfc3')
        for v in (.745,1.53,2.31,3.091):
            f.pane(c,v,.332,w-.344,.024,JOINT)
        for u in np.linspace(b.z+.254,b.Z-.254,16):
            f.pane(u,1.708,.324,.024,3.173,JOINT)
        nface=_Face(g,0,b.z,-1)
        u=(b.x+b.X)/2
        width=b.X-b.x-.338
        nface.box(u,1.628,-.688,width,3.379,.376,'#354652')
        nface.box(u,1.014,-.422,width-.133,.549,.264,colour)
        nface.pane(u,1.361,-.275,width-.145,.081,'#84969c')
        for q in np.linspace(b.x+.263,b.X-.263,27):
            nface.pane(q,2.302,-.472,.071,1.969,'#66808b')
        # The dark 7 is on the north cheek below the green return. This is
        # an elevation annotation, not a new entrance or route destination.
        f.text('7',b.z+3.584,11.549,.417,.833,1.076,ink='#3b5b70')


def _gallery(g,b):
    c=(b.z+b.Z)/2
    f=_Face(g,b.x,0,-2)
    # Keep the existing landing and four glass lights. Close only the
    # shallow reveal, leaving the old 4.42 m level and threshold unchanged.
    for u in (c-3.353,c+3.353):
        f.box(u,5.885,.572,.123,2.962,.554,'#536a76')
        f.box(u,5.901,.864,.117,2.947,.079,'#96a7ae')
    f.box(c,7.366,.572,6.767,.092,.549,'#50646d')
    f.box(c,4.383,.672,6.875,.065,.759,'#929da0')
    for j in range(-3,4):
        f.pane(c+.991*j,4.392,1.062,.021,.044,'#66747b')
    if b.key=='D7':
        # HZ.OBS.IMPRESSION shows a projecting green flat canopy with a
        # short downturn above the gallery. The old top plate stays in place.
        f.box(c,7.421,2.002,9.082,.111,.163,'#1a6460')
        for u in np.linspace(c-4.194,c+4.194,7):
            f.box(u,7.413,1.237,.038,.066,1.587,'#74898b')


def _garden(s,b):
    # The stair, double yellow edge and row of shrubs were already laid out
    # by observed_gardens. Fill only the strip behind the kerb at D7.
    from site_courts import asset_plants
    if 'Braced sapling' not in s.models:
        asset_plants(s)
    g=s.static
    g.begin('hz-residences-d7-frontage')
    back=rect(212.107,43.982,265.006,b.z+.153)
    g.poly(back,.472,'#819c4f',.564)
    path=LineString([(214.8,45.18),(223.36,45.71),(230.2,45.13),
                     (234.12,45.56),(238.33,45.31),(245.6,45.69),
                     (251.18,45.16),(259.1,45.83),(263.9,45.19)])
    bed=path.buffer(.641,quad_segs=4).intersection(back)
    g.poly(bed,.516,'#796451',.057)
    for j in range(38):
        p=path.interpolate((j+.5)/38,normalized=True)
        g.orb(p.x,.769,p.y,.889,.273,.466,
              ('#9a5e54','#927432','#7b9545','#709342')[j//4%4],6,3)
    for x,z,scale in ((216.326,44.41,.938),(229.883,44.581,1.191),
                      (239.298,44.507,1.10),(251.633,44.562,.84)):
        s.place('Braced sapling',x,.478,z,x*.63,scale)
    for x in (220.52,236.17,247.64,257.55):
        g.orb(x,1.269,45.292,.94,.816,.87,'#709039',8,4)
    s.protect(back,'D7 frontage planting and white kerb')


def _courts(s):
    # The two long V4 paving strips are already modelled and must stay
    # aligned with the gallery. Six trunk meshes overlap these strips.
    # Move the rigid pairs into the bays between each path and shrub row.
    g=s.static
    g.begin('hz-residences-court-verges')
    for k,z,t,b in ((964,86.,91.059,BLOCKS[2]),(982,204.,208.647,BLOCKS[0])):
        strip=rect(211.99,z-1.65,269.,z+1.65)
        for i in range(k,k+3):
            point=s.inst[3][i,[0,2]]
            pair=np.flatnonzero(np.linalg.norm(s.inst[4][:,[0,2]]-point,axis=1)<.01)
            if len(pair)!=1 or abs(point[1]-z)>1.8 or not 224.<point[0]<250.:
                raise ValueError('Recheck southern courtyard trees')
            x=float(point[0])
            s.inst[3][i,[0,2]]=[x,t]
            s.inst[4][pair[0],[0,2]]=[x,t]
            if hasattr(s,'treeXY'):
                s.treeXY[i]=[x,t]
            g.disk(x,t,1.094,.229,'#8b7450',20)
            g.arc(x,t,1.109,.242,.133,'#b6b5ae',n=20)
        s.protect(strip,'Southern residence crossing '+b.key)
        # Meet the existing courtyard paving, keeping the short original
        # piece at the wall. Do not turn this pad into a new door marker.
        begin=b.Z+2.371
        end=71.568 if b.key=='D7' else 188.952
        g.box(240.,.042,(begin+end)/2,4.998,.231,end-begin,'#c3c4bd')
        for x in (238.764,240.,241.236):
            g.flat(x,(begin+end)/2,.027,end-begin-.062,.171,'#98a09f')
    # The centre path and the separate, static tree row at z=139 were
    # above the old grass. Give the exposed edges and the stems a base.
    g.box(239.34,.019,144.,59.30,.215,3.277,'#999c94')
    for x in (224.,238.,252.):
        g.post(x,139.,-.088,.633,.128,'#74684e',8)
    for x in (224.,238.,252.):
        for z in (81.,199.):
            g.post(x,z,.172,.412,.139,'#71604a',8)


def build(site):
    if site.key!='hangzhou':
        return []
    _strip(site)
    g=site.static
    for b in BLOCKS:
        rows=max(b.west,b.east)+3
        step=(b.top-.72-b.base)/rows
        g.begin('hz-residences-'+b.key+'-walls')
        _faces(g,b,TANGERINE if b.key=='D3' else GREEN,step,rows)
        g.begin('hz-residences-'+b.key+'-landing')
        _gallery(g,b)
    _garden(site,BLOCKS[-1])
    _courts(site)
    site.notes.append(dict(section='Hangzhou | D3 D5 D7',
                           evidence='evidence/observed-residences.json',
                           framedRows={b.key:[b.west,b.east] for b in BLOCKS},
                           pairedTrees=6,confirmedPublicDoors=[]))
    return _views()


def _views():
    def near(key,code,title,eye,target,text,fov,aspect,source,url=VR):
        return dict(id=key,code='refine-obs-residences-'+code,title=title,
                    eye=eye,target=target,description=text,fov=fov,
                    aspect=aspect,url=url,sourceTitle=source)
    high='北航招生网 · 杭州校园全景望南'
    north='北航招生网 · 杭州印象园望向南生活区'
    return [
        near('D3','d3-turn','3 号楼 · 橙色横带绕过西角',
             [201.29,14.92,210.54],[209.93,17.11,183.91],
             '沿南区食堂旁的步道向北看，橙色横带从长墙绕到西端，白框下面是一道窄横窗。西边隔着条纹步道的是蓝色 2 号楼。',
             58,1.36,'北航招生网 · 生活组团南区向北'),
        near('D3','d3-north','3 号楼 · 面向 5 号楼的橙色窗带',
             [257.64,19.96,130.69],[239.73,15.68,162.70],
             '从 5 号楼一侧回望，橙色立面分成宽窄两段。左边靠河的白框窄一些，下沿比右边低两排窗。',
             53,1.41,high),
        near('D5','d5-west','5 号楼 · 连廊边的白色端墙',
             [185.80,14.94,87.39],[210.47,15.68,104.135],
             '从 6 号楼一侧向南看，青绿色窗带在白框里收住。面向步道的是两片浅色墙，中间夹着一列窄窗。',
             55,1.29,high),
        near('D5','d5-north','5 号楼 · 两段青绿色窗带',
             [234.35,20.34,70.78],[239.04,15.48,104.51],
             '隔着北侧庭院看 5 号楼，右侧靠近二层步道的白框延伸得更低。两段白框下的灰色横带在竖窗旁折转。',
             59,1.36,high),
        near('D7','d7-garden','7 号楼 · 印象园南岸',
             [196.18,15.66,-5.74],[220.14,14.52,46.33],
             '从印象园水边朝南望，青绿色 7 号楼在左，蓝色 6 号楼在右。7 号楼靠河一段的白框延伸得更低。',
             60,1.47,north),
        near('D7','d7-return','7 号楼 · 西端青绿色雨篷',
             [197.78,9.35,32.73],[210.58,12.16,51.84],
             '从北端台阶旁望向 7 号楼。青绿横带转到连廊这一面，下面有一排窄窗，灰墙上能看到楼号，下方是青绿色短檐。',
             58,1.26,north),
    ]


def catalog(byid,add,ref,pose):
    for key,change,facade,limits,refs in (
            ('D3','调整两侧白框的落差，补西端橙色横带和白框下的窄横窗。',
             '橙色横带绕过面向连廊的西角，靠河一段的白框低两排窗。',
             '南面下部被 1 号楼挡住。东端短墙、窗框间距和进深按斜视估计。',
             ('HZ.V3','HZ.DS','HZ.DM')),
            ('D5','按北面斜照调低西侧白框，衔接靠连廊的端墙与下方窄横窗。',
             '西端两片浅色墙中间有竖窗，长面窗带为青绿色，靠近步道一段的白框下沿更低。',
             '北面和西端可辨。南面下部受 3 号楼遮挡，按北面估计，东面没有直接近照。',
             ('HZ.V0','HZ.V3','HZ.OBS.IMPRESSION')),
            ('D7','按印象园全景重画北侧错层白框、西端横带和楼号，补楼前弧形种植带。',
             '青绿色横带绕向西侧二层步道，浅灰墙上有 7 字楼号，白框下留有窄横窗。',
             '北面和西端有实景。南面下部、临河短墙及种植密度按斜视估计。',
             ('HZ.OBS.IMPRESSION','HZ.DM'))):
        row=byid[key]
        row.update(geometryUpdated=True,facade=facade,review=facade,latestChange=change,
                   limits=limits+'门位沿用已有模型，开放情况未核实。')
        row['sourceIds']=list(dict.fromkeys([*row.get('sourceIds',[]),*refs]))
        row['aliases']=list(dict.fromkeys([*row.get('aliases',[]),
                                          '南区'+key[1:]+'号宿舍楼',
                                          '杭州'+key[1:]+'号学生宿舍']))
