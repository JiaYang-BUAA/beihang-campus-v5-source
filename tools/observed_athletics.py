"""Xueyuan outdoor courts and stadium. The eight lanes, TD route, lights
on the oval and the surveyed arched cantilever remain in the base mesh.
"""
from collections import Counter
import numpy as np

from sitekit import Geometry, ROOT, read, rect
from site_sports import frame_group


DATA = ROOT / 'evidence' / 'observed-athletics.json'
STAND = '运动场附属建筑-01'
SECTION = 'Xueyuan | athletics survey'
# These stations use the registered ends of the existing 39.256 m canopy.
N, S = 111.425, 150.681
C = (N + S) / 2
FRONT = -159.59
DECK = 2.26
LOW = -161.4
MID = -169.95
CROSS = -171.85
BACK = -182.3
LANDING = DECK + 9 * .32
TOP = LANDING + 11 * .313
WHITE = '#ebece5'
PALE = '#d4d7d2'
SHADE = '#a8b1b2'
GLASS = '#284452'
GREEN = '#244944'
BLUE = '#68b6e2'
STAIR = '#6196c9'


def _retire(s):
    """Replace only the low V4 bank, orange booth, old fascia and a few
    vent bays. The old centre truss and its support columns stay untouched.
    """
    removed = Counter()
    # The original elevation is shared with road and landscape finishes.
    # Constrain both ends of each triangle, never just its centre.
    def select(m, v, lo, hi, mid):
        bank = ((lo[:,0] >= -185.61) & (hi[:,0] <= -159.54) &
                (lo[:,2] >= 48.44) & (hi[:,2] <= 216.76) &
                (lo[:,1] >= -.001) & (hi[:,1] <= 12.81))
        if m == 0:
            bank &= (lo[:,0] >= -183.61) & (hi[:,0] <= -159.59) & (hi[:,1] <= 8.31)
        if m == 59:
            # Vents behind the two blue awnings, and behind two stair returns.
            bank = ((lo[:,0] > -159.48) & (hi[:,0] < -159.435) &
                    (lo[:,1] > .43) & (hi[:,1] < 1.73) &
                    (np.abs(mid[:,2,None] - np.array([89.298,110.962,118.184,
                                                    147.069,168.733])) < 2.26).any(1))
        removed[m] += int(bank.sum())
        return bank

    s.edit({0,35,36,37,38,39,59},select,'Observed stadium | old bleachers, booth and vent bays')
    assert removed == {0:1308,35:36,36:252,37:1152,38:12,39:684,59:140}, removed
    return sum(removed.values())


def _rail(g,a,b,spacing=1.92,top=.984,mid=True,start_post=True):
    """Open rails, including rake-following handrails on the stair flights."""
    a,b = np.asarray(a),np.asarray(b)
    steps = max(1,round(np.linalg.norm(b-a)/spacing))
    for x,y,z in np.linspace(a,b,steps+1)[0 if start_post else 1:]:
        g.box(x,y+top*.5-.02,z,.06,top+.04,.06,WHITE)
    for y in ((.337,.661,top) if mid else (.495,top)):
        v = np.array([0,y,0])
        g.beam(a+v,b+v,.066 if y==top else .039,.071 if y==top else .047,WHITE)


def _apron(g):
    # The previous track-side vents started above a 55 cm high wedge.
    # Bring the entire front fascia up to the photographed walkway, with
    # openings cut in the slab itself where the flights return to grade.
    g.box(-172.5,(DECK-.134)*.5,132.6,22.2,DECK+.134,166.8,PALE)
    slots = [(N-.94,N+5.558),(S-5.558,S+.94)]
    a = 49.2
    for b,next_start in slots + [(216.,216.)]:
        g.box((LOW+FRONT)/2,(DECK-.137)*.5,(a+b)/2,FRONT-LOW,DECK+.137,b-a,'#c4c4bc')
        g.box(FRONT+.011,DECK-.096,(a+b)/2,.247,.187,b-a,'#e0dfd6')
        _rail(g,(FRONT-.072,DECK,a+.1),(FRONT-.072,DECK,b-.1),2.44)
        a = next_start
    # At the two gaps the run is parallel to the touchline. All treads
    # and new handrails are west of the pre-existing running track drain.
    for k,z in [(1,N-.94),(-1,S+.94)]:
        n = 14
        length = 4.655
        for i in range(n):
            height = DECK*(1-(i+1)/n)
            g.box((LOW+FRONT)/2,(height-.133)/2,z+k*length*(i+.5)/n,
                  FRONT-LOW,height+.133,length/n,PALE)
        g.box((LOW+FRONT)/2,-.065,z+k*(length+6.498)*.5,
              FRONT-LOW,.13,6.498-length,PALE)
        _rail(g,(FRONT-.103,DECK,z),(FRONT-.103,.035,z+length*k),1.05,mid=False)
        _rail(g,(LOW+.119,DECK,z),(LOW+.119,.035,z+length*k),1.05,mid=False)
        _rail(g,(LOW+.046,DECK,z+6.498*k),(FRONT-.092,DECK,z+6.498*k))
    # Two ground-level bays, marked on the open campus map. Recessed
    # dark frames under a blue, shallow pitched awning appear in the panorama.
    for z in (87.2,169.5):
        g.box(FRONT+.027,1.038,z,.056,2.032,3.614,'#40585a')
        for side in (-1,1):
            u = z+side*.76
            g.box(FRONT+.071,1.04,u,.046,1.953,1.498,'#788885')
            g.box(FRONT+.097,1.17,u,.013,1.494,1.316,'#21383e')
            g.box(FRONT+.131,.974,z+side*.127,.047,.335,.026,PALE)
            g.box(FRONT+.122,1.022,z+side*1.655,.19,2.029,.184,SHADE)
            g.beam((FRONT+.16,1.73,z+side*1.65),(FRONT+.661,2.089,z+side*1.65),.065,.073,WHITE)
        g.beam((FRONT+.04,2.217,z),(FRONT+.71,2.106,z),4.99,.078,'#4cb3bc')
        g.box(FRONT+.694,2.074,z,.093,.119,5.016,'#39919e')


def _bank(g,a,b,upper,stairs):
    # A sawtooth cross-section, with one extra half-step in each aisle.
    x = CROSS if upper else LOW
    y = LANDING if upper else DECK
    n = 11 if upper else 9
    h = .313 if upper else .32
    d = .95
    if stairs:
        n,h,d = n*2,h*.5,d*.5
    for i in range(n):
        X,Y = x-d,y+h
        c = STAIR if stairs else (BLUE if i%3 else '#74bde4')
        g.quad((x,y,a),(x,Y,a),(x,Y,b),(x,y,b),'#417cae' if stairs else '#4e95c2')
        g.tile([X,a,x,b],Y,c)
        # Close the exposed risers at the ends of each half flight.
        for z in (a,b):
            if not stairs:
                g.quad((x-d*.5,y+h*.5,z),(x-d*.5,Y,z),(x,Y,z),(x,y+h*.5,z),'#5a91b4')
            if z in (49.2,216.):
                g.quad((x,DECK,z),(x,Y,z),(X,Y,z),(X,DECK,z),PALE)
        x,y = X,Y


def _tiers(g):
    aisles = [*np.linspace(49.2,N,4),C,*np.linspace(S,216.,4)]
    # The long cross-aisle separates the photographed upper and lower banks.
    g.box((MID+CROSS)/2,(LANDING+DECK)/2,132.6,MID-CROSS,LANDING-DECK,166.8,PALE)
    g.box((-183.6+BACK)/2,(TOP+DECK)/2,132.6,BACK+183.6,TOP-DECK,166.8,PALE)
    for upper in (False,True):
        start,end = (CROSS,BACK) if upper else (LOW,MID)
        h1,h2 = (LANDING,TOP) if upper else (DECK,LANDING)
        for i,z in enumerate(aisles):
            if upper and i==4:
                continue
            a,b = max(49.2,z-.877), min(216.,z+.877)
            _bank(g,a,b,upper,True)
            if i in (0,3,5,8) or (upper and i in (2,6)):
                edge = a+.087 if i in (3,8) else b-.087
                _rail(g,(start,h1+.13,edge),(end,h2+.13,edge),1.716,mid=False)
        for i,(a,b) in enumerate(zip(aisles,aisles[1:])):
            if upper and i in (3,4):
                continue
            a,b = a+.877,b-.877
            _bank(g,a,b,upper,False)
            if not upper:
                _rail(g,(MID-.119,LANDING,a),(MID-.119,LANDING,b),2.236)
    for a,b in [(49.2,N),(S,216.)]:
        _rail(g,(-183.406,TOP,a),(-183.406,TOP,b),2.45,mid=False)


def _booth(g):
    # Roof, window pairs, stair openings and the 5 characters are registered
    # to the steel arches of the older model. Neither the banner in the 2026
    # photo nor the old panorama's overlay labels are permanent lettering.
    left,right = N+.877,S-.877
    x = -175.6
    g.box((BACK+CROSS)/2,(TOP+DECK)/2,C,CROSS-BACK,TOP-DECK,right-left,PALE)
    g.box(-180.6,(12.8+TOP)/2,C,10.,12.8-TOP,S-N,WHITE)
    g.box(-180.6,12.813,C,10.455,.17,S-N+.225,'#dfe1dc')
    g.box(-184.6,(TOP-.134)/2,C,2.,TOP+.134,S-N,PALE)
    # Four separate horizontal windows and two recessed stairwell openings.
    for q in (-16.08,-3.22,3.22,16.08):
        z = C+q
        g.box(x+.043,10.428,z,.093,1.242,3.211,'#a9b2ae')
        for side in (-1,1):
            g.box(x+.095,10.428,z+side*.776,.038,1.124,1.453,GLASS)
        g.box(x+.119,9.772,z,.338,.083,3.395,WHITE)
    for i,char in enumerate('北航体育场'):
        g.label(char,(x+.079,11.924,C-(i-2)*3.162),1.183,'#163b71','east')
    for k in (-1,1):
        z = C+k*10.796
        g.box(x+.043,TOP+1.513,z,.099,3.021,3.375,'#78867e')
        g.box(x+.106,TOP+1.136,z,.04,2.289,2.562,'#1e292d')
        for side in (-1,1):
            g.box(x+.163,TOP+1.522,z+side*1.657,.316,3.044,.158,'#d4d7cf')
        g.box(x+.16,TOP+3.04,z,.349,.118,3.536,PALE)
        # The event banner hides this level in the 2026 image. In the
        # unobstructed panorama there is one window and one light door on
        # either side of centre. The two stair runs descend away from centre.
        window = C+k*3.54
        door = C+k*9.075
        g.box(CROSS+.029,LANDING+1.451,window,.069,1.263,3.485,'#919f9f')
        for m in range(-2,3):
            g.box(CROSS+.074,LANDING+1.451,window+m*.671,.027,1.144,.62,GLASS)
        g.box(CROSS+.116,LANDING+.781,window,.263,.075,3.673,WHITE)
        g.box(CROSS+.04,LANDING+1.143,door,.092,2.283,1.799,'#858e8f')
        g.box(CROSS+.099,LANDING+1.089,door,.038,2.177,1.65,'#ced6d7')
        g.box(CROSS+.126,LANDING+1.103,door,.024,2.136,.021,SHADE)
        for side in (-1,1):
            g.box(CROSS+.151,LANDING+1.006,door+side*.092,.035,.298,.031,'#596767')
        n = 19
        run = 5.56
        foot = 17.12
        head = foot-run
        inner = head-2.017
        for i in range(n):
            y = LANDING + (TOP-LANDING)*(i+1)/n
            g.box(CROSS+.708,y-.106,C+k*(foot-run*(i+.5)/n),
                  1.412,.212,run/n,'#c4c9cb')
        g.beam((CROSS+.702,LANDING-.101,C+k*foot),(CROSS+.702,TOP-.101,C+k*head),
               1.387,.214,PALE)
        g.box(CROSS+.708,TOP-.125,C+k*(inner+head)*.5,1.412,.25,head-inner,PALE)
        _rail(g,(CROSS+1.334,LANDING+.111,C+k*foot),
               (CROSS+1.334,TOP,C+k*head),1.21)
        _rail(g,(CROSS+1.334,TOP,C+k*head),
               (CROSS+1.334,TOP,C+k*inner),1.06,start_post=False)
        _rail(g,(CROSS+1.334,TOP,C+k*inner),(CROSS,TOP,C+k*inner),start_post=False)
        _rail(g,(CROSS-.053,TOP,C+k*head),(CROSS-.053,TOP,C+k*(right-C-.15)),1.487)
        # Pale blue short end seats below the outer pair of windows.
        for i in range(4):
            g.box(x+.469+.73*i,TOP+.139*(4-i),C+k*15.822,
                  .728,.278*(4-i),5.68,BLUE if i%2 else '#7cbfdf')
    _rail(g,(CROSS-.061,TOP,C-9.51),(CROSS-.061,TOP,C+9.51),1.64)
    # The old trusses run from the back towards the leading edge. The photo
    # also shows a fine transverse web immediately under the lip of the roof.
    def pt(t,z,dy):
        return (-186.877+23.29*t,14.33+6.617*t-2.625*t*t+dy,z)
    stations = np.linspace(N+.211,S-.211,11)
    for t in (1/3,2/3,1.0):
        g.pipe(pt(t,stations[0],-1.069),pt(t,stations[-1],-1.069),.061,WHITE,6)
        for a,b in zip(stations,stations[1:]):
            for z in (a,b):
                g.pipe(pt(t,z,-1.069),pt(t,(a+b)*.5,-.074),.044,'#c9d0cf',5)
    for z in (N+.211,S-.211):
        for j in range(6):
            g.pipe(pt(j/6,z,-1.069),pt((j+.5)/6,z,-.06),.037,WHITE,5)
            g.pipe(pt((j+.5)/6,z,-.06),pt((j+1)/6,z,-1.069),.037,WHITE,5)


def _replace_frame(s):
    # Generate the exact old group in isolation, then remove matching parts
    # once. This cannot clip the adjacent tennis or volleyball netting.
    old = Geometry(s.key)
    old.begin('sports-grounds')
    frame_group(old,[9,57,57,217],.205,3.42)
    old.tile([9,57,57,217],.205-.009,'#b47763')
    g = s.static
    for col,parts in old.parts.items():
        want = Counter(p.tobytes() for p in parts)
        kept = []
        for p in g.parts[col]:
            key = p.tobytes()
            if want[key]:
                want[key]-=1
            else:
                kept.append(p)
        assert not +want, (col, sum(want.values()))
        if kept:
            g.parts[col] = kept
        else:
            del g.parts[col]
    for q in old.net:
        g.net.remove(q)
    g.stats['sports-grounds'] -= old.stats['sports-grounds']
    return old.stats['sports-grounds']


def _courts(s):
    # Keep the grid, linework, transparent backboards, regulation-height rims
    # and woven nets; only the Xueyuan court kit has this 2026 finish.
    a = s.models['basket']
    assert len(s.places['basket']) == 15
    for old,new in [('#849b87','#5098df'),('#b47763','#355679'),
                    ('#155e55','#1c292e'),('#143d3d','#202930')]:
        a.parts[new].extend(a.parts.pop(old))
    for k in (-1,1):
        # Upper rectangle around the rear bracing, separate from the white
        # shooter's square on the front face of the clear backboard.
        for side in (-1,1):
            a.beam((0,3.165,14.36*k),(side*.762,3.64,12.867*k),.041,.046,'#1d282c')
            a.box(side*.389,3.259,k*12.879,.041,.548,.049,'#1d282c')
        a.box(0,3.534,k*12.879,.806,.043,.049,'#1d282c')
        a.box(0,1.66,14.36*k,.264,.246,.248,'#222f36')
    # The 2026 fair photographs show shallow heads on a pale crossarm
    # directly above each pole. Swap the dedicated kit, preserving placements.
    light = Geometry(s.key)
    light.begin('Court lights')
    light.post(0,0,0,.92,.17,'#939fa4',8)
    light.post(0,0,.92,12.493,.11,'#b6c0c1',8)
    light.box(0,12.246,0,2.713,.101,.171,'#aeb8b9')
    for u in (-1.107,-.374,.374,1.107):
        light.box(u,12.243,0,.063,.091,1.008,'#aeb8b9')
        for side in (-1,1):
            light.beam((u,12.067,side*.252),(u,12.201,side*.735),.561,.105,'#748183')
            light.beam((u,12.006,side*.27),(u,12.136,side*.727),.49,.032,'#e7eddd')
    s.models['Court lights'] = light
    # The east lamp at z=66 used to stand on the gate leaf. Slide it to
    # the outside of the jamb, on the same sideline.
    for i,(x,y,z,r,k) in enumerate(s.places['Court lights']):
        if abs(x-57.9)<.001 and abs(z-66)<.001:
            s.places['Court lights'][i] = (x,y,63.793,r,k)
    s.static.tile([9,57,57,217],.196,'#79878f')


def _clear_paths(s):
    # Old whole-block V4 top beams survived site_sports.clean because
    # their far endpoint crossed x=59.3. They spanned the new north entry
    # in mid-air. Constrain the remaining strip to that one fence's extents.
    counts = Counter()
    def select(m,v,lo,hi,mid):
        if m==4:
            q = ((lo[:,0]>=-42.12) & (hi[:,0]<=66.06) & (hi[:,0]>=59.3) &
                 (lo[:,2]>=41.92) & (hi[:,2]<=220.88) &
                 (lo[:,1]>=-.001) & (hi[:,1]<=3.81))
            counts['legacy fence'] += int(q.sum())
            return q
        cut = np.zeros(len(v),dtype=bool)
        for z,centres in [(29,[-149,-147,-61,15,17,63,65]),
                          (231.2,[-148.2,-146.2,-62.2,-60.2,63.8,65.8])]:
            cut |= ((lo[:,2]>z-.18) & (hi[:,2]<z+.18) &
                    (np.abs(mid[:,0,None]-np.array(centres))<.946).any(1))
        cut |= ((lo[:,0]>68.025) & (hi[:,0]<68.375) &
                (lo[:,2]>63.64) & (hi[:,2]<69.56))
        cut &= ((lo[:,1]>.098) & (hi[:,1]<.341))
        counts['kerb'] += int(cut.sum())
        return cut
    s.edit({0,4},select,'Observed stadium | dangling perimeter and route openings')
    assert counts['legacy fence']==512 and counts['kerb']%12==0, counts
    return dict(counts)


def _panel_run(g,a,b,y,h,cuts,base=0.,res=3.185,skip_ends=()):
    """Mesh ends at every opening. Use discrete jambs so neither a post,
    a mid rail nor the mesh itself bisects the unobstructed walking space.
    Cuts are [centre, clear width, status] on the variable X or Z axis.
    """
    horizontal = a[1]==b[1]
    axis = 0 if horizontal else 1
    def pt(u):
        return (u,a[1]) if horizontal else (a[0],u)
    def bar(u,v,level,dim,col=GREEN):
        x,z=pt(u)
        X,Z=pt(v)
        g.beam((x,level,z),(X,level,Z),dim,dim,col)
    def frame(u,v):
        x,z = pt(u)
        X,Z = pt(v)
        sections = max(1,round((v-u)/res))
        for j,t in enumerate(np.linspace(u,v,sections+1)):
            if ((j==0 and (u!=a[axis] or 0 in skip_ends)) or
                    (j==sections and (v!=b[axis] or 1 in skip_ends))):
                continue
            px,pz = pt(t)
            g.box(px,y+h*.5,pz,.091,h,.091,GREEN)
            if not base:
                g.box(px,y+.116,pz,.164,.232,.164,'#89908b')
        if base:
            g.beam((x,(y+base-.134)/2,z),(X,(y+base-.134)/2,Z),.294,y+base+.134,'#c6c6b8')
        lo = y+base+.086
        g.mesh(x,z,X,Z,lo,y+h-.044)
        for level in [lo,y+h-.046]:
            bar(u,v,level,.084)
        if not base:
            bar(u,v,y+h*.512,.051)
    u=a[axis]
    for t,w,status in cuts:
        l,r = t-w/2,t+w/2
        assert u<l<r<b[axis]
        frame(u,l)
        for f in (l,r):
            x,z=pt(f)
            g.box(x,y+h*.5,z,.143,h,.143,GREEN)
            g.box(x,y+h+.006,z,.165,.054,.165,'#546963')
        if h>3.1:
            bar(l,r,y+h-.028,.126)
        if status=='closed':
            for u0,v0 in ((l+.091,t-.03),(t+.03,r-.091)):
                x,z=pt(u0)
                X,Z=pt(v0)
                g.mesh(x,z,X,Z,y+.126,y+2.393)
                bar(u0,v0,y+.109,.076)
                bar(u0,v0,y+2.431,.076)
                bar(u0,v0,y+1.095,.061)
                for pt0 in (u0,v0):
                    x0,z0=pt(pt0)
                    g.box(x0,y+1.27,z0,.061,2.352,.065,GREEN)
        u=r
    frame(u,b[axis])


def _perimeter(s,data):
    g = s.static
    e = data['entrances']
    # Keep the full existing TD corridor (including the outside signs).
    # The west edge of its equipment reaches x=-58.31.
    g.poly(rect(FRONT,39.8,-58.925,226.3),.024,'#acada6',.158)
    g.poly(rect(-62.034,28.78,-59.97,231.404),.059,'#829aa5',.189)
    for a,b in [(39.8,49.2),(216.,226.3)]:
        _panel_run(g,(FRONT,a),(FRONT,b),.021,2.132,[],.364,skip_ends=(0,) if a==39.8 else (1,))
    for z,h,which in [(39.8,2.132,'trackNorth'),(226.3,2.948,'trackSouth')]:
        _panel_run(g,(FRONT,z),(-58.925,z),.021,h,e[which],.364,2.672)
        x = e[which][0][0]
        a,b = (28.782,45.6) if z<100 else (220.,231.404)
        g.poly(rect(x-1.273,a,x+1.273,b),.057,'#acb0ab',.191)
        s.protect(rect(x-1.45,a,x+1.45,b),'stadium approach')
    s.protect(rect(-62.266,28.82,-59.74,231.369),'east track footway')
    for x in (-143.671,-127.114,-108.26,-92.245,-72.746):
        g.box(x,1.683,39.933,.249,.324,.148,'#c4c8c5')
    # Narrow clipped hedge seen behind the north fence; preserve the
    # existing row of mature trees along the street.
    rng = np.random.default_rng(988)
    for a,b in [(-158.92,-149.53),(-145.82,-62.863)]:
        g.box((a+b)*.5,.281,39.017,b-a,.712,.731,'#3f6039')
        for x in np.linspace(a+.298,b-.298,round((b-a)/.723)):
            g.orb(x,.57,39.012+rng.uniform(-.054,.054),.592,rng.uniform(.261,.364),.472,
                  rng.choice(['#507242','#557b42','#4b733f']),6,3)
    # The three western breaks meet the open aisle between the courts.
    # The metal gate on the eastern service link was mapped as locked.
    for a,b,key in [((9,57),(57,57),'basketNorth'),((9,217),(57,217),'basketSouth'),
                    ((9,57),(9,217),'basketWest'),((57,57),(57,217),'basketEast')]:
        _panel_run(g,a,b,.205,3.42,e[key],skip_ends=(0,1) if a[0]==b[0] else ())
    for x,z in ((8.1,100),(8.1,148),(57.9,63.793),(57.9,179)):
        g.box(x+.133,2.079,z,.232,.572,.434,'#bfc5c2')
        g.box(x+.251,2.079,z,.018,.491,.355,'#d0d5cd')
    # Pavers meet the service lane, interrupted at its junction with the
    # lower asphalt. Slope the last 2.2 metres up to the existing apron.
    for a,b in [(28.78,65.125),(68.675,231.412)]:
        g.poly(rect(62.755,a,65.016,b),.092,'#c0bdb1',.226)
        for z in np.arange(a+.783,b-.08,2.215):
            g.tile([62.778,z,64.993,z+.017],.097,'#95968d')
        for x in (62.824,64.949):
            g.box(x,.097,(a+b)*.5,.124,.036,b-a,'#aca99e')
    g.poly(rect(59.262,65.125,68.439,68.675),.072,'#919999',.206)
    g.quad((57,.196,65.125),(57,.196,68.675),(59.262,.072,68.675),(59.262,.072,65.125),'#8b9697')
    g.poly(rect(15.322,28.781,17.878,54.448),.081,'#b8bab1',.216)
    g.quad((15.322,.081,54.448),(15.322,.196,57),(17.878,.196,57),(17.878,.081,54.448),'#b8bab1')
    for box in [(15.046,28.781,18.152,57),(62.489,28.79,65.254,231.33),(57,64.883,68.4,68.929)]:
        s.protect(rect(*box),'basketball approaches')


def build(s):
    if s.key!='xueyuan':
        return []
    d = read(DATA)
    g = s.static
    g.begin(SECTION)
    old = _retire(s)
    frame = _replace_frame(s)
    paths = _clear_paths(s)
    _apron(g)
    _tiers(g)
    _booth(g)
    _courts(s)
    _perimeter(s,d)
    s.notes.append(dict(section=SECTION,source='evidence/observed-athletics.json',
                        oldStand=old,oldBasketFrame=frame,paths=paths,
                        views=[r['key'] for r in d['views']]))
    # Outdoor court records are created only after the initial close-up pass.
    out = []
    for v in d['views']:
        if v['id']!=STAND:
            continue
        source = d['sources'][v['source']]
        out.append(dict(id=STAND,title=v['title'],code='refine-obs-athletics-'+v['key'],
                        target=v['target'],eye=v['eye'],fov=v['fov'],aspect=v['aspect'],
                        url=source['url'],sourceTitle=source['title'],description=v['description']))
    return out


def catalog(byid,add,ref,pose):
    d = read(DATA)
    for bid, keys in [(STAND,['stand']),('XY-SPORT',['athletics','north','south','trackPath']),
                      ('XY-BASKET',['cup','fair','courts','service','road','walk'])]:
        b = byid[bid]
        for k in keys:
            source = d['sources'][k]
            code = 'XY.ATH.' + k.upper()
            ref(code,source['title'],source['url'],source['observation'],source.get('date','公开资料'))
            if code not in b['sourceIds']:
                b['sourceIds'].append(code)
    for v in d['views']:
        if v['id']==STAND:
            continue
        b = byid[v['id']]
        b['near'].append(pose(v['title'],v['target'],v['eye'],v['fov'],v['aspect'],
                              'refine-obs-athletics-'+v['key']))
        b.setdefault('fieldNotes',[]).append([v['title'],v['description']])
    b = byid[STAND]
    b['facade'] = '弧形挑棚下是浅色墙面和蓝色“北航体育场”五字。浅蓝色看台分为上下两层，横向通道装有白色栏杆，靠近跑道能看到通风窗和雨棚。'
    b['limits'] += '场名、墙面和通道参照 2026 年校运会照片。台阶级数、门洞宽度和栏杆间距为估计。'
    b['aliases'] = list(dict.fromkeys([*b['aliases'],'北航体育场','体育场主席台','体育场西看台']))
    a = byid['XY-SPORT']
    a['facade'] += '田径场南北两头都有围网和出入口，东侧步道位于跑道与 TD 线之间。'
    a['limits'] += '围网开口参照公开地图拟合，东侧步行线的通行情况以现场为准。'
    basket = byid['XY-BASKET']
    basket['facade'] = '十五片球场分三列五排。蓝色场地上有深蓝色中圈和罚球区，篮架为深色，白框透明篮板下悬着橙色篮圈。沿边设有围网和高杆灯。'
    basket['position'] += '从北侧校道向南可到篮球场北侧入口。'
    basket['limits'] += '场地颜色和灯架参照 2026 年秋季实拍。东侧金属门在公开地图中标记为锁闭，未作为通行入口。'
