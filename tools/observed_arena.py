"""Shahe PT201. Compare the two public corner views, track and roof observations.

Heights and setbacks are model coordinates. The theatre is in the north
building, on level one. The photos do not identify its individual door.
"""
from pathlib import Path
from math import cos, sin, pi
import json

FILE='evidence/observed-arena.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
# axis normal, axis in-plane, outward sign, bearing plane, low and high u
FACES={'n':(2,0,-1,270.32,238.12,287.31),
       'e':(0,2,1,287.31,270.32,345.07),
       'w':(0,2,-1,238.12,270.32,345.07)}
PAVING=.135
BASE=6.231
TOP=18.61


def _remove(s):
    """Read back the individual V4 openings. Replace the selected walls,
    their old flat panes, crossing rails and only the training roof skin.
    """
    import numpy as np
    slots={k:set() for k in FACES}
    counts={}

    def select(mat,t,lo,hi,mid):
        def near(values,x):
            return np.abs(values-x)<.00009
        def plane(axis,x):
            return near(lo[:,axis],x)&near(hi[:,axis],x)
        def strip(key,take):
            counts[key]=counts.get(key,0)+int(take.sum())
            takeout[take]=True
        takeout=np.zeros(len(t),dtype=bool)
        for k,(axis,u,sign,ref,a,b) in FACES.items():
            inside=(lo[:,u]>a-.018)&(hi[:,u]<b+.018)
            if mat==54:
                old=inside&plane(axis,ref+sign*.125)&(lo[:,1]>BASE-.03)&(hi[:,1]<18.31)
                # Two triangles have the same box, even across Site.edit chunks.
                for x,y,X,Y in np.c_[lo[old,u]-a,lo[old,1],hi[old,u]-a,hi[old,1]]:
                    slots[k].add(tuple(round(float(v),3) for v in (x,y,X,Y)))
                strip(k+'-glass',old)
                continue
            body=inside&plane(axis,ref)&near(lo[:,1],.09)&near(hi[:,1],TOP)
            seams=inside&((plane(axis,ref+sign*.026)&near(lo[:,1],BASE)&near(hi[:,1],TOP))|
                          (plane(axis,ref+sign*.029)&near(lo[:,u],a)&near(hi[:,u],b)&
                           (lo[:,1]>BASE-.015)&(hi[:,1]<TOP+.015)))
            frames=inside&plane(axis,ref+sign*.108)&(lo[:,1]>BASE-.021)&(hi[:,1]<18.31)
            strip(k+'-wall',body|seams|frames)
            if k in ('n','w'):
                # Flush square sills of the small hopper lights only.
                spans=np.abs(t[:,:,axis]-ref)
                end=.3745 if k=='n' else .362
                back=.0075 if k=='n' else .018
                outer=(near(spans,end)|near(spans,back)).all(axis=1)
                strip(k+'-sills',inside&outer&(lo[:,1]>9.45)&(hi[:,1]<16.6))

        if mat==53:
            # The two internal rails formerly ran straight across the
            # upper-level door handles. Keep every post on the slope.
            for k,axis,u,a,b,v in [('n',2,0,254.557,259.617,269.836),
                                    ('w',0,2,320.464,325.524,237.636)]:
                land=((lo[:,axis]>v-.035)&(hi[:,axis]<v+.035)&
                      (lo[:,u]>a-.039)&(hi[:,u]<b+.039)&
                      (lo[:,1]>6.185)&(hi[:,1]<7.31))
                end=a if k=='n' else b
                keepEnd=((lo[:,u]>end-.036)&(hi[:,u]<end+.036)&
                         ((hi[:,u]-lo[:,u]>.01)|near(abs(lo[:,u]-end),.0315)))
                land &= ~keepEnd
                strip(k+'-door-rail',land)

            # At the first west porch the rail in the handbook slopes
            # south from the side of the top landing. Remove complete
            # grille pieces, not the door surround or the outer supports.
            def ends_on(axis,center,r):
                return near(abs(t[:,:,axis]-center),r).all(1)
            sill=ends_on(2,279.3825,.117)&ends_on(0,236.627,1.3855)
            slats=(ends_on(2,279.3825,.0615)&ends_on(0,236.63,1.345)&(hi[:,1]<3.59))
            post=ends_on(2,279.3825,.0855)&ends_on(0,236.63,.0785)
            strip('w-porch-return',sill|slats|post)

            # Do not touch the horizontal slab, cornices, vents or the
            # independently framed low wing around the training building.
            roof=((lo[:,0]>245.79)&(hi[:,0]<310.89)&
                  (lo[:,1]>16.93)&(hi[:,1]<17.32))
            def ends(z,Z):
                w=t[:,:,2]
                return (near(w,z)|near(w,Z)).all(1)
            strip('training-skin',roof&(ends(350.01,382.39)|ends(349.9905,382.4095)|
                                         ends(349.9535,382.4465)))
        return takeout
    s.edit({53,54},select,'sh-pt201-faces-cornice-and-landing')
    assert {side:len(rows) for side,rows in slots.items()}=={'n':52,'e':71,'w':92}
    return slots,counts


# West to east, from the top-left and bottom-right corner registration
# in the official northwest photograph. The lower west cluster has five
# uprights, then one long horizontal opening, not two sets of uprights.
NORTH_GROUP=(
    (3.764,14.584,.628,1.727),(4.946,12.646,1.587,.584),
    (4.963,10.657,1.753,1.161),(7.489,15.404,1.174,1.086),
    (7.574,11.096,.755,1.507),(11.211,11.315,.605,2.247),
    (13.325,11.215,.684,2.018),(13.31,13.922,1.762,.654),
    (13.336,15.641,1.55,.616),(15.552,12.923,.452,2.987),
    (17.435,14.36,.738,2.675),(17.458,11.162,1.517,.694),
    (21.349,13.952,1.166,1.148),(21.398,15.687,.501,.643),
    (23.735,12.719,1.519,.651),(24.44,14.715,1.431,1.286),
    (26.886,14.354,.548,2.137),(29.419,13.541,1.572,.745),
    (31.583,13.109,.635,3.748),(33.762,14.225,.671,2.023),
    (13.314,8.277,3.858,.742),
)


def _openings(side,slots):
    # Dimensions are approximate inner glass rectangles. Retain the end
    # grids. Several of the old free-form openings overlapped; keep
    # the long lights clear of their neighbours and of the dark plinth.
    out=[]
    for x,y,X,Y in sorted(slots):
        u,h=(x+X)/2,(y+Y)/2
        if side=='n' and u<35.:
            continue
        if side=='w':
            # The V4 west upper door occupies this part of the regular
            # window row. Three panes were hidden behind the door backing.
            if y<9.85 and X>50.089 and x<55.259:
                continue
            if abs(u-14.04)<.01:
                u=13.841
            if abs(u-16.27)<.01:
                u=16.174
            if abs(u-19.67)<.01:
                h=13.942
            if abs(u-29.447)<.01:
                h=13.942
        if side=='e':
            if abs(u-25.28)<.01:
                u=24.586
            if abs(u-35.68)<.01:
                u=35.136
        out.append((u,h,X-x,Y-y))
    if side=='n':
        out.extend(NORTH_GROUP)
        out.extend((u,7.969,.676,1.772) for u in (1.489,3.268,5.032,6.926,8.399))
        out.extend((u,8.023,.622,1.922) for u in (22.77,24.86,27.27,29.49,32.91,34.55))
    return out


def _mouth(side,opening):
    u,y,w,h=opening
    sculpted=(1.03<w<3.2 or h>2.52 or
              (side=='n' and 2.8<u<27 and y>9.8))
    if sculpted:
        a,b=(.225,.245) if w>1. else (.216,.182)
        if side=='n' and u<12.:
            a,b=.372,.328
    else:
        a,b=.069,.068
    return (u-w/2-a,y-h/2-b,u+w/2+a,y+h/2+b),sculpted


def _facade(g,key,old):
    import numpy as np
    import shapely as sh
    from shapely.geometry import box,LineString
    from sitekit import tri,parts
    g.begin('PT201 | '+key+' folded reveals')
    axis,direction,sign,ref,a,b=FACES[key]
    def p(u,y,t=0):
        return (a+u,y,ref+sign*t) if axis==2 else (ref+sign*t,y,a+u)
    def quad(A,B,C,D,c):
        if key=='w':
            g.quad(A,B,C,D,c)
        else:
            g.quad(A,D,C,B,c)
    windows=_openings(key,old)
    mouths=[_mouth(key,v) for v in windows]
    holes=[box(*m) for m,_ in mouths]
    void=sh.union_all(holes)
    assert abs(void.area-sum(v.area for v in holes))<.0001,key
    # End exactly at the existing plinth and coping. Neither should
    # share a plane with the new folded wall.
    L=b-a
    for poly in parts(box(0.,BASE,L,TOP-.071).difference(void)):
        vertices,idx=tri(poly)
        if key!='w':
            idx=idx[:,::-1]
        g.raw(np.array([p(u,y) for u,y in vertices]),idx,'#d9dcd9')
    # Stop panel joints at the new openings. A continuous grid would be
    # visible through the recessed panes, especially at a grazing angle.
    cut=void.buffer(.013,join_style='mitre')
    def seam(u,y,U,Y,horizontal):
        line=LineString([(u,y),(U,Y)]).difference(cut)
        for part in sh.get_parts(line):
            if part.length<.035:continue
            m,b,M,B=part.bounds
            if horizontal:b-=.009;B+=.009
            else:m-=.009;M+=.009
            d=.024 if horizontal else .017
            quad(p(m,b,d),p(M,b,d),p(M,B,d),p(m,B,d),'#a6acaa')
    for u in np.linspace(0.,L,1+round(L/1.121))[1:-1]:
        seam(u,BASE,u,TOP,False)
    for h in np.linspace(BASE,TOP,1+round((TOP-BASE)/1.135))[1:-1]:
        seam(0.,h,L,h,True)
    for j,((u,y,w,h),(edge,folded)) in enumerate(zip(windows,mouths)):
        def ring(x,q,X,Q,d):
            return [p(x,q,d),p(X,q,d),p(X,Q,d),p(x,Q,d)]
        inset=.264 if folded else .109
        boundary=ring(*edge,0.)
        gasket=ring(u-w/2-.047,y-h/2-.047,u+w/2+.047,y+h/2+.047,-inset)
        pane=ring(u-w/2,y-h/2,u+w/2,y+h/2,-inset-.029)
        colors=('#b3b5af','#929b9f','#788285','#c2c4bc') if folded else ('#aeb1aa','#8d9698','#848c8b','#abb1b0')
        for k in range(4):
            m=(k+1)%4
            quad(boundary[k],boundary[m],gasket[m],gasket[k],colors[k])
            quad(gasket[k],gasket[m],pane[m],pane[k],'#4a5458')
        quad(*pane,('skin:#3b505c','skin:#46606c','skin:#475d66')[j%3])
    return len(windows)


def _paving(s):
    from shapely.geometry import box
    from shapely import union_all
    g=s.static
    g.begin('PT201 | entrance pavement and kerb returns')
    # The old entrance slabs started above the lawn. Support the entire
    # main block and both west and north landings, and turn south to the
    # training hall. Keep the curb clear of the lowest step nosings.
    main=box(232.43,262.39,291.216,345.604)
    south=box(234.03,344.89,315.103,383.076)
    base=box(236.168,382.517,372.37,391.085)
    walk=main.union(south).buffer(-1.719,join_style='mitre').buffer(1.719,quad_segs=5)
    g.poly(walk,PAVING,'#c4c2b5',.218)
    inside=walk.buffer(-.025)
    g.poly(base.difference(inside),.117,'#b9b7ae',.195)
    # Road and walk have independent outlines at the rounded NW corner.
    # Only connect the short approach and lanes readable in SH3.STA.
    drive=union_all([box(225.36,242.462,232.519,352.487),
                     box(226.412,339.787,234.162,379.692),
                     box(225.37,256.631,291.54,264.477),
                     box(285.566,243.517,292.192,264.234),
                     box(215.143,238.748,292.095,245.539)])
    road=drive.buffer(-.889,join_style='mitre').buffer(.889,quad_segs=4).difference(inside)
    g.poly(road,.022,'#83898a',.098)
    kerb=walk.difference(walk.buffer(-.207,quad_segs=5)).intersection(
        union_all([box(231.,260.,293.,263.18),box(231.,262.,233.13,341.8),
                   box(314.52,350.,315.39,382.)]))
    g.poly(kerb,.151,'#d1cec1',.016)
    # Light, low-contrast paving courses approaching the two smaller porches.
    for i in range(51):
        g.flat(232.984+i*1.026,267.009,.015,6.468,PAVING+.006,'#a5a79f')
    for i in range(6):
        g.flat(260.113,264.026+1.072*i,54.196,.015,PAVING+.009,'#ababa3')
    for i in range(70):
        g.flat(235.371,270.718+1.046*i,5.448,.015,PAVING+.006,'#a4a69e')
    for i in range(5):
        g.flat(233.405+i*1.061,307.516,.015,74.121,PAVING+.009,'#acaca3')
    # The low back strip and narrow west wing also started above the lawn.
    s.protect(union_all([walk,base,road]),'PT201 | paved apron and drive',.212)


def _porches(g):
    from refine_sh import _Face
    g.begin('PT201 | side incline and west porches')
    # School handbook p18. An inclined return with two rails is visible
    # next to the first opening. Its length is not a surveyed gradient.
    x,X=235.748,237.562
    z,q,Z=279.376,280.254,286.008
    y,Y=PAVING+.015,.6955
    # The top tread already closes the uphill end of this small landing.
    g.quad((x,Y,z),(x,Y,q),(X,Y,q),(X,Y,z),'#bbb9b1')
    g.quad((x,Y,q),(x,y,Z),(X,y,Z),(X,Y,q),'#b8b7b0')
    for a in (x,X):
        g.quad((a,Y,z),(a,.102,z),(a,.102,q),(a,Y,q),'#aaa99e')
        g.quad((a,Y,q),(a,.104,q),(a,.104,Z),(a,y,Z),'#aaa99e')
    g.quad((x,.104,Z),(X,.104,Z),(X,y,Z),(x,y,Z),'#a1a398')
    for u in (x+.061,X-.061):
        for h in (.616,.967):
            g.pipe((u,Y+h,z),(u,Y+h,q),.025,'#adb5b2',6)
            g.pipe((u,Y+h,q),(u,y+h,Z),.025,'#adb5b2',6)
        for j in range(5):
            pos=q+(Z-q)*j/4;H=Y+(y-Y)*j/4
            g.post(u,pos,H-.016,H+.967,.026,'#9ca5a4',6)
    g.box(235.438,.577,279.3825,.568,1.12,.246,'#686f71')
    g.box(236.63,4.725,279.3825,.148,2.41,.159,'#804940')
    for u in (x+.061,X-.061):
        g.post(u,z,Y-.03,Y+.968,.029,'#a2adaa',6)
    # Narrow slotted header, grey threshold edges, characteristic blue
    # strips across the glass leaves. The lettering cannot be resolved.
    for z0 in (276.591,292.992):
        f=_Face(g,238.12,z0,'west')
        f.block(0,5.762,2.811,5.59,.483,.136,'#673f39')
        for i in range(18):
            f.pane((i-8.5)*.302,5.756,2.889,.222,.269,'#443c38')
        f.block(0,5.511,2.881,5.778,.093,.183,'#854c41')
        for j in range(4):
            f.pane((j-1.5)*1.21325,1.785,.315,1.121,.147,'#3e78aa')
            f.pane((j-1.5)*1.21325,1.811,.328,.087,.072,'#a5bfce')
        for j in range(4):
            f.block(0,.667-.143*j,2.578+.356*j,5.523,.039,.049,'#98988f')
    # The main north staircase has a short backed apron and a shadowed
    # band of glazing on the wall. Keep the old outer grille and step count.
    n=_Face(g,257.087,270.32,'north')
    n.block(0,9.817,.212,5.013,.201,.346,'#455458')
    # Dark reflective band at the corner. The lettering on the plaque
    # is too small to transcribe confidently.
    for wall,span in ((_Face(g,238.12,270.32,'west'),4.133),
                      (_Face(g,254.08,270.32,'north'),15.938)):
        count=round(span/1.33)
        for i in range(count):
            wall.pane((i+.5)*span/count,5.597,.139,span/count-.024,1.073,
                      ('#555e62','#555e5d','#4d585d')[i%3])
    plaque=_Face(g,238.71,270.32,'north')
    plaque.block(0,5.509,.169,.523,.364,.059,'#c6cac4')
    plaque.pane(0,5.6,.211,.48,.093,'#4e6c88')
    n.block(0,10.659,6.621,2.225,.613,.084,'#c5c4b9')
    n.block(.814,10.655,6.673,.538,.581,.051,'#477c9b')
    # Narrow upstand at the base of the rising lattice.
    g.box(249.492,.289,263.618,20.107,.306,.176,'#737f80')
    # End rail returns at the landing. No rails run in front of the doors.
    for z0 in (263.951,269.668):
        g.box(259.557,6.73,z0,.064,1.089,.063,'#818d8e')
    for h in (6.702,7.278):
        g.box(259.569,h,266.836,.057,.061,5.731,'#8a9290')


def _standard(g):
    gold='steel:#ba9048'
    g.post(0,0,-.049,.183,.148,'#a5a7a0',10)
    g.post(0,0,.151,4.422,.072,'#d8d8cb',9)
    g.post(0,0,4.106,5.189,.081,gold,8)
    for y,r in ((4.132,.129),(4.426,.144),(4.784,.114)):
        g.post(0,0,y-.059,y+.067,r,gold,9)
    for n,r,y,offset in ((6,.619,4.546,.12),(3,.342,4.884,.42),(1,0.,5.247,0.)):
        for i in range(n):
            a=2*pi*i/n+offset
            x,z=r*cos(a),r*sin(a)
            if r:
                g.pipe((0,y-.197,0),(.841*x,y-.176,.841*z),.036,gold,6)
                g.pipe((.841*x,y-.176,.841*z),(x,y-.027,z),.036,gold,6)
            g.post(x,z,y-.088,y+.012,.079,gold,7)
            g.orb(x,y+.165,z,.128,.192,.128,'#eee2bd',8,5)


def _roof(g):
    # The five east-west profile intervals of the training roof are not
    # equal: the two end bays are appreciably narrower in the orthoimage.
    # Preserve the old low rise. Neither photograph measures its curvature.
    g.begin('PT201 | unequal training roof bays')
    edges=(245.87,251.28,266.645,284.97,301.838,310.81)
    z,Z=350.027,382.37
    y=16.994
    for j,(x,X) in enumerate(zip(edges,edges[1:])):
        h=.269*min(1.,(X-x)/11.)
        m=(x+X)/2
        g.quad((x,y,z),(x,y,Z),(m,y+h,Z),(m,y+h,z),'#dadacf')
        g.quad((m,y+h,z),(m,y+h,Z),(X,y,Z),(X,y,z),'#e4e1d6')
        for b in (z,Z):
            v=[(x,y,b),(m,y+h,b),(X,y,b)]
            g.raw(v,[[0,1,2] if b==z else [0,2,1]],'#b7b7b0')
        g.box(m,y+h,(z+Z)/2,.102,.069,Z-z+.041,'#cccac0')
        if j:
            g.box(x,y+.029,(z+Z)/2,.132,.118,Z-z+.151,'#919c9b')
    # Existing vent positions stay in place. Stools bridge any small gaps
    # under them now that the seams follow the observed spacings.
    for x in (261.91018,295.02958):
        for q in (355.35688,368.38822):
            g.box(x,17.053,q,.896,.183,2.634,'#a3aba7')
    # A square raised patch with two short marks along the western edge of
    # the north roof, and two low objects at the west end of the training
    # hall. No inference is made about equipment type or function.
    g.begin('PT201 | west roof returns')
    g.box(241.652,18.924,324.441,4.76,.681,4.147,'#949b94')
    g.box(241.652,19.301,324.441,4.878,.102,4.269,'#9b9f98')
    for x in (240.784,242.205):
        g.box(x,18.813,327.302,.701,.483,1.723,'#85887e')
        g.box(x,19.095,327.302,.802,.142,1.818,'#b2b1a4')
    for x in (242.015,243.634):
        g.box(x,8.69,353.362,1.313,.824,2.089,'#808884')
        g.box(x,9.122,353.362,1.387,.109,2.142,'#9da5a2')
    return edges


def catalog(byid,add,ref,pose):
    for key in ('SH.PT.HALL','SH.PT.ART'):
        row=SRC[key]
        ref(key,row['title'],row['url'],row['note'],row['date'])
    b=byid['PT201']
    names=['沙河综合体育馆','沙河综合馆','沙河校区综合馆','大学生活动中心',
           '沙河大学生活动中心','沙河校区大学生活动中心','文艺馆','咏曼剧场','沙河咏曼剧场']
    b['aliases']=list(dict.fromkeys([*(b.get('aliases') or []),*names]))
    b['sourceIds']=list(dict.fromkeys(['SH-26','SH.PT.HALL','SH.PT.ART','SH3.B','SH3.GY',
                                       *b['sourceIds']]))
    b['position']='在东南田径场西南侧。北面是综合体育馆，南面是训练馆。咏曼剧场在北侧主馆一层，校方介绍中也称这里为大学生活动中心。'
    b['facade']='主馆北侧的宽台阶分三段上升。绕过有金色多头灯的转角，西面依次是两处较低的红褐色门架。浅银灰外墙上的长短窗向内凹进。'
    b['roof']='主馆和训练馆的浅色屋面分缝方向互相垂直。训练馆靠两端的屋面分段较窄，南面低翼向东延伸。'
    b['limits']='咏曼剧场只定位到主馆，照片未能确认剧场专用入口。请按当次活动通知和现场标识入场。西侧高台阶走向、窗洞深度和屋顶起伏按影像估计。'


def build(s):
    if s.key!='shahe':
        return []
    slots,replaced=_remove(s)
    g=s.static
    faces={key:_facade(g,key,old) for key,old in slots.items()}
    _paving(s)
    _porches(g)
    roof=_roof(g)
    lamp=s.kit('PT201 cluster lamp',_standard)
    for x,z in ((237.968,263.117),(233.277,287.114),(233.195,299.422)):
        s.place(lamp,x,PAVING,z)
    s.notes.append(dict(section='Shahe | PT201 exterior',evidence=FILE,
                        removed=replaced,modelWindowOpenings=faces,trainingRoofIntervals=list(roof),
                        theatreFloor=1,theatreDoor=None,openHours=None,
                        note='保留北侧综合馆和南训练馆两处原有标注。演出入口和场馆开放情况以现场为准。'))
    views=[
        ('北侧外阶与转角灯','stair',[247.961,5.099,267.59],[232.95,2.317,257.11],45,1.37,'SH3.GY',
         '从西北角看，主馆外侧的宽台阶沿北墙分三段上升。红褐色格架跟着石阶折转，下端靠近白杆多头灯。'),
        ('西侧门架和斜坡','porch',[236.007,2.561,280.004],[221.903,2.448,283.783],45,1.33,'SH3.B',
         '西面靠北的门架下有一段短阶，侧面斜坡通到门前平台。咏曼剧场在主馆一层，具体从哪一侧入场请看活动通知。'),
        ('东面凹窗与折边','windows',[287.26,12.676,297.474],[305.066,12.105,275.459],41,1.32,'SH3.ROOM',
         '从田径场这一侧看，成排竖窗之间穿插着较宽的横窗。窗边的浅色板向内折进，玻璃藏在折边后面。'),
        ('主馆和训练馆的屋顶','roofs',[283.,16.55,332.],[187.,135.,307.],47.5,1.22,'SH3.STA',
         '两座大屋面在转角处错开。北边主馆的分缝沿东西方向延伸，南边训练馆的分缝转了九十度。长条形低翼从训练馆南侧向东延伸。')
    ]
    return [dict(id='PT201',code='refine-obs-arena-'+slug,title=title,target=t,eye=e,
                 fov=fov,aspect=ratio,url=SRC[key]['url'],sourceTitle=SRC[key]['title'],description=note)
            for title,slug,t,e,fov,ratio,key,note in views]
