"""Shahe teaching buildings. Public-facing thresholds and the Boyuan court.

All dimensions are estimated in the existing campus coordinate system.
Retain the stair, inclines, four courtyard planters and original gallery
structure. The two photographic door states are not access information.
"""
from collections import Counter
from math import pi,cos,sin
from pathlib import Path
import json
import numpy as np
from sitekit import Geometry
from refine_sh import _Face
import entry_sh

FILE='evidence/field-sh.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
HALLS=((280.095,9.97),(215.715,10.35))
COURT=(202.36,207.96,213.56,219.16)
FRAME='#524c45'
DARK='#393b3d'
PULL='steel:#676864'
EDGE='steel:#a39b89'
PAVING='tile:#c6c2b8'


def _retire_portals(s):
    # Remove both previous door designs, down to their original jambs.
    # The broad header, upper glazing, old plaque and portal floors remain.
    def mask(mat,t,lo,hi,c):
        span=np.zeros(len(t),bool)
        for z,w in HALLS:
            span |= (lo[:,2]>z-w*.5+.004)&(hi[:,2]<z+w*.5-.004)
        return (span&(lo[:,0]>35.795)&(hi[:,0]<37.795)&
                (lo[:,1]>.616)&(hi[:,1]<4.478))
    record=len(s.strip)
    s.edit({53,57},mask,'shahe-west-hall-frames')
    base=sum(r['removed'] for r in s.strip[record:])
    assert base==1704,base
    # The later front pass also included steps and a ramp. Only match its
    # door panels and trim. The replacement slope has already been built.
    g=s.static
    old=Geometry(s.key)
    for number,(z,span) in enumerate(HALLS,1):
        entry_sh._west(old,number,z,span)
    removed=0
    for colour,pieces in old.parts.items():
        if colour in ('#736756','#7b6f5e','#75797a','#656764'):
            continue
        counts=Counter(q.tobytes() for q in pieces)
        left=[]
        for q in g.parts[colour]:
            key=q.tobytes()
            if counts.get(key,0):
                counts[key]-=1
                removed+=len(q)
            else:
                left.append(q)
        assert not +counts,colour
        if left:
            g.parts[colour]=left
        else:
            del g.parts[colour]
    assert removed==1800,removed
    for key in ('sh-J1','sh-J2'):
        g.stats[key]-=removed//2
    return base,removed


def _leaf(f,left,right,index,opened):
    # Rigid leaf rotated around its outside hinge. A single angle supplies
    # both sides, the horizontal handle and the two short return posts.
    hinge=left if index%2==0 else right
    theta=opened*pi/180
    cs,sn=cos(theta),sin(theta)
    def p(u,y,d=0.):
        t=u-hinge
        return f.p(hinge+t*cs-d*sn,y,.957+t*sn+d*cs)
    def section(a,b,y,Y,d,D,col):
        v=[p(u,h,q) for u in (a,b) for h in (y,Y) for q in (d,D)]
        for a,b,c,r in ((0,2,6,4),(1,5,7,3),(0,1,3,2),(4,6,7,5),
                        (0,4,5,1),(2,3,7,6)):
            f.g.quad(v[a],v[b],v[c],v[r],col)
    # The weighted bronze extrusions are visibly deeper than the fixed
    # lights. The centre joint is narrow enough to retain the paired leaves.
    a,b=left+.014,right-.014
    for u in (a,b-.078):
        section(u,u+.078,.721,3.564,-.041,.044,FRAME)
        section(u+.017,u+.028,.743,3.55,.044,.055,'#938b79')
    for y,Y in ((.721,.834),(1.929,2.068),(3.46,3.564)):
        section(a+.078,b-.078,y,Y,-.04,.043,FRAME)
        section(a+.083,b-.083,Y-.029,Y-.008,.049,.059,'#938574')
    for y,Y in ((.826,1.937),(2.066,3.472)):
        section(a+.076,b-.076,y,Y,-.013,.013,'pane:#192a2e')
    for h in (.964,1.275,2.618,3.235):
        x=hinge+(.043 if index%2==0 else -.043)
        f.g.pipe(p(x,h-.074,.063),p(x,h+.074,.063),.018,'#393832',7)
    for u in (a+.168,b-.168):
        f.g.pipe(p(u,1.987,.044),p(u,1.987,.161),.023,PULL,8)
    f.g.pipe(p(a+.154,1.987,.156),p(b-.154,1.987,.156),.025,PULL,10)
    if opened:
        f.g.pipe(p(a+.154,1.987,-.126),p(b-.154,1.987,-.126),.024,PULL,8)
        for u in (a+.168,b-.168):
            f.g.pipe(p(u,1.987,-.126),p(u,1.987,-.044),.022,PULL,7)
    else:
        u=a+.12 if index%2==0 else b-.12
        section(u-.02,u+.02,2.137,2.261,.028,.048,'#b1afa6')


def _west(g,number,z,span):
    g.begin('Shahe | J%d west threshold'%number)
    f=_Face(g,37.69,z,'west')
    w=span*.772
    # Keep a neutral backing. Nothing is inferred about rooms behind the
    # open leaf. The band above the frame is part of the old stone soffit.
    f.block(0,2.517,-.223,span-.01,3.69,.181,'#172328')
    f.block(0,.746,.873,w+.071,.063,.46,'#938e84')
    if number==1:
        # The gap behind the open leaf is shaded glass. The visible return
        # follows the fixed jamb, with no passage modelled beyond the plane.
        f.pane(-w*.183,2.121,-.122,w*.144,2.757,'#334445')
        f.pane(-w*.151,2.121,-.091,.047,2.757,'#656861')
        f.pane(-w*.183,1.018,-.089,w*.144,.138,'#535955')
        f.block(-w*.183,.693,.429,w*.14,.058,.937,'#82776b')
    f.block(0,3.601,.94,w+.032,.084,.139,'#4b4a42')
    f.pane(0,3.704,.918,w+.033,.148,'pane:#2d4149')
    # Front box frame: pale stone reveal with dark brushed-metal cladding,
    # shadow groove below the head, small vertical joints on the short sides.
    half=w*.5
    for sign in (-1,1):
        u=sign*(half+.132)
        f.block(u,2.451,1.364,.257,3.51,.986,'#b2a692')
        f.block(u,2.548,1.872,.241,3.694,.078,FRAME)
        f.block(u+sign*.12,2.541,1.333,.029,3.692,1.087,'#63594e')
        f.pane(u-sign*.084,2.548,1.926,.025,3.683,'#9e9885')
        for h in (1.272,3.588):
            f.pane(u,h,1.933,.223,.013,'#333539')
        for h in (.804,3.264,4.258):
            for k in (-1,1):
                f.g.pipe(f.p(u+.078*k,h,1.909),f.p(u+.078*k,h,1.925),.012,EDGE,6)
        # Fixed outer pocket between the structural wall and the door box.
        a=half+.282
        b=span*.5-.048
        f.pane(sign*(a+b)/2,2.533,.096,b-a,3.671,'pane:#263a43')
        for v in (a,b):
            f.block(sign*v,2.515,.132,.056,3.638,.086,'#4d504c')
        for y in (.809,3.765):
            f.pane(sign*(a+b)/2,y,.202,b-a,.057,DARK)
    f.block(0,4.06,1.269,w+.456,.589,1.036,'#63594d')
    f.block(0,4.294,1.832,w+.483,.198,.159,'steel:#6d6459')
    f.block(0,4.128,1.748,w-.036,.103,.095,'#252623')
    f.block(0,3.917,1.781,w-.088,.313,.103,'#4d473e')
    for u in (-half+.051,half-.051):
        f.block(u,2.331,.962,.078,3.211,.127,DARK)
    # Two fixed lights either side of the central four leaves. Secondary
    # lights behind the outer jambs sit on a different plane.
    centre=w*.247
    for s in (-1,1):
        for j in (0,1):
            u=s*(centre+(half-centre)*(j+.5)/2)
            f.pane(u,2.128,.924,(half-centre)/2,2.801,'pane:#1b3035')
        for u in (centre,(half+centre)/2):
            f.block(s*u,2.198,.971,.076,2.934,.103,'#52524d')
        for h in (.829,2.015,3.512):
            f.block(s*(half+centre)/2,h,.964,half-centre-.119,.092,.093,FRAME)
    # 2018 photograph: the north leaf of J1 is partly open. On J2 all
    # four leaves face the west square. No temporary banner is retained.
    pitch=centre/2
    for index in range(4):
        _leaf(f,-centre+index*pitch,-centre+(index+1)*pitch,index,
              65. if index==0 and number==1 else 0.)
    if number==1:
        f.block(-span/2+.083,1.913,.442,.139,.51,.272,'#545b58')
        f.block(-span/2+.081,2.023,.602,.129,.104,.054,'#b1b9b4')
    # A thin dark reveal separates the tall portal from the glass. The
    # existing curtain and its six vertical lights stay in place.
    f.pane(0,4.429,1.575,span-.048,.066,'#80776b')
    for j in (-1,1):
        f.block(j*(span*.5-.087),12.606,.089,.089,15.536,.263,'#5c5c56')


def _retire_court(s):
    # Old glass occupied exactly the same planes as the supporting columns.
    # Select only the two outward layers; the shared structural frames stay.
    counts=Counter()
    def glazing(mat,t,lo,hi,c):
        west=((lo[:,2]>234.94)&(hi[:,2]<261.38)&(hi[:,1]<19.91)&
              (lo[:,0]>78.904)&(hi[:,0]<78.973))
        east=((lo[:,2]>235.292)&(hi[:,2]<261.469)&(hi[:,1]<16.01)&
              (lo[:,0]>106.15)&(hi[:,0]<106.214))
        mask=(lo[:,1]>4.8)&(west|east)
        counts['glass']+=int(mask.sum())
        return mask
    def objects(mat,t,lo,hi,c):
        # Keep the stone rim, soil and edging of each square planter.
        plants=np.zeros(len(t),bool)
        for z in COURT:
            trunk=((lo[:,0]>92.912)&(hi[:,0]<93.128)&(lo[:,2]>z-.12)&(hi[:,2]<z+.12))
            plants |= ((lo[:,0]>91.45)&(hi[:,0]<94.59)&(lo[:,2]>z-1.51)&
                       (hi[:,2]<z+1.51)&(lo[:,1]>.36)&(hi[:,1]<3.1)&
                       ((lo[:,1]>1.64)|trunk))
        # The north face of the gallery had a straight guard through every
        # landing. Its south guard, stringers and flights remain untouched.
        rear=((lo[:,2]>235.272)&(hi[:,2]<235.399)&(lo[:,1]>4.75)&
              (hi[:,1]<16.44)&(lo[:,0]>79.1)&(hi[:,0]<106.0))
        # Replace only the ground slab's top, not the adjacent raised deck.
        floor=((abs(lo[:,1]-.242)<.00012)&(abs(hi[:,1]-.242)<.00012)&
               (abs(lo[:,0]-74.30)<.0002)&(abs(hi[:,0]-111.)<.0002)&
               (abs(lo[:,2]-229.855)<.0002)&(abs(hi[:,2]-262.325)<.0002))
        # Old hairline strips protruded through a single solid brown board.
        # Keep the deck sides and the legs. Retire all 60 grooves as units.
        deck=((lo[:,0]>85.47)&(hi[:,0]<99.336)&(lo[:,2]>241.4)&
              (hi[:,2]<250.82)&(lo[:,1]>.49)&(hi[:,1]<.529))
        deck &= ((hi[:,0]-lo[:,0]>13.72)|
                 ((lo[:,0]<85.51)|(hi[:,0]>99.28))&(hi[:,2]-lo[:,2]<.013))
        for key,val in (('crowns',plants),('rails',rear),('paving',floor),('deck',deck)):
            counts[key]+=int(val.sum())
        return plants|rear|floor|deck
    s.edit({54},glazing,'sh-boyuan-coincident-panes')
    s.edit({53},objects,'sh-boyuan-landing-rails-and-planters')
    assert counts==dict(glass=322,crowns=480,rails=792,paving=2,deck=722),counts
    return dict(counts)


def _blue(g):
    g.begin('Boyuan | separated blue gallery panes')
    # The old pillars terminate at x=78.915 and 106.205. Leave the new
    # surface 56 mm in front of each. The solid mullions are farther out.
    for x,z,w,stories,side in [(79.07,248.16,26.42,4,'east'),(106.05,248.38,26.16,3,'west')]:
        f=_Face(g,x,z,side)
        pitch=w/22
        for j in range(stories):
            y=4.79+3.9*j
            palette=(('pane:#456d81','pane:#4a7584','pane:#456e7f') if not j else
                     ('pane:#467996','pane:#4c819e','pane:#3f6f8b'))
            for i in range(22):
                u=(i-10.5)*pitch
                f.pane(u,y+2.063,-.099,pitch-.024,2.682,palette[(i//3+j)%3])
                f.pane(u,y+.384,-.094,pitch-.03,.708,'pane:#85a4ac')
                f.pane(u,y+.734,-.033,pitch-.126,.047,'#687982')
                if i%5 in (1,3):
                    f.pane(u,y+.126,-.069,.154,.031,'#c4cecf')
            f.pane(0,y+3.377,-.075,w-.041,.074,'#5d717a')


def _rail(g,x,X,z,y):
    mat='#586366'
    for height,thick,deep in ((.168,.032,.033),(.465,.032,.033),(.733,.032,.033),(.99,.084,.104)):
        g.box((x+X)/2,y+height,z,X-x,thick,deep,mat)
    for u in np.linspace(x+.022,X-.022,max(2,1+round((X-x)/1.58))):
        g.box(u,y+.49,z,.057,1.003,.057,mat)


def _stair_ends(g):
    # The retained half landing ends at z=234.40. The gallery starts at
    # 235.19. Bridge those 79 cm between the longitudinal side rails.
    g.begin('Boyuan | steel stair junctions')
    for j,y in enumerate((4.79,8.69,12.59,16.49)):
        a,b=95.14,96.82
        z,Z=234.40,235.19
        Y=y-.0065 if j<3 else y+.131
        # The roof cap is higher than the three regular intermediate floors.
        g.quad((a,y+.006,z),(a,Y,Z),(b,Y,Z),(b,y+.006,z),'#818b8c')
        g.quad((a,y-.165,z),(b,y-.165,z),(b,Y-.171,Z),(a,Y-.171,Z),'#535f62')
        for u in (a,b):
            g.quad((u,y-.165,z),(u,y+.006,z),(u,Y,Z),(u,Y-.171,Z),'#697779')
            rail=u+.051 if u==a else u-.09
            g.box(rail,.5*(Y+y)+.462,234.829,.048,.985,.048,'#53636c')
            for dy in (.467,.742,.986):
                g.beam((rail,y+dy,z-.103),(rail,Y+dy,Z+.163),.054,.049,'#505b61')
        if j<3:
            _rail(g,79.229,a+.064,235.336,y)
            _rail(g,b-.105,105.931,235.336,y)
        # Underside of each flight in the public panorama: steel edge and
        # cross ties under the stair treads. Retain the existing two flights.
        lo=.28 if not j else y-3.90
        for k in (0,1):
            sign=2*k-1
            for ix in (1,4,7,10,12):
                x=92.16+sign*(ix/13-.5)*6.08
                zz=232.56-.94*sign
                h=lo+(k+ix/13)*(y-lo)*.5-.182
                g.box(x,h,zz,.066,.092,1.608,'#47545d')
    for x in (88.30,96.02):
        for z in (230.79,234.33):
            g.box(x,.274,z,.476,.068,.425,'#586065')
            for u in (-1,1):
                for v in (-1,1):
                    g.post(x+u*.166,z+v*.143,.301,.343,.023,'#a9a7a2',6)
    # A pair of short dark posts flanks the base in the campus tour.
    for x in (87.291,97.091):
        g.post(x,234.727,.238,1.021,.088,'#636f74',8)
        g.post(x,234.727,1.013,1.063,.095,'#9ca5a0',8)
    # Cross-joints distinguish the cladding on the two tall support piers.
    for x in (87.16,97.94):
        f=_Face(g,x,238.416,'south')
        f.pane(0,8.459,.011,.697,16.55,'pier:#b9bdbd')
        for k in range(1,13):
            f.pane(0,.258+k*1.298,.024,.694,.014,'#989f9f')
    for j,y in enumerate((4.79,8.69,12.59,16.49)):
        # Round recessed downlights in the softer concrete soffits. The
        # middle beam is deeper under the third level.
        for start,end,n in ((79.4,86.85,3),(87.58,97.56,4),(98.324,105.64,3)):
            for u in np.linspace(start+1.24,end-1.24,n):
                z=236.891
                base=y-(1.033 if j==1 else .9945) if j<3 else y-.546
                g.post(u,z,base-.012,base+.027,.124,'#969e9c',10)
                g.post(u,z,base-.024,base-.009,.092,'#eeecdc',10)


def _returns(g):
    # Door-sized recesses and much smaller squared openings can be seen
    # beneath both returns. Their uses are not identified in the photograph.
    g.begin('Boyuan | stone plinths and square openings')
    for west,x,z in ((True,80.06,231.66),(False,106.08,232.60)):
        sign=1 if west else -1
        f=_Face(g,x,z-3.458,'east' if west else 'west')
        f.block(0,2.384,.131,6.921,4.418,.174,'#a4a397')
        for i in range(5):
            for j in range(7):
                f.pane((i-2)*1.381, .539+.618*j,.237,1.367,.604,
                       ('#c6c5c0','#c4c3be','#c7c7c1')[(i+2*j)%3])
        for u in (sign*2.032,):
            f.block(u,1.878,.259,.783,.632,.094,'#93938a')
            f.pane(u,1.885,.312,.651,.527,'#495359')
            for j in range(4):
                f.pane(u,1.704+j*.107,.333,.616,.029,'#6c7475')
        f.block(-sign*1.622,1.713,.258,1.122,2.941,.111,'#918f86')
        f.pane(-sign*1.622,1.713,.328,1.017,2.812,'#5f5a52')
        f.pane(-sign*1.622,3.055,.341,.973,.058,'#444943')
        f.block(0,.337,.257,6.902,.178,.089,'#898984')
        # A short return wraps the end of the pale cladding onto the inner
        # end walls, stopping at the original supports.
        g.box(x-sign*.277,2.34,z+.038,.926,4.192,.101,'lining:#c2c3bc')


def _tree(g):
    # A clipped canopy softens the outline without changing the four
    # almost-square green marks in the aerial. Species is unknown.
    g.post(0,0,-.034,1.415,.089,'#72614e',8)
    for k in range(4):
        a=k*pi*.5+.281
        g.pipe((0,.694,0),(.61*cos(a),1.344,.61*sin(a)),.046,'#645443',6)
    shades=('hedge:#6d8a3f','hedge:#658644','hedge:#78984b','hedge:#5f7b40')
    for i in (-1,0,1):
        for j in (-1,0,1):
            x=.816*i+.06*cos(2*j+i)
            z=.827*j+.076*sin(i+3*j)
            g.orb(x,1.778+.055*sin(i+j),z,.716,.674,.674,shades[(i+2*j)%4],7,4)
            g.orb(x*.941,2.031+.058*cos(i+j),z*.968,.652,.523,.647,shades[(i+3*j+1)%4],7,4)
            # Place each tuft on a parent clump, never out in open air.
            for k in range(6):
                a=k*pi/3+.205*(i+j)
                rise=.486 if k%2 else .282
                g.orb(x+.481*cos(a),1.803+rise,z+.481*sin(a),
                      .267,.229,.248,shades[(i+j+k)%4],5,3)


def _walk(s):
    g=s.static
    g.begin('Boyuan | paving and four planters')
    g.flat(92.65,246.09,36.70,32.47,.242,PAVING)
    # Individual planks meet at narrow seams. The two halves of the deck
    # interrupt the joints at slightly different positions in each run.
    g.flat(92.40,246.10,13.81,9.24,.498,'#70463a')
    for j in range(60):
        z=241.48+(j+.5)*.154
        split=90.779+((j*11)%17)*.203
        for a,b,k in ((85.50,split-.005,0),(split+.005,99.30,1)):
            tone=('walk:#855244','walk:#895447','walk:#885744','walk:#825143')[(3*j+k+j//4)%4]
            g.flat((a+b)/2,z,b-a,.151,.509,tone)
    s.place('Twin bins',98.137,.241,239.024,scale=.942)
    for x in (87.427,97.373):
        for z in (244.06,248.14):
            for side in (-1,1):
                g.box(x+side*.101,1.802,z,.017,.902,.111,'#edcb67')
                g.box(x,1.802,z+side*.101,.111,.902,.017,'#edcb67')
                g.box(x+side*.099,1.334,z,.018,.04,.116,'#686d65')
                g.box(x,1.334,z+side*.099,.116,.04,.018,'#686d65')
    key=s.kit('Teaching walk | square crowns',_tree)
    for j,z in enumerate(COURT):
        s.place(key,93.02,.465,z,angle=j*pi/2+.023*(j%2),scale=(.992,.958,1.027,.976)[j])
        for i in range(7):
            a=i*2*pi/7
            g.orb(93.02+.719*cos(a),.46,z+.727*sin(a),.263,.132,.239,
                  ('hedge:#677b48','hedge:#627f41')[i%2],5,3)
    # Shallow timber edges across the two gaps between the original benches.
    for sign in (-1,1):
        z=246.1+sign*4.696
        g.box(92.4,.311,z,3.119,.158,.262,'#866151')
        g.box(92.4,.408,z,3.126,.043,.282,'#906958')
        for j in range(1,7):
            g.flat(90.836+j*.446,z,.011,.254,.436,'#543d36')


def catalog(byid,add,ref,pose):
    # Centre the map label on the name wall instead of the empty forecourt.
    byid['SH-SG']['target']=[-3.4,3.21,426.63]
    one,two=byid['JK202'],byid['JK203']
    one['entryInfo']='西门有四扇横把手玻璃门，两侧是固定玻璃。照片中左边一扇向外打开，北侧坡道通向门前平台。'
    two['entryInfo']='从大钟广场看，框内有四扇横把手门。坡道在右侧，左侧的铜牌按 2018 年照片保留。'
    one['limits']+='门扇开启角度按当时照片估计，不表示实时通行状态。'
    byid['JK205']['limits']+='院内的四处种植池按俯视影像定位，树种与修剪高度未核实。'


def build(s):
    if s.key!='shahe':
        return []
    base,panels=_retire_portals(s)
    for i,(z,w) in enumerate(HALLS,1):
        _west(s.static,i,z,w)
    counts=_retire_court(s)
    _blue(s.static)
    _stair_ends(s.static)
    _returns(s.static)
    _walk(s)
    s.notes.append(dict(section='Shahe | teaching entrances and Boyuan',evidence=FILE,
                        oldWestDoors=base,retiredOverlays=panels,court=counts,
                        note='保留西门平台和坡道、博苑原有结构、木座椅与树池。'))
    views=[
        ('JK202','一号教学楼西门的半开门扇','j1-door',[36.875,2.375,279.212],[29.728,1.823,276.497],42,1.34,'SH-J1',
         '一号教学楼西门中间是四扇横把手门。照片中北侧一扇朝广场打开，外侧深色包边和内侧浅色立框在转角交接。'),
        ('JK203','二号教学楼的双层门框','j2-case',[36.78,2.636,215.46],[22.889,1.78,214.695],39,1.42,'SH-J2',
         '二号教学楼西门的深色门框在石材檐板下向外伸出。中间四扇门配横把手，左右各有固定玻璃。'),
        ('JK203','博苑木平台与北廊','terrace',[92.72,3.737,237.936],[93.521,2.231,249.91],70,1.44,'BO-VR',
         '从博苑木平台望向北廊，两根浅色长柱之间能看见深色的折返钢梯，廊下的灯嵌在梁底。'),
        ('JK203','钢梯背面的接台','landing',[95.77,5.334,234.786],[98.623,7.964,231.733],52,1.39,'BO-VR',
         '折返梯的东端平台与外廊相接。栏杆在接口处分开，接台进深和栏杆尺寸按现有楼板位置估计。'),
        ('JK202','博苑西廊蓝玻璃','curtain',[79.104,8.138,248.256],[91.901,2.071,244.538],65,1.38,'BO-P',
         '木平台西侧是架空的蓝玻璃连廊，宽的透明窗下接一条浅色窗带。上方檐架留有连续开口。'),
        ('JK205','四号楼南端的架空廊','plinth',[105.868,2.122,228.996],[98.739,1.769,234.088],58,1.35,'BO-VR',
         '朝向博苑的架空层下段以浅色墙板收边。窄长凹口和小方口的位置依据全景估计。'),
        ('JK205','二号与四号楼间的树池','trees',[93.746,1.931,213.123],[88.276,1.65,225.133],52,1.35,'ART.MID',
         '两侧连廊之间沿南北方向排列四处方形树池。树冠轮廓按俯视影像复原，枝叶形状为示意。')
    ]
    return [dict(id=key,title=title,code='refine-obs-fieldsh-'+code,
                 target=t,eye=e,fov=fov,aspect=aspect,url=SRC[src]['url'],
                 sourceTitle=SRC[src]['title'],description=note)
            for key,title,code,t,e,fov,aspect,src,note in views]
