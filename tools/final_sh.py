"""Shahe, the library portico and western dining courts.

Only the exterior is documented. No path is inferred past basement windows.
See evidence/final-sh.json for the distinction between built photographs,
registered overhead measurements and schematic design information.
"""
from math import hypot, cos, sin, pi
import numpy as np
import shapely as sh
from shapely.geometry import box, LineString, Polygon, Point
import site_courts
from refine_sh import _Face, _glazing
from second_sh import _rail, _surface_color

LIBRARY = 'https://zwb.buaa.edu.cn/info/1190/5115.htm'
ARCHITECT = 'https://www.archiposition.com/items/4cf8a85099'
DINING = 'http://www.archina.com/index.php?a=show&g=works&id=15068&m=index'
PANORAMA = 'https://www.720yun.com/vr/b9ejzgwnvv6?s=15110358'
MAP = 'https://www.buaa.edu.cn/images/sh20261013.jpg'
PAVING = .154
LOWER = -3.293
STONE = '#dadbd5'
GLASS = ('#405869','#476573','#3e596b','#456275')
GLINT = '#96a4a3'
METAL = '#26363e'
BED = '#708844'
VERGE = '#829955'
DRIVE = [(-334.90,-436.90),(-337.92,-330.00),(-339.34,-183.60)]
# x,z,X,Z at grade. First and last west courts and southeast court
# have stair symbols on the October 2026 university plan.
WELLS = [
    (-333.05,-296.00,-316.22,-273.78),
    (-333.05,-266.65,-316.22,-245.05),
    (-333.05,-238.11,-316.22,-215.37),
    (-333.05,-204.10,-316.22,-187.72),
    (-213.90,-295.80,-198.18,-272.40),
    (-213.90,-268.65,-198.18,-245.00),
]


def _old_food(mat,t,l,h,c):
    # Keep the surveyed north roof equipment, pipework and fan grilles.
    bounds=((l[:,0]>-310.81)&(h[:,0]<-217.05)&(l[:,2]>-297.25)&
            (h[:,2]<-243.71)&(l[:,1]>.03)&(h[:,1]<18.21))
    if mat==53:
        bounds &= (l[:,1]>5.54)&(h[:,1]<7.24)
    return bounds


def _old_road(mat,t,l,h,c):
    if mat==3:
        return ((l[:,0]>-335.18)&(h[:,0]<-331.11)&(l[:,2]>-438.)&
                (h[:,2]<-192.73)&(h[:,0]-l[:,0]<.21))
    return ((l[:,0]>-341.74)&(h[:,0]<-324.65)&(l[:,2]>-437.1)&
            (h[:,2]<-192.73)&(h[:,1]<.27))


def _ground_cut(s,outline):
    # The earlier residence and research cuts may have split two triangles
    # that span several blocks. Trim their replayed parts before the source.
    g=s.static
    key=_surface_color(s,0)
    sh.prepare(outline)
    for i,t in enumerate(tuple(g.parts.get(key,()))):
        a=t.min(1)
        b=t.max(1)
        near=((a[:,0]<-198.)&(b[:,0]>-333.1)&(a[:,2]<-187.)&(b[:,2]>-297.)&
              (abs(b[:,1]+.06)<.002)&(b[:,1]-a[:,1]<.0005))
        cut=np.zeros(len(t),dtype=bool)
        for k in np.flatnonzero(near):
            p=Polygon(t[k][:,[0,2]])
            if outline.intersects(p) and outline.intersection(p).area>1.e-7:
                cut[k]=True
                g.poly(p.difference(outline),float(b[k,1]),key)
        if cut.any():
            g.parts[key][i]=t[~cut]
            g.stats[g.section]-=int(cut.sum())
    site_courts.excavate(s,outline,'sh-dining-well-cut')


def _road(s):
    g=s.static
    g.begin('sh-dining-west-street')
    s.edit({1,2,3,23},_old_road,'sh-dining-displaced-road')
    centre=LineString(DRIVE)
    foot=centre.buffer(6.80,cap_style='flat',join_style='mitre')
    road=centre.buffer(3.40,cap_style='flat',join_style='mitre')
    joint=box(-339.1,-313.65,-330.626,-306.85)
    road=road.union(joint)
    holes=sh.union_all([box(*a) for a in WELLS[:4]])
    sidewalk=foot.union(box(-338.7,-317.05,-330.647,-303.45))
    g.poly(sidewalk.difference(holes.buffer(.052,join_style='mitre')),.078,_surface_color(s,1),.079)
    g.poly(road,.108,_surface_color(s,2),.055)
    # Open both junctions. Cut the obsolete north curb only at the T-junction.
    strip=centre.buffer(3.63,cap_style='flat',join_style='mitre').difference(
        centre.buffer(3.41,cap_style='flat',join_style='mitre'))
    g.poly(strip.difference(box(-339.,-313.77,-323.,-306.73)).difference(
        box(-345.,-186.78,-330.,-179.)),.259,'#a9aaa3',.183)
    for z in (-313.77,-306.73):
        g.box(-332.55,.161,z,3.8,.204,.22,'#a9aaa3')

    def trim(mat,t,l,h,c):
        return ((l[:,0]>-470.08)&(h[:,0]<-274.52)&(l[:,2]>-186.826)&
                (h[:,2]<-186.56)&(h[:,1]<.27))
    s.edit({23},trim,'sh-dining-open-south-junction')
    for a,b in ((-470.05,-342.757),(-335.87,-274.563)):
        g.box((a+b)/2,.16,-186.695,b-a,.20,.22,_surface_color(s,23))
    for i in range(4,248,7):
        a=centre.interpolate(i)
        b=centre.interpolate(i+2.993)
        if -315.65<a.y<-304.82 or a.y>-191.:
            continue
        g.beam((a.x,.119,a.y),(b.x,.119,b.y),.136,.015,_surface_color(s,3))
    s.protect(road,'sh-dining-road',.379)
    return centre


def _round(p,r):
    return p.buffer(-r,join_style='mitre').buffer(r,quad_segs=5)


def _exterior(g,base,y,Y,elevated=False):
    """Fold thin mullions round the radiused corners of each gallery."""
    g.poly(base,Y,'#344a56',Y-y)
    corners=list(sh.orient_polygons(base).exterior.coords)
    for (x,z),(X,Z) in zip(corners,corners[1:]):
        length=hypot(X-x,Z-z)
        if length<.025:
            continue
        dx,dz=(X-x)/length,(Z-z)/length
        nx,nz=dz,-dx
        def v(u,h,d):
            return (x+dx*u+nx*d,h,z+dz*u+nz*d)
        pitch=2.055 if elevated else 1.405
        n=max(1,round(length/pitch))
        p=length/n
        tall=elevated and (abs(nz)>.87 or nx>.87)
        for k in range(n):
            a=k*p
            b=a+p
            g.quad(v(a,y+.04,.014),v(b,y+.04,.014),v(b,Y-.04,.014),
                   v(a,Y-.04,.014),GLASS[(k*3+k//7)%4])
            if tall:
                g.beam(v(a-.157,(y+Y)/2,.17),v(a+.157,(y+Y)/2,.17),.35,Y-y-.045,'#d3d6d3')
                g.quad(v(a+.175,y+.055,.066),v(a+.225,y+.055,.066),
                       v(a+.225,Y-.055,.066),v(a+.175,Y-.055,.066),METAL)
            else:
                g.beam(v(a-.051,(y+Y)/2,.059),v(a+.051,(y+Y)/2,.059),.138,Y-y-.061,METAL)
        for ratio in ((.105,.286,.508,.748,.911) if elevated else (.424,.665,.93)):
            h=y+ratio*(Y-y)
            g.quad(v(0,h-.036,.041),v(length,h-.036,.041),v(length,h+.036,.041),v(0,h+.036,.041),METAL)


def _door(g,x,z,side,width,reach,count):
    f=_Face(g,x,z,side)
    _glazing(f,width-.728,PAVING+.014,3.49,.201,count,max(2,count-4))
    for u in (-width/2+.138,width/2-.138):
        f.block(u,1.867,.296,.272,3.473,.787,'#deded8')
    f.block(0,3.833,reach*.5-.015,width+.123,.457,reach+.03,STONE)
    f.block(0,3.564,reach*.505,width+.013,.085,reach-.019,'#737c80')
    f.block(0,3.521,reach-.126,width-.354,.051,.069,'#e9e4d0')
    f.block(0,3.937,reach+.018,width+.092,.031,.039,'#b0b6b1')
    for u in np.linspace(-width/2+.235,width/2-.235,count+1):
        f.block(u,3.514,reach*.534,.039,.047,reach*.871,'#acb0a9')


def _dining(s):
    """Retain the existing northern plant layout on the rebuilt roof."""
    g=s.static
    g.begin('sh-west-dining-building')
    s.edit({13,33,34,35,36,37,40,41,53},_old_food,'sh-dining-turned-terrace')
    north,turn,south=-296.84,-286.32,-244.19
    west,east=-312.01,-230.75
    ext=Polygon([(west,north),(-257.31,north),(-257.31,turn),(-241.55,turn),
                 (-241.55,north),(-218.81,north),(-218.81,south-.57),(west,south-.57)])
    roofline=Polygon([(west,north),(-257.31,north),(-257.31,turn),
                      (east,turn),(east,south),(west,south)])
    cap=_round(roofline,1.87)
    base=_round(ext.buffer(-.413,join_style='mitre').difference(
        box(-316.,-290.,-309.68,-241.)),1.698)
    body=_round(roofline.buffer(-2.015,join_style='mitre'),1.767)
    # The narrow, white north-west stair enclosure is visible in both
    # elevated and pedestrian views. It is distinct from the glazed return.
    tower=_round(box(-312.687,-296.73,-307.31,-288.81),1.067)
    _exterior(g,base,.073,5.386)
    _exterior(g,body,5.395,8.834)
    g.poly(tower,16.216,'#dbdcd8',16.122)
    f=_Face(g,-312.687,-292.77,'west')
    for i in range(1,8):
        f.pane(-3.43+i*.826,8.25,.021,.019,15.817,'#aeb4b3')
    for i in range(1,13):
        f.pane(0,.052+i*1.232,.026,5.827,.019,'#bcc3c2')
    # Projecting floor over the west doors and around the long south facade.
    recess=box(-313.03,-297.04,-305.45,-285.91)
    edge=cap.difference(recess)
    g.poly(edge,9.181,'#e2e1da',.332)
    g.poly(edge,8.847,'#b9bcb6')
    g.poly(edge.buffer(-.038),9.241,'#a6acaa',.069)
    sky=_round(box(-292.05,-265.65,-276.58,-259.04),.482)
    upper=_round(roofline.buffer(-.691,join_style='mitre').difference(
        box(-314.,-299.,-306.11,-286.46)),1.335)
    _exterior(g,upper.difference(sky),9.188,15.789,True)
    g.poly(cap.difference(sky),16.338,'#d1d0c7',.475)
    g.poly(cap.difference(sky),15.865,'#c5c7bf')
    g.poly(upper.buffer(-.023).difference(sky.buffer(.044)),15.885,'#989e9c',.103)
    g.poly(cap.buffer(.034).difference(cap.buffer(-.247)),16.557,STONE,.278)
    g.poly(sky.buffer(.228).difference(sky.buffer(-.037)),16.648,STONE,.351)
    # The photographed roof opening is a dark recess. Its lower end is
    # not a public access point. Use a light well with inner glazing.
    g.poly(sky,9.255,'#868f90')
    for a,b in ((-265.633,1),(-259.057,-1)):
        for i in range(12):
            x=-291.54+i*1.267
            g.box(x,12.815,a+b*.038,.053,6.848,.087,'#788788')
        for y in (10.74,12.82,14.81):
            g.box(-284.315,y,a+b*.048,14.83,.064,.072,'#9aa8a9')
    # Shaded roof racks at the east end are separated from the main
    # group by the unoccupied strip visible on the winter image.
    for z in (-266.73,-264.601,-262.472):
        g.box(-246.066,16.503,z,14.81,.324,1.223,'#9d9f97')
        for i in range(14):
            x=-252.921+i*1.049
            g.beam((x,17.116,z-.602),(x,16.693,z+.637),.966,.081,'#58686b')
    # The low terrace runs N-S on the EAST side. Keep the area in front
    # of the white parapet free from roof plant and intrusive trees.
    apron=_round(ext,1.78).difference(box(-314.,-298.14,-232.24,-241.))
    g.poly(apron,5.612,'#bebcb2',.295)
    g.poly(apron,5.314,'#a4a7a2')
    g.poly(apron.buffer(-.632).intersection(box(-229.71,-296.,-219.36,-245.)),
           5.647,'#ad8161',.041)
    for z in np.arange(-294.,-247.,1.764):
        g.flat(-224.621,z,9.878,.034,5.661,'#876b5b')
    for x,a,b in [(-220.027,-294.427,-247.077),(-229.553,-282.137,-249.675)]:
        g.box(x,5.887,(a+b)/2,.912,.483,b-a,STONE)
        g.box(x,6.191,(a+b)/2,.693,.173,b-a-.308,BED)
    _rail(g,(-219.081,-294.847),(-219.081,-246.831),5.61,1.015,2.2)
    for z in (-245.273,-296.38):
        _rail(g,(-231.941,z),(-220.612,z),5.61,1.015,2.2)
    _door(g,-309.68,-270.236,'west',17.041,4.327,16)
    _door(g,-245.212,-245.173,'south',8.822,1.455,8)
    s.protect(ext.union(roofline).union(tower),'sh-dining-hall',.165)
    s.protect(box(-335.511,-273.53,-309.51,-266.88),'sh-dining-west-entry')


def _stair(g,x,z,sign,width):
    # One outdoor flight. No simulated door or tunnel behind the court.
    n=22
    rise=(PAVING-LOWER)/n
    run=.33
    for i in range(n-1):
        y=PAVING-(i+1)*rise
        zz=z+sign*(.014+run*(i+.5))
        g.box(x,y-.109,zz,width,.218,run,'#bdbeb7')
        g.flat(x,zz+sign*.123,width-.096,.061,y+.009,'#e3e3dc')
    end=z+sign*n*run
    g.beam((x,PAVING-.258,z),(x,LOWER-.258,end),width-.115,.215,'#8b9694')
    for side in (-1,1):
        X=x+side*(width/2-.057)
        g.beam((X,PAVING-.027,z),(X,LOWER-.027,end),.104,.357,'#adb2af')
        g.pipe((X,PAVING+.983,z),(X,LOWER+.983,end),.044,'#7e8986')
        for i in range(5):
            u=i/4
            zz=z+(end-z)*u
            y=PAVING+(LOWER-PAVING)*u
            g.post(X,zz,y-.056,y+.985,.031,'#818a89',6)


def _garden_below(s,i,rect):
    g=s.static
    x,z,X,Z=rect
    width=X-x
    length=Z-z
    half=(z+Z)/2
    left=(x+X)/2
    floor=box(*rect)
    g.poly(floor,LOWER,'#bdc2bf')
    # Four separate exterior walls. Winter aerial views do not establish
    # whether adjacent lower interiors are connected.
    g.poly(floor.buffer(.15,join_style='mitre').difference(floor),PAVING-.117,'#bfc3bc',PAVING-LOWER-.073)
    for edge in (x,X):
        _rail(g,(edge,z+.065),(edge,Z-.065),PAVING,1.103,1.933)
    stair={0:(x+3.206,z,1,2.634),3:(x+6.142,Z,-1,4.372),5:(X-2.145,z,1,2.888)}.get(i)
    for edge in (z,Z):
        if stair and abs(edge-stair[1])<.01:
            xc,_,sign,span=stair
            _rail(g,(x+.027,edge),(xc-span/2,edge),PAVING)
            _rail(g,(xc+span/2,edge),(X-.027,edge),PAVING)
            _stair(g,*stair)
        else:
            _rail(g,(x+.027,edge),(X-.027,edge),PAVING)
    # The vertical opening faces the hall, the outer wall supports planting.
    face=_Face(g,X-.016 if i<4 else x+.016,half,'west' if i<4 else 'east')
    n=max(5,round((length-1.21)/1.754))
    pitch=(length-1.21)/n
    face.pane(0,-1.717,.018,n*pitch+.016,2.692,'#455050')
    for k in range(n):
        u=(k+.5-n/2)*pitch
        face.pane(u,-1.684,.048,pitch-.135,2.486,('#667c80','#67777b','#536b70')[k%3])
        face.pane(u,-.983,.065,pitch-.116,.052,'#28393d')
        if k%4==0:
            face.block(u-pitch/2,-1.655,.139,.259,3.304,.338,'#c7c9c6')
    inner=box(x+.179,z+.238,X-.179,Z-.238)
    sign=1 if i<4 else -1
    a=x if sign==1 else X
    p=Polygon([(a,half-length/2),(a+width*.69*sign,half-length/2),
               (a+width*.31*sign,half-.123*length),(a+width*.247*sign,half+.107*length),
               (a+width*.48*sign,Z),(a,Z)])
    if stair:
        mid,front,sgn,span=stair
        p=p.difference(box(mid-span/2-.91,min(front,front+sgn*10.62),
                           mid+span/2+.91,max(front,front+sgn*10.62)))
    bed=_round(p.intersection(inner),.442)
    g.poly(bed,LOWER+.239,'#929d8f',.253)
    g.poly(bed.buffer(-.067),LOWER+.32,'#799151',.106)
    for j in range(8):
        pt=bed.boundary.interpolate(.04+j*.117,normalized=True)
        if bed.is_empty or not pt or pt.is_empty:
            continue
        s.place('Privet',pt.x,LOWER+.289,pt.y,angle=1.371*j,scale=1.088+.114*(j%3))
    s.rooms.append([x,z,X,Z,LOWER])


def _pocket(s,verts,trees,bench=None):
    # Landscape drawings have stepped polygonal groups with rounded corners
    # and two short concave seating alcoves facing the paved forecourt.
    g=s.static
    area=Polygon(verts)
    if bench:
        bx,bz,angle=bench
        area=area.difference(Point(bx,bz).buffer(4.147,quad_segs=8))
        g.arc(bx,bz,4.251,PAVING+.869,.353,'#c7c6bc',angle-1.13,angle+1.13,16)
        g.arc(bx,bz,3.824,PAVING+.474,.548,'#947359',angle-1.078,angle+1.078,15)
        for a,b in [(4.089,.857),(3.612,.421)]:
            for j in range(16):
                u=angle-1.13+2.26*j/16
                v=u+2.26/16
                X,Z=bx+a*cos(u),bz+a*sin(u)
                X2,Z2=bx+a*cos(v),bz+a*sin(v)
                g.quad((X,PAVING,Z),(X2,PAVING,Z2),(X2,PAVING+b,Z2),(X,PAVING+b,Z),'#afb4ac')
    island=area.buffer(-1.11,join_style='mitre').buffer(1.11,quad_segs=4)
    g.poly(island,PAVING+.077,'#a4af9f',.092)
    g.poly(island.buffer(-.096),PAVING+.108,VERGE,.046)
    for j,(x,z) in enumerate(trees):
        s.place('Braced sapling',x,PAVING+.076,z,angle=.312*j,scale=1.384+.362*(j%3))
        p=Point(x,z).buffer(2.261+.37*(j%3),quad_segs=3)
        g.poly(island.intersection(p),PAVING+.151+j*.011,'#738842')
        for k in range(4):
            s.place('Privet',x+.854*cos(k*1.57),PAVING+.109,z+.839*sin(k*1.57),k,1.627)


def _forecourt(s):
    g=s.static
    g.begin('sh-dining-courts')
    holes=sh.union_all([box(*b) for b in WELLS])
    _ground_cut(s,holes.buffer(.008,join_style='mitre'))
    site_courts.asset_plants(s)
    # The diagonal street is outside the south-east edge of the garden.
    grade=Polygon([(-334.497,-304.492),(-186.913,-304.492),(-185.67,-243.12),
                   (-222.79,-221.98),(-257.174,-187.234),(-334.997,-187.234)])
    g.poly(grade.difference(holes),PAVING,'#bdbfba',.117)
    s.protect(holes,'sh-dining-six-courts',.863)
    for i,bounds in enumerate(WELLS):
        _garden_below(s,i,bounds)
    g.begin('sh-west-dining-gardens')
    _pocket(s,[(-313.89,-239.56),(-295.31,-239.56),(-289.87,-227.262),(-302.433,-215.741),
               (-312.881,-213.46),(-315.418,-217.468),(-309.412,-222.187)],
            [(-304.72,-234.31),(-298.81,-224.93)],(-309.421,-221.881,.615))
    _pocket(s,[(-288.181,-239.613),(-269.421,-239.613),(-266.524,-226.941),
               (-272.48,-221.817),(-282.862,-224.981)],
            [(-273.794,-228.787),(-282.362,-234.664)])
    _pocket(s,[(-313.424,-201.592),(-306.981,-210.588),(-300.914,-206.713),(-290.762,-209.468),
               (-296.783,-214.669),(-284.672,-220.881),(-256.568,-205.287),
               (-272.814,-188.823),(-290.451,-188.863),(-294.135,-194.131),(-307.478,-194.352)],
            [(-305.511,-201.516),(-281.44,-205.33),(-273.55,-199.25),(-287.34,-194.76)],
            (-295.581,-205.279,1.156))
    _pocket(s,[(-247.941,-228.644),(-225.172,-241.552),(-215.792,-233.854),
               (-238.991,-221.526),(-246.486,-222.009)],
            [(-241.974,-226.757),(-228.34,-234.39)])
    _pocket(s,[(-195.969,-295.113),(-188.761,-295.113),(-186.718,-263.597),
               (-192.361,-267.535),(-195.776,-278.799)],[(-191.248,-289.748),(-191.67,-278.404)])
    for x,z in [(-313.321,-226.803),(-288.141,-215.791),(-286.442,-229.152),
                (-261.583,-219.899),(-248.633,-228.824),(-224.591,-243.074),(-210.817,-241.931)]:
        s.place('Garden disc lights',x,PAVING,z,scale=.986)
    # Keep the planted pockets, but clear tree trunks off the front entries.
    s.protect(box(-260.14,-245.708,-241.183,-232.466),'sh-dining-south-entry')
    s.protect(box(-314.184,-296.407,-311.344,-245.684),'sh-dining-return')


def _old_entrances(mat,t,l,h,c):
    if mat==3:
        # Centreline paint conflicting with two crossings and the yellow box.
        return ((abs(c[:,0]+80.75)<.088)&
                (((l[:,2]>-76.76)&(h[:,2]<-73.74))|
                 ((l[:,2]>-48.76)&(h[:,2]<-31.74))|
                 ((l[:,2]>-6.76)&(h[:,2]<-3.74))))
    if mat==23:
        return ((l[:,0]>-77.771)&(h[:,0]<-77.539)&(l[:,2]>-106.26)&
                (h[:,2]<46.76)&(h[:,1]<.27))
    # Only the added header, nine little uprights, and handles. Retain
    # all full-height curtain-wall mullions and the original lower closure.
    glass=((l[:,0]>-89.102)&(h[:,0]<-88.21)&(l[:,2]>-44.735)&
           (h[:,2]<-35.173)&(l[:,1]>.301)&(h[:,1]<4.57)&
           ((l[:,0]>-88.966)|(l[:,1]>4.31)))
    step=((l[:,0]>-18.207)&(h[:,0]<8.207)&(l[:,2]>-161.283)&
          (h[:,2]<-159.122)&(l[:,1]>1.191)&(h[:,1]<1.526))
    return glass|step


def _main_entrance(s):
    """Continue the four short entrance steps to the door sill."""
    g=s.static
    g.begin('sh-main-front-platform')
    s.edit({3,23,53},_old_entrances,'sh-main-old-steps-and-central-applique')
    # Original walking surface at y=1.297 m. In the source GLB the first
    # tread was separated from it by 1 mm, and the short strip beyond the
    # last tread dropped to ground level before reaching the entrance.
    a,b=-18.199,8.199
    y0=1.297
    for i in range(4):
        z=-159.124-.54*i
        top=y0+.0645
        back=z-.54 if i<3 else -162.143
        g.tile((a,back,b,z),top,'#b6ada2')
        g.quad((a,y0,z),(b,y0,z),(b,top,z),(a,top,z),'#938d84')
        g.flat(-5.,z-.065,26.286,.051,top+.011,'#dcd7c9')
        for side in (a,b):
            g.quad((side,1.287,back),(side,1.287,z),(side,top,z),(side,top,back),'#a9a394')
        y0=top
    # The photo resolves a continuous band across all three entrance groups
    # and the fixed glass between them. Retain the existing dark mullions.
    for x in (-12.203,2.203):
        f=_Face(g,x,-161.816,'south')
        f.pane(0,2.557,.023,4.451,.093,'#415c70')
        f.pane(0,2.586,.033,4.412,.016,'#a9bac0')
    for x,width in [(-16.13,4.42),(-5.,9.58),(6.13,4.42)]:
        f=_Face(g,x,-161.724,'south')
        f.pane(0,6.317,.015,width-.253,.027,'#747f84')
        f.block(0,1.568,.022,width-.309,.046,.211,'#8b9192')


def _east_c(s):
    # As seen from the roof of the north building, a continuous grass strip
    # lies in front of the blue central bay. In both wide, dark outer bays
    # a paved strip reaches the roadway, aligned with a crossing.
    g=s.static
    g.begin('sh-main-c-east')
    z1,z2=-75.58,-4.64
    for z,Z in ((-90.867,z1-2.317),(z1+2.317,z2-2.324),(z2+2.324,2.961)):
        g.box(-86.399,.074,(z+Z)/2,5.17,.18,Z-z,'#758850')
        g.box(-83.819,.177,(z+Z)/2,.144,.134,Z-z-.036,'#b0aca0')
    for z in (z1,z2):
        f=_Face(g,-89.129,z,'east')
        _glazing(f,4.033,.268,4.364,.145,4,2)
        f.pane(0,8.611,.151,4.176,8.191,'#314957')
        f.pane(0,8.615,.169,.065,8.2,'#25343e')
        for h in (4.538,7.353,10.982):
            f.pane(0,h,.185,4.178,.077,'#253840')
        # Low threshold, then a shallow descent towards the edge of the road.
        f.block(0,.162,.547,4.444,.21,1.267,'#93938b')
        f.beam((0,.215,1.167),(0,.083,5.396),4.459,.096,'#a6a7a0')
        for i in range(7):
            x=-83.197+i*.82
            g.flat(x,z,.424,3.465,.126,'#dedfce')
        g.flat(-76.093,z,3.372,4.275,.122,'#b69f92')
        s.protect(box(-89.14,z-2.336,-74.189,z+2.336),'sh-c-east-door')
    curb=_surface_color(s,23)
    for z,Z in ((-106.25,z1-2.231),(z1+2.231,z2-2.231),(z2+2.231,46.75)):
        g.box(-77.655,.16,(z+Z)/2,.22,.2,Z-z,curb)
    # Yellow no-stopping box visible in both the aerial and roof views.
    x,X,z,Z=-83.384,-78.116,-48.926,-32.011
    g.border((x+X)/2,(z+Z)/2,X-x,Z-z,.124,.108,'#d8bb62')
    g.stroke(x,z,X,Z,.132,.114,'#d8bb62')
    g.stroke(X,z,x,Z,.141,.114,'#d8bb62')
    s.protect(box(-89.04,-90.81,-83.75,2.919),'sh-c-east-lawn')


def _old_library(mat,t,l,h,c):
    if mat==55:
        return ((l[:,0]>85.6)&(h[:,0]<143.92)&(l[:,2]>16.2)&
                (h[:,2]<18.94)&(h[:,1]<1.2))
    return ((l[:,0]>96.71)&(h[:,0]<134.30)&(l[:,2]>19.575)&
            (h[:,2]<21.45)&(h[:,1]<.47))


def _library(s):
    g=s.static
    g.begin('sh-library-south-steps')
    s.edit({53,55},_old_library,'sh-library-four-treads-and-old-beds')
    cx=115.368
    top=1.338
    landing=.768
    g.box(114.806,.883,11.571,58.612,.91,9.692,'#cacac2')
    # Connect the raised portico to the existing west return.
    g.beam((77.328,.519,11.326),(85.51,1.271,11.326),8.953,.131,'#cbccc4')
    for x in np.arange(86.033,143.954,1.396):
        g.flat(x,11.574,.017,9.633,top+.009,'#b5b4af')
    for z in np.arange(7.317,16.343,1.377):
        g.flat(114.803,z,58.521,.021,top+.014,'#bdbcb4')
    for start,y,pitch,width in ((16.417,top,.428,25.136),(19.744,landing,.439,41.893)):
        for i in range(5):
            Y=y-i*.114
            z=start+(i+.5)*pitch
            w=width+.258*i
            g.box(cx,Y-.131,z,w,.262,pitch,'#c1c3c2')
            g.flat(cx,z+pitch*.331,w-.039,.063,Y+.012,'#ecece6')
            f=_Face(g,cx,z+pitch*.5,'south')
            f.pane(0,Y-.069,.007,w-.064,.073,'#a6acae')
            for x in (-1,1):
                g.box(cx+x*(w*.5+.109),Y-.059,z,.227,.312,pitch+.001,'#deded8')
    g.box(cx,.571,19.1505,42.361,.394,1.187,'#cecfc9')
    for x,X in [(85.732,102.167),(128.556,143.782)]:
        g.box((x+X)/2,1.012,17.573,X-x,1.083,2.344,'#ced0cb')
        g.box((x+X)/2,1.606,17.556,X-x-.423,.15,1.928,'#687940')
        for i in range(8):
            q=x+.399+(X-x-.792)*(i+.5)/8
            g.orb(q,1.707,17.582,(X-x)/14,.209+.052*(i%3),.868,
                  ('#758548','#89944e','#6d803e')[i%3],7,3)
    # A central set of glass leaves between the retained round piers.
    portal=_Face(g,114.80,7.075,'south')
    _glazing(portal,5.019,top,4.843,.112,4,4)
    portal.block(0,4.724,.159,5.361,.174,.403,'#29343a')
    # The two existing trees flank a third trunk in line with the raised
    # three-dimensional silver lettering, which is not a wall inscription.
    g.begin('sh-library-west-title-garden')
    site_courts.asset_plants(s)
    s.place('Braced sapling',69.205,.717,-34.85,angle=.333,scale=1.087)
    for k,z in enumerate((-38.5,-34.85,-31.20)):
        x=69.205 if k==1 else 68.93
        g.disk(x,z,.451,.713,'#5c553b',14)
        g.arc(x,z,.477,.734,.059,'#556857',n=16)
        if k!=1:
            for a in (.344,2.438,4.532):
                g.pipe((x+.696*cos(a),.686,z+.696*sin(a)),(x,2.193,z),.023,'#77624e',5)


def build(s):
    _road(s)
    _dining(s)
    _forecourt(s)
    _library(s)
    _main_entrance(s)
    _east_c(s)
    return [
        dict(id='JK201-E',code='refine-sh-main-ab',title='主楼门厅前的平台',
             description='两道斜向石墙之间是后退的玻璃门厅。中央与两侧门组之间有固定玻璃，门前短阶上接通长平台。',
             eye=[-3.623,2.963,-145.242],target=[-5.,3.235,-161.835],fov=49,
             url='https://commons.wikimedia.org/wiki/File:Main_building_of_Beihang_University_Shahe_Campus.jpg'),
        dict(id='JK201-W',code='refine-sh-main-c',title='C 座东立面与过街线',
             description='C 座面向天空之镜，通高蓝玻璃前是一段草带。南北两段宽开口外可见短路和过街线，门扇细节按比例补绘。',
             eye=[-69.61,3.697,-65.843],target=[-89.002,3.647,-75.58],
             fov=51,url=PANORAMA),
        dict(id='ST202',code='refine-sh-dining-west',title='西门与下沉庭院',
             description='从西侧两处下沉庭院之间走向白色雨篷。北端是圆角实墙，玻璃幕墙和上部挑檐向南延伸。',
             eye=[-334.617,2.269,-270.214],target=[-309.913,2.239,-270.216],
             fov=48,url=PANORAMA),
        dict(id='ST202',code='refine-sh-dining-east',title='东露台与两侧院落',
             description='低露台沿食堂东面南北伸展。西侧四处、东侧两处下沉庭院在地面分开，院深和绿化按影像估计。',
             eye=[-170.23,53.85,-197.74],target=[-260.523,4.713,-264.884],
             fov=50,url=DINING),
        dict(id='ST202',code='refine-sh-dining-court',title='西侧下沉庭院',
             description='临西路的四处院落中，最南端一处在校图上标有楼梯。这里只有露天部分，地下内部的连接关系未核实。',
             eye=[-331.493,3.86,-204.469],target=[-326.908,-1.456,-193.824],
             fov=53,url=MAP),
        dict(id='ST202',code='refine-sh-dining-garden',title='南广场与弧形坐凳',
             description='铺石步道绕过几组绿岛，在南侧玻璃门前汇合。坐凳收进绿地边缘，西侧可看到成排的采光院。',
             eye=[-304.534,5.492,-207.483],target=[-274.128,3.291,-240.196],
             fov=53,url=DINING),
        dict(id='JK217',code='refine-sh-library-south',title='南门两段台阶',
             description='下段石阶比上段宽，平台两旁是低矮的绿篱。穿过圆柱门廊可见玻璃门厅，题名石位于东侧草坪。',
             eye=[123.515,3.314,32.58],target=[117.598,2.657,15.105],fov=53,url=LIBRARY),
        dict(id='JK217',code='refine-sh-library-west',title='西廊前的金属馆名',
             description='面向天空之镜的西入口，三枚银色立体字单独置于草坪上，后方三株小树与柱廊相衬。',
             eye=[58.853,2.618,-35.884],target=[66.755,1.412,-34.858],
             fov=43,url=ARCHITECT),
    ]
