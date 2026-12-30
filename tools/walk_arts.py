"""North campus street opposite No. 5, looking towards Buildings 7 and 19."""
from math import pi,sin,cos
import numpy as np
from shapely.geometry import box, Polygon, Point
from shapely.ops import unary_union
from sitekit import ROOT,read
from refine_xy import Face
from walk_street import (place,replace,glazing,portal,inset,surround,course,
                         surface,metadata,attach,views)

REC=read(ROOT/'evidence/walk-arts.json')
PEARL='#d9dcdb'
BLUE='#aabac7'
SEAM='#8d9ca4'
FASCIA='#d9d7cd'
BRICK='stone:#777377'
TERRACE=1.465
Z=-330.93
# Recess at the north-west corner, smaller step at the opposite end.
BAR=Polygon([(97.32,-343.84),(130,-343.84),(130,-334.54),(124.32,-334.54),
             (124.32,-330),(91,-330),(91,-336.43),(97.32,-336.43)])
ROUND=Polygon([(94,-330),(94,-318),
               *((101+7*cos(a),-318+7*sin(a))for a in np.linspace(pi,0,21)[1:]),
               (108,-330)])
HALL=box(159,-342,190,-319)
LINK=Polygon([(153,-320),(159,-320),(159,-319.05),(168,-319.05),(168,-305.19),(153,-305.19)])


def _north_unit(g):
    # One screen serves a pair of stacked floors. The gaps between blades
    # and the jambs of both windows remain open when seen obliquely.
    f=Face(g,0,0,0,-1)
    for sign in (-1,1):
        y=sign*1.71
        f.pane(0,y,.016,4.72,2.051,'#495d6a')
        f.box(0,y,.109,4.51,1.956,.192,'#637784')
        f.box(0,y-1.03,.227,4.83,.138,.53,'#89969d')
        f.box(0,y+1.032,.243,4.83,.135,.512,'#aab5b8')
        for u in (-1.498,1.498):
            f.pane(u,y,.221,1.632,1.829,'#345269')
            f.pane(u,y+.639,.248,1.574,.464,'#4a6779')
            for x0 in (u-.816,u,u+.816):f.box(x0,y,.266,.056,1.899,.079,'#b9c3c7')
            for yy in (-.919,.394,.919):f.box(u,y+yy,.262,1.64,.058,.083,'#a3b2b8')
    f.box(0,0,.228,4.842,1.326,.404,BLUE)
    f.pane(0,0,.44,4.766,.035,SEAM)
    for sign in (-1,1):
        f.box(sign*2.461,0,.237,.364,5.687,.521,PEARL)
        f.box(sign*.609,0,.49,.077,5.557,.251,'#e2e2db')
        for y in np.linspace(-2.142,2.142,7):
            f.pane(sign*2.461,y,.512,.355,.027,SEAM)
    f.box(0,0,.36,1.143,5.343,.22,'#5c6b78')
    for u in (-.563,.563):
        f.box(u,0,.799,.064,5.539,.703,'#c5cdcf')
        f.box(u,0,1.136,.082,5.536,.076,'#e1e4e3')
    for y in (-2.737,-.953,.926,2.737):f.box(0,y,.827,1.147,.074,.692,'#e1e3df')
    for y in np.linspace(-2.594,2.594,31):
        f.blade(0,y,.861,1.145,1.088,'#e1e6e6')
        f.pane(0,y-.024,1.141,1.088,.052,'#d4d9da')
        for u in (-.59,.59):f.pane(u,y+.016,.849,.044,.058,'#7b8c92')
    f.box(0,0,1.161,.045,5.505,.045,'#ccd2d4')


def _seven(s):
    g=s.static
    g.begin('Building 7 | paired screens, corner panels, west return')
    west=Face(g,97.32,-339.87,-1,0)
    inset(g,BAR,west,3.185,.714,3.636,21.72,PEARL,.603)
    course(g,BAR,21.72,'#a3a6a3','#b5bdc1')
    # Retain the lettering, relief and long window strips on the rounded
    # end from final_xy._seven. Only the old backing mesh is renewed.
    surround(g,ROUND,15.57,'#d4d9d8')
    g.poly(ROUND,15.693,'#9b9d97',.137)
    ring=Polygon([(94,-329.95),(94,-318),(95.978,-313.053),(100.973,-310.89),
                  (106.009,-313.053),(108,-318),(108,-329.95)])
    g.poly(ring.buffer(.134,join_style=2).difference(ring.buffer(-.126,join_style=2)),
           15.888,'#d3d4cc',.294)
    # Six bands on the main bar versus the four rows on the short annexe.
    # Rotation: kit is authored looking north, so no yaw here.
    kit=s.kit('No.7 | paired bays and screen',_north_unit)
    north=Face(g,113.66,-343.84,0,-1)
    for j in range(3):
        for k in range(-2,3):
            s.place(kit,113.66+k*5.329,3.826+j*6.84,-343.84)
    for j in range(4):
        y=[.621,7.24,14.086,20.982][j]
        h=[.914,1.274,1.278,1.582][j]
        north.box(0,y,.239,26.612,h,.501,'#d3d9dc'if j else '#adb5b6')
        north.pane(0,y+.073,.508,26.577,.037,SEAM)
        for u in np.linspace(-13.265,13.265,21):
            north.pane(u,y,.511,.032,h-.03,SEAM)
    for sign in (-1,1):
        u=sign*14.798
        north.box(u,11.081,.224,3.007,21.407,.482,'#a6b7c6')
        for y in np.linspace(1.387,21.481,35):
            north.pane(u,y,.476,2.997,.032,'#788d9b')
        north.pane(u,11.082,.481,.036,21.33,SEAM)
        north.box(sign*13.318,11.031,.392,.148,21.46,.218,'#d5dde0')
    # Dark reveals between recessed shaft windows on the east wall.
    east=Face(g,130,-339.19,1,0)
    for u in np.linspace(-4.524,4.524,7):
        east.pane(u,11.12,.012,.034,21.13,SEAM)
    for j in range(6):
        y=2.118+3.42*j
        for u in (-1.964,1.08):
            glazing(east,u,y,.761,1.628,.032,'#acb8be','#3e5566',False)
            east.box(u,y+1.166,.133,.961,.461,.289,'#b3c1c8')
        for off in (-1.047,.978):
            east.pane(0,y+off,.015,9.277,.028,'#8997a0')
    for j in range(35):east.pane(3.952,1.03+j*.604,.026,1.35,.032,SEAM)
    east.box(4.395,11.074,.092,1.09,21.396,.208,BLUE)
    for y in np.linspace(1.39,21.49,35):east.pane(4.395,y,.209,1.089,.034,SEAM)
    east.box(4.055,1.987,.259,.391,.31,.067,'#af574d')
    south=Face(g,116.16,-330,0,1)
    end=Face(g,91,-333.215,-1,0)
    short=Face(g,127.16,-334.54,0,1)
    flank=Face(g,124.32,-332.27,1,0)
    for j in range(6):
        y=2.117+3.42*j
        for face,span,count in [(south,16.25,5),(short,5.588,2),(end,6.392,2),(flank,4.48,1)]:
            for k in range(count):
                u=(k+.5-count/2)*span/count
                glazing(face,u,y,1.916,1.831,.023,'#b7c3c7','#385361')
            face.pane(0,y+1.528,.02,span,.048,SEAM)
        if j:
            glazing(west,.111,y,2.13,1.904,.024,'#b7c3c6','#3c5864')
        for face in (west,end):
            for u in (-2.812,-1.585,1.585,2.811):face.pane(u,y,.015,.031,3.42,SEAM)
        across=Face(g,94.16,-336.43,0,-1)
        glazing(across,.192,y,2.764,1.955,.035,'#bbc5c9','#436173')
    # Registered west entry in the step of the footprint. Projecting
    # canopy, handrails and leaf widths are indicative.
    portal(west,.456,3.063,3.114,-.592,'#a0acb0')
    west.box(0,3.696,.871,4.337,.183,1.986,'#bec6c7')
    west.box(0,3.763,1.852,4.373,.183,.101,'#e1e0d4')
    for u in (-1.51,1.51):west.box(u,3.524,.75,.072,.162,1.554,'#818c93')
    for i,y in enumerate((.443,.296)):
        west.box(0,y/2-.049,.812+i*1.122,4.423,y+.098,1.675 if not i else .585,'#b4b1a6')
    for u in (-2.117,2.117):
        for t in (.424,1.557):g.pipe(west.p(u,.432,t),west.p(u,1.403,t),.032,'#9ca39e',7)
        g.pipe(west.p(u,1.416,.241),west.p(u,1.416,1.712),.041,'#c1c6bd',7)
    upper=Face(g,101.139,-330,0,1)
    for u in np.linspace(-5.989,5.989,5):
        glazing(upper,u,19.241,1.84,1.963,.03,'#bac2c6','#385c70')
    for y in [16.862,17.324,20.918]:
        upper.pane(0,y,.02,14.181,.037,'#9a9fa1')
    # Behind the annexe the light triangular area may be a low cover or
    # paving. Keep it at grade rather than inventing a skybridge.
    surface(g,Polygon([(108.33,-329.94),(124.19,-329.94),(108.33,-318.07)]),.117,'#c4c2b7',1.52)
    surface(g,box(81.21,-342.068,95.32,-337.673),.151,'#c5c3ba',1.43)
    s.protect(box(81.16,-342.19,97.42,-337.548),'No.7 west landing',.167)
    surface(g,box(90.17,-350.4,93.521,-342.022),.142,'#b9b7ac',1.7)
    s.protect(box(90.17,-350.4,93.521,-342.022),'No.7 return')

def _hand(g,f,u,head,foot,hi,lo):
    for d in np.linspace(head,foot,4):
        y=hi+(lo-hi)*(d-head)/(foot-head)
        g.pipe(f.p(u,y-.165,d),f.p(u,y+.971,d),.038,'#999e9e',7)
        f.box(u,y-.009,d,.155,.077,.167,'#737c80')
    for k in range(6):
        h=.167+k*.16
        g.pipe(f.p(u,hi+h,head),f.p(u,lo+h,foot),.046 if k==5 else .022,
               '#dadad0'if k==5 else '#bbc0bd',7)


def _hall(s):
    g=s.static
    g.begin('Academic hall | grey masonry, east stairs and metal grating')
    door=Face(g,190,Z,1,0)
    inset(g,HALL,door,4.475,.821,5.148,9.778,BRICK,.697)
    course(g,HALL,9.778,'#777875','#999584',.314)
    # The brick auditorium and the flat-roofed rear link read separately.
    surround(g,LINK,11.547,'stone:#916d63')
    course(g,LINK,11.547,'#96938b','#a19787',.254)
    for u in (Face(g,153,-312.59,-1,0),Face(g,168,-311.989,1,0)):
        for j in range(3):
            for k in range(-1,2):
                glazing(u,4.26*k,2.36+j*3.699,2.186,1.764,.048,'#b0aaa1','#43616d')
    back=Face(g,179,-319,0,1)
    for k in range(-2,3):
        for h in (3.05,6.91):glazing(back,k*4.225,h,1.84,1.806)
    # Full-height corner return at the edge of the short south link.
    g.poly(box(154.01,-305.245,165.99,-304.961),11.43,'stone:#817673',11.61)
    # The deep band below the cap is lighter than the dark brick returns.
    for face,span in ((door,23),(Face(g,174.5,-342,0,-1),31),
                      (Face(g,159,-331,-1,0),22),(back,22)):
        offset=-.43 if face is door else 0
        face.box(offset,9.421,.222,span+.384,.852,.644,'#cecabd')
        face.box(offset,9.861,.32,span+.924,.28,.968,'#afb4b5')
        face.box(offset,8.971,.188,span+.48,.11,.794,'#b2b29f')
        for i in np.linspace(-span/2+.287,span/2-.287,round(span/1.46)+1):
            face.pane(i+offset,9.427,.562,.032,.812,'#878681')
            face.pane(i+offset,9.867,.822,.029,.257,'#777e82')
    north=Face(g,174.5,-342,0,-1)
    for u in (-12.742,12.742):
        for y in (3.122,7.018):
            glazing(north,u,y,1.908,1.997,.036,'#bfc4bc','#2d4655')
    for u in (-5.54,5.54):
        north.box(u,4.762,.071,.573,8.457,.293,'#c5c7c3')
        for y in np.arange(.905,8.77,1.173):north.pane(u,y,.23,.567,.039,SEAM)
    # Recessed dark mortar strips on the blue-grey return. Avoid overlaying
    # the windows, interrupt the two sets of joints at the lobby frame.
    for j in range(52):
        y=.887+j*.155
        for u in (-8.133,8.133):door.pane(u,y,.016,5.353,.027,'#686467')
        north.pane(0,y,.018,22.206,.024,'#6a6668')
    for u in (-4.565,-3.216,3.216,4.565):
        door.box(u,4.95,.235,.641,8.08,.695,'#cdc9bc')
        for y in np.linspace(1.556,8.405,6):door.pane(u,y,.593,.638,.027,'#978d84')
    portal(door,TERRACE+.014,4.314,3.602,-.644,'#9fa1a0','#2e464d')
    for u in (-3.85,3.85):
        door.box(u,3.214,.073,.918,3.586,.101,'#b7b09f')
        door.box(u,3.187,.28,.82,2.758,.154,'#e1dfcf')
        for q in np.linspace(2.058,4.349,8):door.pane(u,q,.366,.713,.042,'#b9b2a1')
    door.box(0,5.066,1.185,8.002,.286,2.599,'#c3c2b4')
    door.box(0,5.131,2.488,8.116,.198,.154,'#d1d4d1')
    door.box(0,5.198,1.193,7.917,.067,2.274,'#7b9395')
    for u in (-2.921,-.971,.971,2.921):door.box(u,4.852,1.291,.065,.155,2.435,'#a6a7a0')
    # Three narrow, deeply shaded panes behind the horizontal metal blades.
    for u in (-2.197,0,2.197):
        glazing(door,u,7.005,1.427,3.296,.022,'#979793','#2f4656')
        for sign in (-1,1):
            door.box(u+sign*.814,7.031,.356,.085,3.614,.797,'#c4c3b6')
        for k in range(10):
            y=5.637+k*.318
            door.blade(u,y,.382,.967,1.838,'#c7c7ba')
            door.pane(u,y-.042,.973,1.823,.083,'#ddd7c9')
    for u in (-3.187,3.187,-1.14,1.14):door.box(u,4.923,1.454,.173,.061,.231,'#f0e6c2')
    # Seven visible risers, lower landing and an upper platform set off by
    # raised beds. All steps bear to grade, including the space under rails.
    low=.171
    depth,going,count=3.627,.391,7
    rise=(TERRACE-low)/count
    door.box(0,(TERRACE-.232)/2,1.768,10.514,TERRACE+.232,3.742,'stone:#a69f96')
    for i in range(count):
        h=TERRACE-i*rise
        d=depth+i*going
        door.box(0,(h-.21)/2,d+going/2,7.03,h+.21,going+.007,'stone:#b2aca2')
        door.box(0,h-.033,d+going-.033,7.079,.063,.139,'#d1cfc6')
    for sign in (-1,1):
        _hand(g,door,sign*3.388,depth+.202,depth+(count-.176)*going,TERRACE+.027,low+.162)
        for k in range(6):
            a=TERRACE+.17+.16*k
            g.pipe(door.p(sign*3.363,a,3.579),door.p(sign*3.388,a+.028,depth+.207),
                   .044 if k==5 else .025,'#c7cac3',6)
        _hand(g,door,sign*5.143,.34,3.583,TERRACE,TERRACE)
        for u in (3.366,4.348,5.14):
            g.pipe(door.p(sign*u,TERRACE-.026,3.579),door.p(sign*u,TERRACE+.981,3.579),.037,'#bcbfbc',7)
        for k in range(6):
            g.pipe(door.p(sign*3.363,TERRACE+.17+.16*k,3.579),
                   door.p(sign*5.171,TERRACE+.17+.16*k,3.579),.037,'#c7cac3',6)
        door.box(sign*4.631,.422,4.982,1.994,.804,2.674,'stone:#777071')
        door.box(sign*4.631,.836,4.982,2.063,.125,2.743,'#a7a297')
        door.box(sign*4.631,.918,4.982,1.837,.048,2.547,'#665b4a')
        for k in range(3):
            p=door.p(sign*(4.512+.12*(k%2)),1.192+.18*(k%2),4.211+k*.724)
            g.orb(*p,.751,.679,.743,'carved:#527336' if k!=1 else 'carved:#547c42',10,6)
    # Connect to the east walkway. Keep the pair of trees framing the steps
    # in soil, never in the line of the stair.
    beds=[]
    for i in (1353,1354,1355,1356):
        x,_,z=map(float,s.inst[3][i])
        assert 197.91<x<200.12
        q=box(x-.947,z-.986,x+.947,z+.986)
        beds.append(q)
        g.poly(q,.183,'stone:#6e7c4b',.349)
        g.poly(q.buffer(.11,join_style=2).difference(q),.229,'stone:#aaa69b',.165)
    apron=Polygon([(190,-342),(193.1,-342),(193.1,-350.4),(201.3,-350.4),
                   (202.83,-348.768),(202.83,-311.106),(197.52,-311.106),
                   (193.243,-319.123),(190,-319.123)])
    surface(g,apron.difference(unary_union(beds)),low,'#c1c2bc',1.578)
    s.protect(box(190.03,Z-3.688,202.73,Z+3.688),'Hall east flight')
    g.poly(box(190.1,-342,192.904,-336.252),.45,'stone:#7c7170',.601)
    g.poly(box(190.291,-341.83,192.74,-336.43),.491,'#708447',.097)
    for j in range(9):s.place('Privet',191.232,.395,-341.196+j*.533,j,.688+.1*cos(j))


def _stakes(s):
    # The panorama shows thin young ginkgos on three wooden stays. Resize
    # the original paired components together and update accessor bounds.
    from sitekit import array
    inds=np.arange(889,899)
    assert np.allclose(s.inst[3][inds][:,[0,2]],s.inst[4][inds][:,[0,2]])
    for i in (3,4):
        attrs=s.d['nodes'][i]['extensions']['EXT_mesh_gpu_instancing']['attributes']
        acc=attrs['SCALE']
        old=array(s.d,s.b,acc)
        assert old.flags.writeable
        ratios=(.396,.477,.396) if i==3 else (.352,.636,.352)
        old[inds]*=np.array(ratios,dtype='f')
        s.d['accessors'][acc].update(min=old.min(0).tolist(),max=old.max(0).tolist())
        if i==4:
            s.inst[i][inds,1]=.096+.5*old[inds,1]
        else:
            s.inst[i][inds,1]=.231+.62*s.inst[i][inds,1]
    g=s.static
    for i in inds:
        x,y,z=map(float,s.inst[4][i])
        for j in range(3):
            ang=2*pi*j/3+.204*i
            a=(x+.946*cos(ang),.083,z+.946*sin(ang))
            b=(x+.094*cos(ang),2.387,z+.094*sin(ang))
            g.pipe(a,b,.049,'#855735',6)
            g.pipe(tuple(np.array(a)*.298+np.array(b)*.702),b,.056,'#346566',6)
            for h in (.438,1.851):
                r=.946-(h-.083)/2.304*.852
                g.pipe((x+r*cos(ang),h,z+r*sin(ang)),
                       (x+r*cos(ang+2*pi/3),h,z+r*sin(ang+2*pi/3)),.035,'#936441',6)
        g.post(x,z,2.222,2.524,.157,'#436d62',8)


def _verge(s):
    g=s.static
    g.begin('Campus north road | tree pits, kerb and planting')
    _stakes(s)
    holes=[]
    for i in range(889,899):
        x,_,z=map(float,s.inst[3][i])
        assert -354<z<-350
        p=box(x-.904,z-.861,x+.904,z+.861)
        g.poly(p,.143,'#777e50',.356)
        g.poly(p.buffer(.114,join_style=2).difference(p),.203,'#aead9f',.281)
        holes.append(p)
    walk=box(82.063,-355.888,201.306,-350.288).difference(unary_union(holes))
    surface(g,walk,.169,'#bfbfb8',2.421)
    g.poly(box(82.015,-355.966,201.391,-355.716),.215,'stone:#aaa9a4',.264)
    for i in (101.47,129.31,158.83,186.24):
        g.box(i,.207,-355.534,1.078,.076,.313,'#535e61')
        for k in range(9):
            g.flat(i-.471+k*.119,-355.538,.054,.31,.254,'#818789')
    for x,z,X,Z in [(128.572,-346.556,132.291,-345.312),
                    (155.32,-343.666,157.097,-334.297),
                    (160.025,-345.181,186.339,-343.949),
                    (108.271,-346.808,120.352,-345.324)]:
        q=box(x,z,X,Z)
        g.poly(q,.207,'#6b7a44',.436)
        g.poly(q.buffer(.127,join_style=2).difference(q),.298,'#a5a293',.472)
        n=round(max(X-x,Z-z)/.74)
        for j in range(n):
            u=(j+.5)/n
            X0,Z0=(x+(X-x)*u,(z+Z)/2)if X-x>Z-z else((x+X)/2,z+(Z-z)*u)
            s.place('Privet',X0,.118,Z0,.71*j,.718+.104*cos(j))
    surface(g,box(133.171,-350.366,137.766,-331.325),.144,'#b1b3ae',1.57)
    surface(g,box(124.213,-333.827,133.213,-331.364),.121,'#b6b9af',1.38)
    surface(g,Polygon([(115.978,-326.55),(118.608,-324.929),(125.652,-331.49),
                       (124.271,-333.826)]),.135,'#b8b9ac',1.29)
    s.protect(box(133.163,-350.345,137.774,-331.311),'Campus north side path')

def build(s):
    assert s.key=='xueyuan'
    # The library north wing at z=-305 has its own bays, cap and base.
    # Retire the old return only, leaving that adjoining shell in place.
    def own(l,h,c):
        return (l[:,2]<-305.17)|(h[:,2]>-304.99)|((l[:,2]==-305)&(h[:,1]==16))
    replaced=replace(s,{
        'seven':((90.82,-343.19,130.2,-310.82,.049,16.03),1222,None),
        'hall':((152.79,-342.22,190.2,-304.82,.049,16.31),1132,own),
        'ledge':((81.99,-353.18,192.01,-350.81,.245,.337),12,None),
        },'No.7 and academic hall | two old shells and the suspended strip of pavement')
    _seven(s)
    _hall(s)
    _verge(s)
    s.notes.append(dict(section='Campus North Road | paired bays and east landing',
                        evidence='evidence/walk-arts.json',replaced=replaced))
    return views(REC,'walkarts')


def catalog(byid,add,ref,pose):
    b=attach(byid,ref,REC,'L107',['seven','west','plan','lettering','bar'],'ARTS')
    metadata(b,BAR.union(ROUND),22.06,
        '北面有六排开窗，白色格栅跨两层。东侧是两列窄窗，西面入口在转折处。南端弧墙保留金色院名。',
        '北面上部和东端依全景，低层部分有树遮挡。南侧牌字参照历史照片。西面门扇、楼高和屋面接缝为估计。',
        ['七号楼西面','七号楼北面','人文楼','公共管理学院楼'],
        roof='北侧长屋面两端分别退进，西南的低翼连着折边屋顶和弧形外墙。',
        status='北面与东端有实景',latestChange='重画北面跨层百叶、东面窄窗和西侧入口退位。')
    b=attach(byid,ref,REC,'XY-E-ARCH',['auditorium','east','archive','plan'],'ARTS')
    metadata(b,HALL.union(LINK),11.901,
        '学术交流厅东门前有宽台阶、金属栏杆和花台，门上是横向格栅。北侧灰砖墙上有白框短窗，屋顶边缘有浅色檐带。',
        '东门和北面以全景为据。台阶数量、栏杆间距、树木位置与南侧连接段高度为近似值。未推定档案馆日常通行口。',
        ['学术交流厅东门','学术交流厅','学术交流厅台阶'],
        target=[174.5,4.59,-330.75],roof='灰色平顶南接窄翼，两段高度不同。',
        status='东面和校园北路转角有实景',level='direct',latestChange='按全景区分灰砖厅和南侧连接段，接通东门踏步和路面。')
    c=byid['东部附属建筑-03']
    metadata(c,LINK,11.901,'灰砖厅西南侧的窄翼与图书馆北配楼相邻。',
        '连接段的高度及背面窗格为近似值。与交流厅共用同一模型。',
        target=[160.51,5.11,-312.43],position='学术交流厅西南，图书馆北配楼以北。')
    c['sourceIds']=list(dict.fromkeys([*c['sourceIds'],'WALK.ARTS.ARCHIVE']))
