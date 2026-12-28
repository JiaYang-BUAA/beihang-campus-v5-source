"""Hangzhou west stand and the north return of the sports hall.

Local metres. Evidence, source frames and uncertain dimensions are documented
in evidence/observed-south.json. Retain the nine canopy masts, the central
windowed room and the original envelope of all three halls.
"""
from math import cos, pi, sin

import numpy as np
from shapely.geometry import box as rect
from sitekit import array


SPORT = 'https://h3i.buaa.edu.cn/info/1253/1509.htm'
VR = 'https://www.720yun.com/vr/b9ejzgwnvv6?s=15110397'
CENTRE = 357.
FRONT = -292.76
BASE = .181
PITCH = 15.52
BANK = 13.846
LOWER = (FRONT,BASE,1.034,.411)
CROSS = BASE+4*LOWER[3]
UPPER = (FRONT-4*LOWER[2]-2.16,CROSS,1.037,.448)
BACK = UPPER[0]-7*UPPER[2]
LIP = UPPER[1]+7*UPPER[3]
# Outer sections taper from the front of the second tier to its back.
# These counts describe the mesh, not a published seating plan.
END_ROWS = (27,24,19,13,7,3,0)
NAMES = ('HZ west stand blue','HZ west stand cyan','HZ west stand white')


def _chair(g,paint):
    # A single open, folded seat shell. Looking across the track is +x.
    # Rounded corners occur at both the head and the front of the pan.
    v = []
    for x,y,w in ((.218,.236,.185),(.231,.289,.226),(.158,.318,.231),
                  (-.113,.294,.231),(-.171,.352,.225),(-.206,.652,.219),
                  (-.207,.707,.188)):
        v.extend(((x,y,-w),(x,y,w)))
    g.raw(v,[(j,j+1,j+3) for j in range(0,12,2)] +
            [(j,j+3,j+2) for j in range(0,12,2)],paint)
    # Recessed support, open only where it meets the seat and the terrace.
    corners = [(-.13,-.153),(-.13,.153),(.092,.153),(.092,-.153)]
    for (x,z),(X,Z) in zip(corners,corners[1:]+corners[:1]):
        g.quad((x,0,z),(x,.303,z),(X,.303,Z),(X,0,Z),'#647177')


def _remove_stand(s):
    # Eight isolated original terrace slabs and the mismatched rectangular
    # pans and backs. The lower beam, windowed room and masts are separate.
    def select(mat,v,lo,hi,mid):
        return ((lo[:,0]>-305.811)&(hi[:,0]<-293.104)&
                (lo[:,2]>303.898)&(hi[:,2]<413.512)&
                (lo[:,1]>.808)&(hi[:,1]<4.633))
    s.edit({2,15,32,33},select,'hz-south-stand-former-rows')


def _rise(g,x,X,z,Z,y,Y,colour):
    # Treads and risers meet edge-to-edge. Never stack full-size boxes.
    g.quad((x,y,z),(x,Y,z),(x,Y,Z),(x,y,Z),'#979e9d')
    g.quad((x,Y,z),(X,Y,z),(X,Y,Z),(x,Y,Z),colour)


def _terraces(s,upper):
    g = s.static
    front,start,run,rise = UPPER if upper else LOWER
    rows = 7 if upper else 4
    g.begin('hz-south-stand-upper' if upper else 'hz-south-stand-lower')
    for row in range(rows):
        x,y = front-row*run,start+row*rise
        X,Y = x-run,y+rise
        for block in range(-3,4):
            if upper and block==0:
                continue
            mid = CENTRE+block*PITCH
            z,Z = mid-BANK/2,mid+BANK/2
            _rise(g,x,X,z,Z,y,Y,'#c5c8c2')
            for t in (z,Z):
                # Aisle treads are half as high as the terraces.
                g.quad((x,y+rise/2,t),(x,Y,t),(x-run/2,Y,t),(x-run/2,y+rise/2,t),'#a0a6a5')
            n = END_ROWS[row] if upper and abs(block)==3 else 27
            if n<27:
                lo,hi = (z,Z-n*.506) if block<0 else (z+n*.506,Z)
                g.flat(x-run/2,(lo+hi)/2,run-.013,hi-lo,Y+.025,'#6f8a43')
            for j in range(n):
                k = 26-j if upper and block==-3 else j
                v = mid+(k-13)*.506
                # Photo shows light seat pairs interrupting the blue rows,
                # with more cyan on the lower side of the cross aisle.
                t = (k+row*3+block*2+block*row)%11
                index = 2 if t in (1,2) else int((k+2*row+3*block)%5 < (1 if upper else 3))
                s.place(NAMES[index],x-run*.58,Y,v)
        for k in range(-4,4):
            mid = CENTRE+(k+.5)*PITCH
            half = (PITCH-BANK)/2
            z,Z = mid-half,mid+half
            if upper and k in (-1,0):
                if k==-1:
                    Z = CENTRE-7.176
                else:
                    z = CENTRE+7.176
            for i in range(2):
                u,h = x-i*run/2,y+i*rise/2
                _rise(g,u,u-run/2,z,Z,h,h+rise/2,'#dadbd4')
                g.flat(u-.046,(z+Z)/2,.043,Z-z-.081,h+rise/2+.007,'#8d989a')


def _stand(s):
    _remove_stand(s)
    for key,col in zip(NAMES,('#2477a2','#319cb2','#e7e9df')):
        s.kit(key,lambda g,c=col:_chair(g,c))
    _terraces(s,False)
    _terraces(s,True)
    g = s.static
    g.begin('hz-south-stand-landings')
    half = 3.5*PITCH + (PITCH-BANK)/2
    x0 = FRONT-4*LOWER[2]
    side = CENTRE-half,CENTRE+half
    # Keep the black service lane at the track edge in place.
    g.poly(rect(FRONT,side[0],-290.32,side[1]),BASE,'#b8bdb7',.271)
    g.tile((UPPER[0],side[0],x0,side[1]),CROSS,'#d2d4ce')
    for t in np.arange(side[0]+.638,side[1]-.25,1.511):
        g.flat((UPPER[0]+x0)/2,t,2.143,.027,CROSS+.009,'#a8aeaa')
    # A blank parapet below the two windows is visible in both photos.
    # The existing room's front is x=-303.705. Keep both side stairs free.
    g.tile((-301.44,CENTRE-7.176,UPPER[0],CENTRE+7.176),CROSS,'#c9cbc4')
    g.box(-302.58,2.993,CENTRE,2.286,2.382,14.35,'#c0c3bd')
    g.box(-302.58,4.224,CENTRE,2.339,.119,14.37,'#dddeda')
    for d in (-1,1):
        t = CENTRE+7.177*d
        g.box(-302.361,3.348,t,2.72,2.59,.104,'#b9bfbb')
        for j in range(7):
            a = UPPER[0]-j*UPPER[2]
            b = max(a-UPPER[2],BACK)
            if b>=a:
                continue
            h = CROSS+j*UPPER[3]
            for i in range(2):
                v = a-i*UPPER[2]/2
                V = max(v-UPPER[2]/2,b)
                if V>=v:
                    continue
                g.quad((v,CROSS-.043,t),(v,h+(i+1)*UPPER[3]/2,t),
                       (V,h+(i+1)*UPPER[3]/2,t),(V,CROSS-.043,t),'#979f9e')
    # Rim and rear closure terminate at the outside of the retained room.
    for z,Z in ((side[0],CENTRE-7.176),(CENTRE+7.176,side[1])):
        g.box(BACK-.141,(LIP+.813)/2,(z+Z)/2,.294,LIP+.948,Z-z,'#b4bab7')
        g.box(BACK-.141,LIP+.909,(z+Z)/2,.349,.093,Z-z,'#d5d7d1')
    # The white edges and sloping lawn flank the two outside access aisles.
    segments = []
    for (x,y,w,h),n in ((LOWER,4),(UPPER,7)):
        for j in range(n*2):
            segments.append((x-j*w/2,x-(j+1)*w/2,y+(j+1)*h/2))
        if n==4:
            segments.append((x0,UPPER[0],CROSS))
    for z,d in zip(side,(-1,1)):
        for x,X,y in segments:
            g.quad((x,-.069,z),(x,y,z),(X,y,z),(X,-.069,z),'#abb3b0')
        # A low, continuous pale cheek separating the flight and the grass.
        for x,X,y,Y in ((FRONT,x0,BASE,CROSS),(x0,UPPER[0],CROSS,CROSS),
                        (UPPER[0],BACK,CROSS,LIP)):
            g.quad((x,y-.157,z+d*.12),(X,Y-.157,z+d*.12),
                   (X,Y+.303,z+d*.12),(x,y+.303,z+d*.12),'#ccd0c7')
            g.beam((x,y+.331,z+d*.069),(X,Y+.331,z+d*.069),.213,.107,'#e3e3d9')
            g.quad((x,y+.024,z+d*.117),(X,Y+.024,z+d*.117),
                   (X,.155,z+d*6.18),(x,.155,z+d*6.18),'#6d8841')
        g.box((BACK+FRONT)/2,.122,z+d*6.183,FRONT-BACK,.378,.218,'#d1d2ca')
        g.raw([(BACK,-.059,z),(BACK,LIP+.045,z),
               (BACK,.155,z+d*6.18),(BACK,-.059,z+d*6.18)],[[0,1,2],[0,2,3]],'#747e63')
    # Add only the inner chord visible behind the existing front truss.
    # Leave the roof bearing locations, lighting columns and membrane alone.
    def chord(i):
        t = i/32
        return (-290.387-2.25*sin(pi*t),11.599+.66*sin(pi*t),292+130*t)
    for j in range(0,32,2):
        p,q = chord(j),chord(j+2)
        g.beam(p,q,.104,.108,'#637078')
        g.beam(p,(q[0]+1.195,q[1]-.151,q[2]),.07,.078,'#757f84')
        if j%4==0:
            g.beam(p,(p[0]+1.145,p[1]+.142,p[2]),.075,.075,'#929da1')
    s.protect(rect(BACK-.29,side[0]-6.21,-290.35,side[1]+6.21),'West stand access',.057)


def _roof_grid(s):
    # Read the 67 installed roof sections directly. The turning flanks and
    # the sloped pool end make a flat decal or a single straight line float.
    pieces = []
    for p in s.d['meshes'][0]['primitives']:
        if p['material'] not in (70,72):
            continue
        v = array(s.d,s.b,p['attributes']['POSITION'])
        q = ((v[:,0]>-184.)&(v[:,0]<-106.)&(v[:,1]>19.96)&(v[:,1]<26.3)&
             (v[:,2]>273.)&(v[:,2]<431.45))
        pieces.append(v[q])
    vertices = np.concatenate(pieces).astype(float)
    # Invert the short inclined portion of the installed north frame.
    y,z = vertices[:,1],vertices[:,2]
    t = (z-268.62)/162.8
    for _ in range(14):
        t = (z-268.62-.308*(y-5.95)*np.maximum(0,1-t/.14)**2)/162.8
    index = np.rint(t*66).astype(int)
    on_grid = abs(t*66-index)<.001
    rows = []
    for i in range(67):
        edge = 21.36-1.36*i/66+1.78*sin(pi*i/66)**.82
        points = np.unique(vertices[on_grid&(index==i)&(y>edge-.008)],axis=0)
        if len(points)!=43:
            raise ValueError(('Changed Hangzhou roof section',i,len(points)))
        rows.append(points)
    return np.array(rows)


def _seams(s):
    g = s.static
    g.begin('hz-south-sports-shell-joints')
    roof = _roof_grid(s)

    def band(row,width,colour):
        offset = np.array([0.,.037,0.])
        d = np.array([0.,0.,width/2])
        n = len(row)
        f = (np.arange(n-1)[:,None]+[0,n,n+1,0,n+1,1]).reshape(-1,3)
        g.raw(np.vstack((row+offset-d,row+offset+d)),f,colour)

    # Spacing is most legible on the bevel above the pool glazing. Preserve
    # the existing longitudinal ribbons, roof vents and southern ridges.
    for i in (1,2,3,5,8,13,21,33,49,62,65):
        row = roof[i]
        # Only at the very flat north end: a 1 cm chord tolerance retains
        # more than 2 cm of clearance below the seams after quantisation.
        if i<12:
            corners = [0]
            for k in range(2,len(row)):
                lo = corners[-1]
                t = (row[lo+1:k,0]-row[lo,0])/(row[k,0]-row[lo,0])
                diff = row[lo+1:k]-row[lo]-t[:,None]*(row[k]-row[lo])
                if np.max(abs(diff))>.01:
                    corners.append(k-1)
            row = row[corners+[len(row)-1]]
        band(row,.034,'#b0babf')
    # The SW aerial shows a darker broken transverse joint about two
    # fifths of the way from the north end. Follow the alternating widths.
    arc = np.unique(np.r_[np.linspace(0,1,33),np.arange(1,11)/11])
    q = np.interp(arc,np.linspace(0,1,12),[26.37 if i%2==0 else 25.61 for i in range(12)])
    k = q.astype(int)
    a = np.arange(len(q))
    line = roof[k,a]+(roof[k+1,a]-roof[k,a])*(q-k)[:,None]
    band(line,.106,'#97a3aa')


def _north_lip(g):
    g.begin('hz-south-pool-folded-frame')
    # Original section of the recessed return. Both rings are oblique,
    # and the lower shelf tilts by 9 cm over the 4.9 m setback.
    def p(x,h,step=0):
        return (x,h,268.62+.308*(h-5.95)+step)
    def line(a,b,shift,width,col):
        a,b = np.array(a)+shift,np.array(b)+shift
        a0,a1 = a-width/2,a+width/2
        b0,b1 = b-width/2,b+width/2
        g.quad(a0,b0,b1,a1,col)
    x,X = -181.59,-108.98
    joint = '#99a8ae'
    for k in range(1,34):
        t = k/34
        u = x+(X-x)*t
        inward = x+.87+(X-x-1.74)*t
        # Vertical seam on the rim and the matching strip across the sill.
        width = np.array([.032,0,0])
        line(p(u,5.95),p(u,7.04),[0,0,-.022],width,joint)
        line(p(u,7.04),p(inward,7.13,4.90),[0,.025,0],width,joint)
        line(p(u,20.31),p(u,21.36),[0,0,-.022],width,joint)
        line(p(u,20.31),p(inward,19.93,4.90),[0,-.026,0],width,'#97a3a7')
    for q in (.25,.5,.75):
        h = 7.04+.09*q
        line(p(x+.87*q,h,4.90*q),p(X-.87*q,h,4.90*q),
             [0,.028,0],np.array([0.,0.,.033]),'#8e9ba3')
    for side,u in ((1,x),(-1,X)):
        for q in np.arange(1,8)/8:
            y = 7.04+13.27*q
            Y = 7.13+12.8*q
            shift = [side*.023,0,0]
            line(p(u,y),p(u+side*.87,Y,4.9),shift,np.array([0.,.04,0.]),joint)
            line(p(u,y),p(u-side*1.773,y),[0,0,-.023],np.array([0.,.044,0.]),joint)
        for q in (.25,.5,.75):
            line(p(u+side*.87*q,7.04+.09*q,4.90*q),
                 p(u+side*.87*q,20.31-.38*q,4.90*q),
                 [side*.022,0,0],np.array([0.,0.,.037]),joint)

    # The sill and roof lip were already present. Preserve all 34 x 4
    # panes. Only the panel joints and a few narrow glazed shadow lines
    # are added. Do not invent a public doorway behind the foreground trees.
    for u in (x+.94,X-.94):
        g.beam(p(u,7.19,4.679),p(u,19.89,4.679),.178,.139,'#98a5ac')
    g.box(-145.285,6.022,268.554,76.287,.159,.257,'#d3d9da')
    g.begin('hz-south-pool-base')
    # Original dark glass runs from z=268.22 to 268.52. Light transoms
    # and mullions tie the base into the adjacent glazed entrance strip.
    for i,u in enumerate(np.linspace(-183.281,-107.289,39)):
        if i%4==0 or i==38:
            g.box(u,3.069,268.133,.178,5.676,.215,'#a6b5b9')
        else:
            g.box(u,3.069,268.174,.067,5.649,.112,'#84959e')
    for y,h in ((.474,.164),(1.129,.045),(3.609,.082),(5.831,.123)):
        g.box(-145.285,y,268.131,76.113,h,.152,'#97a7ae')
    # Continue the seams of the original apron up to the foot of the frame.
    for t in np.arange(260.54,267.92,.862):
        g.flat(-145.285,t,75.89,.026,.277,'#929c9e')
    g.flat(-145.285,267.808,75.944,.184,.279,'#80898a')


def _condenser(g):
    # Short rows of paired top grilles are visible at the NE return in
    # both the school panorama and evening photograph. Units share a mesh.
    g.box(0,.134,0,1.433,.158,1.756,'#909b9d')
    g.box(0,1.003,0,1.194,1.639,1.559,'#aebcbf')
    g.box(0,1.852,0,1.246,.108,1.582,'#ced6d4')
    for side in (-1,1):
        for i in range(2):
            g.box(side*.604,1.024,(2*i-1)*.372,.021,1.342,.683,'#48595e')
        for y in np.arange(.399,1.693,.149):
            g.box(side*.621,y,0,.036,.039,1.422,'#8b9a9e')
        g.box(0,1.027,side*.788,.953,1.376,.039,'#758285')
        for dx in (-.398,0.,.398):
            g.box(dx,.981,side*.814,.041,1.278,.036,'#aeb9bc')
        g.disk(0,side*.377,.332,1.922,'#354a52',16)
        g.arc(0,side*.377,.32,1.938,.023,'#7a8688',n=16)
        for t in np.arange(4)*pi/4:
            u,v = .298*cos(t),.298*sin(t)
            g.stroke(-u,side*.377-v,u,side*.377+v,1.946,.022,'#819194')


def _east_equipment(s):
    key = 'HZ northeast pool equipment'
    s.kit(key,_condenser)
    g = s.static
    g.begin('hz-south-pool-plant')
    # Keep the existing east-side opening at z=284.137 clear. The pavement
    # and approach alongside the service boxes are not widened into the road.
    for z,n in ((273.47,4),(288.13,2)):
        x = -104.633
        d = (n-1)*1.971
        g.box(x,.236,z+d/2,1.609,.149,d+1.912,'#b1b3a9')
        for j in range(n):
            s.place(key,x,.254,z+1.971*j)
        g.pipe((x-.795,.611,z-.494),(x-.795,.611,z+d+.493),.078,'#8a9498',7)
        g.pipe((x-.795,.611,z+d+.493),(-106.696,.611,z+d+.493),.078,'#8a9498',7)


def build(s):
    if s.key!='hangzhou':
        return []
    _stand(s)
    _seams(s)
    _north_lip(s.static)
    _east_equipment(s)
    return _views()


def _views():
    def near(id,code,title,eye,target,text,fov,aspect=1.3,src=VR):
        return dict(id=id,code='refine-obs-south-'+code,title=title,
                    eye=eye,target=target,description=text,fov=fov,
                    aspect=aspect,url=src,
                    sourceTitle=('北航招生网 · 杭州校园南区体育组团' if src==VR else
                                 '北航杭州国际校园 · 体育场馆启用图记'))
    return [
        near('HZ-STAND','west','从田径场看西看台',
             [-216.18,10.457,354.4],[-298.18,4.22,357.],
             '西看台上方是白色膜篷。蓝白座席分上下两层，上层在中央双窗小室两侧展开，靠近端部的几排逐渐收短。',
             48,1.62,SPORT),
        near('HZ-STAND','aisle','蓝白座席间的横向通道',
             [-297.88,3.594,320.7],[-298.03,2.41,340.96],
             '横向通道贯穿看台，两侧的短阶分别通向前后排座席。分区按全景复原，座椅数量和排距为估计。',
             63,1.24),
        near('S4','pool','游泳馆 · 北侧斜框和窗台',
             [-97.12,28.06,224.61],[-145.86,11.71,271.46],
             '朝北的大窗退进斜框，浅色下沿向外伸出。窗台、框边和檐底的板缝顺着转角连接。',
             45,1.42),
        near('S4','east','游泳馆 · 东北转角',
             [-95.63,5.176,285.4],[-104.77,1.82,276.47],
             '立面折带从转角一直延伸到训练馆。窗下的室外设备按两张校方照片近似布置，机型和数量未核实。',
             54,1.21,SPORT),
    ]


def catalog(byid,add,ref,pose):
    stand = byid['HZ-STAND']
    stand.update(facade='白色膜篷下，前后两片蓝白座席由横向通道分开。前排沿跑道分为七段，后排在中央小室两侧逐渐收窄。',
                 limits='学校介绍约可容纳 1700 人。座椅分组、侧坡、栏杆和构件按图估算，未取得排座图。',
                 latestChange='补西看台台基、前后排之间的横向通道、踏步和蓝白座椅，保留双窗小室与九处膜篷支点。',
                 geometryUpdated=True)
    stand['aliases'] = list(dict.fromkeys([*stand.get('aliases',[]),'体育场看台','西看台','田径场观众席']))
    pool = byid['S4']
    pool.update(latestChange='按北侧照片补退窗周围的板缝、檐底、首层玻璃分格和东侧室外设备。',
                geometryUpdated=True,
                limits='斜框和大窗可由全景辨认。玻璃退距、分格和室外设备尺寸为估计，首层门洞位置未确认。')
