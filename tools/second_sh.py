"""Shahe research courts. Coordinates follow the campus map, in metres.

Keep the two projects separate. Only 01–04 has a published depth and area
for the finished court. The 05–07 apertures are a construction-stage view.
Sources, uncertainty and the registration procedure are in second-sh.json.
"""
from math import ceil, hypot, pi, sin, cos
import numpy as np
import shapely as sh
from shapely.geometry import box, Polygon, Point
from refine_sh import _Face, _glazing

R14 = 'https://zwb.buaa.edu.cn/info/1398/4253.htm'
R14B = 'https://etc.buaa.edu.cn/info/1049/1841.htm'
R57 = 'https://news.buaa.edu.cn/info/1002/68625.htm'
WHITE = '#d4d5ce'
FASCIA = '#c3c6c0'
REVEAL = '#767f82'
HAND = '#6e7777'
GLAZING = 'cover:#a2c5c3'
SHADES = ('#415866','#384f59','#405966','#4a616b')
DECK = .148
BOTTOM = DECK-15.
# The 1270 m² published area constrains the external envelope. The
# open sky area is smaller as it excludes the coping and two crosswalks.
FRAME = (-386.64,136.76,-369.44,210.62)
W,N,E,S = -385.63,137.25,-370.45,210.13
CENTRE = (W+E)/2
BRIDGES = ((153.11,159.34),(188.12,194.37))
LEVELS = (BOTTOM, BOTTOM+5., BOTTOM+10., DECK)
PIT57 = (-400.458,-28.957,-387.942,-1.643)


def _old_deck(mat,v,lo,hi,c):
    if mat==6:
        # Both overlapping historical paving boxes. Leave the tower walls,
        # entrances, paved steps, connectors and all rooftop objects in place.
        return ((lo[:,0]>-414.71)&(hi[:,0]<-359.42)&(lo[:,2]>120.5)&
                (hi[:,2]<222.15)&(hi[:,1]<.16))
    if mat in (5,24,26):
        return ((lo[:,0]>-385.1)&(hi[:,0]<-365.)&(lo[:,2]>131.35)&
                (hi[:,2]<194.86)&(hi[:,1]<.72))
    old=((lo[:,0]>-410.4)&(hi[:,0]<-388.39)&(lo[:,2]>142.71)&
         (hi[:,2]<201.64)&(hi[:,1]<2.58))
    if mat==53:
        old |= ((lo[:,0]>-401.2)&(hi[:,0]<-387.18)&(lo[:,2]>-29.7)&
                (hi[:,2]<-.9)&(lo[:,1]>.094)&(hi[:,1]<.125))
    return old


def _surface_color(s,mat):
    a=s.d['materials'][mat]['pbrMetallicRoughness']['baseColorFactor'][:3]
    return '#'+''.join('%02x'%round(255*(u*12.92 if u<=.0031308 else 1.055*u**(1/2.4)-.055)) for u in a)


def _cut(s):
    """Trim both the top skin and the -5.06 m underside of the campus base.

    An earlier excavation can have removed a shared triangle and already
    replayed the remainder into s.static.parts. Handle such pieces as well
    as the retained original primitive. Do not discard any exterior land.
    """
    g=s.static
    g.begin('sh-research-ground')
    outline=sh.union_all([box(*FRAME),box(*PIT57)]).buffer(.008,join_style='mitre')
    sh.prepare(outline)
    colors={m:_surface_color(s,m) for m in (0,1)}
    def select(mat,t,lo,hi,c):
        mask=(hi[:,1]-lo[:,1]<.0005)
        if mat==0:
            mask &= (abs(hi[:,1]+.06)<.002)|(abs(hi[:,1]+5.06)<.002)
        else:
            mask &= ((abs(hi[:,1]-.092)<.002)|(abs(hi[:,1]-.01)<.002))
            mask &= (hi[:,0]>-400.5)&(lo[:,0]<-387.9)&(hi[:,2]>-29.)&(lo[:,2]<-1.6)
        mask &= (lo[:,0]<-369.4)&(hi[:,0]>-400.5)&(lo[:,2]<210.7)&(hi[:,2]>-29.)
        drop=np.zeros(len(t),dtype=bool)
        for i in np.flatnonzero(mask):
            q=Polygon(t[i][:,[0,2]])
            if not outline.intersects(q) or q.intersection(outline).area<1.e-7:
                continue
            drop[i]=True
            g.poly(q.difference(outline),float(hi[i,1]),colors[mat])
        return drop

    # Freeze the list before adding replacements, so a second cut never
    # reprocesses the fragments it just generated.
    key=colors[0]
    for i,t in enumerate(tuple(g.parts.get(key,()))):
        lo=t.min(axis=1)
        hi=t.max(axis=1)
        drop=select(0,t,lo,hi,None)
        if drop.any():
            g.parts[key][i]=t[~drop]
            g.stats[g.section]-=int(drop.sum())
    s.edit({0,1},select,'sh-research-base-cut')
    s.edit({5,6,12,16,17,24,26,53},_old_deck,'sh-research-old-deck')
    s.protect(outline,'sh-research-wells',.475)


def _rail(g,a,b,y,h=1.078,span=1.811):
    # Untextured glass in a dark shoe and a separate light top rail.
    x,z=a
    X,Z=b
    dist=hypot(X-x,Z-z)
    if dist<.12:
        return
    g.quad((x,y+.094,z),(X,y+.094,Z),(X,y+h-.026,Z),(x,y+h-.026,z),GLAZING)
    g.beam((x,y+.064,z),(X,y+.064,Z),.105,.128,'#687273')
    g.beam((x,y+h,z),(X,y+h,Z),.069,.063,HAND)
    n=max(1,round(dist/span))
    for i in range(n):
        t=(i+.033)/n
        g.box(x+(X-x)*t,y+h/2+.031,z+(Z-z)*t,.046,h-.078,.046,'#909b98')


def _sloped_rail(g,a,b):
    x,y,z=a
    X,Y,Z=b
    g.quad((x,y+.057,z),(X,Y+.057,Z),(X,Y+1.031,Z),(x,y+1.031,z),GLAZING)
    g.beam((x,y+1.04,z),(X,Y+1.04,Z),.066,.061,HAND)
    for t in (0.,.34,.67,1.):
        g.box(x+(X-x)*t,y+(Y-y)*t+.496,z,.047,1.035,.047,'#8e9691')


def _flight(g,x,X,y,Y,z,width):
    n=15
    dx=(X-x)/n
    dy=(Y-y)/n
    g.beam((x,y-.119,z),(X,Y-.119,z),width,.228,'#b7bbb6')
    for j in range(n):
        g.box(x+dx*(j+.5),y+(j+1)*dy-.093,z,abs(dx),.186,width-.016,'#d4d4cc')
    for side in (-1,1):
        q=z+side*(width*.5-.032)
        g.beam((x,y-.012,q),(X,Y-.012,q),.077,.349,'#c2c6c0')
        _sloped_rail(g,(x,y+.099,q),(X,Y+.099,q))


def _stairs(g,edge,sign):
    # North and south flights face one another across the open middle.
    # Each returns to the west landing. No connections into occupied rooms.
    a,b=-383.77,-379.381
    depth=1.795
    width=1.748
    for u in (a-.204,b+.202):
        g.box(u,(BOTTOM+DECK)/2-.108,edge+sign*1.923,.368,14.784,.341,'#a5aca9')
    for j in range(3):
        y,Y=LEVELS[j:j+2]
        half=(y+Y)*.5
        _flight(g,a,b,y,half,edge+sign*2.928,width)
        _flight(g,b,a,half,Y,edge+sign*.998,width)
        g.box(b+depth/2,half-.147,edge+sign*1.963,depth,.294,3.827,'#c8cbc7')
        _rail(g,(b+depth-.055,edge+sign*.071),(b+depth-.055,edge+sign*3.826),half,1.115)
        for u in (.099,3.795):
            _rail(g,(b+.018,edge+sign*u),(b+depth-.145,edge+sign*u),half,1.115)
        # On the uppermost floor only half the landing is required.
        reach=2.016 if j==2 else 3.881
        g.box((W+a+.023)/2,Y-.157,edge+sign*reach/2,a-W-.023,.314,reach-.034,'#c2c6be')
        _rail(g,(W+.086,edge+sign*(reach-.048)),(a-.051,edge+sign*(reach-.048)),Y,1.125)


def _lantern(g,x,z,marked):
    # Opaque, panelled vertical enclosures photographed on the two outer
    # sides of the crosswalks. The north one carries a round A marker.
    high=5.221
    width,depth=3.64,3.766
    g.box(x,(BOTTOM+high)/2,z,width,high-BOTTOM,depth,'#c5c8c3')
    g.box(x,high+.064,z,width+.184,.138,depth+.179,'#deded8')
    for normal,a,b,span in [('west',x-width/2,z,depth),('east',x+width/2,z,depth),
                            ('north',x,z-depth/2,width),('south',x,z+depth/2,width)]:
        f=_Face(g,a,b,normal)
        for k in range(1,16):
            f.pane(0,BOTTOM+k*1.252,.017,span-.018,.022,'#a7aba9')
        for u in (-span/6,span/6):
            f.pane(u,(BOTTOM+high)/2,.018,.018,high-BOTTOM-.09,'#a4a8a6')
    sign=1 if marked else -1
    f=_Face(g,x,z+sign*depth/2,'south' if marked else 'north')
    f.block(0,2.694,.735,3.024,.178,1.464,WHITE)
    f.block(0,2.564,.695,2.943,.081,1.372,REVEAL)
    if marked:
        g.pipe(f.p(0,3.946,.023),f.p(0,3.946,.079),.427,'#453e74',20)
        g.label('A',f.p(0,3.946,.087),.384,'#f4f1dc','south')

def _walls(g):
    # Three equal façade bands subdivide the published 15 m. No basement
    # storey heights were published, so these are modelling intervals.
    for side,x,z,w,n in [('east',W,(N+S)/2,S-N,24),('west',E,(N+S)/2,S-N,24),
                         ('south',CENTRE,N,E-W,5),('north',CENTRE,S,E-W,5)]:
        f=_Face(g,x,z,side)
        pitch=w/n
        f.block(0,(DECK+BOTTOM)/2-.096,-.221,w,14.841,.449,'#b5b8b4')
        for j in range(3):
            base=LEVELS[j]
            f.pane(0,base+2.473,.018,w,4.976,('#adb0ae','#b9bbb6','#c5c7c1')[j])
            for k in (1,2,3,4):
                f.pane(0,base+k,.034,w-.035,.019,'#858f8e')
            f.block(0,base+4.854,.051,w-.312,.128,.136,'#b9bcb7')
            for k in range(n):
                u=pitch*(k+.5)-w/2
                gw=1.144 if side in ('east','west') else 1.345
                f.pane(u,base+2.487,.054,gw+.15,4.129,'#454e52')
                f.pane(u,base+2.491,.075,gw,3.951,SHADES[(k+j*2)%4])
                f.pane(u,base+2.491,.098,.056,4.041,'#718082')
                f.pane(u,base+3.739,.096,gw,.064,'#738285')
                f.block(u,base+.49,.136,gw+.217,.103,.248,'#caccbf')
                # Light stone returns catch the light on the east edge.
                if side=='west':
                    f.block(u-.878,base+2.412,.135,.235,4.73,.268,'#c6c6bf')
        for k in range(1,n):
            f.pane(k*pitch-w/2,(DECK+BOTTOM)/2,.038,.021,14.836,'#969e9b')


def _bridges(g):
    for i,(z,Z) in enumerate(BRIDGES):
        sign=1 if i==0 else -1
        edge=Z if i==0 else z
        opposite=z if i==0 else Z
        tx=-377.37 if not i else -377.545
        tz=opposite-sign*1.579
        for y in LEVELS[1:]:
            thickness=.356 if y<DECK else .182
            g.box(CENTRE,y-.356+thickness*.5,(z+Z)/2,E-W,thickness,Z-z,'#b6b9b5')
            for a,direction in ((z,'north'),(Z,'south')):
                f=_Face(g,CENTRE,a,direction)
                f.block(0,y-.338,.066,E-W-.077,.639,.209,'#cacbc4')
                for u in range(-6,7,2):
                    f.pane(u,y-.34,.183,.021,.578,'#9d9e99')
            _rail(g,(W+.116,opposite),(tx-1.854,opposite),y)
            _rail(g,(tx+1.854,opposite),(E-.108,opposite),y)
            _rail(g,(-377.452,edge),(E-.094,edge),y)
            for u in (-381.91,-373.32):
                g.box(u,y-.387,(z+Z)/2,.189,.083,1.126,'#e4e3d0')
            if y<DECK:
                for x in (W+.47,E-.47):
                    g.box(x,y-2.664,(z+Z)/2,.54,4.697,.661,'#a6a9a5')
        _stairs(g,edge,sign)
        _lantern(g,tx,tz,not i)


def _bottom(g):
    g.box(CENTRE,BOTTOM-.127,(N+S)/2,E-W+.114,.254,S-N+.144,'#c8c4b7')
    # The level continuation beside the garden, not an indoor tunnel map.
    x=-372.941
    g.flat(x,(N+S)/2,2.021,S-N-.094,BOTTOM+.021,'#95645a')
    for v in (-1,1):
        g.flat(x+1.065*v,(N+S)/2,.091,S-N-.12,BOTTOM+.033,'#e0dac9')
    for a,b in ((139.71,148.26),(164.99,182.477),(199.44,207.86)):
        z=(a+b)*.5
        g.flat(-380.018,z,7.49,b-a,BOTTOM+.019,'#b98a71')
        g.border(-380.018,z,7.585,b-a+.092,BOTTOM+.033,.109,'#e1d7c3')
        for u,width in [(-375.109,1.797),(-384.418,1.113),(-371.273,.693)]:
            g.box(u,BOTTOM+.079,z,width,.167,b-a+.012,'#a9ac9e')
            g.box(u,BOTTOM+.182,z,width-.126,.077,b-a-.114,'#697b41')
        for v in (a+.924,b-.89):
            g.post(-374.473,v,BOTTOM+.124,BOTTOM+.758,.05,'#4a5454')
            g.orb(-374.473,BOTTOM+.769,v,.148,.073,.148,'#687277',8,4)
            g.orb(-374.473,BOTTOM+.738,v,.115,.049,.115,'#e0dfc9',7,4)
        for u in (-375.53,-384.18):
            for v in (a+.743,b-.769):
                g.orb(u,BOTTOM+.374,v,.543,.415,.545,'#516b36',7,4)
    # Pale flush connections either side of the photographed paved strip.
    for z in (152.404,162.901,184.814,196.952):
        g.flat(x,z,2.003,.071,BOTTOM+.032,'#a57969')


def _tower_details(g):
    # Numbered 02 in the 2024 engineering centre photograph identifies the
    # adjoining 01 base. Retain original inscription and pale tower outlines.
    for x,z,side,span,n in [(-362.35,115.8,'south',46.7,15),(-412.,128.9,'east',60.8,20)]:
        f=_Face(g,x,z,side)
        # Existing geometry has a dark plane of eight lights but no leaves.
        _glazing(f,9.811,.367,3.842,.463,8,4)
        f.block(0,4.132,2.605,11.238,.109,.19,'#c5c8be')
        for k in (-1,1):
            f.block(5.078*k,2.057,.374,.169,3.596,.446,'#858b89')
        for k in range(5):
            f.block(-4.151+2.073*k,3.791,1.417,.209,.06,.145,'#e4e2cc')
        # Fine top lights in the existing vertical strips, rhythm from the
        # photograph. Do not overwrite the other, partly hidden elevations.
        pitch=(span-2.22)/n
        for j in range(n):
            u=(j-(n-1)/2)*pitch
            for row in range(8):
                f.pane(u,13.523+row*4.20,.109,pitch*.473,.048,'#778282')
            for row in range(4):
                f.pane(u+.202,11.815+row*8.4,.119,.057,.793,'#a1abaa')
    # The dark directory plaque beside 01 is visible but illegible.
    f=_Face(g,-362.35,115.8,'south')
    f.block(5.547,2.206,.241,.671,.908,.139,'#354044')
def _panels34(mat,t,lo,hi,c):
    # On the signed lawn photograph, 04 is left of the link, with 03 on
    # its right. The sign points ahead to 03/04 and right to 02. This fixes
    # the numbered wall as the north gable. Select only individual inserts.
    band = (lo[:,1]>9.83)&(hi[:,1]<43.89)
    n4 = ((lo[:,0]>-362.23)&(hi[:,0]<-354.81)&(lo[:,2]>194.79)&(hi[:,2]<195.38))
    e4 = ((lo[:,0]>-327.08)&(hi[:,0]<-326.70)&(lo[:,2]>232.)&(hi[:,2]<238.1))
    n3 = ((lo[:,0]>-402.61)&(hi[:,0]<-396.85)&(lo[:,2]>226.3)&(hi[:,2]<226.68))
    s4 = ((lo[:,0]>-337.7)&(hi[:,0]<-333.57)&(lo[:,2]>247.98)&(hi[:,2]<248.71))
    letters=((lo[:,0]>-332.2)&(hi[:,0]<-328.)&(lo[:,2]>248.18)&
             (hi[:,2]<248.21)&(lo[:,1]>9.1)&(hi[:,1]<11.3))
    return (band&(n4|e4|n3|s4))|letters


def _recess(f,u,width,glass=True):
    f.pane(u,26.85,.079,width,33.631,'#334247')
    for side in (-1,1):
        f.block(u+side*(width*.5+.067),26.86,.166,.153,33.601,.406,'#b8bfbc')
    for k in range(8):
        y=10.173+4.2*k
        if glass:
            f.pane(u,y+1.817,.111,width-.092,2.737,'#465f6b')
            for j in (-1,0,1):
                f.pane(u+j*width*.24,y+1.871,.128,.078,2.814,'#6b7476')
            f.pane(u,y+1.224,.156,width-.098,.071,'#7d8c8c')
            f.block(u,y+.818,.38,width-.065,.044,.059,HAND)
            f.pane(u,y+.602,.357,width-.068,.41,GLAZING)
        f.block(u,y+.043,.304,width+.067,.337,.587,'#aeb4b1')
        f.pane(u,y+.231,.605,width+.061,.072,'#818b8b')


def _paired_returns(s):
    s.edit({12,16,17,34,53},_panels34,'sh-04-signed-gable')
    g=s.static
    g.begin('sh-03-04-courtyard-windows')
    # North face of 04, nine narrow strips, a dark slot then the sign pier.
    f=_Face(g,-344.6,195.3,'north')
    _recess(f,11.994,2.391,False)
    f.block(15.416,21.893,.053,4.212,43.374,.28,'#c7cbc7')
    f.block(15.418,2.481,.188,4.16,4.401,.178,'#c7c8be')
    for j in range(1,42):
        f.pane(15.41,j*1.034,.215,4.189,.019,'#9fa5a4')
    for j in range(3):
        f.pane(14.083+j*1.26,26.931,.224,.022,33.163,'#a6aba8')
    f.pane(11.997,5.094,.194,2.392,9.796,'#394d56')
    for h in (4.647,5.091,9.433):
        f.pane(11.995,h,.221,2.434,.123,'#909a99')
    g.label('四号楼',f.p(14.981,10.181,.263),2.883,'#243e5c','north')
    # Continue the south strip where the previous signed slot was placed.
    f=_Face(g,-344.6,248.,'south')
    u=3*(35.2-2.22)/11
    f.pane(u,26.81,.044,1.639,33.63,'#34454f')
    for j in range(8):
        f.pane(u,12.14+4.2*j,.072,1.469,3.78,'#415c6b')
    f.pane(u-.025,26.83,.105,.055,33.5,'#657475')
    for y in (18.45,26.85,35.25):
        f.pane(u,y,.124,1.709,.33,'#d4d5ce')
    f.block(u-.895,26.75,.085,.16,33.77,.24,'#c7cbc7')
    # Wider, floor-banded recesses after the first three strips are visible
    # on 04's long east wall and 03's north wall in the completion gallery.
    _recess(_Face(g,-327.,221.65,'east'),-13.362,5.754)
    _recess(_Face(g,-414.1,226.60,'north'),-14.328,5.638)


def _hedge(g,x,z,w,d):
    g.box(x,DECK+.174,z,w,.417,d,'#567039')
    g.box(x,DECK+.388,z,w-.097,.102,d-.088,'#748542')


def _seat(g,x,z,length):
    g.box(x,DECK+.207,z,.741,.431,length,'#c6c8c1')
    g.box(x,DECK+.423,z,.762,.071,length-.712,'#8c6251')
    for i in range(3):
        g.box(x-.249+i*.246,DECK+.467,z,.224,.039,length-.729,'#916754')
    g.box(x-.384,DECK+.255,z,.044,.343,length-.69,'#754e3e')
    n=round((length-.94)/.14)
    for u in np.linspace(z-length/2+.46,z+length/2-.46,n):
        g.box(x-.411,DECK+.252,u,.019,.345,.015,'#533c32')


def _lamp(g,x,z):
    g.post(x,z,.103,3.772,.061,'#828c85')
    g.post(x,z,.097,.599,.113,'#69716e')
    g.post(x,z,3.696,3.949,.166,'#bcc1b7',10)
    g.post(x,z,3.943,4.018,.415,'#919b94',12)
    g.post(x,z,3.908,3.951,.319,'#e0dfcd',12)


def _garden(s):
    g=s.static
    # Rebuild the grade plane as one surface with three cut-outs. The two
    # bridge tops are therefore continuous with the walkways on either side.
    open_parts = [(N,BRIDGES[0][0]),(BRIDGES[0][1],BRIDGES[1][0]),(BRIDGES[1][1],S)]
    hole=sh.union_all([box(W,a,E,b) for a,b in open_parts])
    turf=box(-364.213,124.51,-327.064,191.419)
    porch=sh.union_all([box(-414.916,119.24,-362.24,226.48),
                        box(-411.76,115.94,-339.06,124.793),
                        box(-365.76,121.761,-327.038,195.298)])
    lawn=box(-410.18,137.744,-395.578,185.482)
    apron=porch.difference(hole).difference(turf).difference(lawn)
    g.poly(apron,DECK,'#c7c4b8',.237)
    for t in (turf,lawn):
        g.poly(t,DECK-.026,'#859658')
    for a,b in open_parts:
        for u in (W-.105,E+.105):
            g.box(u,DECK+.082,(a+b)/2,.212,.173,b-a,'#c4c6bf')
            _rail(g,(u,a+.025),(u,b-.025),DECK+.171,1.041)
        _hedge(g,W-.908,(a+b)/2,1.187,b-a-.127)
    for zz in (N-.104,S+.104):
        g.box(CENTRE,DECK+.082,zz,E-W+.201,.173,.2,'#c4c6bf')
        _rail(g,(W-.087,zz),(E+.087,zz),DECK+.171,1.04)
        _hedge(g,CENTRE,zz+(-.838 if zz<N else .838),E-W+.888,1.107)
    for z in (145.3,168.79,184.678):
        _seat(g,-364.838,z,5.76)
    for z,Z in ((127.872,141.502),(148.804,165.166),(172.428,180.891),(188.11,190.989)):
        _hedge(g,-363.416,(z+Z)/2,1.261,Z-z)
        g.box(-361.963,DECK+.129,(z+Z)/2,1.506,.284,Z-z-.181,'#a5ae4d')
    _hedge(g,-394.673,161.51,1.112,45.461)
    _hedge(g,-402.896,137.21,15.282,.923)
    for x,z in [(-389.73,142.482),(-389.73,169.108),(-389.73,207.691),
                (-366.10,129.132),(-366.10,161.416),(-366.10,185.247)]:
        _lamp(g,x,z)
    for z in (125.448,134.172,142.28,159.986,181.036,195.25,215.728):
        g.flat(-391.311,z,6.731,.042,DECK+.012,'#aaa89c')
    # Retain the original tree line along the east edge of the lawn.
    s.rooms.append([W,N,E,S,BOTTOM])

def _old_lift(mat,t,lo,hi,c):
    # The earlier blue panels were on the south side of the east gable.
    return ((lo[:,0]>-340.97)&(hi[:,0]<-340.14)&(lo[:,2]>25.55)&
            (hi[:,2]<31.94)&(lo[:,1]>.20)&(hi[:,1]<43.22))


def _construction(s):
    # Freeze the last corroborated photographic stage, not a claim about
    # the current cladding or a prediction of the date of occupation.
    g=s.static
    s.edit({12,53},_old_lift,'sh-05-lift-position')
    g.begin('sh-05-north-hoist')
    f=_Face(g,-341.,9.203,'east')
    for k in range(8):
        floor=5.0 if not k else 10.+(k-1)*4.25
        for i,u in enumerate((-2.246,.052,2.231)):
            f.block(u,floor+1.167,.34,1.082 if i!=1 else 1.174,2.077,.531,'#2a709e')
            f.block(u,floor+2.187,.612,1.123,.08,.068,'#66899a')
            f.block(u,floor+.134,.633,1.11,.097,.071,'#345564')
        f.block(1.072,floor+1.17,.349,.901,2.048,.488,'#385e7a')
        for j in (-1,1):
            f.block(-1.196+.451*j,floor+1.163,.233,.085,2.158,.261,'#455962')
        f.block(.038,floor+.074,.551,5.971,.131,.972,'#889095')
    for u in (-1.802,-.571):
        f.block(u,21.46,.866,.133,42.36,.244,'#46545a')
    for j in range(24):
        y=.365+j*1.722
        f.block(-1.188,y,.905,1.345,.089,.141,'#55616a')
        a,b=(-1.76,-.626) if j%2 else (-.626,-1.76)
        depth=.969+.055*(j%2)
        f.beam((a,y,depth),(b,y+1.73,depth),.067,.076,'#626c6f')
    # Short lengths of the temporary edge rails are visible between columns.
    for j in range(8):
        h=5.0 if not j else 10.+(j-1)*4.25
        for col in (1,2,3):
            u=-(33.5-.84)*col/4
            for k in range(6):
                f.block(u+(k-2.5)*1.318,h+.672,.041,.044,1.149,.047,'#b6b6b0')
            f.block(u,h+1.227,.042,7.546,.053,.079,'#bcbab3')
            f.block(u,h+.222,.066,7.543,.102,.089,'#9c5446')
    # Dark inset within the partial east cladding on 07. Leave the upper
    # skeleton, open floors and external scaffolding in place.
    g.begin('sh-07-east-return')
    f=_Face(g,-375.5,-77.103,'east')
    for u,w in ((-1.437,.891),(1.312,.687)):
        f.block(u,11.51,.335,w,13.584,.266,'#717b7e')
        for j in range(1,10):
            f.pane(u,4.719+j*1.337,.488,w-.024,.019,'#4e5b5d')
    f.block(-.023,14.109,.292,1.982,8.409,.143,'#35454a')
    f.block(.137,14.112,.409,.105,8.449,.109,'#667476')
    for h in (9.955,14.288,18.394):
        f.block(-.067,h,.386,3.401,.092,.204,'#828985')

    # Only the two exposed tiers visible at topping-out are modelled.
    # The dark stop below the columns is not the B3 slab or a route.
    g.begin('sh-05-07-daylight-opening')
    west,north,east,south=PIT57
    x,z=(east+west)/2,(north+south)/2
    base=-8.358
    g.box(x,base-.086,z,east-west+.092,.172,south-north+.095,'#333d3d')
    for xx,side in ((east,1),(west,-1)):
        g.box(xx+.157*side,(base+.113)/2,z,.328,.113-base,south-north+.089,'#777d7d')
        g.box(xx-.021*side,-4.206,z,.396,.337,south-north+.064,'#a2a19a')
    for zz,side in ((north,-1),(south,1)):
        g.box(x,(base+.098)/2,zz+.146*side,east-west,.098-base,.314,'#838a88')
        for k in range(4):
            g.box(west+1.7+2.92*k,-4.142,zz-side*.145,.322,8.478,.334,'#acaaa0')
    width=19.657
    f=_Face(g,west,south-width/2,'east')
    f.block(0,-4.186,.221,width,.311,.511,'#aba9a2')
    f.block(0,-.423,.216,width,.789,.498,'#b6b5ac')
    f.pane(0,-6.282,.031,width-.107,3.821,'#2a3334')
    for k in range(7):
        u=(k-3)*width/7
        f.pane(u,-2.409,.032,2.753,3.228,'#394444')
        for q in (-1,1):
            f.block(u+q*1.106,-2.387,.224,.44,3.318,.396,'#bdbdb3')
    for rel in (0.,.418,.851,1.):
        f.block(width*(rel-.5),-6.337,.275,.538,4.385,.499,'#95958c')
    # Stair beside the right-hand return in the east-facing photograph.
    g.box(west+1.748,-.643,north+5.602,3.496,1.543,3.933,'#b7b4a9')
    for k in range(10):
        g.box(west+3.632+.309*k,-.066-.171*k,north+5.556,.31,.303,2.192,'#bbb7ac')
    g.box(west+5.096,-.839,north+4.259,3.408,2.108,.249,'#a19f94')
    s.protect(box(*PIT57),'sh-05-07-opening',.296)


def build(s):
    if s.key!='shahe':
        return []
    _cut(s)
    g=s.static
    g.begin('sh-research-03-levels')
    _walls(g)
    _bottom(g)
    g.begin('sh-research-stairs')
    _bridges(g)
    g.begin('sh-research-upper')
    _garden(s)
    g.begin('sh-research-facades')
    _tower_details(g)
    _paired_returns(s)
    _construction(s)
    return [
        dict(id='JK219',title='科研楼下沉庭院',code='refine-sh-research-court',
             eye=[-406.29,14.73,221.14],target=[-378.226,1.31,169.667],fov=48,
             description='一至四号楼围合的庭院向下约 15 米，地面两道横桥将采光口分为三段。井口与桥的位置按竣工照片和两期航片估算。',url=R14),
        dict(id='JK219',title='庭院底层与折返梯',code='refine-sh-research-stair',
             eye=[-373.31,-13.17,178.51],target=[-378.67,-8.30,158.26],fov=48,
             description='从院底的红褐色步道可见折返梯、玻璃栏杆和分层连桥。地下三层按等高分配，内部环廊走向未标注。',url=R14),
        dict(id='JK218',title='一号楼与二号楼入口',code='refine-sh-research-front',
             eye=[-343.12,2.044,188.74],target=[-376.54,19.66,134.33],fov=62.5,
             description='从中庭东侧望向一号楼和二号楼，两层玻璃基座上方排列着成对的竖向窗带。门扇分格及绿植间距按实景近似。',url=R14B),
        dict(id='JK221',title='四号楼北面楼牌与连桥',code='refine-sh-research-slot',
             eye=[-372.26,1.72,129.5],target=[-353.13,17.52,195.3],fov=50.6,
             description='从中庭朝南看，四号楼在左，三号楼在右。楼牌设在四号楼北面靠连桥的实墙上。',url='https://m.thepaper.cn/newsDetail_forward_31850333'),
        dict(id='JK220',title='三号楼与中庭绿地',code='refine-sh-03-north',
             eye=[-368.67,2.184,172.938],target=[-402.582,17.58,226.43],fov=54,
             description='从中庭看三号楼，北面成排竖窗之间有一组较宽的暗槽。窗组宽度和栏板厚度按竣工照片估算。',url=R14),
        dict(id='L205',title='五至七号楼封顶阶段',code='refine-sh-57-topping',
             eye=[-284.42,70.26,-14.312],target=[-394.73,18.61,-9.54],fov=70.2,
             description='按 2026 年 4 月封顶照片展示。近处五号楼北侧开间有蓝色施工设施，七号楼已局部安装外墙，远处为六号楼。后续物业采购不能确认竣工。',url=R57),
        dict(id='L206',title='施工中的中心采光院',code='refine-sh-57-lightwell',
             eye=[-370.3,15.468,-15.765],target=[-396.23,-2.72,-14.226],fov=51,
             description='封顶照片中可见上沿的一排竖向开口和下方立柱。此处只表现拍到的施工部分，地下总深度及室内通道未核定。',url=R57),
    ]
