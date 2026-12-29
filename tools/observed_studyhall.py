"""Hangzhou C2 and C1 facing entrances, C3 name frame and C4 north glass.

Apply after observed_planting. All coordinates are in the existing survey
frame. Only the visible depth behind the doors is represented. No indoor
layout, public access or route is implied. See observed-studyhall.json.
"""
from math import sin, cos, pi
import numpy as np
from second_hz import _Face, VR

C4_PHOTO = 'https://www.henn.com/en/project/hangzhou-international-innovation-institute'
GLASS = 'caseglass:#90b5bb'
AL = 'steel:#b9c4c5'
EDGE = '#dce1e0'
DARK = '#4e616b'
SILL = '#89999f'
INK = '#1f5590'
G = 6.19
Z = 156.60
HEAD = 9.81
# key, x at curtain wall, outward normal, wall limits, jamb opening,
# canopy width, door width, curtain uprights that cross the new opening.
PORTS = (
    ('C2',20.57,-1,130.67,194.07,6.93,8.92,5.18,(153.1038,154.9571,156.8103,158.6635)),
    ('C1',-19.71,1,127.24,185.50,7.16,8.59,5.41,(154.5616,156.37,158.1784,159.9869)),
)
EXPECTED = {3:4,8:291,15:24,22:36,44:120,70:756,71:398}


def _cut(site):
    # Open all three old planes at each door, including the survey shell
    # behind the glass. Keep the V4 plate below and the four wall edges.
    def match(mat,v,lo,hi,mid):
        def inside(x,y,z,X,Y,H):
            return ((lo[:,0]>x)&(hi[:,0]<X)&(lo[:,1]>y)&(hi[:,1]<Y)&
                    (lo[:,2]>z)&(hi[:,2]<H))
        use = np.zeros(len(v),bool)
        if mat in (3,15,44,71):
            for key,x,d,z,end,w,*_ in PORTS:
                a,b = ((lo[:,0]-x,hi[:,0]-x) if d>0 else
                       (x-hi[:,0],x-lo[:,0]))
                within = (lo[:,2]>z-.008)&(hi[:,2]<end+.008)
                if mat==3:
                    use |= within&(a>-.008)&(b<.008)&(hi[:,1]-lo[:,1]>31.8)&(hi[:,2]-lo[:,2]>57.)
                if mat==71:
                    use |= within&(a>.011)&(b<.123)&(hi[:,1]-lo[:,1]>31.29)&(hi[:,2]-lo[:,2]>57.)
                if mat==15:
                    use |= within&(a>.134)&(b<.286)&(lo[:,1]>6.24)&(hi[:,1]<6.593)
                if mat==44:
                    use |= ((lo[:,1]>1.191)&(hi[:,1]<32.51)&(a>.116)&(b<.234)&
                            (lo[:,2]>Z-w/2-.09)&(hi[:,2]<Z+w/2+.09))
                    use |= within&(lo[:,1]>6.30)&(hi[:,1]<6.56)&(a>.156)&(b<.286)
        if mat in (8,70):
            use |= inside(-39.29,4.109,49.529,-32.51,5.271,49.701)
        if mat==22:
            use |= inside(20.56,8.99,65.025,79.72,18.04,65.083)
        if mat in (70,71):
            # C4: retain the short entry pavilion's side railing that
            # terminates inside the larger wall's bounding box.
            rail = (lo[:,2]>65.177)&(hi[:,2]<65.243)&(lo[:,1]>5.27)&(hi[:,1]<6.27)
            use |= inside(32.15,4.68,64.68,79.92,22.55,65.31)&~rail
        return use
    start = len(site.strip)
    site.edit(set(EXPECTED),match,'hz-studyhall-portal-openings-c3-name-c4-north')
    counts = {}
    for rec in site.strip[start:]:
        m = rec['mat']
        counts[m] = counts.get(m,0)+rec['removed']
    if counts!=EXPECTED:
        raise ValueError(f'Check C1 to C4 curtain-wall cuts {counts}')


def _retire(g):
    # Remove the old door groups in the static mesh. Keep both complete
    # three-language name sets and their support rods in the original place.
    sections = ('hz-detail-library','hz-detail-administration','hz-C3')
    totals = [0,0,0]
    for colour,items in list(g.parts.items()):
        keep = []
        for t in items:
            x,y,z = t[0,0]
            k = -1
            if 145.93<z<167.27 and 6.16<y<11.78 and 17.<abs(x)<20.22:
                if colour not in ('#ecebe2','#37464b','#899496'):
                    a,b = t.min((0,1)),t.max((0,1))
                    if a[2]>145.93 and b[2]<167.27 and a[1]>6.16 and b[1]<11.78:
                        if a[0]>17.77 and b[0]<20.22:k = 0
                        if a[0]>-19.36 and b[0]<-17.05:k = 1
            elif colour in ('#56646b','#e2e5e0') and -39.2<x<-32.6 and 48.47<z<48.57 and 3.90<y<4.32:
                k = 2
            if k<0:
                keep.append(t)
            else:
                totals[k] += len(t)
        if len(keep)!=len(items):
            if keep:g.parts[colour] = keep
            else:del g.parts[colour]
    if totals!=[2158,1074,1027]:
        raise ValueError(f'Check previous C2, C1 and C3 entrance pieces {totals}')
    for name,n in zip(sections,totals):
        g.stats[name] -= n
        assert g.stats[name]>=0


def _curtain(f,port):
    key,x,d,z,end,w,canopy,door,studs = port
    # Split the three original vertical skins around one true opening.
    shell = (130.72203,194.01765,-.001426) if key=='C2' else (127.29471,185.44934,-.004285)
    def area(a,b,y,Y,n,col):
        f.pane((a+b)/2,(y+Y)/2,n,b-a,Y-y,col)
    r = w/2
    for a,b,y,Y,n,col in ((shell[0],shell[1],1.255,33.16024,shell[2],'#dcd7c7'),
                           (z+.15,end-.15,1.2,32.5,.012,'#4c6572'),
                           (z+.15,end-.15,1.2,32.5,.122,'steel:#4c6572')):
        area(a-Z,-r,y,Y,n,col)
        area(r,b-Z,y,Y,n,col)
        area(-r,r,y,G,n,col)
        area(-r,r,HEAD,Y,n,col)
    for u in studs:
        for y,Y in ((1.1925,G-.013),(HEAD-.016,32.5075)):
            f.box(u-Z,(y+Y)/2,.175,.085,Y-y,.115,AL)
    for a,b in ((z-Z,-r),(r,end-Z)):
        f.box((a+b)/2,6.41667,.21,b-a,.35,.15,'#d7dad7')
        a,b = (a+.125,b-.076) if b<0 else (a+.076,b-.125)
        f.box((a+b)/2,6.43,.254,b-a,.117,.125,AL)


def _sky(g,f):
    # A physically separate blue sphere behind the threshold, surrounded
    # by light bands. Only the front silhouette is documented in HZ.C2.
    centre = 7.95
    depth = -2.92
    g.orb(*f.point(0,centre,depth),.674,.674,.674,'glint:#2776aa',18,10)
    for turn,tilt,r,h,t,c in ((.31,.23,1.38,.632,.062,EDGE),
                               (-.31,-.15,1.46,.645,.061,EDGE),
                               (-.04,.48,1.93,.753,.138,'#eeeee8')):
        pts = []
        n = 32
        for i in range(n):
            q = i*2*pi/n
            for a,b in ((r,h),(r-t,h-t)):
                u,v = a*cos(q),b*sin(q)
                pts.append(f.point(u*cos(turn)-v*sin(turn),centre+u*sin(turn)+v*cos(turn),
                                   depth+.854*sin(q+tilt)))
        faces = []
        for i in range(n):
            a,b = 2*i,2*((i+1)%n)
            faces.extend(((a,a+1,b),(b,a+1,b+1)))
        g.raw(pts,faces,c)
    # Broad curved returns are visible beyond the fine intersecting bands.
    for s in (-1,1):
        for i in range(12):
            def edge(j):
                t = j/12
                a = .08+t*1.772
                u = s*(.33+2.33*sin(a))
                y = centre+.916*cos(a)
                return f.point(u,y+.08,-3.96),f.point(u+s*(.28+.36*t),y-.16,-3.99)
            g.quad(*edge(i),*edge(i+1)[::-1],'#e5e6df')


def _reveal(g,f,port):
    key,x,d,z,end,w,canopy,door,studs = port
    library = key=='C2'
    r = w/2
    back = -5.66 if library else -4.93
    # The old concourse plate ends at |x|=20.7 on both sides. Meet that
    # very edge and retain the old stone surface up to the door sill.
    edge = abs(x)-20.7
    outer = r+2.35
    def slab(a,b,lo,hi,y,col):
        g.quad(f.point(a,y,lo),f.point(b,y,lo),f.point(b,y,hi),f.point(a,y,hi),col)
    slab(-outer,outer,back,edge,G,'#bac3c3' if library else '#abaeaa')
    slab(-outer,outer,back,0,HEAD,'#a7b0b0')
    for side in (-1,1):
        def line(y):
            return f.point(r*side,y,.0),f.point(outer*side,y,back)
        g.quad(*line(G),*line(HEAD)[::-1],'#8d9e9f')
    # A short view into the glazed background, not an interior floor plan.
    f.pane(0,(G+HEAD)/2,back,2*outer,HEAD-G,'#526e77' if library else '#465f6c')
    for i in range(-5,6):
        u = i*outer/5
        f.box(u,8.0,back+.076,.059,3.615,.111,'#bdc8c7')
    for y,h,col in ((G+.24,.43,'#bfc3c0'),(8.82,.184,EDGE),(9.416,.052,SILL)):
        f.box(0,y,back+.126,outer*2,h,.124,col)
    for u in (-3.72,-1.91,1.91,3.72):
        f.box(u,8.071,back+.438,.189,3.47,.249,'#ccd1cf')
    if library:
        _sky(g,f)
    else:
        for i in range(-4,5):
            f.box(.552+i*1.145,7.987,back+.095,.029,3.574,.042,'#81969b')
        f.box(0,7.304,back+.22,outer*2,.068,.041,INK)


def _doors(g,f,port):
    key,x,d,z,end,w,canopy,door,studs = port
    library = key=='C2'
    r = w/2
    n,y = .29,G+.029
    top = y+(2.67 if library else 2.72)
    # Four paired lights wide. HZ.C2 shows glass edges foreshortened to
    # either side of the clear bays. HZ.CA instead shows a flat row.
    for j in range(5):
        u = door*(j/4-.5)
        f.box(u,(y+HEAD)/2,n,.067,HEAD-y,.143,AL)
    f.box(0,top+.043,n,door+.058,.132,.175,AL)
    f.box(0,y-.008,n+.023,door+.14,.053,.374,SILL)
    for j in range(4):
        a,b = door*(j/4-.5),door*((j+1)/4-.5)
        f.pane((a+b)/2,(top+HEAD)/2,n-.027,b-a-.068,HEAD-top-.039,GLASS)
        for u,k in ((a,1),(b,-1)):
            angle = 1.27 if library else 0
            length = door/8-.072
            def pt(t,h,off=0):
                return f.point(u+k*(.042+t*cos(angle)-off*sin(angle)),h,
                               n+t*sin(angle)+off*cos(angle))
            g.quad(pt(0,y),pt(length,y),pt(length,top),pt(0,top),GLASS)
            for t in (0,length):
                g.box(*pt(t,(y+top)/2),.047,top-y,.05,AL)
            for h in (y+.068,top-.047):
                g.beam(pt(0,h),pt(length,h),.048,.086,AL)
            p = length-.100
            g.box(*pt(p,y+1.258,.108),.039,1.433,.044,'steel:#c7c7bf')
            for h in (y+.598,y+1.919):
                g.beam(pt(p,h,.009),pt(p,h,.107),.037,.038,SILL)
            if not library:
                for a0,b0,h,t,col,off in ((.018,length-.018,1.116,.135,INK,.03),
                                           (length*.37,length*.63,1.116,.033,EDGE,.036)):
                    g.quad(pt(a0,y+h-t/2,off),pt(b0,y+h-t/2,off),
                           pt(b0,y+h+t/2,off),pt(a0,y+h+t/2,off),col)
    for s in (-1,1):
        mid = (r+door/2)/2*s
        width = r-door/2
        f.pane(mid,(y+HEAD)/2,.148,width-.027,HEAD-y,GLASS)
        f.pane(mid,y+1.106,.196,width-.053,.131,INK)
        f.box(s*(r+.015),(G+HEAD)/2-.003,.865,.106,HEAD-G+.032,1.874,DARK)
        f.box(s*(r-.016),(G+HEAD)/2-.004,1.807,.119,HEAD-G+.023,.118,EDGE)
        f.box(s*(r-.052),(y+HEAD)/2,n,.076,HEAD-y,.132,AL)
        f.box(s*(r-.054),HEAD-.057,.988,.049,.111,1.637,SILL)
        for i in range(4):
            u = s*(r+(.5+i)*1.76)
            f.pane(u,7.30,.337,1.681,.124,INK)
            f.pane(u,7.30,.343,.207,.027,'#c3d4e0')
    # The old individual lettering and supports still sit above this lip.
    count = 6 if library else 5
    f.box(0,9.874,2.582,canopy,.144,.137,EDGE)
    f.box(0,9.834,.198,canopy,.145,.23,SILL)
    f.box(0,9.807,1.765,canopy-.028,.115,.137,AL)
    for j in range(count+1):
        u = canopy*(j/count-.5)
        f.box(u,9.855,1.375,.079,.132,2.35,AL)
        if j<count:
            u += canopy/(2*count)
            f.box(u,9.878,.99,canopy/count-.063,.089,1.475,'#53636b')
            if library:
                f.box(u,9.871,2.163,canopy/count-.063,.101,.685,'#67737a')
            else:
                g.quad(f.point(u-canopy/(2*count)+.038,9.872,1.81),
                       f.point(u+canopy/(2*count)-.038,9.872,1.81),
                       f.point(u+canopy/(2*count)-.038,9.872,2.539),
                       f.point(u-canopy/(2*count)+.038,9.872,2.539),'cover:#b9cbca')
    for u in (-canopy*.303,0,canopy*.303):
        f.box(u,9.755,1.784,.134,.042,.103,'#fff1cb')
    # Paired dark strips in the stone paving terminate before the terrace
    # edge. No change to the central slab, stair, banks or other entrances.
    for i in (-1,1):
        u = i*(r+.08)
        for t,h,col in ((.133,6.206,'#50626b'),(.024,6.209,'#adb7b5')):
            g.flat(x+d*3.94,Z+u,7.23,t,h,col)
    for j in range(1,7):
        g.flat(x+d*(.31+j*1.047),Z,.021,w+.071,6.201,'#a2aaab')
    if not library:
        g.flat(x+d*1.351,Z,1.556,door+.62,6.214,'#685e58')
        for j in range(1,6):
            g.flat(x+d*(.57+j*.261),Z,.022,door+.61,6.223,'#534e4d')


def _staff(g):
    # HZ.C3 places all three lines together above the short projecting lip.
    # The two old translations were on a separate box 1 m further out.
    f = _Face(g,-35.9,49.825,-1)
    for u in (-1.45,1.45):
        f.box(u,5.354,.364,.043,1.545,.051,'#8c9292')
        f.box(u,4.802,.176,.05,.057,.37,SILL)
        f.box(u,5.199,.176,.05,.057,.37,SILL)
    for title,y,width,h in (('师生服务大厅',5.843,4.315,.447),
                            ('SERVICE ENSEIGNANTS & ÉTUDIANTS',5.329,5.878,.243),
                            ('STUDENT AND STAFF SERVICES',4.937,5.206,.235)):
        f.box(0,y-h*.54-.008,.401,width-.041,.026,.052,'#879193')
        f.text(title,0,y,.478,width,h,'#eeeee8')
    # Outline and banding of the retained metal canopy, not a new door.
    f.box(0,4.251,1.307,6.49,.102,.072,EDGE)
    f.box(0,4.145,1.294,6.47,.072,.054,SILL)
    for u in (-2.39,-1.20,0,1.20,2.39):
        f.box(u,4.102,.715,.056,.086,1.117,AL)


C4_LEVELS = (4.75,10.41,14.16,17.91,21.66)
C4_OPEN = (2,5,8,11)


def _teaching(g):
    # HENN HZ.C4b. Count bays from the east (left in the photograph).
    # A narrow end light precedes 36 standard bays. The lowest glazed
    # course is about 1.5 times as tall as each of the three courses above.
    f = _Face(g,0,65.55,-1)
    a,b = 32.27,79.71
    pitch = (b-a)/36.5
    xs = [b]+[b-pitch*(i+.5) for i in range(37)]
    low,top = C4_LEVELS[0],C4_LEVELS[-1]
    for i,(x,X) in enumerate(zip(xs,xs[1:])):
        u = (x+X)/2
        w = x-X
        for j,(y,Y) in enumerate(zip(C4_LEVELS,C4_LEVELS[1:])):
            h = Y-y
            if i<12:
                col = ('#879fa7','#829da8','#7895a2','#8fa5ac')[j]
                if i in C4_OPEN:col = '#78909c'
            else:
                col = ('#496574','#546f7b','#577584','#4f6978')[(i//5+j)%4]
            f.pane(u,(y+Y)/2,.286,w,h,'courtglass:'+col)
            if i in C4_OPEN:
                # Paired short horizontal lights interrupt the pale bays.
                # Their open angle is not measurable in the frontal photo.
                lo = y+(.283 if j==0 else .253)*h
                hi = y+(.46 if j==0 else .515)*h
                f.pane(u,(lo+hi)/2,.318,w-.126,hi-lo,'#687d86')
                for v in (lo,hi):
                    f.box(u,v,.395,w-.106,.092,.148,'#43545c')
                for sign in (-1,1):
                    f.box(u+sign*(w-.145)/2,(lo+hi)/2,.379,
                          .049,hi-lo,.094,AL)
                f.box(u,lo-.062,.459,w-.107,.039,.106,'#c6cece')
        f.box(u,low+.159,.323,w-.048,.257,.032,'#465e67')
    for u in xs:
        f.box(u,(low+top)/2,.353,.081,top-low,.089,'#bac3c5')
    for v in C4_LEVELS:
        f.box((a+b)/2,v,.388,b-a+.026,.127,.091,'#c2cacc')
        if v>low:
            f.box((20.57+b)/2,v,.499,b-20.57,.117,.055,EDGE)
    for y in C4_LEVELS[1:-1]:
        f.pane((a+b)/2,y-.38,.315,b-a,.411,'#405763')
        f.box((a+b)/2,y-.62,.34,b-a,.054,.048,'#91a4ac')


def build(site):
    if site.key!='hangzhou':
        return []
    _cut(site)
    g = site.static
    _retire(g)
    for port in PORTS:
        key,x,d = port[:3]
        g.begin('hz-studyhall-'+key+'-portal')
        face = _Face(g,x,Z,d*2)
        _curtain(face,port)
        _reveal(g,face,port)
        _doors(g,face,port)
    g.begin('hz-studyhall-C3-name')
    _staff(g)
    g.begin('hz-studyhall-C4-glazing')
    _teaching(g)
    site.notes.append(dict(section='Hangzhou | south atrium entrances and court glazing',
                           evidence='evidence/observed-studyhall.json',
                           c4GlassLevels=list(C4_LEVELS),confirmedPublicDoors=[]))
    return _views()


def _views():
    def near(k,code,title,eye,target,text,fov,aspect,source,url=VR):
        return dict(id=k,code='refine-obs-studyhall-'+code,title=title,eye=eye,
                    target=target,description=text,fov=fov,aspect=aspect,
                    url=url,sourceTitle=source)
    lib = '北航招生网 · 杭州国际校园图书馆入口'
    return [
        near('C2','glass','图书馆 · 玻璃门后的蓝色球体',
             [14.37,7.86,157.49],[23.49,7.95,156.60],
             '从门外透过玻璃看，交错的白色弧线围着蓝色球体。两边的玻璃上各有一条蓝带，门框上方还留着一排窄窗。',
             44,1.33,lib),
        near('C2','canopy','图书馆 · 挑檐下的金属分格',
             [12.20,7.64,150.34],[19.08,9.39,156.38],
             '沿图书馆一侧斜看，三行馆名立在挑檐前缘。挑檐下有一排深色金属板，门扇退在两侧的灰色门框之间。',
             51,1.27,lib),
        near('C1','admin','行政中心 · 玻璃雨篷与窄门框',
             [-12.24,7.75,162.06],[-18.75,9.86,156.67],
             '隔着门厅与图书馆相对的是行政中心。雨篷外沿透光，细窄的金属框把玻璃门分成四对，蓝色横条延伸到两侧落地窗。',
             59,1.31,'北航招生网 · 杭州国际校园行政中心入口'),
        near('C3','names','教学一号楼 · 师生服务大厅门头',
             [-35.37,3.55,40.72],[-35.90,4.77,49.37],
             '从北侧望向师生服务大厅，中文、法文和英文分列三行，装在同一组细支架上，下方是金属短檐和玻璃门。',
             43,1.20,'北航招生网 · 师生服务大厅入口'),
        near('C4','lights','教学二号楼 · 东端四列窄窗',
             [62.61,11.49,44.52],[70.67,12.59,65.17],
             '靠蓝色宿舍一端，四列窄窗间隔排开，每扇窗上下有一对深色短横边。底下那一排大玻璃比上方三排高。',
             57,1.20,'HENN · 杭州国际校园教学楼北立面',C4_PHOTO),
    ]


def catalog(byid,add,ref,pose):
    for key,change,facade,limits,source,aliases in (
            ('C2','重做门厅退深、浅色竖框和分格金属挑檐，把蓝色球体与白色弧线移到玻璃门后的独立空间。',
             '图书馆面向中央大厅，三行馆名立在深色金属挑檐上。门后可看到蓝色球体和交错的白色弧线。',
             '门扇角度依据全景拍摄瞬间估计。门后只表现从外面能看到的局部，艺术装置形态、位置和背景进深未经测量。',
             ('HZ.C2',),['杭州图书馆门厅','图书馆玻璃门']),
            ('C1','把行政中心入口的透光雨篷、门扇和背景框架分层，保留南面会议中心的原入口。',
             '行政中心面向图书馆，雨篷外沿有透光玻璃，金属框内是成排的窄门扇。会议中心位于南面。',
             '门厅只表现从外部看见的门框、窄窗和背景轮廓，未复原室内格局。',
             ('HZ.CA','HZ.C1'),['杭州行政中心门厅']),
            ('C3','把原本错开一米的中外文题字移到同一排支架，分开三行文字，保留原门位和草坡。',
             '北侧有浅暖色封边和玻璃幕墙，师生服务大厅的三语题字排在短檐上方。',
             '三行题字位置根据正面全景估计，门厅相对主体的准确退距未测。',
             ('HZ.C3',),['教学一号楼师生服务大厅']),
            ('C4','依据北立面照片调整玻璃分格高度，重画东侧四列成对短横框。',
             '北面幕墙下排玻璃较高，东端浅色窗格里有四列较窄的窗框，西端以浅暖色板收边。',
             '分格按正面摄影估计。玻璃颜色随光线变化，窗扇开启角度与下部门头文字未核实。',
             ('HZ.C4','HZ.C4b'),['教学二号楼东端窄窗'])):
        row = byid[key]
        row.update(geometryUpdated=True,latestChange=change,review=facade,
                   facade=facade,limits=limits+'不表示当前开放或通行状态。')
        row['sourceIds'] = list(dict.fromkeys([*row.get('sourceIds',[]),*source]))
        row['aliases'] = list(dict.fromkeys([*row.get('aliases',[]),*aliases]))
