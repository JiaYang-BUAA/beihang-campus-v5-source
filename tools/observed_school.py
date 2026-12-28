"""Photo-checked details for the Shahe classroom group.

The Beihang Star and Shenzhou keep the existing X/Z anchors. Neither the
elevation of the stone nor the position of the work is a survey control.
"""
from math import cos, sin, pi
from pathlib import Path
import json

DATA = json.loads((Path(__file__).resolve().parents[1]/'evidence/observed-school.json').read_text('utf-8-sig'))
SRC = DATA['sources']
SHIP = DATA['reconstruction']['SH-SZ']
CX,CZ = DATA['reconstruction']['SH-STAR']['centerXZ']
SPHERE = (CX+.397,3.905,CZ-.061)
RADIUS = .278
WINGS = [(SHIP['westMasonryX'],1),(SHIP['eastMasonryX'],-1)]
FOOTPRINT = [(-2.12,-.037),(-1.91,-.516),(-1.27,-.707),(.462,-.617),
             (1.19,-.155),(.89,.468),(-.146,.709),(-1.726,.527)]


def catalog(byid,add,ref,pose):
    b = byid['SH-STAR']
    # Widths correspond to the bevelled stone below, not the model of the
    # former round pedestal. Preserve the original point and east orientation.
    shell = [[round(CX+v,4),round(CZ-u,4)] for u,v in FOOTPRINT]
    area = .5*abs(sum(x*Z-X*z for (x,z),(X,Z) in zip(shell,shell[1:]+shell[:1])))
    b.update(top=round(SPHERE[1]+RADIUS,3),target=[CX,2.09,CZ],
             bounds=[-43.86,260.58,-42.22,264.12],foot=[dict(shell=shell)],area=round(area,2),
             status='草坪内位置推定',level='direct',
             position='沙河中心广场西侧草坪，靠近大钟广场西南角。',
             facade='从小路向草坪看，暗色宽带从低矮的棱面基座向上回卷。两层扁盘上方是一道倾斜的环，金球靠在环的一侧。',
             limits='校区大事记记载落成仪式在中心广场西侧草坪。保留原来估计的位置，具体落点、背面弧度与高度仍待实测。',
             review='2012 年落成现场照和 2025 年的近照从不同方向显示了弯折的宽带、扁盘、倾斜环和球体。',
             geometryUpdated=True)
    b['work']=b['latestChange']='根据落成照片和近景重建棱面基座、回卷的宽带、扁盘与顶端偏心金球，补草坪边界和林下地被。'
    b['sourceIds']=list(dict.fromkeys(['ART.ARCH','SH-26',*b['sourceIds']]))
    byid['SH-SZ']['top']=3.236
    byid['SH-SZ']['review']='校方记录确认教学楼群南侧草坪。实拍能对上后方三排九列窄窗和左右两翼的白框、灰砖与成对小窗，底座位置仍由影像推定。'


def _retire(s):
    """Remove two complete predecessor objects and only the selected sash inserts."""
    import numpy as np
    def keep_walls(mat,t,l,h,c):
        out = np.zeros(len(t),bool)
        if mat in (53,61):
            # All of the metal and both plinths fall inside a small isolated
            # box. Keep the plaza, underlying ground and every nearby tree.
            out |= ((l[:,0]>=CX-1.741)&(h[:,0]<=CX+1.741)
                   &(l[:,2]>=CZ-2.041)&(h[:,2]<=CZ+2.041)
                   &(l[:,1]>.131)&(h[:,1]<4.232))
        if mat in (53,54):
            near = ((l[:,2]>275.48)&(h[:,2]<283.61)&(l[:,1]>1.527)&(h[:,1]<18.806)
                    &((abs(c[:,0]-WINGS[0][0])<.38)|(abs(c[:,0]-WINGS[1][0])<.38)))
            idx = np.flatnonzero(near)
            if len(idx):
                # The original tilted leaves ran through the wall, up to
                # .216 m behind it at their feet. Select by both jamb endpoints
                # to avoid removing lintels, side reveals and mortar courses.
                z = t[idx,:,2]
                widths = [.3935] if mat==53 else [.3545,.3745]
                for centre in SHIP['windowZ']:
                    for w in widths:
                        out[idx] |= (abs(abs(z-centre)-w)<.0001).all(1)
        return out
    s.edit({53,54,61},keep_walls,'sh-school-star-and-inner-casement-inserts')


def _windows(g):
    """The paired windows face the low roof along the Shenzhou viewing axis."""
    g.begin('SH-SZ | opening sashes, fixed transoms and folded stays')
    # Both dates show a mix of open and closed panes. The opening angles are
    # illustrative. The nine rear bays used as photo controls are untouched.
    open_sashes = {(1,2,2):35,(1,3,0):48,(1,4,1):29,(1,1,1):28,
                   (-1,1,0):48,(-1,2,0):53,(-1,2,3):35,(-1,3,1):33}
    frames = '#514f48'
    for x,d in WINGS:
        for row,y in enumerate(SHIP['windowY']):
            for col,z in enumerate(SHIP['windowZ']):
                a = open_sashes.get((d,row,col),0)*pi/180
                # Facade coordinate d points INTO the courtyard.
                g.box(x+.089*d,y+.721,z,.025,.436,.733,'#47616b')
                if not a:
                    g.box(x+.094*d,y-.259,z,.023,1.396,.733,
                          ('#465966','#364c57','#566c73')[(row+2*col+(1 if d<0 else 0))%3])
                    continue
                q = 1 if col%2==0 else -1
                A = (x+.184*d,z-.35*q)
                B = (A[0]+d*sin(a)*.70,A[1]+q*cos(a)*.70)
                # The interior backing and existing horizontal mullion remain.
                # No full pane sits behind an opened leaf.
                for X,Z in (A,B):
                    g.box(X,y-.259,Z,.042,1.387,.042,frames)
                for yy in (y-.935,y+.421):
                    g.beam((A[0],yy,A[1]),(B[0],yy,B[1]),.044,.043,frames)
                g.beam((A[0],y-.257,A[1]),(B[0],y-.257,B[1]),.019,1.315,
                       '#8c927d' if d<0 else '#526669')
                for yy in (y-.764,y+.236):
                    g.post(A[0],A[1],yy-.06,yy+.06,.028,'#87887d',6)
                # Folded stay below the leaf. Both ends remain outside the masonry.
                g.pipe((x+.134*d,y-.906,z+.146*q),
                       (A[0]*.32+B[0]*.68,y-.894,A[1]*.32+B[1]*.68),
                       .009,'#838680',5)


def _flower(g):
    # Small clusters on separate stems keep the ground legible at close range.
    for i in range(7):
        a = i*2.39996
        x,z = .058*i*cos(a),.058*i*sin(a)
        h = .14+.077*cos(i*1.76)
        g.raw([(x-.034,-.06,z),(x+.034,-.06,z),(x+.052,h,z+.072)],
              [[0,1,2]],'#608044')
        g.raw([(x-.03,h-.016,z+.034),(x+.07,h-.021,z+.056),
               (x+.058,h+.031,z+.008),(x+.025,h+.007,z+.112)],
              [[0,1,2],[1,3,2],[3,0,2]],'#e7e6cd')



def _world(u,y,v):
    # Looking towards the laboratory buildings from the east.
    return (CX+v,y,CZ-u)


def _skin(g,rings,palette,closed=False):
    """Connect successive polygonal cross sections. Wind the two ends oppositely."""
    n = len(rings[0])
    for a,b in zip(rings,rings[1:]+(rings[:1] if closed else [])):
        for i in range(n):
            j = (i+1)%n
            g.quad(a[i],a[j],b[j],b[i],palette[i%len(palette)])
    if not closed:
        for i in range(n//2-1):
            j = n-i-1
            a,b = rings[0],rings[-1]
            g.quad(a[i],a[j],a[j-1],a[i+1],palette[-1])
            g.quad(b[i],b[i+1],b[j-1],b[j],palette[-1])


def _ribbon(g,pairs,bow,thickness):
    """Interpret paired image rail controls as a curved, forged metal strip.

    The first two coordinates are on the 543 by 720 colour reference. The
    third is a local estimate of depth from the other angle at the unveiling.
    """
    import numpy as np
    def point(u,v,d):
        return np.array(_world((u-267)*.0086,.113+(676-v)*.0086,d))
    rows = np.array([[point(*p[:3]),point(*p[3:])] for p in pairs])
    section = []
    seq = np.concatenate([rows[:1],rows,rows[-1:]])
    for a,b,c,d in zip(seq,seq[1:],seq[2:],seq[3:]):
        for t in (0,.2,.4,.6,.8):
            section.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t))
    section.append(rows[-1])
    profiles = []
    for i,(a,b) in enumerate(section):
        rise = bow*(.48+.52*sin(i*pi/(len(section)-1)))
        top = [a*(1-t)+b*t+[4*rise*t*(1-t),0.,0.] for t in (0,.07,.33,.67,.93,1)]
        bottom = [p-[thickness,0.,0.] for p in reversed(top)]
        profiles.append(top+bottom)
    _skin(g,profiles,['steel:#776658','steel:#50423a','steel:#433934','steel:#54463d',
                      'steel:#77685c','steel:#615348','steel:#4b4038','steel:#423832',
                      'steel:#453a34','steel:#53473c','steel:#61554b','steel:#756556'])


def _disc(g,u,y,v,r,depth,slope,h):
    # A shallow elliptical lens, with a fine rounded edge and a raised shoulder.
    profile = [(.108,-.61),(.422,-.69),(.765,-.52),(.968,-.164),
               (1.,-.012),(.991,.139),(.742,.284),(.356,.761),(.108,.821)]
    rings = []
    for j in range(56):
        a = 2*pi*j/56
        ring = []
        for k,t in profile:
            du = k*r*cos(a)
            dv = k*depth*sin(a)
            ring.append(_world(u+du,y+du*slope-.053*dv+t*h,v+dv))
        rings.append(ring)
    _skin(g,rings,['steel:#453a34','steel:#483b34','steel:#6c5746','steel:#8b7768',
                    'steel:#948477','steel:#6c5b4d','steel:#56483f','steel:#453a33','steel:#473b33'],True)


def _orbital_ring(g):
    # Keep a clear hole below the gold sphere. The top arc leans away and
    # the near edge rises behind the sphere. Each face has a narrow bevel.
    rings = []
    angle = .49
    c,s = cos(angle),sin(angle)
    profile = [(.674,.252,-.071),(.681,.267,-.011),(.661,.257,.064),
               (.542,.203,.102),(.337,.125,.053),(.321,.117,-.019),
               (.356,.128,-.079),(.542,.201,-.1)]
    for j in range(60):
        a = 2*pi*j/60
        ring = []
        for ru,ry,v in profile:
            t,h = ru*cos(a),ry*sin(a)
            ring.append(_world(.356+c*t-s*h,3.63+s*t+c*h,.068+.206*sin(a)+v))
        rings.append(ring)
    _skin(g,rings,['steel:#66554a','steel:#766152','steel:#7f6c5e','steel:#58483f',
                   'steel:#3c3531','steel:#433b33','steel:#584a3f','steel:#64574c'],True)
    g.orb(*SPHERE,RADIUS,RADIUS,RADIUS,'steel:#c89b4f',36,18)


def _star(g):
    g.begin('SH-STAR | faceted footing and two asymmetric curled bands')
    # The two independent views show a low, elongated plinth with bevelled
    # ends and an off-centre anchorage. It sits on the same lawn as before.
    rings = [[_world(-.35+(u+.35)*r,y,v*r) for u,v in FOOTPRINT]
             for r,y in [(.98,.058),(1,.209),(.992,.268),(.921,.339)]]
    for lo,hi in zip(rings,rings[1:]):
        for j in range(8):
            k = (j+1)%8
            g.quad(lo[j],lo[k],hi[k],hi[j],('#4b4540','#55504b','#47433f')[j%3])
    for i in range(1,7):
        g.raw(rings[-1],[[0,i,i+1]],'#605950')
    # Broad rear arm. The two lips do not close the crescent of daylight.
    _ribbon(g,[(151,651,-.13,203,651,-.15),(236,581,-.29,293,588,-.198),
               (300,523,-.224,365,534,-.21),(332,478,-.175,392,488,-.26),
               (303,452,-.21,382,434,-.163),(211,441,-.229,269,405,-.264),
               (124,416,-.1,135,391,-.15)],.115,.204)
    # Near, rolled foot and overhanging return below the lower disk.
    _ribbon(g,[(110,651,.087,177,651,.053),(158,608,.161,235,625,.134),
               (244,556,.244,296,585,.236),(282,523,.319,324,546,.282),
               (266,507,.391,311,475,.324),(218,512,.47,240,464,.378),
               (181,507,.497,185,493,.45)],.081,.157)
    _ribbon(g,[(256,477,.163,321,465,.12),(282,459,.135,333,438,.15),
               (253,428,.139,316,412,.112),(164,398,.162,260,404,.264)],.084,.16)
    g.begin('SH-STAR | discs, rising vane, tilted ring and gold sphere')
    _disc(g,-.164,2.411,-.021,1.573,.811,-.184,.177)
    _disc(g,-.539,2.582,.036,.969,.574,-.18,.127)
    _ribbon(g,[(147,384,-.02,235,414,.033),(204,360,.004,264,372,.09),
               (267,318,.028,319,314,.069),(306,276,.037,333,298,.041)],.063,.122)
    _disc(g,.192,3.302,.017,.691,.405,.173,.127)
    _orbital_ring(g)



def _planting(s):
    from sitekit import np,rect
    s.kit('School lawn flowers',_flower)
    g = s.static
    rng = np.random.default_rng(3056)
    g.begin('SH-STAR | grass court and low border planting')
    # The campus figure on the plan occupies roughly x=-63..-36,z=258..283.
    # Its eastern part was covered in the original square's pale paving.
    bed = rect(-62.18,258.72,-37.16,281.99).buffer(.71,quad_segs=5)
    turf = bed.buffer(-.167,quad_segs=4)
    g.poly(bed.difference(turf),.154,'#b0ab9e',.237)
    g.poly(turf,.151,'lawn:#76934e')
    # Do not plant through the new stone, against either viewing direction,
    # or through any of the older trees.
    trees = [(-49.39,258.91),(-52.55,265.93),(-55.82,275.87),(-42.12,277.65),
             (-59.35,259.94),(-40.49,266.49),(-38.66,258.89)]
    for j,(x,z) in enumerate(trees):
        if np.min(np.sum((s.treeXY-[x,z])**2,axis=1))<3.82**2:
            continue
        # The two framing trees stand in the grass. Others remain well off
        # the viewing axis facing the approach to the laboratory buildings.
        if not bed.contains(rect(x-.3,z-.3,x+.3,z+.3)):
            continue
        s.place('Way tree',x,.151,z,j*2.391,1.05+.226*abs(sin(j+1)))
    for j in range(124):
        x = CX+rng.uniform(-5.29,4.71)
        z = CZ+rng.uniform(-3.26,5.36)
        if -1.06<x-CX<.97 and -1.64<z-CZ<2.38:
            continue
        if j%3==0:
            s.place('School lawn flowers',x,.149,z,2.41*j,.78+.36*rng.random())
        else:
            s.place('Tuft',x,.149,z,1.78*j,.48+.32*rng.random())
    s.protect(rect(CX-1.71,CZ-1.6,CX+1.55,CZ+2.56),'SH-STAR | plinth')
    # The underlying hedge is retained. Add only the low spring growth at the
    # ends and scattered white flowers visible in the earlier photograph.
    for sign in (-1,1):
        for j in range(9):
            x=SHIP['position'][0]+sign*(8.62+j*.423)
            s.place('Privet',x,.286,297.029+.104*sin(j),j*2.4,2.482+.415*sin(j*2.17))
        for j in range(24):
            r = rng.uniform(2.17,6.57)
            x = SHIP['position'][0]+sign*r
            z = 297.23+.66*rng.random()
            s.place('Tuft',x,.279,z,j,1.02+.43*rng.random())
            if j%2==0:
                s.place('School lawn flowers',x,.279,z+.045,j,.89+.51*rng.random())


def build(s):
    if s.key!='shahe':
        return []
    _retire(s)
    _star(s.static)
    _windows(s.static)
    _planting(s)
    s.notes.append(dict(section='Shahe school monuments', source='evidence/observed-school.json',
                        sculptureAnchors=[[CX,CZ],[SHIP['position'][0],SHIP['position'][2]]],
                        classrooms=['JK202','JK206'],windows=40,
                        wallId=None,limits='北航星与神舟均保留原点位。校歌浮雕仍只能定位到教学楼文化广场。'))
    rows = [
        ('SH-STAR','北航星的环带与金球','star-front',[CX,2.23,CZ],[CX+7.76,2.54,CZ+.24],37,1.0,
         'star2025','从广场向西看，低矮的基座上卷起两道宽带。金球偏向上方斜环的一侧，环下还有两层扁盘。'),
        ('SH-STAR','斜看北航星基座','star-ledge',[CX,1.98,CZ],[CX-5.83,1.52,CZ+3.49],42,1.46,
         'star2012','从另一侧能看清环盘下方的镂空。低矮基座两端折角，宽带从基脚斜向上伸展。朝向与厚度按两张照片估计。'),
        ('SH-SZ','从南侧看神舟与两翼','ship-court',[92.54,3.49,296.95],[91.23,2.01,310.75],51,1.37,
         'ship2021','神舟前方是教学楼南侧草坪，背后有灌木和窄窗。向左右看，可以分辨一号和五号教学楼内侧的两组灰砖窗墙。'),
        ('JK202','一号楼朝小院的双窗','west-sash',[81.19,10.035,281.46],[89.30,9.54,287.12],48,1.29,
         'ship2025','一号教学楼东面，白色高框之间是成对的窄窗。上部固定亮窗与下部可开启窗扇分开，窗扇开度为示意。'),
        ('JK206','五号楼内侧的开启扇','east-sash',[103.68,9.47,276.01],[95.38,8.32,282.91],45,1.29,
         'ship2021','五号教学楼西侧面向一号教学楼，两侧都有窄窗与深色窗框。参照照片补下扇、支撑杆和铰接边，保留凹入的窗带。')
    ]
    return [dict(id=id,title=title,code='refine-obs-school-'+code,target=t,eye=e,fov=fov,
                 aspect=lens,url=SRC[k]['url'],sourceTitle=SRC[k]['title'],description=note)
            for id,title,code,t,e,fov,lens,k,note in rows]
