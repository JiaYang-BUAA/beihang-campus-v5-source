"""Xueyuan north sunken court. All changes use the original V5 levels.
The interior below the canteen is not surveyed. No new route is inferred.
"""
from collections import Counter
from math import cos, sin, pi, dist
import numpy as np
import shapely as sh
from shapely.geometry import box as rect, Polygon, Point
from sitekit import Geometry
from site_courts import slab, glassrail, stairs, GLASS, STEEL

ALBUM = 'https://zwb.buaa.edu.cn/info/1308/3500.htm'
PAN = 'https://www.720yun.com/vr/b9ejzgwnvv6?s=15110279'
EAST = 'https://zwb.buaa.edu.cn/info/1193/4622.htm'
SECTION = 'Xueyuan | new north recheck'
TOP, BOTTOM = .219, -3.25
MID = (TOP+BOTTOM)*.5
SIDES = [(-115.15,1,-133.),(-50.84,-1,-33.)]
FLIGHTS = [(-449.14,1),(-400.11,-1)]
WELLS = [(-133.,-430.,-120.,-422.),(-46.,-430.,-33.,-422.)]
HALLS = [(-461.697,1),(-390.094,-1)]
XC = -82.945
SLATE, TRIM, NOSING = '#939b9e','#c5cbd0','#707e80'


def _replace(g,old):
    # A chunk must match in its entirety, including material and winding.
    # This is deliberately independent of unrelated geometry in other passes.
    for col,pieces in old.parts.items():
        wanted = Counter(a.tobytes() for a in pieces)
        keep = []
        for item in g.parts[col]:
            key = item.tobytes()
            if wanted[key]:
                wanted[key] -= 1
            else:
                keep.append(item)
        if +wanted:
            raise ValueError(('North court source changed',col,sum(wanted.values())))
        if keep:
            g.parts[col] = keep
        else:
            del g.parts[col]
    for name,n in old.stats.items():
        g.stats[name] -= n
    return sum(old.stats.values())


def _previous(s,edge,court):
    # Reproduce only the straight stairs, old wells and their rails, plus
    # the two posts and segmented crossbars in front of the court doors.
    old = Geometry(s.key)
    old.begin('XY north | lower level')
    holes = [rect(*v) for v in WELLS]
    slab(old,edge.difference(sh.union_all([court,*holes])),TOP,.379)
    for x,side,_ in SIDES:
        for z,Z in [(-452.19,-449.95),(-447.04,-402.1),(-399.19,-396.76)]:
            glassrail(old,(x,z),(x,Z),TOP)
        for z in (-448.495,-400.645):
            stairs(old,(x,z),side,0,2.9,TOP,BOTTOM)
    for x,z,X,Z in WELLS:
        for v in (z,Z):
            glassrail(old,(x,v),(X,v),TOP)
        for u in (x,X):
            glassrail(old,(u,z),(u,Z),TOP)
        for u in (x+.75,X-.75):
            old.post(u,-426,BOTTOM,BOTTOM+.54,.71,'#8e9290',18)
        for k in range(4):
            old.box((x+X)*.5,BOTTOM+.064,-426+.38*k-1.76,5.6,.088,.27,'#8c9089')
    old.begin('New North | aluminium returns, vents and casements')
    for z,sign in HALLS:
        # The old horizontal member used 18 abutting boxes, duplicating
        # their internal end faces. Replace it with one continuous member.
        for j in range(18):
            old.box(XC+(j-8.5)*(24.70-.105)/18,2.839,z+sign*.296,
                    (24.70-.105)/18,.067,.079,'#9da6a7')
        for j in (8,9):
            old.box(XC+(j-8.5)*(24.70-.105)/18,1.565,z+sign*.32,
                    (24.70-.105)/18,.055,.123,'#9da6a7')
        old.post(XC,z+sign*2.11,.207,3.531,.211,'pier:#bfbbb2',12)
        old.post(XC,z+sign*2.11,.205,.38,.248,'#7d8584',12)
    return _replace(s.static,old)


def _thresholds(s):
    # An old V3 guard crosses the later ground-floor door pair in each
    # court-facing facade. Preserve the shorter guard runs near the wings.
    def fence(m,t,lo,hi,mid):
        band = ((lo[:,2]>-460.32)&(hi[:,2]<-460.26))|(
                 (lo[:,2]>-391.71)&(hi[:,2]<-391.65))
        return (band & (lo[:,0]>-104.911) & (hi[:,0]<-61.003) &
                (lo[:,1]>.091) & (hi[:,1]<1.204))
    s.edit({22},fence,'xy-newnorth-door-obstruction')

    # The apex of one old lawn patch rose through the paved north terrace.
    # Its lower reaches were already clipped by the site's original cut.
    def apex(m,t,lo,hi,mid):
        peak = (hi[:,1]>.72)&(hi[:,1]<.809)
        flank = ((hi[:,2]>-461.71) &
                 (np.isclose(hi[:,1],.24916,atol=.001) |
                  np.isclose(hi[:,1],.56099,atol=.001)))
        return ((lo[:,0]>-112.79)&(hi[:,0]<-88.81)&
                (lo[:,2]>-466.24)&(hi[:,2]<-453.19)&(peak|flank))
    s.edit({11},apex,'xy-newnorth-lawn-above-paving')
    g = s.static
    # Resolve the 2.85 m strip between the north slab edge and the ground
    # entrance. The last section slopes back to the existing deck level.
    g.box(-82.995,.135,-460.788,79.858,.227,1.756,'#bbbcb8')
    g.quad((-122.924,.2485,-459.91),(-122.924,TOP,-458.85),
           (-43.066,TOP,-458.85),(-43.066,.2485,-459.91),'#bbbcb8')
    for z,sign in HALLS:
        def part(dx,y,d,w,h,depth,color):
            g.box(XC+dx,y,z+d*sign,w,h,depth,color)
        part(0,2.839,.296,24.70-.105,.067,.079,'#9da6a7')
        part(0,1.565,.32,(24.70-.105)/9,.055,.123,'#9da6a7')
        for side in (-1,1):
            part(1.371*side,1.556,.353,.09,2.731,.114,'#adb8ba')
            part(1.413*side,1.659,.422,.054,2.91,.106,'#506369')
            part(1.324*side,1.349,.406,.033,2.206,.061,'#d1d5d3')
        part(0,2.845,.391,2.891,.099,.153,'#aab5b7')
        part(0,2.971,.371,2.929,.139,.144,'#49565a')
        part(0,.267,.631,2.779,.068,.775,'#9fa5a3')
        for y in (.404,2.579):
            part(0,y,.373,2.657,.059,.064,'#82969a')


def _guard(g,A,B,glass=True,count=None,h=1.031,first=0):
    # A and B are [x,y,z] on a stair nosing or landing. The railing remains
    # vertical even where the stringer is inclined.
    a,b = np.asarray(A),np.asarray(B)
    length = dist(a[[0,2]],b[[0,2]])
    n = count if count is not None else max(1,round(length/1.39))
    for dy,w,t in ((.098,.061,.061),(h,.069,.056)):
        g.beam(a+[0,dy,0],b+[0,dy,0],w,t,STEEL)
    if glass:
        g.quad(a+[0,.116,0],b+[0,.116,0],b+[0,h-.024,0],a+[0,h-.024,0],GLASS)
    else:
        g.beam(a+[0,.574,0],b+[0,.574,0],.038,.041,TRIM)
    for i in range(first,n):
        x,y,z = a+(b-a)*i/n
        g.box(x,y+(h-.03)*.5,z,.053,h+.033,.053,STEEL)


def _run(g,x,z,dx,dz,width,y,Y,length,outer):
    # Eleven rises. Both end landings are supplied by the caller. Thin
    # closed risers and an inclined soffit leave the underside open.
    step = length/10
    rise = (y-Y)/11
    def p(t,v,H):
        return (x+t*dx-v*dz,H,z+t*dz+v*dx)
    half = width/2
    for j in range(10):
        a,b = step*j,step*(j+1)
        h = y-(j+1)*rise
        plate = '#c5c6c0' if j%2 else '#b7bcb9'
        g.quad(p(a,-half,h),p(a,half,h),p(b,half,h),p(b,-half,h),plate)
        # The approach slab already exposes its own front edge.
        if j:
            g.quad(p(a,-half,h),p(a,-half,h+rise),p(a,half,h+rise),p(a,half,h),SLATE)
        g.quad(p(a+.026,-half+.025,h+.007),p(a+.026,half-.025,h+.007),
               p(a+.061,half-.025,h+.007),p(a+.061,-half+.025,h+.007),NOSING)
    g.quad(p(length,-half,Y),p(length,-half,Y+rise),
           p(length,half,Y+rise),p(length,half,Y),SLATE)
    g.quad(p(0,-half,y-.254),p(length,-half,Y-.254),
           p(length,half,Y-.254),p(0,half,y-.254),'#8c969d')
    for side in (-1,1):
        v = half*side
        g.beam(p(0,v,y-.112),p(length,v,Y-.112),.101,.365,TRIM)
        if not outer or outer==side:
            _guard(g,p(0,v,y),p(length,v,Y),bool(outer),3)



def _landing(g,P,a,b,c,d,y,thick,color):
    # Flush joint at the terrace edge. Leave out the internal vertical face.
    def p(u,v,h):
        return P(u,v,h)
    g.quad(p(a,c,y),p(a,d,y),p(b,d,y),p(b,c,y),color)
    g.quad(p(a,d,y-thick),p(a,c,y-thick),p(b,c,y-thick),p(b,d,y-thick),color)
    for u,v,w,r in ((a,c,b,c),(b,c,b,d),(b,d,a,d)):
        g.quad(p(u,v,y),p(w,r,y),p(w,r,y-thick),p(u,v,y-thick),color)


def _switchback(g,x,side,z,toward,letter):
    # From the western panorama the A and D screens face the lawn. Two
    # short parallel flights share a curved intermediate landing. d is
    # measured in from the side deck and t is measured down the first run.
    def P(d,t,y):
        return x+side*d,y,z+toward*t
    def block(a,b,c,d,y,Y,col):
        g.box(*P((a+b)/2,(c+d)/2,(y+Y)/2),b-a,Y-y,d-c,col)
    length,radius = 3.017,1.774
    wall = 1.951
    _landing(g,P,0.,1.952,-1.517,0.,TOP,.274,'#c6c8c4')
    _guard(g,P(0,-1.464,TOP),P(1.86,-1.464,TOP),count=2,first=1)
    _run(g,*P(1.028,0.,TOP)[::2],0,toward,1.689,TOP,MID,length,side*toward)
    _run(g,*P(2.874,length,MID)[::2],0,-toward,1.689,MID,BOTTOM,length,side*toward)
    # The intermediate deck and outer glass return occupy the same arc.
    arc = [P(wall-radius*cos(a),length+radius*sin(a),MID)
           for a in np.linspace(0.,pi,15)]
    cap = Polygon([(u,v)for u,h,v in arc])
    g.poly(cap,MID,'#c2c6c5',.266)
    for i,(start,end) in enumerate(zip(arc,arc[1:])):
        a,b = np.array(start),np.array(end)
        g.beam(a+[0,1.032,0],b+[0,1.032,0],.061,.059,STEEL)
        g.beam(a+[0,.092,0],b+[0,.092,0],.055,.055,TRIM)
        g.quad(a+[0,.113,0],b+[0,.113,0],b+[0,1.014,0],a+[0,1.014,0],GLASS)
        if i%2==0:
            g.box(*P(wall-radius*cos(i*pi/14),length+radius*sin(i*pi/14),
                     MID+.522),.043,1.038,.043,STEEL)
    # The central stone wall supports the landing and has a real opening
    # above the top rail. Unreadable designations stay unlettered.
    a,b = wall-.094,wall+.094
    stone = '#aaaba4'
    block(a,b,-1.479,-.121,BOTTOM-.006,1.968,stone)
    block(a,b,.892,length+.177,BOTTOM-.006,1.968,stone)
    block(a+.006,b-.006,-.124,.895,BOTTOM-.011,.722,stone)
    block(a+.006,b-.006,-.124,.895,1.709,1.968,stone)
    block(a-.021,b+.021,-1.494,length+.209,1.962,2.011,'#c1c0b5')
    if letter:
        # Both marks can be recognised from the middle of the lawn. D is
        # seen through the opening from behind, as in the winter panorama.
        g.label(letter,P(wall,.386,1.215),.741 if letter=='A' else .671,
                '#164384' if letter=='A' else '#a82c5a','west')
        for d in (-.23,.23):
            g.box(*P(wall,.386+d,.766),.063,.143,.059,'#626968')
    p = P(3.721,0.,BOTTOM)
    g.box(p[0],p[1]+.517,p[2],.059,1.058,.061,STEEL)


def _wide_stair(g,x,side,hole):
    # The long side wells hold the broad direct flights in album frames
    # 88–92. Both flights face into the lower gallery. The shop location
    # in the 2024 notice corroborates the east flight, not its dimensions.
    center,width = -426.02,4.012
    def P(d,v,y):
        return x+side*d,y,center+v
    start,run,pause = 1.529,3.064,1.149
    half = width/2
    for a,b in zip(hole.exterior.coords,list(hole.exterior.coords)[1:]):
        if abs(a[0]-x)<.001 and abs(b[0]-x)<.001:
            lo,hi = sorted((a[1],b[1]))
            sections = [((x,lo),(x,center-half)),((x,center+half),(x,hi))]
            if a[1]>b[1]:
                sections = [(v,u) for u,v in sections]
        else:
            sections = [(a,b)]
        for c,d in sections:
            p,q = (c[0],TOP,c[1]),(d[0],TOP,d[1])
            g.beam((c[0],TOP+.077,c[1]),(d[0],TOP+.077,d[1]),.197,.164,SLATE)
            _guard(g,p,q,h=1.161)
    # Level grade landing and short pause halfway down.
    _landing(g,P,0.,start,-half,half,TOP,.27,'#c5c5be')
    g.box(*P(start+run+.5*pause,0,MID-.113),pause,.226,width,'#c4c5c2')
    for k in (-1,1):
        for d,D,y in ((0.,start,TOP),(start+run,start+run+pause,MID)):
            # One of the two junction posts belongs to the well guard.
            _guard(g,P(d,k*half,y),P(D,k*half,y),False,1,
                   first=int(d==0. and k==side))
        p = P(start+2*run+pause,k*half,BOTTOM)
        g.post(p[0],p[2],BOTTOM-.01,BOTTOM+1.037,.037,STEEL,7)
    _run(g,x+side*start,center,side,0,width,TOP,MID,run,0)
    _run(g,x+side*(start+run+pause),center,side,0,width,MID,BOTTOM,run,0)
    # Downstand and fastening plates at the ends of the stair landing.
    for v in (-1.735,1.735):
        g.box(*P(start+run+pause*.5,v,(BOTTOM+MID-.219)/2),
              .194,MID-BOTTOM-.189,.212,'#959995')


def _circulation(s):
    g = s.static
    edge = sh.union_all([rect(-122.945,-458.85,-43.075,-390.19),
                         rect(-139.94,-441.932,-26.073,-405.133)])
    court = rect(-115.15,-452.19,-50.84,-396.76)
    old = _previous(s,edge,court)
    g.begin(SECTION)
    _thresholds(s)
    holes = [rect(x+1.253,z+1.253,X-1.253,Z-1.253).buffer(1.253,quad_segs=4)
             for x,z,X,Z in WELLS]
    slab(g,edge.difference(sh.union_all([court,*holes])),TOP,.391)
    for (x,side,outer),hole in zip(SIDES,holes):
        _wide_stair(g,outer,side,hole)
        # Only the openings leading to the corner stair landings interrupt
        # the gallery guard. No rail or raised kerb crosses a walking line.
        for a,b in [(-452.124,-450.627),(-449.093,-400.164),(-398.614,-396.823)]:
            _guard(g,(x,TOP,a),(x,TOP,b),h=1.153)
            g.box(x,TOP+.074,(a+b)/2,.182,.153,b-a,'#9ca2a2')
            g.box(x,TOP+1.037,(a+b)/2,.033,.036,b-a,TRIM)
            g.box(x,TOP+.572,b,.049,1.162,.051,STEEL)
        for z,toward in FLIGHTS:
            letter = ('A' if toward>0 else 'D') if side==1 else ''
            _switchback(g,x,side,z,toward,letter)
    return old



def _gallery(g):
    # Silver downstand and its panel seams, held clear of the stair gaps.
    for z,side in ((-452.19,1),(-396.76,-1)):
        g.box(-82.995,-.126,z+.032*side,64.206,.663,.106,'#babfc2')
        for x in np.linspace(-114.83,-51.02,42):
            g.box(x,-.12,z+.091*side,.021,.634,.022,'#8b999e')
    for x,sign,_ in SIDES:
        g.box(x+sign*.013,-.123,-424.62,.127,.663,48.864,'#b4bcc2')
        for z in np.linspace(-448.91,-400.358,30):
            g.box(x+sign*.084,-.126,z,.021,.636,.021,'#8b989b')
        for z in np.linspace(-450.44,-398.454,11):
            g.post(x-sign*2.933,z,-.214,-.152,.119,'#d8d6c9',8)

    # The summer panorama shows the south lower frontage between two
    # existing column centres. Use the span, not the sign, for placement.
    xc = -80.0495
    def part(dx,y,d,w,h,depth,colour):
        g.box(xc+dx,y,-390.229-d,w,h,depth,colour)
    wall,glass = '#e0e0d7','pane:#415b62'
    part(0,-1.775,.271,9.801,2.949,.104,'#536568')
    part(0,-.574,.387,9.972,.367,.376,wall)
    part(0,-.371,.393,10.016,.131,.458,'#919a99')
    for sign in (-1,1):
        part(sign*4.664,-1.925,.353,.491,2.602,.249,wall)
        part(sign*3.377,-1.927,.366,1.94,2.522,.164,glass)
        part(sign*3.372,-1.488,.478,1.927,.053,.052,'#999e99')
        for u in (2.402,3.369,4.346):
            part(sign*u,-1.92,.482,.056,2.518,.085,TRIM)
        part(sign*1.961,-1.959,.379,.778,2.548,.231,'#686765')
        for y in np.arange(-3.064,-.796,.197):
            part(sign*1.961,y,.506,.743,.021,.021,'#a3a09b')
        part(sign*.746,-1.943,.368,1.45,2.481,.141,glass)
        for u in (.043,1.451):
            part(sign*u,-1.952,.462,.057,2.469,.078,TRIM)
        part(sign*.151,-2.086,.554,.046,.78,.077,'#c6c9c8')
    for y in (-3.134,-1.143):
        part(0,y,.499,2.922,.076,.077,TRIM)
    part(0,-3.218,.817,3.127,.068,.829,'#a4aaa6')


def _level(x,z):
    # Follow the exact existing V5 mounds, including their shallow shoulders.
    u = np.clip((x+110.78)/55.47,0,1)
    v = np.clip((z+445.75)/41.18,0,1)
    return BOTTOM+.078+np.maximum(0,np.sin(pi*u)*np.sin(pi*v))*(
        .84+.28*np.sin(x*.221+z*.124)+.14*np.sin(z*.38))


def _flower(g):
    # The dried pink-brown spikes in the wintry panorama still have a green
    # base. Small crossed blades and a few flowers share one instanced mesh.
    for i in range(13):
        a = 2.39*i
        x,z = .094*i**.5*cos(a),.094*i**.5*sin(a)
        h = .336+.162*cos(1.73*i)
        u,v = .122*cos(a+.79),.122*sin(a+.79)
        g.raw([(x-u,-.024,z-v),(x+u,-.024,z+v),(x+.067*cos(a),h,z+.074*sin(a))],
              [[0,1,2]],('#7e6d43','#84913d','#97704c','#917243')[i%4])
        if i%3==0:
            p,q = x+.067*cos(a),z+.074*sin(a)
            g.raw([(p,h-.051,q),(p-.044,h+.018,q),(p+.036,h,q+.044),
                   (p+.017,h+.012,q-.036)],[[0,1,2],[0,2,3],[0,3,1]],
                  '#ad6b77' if i%2 else '#b57977')


def _planting(s):
    # Match the registered stones themselves, not an assumed continuous path.
    g = s.static
    stones = []
    for t in g.parts['#c1beb3']:
        if len(t)!=12:
            continue
        x,y,z = t[0,0]
        if -111.54<x<-54.46 and -446.33<z<-404.11 and BOTTOM<y<-1.52:
            stones.append(Polygon(t.reshape(-1,3)[:,[0,2]]).convex_hull)
    if not stones:
        raise ValueError('Missing north stepping stones')
    path = sh.union_all(stones)
    # One old watering ring touches a stone and the plant's stakes straddle
    # the same slab. Move the basin and plant together on the same mound.
    ring = 0
    for col in ('#8f7550','#726140','#775d39'):
        for i,t in enumerate(g.parts[col]):
            if not (-67.58<t[0,0,0]<-66.42 and -411.58<t[0,0,2]<-410.42):
                continue
            q = t.copy()
            q[:,:,0] -= 1.8
            q[:,:,1] += _level(q[:,:,0],q[:,:,2])-_level(t[:,:,0],t[:,:,2])
            g.parts[col][i] = q
            ring += 1
    if ring!=42:
        raise ValueError(('Unexpected north watering basin',ring))
    adjusted = 0
    for name in ('Braced sapling','Tuft'):
        for i,(x,y,z,angle,scale) in enumerate(s.places[name]):
            if y>-1.52 or not (-111<x<-55 and -446<z<-404):
                continue
            if name=='Braced sapling' and abs(x+67)<.01 and abs(z+411)<.01:
                x -= 1.8
            elif name=='Tuft' and Point(x,z).distance(path)<.34:
                x += -1.41 if x<-90 else 1.455
            else:
                continue
            if Point(x,z).distance(path)<(.34 if name=='Tuft' else 1.2):
                raise ValueError('Planting still on a north court path')
            s.places[name][i] = (x,float(_level(x,z)),z,angle,scale)
            adjusted += 1
    # Two visible runs of flowers and a scatter of short, L-headed lights.
    s.kit('New North flower spikes',_flower)
    exclusion = path.buffer(.472,quad_segs=3)
    sh.prepare(exclusion)
    grasses = 0
    for j,stone in enumerate(stones):
        x,z = stone.centroid.coords[0]
        if j%5==3 and -444.7<z<-405.94:
            a,b = stone.exterior.coords[:2]
            u,v = b[0]-a[0],b[1]-a[1]
            if abs(u*u+v*v-.36)<.068:
                u,v = -v,u
            d = (u*u+v*v)**.5
            px,pz = x+.944*u/d,z+.944*v/d
            if (-110.49<px<-55.54 and -445.51<pz<-405 and
                    Point(px,pz).distance(path)>.297):
                h = float(_level(px,pz))
                g.box(px,h+.215,pz,.037,.473,.047,'#464a49')
                g.box(px-.057*u/d,h+.46,pz-.057*v/d,.171,.064,.153,'#555957')
        for k in range(5):
            a = 2.399*(j*5+k)
            d = 1.166+.723*k+.108*cos(4.72*j)
            u,v = x+d*cos(a),z+d*sin(a)
            if not (-110.52<u<-55.53 and -445.55<v<-404.79):
                continue
            if sh.intersects_xy(exclusion,u,v) or (u<-93 and v>-420):
                continue
            s.place('New North flower spikes',u,float(_level(u,v)),v,a,
                    .971+.17*sin(4*a))
            grasses += 1
    return dict(adjusted=adjusted,spikes=grasses,stones=len(stones))


def build(s):
    if s.key!='xueyuan':
        return []
    if [-140,-459,-26,-390,BOTTOM] not in s.rooms:
        raise ValueError('The new north gallery must follow site_courts')
    old = _circulation(s)
    _gallery(s.static)
    garden = _planting(s)
    s.notes.append(dict(section=SECTION,removedOldStatic=old,upperY=TOP,
                        lowerY=BOTTOM,switchbacks=4,wideStairs=2,**garden))
    # XY-NORTH is created by site_catalog after ordinary entry registration.
    # Append these poses there without changing the four existing cameras.
    return []



def _views():
    return [
        ('west','西北角折梯与弧形平台',[-113.,-.75,-447.18],
         [-105.,1.2,-439.5],48,1.28),
        ('east','东侧大台阶',[-38.11,-1.589,-426.124],
         [-30.77,2.741,-425.46],57,1.23),
        ('gallery','柱廊与西侧楼梯',[-126.17,-2.124,-426.067],
         [-117.343,-1.321,-416.706],58,1.27),
        ('court','13 公寓一侧的庭院门厅',[-80.05,-1.918,-390.729],
         [-80.253,-1.614,-400.76],52,1.27),
        ('path','汀步与矮灯',[-95.85,-1.773,-437.83],
         [-99.4,-1.062,-424.43],60,1.3),
    ]


def catalog(byid,add,ref,pose):
    area = byid['XY-NORTH']
    ref('XY.OBS.NN.EAST','北航总务部 · 北区店面位置说明',
        EAST,'公告将北区店面描述为下沉广场东侧大台阶下。仅用于核对台阶方位。','2024-01-26')
    area['sourceIds'] = list(dict.fromkeys([*area['sourceIds'],'XY.OBS.NN.EAST']))
    # A tap on either broad stair must pick the existing court, even at
    # the outer landing. Keep its original anchor and every prior pose.
    outline = [[-115.15,-452.19],[-50.84,-452.19],[-50.84,-430.],[-33.,-430.],
               [-33.,-422.],[-50.84,-422.],[-50.84,-396.76],[-115.15,-396.76],
               [-115.15,-422.],[-133.,-422.],[-133.,-430.],[-115.15,-430.]]
    area.update(foot=[dict(shell=outline)],bounds=[-133.,-452.19,-33.,-396.76],
                area=round(Polygon(outline).area,2),
                position='北区学生 13 公寓在南，15 公寓在北。庭院西侧靠近北区食堂，东西两侧的平台上都有下行大台阶。',
                facade='从上层看，玻璃栏杆围住两侧的楼梯开口。庭院转角处，楼梯绕过带方孔的墙面转折。下层柱廊沿着草坡展开，汀步边有矮灯。',
                limits='总务部图集说明两栋公寓与北区食堂的地下空间相连。图中只展示室外可见的庭院、台阶和柱廊。楼梯级数、高差及门厅退距按图估算，室内路线与通行情况未核实。',
                latestChange='补东西两侧大台阶，调整转角楼梯、玻璃栏杆和门厅，移开汀步上的树撑及草丛。',
                geometryUpdated=True)
    area['aliases'] = list(dict.fromkeys([*area.get('aliases',[]),'新北下沉广场',
        '新北地下','新北东侧大台阶','新北西侧大台阶','北区下沉广场','新北地下一层']))
    seen = {v[3].get('code') for v in area['near'] if len(v)>3}
    for key,title,t,e,fov,lens in _views():
        code = 'refine-obs-newnorth-'+key
        if code not in seen:
            area['near'].append(pose(title,t,e,fov,lens,code))
