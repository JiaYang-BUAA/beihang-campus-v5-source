"""Shahe main complex. Correct visible approaches without assigning unverified
door names. Model +x east, +z south. See evidence/observed-guoshi.json.
"""
import json
from pathlib import Path
from math import pi, cos, sin

DATA = json.loads((Path(__file__).resolve().parents[1]/'evidence/observed-guoshi.json').read_text('utf-8-sig'))
SRC = DATA['sources']
HUTS = ((-81.63,-194.83,9.53,5.96),(-39.21,-194.51,8.65,6.10))
MID = -179.31
F, D = -191.28, -167.34


def catalog(byid,add,ref,pose):
    doc = SRC['guide']
    code = 'GUOSHI.DOORS'
    ref(code,doc['title'],doc['url'],doc['note'],doc['date'])
    a,b = byid['JK201-E'],byid['JK201-W']
    for v in (a,b):
        v['sourceIds'] = list(dict.fromkeys([code,*v['sourceIds']]))
    a['position'] = '天空之镜北面是 A、B 座共用的南门，面向北园的是北门。A 在东，B 在西，AS 是东端的低楼。'
    a['facade'] = '两座塔楼各有 33 道竖窗。南门厅藏在两道斜向回墙后面。北面蓝色玻璃下有一片浅色石墙，中央留出门洞。'
    a['limits'] = '北面照片部分被低房遮挡。门框、雨篷、台阶和地库上方的小路按照片与总图估计。AS 的单独入口还缺少正面照片。'
    b['position'] = '沿天空之镜西边走，C 座东面南、北各有一处短路接过街线。转到南面，从东往西依次是 D、E、F 座，DS 和 FS 在 D、F 北面。'
    b['limits'] = '校方曾列出 CD、C、EF 和 DF 四处出入口。照片可以辨认部分门前铺地，暂时无法把门牌逐一对应到门扇。通行以现场为准。'
    for v,names in [(a,['国实楼南门','国实楼北门','主楼一期南门','主楼一期北门']),
                    (b,['国实楼C座东侧','国实楼E座架空层','DS与FS之间'])]:
        v['aliases'] = list(dict.fromkeys([*(v.get('aliases') or []),*names]))


def _retire(s):
    """Only specific V4 primitives. Leave the low roofs, occupied wings,
    courtyard walls, window grids and other paving sections untouched."""
    def choose(m,t,lo,hi,mid):
        def within(x,z,X,Z):
            return (lo[:,0]>x)&(lo[:,2]>z)&(hi[:,0]<X)&(hi[:,2]<Z)
        def heights(y,Y):
            return ((abs(t[:,:,1]-y)<.00002)|(abs(t[:,:,1]-Y)<.00002)).all(1)
        if m==58:
            # The small curved garden path has its own two elevations.
            path = within(-39,-232.16,-14.6,-186.12)&heights(.225,.323)
            front = within(-15.235,-192.49,3.975,-186.545)&heights(.065,.346)
            return path|front
        if m==59:
            return within(-182.94,-95.76,-175.68,8.96)&heights(.1365,.2155)
        if m==60:
            return within(-278.01,3.22,-88.99,7.04)&heights(.1215,.2185)
        # Small transverse joints at the edge of the east-west walk have a
        # different height and must survive the removal of the crossing curb.
        drop = within(-278.01,7.09,-88.99,7.23)&heights(.1565,.2795)
        drop |= within(-185.23,-95.81,-173.39,9.01)&heights(.157,.291)
        drop |= within(F,5.47,D,5.75)&(lo[:,1]>.19)&(hi[:,1]<3.97)
        for x,z,w,d in HUTS:
            px,pz=x-w/2,z-d/2
            shell = within(px-.086,pz-.086,x+w/2+.086,z+d/2+.086)
            drop |= shell&((hi[:,0]<px-.002)|(hi[:,2]<pz-.002))&(hi[:,1]<3.53)
        return drop
    s.edit({53,58,59,60},choose,'sh-guoshi-exterior-approaches')


def _north_lobby(g):
    from site_southwest import Face
    g.begin('Guoshi AB | north portal and operable lights')
    # The stone panel occupies 16 of 37 pixels and 19 of 42 in the two
    # obliques. Existing door pairs are at +/-1.73 and +/-9.41 relative to C.
    c = -5.
    f = Face(g,0,-171.806,'n')
    inset = 4.356
    for sign in (-1,1):
        x = c+sign*(6.92+inset)*.5
        f.box(x,3.3815,.112,6.92-inset,4.249,.323,'#d1c0a4')
        f.box(c+sign*(inset-.035),3.372,.073,.07,4.23,.268,'#907f69')
        f.box(x,1.391,.123,6.92-inset,.268,.339,'#a99e8c')
    f.box(c,10.116,.112,13.84,9.22,.323,'#d2c0a4')
    f.box(c,5.478,.145,8.725,.096,.307,'#ac9e8b')
    f.box(c,14.69,.103,13.922,.113,.41,'#d9c9ad')
    # Linear joints run over the portal instead of across its opening.
    for i in range(-9,10):
        x = c+i*.692
        low = 1.54 if abs(i)>6 else 5.56
        f.box(x,(low+14.624)/2,.281,.016,14.624-low,.015,'#b39e84')
    for i in range(1,14):
        y = 1.55+i*.936
        if y>5.51:
            f.box(c,y,.286,13.814,.024,.017,'#ad967c')
        else:
            for sign in (-1,1):
                f.box(c+sign*(6.92+inset)*.5,y,.286,6.903-inset,.024,.017,'#b19d87')
    # Hinge relative to the existing 25 by 22 curtain. The photo pair
    # resolves three dark sashes, with +/- one bay uncertainty at this size.
    ux,dy = 31.09/25,(38.855-14.791)/22
    top = 38.855-4*dy-.034
    for index in (3,9,24):
        x = 10.545-(index-.5)*ux
        a,b = x-ux*.453,x+ux*.453
        y = top-dy+.113
        z,Z = -170.988,-171.315
        g.quad((a,top,z),(b,top,z),(b,y,Z),(a,y,Z),'pane:#2d485d')
        for xx in (a,b):
            g.beam((xx,top,z),(xx,y,Z),.056,.063,'#2d3941')
            g.beam((xx,y+.014,Z),(xx,y-.036,-170.928),.041,.036,'#435262')
        g.box(x,y,Z,ux*.972,.071,.063,'#263440')
        g.box(x,top,z+.011,ux*.967,.052,.121,'#687c89')

    # Last step ends at z=-175.2295, the drive at -175.66. No lawn slot.
    g.box(c,.147,-175.442,26.72,.342,.436,'#bdb6a6')
    g.flat(c,-175.616,26.637,.062,.331,'#d6cfbe')
    for i in range(-10,11):
        g.flat(c+1.21*i,-175.432,.014,.354,.326,'#9e998e')


def _sunken(g):
    g.begin('Guoshi north | sunken stair to court')
    # The old patio overlaps a long sidewalk coplanarly and falls just short
    # of the stair. Stop at the existing curb and reuse all 22 original steps.
    g.box(-5.635,.194,-189.729,19.17,.304,5.622,'#b9b5a7')
    for i in range(15):
        g.flat(-14.608+i*1.28,-189.722,.021,5.49,.353,'#a39e90')
    for i in range(1,6):
        g.flat(-5.636,-192.543+.938*i,19.12,.022,.356,'#aaa393')
    # Short sloping bearers behind the open tread edges, tied into the floor.
    for x in (-13.733,-8.868):
        g.beam((x,-.024,-192.509),(x,-3.259,-200.55),.197,.297,'#8f897d')
    g.box(-11.3,-.032,-192.535,5.112,.305,.189,'#a39d8f')
    # Close the existing three-centimetre seam along the approach curb.
    g.box(-5.636,.129,-183.255,19.16,.062,.039,'#938f83')


def _low_face(f,a,b,u,w,y,Y):
    # Retain the old body as the back of a shallow recess. Four separate
    # limestone panels, no projecting dark rectangle over an intact wall.
    l,r = u-w*.5,u+w*.5
    color = '#d3c5ac'
    def slab(x,X,h,H):
        if H>h:
            f.box((x+X)/2,(h+H)/2,.043,X-x,H-h,.116,color)
    slab(a,l,.242,3.535)
    slab(r,b,.242,3.535)
    slab(l,r,Y,3.535)
    slab(l,r,.242,y)
    for j in range(1,round((b-a)/.841)):
        pos = a+(b-a)*j/round((b-a)/.841)
        if l<pos<r:
            f.box(pos,(Y+3.53)/2,.108,.018,3.53-Y,.013,'#b7a98d')
            if y>1.:
                f.box(pos,(y+.31)/2,.108,.018,y-.31,.013,'#b7a98d')
        else:
            f.box(pos,1.92,.108,.018,3.22,.013,'#b7a98d')
    for row in (.885,1.551,2.22,2.88):
        for x,X in ([(a,l),(r,b)] if y<row<Y else [(a,b)]):
            f.box((x+X)/2,row,.116,X-x,.021,.017,'#afa189')
    f.box(u,(y+Y)/2,.018,w,Y-y,.028,'#293339')
    for sign in (-1,1):
        f.box(u+sign*(w/2-.029),(y+Y)/2,.05,.059,Y-y,.067,'#414c4c')
    if y>1.:
        for j in range(9):
            f.box(u,y+.068+j*(Y-y-.129)/8,.042,w-.115,.044,.029,'#505b58')
        f.box(u,(y+Y)/2,.067,.046,Y-y,.034,'#363f40')
    else:
        f.box(u,(y+Y)/2,.047,.047,Y-y,.033,'#465055')
        f.box(u,y+.029,.063,w-.033,.058,.086,'#716c60')


def _north_garden(s):
    from shapely.geometry import LineString
    from site_southwest import Face
    g = s.static
    g.begin('Guoshi north | western lawn and auxiliary blocks')
    for j,(x,z,w,d) in enumerate(HUTS):
        a,b=x-w/2,x+w/2
        c,e=z-d/2,z+d/2
        _low_face(Face(g,0,c,'n'),a,b,x+.73,1.07,.274,1.793)
        if j==0:
            _low_face(Face(g,a,0,'w'),c,e,c+1.197,1.26,.274,1.791)
        else:
            _low_face(Face(g,a,0,'w'),c,e,z+.37,3.026,1.459,2.743)
        for i in range(1,15):
            u=a+i*w/15
            if abs(u-x-.73)>1.31:
                s.place('Privet',u,.273,c-.56-.043*sin(i),i*2.35,.679+.084*cos(i))
    # Rejoin the promenade at the original point, but skirt the low stone
    # building on the east instead of running inside it for six metres.
    path = [(-19.13,-231.5),(-15.41,-227.1),(-15.53,-222.29),
            (-18.44,-215.54),(-25.11,-205.),(-31.89,-201.68),
            (-33.38,-198.33),(-33.534,-193.27),(-33.78,-186.9)]
    for _ in range(3):
        path = [path[0],*[(x+(X-x)*q,z+(Z-z)*q) for (x,z),(X,Z)
            in zip(path,path[1:]) for q in (.25,.75)],path[-1]]
    line = LineString(path)
    paved = line.buffer(.87,cap_style=2,quad_segs=3).simplify(.013)
    g.poly(paved,.323,'#949083',.098)
    s.protect(paved,'sh-guoshi-north-path',.21)


def _turns(g):
    from shapely.geometry import Polygon
    # The former north edge of the lane was seven metres short of the
    # cross street. The mouth is rounded on both sides in the roof view.
    z = -102.835
    r = 3.241
    edges = []
    for k in (-1,1):
        arc = [(MID+k*(3.62+r-r*cos(i*pi/16)),z+r-r*sin(i*pi/16)) for i in range(9)]
        edges.append(arc)
        for (x,a),(X,b) in zip(arc,arc[1:]):
            g.beam((x,.242,a),(X,.242,b),.142,.126,'#beb9ad')
        apron = Polygon([*arc,(MID+k*11.964,z),(MID+k*11.964,z+r)])
        g.poly(apron,.193,'#aba79d',.156)
    surface = Polygon([(MID-3.62,7.092),*edges[0],*edges[1][::-1],(MID+3.62,7.092)])
    g.poly(surface,.2155,'#6a6b68',.162)
    for k in (-1,1):
        x = MID+k*3.67
        g.box(x,.235,(z+r+3.135)/2,.166,.145,3.135-z-r,'#b3aea3')
        # Short walk between the grass strip and the road on either side.
        g.box(MID+k*4.737,.098,(-87.8+z+r)/2,2.218,.172,-87.8-z-r,'#a4a094')
        g.box(MID+k*5.82,.226,-61.735,.149,.136,74.41,'#b1a99b')
        g.box(MID+k*8.899,.138,-57.69,6.045,.134,66.62,'#758c4a')
        # The two northern lamps stood on bare ground beyond the pavement.
        g.box(MID+k*8.92,.097,-94.713,6.083,.211,7.521,'#788d4c')
        g.box(MID+k*8.92,.133,-99.016,6.083,.118,1.166,'#aba79d')
        # Return to the wall beyond the final sliver of the old paving.
        g.box(MID+k*11.929,.087,-43.65,.185,.135,93.57,'#88847d')
        for i in range(25):
            g.flat(MID+k*4.743,-97.98+4.04*i,1.956,.022,
                   .193 if i<3 else .17,'#817e76')
    # Reuse the extant transom, lamps and soffit ribs in the covered passage.
    # Only a thin edge is visible from the lawn at the transition to the walk.
    for x,X in ((-278.,F),(D,-89.)):
        g.box((x+X)/2,.131,5.044,X-x,.175,4.096,'#737c3b')
        g.box((x+X)/2,.218,7.16,X-x,.123,.131,'#bdb9b0')
    g.box(-183.51,.114,10.352,188.88,.124,.261,'#798842')
    for k in (-1,1):
        x = MID+k*7.777
        # Paved shoulders widen to the full span between both inner corners.
        g.box(x,.111,6.341,8.304,.189,1.502,'#97968e')
        for ix in range(1,7):
            u = MID+k*(3.78+ix*1.114)
            g.flat(u,6.344,.022,1.437,.214,'#797971')
        u = D+2.215 if k>0 else F-2.184
        g.post(u,5.61,.207,3.874,.049,'#41453f',7)
        g.box(u,3.89,5.61,.209,.136,.248,'#b4b4a7')


def _phase_two(s):
    from shapely.geometry import box
    g = s.static
    g.begin('Guoshi E | south apron and DS FS junction')
    _turns(g)
    # Let the common relocation pass move paired trunks and crowns together.
    s.protect(box(MID-5.928,-102.86,MID+5.928,7.07),'sh-guoshi-bridge-lane')
    s.protect(box(F,2.992,D,10.25),'sh-guoshi-bridge-apron')


def _corner_letter(s):
    # The last casement blind reaches z=1.735. The old C started at
    # z=1.515, so part of the glyph was hidden. Reuse the very same
    # surveyed outline at the centre of the remaining 1.265 m stone pier.
    import numpy as np
    from sitekit import array,digest
    from observed_mesh import reuse
    prim=next(p for p in s.d['meshes'][0]['primitives'] if p['material']==53)
    data=array(s.d,s.b,prim['attributes']['POSITION'])
    f=array(s.d,s.b,prim['indices']).reshape(-1,3)
    col=array(s.d,s.b,prim['attributes']['COLOR_0'])
    pick=((np.abs(data[:,0]+88.898)<.005)&(np.abs(data[:,1]-12)<1)&(np.abs(data[:,2]-1.91)<.70))[f].all(1)
    v=data[f[pick]]
    assert digest(v.tobytes())=='9bd1863004d46bd3894b461bc753ea5aa43563a8cf1e55dbf1c93edf30c78e7e'
    tag='JK201-W | C on the stone return'
    s.edit({53},lambda i,t,l,h,c:(np.abs(t[:,:,0]+88.898)<.005).all(1)&
           (np.abs(t[:,:,1]-12)<1).all(1)&(np.abs(t[:,:,2]-1.91)<.70).all(1),tag)
    assert s.strip[-1]['tag']==tag and s.strip[-1]['removed']==len(v)==32
    v=v+[0.,0.,.4575]
    assert v[:,:,2].min()>1.735+.19 and v[:,:,2].max()<3-.19
    s.static.begin(tag)
    reuse(s.static,v,col[f[pick,0],:3])

def build(s):
    if s.key!='shahe':
        return []
    _retire(s)
    _north_lobby(s.static)
    _sunken(s.static)
    _north_garden(s)
    _phase_two(s)
    _corner_letter(s)
    s.notes.append(dict(section='Shahe main complex | external approaches',
                        evidence='evidence/observed-guoshi.json',
                        northPanelWidth=13.84,gardenHousings=2,northRoadGap=7.085,
                        note='一期北门与北园支路、二期桥下铺地和两座低楼间的转弯处。暂不赋予未核实的出入口编号。'))
    keys = {i['code']:i for i in DATA['navigation']}
    def view(id,title,slug,source,note,aspect,target=None,eye=None,fov=None):
        code = 'refine-obs-guoshi-'+slug
        if code in keys:
            nav = keys[code]
            assert nav['id']==id
            target,eye,fov = nav['target'],nav['eye'],nav['fov']
        return dict(id=id,title=title,code=code,target=target,eye=eye,fov=fov,
                    aspect=aspect,url=SRC[source]['url'],sourceTitle=SRC[source]['title'],
                    description=note)
    return [
        view('JK201-E','从北园走向 A、B 座','north-door','northB',
             '从下沉庭院旁向南看，左侧是 A 座，右侧是 B 座。蓝色玻璃下的浅色石墙框住门厅，门前短阶接到过街线。门洞宽度按斜照估计。',1.29),
        view('JK201-E','阳光草坪旁的石墙与小路','garden','northA',
             '北园慢行道和主楼之间分布着几座浅色低房。朝草坪的一面只有窄开口，转到侧墙才能看见较宽的百叶。旁边的小路绕过墙角通到林荫道。',1.35,
             [-39.22,1.97,-195.66],[-51.74,4.375,-204.93],46),
        view('JK201-W','从东南角辨认 C、D 座','c-south','roof',
             '从天空之镜西南方向看转角，C 座朝东，D 座朝南。过街线接到靠南的宽开口。全景看不清门口的字牌，模型未给这扇门指定出入口编号。',1.28),
        view('JK201-W','E 座玻璃连楼下的铺地','e-passage','bridge',
             '站在南侧草坪望向玻璃连楼，左边是 F 座，右边是 D 座。沿墙草带在两侧转角收住，架空层下的铺地接到横向步道。',1.33,
             [MID,6.38,.29],[-171.17,4.78,27.97],49),
        view('JK201-W','从北侧看 FS 和 DS','low-wings','roof',
             '由北向南看，左侧低楼是 DS，右侧低楼是 FS。中间的路从横路拐入两座楼之间，远端是 E 座架空层。这里展示楼间关系，入口和通行条件请以现场为准。',1.39,
             [MID,7.21,-84.45],[-168.92,13.53,-115.67],53)
    ]
