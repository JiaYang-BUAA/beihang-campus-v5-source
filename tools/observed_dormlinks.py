"""Blue residences in Hangzhou. See evidence/observed-dormlinks.json.

The survey counts dark window rows *inside the white projecting frames*.
These are not floor counts. Keep the footprint, floor of the gallery, door
locations, pre-existing ground recesses and roof plant at their old levels.
"""
from typing import NamedTuple

import numpy as np

from second_hz import _Face, VR
from observed_dorm import _glass_belt

WHITE, EDGE, TILE = '#e5e7e4', '#c8d0ce', '#a6b3ba'
BLUE, JOINT, INK = '#407eac', '#84949c', '#233b4c'


class _Block(NamedTuple):
    key: str
    x: float
    z: float
    X: float
    Z: float
    base: float
    top: float
    slot: float
    west: int
    east: int
    old_lip: float


BLOCKS = (
    _Block('D2',120.,163.22668,197.14285,183.79068,3.30,29.50,.65,4,6,11.79333),
    _Block('D4',120.,104.96200,197.14285,125.52600,3.30,29.50,.34,7,5,11.79333),
    _Block('D8',110.,-260.,187.,-240.,.12,32.10,.38,8,6,9.498),
)


def _strip(s):
    # These narrow bands contain only the V4 long cladding. The wall prism
    # runs from z to Z and the roof and colonnade both lie behind those faces.
    def trim(mat,v,lo,hi,mid):
        take = np.zeros(len(v),bool)
        for b in BLOCKS:
            side = (((lo[:,2]>b.z-.975)&(hi[:,2]<b.z-.010))|
                    ((lo[:,2]>b.Z+.010)&(hi[:,2]<b.Z+.975)))
            take |= (side & (lo[:,0]>b.x-.024)&(hi[:,0]<b.X+.024)&
                     (lo[:,1]>b.base-.004)&(hi[:,1]<b.top+.064))
            if mat!=70:
                continue
            # Remove the four old white cheeks and two sills, including the
            # hidden backs of the boxes. Keep the vertical glass slots.
            ends = ((((lo[:,0]>b.x-.761)&(hi[:,0]<b.x-.166))|
                     ((lo[:,0]>b.X+.166)&(hi[:,0]<b.X+.761)))&
                    (lo[:,2]>b.z-.004)&(hi[:,2]<b.Z+.004)&
                    (lo[:,1]>b.old_lip-.37)&(hi[:,1]<b.top+.034))
            ids = np.flatnonzero(ends)
            if len(ids):
                y = v[ids,:,1]
                match = lambda e: abs(y-e)<.001
                take[ids] |= (((match(b.old_lip)|match(b.top+.03)).all(1))|
                              ((match(b.old_lip-.367)|match(b.old_lip+.031)).all(1)))
        if mat==70:
            # The previous 3.39 m free-floating digit. The underlying grey
            # panels and the four glazed panels of the door are untouched.
            take |= ((lo[:,0]>109.226)&(hi[:,0]<109.236)&
                     (lo[:,2]>-245.30)&(hi[:,2]<-243.10)&
                     (lo[:,1]>5.02)&(hi[:,1]<8.42))
        return take
    index = len(s.strip)
    s.edit({70,71,72},trim,'hz-dormlinks-former-fascias')
    removed = {r['mat']:r['removed'] for r in s.strip[index:]}
    if removed!={70:5744,71:1168,72:360}:
        raise ValueError(f'Hangzhou blue residence cladding no longer matches V4: {removed}')


def _long(g,b,z,side,step,rows):
    f = _Face(g,0,z,side)
    x,X,t = b.x,b.X,b.top-.72
    width = X-x
    core = x+width*b.slot
    a,d = core-2.865,core+2.865
    low = min(rows-b.west,rows-b.east)
    bottom = b.base+low*step
    # The glass is recessed between projecting blue bands. Each vertical
    # mullion is one strip. The solid spandrels hide the intermediate runs.
    f.pane((x+X)/2,(t+b.base)/2,.077,width-.183,t-b.base,'#385163')
    mullions = np.linspace(x+.223,X-.223,round(width/1.48)+1)
    for u in mullions:
        f.pane(u,(t+b.base)/2,.129,.058,t-b.base,INK)
    for i in range(rows):
        y = b.base+i*step
        for j in range(len(mullions)-1):
            if (j*7+i*3+j//4)%13 not in (0,3,8):
                continue
            u,v = mullions[j:j+2]
            f.pane((u+v)/2,y+.725*step,.101,v-u-.078,.52*step,'#536f81')
        f.pane((x+X)/2,y+.478*step,.154,width-.164,.056,'#758b94')
        # The thin louvre at the very bottom is clearly visible on D8.
        if i==0 and b.key=='D8':
            f.pane((x+X)/2,y+.142*step,.179,width-.161,.29*step,'#28363c')
            for dy in (.157,.332,.507,.682):
                f.pane((x+X)/2,y+dy,.209,width-.175,.035,'#51626c')
            f.box((x+X)/2,y+.366*step,.193,width-.125,.175*step,.263,BLUE)
        else:
            f.box((x+X)/2,y+.225*step,.183,width-.165,.451*step,.267,BLUE)
    f.box((x+X)/2,b.base+.079,.251,width-.015,.164,.211,'#849399')

    # The short upper frame is two rows shallower. The stone apron turns
    # DOWN at the core to meet the next run instead of bridging a blue row.
    for p,q,n,jamb in ((x,a,b.west,x+.582),(d,X,b.east,X-.582)):
        y = t-step*n
        u,w = (p+q)/2,q-p
        f.box(u,y+.166,.571,w+.014,.994,.918,WHITE)
        f.box(u,y-.328,.601,w-.024,.062,.795,'#a7b4b7')
        f.box(jamb,(y+t)/2,.543,1.17,t-y,.911,WHITE)
        f.box(u,y-.775*step,.334,w+.016,.457*step,.179,TILE)
        f.pane(u,y-.763*step,.449,w-.024,.024,JOINT)
        for v in np.arange(p+.637,q-.149,1.43):
            f.pane(v,y-.775*step,.441,.024,.451*step,JOINT)
        # A slim pale lower pier returns around each corner.
        h = y-.544*step-b.base
        f.box(jamb,b.base+h/2,.279,.967,h,.378,TILE)
        for v in np.arange(b.base+.787,b.base+h-.08,.796):
            f.pane(jamb,v,.484,.957,.023,JOINT)

    f.box((x+X)/2,t+.392,.542,width+.024,.784,1.031,WHITE)
    f.box(core,(bottom+t-.31)/2,.446,d-a,t-bottom+.31,.224,WHITE)
    for i in range(low,rows):
        y = b.base+(i+.728)*step
        f.pane(core,y,.583,d-a-1.056,.536*step,'#344f60')
        for u in (core-1.16,core,core+1.16):
            f.pane(u,y,.614,.069,.537*step,'#78919a')
        f.pane(core,y-.243*step,.633,d-a-1.047,.063,'#849a9f')
    for u in (a,d):
        f.box(u,(bottom+t-.316)/2,.578,.466,t-bottom+.316,.441,WHITE)
    turn = a if b.west<b.east else d
    end = bottom+abs(b.east-b.west)*step-.54*step
    start = bottom-step
    f.box(turn,(start+end)/2,.402,.674,end-start,.182,TILE)
    f.box(core,bottom-.779*step,.337,d-a,.45*step,.176,TILE)
    for y in np.arange(start+.44,end-.02,.675):
        f.pane(turn,y,.509,.657,.023,JOINT)


def _gable(g,b,west,step):
    x,side,n = (b.x,-1,b.west) if west else (b.X,1,b.east)
    f = _Face(g,x,0,side*2)
    z,Z,t = b.z,b.Z,b.top-.72
    c,w = (z+Z)/2,Z-z
    y = t-step*n
    collar = y-.361
    # The lower block has not moved. Continue the existing pale porcelain
    # joints wherever the new return exposes more of the grey wall.
    if y>b.old_lip+.6:
        for u in np.linspace(z+.18,Z-.18,round(w/1.26)):
            f.pane(u,(b.old_lip+y)/2,.345,.025,y-b.old_lip,JOINT)
        for v in np.arange(b.old_lip+.572,y-.05,.937):
            f.pane(c,v,.351,w-.043,.023,JOINT)
    if west and b.key in ('D2','D4'):
        # This end is closed down to the lawn in the south aerial. Preserve
        # the colonnade recess on the two long faces and its existing posts.
        f.box(c,1.707,-.642,w-.293,3.219,1.891,'#b6c2c6')
        for q in np.linspace(z+.271,Z-.271,16):
            f.pane(q,1.722,.325,.025,3.147,JOINT)
        for v in (.839,1.641,2.44):
            f.pane(c,v,.333,w-.349,.023,JOINT)
        f.pane(c,1.888,.364,1.91,2.85,'#354f5e')
        f.pane(c,1.888,.387,.068,2.82,'#637983')
    # Close the two reveals left by the originally separate long-wall skins.
    head = y-.544*step
    for u in (z-.097,Z+.097):
        f.box(u,(head+b.base)/2,.116,.697,head-b.base+.005,.533,TILE)
    # The glass return is visible under the white sill on the campus road.
    # On D8 the canopy and west return overlap in elevation, not in depth.
    if west:
        h = .385*step
        if b.key=='D8':
            for p,q in ((z+.015,c-4.615),(c+4.615,Z-.015)):
                _glass_belt(g,x-.447,p,q,collar-h,h,side)
        else:
            _glass_belt(g,x-.455,z+.017,Z-.017,collar-h,h,side)
    if west and b.key=='D2':
        # Four horizontal bands return around the west end, in front of a
        # recessed warm grey backing. Retain the narrow V4 centre glazing.
        f.box(c,y+.161,.503,w+1.986,1.004,1.037,WHITE)
        f.box(c,t+.388,.497,w+1.975,.776,1.059,WHITE)
        for edge in (z+.089,Z-.089):
            f.box(edge,(t+y)/2,.479,2.144,t-y+.031,1.041,WHITE)
        for p,q in ((z+.54,c-.995),(c+.995,Z-.54)):
            f.pane((p+q)/2,(t+y)/2,.393,q-p,t-y,'#a49c90')
        for i in range(n):
            v = y+i*step
            f.box(c,v+.222*step,.658,w-2.177,.451*step,.592,BLUE)
            f.box(c,v+.463*step,.677,w-2.249,.064,.541,'#85959e')
        return
    # The two separate white cheeks of D4/D8 leave a very different
    # silhouette. The thinner D4 slit is also seen beside C4 in HENN's photo.
    half = .654 if west and b.key=='D4' else .976
    for p,q in ((z-.979,c-half),(c+half,Z+.979)):
        f.box((p+q)/2,(b.top+.044+y)/2,.435,q-p,b.top+.044-y,.938,WHITE)
    f.box(c,y-.009,.478,w+1.986,.709,1.023,WHITE)
    if west and b.key=='D8':
        # HZ.C9 and HZ.NC show a small blue patch at the SW corner. The
        # building identity comes from HZ.M. No doorway is inferred here.
        f.box(Z-1.685,4.097,.411,1.76,1.926,.167,'#235b90')
        f.text('8',Z-1.685,4.182,.526,.616,.973,ink='#e4eceb')


def _landing(g,b):
    # The old door glass already sits .817 m from the gable. Supply the
    # missing side reveals and meet its existing transom and four panes.
    north = b.key=='D8'
    x,side = (b.x,-1) if north else (b.X,1)
    f = _Face(g,x,0,side*2)
    c = (b.z+b.Z)/2
    for s in (-1,1):
        u = c+s*3.354
        f.box(u,5.892,.575,.124,3.004,.562,'#526978')
        f.box(u,5.908,.867,.126,2.995,.073,'#9dafb6')
    f.box(c,7.367,.58,6.774,.104,.567,'#5b727d')
    if north:
        # Old landing centred at -252 ended 1.255 m short of the south
        # door jamb at -246.73. Fill to the end of the walk at -246.00.
        f.box(-246.987,4.158,1.162,2.038,.422,1.956,'#bcbebb')
        f.box(-246.077,4.187,1.143,.113,.413,1.987,'#939fa1')
    outer = 2.162 if north else 1.055
    f.box(c,4.386,(outer+.299)/2,6.882,.056,outer-.299,'#929da0')
    for j in range(-3,4):
        f.pane(c+.991*j,4.398,outer+.008,.019,.037,'#62737a')
        g.flat(x+side*(outer+.873)/2,c+.991*j,outer-.873,.026,4.422,'#657579')


def _verge(s):
    # Two crown meshes have vertices inside D8's original south corners.
    # Move each stem and its matching crown to the strip north of the kerb.
    for i,node,k,oldx,x in ((200,6,65,108.453,112.18),(201,5,66,188.798,186.36)):
        point = s.inst[3][i,[0,2]]
        if (np.linalg.norm(point-[oldx,-239.485])>.012 or
                np.linalg.norm(point-s.inst[node][k,[0,2]])>.012):
            raise ValueError('Hangzhou D8 stem and crown pairing changed')
        pos = (x,-236.38)
        s.inst[3][i,[0,2]] = pos
        s.inst[node][k,[0,2]] = pos
        if hasattr(s,'treeXY'):
            s.treeXY[i] = pos


def build(s):
    if s.key!='hangzhou':
        return []
    _strip(s)
    _verge(s)
    for b in BLOCKS:
        # Fit the two traced frame heights to the retained mass. Three
        # lower modules include the recessed belt and are not floor labels.
        rows = max(b.west,b.east)+3
        step = (b.top-.72-b.base)/rows
        g = s.static
        g.begin('hz-dormlinks-'+b.key+'-windows')
        _long(g,b,b.z,-1,step,rows)
        _long(g,b,b.Z,1,step,rows)
        g.begin('hz-dormlinks-'+b.key+'-ends')
        _gable(g,b,True,step)
        _gable(g,b,False,step)
        _landing(g,b)
    s.notes.append(dict(section='Hangzhou | D2 D4 D8',evidence='evidence/observed-dormlinks.json',
        framedRows={b.key:[b.west,b.east] for b in BLOCKS},confirmedPublicDoors=[]))
    return _views()


def _views():
    def near(key,code,title,eye,target,text,fov,aspect,source):
        return dict(id=key,code='refine-obs-dormlinks-'+code,title=title,
                    eye=eye,target=target,description=text,fov=fov,aspect=aspect,
                    url=VR,sourceTitle='北航招生网 · 杭州校园全景 · '+source)
    return [
        near('D2','d2-south','2 号楼 · 从南区食堂望向宿舍',
             [200.57,18.54,221.36],[168.57,17.65,184.21],
             '从食堂和 1 号楼之间向北看。白色竖窗靠近连廊，左侧宽窗带的白框收得高，右侧窄窗带延伸得更低。',
             50,1.46,'生活组团南区'),
        near('D2','d2-west','2 号楼 · 蓝色横带绕过西角',
             [98.71,15.98,147.96],[119.34,18.8,171.18],
             '朝向校园东路的短墙上，四道蓝色横带伸进白色边框。下方的灰色墙面中间留有窄竖窗。',
             54,1.23,'校园全景望南'),
        near('D4','d4-west','4 号楼 · 面向校园东路的白墙',
             [94.45,8.84,93.79],[119.28,15.37,115.24],
             '沿校园东路，4 号楼西面是两片浅色墙，中间夹着一列窄窗。转过北角，才看见成排的蓝色横带。',
             57,1.26,'校园全景望南'),
        near('D4','d4-north','4 号楼 · 北侧错层白框',
             [122.65,15.96,70.82],[149.34,15.32,104.46],
             '从 6 号楼一侧回看，右手靠校园东路的白框比左侧低两排。灰色横带在竖窗旁折下，接到下方的横窗。',
             53,1.47,'校园全景望南'),
        near('D8','d8-corner','8 号楼 · 北区食堂东侧',
             [94.09,9.66,-223.08],[109.71,13.7,-241.41],
             '从校园北路望向北区宿舍。左边是食堂和连廊，8 号楼西侧竖窗两边是白墙，蓝色楼号牌靠近南角。',
             65,1.34,'北区食堂航拍'),
        near('D8','d8-south','8 号楼 · 沿校园北路看蓝色窗带',
             [173.78,14.61,-202.12],[141.84,16.38,-239.61],
             '朝北看，8 号楼左侧白框中的蓝色横带往下多延伸两排。右边隔着绿地是教师公寓。',
             53,1.43,'北区食堂航拍及校园全景望东北'),
    ]


def catalog(byid,add,ref,pose):
    for key,change,facade,note,refs in (
            ('D2','调整两侧白框的落差，补西端四道横带和下方灰墙。',
             '蓝色横带转向校园东路。两侧长立面的白色竖窗偏东，靠连廊的白框位置更低。',
             '南面低区被南区食堂遮挡。西端横板的进深和后方窗洞宽度按斜照估计。',
             ('HZ.V0','HZ.C4b')),
            ('D4','按北向斜照调整白框和灰色折边，收窄西侧白墙间的玻璃竖缝。',
             '白色竖窗偏西，靠校园东路的一段白框位置更低。短墙以白色为主。',
             '北面和西端可见。南面沿用北面的横带节奏，首层受绿化遮挡。',
             ('HZ.C4b',)),
            ('D8','调整南面两组蓝色窗带、灰色折边和西南角楼号牌，接齐西侧平台板。',
             '西端白墙中间留有窄竖窗。沿校园北路的一面，西侧白框低于东侧。',
             '北面下部被 10 号楼遮挡，按南面推定。楼号牌尺寸和高度按远景估计。',
             ())):
        item = byid[key]
        item.update(latestChange=change,facade=facade,geometryUpdated=True,
                    limits=note+'连廊侧门位沿用原模型，未逐门核实。')
        item['sourceIds'] = list(dict.fromkeys([*item.get('sourceIds',[]),*refs]))
        part = '北区' if key=='D8' else '南区'
        item['aliases'] = list(dict.fromkeys([*item.get('aliases',[]),
                                              part+key[1:]+'号宿舍楼',
                                              '杭州'+key[1:]+'号学生宿舍']))
