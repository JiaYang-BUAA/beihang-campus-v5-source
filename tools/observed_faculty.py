"""Hangzhou A1/A2, from the north court panorama and two oblique views.

The 15 repeated units follow the existing slab datums, not a surveyed
floor count. See evidence/observed-faculty.json for visible vs inferred work.
"""
import numpy as np
from shapely.geometry import LineString, box as rect
from second_hz import _Face, VR
from final_hz import NORTH_AIR, REPORT

NORTH = (-252.33731, -320.02710)
DEPTH = 17.13666
STEP = (47.0-2.85)/15
WHITE, PANEL, DARK = '#e0e4e1', '#667581', '#273e4d'
STONE, JOINT = '#c1c2bb', '#949e9d'


def _cut(s):
    def select(mat, v, lo, hi, mid):
        if mat == 21:
            # Only the 242 m wide east-west slab at -281. Reuse its western
            # end below. No material on the D8 or D10 buildings is selected.
            return ((lo[:,0]>14.99)&(hi[:,0]<257.01)&(lo[:,2]>-282.66)&
                    (hi[:,2]<-279.34)&(lo[:,1]>.119)&(hi[:,1]<.241)&
                    (np.isclose(v[:,:,0],15.)|np.isclose(v[:,:,0],257.)).all(1))
        if mat == 20:
            # Two isolated pads. The A1 pad protrudes into Campus North Rd.
            return ((lo[:,0]>225.49)&(hi[:,0]<230.51)&(lo[:,1]>-.01)&
                    (hi[:,1]<.161)&(((lo[:,2]>-234.82)&(hi[:,2]<-232.80))|
                                    ((lo[:,2]>-302.51)&(hi[:,2]<-300.49))))
        # Restrict the cut to the two long skins, 95–187 mm from the wall.
        # The round-edged rings, their inner returns and the roof are deeper.
        take = np.zeros(len(v), bool)
        for n in NORTH:
            z = n+DEPTH
            edge = (((lo[:,2]>n-.187)&(hi[:,2]<n-.095))|
                    ((lo[:,2]>z+.095)&(hi[:,2]<z+.187)))
            take |= (edge & (lo[:,0]>202.30)&(hi[:,0]<253.70)&
                     (lo[:,1]>2.952)&(hi[:,1]<46.91))
        # A2 has a solid plinth below the pairs of windows. The opposite
        # open corner belongs to A3. Nothing on that building is selected.
        n = NORTH[1]
        foot = ((lo[:,1]>-.005)&(hi[:,1]<2.855))
        front = ((lo[:,2]>n-.802)&(hi[:,2]<n-.012)&
                 (lo[:,0]>202.28)&(hi[:,0]<253.72))
        west = ((lo[:,0]>201.49)&(hi[:,0]<202.28)&
                (lo[:,2]>n)&(hi[:,2]<n+DEPTH))
        return take | (foot & (front | west))

    start = len(s.strip)
    s.edit({20,21,70,71},select,'hz-faculty-long-walls-and-paving')
    removed = {r['mat']:r['removed'] for r in s.strip[start:]}
    if removed != {20:24,21:12,70:1494,71:2074}:
        raise ValueError(f'Recheck existing Hangzhou A1/A2 surfaces: {removed}')


def _light(f,u,w,y,h,depth,panes):
    """Dark reveals, blue-grey lights and the narrow fixed upper pane."""
    f.pane(u,y,depth,w,h,DARK)
    step = (w-.058)/panes
    for j in range(panes):
        x = u+.5*step*(2*j+1-panes)
        ink = ('#405f72','#486c81','#507486','#426377')[(j+round(abs(u)))%4]
        f.pane(x,y,depth+.018,step-.073,h-.127,ink)
    f.pane(u,y+h*.279,depth+.031,w-.052,.063,'#273d49')
    f.pane(u,y-h*.5+.035,depth+.041,w,.067,'#81909a')


def _sill(f,u,w):
    # The lip rises only below the two narrow openings. Its sloping cheeks
    # are visible against the dark panel in both turns of the panorama.
    a,b = u-w/2,u+w/2
    profile = ((a,.116),(b,.116),(b-.348,.604),(a+.348,.604))
    outer = [f.point(x,y,.871) for x,y in profile]
    inner = [f.point(x,y,.625) for x,y in profile]
    f.g.quad(*outer, WHITE)
    for j in (1,2,3):
        k = (j+1)%4
        f.g.quad(outer[j],outer[k],inner[k],inner[j],'#c6cdcd')


def _row(g):
    # Two types of wall, both indexed to the retained rounded edge slab.
    # The short ends retain their V4 corners and the detailed A2 casements.
    n = _Face(g,0,-DEPTH/2,-1)
    z = _Face(g,0, DEPTH/2, 1)
    for side in (-1,1):
        # From the outside in, two narrow lights, one broad window and two
        # narrow lights. The raised sill stops at each of the broad windows.
        for a,w in ((23.186,4.575),(9.24,4.971)):
            for delta in (-.809,.809):
                _light(n,side*(a+delta),1.102,1.601,2.006,.636,1)
            _sill(n,side*a,w)
        _light(n,side*16.286,6.953,1.588,1.796,.636,5)
        for a in (6.283,11.978,20.442,25.461):
            n.pane(side*a,STEP/2,.634,.041,STEP-.269,'#4e5f6a')
        # Preserve the paired slit windows on the recessed light core.
        n.pane(side*2.425,1.948,.357,1.249,.064,DARK)
        n.pane(side*2.425,.605,.372,1.392,.064,'#8a969d')
        for a in (4.076,4.322,4.568,4.814):
            n.pane(side*a,STEP/2,.323,.058,STEP-.306,'#8e9ea4')

        # HZ.R3 shows dark vertical strips interrupting the southern
        # ribbons. The farther A2 face uses the same approximate rhythm.
        _light(z,side*20.044,9.573,1.561,2.061,.301,5)
        _light(z,side*6.112,11.737,1.572,2.048,.301,6)
        for a,w in ((20.044,9.54),(6.112,11.696)):
            z.pane(side*a,.697,.354,w,.075,'#78909c')
            z.pane(side*a,1.087,.365,w,.058,'#243a46')
            for q in np.linspace(a-w/2+.12,a+w/2-.12,round(w/.69)):
                z.pane(side*q,.893,.375,.039,.416,'#374c57')
        z.pane(side*13.578,1.544,.941,1.274,1.852,'#334c60')
        z.pane(side*13.578,1.974,.954,1.268,.055,'#71838b')
        for a in (24.996,15.158,12.099):
            z.pane(side*a,STEP/2,.388,.284,STEP-.256,'#b3bcbf')
        z.box(side*19.994,.261,.59,10.527,.315,.517,WHITE)
        z.box(side*6.172,.251,.597,12.017,.293,.521,WHITE)


def _skin(s):
    # A single small instanced mesh keeps the return details inexpensive.
    name = s.kit('HZ faculty fenestration',_row)
    g = s.static
    g.begin('hz-faculty-walls')
    for k,north in enumerate(NORTH):
        n = _Face(g,228,north,-1)
        z = _Face(g,228,north+DEPTH,1)
        for side in (-1,1):
            # Grey cheeks stand in front of the retained light core. Close
            # the ends back to the V4 short walls rather than floating them.
            n.box(side*15.798,24.924,.323,19.813,44.139,.603,PANEL)
            n.box(side*5.977,24.92,.398,.115,44.1,.476,'#566872')
            z.box(side*13.578,24.941,.467,2.784,44.426,.925,'#586a77')
            z.pane(side*14.814,24.983,.942,.079,44.214,'#889499')
            z.pane(side*12.346,24.965,.948,.092,44.238,'#435969')
        z.box(0.,24.932,.141,51.373,44.135,.25,'#697987')
        for i in range(15):
            y = 2.85+i*STEP
            s.place(name,228.,y,north+DEPTH/2)
            # Subtle reflections from a few panes break up the identical
            # facade material. These are not room-by-room observations.
            for side in (-1,1):
                j=(3*i+5*k+side*((i+3)//2))%5
                x=side*16.286+(j-2)*1.379
                if (i+k+side)%4:
                    n.pane(x,y+1.376,.659,1.267,1.204,
                           '#365568' if (j+i)%3 else '#617e8c')
                if (i*3+k+side)%5 in (0,3):
                    x=side*6.112+((i*7+side+k)%6-2.5)*1.9465
                    z.pane(x,y+1.43,.326,1.817,1.457,'#365771')
        # Cap the front returns where they meet the existing roof slab.
        n.box(0.,46.826,.433,51.354,.119,.723,'#c0c9c9')


def _plinth(g):
    g.begin('hz-faculty-a2-corner')
    p = NORTH[1]
    n = _Face(g,0,p,-1)
    w = _Face(g,202.28571,0,-2)
    c = p+DEPTH/2
    n.box(228.,1.342,.066,51.459,2.746,.196,'#586974')
    w.box(c,1.339,.063,DEPTH+.252,2.749,.183,'#576976')
    # Existing small lower lights from final_hz sit 0.326 m from the face.
    for face,a,b in ((n,202.52,253.56),(w,p+.32,p+DEPTH-.25)):
        for x in np.arange(a,b,1.174):
            face.pane(x,1.367,.173,.022,2.683,'#485d6c')
        face.pane((a+b)/2,.814,.181,b-a,.032,'#465b69')
    for u in (214.61,216.221,239.779,241.39):
        _light(n,u,1.081,1.795,1.665,.206,1)
    for u in (215.372,240.628):
        n.pane(u,.464,.211,2.091,.383,'#283c47')
        for y in (.356,.466,.576):
            n.pane(u,y,.236,2.056,.028,'#687b83')
    # The west railing turns the corner and ends before the paving.
    for face,a,b in ((n,201.053,205.009),(w,p-1.236,p+DEPTH-.733)):
        u,d = (a+b)/2,b-a
        face.box(u,.27,1.232,d,.544,.212,'#556873')
        face.box(u,.568,1.234,d+.04,.092,.296,'#8b9a9f')
        face.box(u,1.196,1.233,d,.069,.086,'#485c65')
        face.pane(u,.722,1.271,d,.053,'#516773')
        for x in np.linspace(a+.048,b-.054,round(d/.224)):
            face.pane(x,.888,1.261,.041,.573,'#4e626b')
        for x in np.linspace(a+.03,b-.03,round(d/1.54)+1):
            face.box(x,.874,1.229,.063,.641,.069,'#3d5261')
    g.box(201.737,.23,c-.439,1.223,.373,DEPTH+.867,'#818e94')
    g.box(203.121,.241,p-.596,3.947,.376,1.109,'#808d94')


def _move_pairs(s):
    # Three previous stem/crown pairs sat in the blue-green rectangle.
    # Keep the separate V2 tree row with integrated static trunks intact.
    for i,x,z in ((954,211.18,-263.28),(955,224.617,-263.01),(956,237.42,-263.267)):
        origin = s.inst[3][i,[0,2]]
        pair = np.flatnonzero(np.linalg.norm(s.inst[4][:,[0,2]]-origin,axis=1)<.012)
        if len(pair)!=1 or not (210.<origin[0]<237. and -276.<origin[1]<-274.):
            raise ValueError('Recheck A1/A2 courtyard tree pairing')
        s.inst[3][i,[0,2]] = [x,z]
        s.inst[4][pair[0],[0,2]] = [x,z]
        if hasattr(s,'treeXY'):
            s.treeXY[i] = [x,z]


def _north_garden(s):
    # HZ.EA and H3.A2 are two turns at the same station. The yellow edge
    # curves around a planted corner with two small red fittings. No service
    # or emergency location is inferred in the catalogue.
    from site_courts import asset_plants
    from observed_dorm import _drain
    if not {'Braced sapling','Privet'} <= s.models.keys():
        asset_plants(s)
    g = s.static
    g.begin('hz-faculty-a2-verge')
    g.box(217.992,.009,-330.917,39.821,.164,21.772,'lawn:#819d58')
    g.box(199.854,.006,-311.404,3.562,.159,17.1,'lawn:#79954f')
    bed = rect(202.544,-337.51,214.45,-334.038).buffer(4.386,quad_segs=9)
    corner = rect(198.055,-340.24,213.237,-329.569)
    g.poly(corner.difference(bed),.121,'road:#686f72',.086)
    g.poly(bed,.138,'lawn:#76914b',.079)
    g.poly(bed.difference(bed.buffer(-.209)).intersection(corner),
           .159,'#d6d6ca')
    g.poly(bed.buffer(-.209).difference(bed.buffer(-.329)).intersection(corner),
           .168,'#deb83a')
    _drain(g,198.523,-338.858)
    for x,z in ((200.524,-331.845),(201.944,-331.332)):
        g.post(x,z,.118,.548,.102,'#b93930',8)
        g.post(x,z,.509,.584,.15,'#dc4936',8)
        g.post(x,z,.574,.642,.111,'#ba3934',8)
        g.pipe((x-.193,.436,z),(x+.193,.436,z),.071,'#cd493a',8)
    for x,z,scale in ((202.94,-336.11,1.204),(213.887,-324.348,.938),
                      (220.091,-323.68,1.063),(199.77,-314.62,.88)):
        s.place('Braced sapling',x,.138 if z<-330 else .085,z,x*.12,scale)
    for j in range(14):
        s.place('Privet',199.361+j*.823,.139,-339.733+.191*np.sin(j*2.39),
                j*1.16,1.018+.107*np.sin(j*1.139))
    for j in range(8):
        s.place('Privet',199.146,.136,-337.491+j*.696,j*1.683,.868)
    for x,z in ((205.23,-336.109),(222.58,-323.85),(200.08,-307.98)):
        g.post(x,z,.055,1.235,.068,'#716654',7)
        # The rounded shrubs flank the taller staked trees. Keep the original
        # trunk and use the shared clusters for real gaps, branches and shade.
        for j in range(5):
            a=2.399963*j+x
            r=.552 if j<4 else .114
            xx,zz=x+r*np.cos(a),z+r*np.sin(a)
            y=1.022+.142*np.sin(a*3) if j<4 else 1.612
            g.pipe((x,.762,z),(xx,y+.231,zz),.029,'#726044',5)
            s.place('Privet',xx,y,zz,a,1.51+.132*np.cos(j*2))


def _ground(s):
    g = s.static
    g.begin('hz-faculty-court')
    # Preserve the complete western part of the original paving. Tie it
    # into the existing north-south walkway on the west side of A2.
    g.box((15+190.21)/2,.18,-281.,190.21-15,.12,3.3,'#aaada8')
    g.quad((190.21,.24,-282.65),(190.21,.24,-279.35),
           (192.33,.131,-279.35),(192.33,.131,-282.65),STONE)
    block = rect(211.78,-280.3,237.91,-274.46)
    outer = block.buffer(19.006,quad_segs=10)
    island = block.buffer(14.561,quad_segs=10).intersection(rect(198.06,-296,260,-259))
    # Connect at the measured extents of the earlier D10/A5 court. The
    # actual paving extends across the road, alongside the two dwellings.
    drive = rect(190.21,-323.86,195.31,-234.186)
    walk = rect(195.31,-323.86,198.06,-234.186)
    ring = outer.difference(island).union(drive)
    g.poly(ring,.126,'road:#666d71',.193)
    g.poly(walk,.161,'walk:#acb2ae',.229)
    for x in (195.885,197.483):
        g.flat(x,-279.026,.136,89.65,.183,'#79878d')
    for t in np.arange(-323.293,-234.25,1.454):
        g.flat(196.684,t,2.707,.026,.192,'#879591')
    g.poly(island,.127,'lawn:#7d9856',.194)
    g.poly(island.difference(island.buffer(-.146)),.145,'#cacfc7')
    # Both the May oblique and satellite scene show the rectangular pad.
    # No legible field markings or confirmed sport. Leave it unlabelled.
    pad = rect(209.52,-282.693,244.42,-266.448)
    g.poly(pad.buffer(.202,join_style=2),.149,'#a5afa7')
    g.poly(pad,.158,'#49827a')
    g.tile((214.327,-279.858,239.745,-269.265),.166,'#406983')
    for x in (203.,217.,231.,245.):
        g.post(x,-286.,.118,.52,.136,'#7c7168',8)
    # The two short links reach the facade line. They have no route data,
    # door symbol, building number or implied access through the plinth.
    for z,Z in ((-302.909,-299.29),(-255.47,-252.313)):
        g.box(228.,.047,(z+Z)/2,5.296,.238,Z-z,STONE)
        for x in (225.57,230.43):
            g.flat(x,(z+Z)/2,.091,Z-z-.047,.175,JOINT)
        for x in (226.763,228.,229.237):
            g.flat(x,(z+Z)/2,.024,Z-z-.047,.181,'#a1aba6')
    # Pass in front of the grey north wall, turning towards the existing
    # teacher centre forecourt. A thin edge leaves the glass plinth clear.
    turn = LineString([(198.,-327.184),(218.9,-327.184),(223.17,-328.85),
                       (226.31,-331.84),(228.,-336.03),(228.,-339.86)])
    paving = turn.buffer(2.098,cap_style=2,join_style=1,quad_segs=8)
    g.poly(paving,.15,'#9da6a6',.218)
    g.poly(paving.buffer(-.162),.163,STONE)
    apron = rect(224.851,-336.413,231.149,-320.113)
    g.poly(apron,.174,STONE,.242)
    for x in np.linspace(225.142,230.858,6):
        g.flat(x,-328.25,.027,16.15,.181,'#9ba5a3')
    for z in np.arange(-335.94,-320.2,1.27):
        g.flat(228.,z,6.274,.029,.186,'#a3a9a8')
    # A1's south wall has less than a metre before the road. Keep the
    # strip on the building side of the kerb, clear of traffic markings.
    g.box(228.,.026,-234.702,52.211,.239,.993,'#b8bdbb')
    g.flat(228.,-234.279,52.198,.124,.156,'#8e999b')
    for x in np.arange(202.41,254.,1.566):
        g.flat(x,-234.70,.028,.913,.157,JOINT)
    _move_pairs(s)
    s.protect(ring.union(walk).union(pad).union(paving).union(apron),
              'Hangzhou A1/A2 court and walks')


def build(site):
    if site.key!='hangzhou':
        return []
    _cut(site)
    _skin(site)
    _plinth(site.static)
    _ground(site)
    _north_garden(site)
    site.notes.append(dict(section='Hangzhou | A1 A2',evidence='evidence/observed-faculty.json',
                           retainedSlabRows=15,confirmedPublicDoors=[],pairedTrees=3))
    return _views()


def _views():
    def near(key,code,title,eye,target,description,fov,aspect,url,source):
        return dict(id=key,code='refine-obs-faculty-'+code,title=title,
                    eye=eye,target=target,description=description,fov=fov,
                    aspect=aspect,url=url,sourceTitle=source)
    return [
        near('A2','a2-corner','教师公寓 A2 · 西北角的成对窄窗',
             [195.71,3.22,-340.32],[210.42,6.31,-320.61],
             '从教师发展中心前的步道往南看，宽窗两边各有一对窄窗。白色挑板在窄窗下抬高，转角下方有一段低栏杆。',
             54,1.35,VR,'北航招生网 · 北区教师公寓外景'),
        near('A2','a2-north','教师公寓 A2 · 北面两翼与中间的窄窗',
             [236.45,29.3,-363.38],[227.82,25.88,-320.4],
             '两侧的灰墙向前伸出，中间收进一段浅色墙。两列窄窗一直排到屋顶下方，屋顶两侧各有一间白色小房。',
             66,1.31,NORTH_AIR,'北航国新院 · 北岸向南航拍'),
        near('A1','a1-road','教师公寓 A1 · 校园北路一侧',
             [194.62,14.38,-215.52],[218.65,16.13,-234.8],
             '从校园北路斜看 A1，白边绕过圆角，到了南面就被深灰色竖带隔开。隔路相对的是科研三号楼。',
             53,1.33,VR,'北航招生网 · 科研三号楼及校园全景望东北'),
        near('A1','a1-court','教师公寓 A1 · 两幢公寓间的环路',
             [195.74,33.69,-298.86],[226.73,.26,-272.46],
             '从 A2 一侧俯看，环路沿着长方形场地绕行。西侧的窄步道向南接到校园北路，东侧靠近河岸。',
             56,1.33,REPORT,'潮新闻 · 北区宿舍楼与体育运动区航拍'),
    ]


def catalog(byid,add,ref,pose):
    for key,facade,change,limit,refs in (
            ('A1','沿校园北路的南面有两道深灰竖带。北侧浅色窄窗居中，两翼各有成对的窄窗和较长的横窗。',
             '调整南侧竖带和北侧窗列，衔接院内环路与校园北路边的铺装。',
             '南面参考科研三号楼全景边缘，北侧细部参考 A2。树后首层和东端未逐窗核对。',
             ('HZ.R3','HZ.V2','HZ3.REPORT')),
            ('A2','北面灰墙上，宽窗和成对窄窗间隔排列。窄窗下的白边抬高，西北角的深灰基座外有低栏杆。',
             '按院内实景调整北侧宽窄窗、挑板折角、低墙和栏杆，补上楼前的浅色铺地。',
             '北面中段受树木遮挡，南面分格参考 A1。低栏杆长度和铺装宽度按照片估计。',
             ('HZ.EA','HZ.EC','HZ3.REPORT'))):
        b=byid[key]
        b.update(geometryUpdated=True,latestChange=change,facade=facade,review=facade,
                 roof='两侧白色屋顶间各有一扇横窗和两处窄开口，中间露出设备区。',
                 limits=limit+'具体门位与通行条件待核实。')
        b['sourceIds']=list(dict.fromkeys([*b.get('sourceIds',[]),*refs]))
        b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),key+'教师公寓','教工公寓'+key]))
