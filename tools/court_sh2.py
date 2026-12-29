"""Shahe western laboratories 5-7. North rim and the court at the lake.

Use the winter photograph for the recessed windows and low white hoops.
Use the elevated overview for the tall wing. Do not infer a room layout
or present-day access from the dark strips at either end.
"""
from pathlib import Path
from collections import Counter
import json
import numpy as np
from sitekit import rect
from refine_sh import _Face

FILE='evidence/court-sh2.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
PALE='#d3d4ce'
PLINTH='#969b94'
DARK='steel:#505b60'
GRANITE='#93948d'
JNT='#a0a7a6'
SILVER='steel:#9ba4a3'


def _masks(lo,hi):
    x,y,z=lo.T
    X,Y,Z=hi.T
    def layer(a,b,along,end,origin,mn,mx,top):
        # Only earlier exterior window paint, caps and floating bay blocks.
        # The structural plane, long courses, roof and adjoining faces stay.
        mid=(a>origin+.073)&(b<origin+.189)&(y>.816)&(Y<top)
        boxes=(a>origin+.091)&(b<origin+.817)&(y>.732)&(Y<1.558)
        return (mid|boxes)&(along>mn)&(end<mx)
    return {
      '7N':layer(-Z,-z,x,X,-94.,-134.59,-87.41,31.48),
      '7E':layer(x,X,z,Z,-86.,95.41,114.59,31.48),
      '5E':layer(x,X,z,Z,-91.,140.412,157.587,19.871),
      '5N':layer(-Z,-z,x,X,-139.,-141.151,-92.413,19.871),
      # The old end battens would otherwise cut through the first narrow
      # glazed opening. Keep the structural wall behind both battens.
      '5Ntrim':(x>-92.46)&(X<-92.225)&(z>138.646)&(Z<139.027)&
               (y>.161)&(Y<20.556)&((y<.17)|(y>20.546)),
      '6Etrim':(x>-137.031)&(X<-136.647)&(z>133.531)&(Z<133.775)&
               (y>.161)&(Y<20.556)&((y<.17)|(y>20.546)),
      '6E':layer(x,X,z,Z,-137.,114.865,134.565,19.871),
    }


def _retire(s):
    counts=Counter()
    def select(material,tri,lo,hi,mid):
        parts=_masks(lo,hi)
        for k,q in parts.items():
            counts[k]+=int(q.sum())
        return np.logical_or.reduce(tuple(parts.values()))
    s.edit({53,54},select,'SHAHE-567-public-window-grids')
    assert counts=={'7N':1194,'7E':540,'5E':254,'5N':842,'6E':334,'5Ntrim':12,'6Etrim':12},counts
    return dict(counts)


def _panel(f,a,b,low,high,depth,colour,columns=1,rows=1,base=.02):
    w,h=b-a,high-low
    u,y=(a+b)/2,(low+high)/2
    f.block(u,y,(depth+base)/2,w,h,depth-base,colour)
    for i in range(1,columns):
        f.pane(a+w*i/columns,y,depth+.009,.018,h,JNT)
    for j in range(1,rows):
        f.pane(u,low+h*j/rows,depth+.012,w,.019,JNT)


def _light(f,a,b,low,high,d,glass,n=3):
    # Aperture edge, see-through colour, inset metal subframe and transom.
    u,y=(a+b)/2,(low+high)/2
    w,h=b-a,high-low
    f.pane(u,y,d,w,h,'#334344')
    f.pane(u,y,d+.022,w-.117,h-.122,glass)
    for side in (a+.024,b-.024):
        f.pane(side,y,d+.043,.046,h,DARK)
    for k in range(1,n):
        f.pane(a+w*k/n,y,d+.056,.063,h-.067,'#485356')
    f.pane(u,high-h*.239,d+.053,w-.045,.061,'#4f5d60')
    f.pane(u,low+.111,d+.042,w-.052,.028,'#879191')


def _strip(f,a,b,lo,hi,d,div,wide=2):
    # Dark stair glazing is a continuous vertical line viewed obliquely.
    # No internal landings are drawn.
    u=(a+b)/2
    w=b-a
    f.block(u,(lo+hi)/2,d-.044,w,hi-lo,.106,'#27383f')
    pitch=(hi-lo)/div
    for j in range(div):
        y=lo+pitch*j
        for k in range(wide):
            f.pane(a+w*(k+.5)/wide,y+pitch/2,d+.026,w/wide-.064,pitch-.078,
                   ('pane:#314751','pane:#30434b','pane:#394f56')[(j+k)%3])
        f.block(u,y+.021,d+.051,w,.063,.097,'#4e555b')
    for x in (a+.05,b-.05):
        f.block(x,(lo+hi)/2,d+.08,.077,hi-lo,.178,DARK)
    for k in range(1,wide):
        f.block(a+w*k/wide,(lo+hi)/2,d+.089,.062,hi-lo,.116,DARK)


def _bays(f,spans,y0,pitch,opening,rows,groups,top,heavy=False,portals=()):
    # Horizontal structure is offset in front of the actual glazed bays.
    # The infill below the window is grey in both independent court views.
    a,b=spans[0],spans[-1]
    tw=.68 if heavy else .563
    face=.674 if heavy else .623
    low=.125
    tones=('pane:#425960','pane:#50636b','pane:#415660','pane:#475e65')
    for r in range(rows):
        y=y0+r*pitch
        A,B=y-opening/2,y+opening/2
        if r==0 and portals:
            A=.332
        _panel(f,a-tw/2,b+tw/2,low,A,face,PALE,
               max(1,round((b-a)/2.37)),1 if A-low<1.59 else 2)
        f.block((a+b)/2,A+.018,face+.007,b-a+tw,.059,.07,'#b8bbb5')
        f.block((a+b)/2,B-.021,face-.121,b-a+tw,.082,.294,'#aeb1ab')
        for j,(p,q,n) in enumerate(zip(spans,spans[1:],groups)):
            left,right=p+tw*.5,q-tw*.5
            # Thin panel joints sit on the solid outer piers only.
            if not j:
                _panel(f,p-tw*.5,p+tw*.5,A-.006,B+.009,face+.021,PALE,1,3)
            _panel(f,q-tw*.5,q+tw*.5,A-.006,B+.009,face+.021,PALE,1,3)
            u=(left+right)*.5
            w=right-left
            f.block(u,(A+B)/2,.165,w,B-A,.182,'#8d928e')
            if r==0 and j in portals:
                # The 2021 campus note confirms two north entrances only.
                # Their offsets within the shaded bottom course are estimates.
                _door(f,u,3.117,A,B-.13,.324)
                for sign in (-1,1):
                    c=u+sign*(1.597+w/2)*.5
                    _light(f,c-(w*.5-1.695)/2,c+(w*.5-1.695)/2,
                           A+.079,B-.071,.313,'pane:#475e61',2)
                f.block(u,A-.087,.732,w+.332,.170,1.427,'#b8b9b0')
                f.block(u,A-.135,1.513,w+.486,.114,.427,'#a2a59d')
                continue
            jamb=.228 if n==1 else .179
            mullion=.446 if n>1 else 0
            width=(w-jamb*2-mullion*(n-1))/n
            sill=A+(.847 if heavy else .759)
            for k in range(n):
                l=left+jamb+k*(width+mullion)
                _light(f,l,l+width,sill,B-.09,.283,tones[(j+k+r)%4],3 if width>2.25 else 2)
                f.block(l+width*.5,sill-.052,.391,width+.094,.101,.305,'#9a9f9a')
                f.pane(l+width*.5,A+.419,.285,.021,sill-A-.083,'#757f7b')
            if n==2:
                f.block(u,(B+A)/2,.355,mullion-.066,B-A,.224,GRANITE)
                for v in (.33,.67):
                    f.pane(u,A+(B-A)*v,.475,mullion-.075,.019,'#707a79')
            # Dark reveals bed the two end jambs into the cladding.
            for sign in (-1,1):
                f.block(u+sign*(w/2-.045),(A+B)*.5,.429,.082,B-A,.348,'#999e99')
        low=B
    _panel(f,a-tw/2,b+tw/2,low,top,face,PALE,max(1,round((b-a)/1.837)),2)
    f.block((a+b)/2,top+.032,face-.122,b-a+tw+.058,.089,.476,'#dadbd1')


def _door(f,x,width,b,h,d):
    # Two principal leaves with a glazed lintel, shadow liner and threshold.
    dh=min(h-.423,b+2.471)
    f.block(x,(b+h)/2,d-.061,width,h-b,.127,'#364347')
    for i in (-1,1):
        u=x+i*width*.25
        f.pane(u,(h+dh)/2,d+.038,width/2-.091,h-dh-.069,'pane:#3a545b')
        f.pane(u,(dh+b)/2,d+.039,width/2-.095,dh-b-.123,'pane:#3c5359')
        f.block(u,b+1.011,d+.075,width/2-.039,.098,.057,SILVER)
        t=x+i*.116
        for y in (b+.855,b+1.479):
            f.g.pipe(f.p(t,y,d+.072),f.p(t,y,d+.187),.017,SILVER,7)
        f.g.pipe(f.p(t,b+.817,d+.184),f.p(t,b+1.514,d+.184),.024,SILVER,8)
    for u in (x-width/2,x,x+width/2):
        f.block(u,(b+h)/2,d+.064,.073,h-b,.1,'#788586')
    for y in (b+.043,dh,h-.018):
        f.block(x,y,d+.088,width+.022,.079,.117,'#879394')


def _seven(g):
    g.begin('JK213 | seven north rows above the shaded base')
    # At right in the view from the main building, four wide paired
    # recesses terminate at a single narrower field in front of the west cap.
    f=_Face(g,-86,94,'north')
    _bays(f,(9.573,17.775,25.966,34.145,42.332,46.379),
          2.136,3.927,3.101,8,(2,2,2,2,1),32.721,True,(0,3))
    # The steps in the skyline are distinct in both the late light and
    # the panorama. Encase only the existing two end roof projections.
    for a,b,h,z in ((-.37,9.267,35.661,100.37),(46.679,50.427,35.408,101.26)):
        east=a<0
        center=-86-(a+b)*.5
        g.box(center,(h+32.378)/2,(93.914+z)/2,b-a,h-32.378,z-93.914,'#c8ccc9')
        g.box(center,h+.019,(93.519+z)/2,b-a+.094,.127,z-93.463,'#d6d7ce')
        start,end=(.451,2.634) if east else (47.52,49.684)
        _panel(f,a,start,.144,h,.717,PALE,1,26,-.17)
        _panel(f,end,b,.148,h,.725,PALE,5 if east else 1,26,-.16)
        _strip(f,start,end,.551,h-.384,.403,18)
        _panel(f,start,end,h-.384,h,.56,PALE,2)
        f.block((start+end)/2,.351,.551,end-start,.433,.482,PLINTH)
        if east:
            f.block((end+b)/2,.443,.749,b-end,.564,.105,PLINTH)
    g.begin('JK213 | mostly solid east return facing the motto tree')
    # Width is read from the registered plan. The long window strips on
    # this side of the earlier continuous template have no winter-photo match.
    e=_Face(g,-86,116,'east')
    _panel(e,-.146,9.179,.143,32.746,.423,'#c7ccca',7,25)
    _strip(e,9.179,10.917,.479,32.452,.216,16)
    _panel(e,9.179,10.917,32.451,32.78,.385,PALE)
    _panel(e,10.917,15.672,.147,32.773,.536,'#d1d3cd',4,25)
    _panel(e,15.672,22.527,.142,35.651,.631,PALE,5,27)
    for a,b in ((-.153,9.179),(10.915,15.676),(15.671,22.537)):
        e.block((a+b)/2,.47,.517 if a<10 else .62,b-a,.615,.185,PLINTH)
    # Join the notch at the top of the east end to the flat roof behind it.
    e.block(7.761,32.763,.187,15.763,.135,.815,'#d8d9d1')
    # Isolated plaque visible between branches. Its small type cannot be read.
    e.block(21.231,3.054,.665,.992,.574,.095,'#979f9a')
    e.pane(21.231,3.054,.721,.953,.537,'#e1e1d9')
    e.pane(21.236,3.104,.73,.655,.053,'#797e7c')
    g.begin('JK213 | north walk and entrance platforms')
    g.poly(rect(-136.447,91.419,-85.426,94.039),.175,'tile:#bcbcb2',.295)
    for x in np.arange(-135.789,-85.766,1.961):
        g.flat(x,92.74,.021,2.531,.183,'#939995')
    for z in (91.786,93.128):
        g.flat(-111.24,z,49.23,.025,.190,'#a7aaa4')
    g.poly(rect(-85.761,91.475,-85.275,115.976),.168,'walk:#b3b5aa',.268)


def _five(g):
    g.begin('JK211 | canopy, side door and segmented corner strip')
    # On the left of the east-facing panels in the summer panorama is
    # the taller strip. The short canopy is further right, towards the court.
    f=_Face(g,-91,159,'east')
    _panel(f,-.063,6.409,.124,20.91,.554,'#ced1ca',5,16,-.048)
    _strip(f,6.409,9.373,.439,20.577,.223,11)
    _panel(f,6.409,9.373,20.577,20.901,.584,PALE)
    _panel(f,9.373,18.78,3.229,20.908,.54,PALE,7,14)
    _panel(f,9.373,11.254,.201,3.252,.552,PALE,2,2)
    _panel(f,13.524,18.78,.197,3.249,.557,PALE,4,2)
    _strip(f,18.78,19.823,.426,20.614,.216,12,1)
    _panel(f,18.78,19.823,20.614,20.907,.534,PALE)
    _panel(f,19.823,20.461,.142,20.908,.556,PALE,1,16)
    for a,b in ((-.053,6.409),(9.376,11.254),(13.524,18.78)):
        f.block((a+b)*.5,.442,.567,b-a,.529,.071,PLINTH)
    f.block(10.17,20.939,.271,20.712,.144,.73,'#d7d6cb')
    _door(f,12.387,2.231,.337,3.225,.198)
    f.block(12.391,.251,.957,3.656,.208,1.611,'#c1c1b9')
    f.block(12.391,.186,1.919,3.974,.084,.421,'#a3a69e')
    f.block(12.39,.337,1.744,3.691,.041,.096,'#919792')
    # Slim projecting glass canopy with dark aluminium edges and two tied ends.
    f.block(12.39,3.586,1.139,3.747,.093,1.59,'skin:#799095')
    for d in (.535,1.302,1.926):
        f.block(12.39,3.592,d,3.801,.106,.085,DARK)
    for i in range(5):
        x=10.529+i*.931
        f.block(x,3.573,1.171,.062,.094,1.538,DARK)
        if i in (0,4):
            f.beam((x,4.115,.524),(x,3.625,1.873),.034,.036,SILVER)
            f.block(x,4.174,.588,.102,.232,.111,DARK)
    g.begin('JK211 | paired lights facing the northern grass court')
    n=_Face(g,-91,139,'north')
    # The narrow light beside the corner can be separated from the wider
    # apertures in the angled view. Far apertures are partially obscured.
    _bays(n,(.305,2.603,9.615,16.584,23.533,30.488,37.452,44.381,52.339),
          2.717,4.954,3.874,4,(1,2,2,2,2,2,2,2),20.902)
    _panel(n,-.548,.058,.162,20.92,.651,PALE,1,16)
    # The canopy abuts the existing narrow sidewalk at the east end.
    g.poly(rect(-91.092,143.667,-85.741,149.744),.163,'tile:#bcbcb4',.271)
    for z in np.arange(144.224,149.606,.919):
        g.flat(-88.326,z,5.029,.022,.169,'#9b9e96')
    for x in (-89.239,-87.589,-86.307):
        g.flat(x,146.685,.018,6.018,.174,'#949a98')


def _six(g):
    g.begin('JK212 | paired return windows and glazed corner')
    e=_Face(g,-137,135,'east')
    _bays(e,(.363,4.646,11.657,18.621),2.717,4.954,3.874,4,(1,2,2),20.901)
    # In the winter photograph the glazing turns at the recess between
    # the wings. Keep the 4 m jog already present on the two plan outlines.
    f=_Face(g,-144,139,'east')
    _strip(f,.266,3.773,.713,20.621,.413,16,3)
    for i in (0,1,2,3):
        f.block(2.021,5.036+i*4.94,.467,3.573,.229,.189,'#718181')
    for u in (.133,3.887):
        f.block(u,10.565,.347,.242,20.677,.733,PALE)
    f.block(2.023,20.792,.413,3.979,.433,.788,PALE)
    south=_Face(g,-144,135,'south')
    for i in range(4):
        c=2.717+4.954*i
        _light(south,.347,6.674,c-1.169,c+1.788,.318,'pane:#475e61',5)
        south.block(3.518,c-1.588,.28,6.931,.847,.413,'#979a94')
        south.block(3.518,c+2.278,.343,7.139,1.039,.571,PALE)
    for u in (.202,6.872):
        south.block(u,10.538,.325,.373,20.775,.671,PALE)
    south.block(3.518,20.532,.311,7.112,.771,.769,PALE)
    g.poly(rect(-143.855,135.043,-136.589,138.935),.164,'tile:#b3b5ae',.237)


def _racks(g):
    # Low white loop stands. They follow the building side of the paved
    # border, leaving its outer side and the middle grass panel unobstructed.
    g.begin('JK211 and JK212 | low white cycle stands on two court edges')
    metal='steel:#cfd3ca'
    def row(f,n):
        length=(n-1)*.676+.535
        for d in (.048,.812):
            f.block(0,.228,d,length,.093,.075,metal)
            for u in (-length*.468,0,length*.468):
                f.block(u,.202,d,.198,.091,.155,'#868c87')
        for i in range(n):
            u=-length/2+.2675+i*.676
            # A real folded hoop at each position instead of a planar line.
            profile=((.038,.222),(.14,.51),(.253,.701),(.364,.745),
                     (.499,.748),(.626,.675),(.731,.499),(.823,.221))
            for (d,y),(D,Y) in zip(profile,profile[1:]):
                f.beam((u,y,d),(u,Y,D),.037,.043,metal)
    for x,n in ((-126.71,9),(-117.81,9),(-109.06,8),(-101.16,7)):
        row(_Face(g,x,138.036,'north'),n)
    for z in (121.711,129.916):
        row(_Face(g,-135.794,z,'east'),7)
    # A short curved lamp is seen at the mouth of the court. Its exact
    # location and the support pad dimension are estimated.
    x,z=-93.442,134.419
    g.box(x,.254,z,.506,.214,.474,'#989d97')
    g.post(x,z,.285,1.047,.104,SILVER,9)
    g.post(x,z,.965,5.868,.073,'#bcc3c0',9)
    arm=((0,5.785),(.015,6.189),(.087,6.525),(.237,6.807),(.408,6.957),(.662,7.093),(.889,7.104))
    for (a,b),(c,d) in zip(arm,arm[1:]):
        g.pipe((x+a,b,z),(x+c,d,z),.061,'#c1c4bf',8)
    g.orb(x+.981,7.111,z,.399,.103,.129,'steel:#8e9392',9,4)
    g.orb(x+1.051,7.065,z,.298,.079,.131,'#e2dfcd',8,4)
    g.poly(rect(-93.783,134.037,-93.115,135.51),.188,'tile:#b1b2a9',.311)


def catalog(byid,add,ref,pose):
    five,six,seven=[byid[k] for k in ('JK211','JK212','JK213')]
    five['facade']='北面朝向草地，窗台下有灰色板，靠东角有一列窄窗。东面浅色墙板间有一条深色玻璃带，短檐下面是小门。'
    five['limits']='结合校训树视角与校图判断入口所在的墙面。四排窗对应院子一侧的可见部分，门宽、雨棚支架和被树冠遮住的分格是估计值。'
    six['facade']='从五号楼北面往西看，六号楼的外墙有四排内收的窗，靠内角的窄窗与较宽的窗组之间隔着浅色立柱。'
    six['limits']='依据冬季校训树照片，将浅色横梁和灰窗台定位到朝院的短翼。树木遮住的底层窗式、内角玻璃和车架数量按相邻位置估计。'
    seven['facade']='面向主楼，两端的竖窗高出中央横檐。四组大开间与西边一组窄开间之间有白色立柱。东侧朝校训树的端墙以浅色板为主。'
    seven['roof']='中间的屋面较低，北侧两端有高出的短墙。两端高度及檐口位置取自俯视照片的相对比例。'
    seven['limits']='改造资料提到第八层。窗组依据主楼方向的日落和夜景，竖窗分段与顶端高差按照片估计。两处北门有历史文字记录，树冠遮住门扇，具体位置不可用作通行指引。'
    seven['top']=35.75
    ref('SH.N7.HISTORY',SRC['notes']['title'],SRC['notes']['url'],SRC['notes']['observation'],'2021')
    if 'SH.N7.HISTORY' not in seven['sourceIds']:
        seven['sourceIds'].append('SH.N7.HISTORY')


def build(s):
    if s.key!='shahe':
        return []
    counts=_retire(s)
    _seven(s.static)
    _five(s.static)
    _six(s.static)
    _racks(s.static)
    s.notes.append(dict(section='Shahe | laboratory north court and tall wing',evidence=FILE,
        oldTemplateTriangles=counts,
        note='保留原有屋面、楼体、院落铺地边线和行道树。重做朝院窗洞、东端门与竖窗，按北面日夜照片错开两个端墙高度。'))
    rows=[
      ('JK213','主楼方向看七号实验楼','seven-north',[-111.2,17.177,101.44],[-70.3,39.28,-7.61],25,1.47,'dusk',
       '两头的深色竖窗都高出中间的平檐。北面横窗从左到右有四组宽开间和最右侧的一组短窗。'),
      ('JK213','北面两端的深色竖窗','seven-tower',[-111.42,17.963,93.84],[-108.347,15.779,48.03],46,1.47,'night',
       '靠东的竖窗旁有一段宽墙，西端竖窗旁的墙则较窄。底层门组按树冠后可见的深色轮廓估计。'),
      ('JK213','从窗间柱看横窗分组','seven-frame',[-104.41,20.778,93.4],[-98.783,18.915,80.64],41,1.43,'dusk',
       '浅色竖柱之间有并排的两组窗，靠窗台的下半段是灰色板。内框和横档按同组建筑的窗格估计。'),
      ('JK213','校训树一侧的浅色端墙','seven-east',[-85.68,18.44,103.4],[-55.536,9.749,81.258],58,1.45,'winter',
       '从校训树一侧回望，浅色墙板占了东端大半面墙，中间留一条深色的竖向窗带。北侧端墙高出屋面。'),
      ('JK211','东端短檐和竖向玻璃','five-east',[-90.98,5.533,146.741],[-77.45,2.217,142.51],48,1.44,'summer',
       '从南湖旁的校道看过来，深色玻璃带旁有一个挑出墙面的小雨棚。檐下小门的位置由校训树全景推定。'),
      ('JK211','短檐下的双扇门','five-door',[-90.57,2.517,146.52],[-83.073,1.891,149.092],42,1.37,'summer',
       '小门退在短雨棚下，侧边是浅色方板墙。门扇、窄台和雨棚拉杆的尺寸按同组建筑估计。'),
      ('JK211','五号与六号楼的院角','court',[-120.58,7.32,133.96],[-87.49,2.157,128.7],44,1.44,'winter',
       '面向院内，左侧是五号实验楼，尽头是六号实验楼。两面墙的灰色窗台和浅色横梁在玻璃转角交接。'),
      ('JK211','草坪边的白色车架','racks',[-114,3.287,136.27],[-99.111,2.112,131.339],47,1.44,'winter',
       '冬季照片中，白色金属车架沿草地外侧排开，临草坪的一侧留出步行带。'),
      ('JK212','朝院的窄窗与成对宽窗','six',[-136.583,9.961,126.74],[-110.22,2.812,128.99],47,1.44,'winter',
       '六号实验楼朝院一面，靠近南端的窄开间旁是较宽的窗组。窗下灰板和转角玻璃依据冬照估计。')]
    return [dict(id=key,title=title,code='refine-obs-courtsh2-'+code,
        target=t,eye=e,fov=angle,aspect=aspect,url=SRC[src]['url'],
        sourceTitle=SRC[src]['title'],description=desc)
        for key,title,code,t,e,angle,aspect,src,desc in rows]
