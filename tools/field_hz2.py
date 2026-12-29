"""Approaches to the sports complex from the two bends of the Hangzhou track.
Only visible outdoor features on the campus panorama are reconstructed.
"""
from math import cos, sin, pi, hypot
import numpy as np
from sitekit import Geometry, ROOT, read
import exterior_hz2

FILE='evidence/field-hz2.json'
SOURCES=read(ROOT/FILE)['sources']
CHALK='#f2efe3'
GFRAME='#28554f'
GREEN='#3c7365'
DARK='#353d47'
DECK=.066
GRASS=.281


def _clear(s):
    # The grass of the southern pitch has its own two original materials.
    # Retire these faces only inside the field boundary. Leave the paint,
    # centre circle, red track and the other pitches unchanged.
    first=len(s.strip)
    def select(m,t,l,h,c):
        if m==70:
            return ((l[:,0]>-192.51)&(h[:,0]<-191.49)&
                    (l[:,2]>289.2)&(h[:,2]<423.65)&(h[:,1]<26.93))
        return ((l[:,0]>-271.63)&(h[:,0]<-206.57)&(l[:,2]>296.66)&
                (h[:,2]<401.74)&(h[:,1]<.301))
    s.edit({29,30,70},select,'Hangzhou | retain goal lines and recover two separate athletics bays')
    removals={str(t['mat']):t['removed'] for t in s.strip[first:]}
    if removals!={'29':12,'30':72,'70':1224}:
        raise ValueError(('Unexpected prior pitch or floodlights',removals))
    # The old kit assigned two identical 24 m strips to the two bends.
    # Clip none of the existing running-lane numbers or finish markings.
    kit=s.models['Athletics']
    removed=0
    for colour in ('#b59172','#dfc99f','#fbf8ec'):
        retained=[]
        for p in kit.parts.get(colour,[]):
            if len(p)==2 and np.abs(p[:,:,2]).min()>63.5 and np.abs(p[:,:,2]).max()<66.5:
                removed+=len(p)
            else:
                retained.append(p)
        if retained:
            kit.parts[colour]=retained
        else:
            kit.parts.pop(colour,None)
    # The two obsolete green bars protruded into the red inner margin.
    bars=kit.parts['#4e7d43']
    if len(bars)!=2 or any(len(b)!=2 for b in bars):
        raise ValueError('Unexpected track end seams')
    removed+=sum(len(b) for b in kit.parts.pop('#4e7d43'))
    if removed!=20:
        raise ValueError(('Unexpected legacy athletics runway',removed))
    kit.stats['Athletics']-=removed
    removals['kit']=removed
    return removals


def _grass_and_east_lights(s):
    g=s.static
    g.begin('hz-athletics-sward')
    # Allow enough grass behind each end line for the 1.81 m goal returns.
    # Both previous back posts extended past a 1 m fringe.
    (x,_,z,a,k),=s.places['Stadium goals']
    s.places['Stadium goals']=[(x,GRASS-.004,z,a,k)]
    left,right=295.72,402.68
    band=(right-left)/14
    g.box(-239.1,.074,349.2,65.,.297,right-left,'lawn:#507c37')
    for j in range(14):
        z=left+band*j
        g.tile((-271.6,z,-206.6,z+band),GRASS,
               'lawn:#618f3f' if j%2==0 else 'lawn:#689646')
    for x in (-271.6,-206.6):
        g.quad((x,.2225,left),(x,GRASS,left),
               (x,GRASS,right),(x,.2225,right),'#507937')
    for z in (left,right):
        g.quad((-271.6,.2225,z),(-206.6,.2225,z),
               (-206.6,GRASS,z),(-271.6,GRASS,z),'#53773e')

    # The original straightaways left a 2 m hole down to the base lawn.
    # Join the end arcs without covering the existing lane markings.
    for lo,hi in ((-273.643,-271.6),(-206.6,-204.643)):
        g.tile((lo,307.159,hi,391.159),DECK,'#ba624e')

    # Mirror the previously surveyed west floodlight head. The eastern pair
    # flanks the ends of the hall in the panorama, off the narrow dark drive.
    ref=Geometry(s.key)
    exterior_hz2._towers(ref)
    def fixture(obj):
        for material,blocks in ref.parts.items():
            for raw in blocks:
                if raw[:,:,2].max()>=320.:
                    continue
                q=(raw-[-286.63,0.,285.43])*[-1.,1.,-1.]
                obj.raw(q.reshape(-1,3),np.arange(q.size//3).reshape(-1,3),material)
    key=s.kit('HZ east track lights',fixture)
    for z in (276.86,425.13):
        s.place(key,-192.89,0.,z)


def _pad(g,x,z,w,d):
    # Joined sections, reinforced sides and a lighter upper cover.
    g.box(x,DECK+.404,z,w-.114,.812,d-.107,'#1371b9')
    for j in range(4):
        u=x+(j-1.5)*w/4
        g.box(u,DECK+.411,z,w/4-.017,.716,d,'#187acc' if j%2 else '#2385ce')
        g.box(u,DECK+.856,z,w/4-.012,.137,d-.081,'#66c2ec')
        for v in (z-d/2,z+d/2):
            g.box(u,DECK+.735,v,w/4-.036,.039,.038,'#55a9dc')
            g.box(u,DECK+.352,v,.221,.038,.029,'#315882')
    for u in (x-w/2,x+w/2):
        g.box(u,DECK+.424,z,.063,.804,d-.064,'#176fbd')
    for v in (z-d/2+.076,z+d/2-.076):
        g.flat(x,v,w-.116,.039,DECK+.938,'#aae3f1')


def _north(g):
    g.begin('hz-athletics-north-jump')
    _pad(g,-255.08,287.92,7.04,4.021)
    # North infield: the jump runway lies crosswise, with sand at its west end.
    x,X=-260.234,-210.2
    z=294.025
    for d in (-.714,.714):
        g.flat((x+X)/2,z+d,X-x,.067,.089,CHALK)
    g.flat(X,z,.079,1.48,.089,CHALK)
    for u in (-259.795,-252.081,-249.676):
        g.flat(u,z,.208,1.393,.091,CHALK)
    g.box(-264.57,.082,z,8.318,.053,2.859,'#d3b685')
    g.flat(-264.57,z,8.101,2.682,.122,'#dfc999')
    g.border(-264.57,z,8.236,2.811,.135,.078,'#eee7d5')
    # Small painted area at the far side of the bend.
    g.flat(-242.82,279.76,3.43,1.731,.086,'#a63e32')
    g.border(-242.82,279.76,3.463,1.755,.097,.06,'#d0866b')


def _south(g):
    g.begin('hz-athletics-south-runup')
    _pad(g,-245.185,405.814,5.603,3.576)
    # Longitudinal white approach behind the southern goal; it does not
    # cross either the end line of the football pitch or the first lane.
    x=-239.1
    for side in (-1,1):
        g.flat(x+side*2.012,414.046,.067,22.589,.09,CHALK)
    for z in (404.344,408.954,413.564,418.174):
        g.arc(x,z+4.04,4.63,.096,.075,CHALK,-pi/2-.448,-pi/2+.448,n=18)
    # Two pale circles border the grass at the ends of the penalty area.
    for cx in (-256.4,-222.32):
        g.disk(cx,400.621,.938,GRASS+.034,'#d9d6c7',32)
        g.arc(cx,400.621,.891,GRASS+.048,.072,CHALK,n=32)
    _cage(g)
    _screen(g)


def _cage(g):
    """Open sector facing the pitch, with hinged returns at both gate leaves."""
    g.begin('hz-athletics-throwing-net')
    x,z=-215.26,408.084
    g.disk(x,z,1.347,.097,'#eae7dc',40)
    g.arc(x,z,1.311,.106,.08,'#9b9f99',n=40)
    g.arc(x,z,1.074,.115,.049,'#d1d4ce',n=40)
    angle=.349
    c,t=cos(angle),sin(angle)
    def plan(u,v):
        return x+c*u-t*v,z-t*u-c*v
    def floor(zz):
        return GRASS if zz<402.68 else DECK
    # Gate feet run out over the edge of the turf. Each ground fixture is
    # fitted to the local surface independently of the adjacent net.
    pattern=[(-3.391,6.485),(-4.568,3.34),(-4.517,-.056),
             (-3.334,-3.057),(-1.536,-4.219),(1.536,-4.219),
             (3.334,-3.057),(4.517,-.056),(4.568,3.34),(3.391,6.485)]
    stations=[plan(a,b) for a,b in pattern]
    points=[]
    for j,(a,b) in enumerate(stations):
        h=floor(b)
        step=min(j,len(stations)-1-j)
        y=10.284 if step==0 else 9.946 if step==1 else 8.876
        g.post(a,b,h-.026,h+.128,.258,'#828c81',n=8)
        g.post(a,b,h+.047,y,.085,GFRAME,n=8)
        g.post(a,b,y-.062,y+.053,.122,GREEN,n=7)
        g.post(a,b,h+.583,h+.667,.106,'#879c8b',n=7)
        # An inward head with a narrow drop line suspends the mesh.
        u,v=pattern[j]
        p,q=plan(.915*u,v*.954)
        g.beam((a,y-.063,b),(p,y-.063,q),.082,.082,GREEN)
        g.beam((p,y-.063,q),(p,y-.331,q),.027,.027,'#6e8884')
        low=max(h+.118,.326) if j<=1 or j>=len(stations)-3 else h+.118
        g.beam((p,low,q),(p,y-.317,q),.029,.031,GREEN)
        g.beam((p,low,q),(a,low,b),.027,.031,GREEN)
        points.append((p,q,low,y-.317))
    # A coarser repeat keeps the alpha-tested net readable in this viewer.
    repeat=.285
    for (p,q,h,y),(P,Q,H,Y) in zip(points,points[1:]):
        mid=((p+P)*.5,(q+Q)*.5,(h+H)*.5,(y+Y)*.5-.093)
        for a,b in (((p,q,h,y),mid),(mid,(P,Q,H,Y))):
            u,v,low,top=a
            U,V,L,T=b
            g.net.append(([(u,low,v),(U,L,V),(U,T,V),(u,top,v)],
                          repeat*hypot(U-u,V-v),repeat*(top-low)))
            g.beam((u,top,v),(U,T,V),.039,.044,GFRAME)
            g.beam((u,low,v),(U,L,V),.04,.041,GREEN)
    for j,sign in ((0,-1),(-1,1)):
        p,q,_,y=points[j]
        a,b=plan(sign*2.577,8.461)
        h=floor(b)
        g.post(a,b,h+.148,y,.069,GREEN,n=7)
        g.net.append(([(p,.42,q),(a,.42,b),(a,y-.049,b),(p,y-.049,q)],
                      repeat*hypot(p-a,q-b),repeat*(y-.469)))
        for level in (.41,y-.054):
            g.beam((p,level,q),(a,level,b),.073,.077,GREEN)
        g.beam((p,1.824,q),(a,.424,b),.053,.06,GREEN)
        g.box(a,h+.216,b,.694,.124,.453,GFRAME)
        for d in (-.249,.249):
            g.pipe((a+d,h+.104,b-.078),(a+d,h+.104,b+.072),.11,'#323c41',n=8)


def _screen(g):
    """Unlit double-post field display on the grass outside the east bend."""
    g.begin('hz-athletics-south-display')
    x,z=-201.76,423.34
    yaw=.434
    u,v=cos(yaw),-sin(yaw)
    def p(a,h,d):
        return (x+u*a+v*d,h,z+v*a-u*d)
    def rail(a,b,h,d,depth,thick,col):
        g.beam(p(a,h,d),p(b,h,d),depth,thick,col)
    for a in (-2.6,2.6):
        g.box(*p(a,.045,0.),.88,.275,.824,'#a0a39f')
        px,_,pz=p(a,0.,0.)
        g.post(px,pz,.14,3.641,.117,DARK,n=9)
    rail(-4.344,4.344,3.65,0.,.315,4.369,'#303c43')
    g.quad(p(-4.194,1.624,.177),p(4.194,1.624,.177),
           p(4.194,5.67,.177),p(-4.194,5.67,.177),'#2d303b')
    for h in (1.494,5.82):
        rail(-4.369,4.369,h,0.,.451,.071,'#65737a')
    for y in (2.154,5.027):
        rail(-4.231,4.231,y,-.195,.092,.102,'#677078')
    for a in np.linspace(-3.907,3.907,6):
        g.beam(p(a,1.61,-.188),p(a,5.693,-.188),.107,.093,'#758188')


def _views():
    views=[
        ('S2','从南弯道望向篮球馆','south',[-206.,9.5,404.8],[-246.,17.5,387.],48,1.58,
         '从南弯道望过去，投掷网笼在篮球馆这一侧。靠近河岸的草地上立着一块深色大屏。'),
        ('S4','北弯道与游泳馆','north',[-233.,4.41,288.25],[-292.8,20.8,306.9],49,1.59,
         '蓝色落地垫和浅色沙坑在弯道内，沿助跑道向东看，能看到游泳馆的低檐。'),
        ('HZ-TRACK','南弯道投掷区','net',[-215.6,4.42,406.53],[-227.,7.63,387.8],43,1.48,
         '深绿色立柱围着浅色投掷圈。两片活动网门朝向球场，开口一侧的立柱更高。'),
        ('HZ-TRACK','北弯道沙坑和蓝垫','jump',[-257.85,1.1,291.4],[-251.2,8.4,306.1],52,1.49,
         '北端的白线横穿球门后方，西侧尽头是沙坑。沙坑和跑道之间放着一块蓝色落地垫。')
    ]
    source=SOURCES['pano']
    return [dict(id=bid,title=title,code='refine-obs-fieldhz2-'+tag,target=target,eye=eye,
                 fov=fov,aspect=aspect,url=source['url'],sourceTitle=source['title'],description=note)
            for bid,title,tag,target,eye,fov,aspect,note in views]


def build(s):
    if s.key!='hangzhou':
        return []
    cut=_clear(s)
    _grass_and_east_lights(s)
    _north(s.static)
    _south(s.static)
    s.notes.append(dict(section='Hangzhou | south field events',evidence=FILE,
                        retired=cut,note='分开南北跳投场地，调整草坪、东侧灯塔和大屏。'))
    # The existing track entry is constructed after the main catalogue loop.
    return [v for v in _views() if v['id']!='HZ-TRACK']


def catalog(byid,add,ref,pose):
    track=byid['HZ-TRACK']
    track.update(geometryUpdated=True,
                 facade='红色跑道围着足球场，西侧铺面接到蓝白看台。北弯道内有沙坑，南弯道内有投掷网笼，两端都能看到蓝色落地垫。',
                 latestChange='按运动场全景分别重画南北两端的跳投区域，补东侧灯塔和南端大屏。',
                 limits='场地器械和灯塔位置按图估计，草色随季节变化。跑道和球场不作测量或比赛计距依据。')
    track['sourceIds']=list(dict.fromkeys([*track['sourceIds'],'HZ3.FIELD','HZ3.SW','HZ3.SPORT']))
    for v in _views():
        if v['id']=='HZ-TRACK':
            track['near'].append(pose(v['title'],v['target'],v['eye'],v['fov'],v['aspect'],v['code']))
            track.setdefault('fieldNotes',[]).append([v['title'],v['description']])
            track['aliases'].append(v['title'])
    track['aliases']=list(dict.fromkeys([*track['aliases'],'沙坑','投掷网笼','跳远助跑道']))
