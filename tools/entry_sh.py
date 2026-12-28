"""Shahe J1–J5 entrances. Coordinates are metres in the existing campus GLB.

J1/J2 are aligned to the two published 3968 x 2976 west photographs. Keep
the stone, bronze plaques, glass atria, five risers and mirrored ramps.
J3 uses the sheltered glazing above the open court seen behind 《憧憬》.
J4/J5 are interpretations of the courtyard circulation, not surveyed
door locations. Do not add wayfinding text or a freestanding canopy there.
"""

WEST = 'https://commons.wikimedia.org/wiki/File:No.{}_Teach_Bldg_BUAA_Shahe.jpg'
COURT = 'https://image.thepaper.cn/www/image/11/254/384.jpg'
GALLERY = 'https://news.buaa.edu.cn/info/1007/34754.htm'
BOYUAN = 'https://m.thepaper.cn/newsDetail_forward_8251896'


class _Front:
    """The opening centre is u=0. Positive d is out towards the visitor."""

    def __init__(self, g, x, z, north=False):
        self.g, self.x, self.z, self.north = g, x, z, north

    def p(self, u, y, d):
        if self.north:
            return (self.x + u, y, self.z - d)
        return (self.x - d, y, self.z + u)

    def box(self, u, y, d, w, h, t, color):
        size = (w, h, t) if self.north else (t, h, w)
        self.g.box(*self.p(u, y, d), *size, color)

    def glass(self, a, b, y, top, color):
        if not self.north:
            a, b = b, a
        self.g.quad(self.p(a, y, 0), self.p(a, top, 0),
                    self.p(b, top, 0), self.p(b, y, 0), color)

    def line(self, a, b, radius, color):
        self.g.pipe(self.p(*a), self.p(*b), radius, color, 8)


def _doors(f, width, leaves=4, side=0., height=3.65, base=.69, plaza=False):
    # Opaque recessed panes hide the original generic mullions, in particular
    # the six upright handles behind the two photographic frontages.
    metal = '#777369' if plaza else '#65777b'
    reveal = '#353d3c' if plaza else '#344750'
    lower = ('#292e2d', '#303637') if plaza else ('#355461', '#3a5460')
    upper = ('#263336', '#283739') if plaza else ('#3a5d6c', '#415f69')
    pitch = (width - 2*side) / leaves
    left = -leaves*pitch/2
    rail = base + 1.269
    lintel = min(height-.055, base+2.846)
    f.box(0, (base+height)/2, -.17, width+.038, height-base-.018, .314, reveal)
    f.box(0, base+.024, .063, width+.071, .062, .251, '#a39d90')
    f.box(0, height-.047, .026, width+.048, .102, .166, metal)
    for s in (-1, 1):
        f.box(s*(width/2+.015), (base+height)/2, .021, .099, height-base, .189, metal)
        if not side:
            continue
        n = 2 if plaza else 1
        for i in range(n):
            u = s*(-left+(i+.5)*side/n)
            f.glass(u-side/(2*n), u+side/(2*n), base+.08, height-.069, upper[i%2])
            if i:
                f.box(s*(-left+i*side/n), (base+height)/2, .018, .081, height-base-.04, .127, metal)
        mid = s*(-left+side/2)
        for y,h in ((rail+.088,.111),(base+.107,.127)):
            f.box(mid, y, .031, side, h, .114, metal)
    if height-lintel > .19:
        f.glass(left, -left, lintel, height-.069, '#344c55')
        for i in range(0, leaves+1, 2):
            f.box(left+i*pitch, (lintel+height)/2, .024, .072, height-lintel-.061, .117, metal)
    f.box(0, lintel, .043, -2*left+.03, .132, .151, metal)
    for i in range(leaves):
        u = left + (i+.5)*pitch
        a, b = u-pitch/2, u+pitch/2
        f.glass(a, b, base+.071, rail, lower[i%2])
        f.glass(a, b, rail, lintel-.04, upper[i%2])
        for s in (-1, 1):
            f.box(u+s*(pitch/2-.044), (base+lintel)/2, .047, .077, lintel-base-.102, .123, metal)
        f.box(u, base+.123, .049, pitch-.098, .148, .118, metal)
        f.box(u, rail+.012, .052, pitch-.109, .189, .119, metal)
        # Horizontal tubular handles and short return fittings visible on J2.
        for end in (a+.159, b-.159):
            f.line((end, rail, .098), (end, rail, .198), .023, '#77776d')
        f.line((a+.148, rail, .198), (b-.148, rail, .198), .028, '#333736')
        hinge = a+.044 if i%2 == 0 else b-.044
        for y in (base+.28, lintel-.244):
            f.box(hinge, y, .119, .041, .159, .036, '#343b39')
    for u in (left, 0, -left):
        f.box(u, (base+lintel)/2, .016, .019, lintel-base-.14, .178, '#252e30')


def _west(g, number, z, span):
    # Door plane is recessed 0.84 m behind the existing front trim.
    # In the J2 photograph four hinged leaves span ~320 of 652 pixels
    # between the stone jambs. The other glazing has no hinges or pulls.
    g.begin('sh-J'+str(number))
    f = _Front(g, 36.736, z)
    width = .772*span
    _doors(f, width, side=width*.248, plaza=True)
    f.box(0, 4.197, .878, width+.131, .078, .053, '#302c27')
    f.box(0, 3.766, .871, width+.111, .058, .081, '#756b60')
    for s in (-1,1):
        f.box(s*(width/2+.067), 3.998, .897, .066, .519, .038, '#675e51')
        f.box(s*(width/2+.191), .759, .626, .302, .153, .609, '#8c8173')
    # Flagstone joints set just above the existing landing. Match the joints on
    # the five widening steps and leave the side where the ramp joins unobstructed.
    landing = span*1.365
    for i in range(1,8):
        f.box(landing*(i/8-.5), .689, 1.671, .013, .009, 2.921, '#736756')
    for t in (1.191, 2.163):
        f.box(0, .691, t, landing-.116, .012, .016, '#7b6f5e')
    ramp = -1 if number == 1 else 1
    for d in (.712, 2.54):
        a, b = ramp*(landing/2-.06), ramp*15.06
        f.line((a,1.729,d), (b,1.210,d), .028, '#75797a')
        for j in range(8):
            f.box(a+(b-a)*j/7, .684-.519*j/7, d, .151, .033, .139, '#656764')


def _landing(f, width, pavement):
    # Three rises meet the existing first-floor level under the covered walk.
    for n in range(3):
        h = .69 - (.69-pavement)*n/3
        run = 1.281 if not n else .332
        d = .48 if not n else 1.281+.332*(n-.5)-.160
        f.box(0, (pavement+h)/2-.009, d, width, h-pavement+.018, run, '#9f998f')
        f.box(0, h-.022, d+.013, width+.047, .055, run+.031, '#c2beb4')
        f.box(0, h-.072, d+run/2+.008, width, .028, .019, '#7b7870')


def build(g):
    _west(g, 1, 280.095, 9.97)
    _west(g, 2, 215.715, 10.35)

    # Two existing bays under the projecting glass corner, above the sunken
    # courtyard. No intervening steps or additional canopy on this landing.
    g.begin('sh-J3')
    f = _Front(g, 78.418, 150.965)
    _doors(f, 2.483, leaves=2, height=4.374, base=.644)
    f.box(0, 4.327, .078, 2.659, .173, .256, '#a9b0ac')

    # J4: centre the entrance between the two existing columns (210.91/216.125).
    g.begin('sh-J4')
    f = _Front(g, 105.814, 213.517)
    _doors(f, 4.021, height=4.34)
    _landing(f, 4.513, .188)
    for s in (-1, 1):
        f.box(s*2.099, 2.556, -.061, .132, 3.723, .417, '#b4b5ad')
    f.box(0, 4.365, -.061, 4.376, .224, .494, '#bcbab1')

    # J5: the covered walk reaches the north wall between two column rows.
    # Complete the missing strip of paving beside the existing Boyuan slab.
    g.begin('sh-J5')
    g.box(113.54, .086, 247.4725, 5.08, .312, 29.705, '#c2bdb3')
    g.box(111.065, .086, 263.5025, 10.03, .312, 2.355, '#c2bdb3')
    f = _Front(g, 111.065, 264.416, north=True)
    _doors(f, 6.061, side=1.025, height=4.074)
    _landing(f, 6.547, .242)
    for s in (-1,1):
        f.box(s*3.123, 2.469, -.083, .143, 3.593, .429, '#b8b7ac')
    f.box(0, 4.118, -.085, 6.433, .216, .511, '#bfbcb2')

    return [
        dict(id='JK202', title='一号楼西门', target=[36.72, 2.71, 280.095],
             eye=[26.32, 2.51, 278.55], fov=48,
             description='玻璃厅前的四扇门配横向拉手，门厅北侧有坡道。', url=WEST.format(1)),
        dict(id='JK203', title='二号楼西门', target=[36.72, 2.71, 215.715],
             eye=[26.04, 2.58, 217.12], fov=48,
             description='门框两侧的铜牌按 2018 年照片保留，坡道在门厅南侧。', url=WEST.format(2)),
        dict(id='JK204', title='西侧玻璃角厅', target=[78.39, 2.37, 150.965],
             eye=[72.74, 3.06, 148.74], fov=48,
             description='从下沉庭院望向三号楼，架空层下的玻璃面紧邻临空步道。门扇分格为推定。', url=COURT),
        dict(id='JK205', title='西侧廊下入口', target=[105.79, 2.32, 213.517],
             eye=[98.74, 2.23, 213.19], fov=48,
             description='四号楼西侧与二号楼隔院相望。门位按柱距和连廊走向推定，尚缺入口正面照。', url=GALLERY),
        dict(id='JK206', title='博苑东廊南端', target=[111.065, 2.29, 264.4],
             eye=[110.338, 2.36, 256.86], fov=48,
             description='沿博苑东侧连廊向南可见五号楼北墙。此处的门位与台阶按廊道推定。', url=BOYUAN),
    ]
