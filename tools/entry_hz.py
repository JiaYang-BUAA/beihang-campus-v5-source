"""Entrance-scale details registered to the existing Hangzhou centre.

The original glazing, Chinese lettering, handrails, thresholds and roof stay
in place. Model coordinates are absolute metres, with +z towards the south.
Photos: HZ.C3, HZ.C4, HZ.C4b, HZ.C5b, HZ.C7 and HZ.C9 in the campus sources.
"""
from math import ceil, cos, sin, pi
import td_signs

VR = 'https://www.720yun.com/vr/b9ejzgwnvv6?s=15110397'
HENN = 'https://www.henn.com/en/project/hangzhou-international-innovation-institute'
SILVER = '#bbc5c7'
REVEAL = '#42545c'
SILL = '#859193'
LIGHT = '#e2e5e0'
STONE = '#c7c8c4'
BLUE = '#21528a'
GLASS = 'cover:#99b9c1'


def _tile(g, x, z, width, depth, y, color):
    # Thin joints are single faces, spaced from the walking surface.
    a, b, c, d = x-width/2, z-depth/2, x+width/2, z+depth/2
    g.quad((a,y,b),(a,y,d),(c,y,d),(c,y,b),color)


def _planter(g, x, z, y, span=1.30):
    # Wood cladding and flower clusters seen beside the exhibition approach.
    g.box(x,y+.199,z,span,.398,.60,'#77543e')
    g.box(x,y+.386,z,span+.036,.048,.638,'#604835')
    for i in range(1,9):
        u=x+(i/9-.5)*span
        for side in (-1,1):
            g.box(u,y+.185,z+side*.302,.014,.35,.007,'#513927')
    g.box(x,y+.453,z,span-.055,.114,.57,'#546e3b')
    for j in range(11):
        u=x+span*(j-5)/12
        w=z+.151*sin(j*4.36)
        t=y+.533+.039*cos(j*2.84)
        r=.117+.023*sin(j*3.91)
        ring=[(u+r*cos(i*pi/3),t+.021*sin(i*2),w+r*sin(i*pi/3)) for i in range(6)]
        g.raw(ring+[(u,t+.106,w),(u,t-.094,w)],
              [(6,(i+1)%6,i) for i in range(6)]+[(7,i,(i+1)%6) for i in range(6)],
              ('#b54054','#c64661','#749944','#e68897','#cc4650')[j%5])


def _door(g, x, z, side, width, height, offset):
    # Retain the four existing door leaves and pull handles. Add the hardware,
    # shadows in the reveals, transom, weather bars and the canopy underside.
    def box(u,y,n,w,h,d,color):
        g.box(x+u,y,z+side*n,w,h,d,color)
    y=1.20
    head=y+height
    for s in (-1,1):
        post=s*(width/2+.098)
        box(post,y+height/2,offset+.145,.105,height+.08,.196,SILVER)
        box(post-s*.071,y+height/2,offset+.148,.015,height-.08,.14,REVEAL)
    box(0,head-.32,offset+.151,width,.075,.073,SILVER)
    box(0,head-.379,offset+.142,width,.031,.061,REVEAL)
    for i in range(4):
        u=width*((i+.5)/4-.5)
        box(u,1.388,offset+.141,width/4-.102,.116,.033,SILL)
        box(u,head-.454,offset+.171,.279,.058,.065,SILVER)
        # Small return brackets attach each existing pull to its glazed leaf.
        a=u+(.38 if i%2==0 else -.38)
        for dy in (-.299,.299):
            box(a,y+height*.41+dy,offset+.145,.075,.067,.071,SILL)
    box(0,1.264,offset+.275,width+.24,.036,.28,SILL)
    for s in (-1,1):
        box(s*width*.306,head+.027,offset+.754,width*.165,.026,.128,'#fff1cf')
    for j in range(5):
        box((j-2)*(width+1.34)/5,head+.039,offset+.722,.013,.022,.811,SILL)


def _vestibule(g, code, a, b, z, side):
    # z is the front mullion datum of the projecting single-storey vestibule.
    x=(a+b)*.5
    _door(g,x,z,side,5.15,2.86,.44)
    n=max(2,round((b-a)/1.64))
    step=(b-a-.09)/n
    for i in range(n):
        left=a+.045+step*i+.062
        right=left+step-.124
        if left<x<right:continue
        if left<x:right=min(right,x-2.74)
        else:left=max(left,x+2.74)
        if right-left<.14:continue
        u=(left+right)/2
        g.box(u,2.405,z+side*.305,right-left,.116,.017,BLUE)
        g.box(u,2.41,z+side*.319,min(.32,(right-left)*.43),.025,.009,'#a8bed1')
        g.box(u,3.82,z+side*.32,right-left,.066,.067,SILVER)
        g.box(u,1.355,z+side*.327,right-left,.122,.084,SILL)
    # The roof glass is mounted between, not on top of, the original posts.
    panels=ceil((b-a)/2.1)
    for i in range(panels):
        u=a+(b-a)*i/panels+.039
        v=a+(b-a)*(i+1)/panels-.039
        g.quad((u,5.526,z),(v,5.526,z),(v,6.173,z),(u,6.173,z),GLASS)
        if abs((u+v)/2-x)>3.6:
            g.box(u,4.93,z+side*.321,.018,.674,.015,SILL)
    for edge,s in [(a,-1),(b,1)]:
        for i in range(3):
            g.box(edge+s*.036,2.89,z-side*(.097+i*1.331),.085,3.33,.092,SILVER)
        g.box(edge+s*.028,3.814,z-side*2.017,.076,.071,3.883,SILVER)
        for j in range(2):
            z0=z-side*(.047+j*1.965)
            z1=z-side*(1.914+j*1.965)
            g.quad((edge,5.525,z0),(edge,5.525,z1),
                   (edge,6.172,z1),(edge,6.172,z0),GLASS)
    if code=='C3':
        # Only the two legible lines on HZ.C3 are added. Existing 3D Chinese
        # lettering remains visible above this shallow aluminium fascia.
        g.box(x,4.106,z-1.616,6.472,.388,.053,'#56646b')
        td_signs.text(g,'SERVICE ENSEIGNANTS & ÉTUDIANTS',(x,4.2,z-1.653),4.19,LIGHT,'north')
        td_signs.text(g,'STUDENT AND STAFF SERVICES',(x,4.01,z-1.653),3.88,LIGHT,'north')
    # Dark insets run across the top landing without hiding the steps.
    _tile(g,x,z+side*1.244,4.625,.814,1.254,'#676e70')
    for i in range(6):
        _tile(g,x,z+side*(.923+i*.128),4.57,.028,1.261,'#424e53')
    for s in (-1,1):
        _tile(g,x+s*3.12,z+side*1.17,.074,1.436,1.255,SILL)

def _south_plinth(g,x,width,reach):
    # The legacy floor starts at z=46.697, y=1.19. Join its exposed vertical
    # edge to the actual court elevation instead of dropping a stair on a slab.
    lip=46.697
    for i in range(5):
        top=1.19-.14*(i+1)
        z=lip-(i+.5)*.92
        g.box(x,(top+.312)/2,z,6.07,top-.312,.921,'#c6c5c0')
        _tile(g,x,z-.397,5.97,.051,top+.009,'#848989')
        for dx in (-1.79,-.59,.59,1.79):
            _tile(g,x+dx,z+.036,.014,.806,top+.009,'#9c9d99')
    g.box(x,.405,41.868,6.068,.16,.462,STONE)
    # Splayed turf banks either side and light stone strips at the edges.
    for s in (-1,1):
        inner=x+s*3.039
        outer=x+s*(width/2+.12)
        for lo,hi,color,rise in ((inner,inner+s*.19,'#d9dad6',.0),
                                 (inner+s*.19,outer-s*.16,'#799744',-.024),
                                 (outer-s*.16,outer,'#d1d2ca',.0)):
            g.quad((lo,.486+rise,41.679),(hi,.486+rise,41.679),
                   (hi,1.215+rise,lip),(lo,1.215+rise,lip),color)
        for edge in (inner,outer):
            g.quad((edge,.315,41.679),(edge,.486,41.679),
                   (edge,1.215,lip),(edge,.315,lip),'#abadab')
        g.box((inner+outer)/2,.399,41.673,abs(outer-inner),.17,.081,'#b8bab3')
        if reach>lip+.42:
            # Short level grass bed under the C4 curtain, as viewed from D6.
            u=(inner+outer)/2
            g.box(u,1.205,(reach+lip)/2,abs(outer-inner),.081,reach-lip,'#789543')
            for edge in (inner,outer):
                g.box(edge,1.226,(reach+lip)/2,.126,.079,reach-lip,STONE)
    if reach>lip+.42:
        for dx in (-2.98,2.98):_tile(g,x+dx,(lip+reach)/2,.087,reach-lip,1.201,SILL)
        for i in range(1,9):_tile(g,x,lip+i*1.32,5.867,.024,1.199,'#969b9a')


def _medical(g):
    x=50.14
    _door(g,x,-183.79,-1,8.45,3.1,.422)
    # HZ.C9: dark bands across a recessed, pale stone forecourt.
    # The pre-existing central sandstone podium partly covers its west landing.
    for i in range(-4,5):
        _tile(g,x+i*4.44,-193.747,.115,17.56,1.202,'#858986')
    for z in (-187.85,-192.28,-196.71,-201.14):
        _tile(g,x,z,39.14,.118,1.209,'#878986')
    for i in range(-3,4):
        _tile(g,x+i*4.44,-203.934,.117,2.398,1.128,'#838987')
    _tile(g,x,-203.712,31.81,.134,1.135,'#838987')
    # Stainless handrails at the two ends of the lower flight.
    for u in (34.28,66.):
        for h,r in ((1.02,.036),(.503,.019)):
            g.pipe((u,1.161+h,-205.38),(u,.399+h,-207.36),r,SILVER)
        for i in (0,2,4):
            v=-205.44-i*.48
            y=1.159-i*.191
            g.pipe((u,y,v),(u,y+1.018,v),.031,SILL)
    # Continuous crossing from the lower steps to the north campus road.
    g.box(x,.102,-215.889,8.43,.328,16.575,'#c0bfb6')
    for u in (x-3.89,x+3.89):
        _tile(g,u,-215.89,.133,16.55,.278,'#9c9f99')
    for j in range(1,12):
        _tile(g,x,-207.61-j*1.355,7.57,.023,.275,'#9da09c')
    # Planting is confined to the stepped white boxes beside the escalator.
    for i in range(1,31,4):
        top=.26+(6.10-.145)*(i+2)/32+.69
        z=-(219.8-.75*(i+1))
        for j in range(8):
            u=14.6+((j%2)-.5)*.446
            v=z+(j//2-1.5)*.319
            g.box(u,top+.054+.022*cos(j+i),v,.367,.135,.27,
                  ('#b7445b','#8aaf40','#d86a7e','#b4ad4e')[(j+i)%4])


def _court(g):
    # C5's east receiving court, below the balustraded apron on either side.
    # Two light channels are recessed just inside the existing stone walls.
    for z,s in [(-3.53,1),(23.52,-1)]:
        line=z+s*.412
        _tile(g,30.61,line,12.65,.124,.379,'#4e5354')
        for i in range(21):
            _tile(g,24.617+i*.598,line,.019,.12,.387,'#afb3ad')
        for u in (31.83,35.17):
            g.box(u,.984,z+s*.244,.29,.139,.038,'#697379')
            g.box(u,.989,z+s*.269,.221,.067,.018,'#f6edc9')
        for j in range(11):
            u=23.62+(43-23.62)*j/10
            g.box(u,1.595,z,.116,.145,.117,SILVER)
    # Long recessed grille visible at the south retaining wall.
    g.box(28.1,1.085,23.274,6.14,.367,.036,'#2f393e')
    for i in range(4):
        g.box(28.1,.942+i*.094,23.247,6.07,.024,.031,'#82898a')
    # Reddish-brown grip strips stop short of the central axis.
    for i in (8,9,10):
        u=37.48+.53*i
        top=.388+.104*i
        for z in (.632,19.368):
            _tile(g,u-.116,z, .079,7.23,top+.009,'#803f38')
            _tile(g,u+.017,z,.042,7.23,top+.009,'#8f443e')
    for i in range(1,10):
        _tile(g,30.407,-3.15+2.63*i,13.216,.014,.374,'#a6a9a6')
    # Door traces follow the existing two glazed openings; don't cover
    # the blue safety bands already present in the campus model.
    pitch=46.8/17
    for a,b,count in ((1,3,4),(8,9,2)):
        z0,z1=23.4-b*pitch,23.4-a*pitch
        z=(z0+z1)/2
        g.box(23.657,3.155,z,.267,.155,z1-z0+.242,'#9fa9ad')
        g.box(23.802,3.138,z,.035,.064,.341,REVEAL)
        g.box(23.822,3.14,z,.013,.025,.03,'#79b5a1')
        for j in range(count):
            u=z0+(z1-z0)*(j+.5)/count
            g.box(23.604,2.625,u,.056,.064,(z1-z0)/count-.129,SILVER)
        for j in (-1,1):
            u=z+j*.125
            g.pipe((23.716,.979,u),(23.716,1.855,u),.018,SILVER,6)
            for y in (1.031,1.81):
                g.pipe((23.575,y,u),(23.716,y,u),.018,SILVER,6)
    _planter(g,45.6,-6.15,.338,1.72)
    _planter(g,46.34,25.06,.338,1.63)


def build(g):
    """Append details to the current model and return optional camera records."""
    for code,a,b,z,s in [('C3',-50.,-21.8,50.14,-1),
                         ('C4',21.9,48.,61.28,-1),
                         ('C7',51.9,79.5,-43.28,1)]:
        g.begin('hz-'+code)
        _vestibule(g,code,a,b,z,s)
        if code=='C3':
            _south_plinth(g,-35.9,28.2,46.697)
        elif code=='C4':
            _south_plinth(g,34.95,26.1,59.322)
        else:
            for i in range(4):
                _tile(g,65.7,z+2.329+i*.49,5.62,.057,1.114-.16*i,'#7a8182')
    g.begin('hz-C9')
    _medical(g)
    g.begin('hz-C5')
    _court(g)
    return [
        dict(id='C3',title='师生服务大厅',target=[-35.9,3.63,49.53],eye=[-35.9,3.59,35.5],fov=48,
             description='北侧玻璃门厅朝向涟漪园，玻璃上的蓝色防撞条连到两侧落地窗。门头有中、法、英三行字。',url=VR),
        dict(id='C4',title='教学二号楼北门厅',target=[34.95,3.62,60.65],eye=[42.8,2.56,42.23],fov=49,
             description='从东侧草坪望向门厅，浅色横梁上方是玻璃栏板，后方的幕墙一直延伸到屋架下。',url=HENN),
        dict(id='C7',title='校史馆入口',target=[65.7,3.63,-42.67],eye=[57.45,5.95,-28.83],fov=47,
             description='校史馆入口位于面向涟漪园的低层玻璃门廊，白色门框与蓝色防撞条都能在全景中辨认。',url=VR),
        dict(id='C9',title='医疗中心前庭',target=[50.14,4.13,-184.31],eye=[38.27,4.52,-211.34],fov=49,
             description='医疗中心前庭夹在两侧斜草坡之间。浅色落台有深色网格铺装，北面短阶连接通往校内道路的步道。',url=VR),
        dict(id='C5',title='科教美育中心下沉前庭',target=[23.61,3.47,11.33],eye=[50.82,3.72,12.84],fov=45,
             description='从东面下台阶可见玻璃入口、深灰挡墙和玻璃栏板。下沉高差按校方全景估算。',url=VR),
    ]
