"""Two entrance surveys at Xueyuan. Source frames and uncertainty in observed-halls.json."""
from collections import Counter
import numpy as np
from shapely.geometry import box, Polygon
from sitekit import read, ROOT
from entry_xy import Front, _north_main

CENTER = 277.
WALL = -159.


def _replace(site):
    """Retire the nine classroom windows and only the curb blocks at the crossings."""
    numbers = Counter()

    def clear(mat, tri, lo, hi, mid):
        if mat == 0:
            west = ((lo[:,0]>264.2) & (hi[:,0]<264.6) & (lo[:,2]>136.4) &
                    (hi[:,2]<142.4) & (lo[:,1]>.09) & (hi[:,1]<.35))
            south = ((lo[:,0]>270.8) & (hi[:,0]<276.8) & (lo[:,2]>231.01) &
                     (hi[:,2]<231.37) & (lo[:,1]>.09) & (hi[:,1]<.35))
            north = ((lo[:,0]>378.) & (hi[:,0]<398.) & (lo[:,2]>28.81) &
                     (hi[:,2]<29.19) & (lo[:,1]>.09) & (hi[:,1]<.35))
            bend = ((lo[:,0]>485.6) & (hi[:,0]<491.6) & (lo[:,2]>-190.075) &
                    (hi[:,2]<-189.705) & (lo[:,1]>.09) & (hi[:,1]<.35))
            numbers['campusMiddleRoad'] += int(bend.sum())
            numbers['westCurb'] += int(west.sum())
            numbers['southCurb'] += int(south.sum())
            numbers['northCurb'] += int(north.sum())
            return west | south | north | bend
        # The slab and the four-storey body are retained. Only the back
        # faces, strips, frames and sills of the central 3 x 3 bays are changed.
        old = ((lo[:,0] > CENTER-5.89) & (hi[:,0] < CENTER+5.89) &
               (lo[:,1]>.943) & (hi[:,1]<12.42) &
               (lo[:,2]>WALL+.242) & (hi[:,2]<WALL+.310))
        numbers['glass' if mat==60 else 'frames'] += int(old.sum())
        return old

    site.edit({0,59,60},clear,'surveyed halls | L102 rear opening and west drive junctions')
    assert numbers == dict(westCurb=36,southCurb=36,northCurb=120,campusMiddleRoad=36,
                           glass=18,frames=180),numbers
    site.notes.append(dict(section='Xueyuan | L102 and New Main Hall',replaced=dict(numbers),
                           source='evidence/observed-halls.json'))


def _leaded_screen(f, u, y):
    """Small dark, pierced panels to each side of the rear staircase."""
    f.box(u,y,.38,.609,1.247,.097,'#d6cdbb')
    f.panel(u,y,.439,.514,1.144,'#353336')
    f.rim(u,y,.449,.527,1.154,.033,'#61514a','#342b26')
    for sign in (-1,1):
        c = y+sign*.278
        for k in (-1,1):
            f.panel(u+k*.109,c,.461,.022,.423,'#95846b')
            f.panel(u+k*.046,c+k*.181,.464,.14,.024,'#978875')
            f.panel(u-k*.056,c+k*.072,.471,.106,.022,'#837158')
    f.panel(u,y,.471,.47,.034,'#63584a')


def _lantern(f, u):
    f.box(u,3.62,.726,.174,.232,.071,'#4b4138')
    f.box(u,3.677,.852,.046,.038,.24,'#4e473d')
    f.box(u,3.605,.977,.133,.235,.136,'#eee2c7')
    f.box(u,3.731,.977,.231,.035,.219,'#433833')
    f.box(u,3.472,.977,.152,.029,.164,'#4b4138')
    f.g.orb(*f.p(u,3.404,.977),.039,.07,.04,'#47413c',6,3)
    corners = [(-1,-1),(-1,1),(1,1),(1,-1)]
    for i,(a,b) in enumerate(corners):
        a0,b0 = corners[i-1]
        f.g.beam(f.p(u+.064*a,3.478,.977+.064*b),f.p(u+.094*a,3.72,.977+.094*b),
                 .022,.023,'#4b4036')
        f.g.raw([f.p(u+.114*a0,3.745,.977+.108*b0),
                 f.p(u+.114*a,3.745,.977+.108*b),f.p(u,3.872,.977)],[(0,1,2)],'#514337')


def _bronze(f):
    # Two operable centre leaves, flanked by narrower glazed side lights.
    f.box(0,1.747,.387,4.063,3.086,.121,'#42342b')
    f.box(0,.212,.581,4.173,.088,.575,'#999385')
    for k,x in enumerate((-1.505,-.513,.513,1.505)):
        w = .904 if k in (0,3) else .998
        f.box(x,1.744,.467,w,2.907,.086,'#85633e')
        f.panel(x,2.016,.521,w-.162,1.816,'#33413f')
        f.rim(x,2.016,.53,w-.098,1.9,.049,'#bea070','#574535')
        f.rim(x,.697,.532,w-.113,.671,.044,'#a28455','#574332')
        for i in (-1,1):
            f.panel(x+i*(w*.5-.211),2.021,.565,.021,1.771,'#9f885d')
        for h in (1.244,2.776):
            f.panel(x,h,.566,w-.19,.024,'#a89063')
        for i in range(-2,3):
            f.stud(x+i*.119,.554,.571,.029,'#cca970')
    for u in (-1.978,-1.03,0,1.03,1.978):
        f.box(u,1.728,.549,.063,2.969,.061,'#664c34')
    for sign in (-1,1):
        for y in (1.049,1.759):
            f.box(.129*sign,y,.604,.054,.083,.112,'#806338')
        f.g.pipe(f.p(.129*sign,.986,.668),f.p(.129*sign,1.82,.668),.023,'#b69962',7)
    f.box(0,3.208,.547,4.094,.258,.137,'#896540')
    for i in range(-15,16):
        f.panel(.126*i,3.207,.631,.061,.153,'#644827')
    f.box(0,3.37,.737,4.463,.078,.571,'#9e8353')
    f.box(0,3.425,.761,4.52,.051,.594,'#d3c3a2')
    f.box(-2.173,1.943,.731,.119,.228,.091,'#393834')
    f.panel(-2.173,1.963,.784,.072,.068,'#a2b4b0')


def _stairs_window(f, u, i):
    w = 1.502
    # Three nearly full-height vertical elements, each with two slender
    # outside casements. The top centre light tilts outward in the photograph.
    low,high = 4.555,12.237
    f.box(u,(low+high)*.5,.394,w,high-low,.134,'#2b3031')
    clear = (high-low)/8
    glass = ['#2b3c3e','#33494b','#374643','#38534f','#436466','#446980','#557a9a','#6283a3']
    for j in range(8):
        h = low+(j+.5)*clear
        for k, (x,width) in enumerate([(-.552,.252),(0,.762),(.552,.252)]):
            if (i,j,k) == (1,7,1):
                f.g.quad(f.p(u-.363,h-.408,.713),f.p(u+.363,h-.408,.713),
                         f.p(u+.363,h+.43,.482),f.p(u-.363,h+.43,.482),'#507599')
                for sign in (-1,1):
                    f.g.raw([f.p(u+sign*.363,h-.408,.713),f.p(u+sign*.363,h-.408,.482),
                             f.p(u+sign*.363,h+.43,.482)],[(0,1,2)],'#21323b')
                f.box(u,h-.405,.693,.765,.059,.061,'#553e31')
            else:
                f.panel(u+x,h,.479,width,clear-.062,glass[j])
        f.box(u,h-.5*clear,.506,w-.076,.043,.087,'#513934')
    for dx in (-.718,-.412,.412,.718):
        f.box(u+dx,(low+high)/2,.521,.054,high-low,.115,'#583b33')
        f.panel(u+dx+.011,(low+high)/2,.584,.017,high-low-.13,'#86634d')
    f.box(u,high-.018,.514,w,.068,.118,'#51352c')
    f.box(u,low-.037,.543,w+.052,.071,.267,'#aaa38f')


def _second_south(site):
    g = site.static
    g.begin('L102 | south stair window and bronze doors')
    f = Front(g,CENTER,WALL,'south')
    # Keep this shallow central projection within the returned width of the
    # photographed stairwell. The other two wings and the cornice stay intact.
    f.box(0,6.427,.261,12.974,12.599,.107,'#e6dfcf')
    f.box(0,8.431,.369,6.963,8.773,.117,'#e5decc')
    f.box(0,12.607,.569,7.091,.102,.493,'#e0d8c7')
    f.box(0,12.683,.51,7.207,.06,.419,'#cbc0ab')
    f.box(0,4.006,.5,6.986,1.001,.421,'#e2daca')
    for sign in (-1,1):
        f.box(sign*2.769,1.875,.485,1.447,3.361,.435,'#e0d8c9')
        for h in (1.085,2.234,3.428):
            f.panel(sign*2.773,h,.718,1.431,.023,'#9c8c78')
        for i in range(11):
            f.panel(sign*4.99,.803+i*1.073,.337,2.932,.021,'#b3a691')
        for h in (3.569,7.64):
            _leaded_screen(f,5.249*sign,h)
        _lantern(f,sign*2.867)
    for i,x in enumerate((-2.228,0,2.228)):
        _stairs_window(f,x,i)
    _bronze(f)

    g.begin('L102 | south approach to the service lane')
    g.box(277,.018,-151.42,4.864,.37,14.64,'stone:#c4bcaa')
    for i in range(1,16):
        g.flat(277,-158.435+i*.877,4.838,.018,.215,'#aba494')
    for k in (-1,0,1):
        g.flat(CENTER+k*1.201,-151.43,.02,14.499,.224,'#afa695')
    for sign in (-1,1):
        x = CENTER+sign*2.475
        g.box(x,.093,-151.394,.146,.469,14.023,'stone:#b8af9c')
        for j in range(11):
            g.flat(x,-157.07+1.238*j,.148,.018,.337,'#938a7c')
        # Pair of low louvred landscape lights directly in front of the door.
        x = CENTER+sign*2.145
        g.box(x,.433,-157.384,.34,.48,.393,'#a39e94')
        for j in range(4):
            g.box(x,.32+.077*j,-157.18,.274,.034,.022,'#635f55')
        g.box(x,.683,-157.383,.391,.042,.427,'#bdbbb1')
    g.box(CENTER+1.822,.209,-155.271,.468,.038,.628,'#4c504a')
    for j in range(-3,4):
        g.flat(CENTER+1.822+j*.064,-155.271,.024,.576,.238,'#898981')
    site.protect(box(274.468,-158.74,279.532,-144.1),'L102 south approach',.16)

    # Official plan and OSM 739520299 show an east-west lane between the
    # teaching wings and the museum. The existing row of tree trunks is north
    # of the kerb. The short northern apron meets that same pavement.
    g.begin('Xueyuan | lane south of the teaching wings')
    # Turn north beyond the end of L101 to meet Campus Middle Road, as on
    # the campus plan. The retained tree row defines the inside of the turn.
    lane = Polygon([(212.8,-144.193),(484.80,-144.193),(485.6,-144.993),
                    (485.6,-190.10),(491.59,-190.10),(491.59,-140.013),
                    (491.28,-139.206),(490.49,-138.585),(212.8,-138.585)])
    g.poly(lane,.132,'#838684',.31)
    for d in (-1,1):
        for a,b in ((212.8,274.47),(279.53,484.8)) if d<0 else ((212.8,490.49),):
            g.box((a+b)/2,.041,-141.389+d*2.957,b-a,.323,.298,'stone:#b4ac9e')
    g.box(485.45,.041,-167.54,.298,.323,45.082,'stone:#b4ac9e')
    g.box(491.74,.041,-165.049,.298,.323,50.072,'stone:#b4ac9e')
    for a,b in [((484.8,-144.343),(485.45,-145.003)),
                ((490.48,-138.43),(491.43,-139.15)),
                ((491.43,-139.15),(491.74,-140.011))]:
        g.beam((a[0],.039,a[1]),(b[0],.039,b[1]),.298,.312,'stone:#b4ac9e')
    site.protect(lane,'Teaching buildings south lane',.303)



def _pave(g, x, z, X, Z, y, color, pitch=1.31):
    g.box((x+X)/2,(y-.15)/2,(z+Z)/2,X-x,y+.15,Z-z,'stone:'+color)
    for u in np.arange(x+pitch,X-.08,pitch):
        g.flat(u,(z+Z)/2,.018,Z-z-.052,y+.008,'#a6a299')
    for v in np.arange(z+pitch,Z-.08,pitch):
        g.flat((x+X)/2,v,X-x-.047,.018,y+.015,'#afaaa1')


def _west_walk(site):
    """Fit the western service drive between the tree belt and the colonnade."""
    g = site.static
    g.begin('JK112 | western service drive and F approach')
    # The existing north-south row of trunks remains in the narrow median.
    # Only the F junction opens directly onto Science Park Road on the plan.
    lane = box(270.86,35.55,275.67,227.97)
    turn = Polygon([(270.86,227.96),(275.67,227.96),(276.74,231.4),(270.86,231.4)])
    crossing = box(264.2,136.408,271.,142.401)
    paved = lane.union(turn).union(crossing)
    g.poly(paved,.131,'#797d7b',.271)
    site.protect(paved,'F entrance and western service drive',.11)
    # Thin granite curb courses stop at the actual junction, not in front
    # of the pedestrian crossings or across the drive.
    for z,Z in ((35.56,136.39),(142.41,231.37)):
        g.box(270.734,.043,(z+Z)/2,.226,.354,Z-z,'stone:#afa999')
    for z in (136.293,142.516):
        g.box(267.688,.044,z,5.895,.346,.201,'stone:#aaa69b')
    for z,Z in ((38.225,58.945),(74.237,131.85),(147.15,204.747),(220.03,229.1)):
        g.box(276.473,.047,(z+Z)/2,1.606,.434,Z-z,'stone:#bfb8a9')
        for k in np.arange(z+1.593,Z-.1,1.593):
            g.flat(276.473,k,1.59,.019,.274,'#a7a093')
    for z in (66.6,139.5,212.4):
        # A gently sloping stone apron meets the plinth and both door bays.
        for j in range(12):
            a = z-7.65+j*1.275
            b = a+1.271
            g.quad((275.67,.135,a),(275.67,.135,b),(277.233,.312,b),(277.233,.312,a),
                   'stone:'+('#c3bfb6' if j%2 else '#beb9ae'))
    # Touch the front face of the existing north apron, staying below its
    # course at the join. The old version placed a band of grass across H.
    g.begin('JK112 | north entrance and G and A colonnade approaches')
    for x,X in ((359.22,378.), (398.,415.76)):
        _pave(g,x,29.171,X,33.77,.275,'#afa99d',1.51)
    g.quad((378.,.108,28.8),(378.,.292,33.773),(398.,.292,33.773),(398.,.108,28.8),'#8b8d89')
    for a in (378.,398.):
        g.quad((a,.107,29.171),(a,.277,29.171),(a,.277,33.4),(a,.264,33.4),'stone:#9e9b90')
    for x,X in ((275.67,359.22),(415.76,496.85)):
        g.box((x+X)/2,.017,36.904,X-x,.35,2.708,'#92938f')
        site.protect(box(x,35.55,X,38.259),'North colonnade walk',.08)
    # Keep the inscribed stone and its two planting beds. The outer halves
    # meet the forecourt directly. The inner doors have a walk behind the beds.
    _pave(g,275.67,38.259,318.64,49.886,.251,'#bbb6aa',2.12)
    _pave(g,456.36,38.259,496.86,49.886,.252,'#bbb6aa',2.12)
    for x,X in ((318.64,359.093),(415.902,456.36)):
        g.box((x+X)/2,.061,49.442,X-x,.418,.921,'stone:#beb7ab')
    # Both returns sit to either side of the paired H doorways. Keep their
    # original signs, inscriptions, panes and lights.
    for x in [359.15,415.85]:
        for z in [57.82,75.38]:
            sign = 1 if x<387 else -1
            f = Front(g,x,z,'east' if sign>0 else 'west')
            for u in (-.712,.712):
                f.panel(u,1.684,.206,.032,2.416,'#7f928f')
            for u in (-.106,.106):
                for h in (1.213,1.843):
                    f.box(u,h,.221,.056,.047,.089,'#abb5b1')
            f.box(0,.365,.331,1.788,.042,.245,'#a29e93')
            f.box(0,3.113,.184,1.825,.094,.086,'#717d7a')
            f.panel(0,3.115,.233,1.779,.027,'#b1bcba')


def _main_bays(site):
    """Carry the surveyed north jamb detailing to the same recessed double bays."""
    g = site.static
    g.begin('JK112 | recessed east and west portal thresholds')
    # See V4 mainhall.tower and mainhall_detail.portal_finish. Every side bay
    # is a 4 x 4.05 m recess with two door groups separated by an intact pier.
    # Keep the existing actual lettering, glass and load-bearing geometry.
    for x,side in [(282.646,'west'),(492.354,'east')]:
        for z in (66.6,139.5,212.4):
            f = Front(g,x,z,side)
            for sign in (-1,1):
                u = z+sign*3.79
                _north_main(Front(g,x,u,side))
                for j in (-2,-1,0,1,2):
                    f.floor((u-z)+j*1.142,.333,2.376,.019,3.522,'#a59f90')
                f.floor(u-z,.346,.734,4.689,.097,'#9c9789')
            for v in (.941,1.878,2.815,3.752):
                f.floor(0,.341,v,14.877,.025,'#a49e92')
            a,b = (277.216,282.59) if side=='west' else (492.41,496.845)
            g.flat((a+b)/2,z,b-a,15.109,.321,'stone:#c2bbae')
    # Each landing is a distinct piece so the centre columns still meet the
    # original plinth. No new opening is cut in any New Main Hall facade.



def build(site):
    if site.key != 'xueyuan':
        return []
    evidence = read(ROOT/'evidence'/'observed-halls.json')
    _replace(site)
    _second_south(site)
    _west_walk(site)
    _main_bays(site)
    entries = []

    def view(bid, suffix, title, t, e, angle, aspect, source, description):
        meta = evidence['sources'][source]
        entries.append(dict(id=bid,code='refine-obs-halls-'+suffix,title=title,
                            target=t,eye=e,fov=angle,aspect=aspect,url=meta['url'],
                            sourceTitle=meta['title'],description=description))

    view('L102','south','二号楼南门与楼梯窗',[277.,5.979,-158.53],
         [277.26,3.32,-140.214],46,1.19,'school',
         '二号楼背向主楼的一面有一处较小的门厅。铜色门上方是三列竖长玻璃窗，门前小径接到楼南侧的路。')
    view('L102','south-doors','二教南门近看',[277.,2.552,-158.434],
         [277.36,1.948,-150.264],47,1.26,'photo',
         '中间两扇门较宽，两侧各有一扇较窄的玻璃。门楣两边有小壁灯，路缘内侧可见一对矮灯。')
    view('JK112','ah','新主楼 A/H 门',[415.684,2.944,56.931],
         [407.26,2.157,57.782],46,1.18,'panorama',
         '从校园南路走进新主楼的大开口，左手边是 A/H 标记和一组窄玻璃门，右侧的 G/H 门与它相对。')
    view('JK112','gh','新主楼 G/H 门',[359.32,2.947,56.905],
         [367.51,2.205,57.89],46,1.18,'panorama',
         '站在大台阶北侧向西看，竖长的玻璃窗一直落到门楣，门旁是 G/H 字样。')
    view('JK112','b','新主楼 B 座东门',[496.852,3.893,139.5],
         [510.352,2.745,142.094],49,1.34,'east',
         'B 座的入口位于学院路一侧的中段，门廊沿外墙向内退进，正中的石柱把前方分成两个高开口。')
    view('JK112','c','新主楼 C 座东门',[496.85,3.791,212.4],
         [510.194,2.87,208.891],50,1.34,'east',
         '从 B 座沿东侧向南走，在建筑东南角可以找到 C 座的东向门廊。')
    view('JK112','d','新主楼 D 座平台入口',[387.5,7.074,195.916],
         [388.15,7.143,183.471],46,1.32,'courtyard',
         '从二层平台向南，宽步桥接到 D 座玻璃门厅。这里与地面步道有一层高差。')
    view('JK112','e','新主楼 E 座西门',[278.156,3.809,212.4],
         [266.49,2.709,212.4],54,1.37,'exam',
         '科技园路一侧，西面最靠南的是 E 座。柱廊后方有两组向内退进的门。')
    view('JK112','f','新主楼 F 座西门',[278.174,3.811,139.5],
         [264.64,2.689,139.216],49,1.35,'exam',
         'F 座位于西侧中段。科技园路和楼前小路在这一带相连，向北是 G 座，向南是 E 座。')
    view('JK112','g','新主楼 G 座西门',[278.166,3.862,66.6],
         [266.51,2.729,67.015],54,1.37,'exam',
         'G 座在西北角。西面的退进式门廊朝向科技园路，另一边通往大台阶旁的 G/H 门。')
    return entries


def catalog(byid,add,ref,pose):
    evidence = read(ROOT/'evidence'/'observed-halls.json')
    for bid, keys in [('L102',('map','l2door','lane','bend')),('JK112',('map','drive','elevation'))]:
        b = byid[bid]
        for key in keys:
            meta = evidence['sources'][key]
            code = 'HALLS.'+key.upper()
            if not any(k == code for k in b['sourceIds']):
                ref(code,meta['title'],meta['url'],meta['observation'],meta.get('date','公开资料'))
                b['sourceIds'].append(code)
    second = byid['L102']
    second['position'] = '主楼西南，一号楼以西、晨读园以南。北面是主门厅，楼南侧的小路通往另一处门厅。'
    second['aliases'] = list(dict.fromkeys([*second['aliases'],'二教南门','二号楼南门','二教后门','二号楼南侧楼梯间']))
    second['facade'] += '南侧中部是小门厅和三列通高楼梯窗，门旁有成对的壁灯。'
    second['limits'] += '南门方位按校图和开放地图校正，门窗分格参照修缮照片。低矮构件的用途、精确尺度及当前开放情况需以现场为准。'
    main = byid['JK112']
    main['aliases'] = list(dict.fromkeys([*main['aliases'], 'A/H门','G/H门','新主A座西门','新主G座东门',
                                         '新主楼B座东门','新主楼C座东门','新主楼D座平台入口',
                                         '新主楼E座西门','新主楼F座西门','新主楼G座西门']))
    main['position'] += '沿科技园路由北往南依次是 G、F、E 座，学院路一侧依次是 A、B、C 座，平台向南接 D 座。'
    main['limits'] += '退进式门廊内的分格和五金按同组照片估计。入口位置参考校方考场图，开放时段与通行权限以现场为准。'
