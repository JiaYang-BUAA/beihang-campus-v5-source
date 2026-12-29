"""Xueyuan's two memorials, quiet gardens and the public paths east of the Main Building.

The 2022 account explicitly separates photographs from design views. Use the built
sections for the new plinth, canopy and tree seating, and the plan for approximate
locations. Coordinates are local to the three-dimensional model.
"""
from math import pi, sin, cos, hypot
import numpy as np
import shapely as sh
from shapely.geometry import Point, Polygon, LineString, box
from sitekit import ROOT, read, smooth

REC = read(ROOT/'evidence/field-axis.json')
BUILT = REC['sources']['built']['url']
PLAN = REC['sources']['plan']['url']
A = (387.71, -236.25)
B = (388.19, -324.30)
AX = -279.6
STONE = '#d3d0c4'
DARK = '#59615e'


def _strip(site):
    # Only the old inset path strips and the three individual rectangles
    # beneath the aircraft are exchanged. The plane and its stem stay intact.
    counts = {8:0, 59:0}
    def test(m,t,l,h,c):
        if m == 8:
            take = ((l[:,0]>394)&(h[:,0]<506)&(l[:,2]>-350)&(h[:,2]<-206)
                    &(abs(c[:,2]+279.6)>19)&(l[:,1]>.26)&(h[:,1]<.48))
        else:
            take = ((l[:,0]>385.3)&(h[:,0]<390.1)&(l[:,2]>-238.5)&(h[:,2]<-234.02)
                    &(h[:,1]<.76)&(l[:,1]>.26))
        counts[m] += int(take.sum())
        return take
    site.edit(set(counts), test, 'field-axis | old loop strips and plane pedestal only')
    assert counts == {8:3552,59:38}, counts


def _turn(g,x,z,profile,k=64):
    """A section revolved once. Front faces of a rising profile point outwards."""
    edges = np.arange(k)*2*pi/k
    prev = None
    for r,y,color in profile:
        ring = [(x+r*cos(a),y,z+r*sin(a)) for a in edges]
        if prev:
            for j in range(k):
                g.quad(prev[j-1],ring[j-1],ring[j],prev[j],color)
        prev=ring


def _rim(g,x,z,r,y,h,w,mat,lo=0,hi=2*pi,k=48):
    angles=np.linspace(lo,hi,k+1)
    for j,(a,b) in enumerate(zip(angles,angles[1:])):
        def pt(t,dr=0,dy=0):
            return (x+(r+dr)*cos(t),y+dy,z+(r+dr)*sin(t))
        g.quad(pt(a),pt(a,0,h),pt(b,0,h),pt(b),mat)
        g.quad(pt(b,-w),pt(b,-w,h),pt(a,-w,h),pt(a,-w),mat)
        g.quad(pt(a,-w,h),pt(b,-w,h),pt(b,0,h),pt(a,0,h),mat)
        if hi-lo<2*pi-.00001:
            if j==0:g.quad(pt(a),pt(a,-w),pt(a,-w,h),pt(a,0,h),mat)
            if j==k-1:g.quad(pt(b,-w),pt(b),pt(b,0,h),pt(b,-w,h),mat)


def _stone_base(g,x,z,north):
    top = .936 if north else .758
    outer = 2.986 if north else 2.804
    dark='#6c6c62'
    g.disk(x,z,outer+.415,.345,dark,72)
    _turn(g,x,z,[(outer-.44,.323,''),(outer-.427,.405,'#686659'),
                 (outer-.199,top-.212,'#a9a69a'),(outer-.027,top-.143,'#c1bcb0'),
                 (outer,top-.113,'#8a857b'),(outer,top-.019,'#d0cbbf'),
                 (outer-.027,top,STONE)],72)
    g.arc(x,z,outer-.16,top,.266,'#d5d0c1',n=72)
    g.disk(x,z,outer-.283,top-.013,'#79786b',72)
    g.arc(x,z,outer-.302,top-.004,.035,'#a6a298',n=72)
    for q in np.arange(18)*pi/9:
        a=outer-.29
        g.stroke(x+a*cos(q),z+a*sin(q),x+(outer-.027)*cos(q),z+(outer-.027)*sin(q),
                 top+.004,.011,'#817c70')
    return top


def _fold(g):
    # The front photo gives a 439-pixel plinth, a 241-pixel frame
    # and a 147-pixel ridge above the V. The back is not photographed.
    x,z=B
    g.begin('Beijing 2 | central ridge, cut underside and tubular stand')
    y=_stone_base(g,x,z,True)
    angle=.419
    def p(u,h,v=0):
        return (x+u*cos(angle)-v*sin(angle),y+h,z+u*sin(angle)+v*cos(angle))
    frame='steel:#959994'
    trim='steel:#bfc1ba'
    # The rear leg and braces are visible through the triangular opening.
    legs=[(-.05,-1.608),(-.05,1.608),(-1.486,0)]
    for j,(u,v) in enumerate(legs):
        a,b=legs[j-1]
        g.box(*p(u,.014,v),.24,.054,.24,'steel:#6b6b63')
        g.pipe(p(u,.028,v),p(u,1.094,v),.042,trim,10)
        g.pipe(p(u,1.063,v),p(u,1.198,v),.057,'steel:#a8aba7',9)
        g.orb(*p(u,1.196,v),.039,.096,.042,'#d0d3cf',7,4)
        g.beam(p(u,.091,v),p(a,.091,b),.078,.089,'steel:#797e78')
        g.beam(p(u,.903,v),p(a,.903,b),.067,.084,trim)
        g.beam(p(u,.122,v),p((a+u)*.5,.896,(b+v)*.5),.061,.06,frame)
        g.beam(p((a+u)*.5,.896,(b+v)*.5),p(a,.122,b),.061,.06,frame)
        if j<2:
            s=np.sign(v)
            g.box(*p(u,.181,v+s*.128),.12,.113,.164,'steel:#4c524e')
            g.box(*p(u,.24,v+s*.128),.085,.015,.125,'#e5e1ce')
    g.pipe(p(-.05,.076,0),p(-.05,1.025,0),.039,trim,8)
    g.pipe(p(-.05,.09,0),p(-1.486,.09,0),.042,frame,7)
    g.beam(p(-.05,.895,0),p(-1.486,.895,0),.058,.053,frame)
    # Four visible folds meet at one apex. Actual photographed outline has
    # projecting tips below the upper rail, not a solid triangular prism.
    apex=p(-.504,3.969,0)
    ridge=p(.286,1.999,0)
    rear=p(-1.476,.941,0)
    for side in (-1,1):
        wing=p(-.15,.171,side*1.463)
        inset=p(-.938,1.625,side*.488)
        panels=[(apex,ridge,wing,'#f1f0e5' if side<0 else '#e5e6df'),
                (apex,wing,inset,'#d8d9d1'),(apex,inset,rear,'#c3c6c1'),
                (ridge,inset,wing,'#a8aba6'),(ridge,rear,inset,'#b2b4a9')]
        for a,b,c,col in panels:g.raw([a,b,c],[[0,1,2] if side<0 else [2,1,0]],col)
        g.pipe(apex,wing,.014,'steel:#eeece4',6)
        g.pipe(wing,ridge,.011,'steel:#d9dad4',6)
        g.pipe(p(-.15,.091,side*1.42),wing,.042,frame,6)
    g.pipe(apex,ridge,.0092,'steel:#d9d6c5',7)
    g.pipe(p(-1.476,.862,0),rear,.056,trim,8)


def _plane(g):
    g.begin('Beijing 1 | renew the plinth, keep the plane')
    x,z=A
    y=_stone_base(g,x,z,False)
    # Recessed surface projectors around the pedestal, no lighting animation.
    for i in range(5):
        a=i*2*pi/5-.48
        u=x+2.21*cos(a);v=z+2.21*sin(a)
        g.post(u,v,y-.032,y+.009,.11,'steel:#555b5b',9)
        g.disk(u,v,.073,y+.014,'#bbb995',9)


def _bench(g,x,z,r,start,end,paths):
    # Narrow joints between adjacent stone lengths.
    count=max(3,round((end-start)*r/1.56))
    for a,b in zip(np.linspace(start,end,count+1)[:-1],np.linspace(start,end,count+1)[1:]):
        arc=LineString([(x+(r-.27)*cos(q),z+(r-.27)*sin(q))for q in np.linspace(a,b,7)])
        if paths.distance(arc)<.348:continue
        _rim(g,x,z,r-.044,.305,.104,.45,'#777771',a+.0012,b-.0012,5)
        _rim(g,x,z,r,.407,.387,.54,'stone:#caccc3',a+.0013,b-.0013,5)


def _picnic(g):
    # Fixed slatted bench and trestle under one table.
    for j in range(7):
        g.box(0,.772,(j-3)*.103,1.895,.049,.095,'#8d6440' if j%2 else '#896142')
    for x in (-.68,.68):
        g.box(x,.686,0,.119,.124,.731,'#5f4932')
        g.box(x,.334,0,.109,.094,1.756,'#6b5036')
        for sign in (-1,1):
            g.beam((x,.02,sign*.731),(x,.71,sign*.173),.097,.097,'#665038')
    for sign in (-1,1):
        for j in (-1,0,1):
            g.box(0,.418,sign*.741+j*.106,1.91,.064,.101,'#96724e')
    g.box(0,.318,0,1.482,.111,.105,'#5b4635')


def _deck(s):
    # Timber platform and white side colonnade on the eastern edge of the garden.
    g=s.static
    s.kit('Quiet garden picnic table',_picnic)
    for side in (-1,1):
        g.begin('Quiet garden | open colonnade and timber platform')
        z=AX+side*43.28
        x=481.28
        opening=box(x-.794,z-.859,x+.794,z+.859)
        wood=box(x-5.255,z-9.99,x+5.255,z+9.99)
        g.poly(wood.difference(opening),.391,'#73583f',.228)
        for j in range(59):
            v=z+(j-29)*.338
            for a,b in ([(-5.255,-.794),(.794,5.255)]if abs(j)<=2 else [(-5.255,5.255)]):
                g.box(x+(a+b)/2,.408,v,b-a,.047,.329,
                      ['#987657','#987357','#937050','#966d4c'][j%4])
        g.border(x,z,1.641,1.735,.439,.068,'steel:#585449')
        g.poly(opening,.29,'#6e5a45',.25)
        s.place('Way tree',x,.276,z,.598,1.91)
        for j in (-1,1):
            for k in (-3,-2,-1,0,1,2,3):
                g.box(x+.194*k,.39,z+j*.642,.162,.044,.369,'steel:#635e4d')
        for j in (-1,1):
            s.place('Quiet garden picnic table',x-1.29,.431,z+j*5.687,.0,1.12)
            s.place('Quiet garden picnic table',x+1.785,.431,z+j*5.687,0.,1.12)
        for sgn in (-1,1):
            g.box(x,.367,z+sgn*10.034,10.53,.113,.116,'#906d49')
        cx=489.411
        g.box(cx,.239,z,5.83,.235,22.95,'tile:#c9c7b8')
        g.box(cx,3.456,z,6.34,.259,23.794,STONE)
        g.box(cx,3.578,z,6.415,.096,23.88,'#d9d7ce')
        g.box(cx,3.644,z,6.2,.051,23.68,'#a3a59e')
        for sgn in (-1,1):
            for i in range(6):
                pz=z+(i-2.5)*4.246
                g.box(cx+sgn*2.282,1.805,pz,.259,3.079,.301,'#e2e0d5')
                g.box(cx+sgn*2.282,.47,pz,.307,.262,.335,'#a49d8c')
                if i>0 and (sgn==1 or i in (1,2,4,5)):
                    g.box(cx+sgn*2.252,.794,pz-2.123,.616,.118,3.966,'#d5d3c4')
                    for off in (-1.514,1.514):
                        g.box(cx+sgn*2.252,.549,pz-2.123+off,.451,.397,.19,'#aea999')
            g.box(cx+sgn*2.282,3.174,z,.122,.116,21.45,'#83796d')
        for i in (0,1,4,5):
            pz=z+(i-2.5)*4.246
            for y in (2.976,3.272):
                g.box(cx,y,pz,4.42,.036,.056,'steel:#666a64')
            for j in range(-4,5):
                g.box(cx+j*.418,3.126,pz,.03,.292,.047,'steel:#777970')
        # Flat opening between the table platform and the middle bay.
        g.box(486.6,.354,z,1.17,.048,3.814,'tile:#c2bbaa')


def _axis_marker(g):
    """Low bronze floor plate. Text runs along two different directions."""
    from sitekit import Geometry
    import td_signs
    x=497.106
    z=AX
    g.begin('East gate | bronze axis marker and divided inlay')
    bronze='steel:#8d795a'
    edge='steel:#ae9468'
    g.box(x,.407,z,2.442,.05,2.442,'#46443b')
    g.box(x,.432,z,2.389,.018,2.389,'steel:#534d40')
    for a in (-1,1):
        for b in (-1,1):
            g.box(x+a*.696,.441,z+b*.696,.984,.016,.984,'steel:#867762')
            g.flat(x+a*.699,z+b*.699,.943,.943,.453,'steel:#756959')
            g.flat(x+a*.208,z+b*.69,.022,.969,.461,edge)
            g.flat(x+a*.69,z+b*.208,.968,.022,.461,edge)
    g.flat(x,z,2.389,.127,.452,bronze)
    for a in (-1,1):
        g.flat(x,z+a*.062,2.389,.009,.455,edge)
        g.flat(x,z+a*.629,.065,1.128,.452,bronze)
        g.flat(x,z+a*1.191,2.389,.015,.46,edge)
        g.flat(x+a*1.191,z,2.363*.006,2.353,.46,edge)
    # Generate the individual letter contours directly on the paving plane.
    def word(txt,u,v,w,angle=0,fill='#d4bd8e',height=.458):
        block=Geometry('xueyuan')
        td_signs.text(block,txt,(0,0,0),w,'#ffffff','south')
        for faces in block.parts['#ffffff']:
            vv=faces.reshape(-1,3)
            q=vv[:,0]*cos(angle)-vv[:,1]*sin(angle)
            t=vv[:,0]*sin(angle)+vv[:,1]*cos(angle)
            g.raw(np.c_[x-v-t,np.full(len(vv),height),z-u-q],
                  np.arange(len(vv)).reshape(-1,3),fill)
    for i,char in enumerate('教学区中轴线'):
        word(char,0,.322-.129*i,.096,0,'#332f28',.464)
    for a in (-1,1):
        word('东经116°20′48″',a*.71,.113,.712)
        word('E 116°20′48″',a*.71,-.119,.636)
        word('北纬39°58′58″',.124,a*.779,.601,-pi/2)
        word('N 39°58′58″',-.123,a*.779,.567,-pi/2)
    for side,cn,en in [(1,'西','WEST'),(-1,'东','EAST')]:
        word(cn,0,side*1.116,.082,0,'#373931',.463)
        word(en,0,side*1.062,.079,0,'#423f30',.464)
    for a in (-1,1):
        for b in (-1,1):
            g.post(x+a*1.233,z+b*1.233,.387,.414,.039,'steel:#6c6b60',8)

def _tree_seat(s,x,z,side):
    g=s.static
    g.begin('Quiet garden | circular timber deck and slats')
    # Keep a real cutout in both the deck and the circular slatted seat.
    cutout=Point(x,z).buffer(.599,quad_segs=18)
    deck=Point(x,z).buffer(4.121,quad_segs=24).difference(cutout)
    g.poly(deck,.375,'#72523d',.189)
    for j in range(-23,24):
        v=z+j*.177
        piece=deck.intersection(box(x-4.2,v-.085,x+4.2,v+.085))
        if piece.area>.01:g.poly(piece,.388,['#9a7351','#a17a58','#957455'][j%3])
    _rim(g,x,z,1.893,.58,.16,.404,'#634430',k=48)
    for j in range(48):
        a=2*pi*j/48
        def px(r,q):
            return (x+r*cos(q),.803,z+r*sin(q))
        b=a+2*pi/48-.006
        g.quad(px(1.419,a),px(1.419,b),px(1.971,b),px(1.971,a),'#865735' if j%2 else '#996541')
        for r in (1.424,1.973):
            g.quad(px(r,a),px(r,b),(x+r*cos(b),.723,z+r*sin(b)),(x+r*cos(a),.723,z+r*sin(a)),'#774e39')
        if j%4==0:g.box(x+1.681*cos(a),.499,z+1.681*sin(a),.136,.253,.149,'steel:#514b3d')
    s.place('Way tree',x,.284,z,side*1.716,1.933)
    for i in range(-12,13):
        for j in range(-10,11):
            u=x+.521*i
            v=z+.601*(j+.5*(i%2))
            radius=hypot(u-x,v-z)
            if 4.477<radius<5.894 or (5.67<radius<6.11 and (i+2*j)%4==2):
                pts=Polygon([(u+.332*cos(k*pi/3),v+.332*sin(k*pi/3)) for k in range(6)])
                g.poly(pts,.295,'#b2ad9e' if (i+j)%3 else '#c5bdaf',.065)


def _section(s,side):
    g=s.static
    x,z=B if side<0 else A
    def pt(xx,d):return (xx,AX+side*d)
    def path(points,w,smooth_path=0):
        pp=smooth(points,smooth_path)if smooth_path else points
        return LineString(pp).buffer(w/2,cap_style='flat',join_style='round',quad_segs=6)
    g.begin('Main Building | two garden squares and winter paving')
    pad=Point(x,z).buffer(6.777 if side<0 else 6.198,quad_segs=25)
    # Access to each sculpture from the forecourt, the faculty walk and the garden.
    # Full-width joins replace the arbitrary crossing ellipses in the donated scene.
    ws=[pad, path([(x-4.6,AX+side*24.8),(x-4.6,z+side*.7),(x,z+side*.7)],2.185),
        path([(x-1.79,z-side*3.533),(412.15,z-side*3.533)],2.194),
        path([pt(410.22,13.293),pt(410.22,77.09)],3.473),
        path([pt(410.17,30.19),pt(432.49,30.19),pt(461.209,30.19),
              pt(469.122,30.68),pt(473.187,36.953),pt(473.475,50.398),
              pt(477.65,53.562),pt(485.82,53.679)],3.33,3),
        path([pt(491.764,29.17),pt(491.764,58.788),pt(487,61.913),
              pt(470,61.5),pt(458.673,64.752),pt(430.933,67.042),
              pt(416.175,65.117),pt(410.369,61.92)],2.307,3),
        path([pt(491.16,33.251),pt(503.619,33.251)],2.987),
        path([pt(489.72,53.718),pt(503.619,53.718)],2.436),
        path([pt(411.31,47.394),pt(420,48.523),pt(427.556,50.054),
              pt(434.096,47.269),pt(440,44.262),pt(449.501,44.151),
              pt(456.139,48.646),pt(463.918,43.544),pt(467.795,35.063),pt(470.993,33.101)],1.917,3)]
    if side>0:
        # Low walls surrounding the sinuous path in the public completion photographs.
        e,t=pt(449.5,46.4)
        _bench(g,e,t,5.102,-.321,1.827,ws[-1])
        _bench(g,e,t,3.049,-1.264,.298,ws[-1])
        s.place('Way tree',e+.921,.271,t+.97,.837,1.779)
    else:
        e,t=pt(450.2,43.8)
        _tree_seat(s,e,t,side)
    # Cut out the actual lawn in a single piece where the tree deck sits.
    foot=sh.union_all(ws,grid_size=.004)
    if side<0:
        foot=foot.difference(Point(e,t).buffer(4.033,quad_segs=24))
    deck=box(476.01,AX+side*43.28-10.105,486.538,AX+side*43.28+10.105)
    roof=box(486.44,AX+side*43.28-11.63,492.404,AX+side*43.28+11.63)
    planting=sh.union_all([foot,pad,deck,roof])
    s.protect(planting,'Beijing memorials and Jingyuan paths',.49)
    g.poly(foot,.327,'walk:#b7b6a9',.287)
    g.poly(foot.difference(foot.buffer(-.121,quad_segs=3)).simplify(.013),.3312,'#aaa798')
    radius=6.12 if side>0 else 6.70
    g.disk(x,z,radius-.14,.338,'#bebbad',72)
    for i in range(24):
        a=i*pi/12
        g.stroke(x+3.487*cos(a),z+3.487*sin(a),x+(radius-.224)*cos(a),z+(radius-.224)*sin(a),.342,.018,'#a7a294')
    for a,b in ([-.309,1.644],[2.323,4.176],[4.89,5.253]):
        if side>0:a,b=-b,-a
        _bench(g,x,z,radius,a,b,sh.union_all(ws[1:]))
    for ax in (408.69,411.75):
        g.flat(ax,AX+45.276*side,.104,63.167,.336,'#aaa08b')
    for u in [420.42,435.82,460.78]:
        g.flat(u,AX+30.19*side,.048,3.291,.339,'#777567')
    for sign in (-1,1):
        for num in range(3):
            a=side*(1.954+.07*num)+.095*sign
            s.place('Privet',x+(radius+.318+num*.22)*cos(a),.26,z+(radius+.318+num*.22)*sin(a),num*1.42,1.21)
    # Repeated but staggered stands of trees keep the two lawns open at the centre.
    # Positions within stands are a visual estimate, not an inventory.
    seed=np.random.default_rng(181+side)
    points=np.vstack([s.inst[k][:,[0,2]] for k in (3,8,11,12)])
    extra=[(e,t),(481.29,AX+side*43.28),(e+.921,t+.97)]
    for u in [382,391,399,405,416,423,431,440,448,456,464,473,483,493,499]:
        for q in [23.66,36.35,44.49,52.843,59.2,69.56]:
            if u<408 and (q<29 or q>61):continue
            if u>424 and u<469 and q in (44.49,52.843):continue
            xx,zz=pt(u+seed.uniform(-1.78,1.78),q+seed.uniform(-1.268,1.268))
            if planting.distance(Point(xx,zz))<1.41 or xx>499.28:continue
            if np.min(np.linalg.norm(points-[xx,zz],axis=1))<4:continue
            if any(hypot(xx-a,zz-b)<5.485 for a,b in extra):continue
            s.place('Way tree',xx,.266,zz,float(seed.uniform(-pi,pi)),float(seed.uniform(1.207,1.936)))
            extra.append((xx,zz))
    # Four clusters of seed heads beside the rounded border.
    for raw in (.32,1.189,2.799,3.921):
        for j in range(15):
            a=raw+seed.uniform(-.31,.31);r=radius+.71+seed.uniform(-.42,.42)
            u=x+r*cos(a);v=z+side*r*sin(a)
            if planting.distance(Point(u,v))>.27:
                s.place('Tuft',u,.213,v,float(seed.uniform(0,6.28)),float(seed.uniform(.81,1.36)))
    return len(extra)-3


def build(s):
    assert s.key=='xueyuan'
    _strip(s)
    _fold(s.static)
    _axis_marker(s.static)
    _plane(s.static)
    _deck(s)
    n=[_section(s,i)for i in (-1,1)]
    s.notes.append(dict(section='Two sculptures and Jingyuan',evidence='evidence/field-axis.json',
                        squareB=B,squareA=A,groveExtraTrees=n,formerPathTriangles=3552))
    return entries()


def catalog(byid,add,ref,pose):
    src=REC['sources']
    ref('FIELD.JY',src['built']['title'],BUILT,'设计团队公布的竣工总平、雕塑改造前后实景、静园及主楼前铺地。','2022-09')
    ref('FIELD.JY0',src['plan']['title'],PLAN,'早期方案和改造前实拍，保留雕塑原位。效果图只作比对。','2021-08')
    for bid,key,t,eye in [('XY-JING-N','静园北区',[450.2,1.5,-323.4],[466,19,-304]),
                          ('XY-JING-S','静园南区',[483,1.53,-236.32],[462.935,12.44,-249.042])]:
        north=bid.endswith('-N')
        z=-323.4 if north else -236.423
        add(bid,key,[412.446,z-25.12,494.24,z+25.12],t,eye,50,
            '星空之路北侧。' if north else '星空之路南侧。',
            '林中木平台环绕树干，坐凳呈圆环形。六边形步石之间留有草缝。'if north else '浅色廊架伸向林下，外侧木平台上设有两组长桌。弯曲的步道穿过树阵。',
            ['FIELD.JY','FIELD.JY0'],aliases=['北静园','静园','静园北','环树木平台'] if north else ['南静园','静园','静园南','林下廊架'],
            limits='按南北静园资料复原典型场景。各处小品的具体方位、数量与园路弧度为近似。',top=3.72)
    add('XY-AXIS-PLATE','教学区中轴线铜牌',[495.885,AX-1.221,498.327,AX+1.221],
        [497.106,.445,AX],[501.924,3.341,AX+.21],46,'学院路东门内，校风石东侧的地面上。',
        '铜牌由四块方形面板和十字形刻度组成，正中竖排教学区中轴线。',['FIELD.JY'],
        aliases=['中轴线地标','中轴线铜牌','教学区中轴线','坐标铜牌'],kind='monument',top=.464,
        limits='铭文按公开照片表现。铜牌位置参照草坪边界与校风石估读，字面坐标不用于本导览定位。')
    x,z=B
    add('XY-BJ2','北京二号纪念雕塑',[x-3.06,z-3.06,x+3.06,z+3.06],[x,2.685,z],
        [x+10.437,3.53,z+4.702],43,'老主楼正门的东北方，星空之路北侧林下。位置按景观总图推定。',
        '白色尖顶的中棱延伸到下缘的凹口，折面下方能看到金属斜撑。圆台上沿外挑，底部向内收。定位的是校园纪念雕塑。',
        ['FIELD.JY','XY.Stars','FIELD.JY0','XY.OP2','XY.HISTORY'],
        aliases=['北京二号','北京2号','北京二号纪念碑','北航二号','白色雕塑','北京二号雕塑'],
        kind='monument',level='aerial',top=4.905,
        limits='按设计单位实景比对图和校方记载恢复外观。图上位置与旧地图点南北相差约 20 米，按竣工介绍中的总平面图取近似点。背面、支架尺寸和底座高度按照片比例估读。',
        areas=[[[x+3.041*cos(a),z+3.041*sin(a)]for a in np.arange(36)*2*pi/36]])
    byid['XY-BJ2']['status']='位置推定'
    byid['XY-PLANE']['sourceIds']+=['FIELD.JY','FIELD.JY0']
    byid['XY-PLANE']['limits']='飞机与原支台根据实拍近似。圆形广场参照景观图，基座收边与座墙细节按同组场地估计。'
    byid['JK101']['limits']='主楼中段宽度由正面图和屋顶影像估读。东北侧林下的北京二号纪念雕塑按公开总图定位，与旧地图点有差异。'


def entries():
    shots=[
     ('XY-AXIS-PLATE','bronze','教学区中轴线铭文',[497.106,.45,-279.60],[498.036,3.528,-279.56],52,1.29,
      '浅色铺地中嵌着四格铜牌，横、竖轴线上分别标注经纬度。'),
     ('XY-AXIS-PLATE','sign','从铜牌看校风石',[491.89,.913,-279.6],[501.689,1.842,-279.69],39,1.46,
      '沿铜牌竖线向西望，能看见草坪尽头的浅色石碑。'),
     ('XY-STARS','platform','旗台两侧的折线刻饰',[406.798,.783,-276.744],[403.23,1.474,-275.237],42,1.3,
      '两级石阶前侧有折线刻饰。深色带从地面延伸上台阶，在旗杆前收住。'),
     ('XY-BJ2','beijing2','北京二号的白色折面',[388.19,2.694,-324.30],[398.847,2.071,-319.552],35,1.31,
      '两条外伸的尖角之间留出凹口，圆台下缘略向内收。日间展示白色表面，参照的是改造前后的实景对照。'),
     ('XY-BJ2','braces','圆台上的交叉撑',[388.4,1.485,-324.3],[393.32,1.818,-325.361],38,1.34,
      '横梁下方的金属杆向两侧展开。可以从侧面看见斜撑之间的空隙。'),
     ('XY-BJ2','northwalk','从北侧林间看向主楼',[388.19,2.8,-324.3],[391.806,2.069,-335.2],42,1.42,
      '沿主楼前广场北向步道进入林间。白色纪念雕塑的位置参考总平面图，和旧地图点存在偏差。'),
     ('XY-PLANE','plane','北京一号与弧形座墙',[387.68,3.54,-236.25],[399.58,3.476,-231.264],47,1.33,
      '南侧林下是北京一号飞机造型的纪念雕塑。脚下的圆形空间与北面雕塑相呼应。'),
     ('XY-JING-N','tree','环树木台与六边形草缝',[450.2,.943,-323.4],[456.42,2.983,-315.102],55,1.42,
      '木台绕着一棵大树展开。同心的木坐凳外侧是一圈六边形步石，石块之间留草缝。'),
     ('XY-JING-N','grove','北静园林下步道',[440.514,1.22,-323.76],[429.696,2.788,-331.04],58,1.37,
      '林中步道微微转向，朝木台延伸。具体线形与株距结合总图估计。'),
     ('XY-JING-S','table','木平台的长桌与廊架',[484.167,1.636,-236.71],[472.43,2.70,-238.02],50,1.36,
      '浅色方柱沿廊架成列。木平台铺到廊前，两侧长凳和桌板固定在同一支架上。'),
     ('XY-JING-S','canopy','廊柱与通长坐凳',[489.546,1.421,-234.334],[489.19,1.876,-248.641],60,1.23,
      '廊下坐凳在中部留了出入口。柱间细金属格和浅色顶盖可在竣工夜景里看到。'),
     ('XY-JING-S','seats','南静园里的弧形座墙',[449.706,1.024,-233.33],[458.45,2.17,-229.85],55,1.4,
      '两段矮墙绕着树干和草地弯曲，开口处可通往草坪外的步道。')]
    return [dict(id=i,title=t,code='refine-obs-fieldaxis-'+k,target=p,eye=q,fov=f,aspect=a,
                 description=n,url=BUILT,sourceTitle='主楼群室外景观工程 · 建成实景与总图')for i,k,t,p,q,f,a,n in shots]
