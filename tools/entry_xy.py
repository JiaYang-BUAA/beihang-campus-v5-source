"""学院路门厅近景。沿现有 V4 门洞坐标补浅浮雕、五金及门廊收口。"""
import td_signs

PAIR = 'https://www.thepaper.cn/newsDetail_forward_34327133'
THIRD = 'https://zwb.buaa.edu.cn/info/1098/2683.htm'
FOURTH = 'https://zwb.buaa.edu.cn/info/1538/5263.htm'
HISTORIC = 'https://zwb.buaa.edu.cn/info/1244/3982.htm'
ANNEX = 'https://zwb.buaa.edu.cn/info/1418/4332.htm'
MAIN = 'https://zwb.buaa.edu.cn/info/1167/2245.htm'


class Front:
    """Local (right as viewed, elevation, depth toward viewer) in metres."""
    def __init__(self, g, x, z, face):
        self.g, self.x, self.z, self.face = g, x, z, face
        self.nx, self.nz = {'north': (0, -1), 'south': (0, 1),
                            'east': (1, 0), 'west': (-1, 0)}[face]

    def p(self, u, y, d):
        return [round(self.x+self.nz*u+self.nx*d, 5), y,
                round(self.z-self.nx*u+self.nz*d, 5)]

    def box(self, u, y, d, w, h, t, col):
        l, b = (w, t) if self.nz else (t, w)
        self.g.box(*self.p(u, y, d), l, h, b, col)

    def panel(self, u, y, d, w, h, col):
        a, b = u-w/2, u+w/2
        c, e = y-h/2, y+h/2
        self.g.quad(self.p(a,c,d), self.p(b,c,d), self.p(b,e,d), self.p(a,e,d), col)

    def floor(self, u, y, d, w, t, col):
        a, b = u-w/2, u+w/2
        c, e = d-t/2, d+t/2
        self.g.quad(self.p(a,y,c), self.p(a,y,e), self.p(b,y,e), self.p(b,y,c), col)

    def rim(self, u, y, d, w, h, s, light, shade):
        """Four mitred faces of a raised moulding."""
        a, b = w/2, h/2
        corners = ((-1,-1), (1,-1), (1,1), (-1,1))
        outside = [self.p(u+i*a,y+j*b,d) for i,j in corners]
        inside = [self.p(u+i*(a-s),y+j*(b-s),d+s*.57) for i,j in corners]
        for i, col in enumerate((shade, shade, light, light)):
            j = (i+1)%4
            self.g.quad(outside[i], outside[j], inside[j], inside[i], col)

    def stud(self, u, y, d, r, col):
        self.g.raw([self.p(u+x*r, y+v*r, d) for x,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                   + [self.p(u, y, d+r*.72)], [[0,1,4],[1,2,4],[2,3,4],[3,0,4]], col)

    def view(self, key, title, target, eye, desc, url, fov=48):
        return dict(id=key, title=title, target=self.p(*target), eye=self.p(*eye),
                    fov=fov, description=desc, url=url)


def _landing(f, half, y, back, edge, count, run, rise, pitch, stone):
    """Thin paving joints and anti-slip strips on existing slabs, no second stair."""
    for k in range(-int(half/pitch), int(half/pitch)+1):
        f.floor(k*pitch, y, (edge+back)*.5, .018, edge-back, stone)
    for k in range(1, int((edge-back)/.91)+1):
        f.floor(0, y+.002, edge-k*.91, 2*half, .016, stone)
    for k in range(count):
        front = edge+(k+1)*run
        f.floor(0, y-k*rise, front-.088, 2*half, .034, stone)


def _plaque(f, u, y, d, name):
    # Right-hand pier. Keep the narrow dark panel and its three visible characters.
    f.box(u, y, d, .486, 1.951, .043, '#402e2c')
    f.rim(u, y, d+.026, .449, 1.91, .017, '#ad8c67', '#865f43')
    for k, letter in enumerate(name):
        td_signs.text(f.g, letter, f.p(u, y+.25-.423*k, d+.038), .282, '#d9bd91', f.face)


def _school(f, n):
    # xy3_academic.school_portico retained the large frame, all piers and fanlights.
    step = 22.76*.235
    pitch = (step-1.08)/4
    pale, dark, wood = (('#c59b60', '#775026', '#a1773f') if n==1 else
                        ('#af8964', '#533925', '#826043'))
    for c in (-step, 0, step):
        f.box(c, .702, .715, pitch*4+.083, .049, .398, '#867961')
        f.box(c, 3.616, .592, pitch*4+.071, .282, .088, wood)
        for k in range(-12, 13):
            f.panel(c+k*pitch*.154, 3.62, .645, .047, .197, dark)
        for y in (3.472, 3.756):
            f.box(c, y, .634, pitch*4+.094, .038, .082, pale)
        for y in (3.947, 4.215):
            f.panel(c, y, .55, pitch*4-.084, .026, '#817159')
        for k in (-1.5, -.5, .5, 1.5):
            u = c+k*pitch
            f.rim(u, 1.198, .580, pitch-.131, .646, .054, pale, dark)
            f.panel(u, 1.198, .591, pitch-.235, .543, wood)
            f.rim(u, 1.198, .596, pitch-.317, .412, .031, dark, pale)
            for y in (1.013, 1.383):
                for a in (-.296, 0, .296):
                    f.stud(u+a, y, .616, .032, pale)
            f.rim(u, 2.473, .579, pitch-.119, 1.826, .056, pale, dark)
            # Inner bronze divisions are slimmer than the existing outer stiles.
            for side in (-1, 1):
                f.panel(u+side*.245, 2.472, .557, .026, 1.739, '#8a7653')
            for y in (1.801, 3.172):
                f.panel(u, y, .559, pitch-.214, .027, '#9a8056')
        for axis in (c-pitch, c+pitch):
            for side in (-1, 1):
                u = axis+side*.126
                for y in (1.955, 2.608):
                    f.box(u, y, .595, .066, .081, .104, dark)
                    f.stud(u, y, .661, .028, '#dec39a')
        for side in (-1,1):
            f.box(c+side*(pitch*2+.057), 2.535, .58, .107, 3.687, .174, dark)
    _plaque(f, step*.5, 4.534, 4.472, '一二三四'[n-1]+'号楼')
    _landing(f, 11.56, .686, .972, 4.68, 4, .46, .1215, 1.42, '#928b7d')
    for s in (-1,1):
        # Simple wall-mounted lanterns on the second and fifth pier.
        u = s*1.5*step
        f.box(u, 4.645, 4.563, .281, .046, .217, '#373630')
        f.box(u, 4.239, 4.568, .137, .055, .137, '#4e453b')
        for sign in (-1,1):
            f.g.beam(f.p(u+sign*.136,4.671,4.638), f.p(u,4.793,4.638), .044,.042,'#473e35')
    if n==1:
        # The first building alone has stepped brackets below the three central bays.
        for c in (-step, 0, step):
            for side in (-1,1):
                for k in range(4):
                    w = .188+.164*k
                    f.box(c+side*(step/2-.411-w/2), 6.988+.105*k, 3.953,
                          w, .111, .747, '#dbcdb8')
    else:
        # Plain stone cornice on buildings 2/4, without projecting dentils.
        f.box(0, 8.277, 5.256, 23.98, .245, .237, '#d7c9b3')
        for k in (-1.5,-.5,.5,1.5):
            f.panel(k*step, 8.277, 5.384, .026, .243, '#aa9e8d')

    if n==1:
        # An inset tablet is visible in the oblique view. The inscription is too small to transcribe.
        f.box(9.64, 1.194, .474, 1.153, .854, .115, '#785f3e')
        f.panel(9.64, 1.194, .536, 1.067, .785, '#adb4a2')
        f.rim(9.64, 1.194, .543, 1.077, .799, .041, '#ac9569', '#705938')
        for u in (-1.5*step, -.5*step, .5*step, 1.5*step):
            f.box(u, 7.287, 1.96, .772, .339, 3.189, '#d8cdbb')
            for j in range(4):
                length = .327+j*.285
                for sign in (-1,1):
                    f.box(u, 6.811+.089*j, 1.99+sign*(1.6-length*.5),
                          .58, .091, length, '#dacfb9')


def _third(f):
    """Third building uses the earlier mesh with wider bays and a deeper stair."""
    for c in (-7, 0, 7):
        # The old opaque panels are recessed behind the refurbished doors.
        f.box(c, 2.337, .209, 4.928, 2.868, .192, '#493b2f')
        f.box(c, .957, .435, 4.805, .066, .441, '#877f71')
        for i, col in enumerate(('#334240','#2f3937','#2c3835','#3c4744')):
            u = c+(i-1.5)*1.183
            f.box(u, 2.295, .351, 1.151, 2.63, .106, '#745536')
            f.panel(u, 2.585, .413, .943, 1.751, col)
            f.rim(u, 2.585, .422, 1.022, 1.814, .047, '#a88b60', '#5a432b')
            f.rim(u, 1.368, .411, .974, .519, .056, '#b49060', '#54402a')
            for s in (-1,1):
                f.panel(u+s*.324, 2.583, .431, .022, 1.634, '#8e7554')
            for y in (1.955, 3.212):
                f.panel(u, y, .434, .919, .028, '#957953')
            for dx in (-.291, -.097, .097, .291):
                f.stud(u+dx, 1.19, .425, .035, '#b8a071')
        f.box(c, 3.641, .332, 4.862, .186, .222, '#836542')
        for k in range(-12, 13):
            f.panel(c+k*.181, 3.643, .448, .036, .132, '#59452f')
        for side in (-1,1):
            u = c+side*.146
            for y in (1.838,2.483):
                f.box(u, y, .462, .071, .069, .159, '#523f2e')
            f.g.pipe(f.p(u,1.742,.541), f.p(u,2.579,.541), .033, '#b49b76', 7)
            for dx in (.792,1.603,2.291):
                f.panel(c+side*dx, 5.586, .139, .059, 2.862, '#785e43')
        for y in (4.351, 6.816):
            f.panel(c, y, .143, 4.614, .054, '#967756')
    # Pairs of masonry returns flank the four original front piers.
    for sign in (-1,1):
        u = sign*12.937
        f.box(u,4.557,7.019,.742,7.223,.916,'#d0c4b0')
        f.box(u,4.61,1.242,1.489,7.097,2.481,'#cbbda9')
        f.box(u,7.835,4.267,.824,.653,5.266,'#d5c7b1')
        for k in range(6):
            f.panel(u,1.942+k*.994,7.488,.74,.021,'#9e927f')
        f.box(sign*10.496,4.058,7.543,.525,1.724,.063,'#49392f')
    for u in (-10.5,-3.5,3.5,10.5):
        f.box(u,1.101,7.018,1.069,.353,1.095,'#bfb299')
        for k in range(6):
            f.panel(u,1.942+k*.994,7.523,.946,.022,'#a49783')
        for side in (-1,1):
            for j in range(4):
                w = .154+j*.177
                f.box(u+side*(.464+w*.5), 7.427+j*.096,7.024,w,.098,.815,'#d8cbb3')
    for k in range(-7,8):
        u = k*1.724
        f.box(u,8.074,7.706,.34,.267,.731,'#9e805c')
        for j in range(3):
            f.box(u,7.879+j*.096,7.731+j*.108,.574+j*.333,.097,
                  .535+j*.065,'#d9c59c')
    _landing(f,14.19,.944,.756,8.812,0,0,0,1.41,'#908979')
    for y,d in ((.732,8.946),(.512,9.547),(.292,10.15)):
        f.floor(0,y,d,28.763,.046,'#918775')


def _historic(f):
    """Follow the V4 bronze leaves, grilles, red threshold and carved stone base."""
    for c in (-3.9, 0, 3.9):
        f.box(c, 2.026, 1.346, 2.45, .042, .064, '#816d53')
        for side in (-1,1):
            u = c+side*.608
            f.rim(u, 2.461, .806, .778, .266, .036, '#ab9473', '#584632')
            f.rim(u, 3.363, .772, .897, 1.265, .044, '#9e835c', '#523e2d')
            for y in (2.199,4.123):
                for k in (-2,-1,0,1,2):
                    f.stud(u+k*.181, y, .764, .029, '#c2a478')
            for y in (2.307, 3.517, 3.901):
                a = c+side*1.198
                f.g.pipe(f.p(a,y-.078,.756), f.p(a,y+.078,.756), .027, '#a18b68', 6)
            for y in (2.944,3.568):
                a = c+side*.095
                f.g.pipe(f.p(a,y,.872), f.p(a,y,.918), .051, '#aa9068', 8)
            f.box(c+side*1.319,4.563,.619,.069,5.083,.392,'#88765d')
        f.rim(c, 5.048, .718, 2.302, .224, .041, '#aa906c', '#65503c')
        f.box(c, 4.317, .768, 2.647,.076,.168,'#97805e')
    _landing(f, 10.12, 2., 1.404, 8.425, 0,0,0,1.31,'#948876')
    for k in range(-5,6):
        f.box(k*1.867,7.24,3.538,.024,.048,5.966,'#ac9e89')
    for d in (1.364,4.851,5.904):
        f.box(0,7.235,d,19.827,.044,.031,'#a59985')


def _annex(f):
    """West face of 主M, sized from the full-frontal campus property photograph."""
    steel, seam, bronze = '#829198','#435359','#84765e'
    # Existing canopy and side planters remain. Its photograph shows nine shallow
    # risers, four tile-covered piers, three doors and four diagonal suspension stays.
    y = 1.522
    f.box(0,.849,2.833,14.058,1.346,1.784,'#a39d90')
    for k in range(9):
        level = y-k*.144
        d = 3.722+k*.381
        f.box(0,(level+.158)*.5,d+.192,14.033,level-.158,.387,'#a9a093')
        f.box(0,level-.021,d+.216,14.069,.054,.38,'#beb4a3')
        f.floor(0,level+.015,d+.308,13.943,.025,'#797971')
        for j in range(-5,6):
            f.floor(j*1.18+(k%2)*.39,level+.014,d+.205,.019,.346,'#938979')
    for i in range(-5,6):
        f.floor(i*1.104,y+.013,3.012,.019,1.318,'#847f73')
    f.box(0,3.659,2.132,12.883,4.315,.169,'#28373b')
    for c, span in ((-4.062,2.984),(0,3.833),(4.062,2.984)):
        f.box(c,3.022,2.259,span,3.033,.099,'#59696b')
        f.panel(c,3.016,2.315,span-.103,2.892,'#223539')
        for sign in (-1,1):
            u = c+sign*.55
            f.rim(u,2.774,2.322,1.089,2.445,.063,'#90a0a0','#384d51')
            f.box(c+sign*1.104,3.051,2.357,.061,2.933,.092,steel)
            f.box(c+sign*.113,2.683,2.426,.038,.883,.037,'#adbbb6')
            for height in (2.324,3.046):
                f.box(c+sign*.113,height,2.373,.047,.041,.118,steel)
            for height in (1.633,3.909):
                f.panel(u,height,2.339,.938,.069,steel)
        f.box(c,4.004,2.364,span,.087,.165,steel)
        f.box(c,4.478,2.364,span,.089,.169,seam)
        f.box(c,4.246,2.358,.058,.441,.086,steel)
        f.box(c,1.543,2.449,span+.022,.039,.301,'#827c6d')
    for u in (-5.859,-2.262,2.262,5.859):
        f.box(u,3.675,2.976,.657,4.311,.696,'#918e84')
        for i in range(1,15):
            f.panel(u,1.549+i*.279,3.331,.65,.013,'#736f67')
        f.box(u,1.879,2.971,.684,.708,.721,'#c2bba9')
        anchor = 1.487 if abs(u)>4 else .911
        f.g.pipe(f.p(u,6.234,4.983),f.p(u,7.057,anchor),.041,'#5a6568',6)
        f.box(u,7.06,anchor,.183,.212,.194,seam)
    # The photo shows a dark vertical plate just left of the middle entrance.
    f.box(-2.262,3.944,3.357,.37,1.264,.064,'#3b322d')
    f.rim(-2.262,3.944,3.399,.348,1.237,.021,bronze,'#65503b')
    for i in range(-6,7):
        f.panel(i*1.238,6.201,5.501,.019,.143,seam)
        f.box(i*1.238,5.811,3.745,.019,.029,3.286,seam)
    for d in (2.719,3.671,4.619):
        for u in (-5.973,-3.584,-1.195,1.195,3.584,5.973):
            f.box(u,5.797,d,.201,.046,.203,'#e5dabb')
    for s in (-1,1):
        u = 8.374*s
        f.box(u,.833,5.971,2.515,1.302,2.417,'#848277')
        f.box(u,1.455,6.029,2.679,.169,2.33,'#cdc7b7')
        f.box(u,.322,7.193,2.529,.353,.088,'#ccc5b1')
        for k in range(7):
            f.panel(u,.571+k*.123,7.19,2.504,.012,'#aca59a')
        # Pale diamond inlaid on the brick-clad ends of both side walls.
        f.g.quad(f.p(u,.752,7.214),f.p(u+.295,1.055,7.214),
                 f.p(u,1.358,7.214),f.p(u-.295,1.055,7.214),'#caba8c')


def _north_main(f):
    """Portal is measured at the rear of the recessed A/G colonnade."""
    for u in (-1.6425,-.5475,.5475,1.6425):
        for side in (-1,1):
            f.panel(u+side*.466,1.755,.144,.019,2.476,'#697476')
        f.box(u,.572,.197,.973,.114,.057,'#8e999a')
        f.panel(u,2.937,.149,.975,.031,'#51636b')
        f.box(u,3.172,.199,.676,.117,.118,'#808c90')
        f.box(u,3.202,.267,.548,.029,.035,'#b9c2bf')
    for u in (-.97,-.132,.132,.97):
        for y in (1.198,1.854):
            f.box(u,y,.187,.066,.062,.171,'#a6b0b0')
    for u in (-2.326,2.326):
        f.box(u,1.934,.176,.079,3.054,.246,'#697577')
        f.box(u,1.933,.296,.046,3.025,.029,'#abb6b3')
    f.box(0,3.52,.902,4.806,.063,.091,'#768080')
    f.box(0,.373,.378,4.629,.086,.43,'#a29e92')
    for i in range(-6,7):
        f.floor(i*.335,.421,.391,.021,.371,'#807d73')


def build(g):
    views = []
    for n, x, z, face in ((1,404,-177,'north'), (2,277,-177,'north'),
                           (3,402.6,-382.6,'south'), (4,277,-381,'south')):
        key = 'L10'+str(n)
        g.begin('xy-'+key)
        f = Front(g,x,z,face)
        if n==3:
            _third(f)
        else:
            _school(f,n)
        title, desc, url, eye, target = {
            1: ('一教北门廊','一教入口有三组带玻璃的铜色门扇。往上看，方柱之间的支托逐层向外挑出。',PAIR,
                (1.41,2.41,17.87),(0,3.88,.57)),
            2: ('二教北门厅','北侧方柱后的三组门扇上方有横窗，门廊两侧各有一扇小格窗。',PAIR,
                (-1.05,2.43,16.61),(0,3.57,.57)),
            3: ('三教南门廊','从南侧石阶上行，三组门洞退在柱廊后方。檐下的支托和额枋按校方照片补绘。',THIRD,
                (.91,2.72,21.17),(0,3.88,.404)),
            4: ('四教南门厅','四教南侧的宽台阶通往方柱门廊。深色门框、分格玻璃和浅色平檐是辨认入口的线索。',FOURTH,
                (1.34,2.52,16.79),(0,3.77,.57)),
        }[n]
        views.append(f.view(key,title,target,eye,desc,url))
    g.begin('xy-JK101')
    f = Front(g,364.8,-279.6,'east')
    _historic(f)
    views.append(f.view('JK101','老主楼东门内廊',(0,3.85,.76),(.337,3.539,5.65),
                        '从柱廊内近看老主楼的对开门、铜色拉手和门楣上方的格栅。',HISTORIC))
    g.begin('xy-JK103')
    f = Front(g,276,-281,'west')
    _annex(f)
    views.append(f.view('JK103','主M西门厅',(0,3.804,2.325),(.888,2.46,17.63),
                        '两侧花池夹着宽石阶，灰色雨棚由斜拉杆连接墙面。雨棚下四根方柱围出三组入口。',ANNEX))
    g.begin('xy-JK112')
    for x in (298.725,338.575,436.425,476.275):
        # North face z=50.4; door plane is 4.84 m back with a 44 mm glass offset.
        f = Front(g,x,55.196,'north')
        _north_main(f)
        if x==436.425:
            views.append(f.view('JK112','新主楼A座北门廊',(0,2.379,.131),(.76,1.86,9.514),
                                'A座靠近中央开口一侧的玻璃门退在北侧柱廊内。门上方是窄金属挑檐。',MAIN))
    return views
