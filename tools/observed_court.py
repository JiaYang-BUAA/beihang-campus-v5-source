"""Shahe teaching courts. Outdoor J0 reference only, not room access.
Positive z points south on the campus plan. Heights and lateral offsets follow
the released model. Sources, control points and limitations are in the survey.
"""
import json
from math import pi,cos,sin
from pathlib import Path

SURVEY = json.loads((Path(__file__).resolve().parents[1]/'evidence/observed-court.json').read_text('utf-8-sig'))
SRC, NAV = SURVEY['sources'], SURVEY['navigation']
LOW, HIGH = NAV['levels']
FRONT, BACK = 152.259, 168.706
FOOT = 58.854
RUN, LANDING = .332, 1.58
LOWER, UPPER = 13, 18
RISE = (HIGH-LOW)/(LOWER+UPPER)
BREAK = FOOT-(LOWER-1)*RUN
RESTART = BREAK-LANDING
TOP = RESTART-(UPPER-1)*RUN


def catalog(byid,add,ref,pose):
    for k in ('j0','activity','collage','anniversary'):
        doc=SRC[k]
        ref(doc['code'],doc['title'],doc['url'],doc['note'],doc['date'])
    aliases = ['教学楼下沉广场','J0','J0大教室','教学区下沉广场','教学楼下沉庭院','沙河下沉广场']
    for n in range(1,5):
        aliases.extend([f'J0-00{n}',f'J000{n}'])
    add(NAV['id'],'教学楼下沉广场（J0）',NAV['bounds'],NAV['target'],NAV['eye'],NAV['fov'],
        '在二号教学楼北面、三号教学楼西侧，从《憧憬》坐像旁可以俯瞰广场。搜索四个 J0 教室号均定位到这片广场。',
        '西侧宽石阶中间有休息平台。东侧临空步道下方是浅色方柱和交叉梁，沿廊向南可望见二号教学楼。',
        ['SH.J0.N','SH.J0.W','SH.J0.P','SH.J0.A','SH26.COURT','ART.JUG','SH-26'],
        aliases=aliases,kind='courtyard',level='direct',top=HIGH,
        limits='这里只标出广场。J0-001 至 J0-004 各教室的门位尚未核实，请按现场指示找教室。台阶数量、扶手间距与梁的位置按照片估计。')


def _remove(s):
    # The earlier staircase consisted of 20 full-height slabs and 20 nosings.
    # Use the two original z extents, not a blanket site or height selection.
    def selection(mat,t,lo,hi,mid):
        def edge(z,Z):
            k=t[:,:,2]
            return ((abs(k-z)<.0001)|(abs(k-Z)<.0001)).all(1)
        steps = ((lo[:,0]>39.31)&(hi[:,0]<55.12)&(lo[:,1]>-3.411)&(hi[:,1]<.165)&
                 (edge(152.259,168.989)|edge(152.294,168.954)))
        # Only the existing flat mortar strips. Keep structural walls, posts,
        # coping and the independent deck over the lower-level passage.
        def plane(i,d):
            return (abs(lo[:,i]-d)<.00005)&(abs(hi[:,i]-d)<.00005)
        east = (plane(0,79.619)|plane(0,79.613))&(lo[:,2]>156.)&(hi[:,2]<198.47)
        south = (plane(2,198.449)|plane(2,198.443))&(lo[:,0]>62.28)&(hi[:,0]<79.64)
        return steps|((east|south)&(lo[:,1]>-3.37)&(hi[:,1]<.58))
    s.edit({53},selection,'sh-j0-original-steps-and-two-mortar-grids')


def _stair(g):
    g.begin('J0 | west stair and intermediate landing')
    # Treads share the edge of the next riser. A single closed side return
    # replaces the overlapping vertical ends of adjacent solid blocks.
    z,Z = FRONT,BACK
    def tread(x,X,y,lower,j):
        g.tile((x,z,X,Z),y,['#c5c0b6','#c9c3b9','#c4bfb6'][j%3])
        g.quad((X,lower,z),(X,y,z),(X,y,Z),(X,lower,Z),'#aaa599')
        for v in (z,Z):
            g.quad((x,LOW,v),(X,LOW,v),(X,y,v),(x,y,v),'#aaa69d')
        g.flat(X-.034,(z+Z)/2,.044,Z-z-.036,y+.004,'#dad5cb')
        g.quad((X+.006,y-.018,z+.011),(X+.006,y-.018,Z-.011),
               (X+.006,y+.001,Z-.011),(X+.006,y+.001,z+.011),'#746e66')
        # Slender broken joints on the risers, staggered in the activity view.
        for i in range(5):
            u=z+1.12+i*3.031+(j%3)*.683
            g.quad((X+.004,lower,u),(X+.004,lower,u+.015),
                   (X+.004,y-.023,u+.015),(X+.004,y-.023,u),'#93897e')
            if X-x>.4:
                g.flat((x+X)/2,u,X-x-.105,.018,y+.006,'#a69f94')
    for count,x0,j0,end in ((LOWER,FOOT,0,RESTART),(UPPER,RESTART,LOWER,39.25)):
        for i in range(count):
            j=j0+i
            y=LOW+(j+1)*RISE
            X=x0-i*RUN
            tread(X-RUN if i<count-1 else end,X,y,LOW+j*RISE,j)
    # Align the top with the existing west coping; leave the stair exit open.
    for i in range(1,8):
        g.flat(TOP-i*1.041,(z+Z)/2,.016,Z-z-.044,HIGH+.009,'#a49f94')
    g.box(38.654,.086,(z+Z)/2,.785,.141,Z-z,'#b7b4ab')
    for i in range(1,13):
        g.flat(38.654,z+i*1.304,.76,.018,.163,'#8b877e')


def _handrail(g,x0,y0,z,n):
    # Each flight gets its own returns. The posts are seated directly on the
    # corresponding step surfaces. Keep the broad southern portion clear.
    color = 'steel:#536a79'
    x = x0-.137
    y = y0+RISE
    X = x-RUN*(n-1)
    Y = y+RISE*(n-1)
    def tube(a,b,r):
        g.pipe(a,b,r,color,7)
    for h,r in ((.248,.017),(.48,.019),(.716,.019)):
        tube((x,y+h,z),(X,Y+h,z),r)
    tube((x-.079,y+.963,z),(X+.079,Y+.963,z),.036)
    for j in range(3,n-1,3):
        u,v = x-j*RUN,y+j*RISE
        g.post(u,z,v-.012,v+.963,.029,color,7)
        g.box(u,v+.011,z,.104,.031,.107,'#68747b')
    for u,v,sign in ((x,y,1),(X,Y,-1)):
        g.post(u,z,v-.009,v+.901,.035,color,7)
        # Short curved turn from the upper bar into a vertical return.
        start=(u,v+.898,z)
        for i in range(1,4):
            t=i*pi/6
            end=(u-sign*.079*(1-cos(t)),v+.898+.065*sin(t),z)
            tube(start,end,.035)
            start=end
        g.box(u,v+.018,z,.118,.04,.126,'#657582')


def _lamp(g):
    x,z = FOOT+.231,153.102
    g.box(x,LOW+.503,z,.205,1.03,.223,'steel:#78878d')
    g.box(x,LOW+1.037,z,.222,.058,.242,'steel:#85949a')
    g.box(x,LOW+.993,z,.209,.025,.229,'#485663')
    g.box(x,LOW+.691,z-.116,.138,.476,.018,'#f3d371')
    g.box(x+.108,LOW+.691,z,.018,.476,.152,'#f4d782')
    g.box(x,LOW+.028,z,.245,.068,.255,'#696e6d')


def _stair_fittings(g):
    g.begin('J0 | paired tubular rails and one light')
    for z in (152.838,156.714):
        _handrail(g,FOOT,LOW,z,LOWER)
        _handrail(g,RESTART,LOW+LOWER*RISE,z,UPPER)
    _lamp(g)


def _ceiling(g):
    g.begin('J0 | underside of J2 to J3 walk')
    # V4 already provides five intermediate cross beams in the southern bays.
    # Use the same axes as the present T3 walk, not arbitrary grid spacing.
    for i in range(8):
        z=156.38+i*(198.08-156.38)/7
        g.box(75.402,-.027,z,8.403,.449,.375,'#c4c2b9')
        g.box(75.404,-.226,z,8.388,.07,.397,'#cecac1')
    for z in (159.359,165.316):
        g.box(75.402,.021,z,8.39,.354,.285,'#bcbab3')
    for x in (71.662,74.16,76.781,79.188):
        outer=x<72 or x>79
        g.box(x,.004,177.207,.354 if outer else .242,
              .423 if outer else .401,42.384,'#c0bfb6' if outer else '#c7c3b9')
        if outer:
            g.box(x,-.187,177.207,.38,.062,42.357,'#b5b3ac')
    # In the rear photo there is a small shadow line along the open edge.
    g.box(71.193,.135,177.181,.105,.1,42.246,'#a6a7a0')


def _panels(g):
    g.begin('J0 | light stone cladding and paving')
    # The two faces retain the V4 retaining planes and meet without stacking
    # a second grid over the first. Width and tone variation are approximate.
    colors=('#ccc8bf','#cbc7bd','#cdcac3','#c8c5bd','#cfcbc4')
    for east,a,b,n,h,rows in ((True,156.015,198.414,25,.185,9),
                              (False,62.304,79.565,10,.577,10)):
        if east:
            g.box(79.605,(LOW+h)/2,(a+b)/2,.06,h-LOW,b-a,'#99968e')
        else:
            g.box((a+b)/2,(LOW+h)/2,198.439,b-a,h-LOW,.048,'#99968e')
        def pt(u,y):
            return (79.562,y,u) if east else (u,y,198.405)
        for j in range(rows):
            y=LOW+(h-LOW)*j/rows+.008
            Y=LOW+(h-LOW)*(j+1)/rows-.008
            for k in range(n):
                x=a+(b-a)*k/n+.007
                X=a+(b-a)*(k+1)/n-.007
                if not east:
                    x,X=X,x
                g.quad(pt(x,y),pt(X,y),pt(X,Y),pt(x,Y),colors[(k*3+j*j+2*j)%5])
    # Follow the existing joints running across the opening and introduce a
    # mottled, flush stone band like the one visible beneath the arcade.
    for j in range(15):
        g.flat(75.296,159.11+2.654*j,8.529,.019,LOW+.009,'#a39e92')
    for x in (72.564,73.9,75.236,76.572,77.908,79.244):
        g.flat(x,177.207,.017,42.34,LOW+.013,'#a7a298')
    for j in range(6):
        z=162.337+j*(198.08-156.38)/7
        # Leave all of the original support piers uninterrupted.
        for row in range(3):
            for k in range(19):
                x=72.284+k*.353+(.16 if row%2 else 0)
                tone=('#b2a798','#bcb2a3','#a69c8e','#b3aa9a')[(row+3*k+j)%4]
                g.flat(x,z-.143+.143*row,.342,.132,LOW+.016,tone)


def build(s):
    if s.key!='shahe':
        return []
    g=s.static
    _remove(s)
    _stair(g)
    _stair_fittings(g)
    _ceiling(g)
    _panels(g)
    s.notes.append(dict(section='Shahe J0 outdoor court',evidence='evidence/observed-court.json',
                        risers=[LOWER,UPPER],landing=LANDING,roomDoors=None,reliefWall=None,
                        note='教室号检索只定位到露天广场。原有连廊、廊柱和坐像坐标不变。'))
    rows=[
        ('登上西侧宽台阶','stairs',[54.33,-1.29,157.09],[67.13,-1.536,157.91],42,1.3,'collage',
         '从下沉广场向西看，两段浅色石阶中间隔着休息平台。一侧设灰蓝色扶手，阶下能看到带黄色灯片的方灯。扶手位置与踏步数量按照片估计。'),
        ('从角厅旁看台阶和低房','landing',[57.26,-.69,161.69],[70.22,3.427,143.25],47,1.42,'anniversary',
         '灰砖低房的北侧是宽石阶。从玻璃角厅这一侧看，可以分清下段石阶、平台和上方的平地。'),
        ('临空步道下的交叉梁','beams',[76.485,-.793,178.343],[72.936,-1.914,166.183],42,1.25,'activity',
         '从三号楼一侧沿廊向南看，浅色方柱托着上层步道，纵横交叉的梁在板底围出一格格方框。墙面分缝和铺地窄带按活动照片近似复原。'),
        ('廊下看广场和石阶','opening',[62.65,-1.504,160.161],[77.427,-1.901,164.79],51,1.36,'back',
         '从连廊下向西看，院底从柱间一直延伸到宽石阶前方。右侧临近《憧憬》坐像，左侧是二号教学楼一边的低采光房。')
    ]
    return [dict(id=NAV['id'],code='refine-obs-court-'+code,title=title,
                 target=t,eye=e,fov=fov,aspect=aspect,description=note,
                 sourceTitle=SRC[key]['title'],url=SRC[key]['url'])
            for title,code,t,e,fov,aspect,key,note in rows]
