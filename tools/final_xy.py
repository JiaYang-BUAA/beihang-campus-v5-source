"""Third Xueyuan exterior pass. Measurements and confidence: final-xy.json.

This pass only edits indexed triangles at the documented buildings. The V5
ground, sport surfaces, paths and the 13/15 complex are left in place.
"""
from math import sin,cos,pi,hypot,radians
from pathlib import Path
import json
import numpy as np
from shapely.geometry import box as rect, Polygon, LineString, Point
from refine_xy import Face
import td_signs

EVIDENCE = Path(__file__).resolve().parents[1]/'evidence'/'final-xy.json'
WHITE='#d6d9d3'
STEEL='#889697'
STONE='#bbbdb7'
BLUE='#3e6175'
DARK='#2b4050'


def _doors(f,u,y,d,w,n=4,glass='#304b56',metal='#99a7a6'):
    h=2.864
    f.box(u,y+h/2,d,w,h,.112,glass)
    for a in np.linspace(-w/2,w/2,n+1):
        f.box(u+a,y+h/2,d+.106,.069,h,.135,metal)
    for k in (.091,2.376,2.811):
        f.box(u,y+k,d+.111,w+.085,.078,.111,metal)
    f.pane(u,y+.984,d+.172,w-.044,.061,'#94b3bc')
    for a in np.linspace(-w/2,w/2,n+1)[1::2]:
        for b in (-.122,.122):
            f.box(u+a+b,y+1.26,d+.218,.042,.68,.048,'#bcc3bc')
            for k in (.977,1.541):
                f.box(u+a+b,y+k,d+.169,.044,.049,.128,'#a2aba5')


def _stairs(f,u,d,w,h,rows=3,run=.353):
    f.box(u,(h+.046)/2,(d+.032)/2,w,h-.046,d-.032,'#999993')
    for k in range(rows):
        y=h-k*(h-.175)/rows
        low=.054-.009*k
        f.box(u,(y-.018+low)/2,d+(k+.5)*run,w+k*.198,y-.018-low,run+.016,'#a3a19a')
        f.box(u,y-.017,d+(k+.5)*run+.021,w+k*.198+.028,.051,run-.019,'#c2c1b7')
        f.pane(u,y-.022,d+(k+1)*run+.024,w+k*.191,.023,'#757d78')


def _zhixing_old(mat,t,lo,hi,mid):
    # No road surface, vegetation or neighbouring hall is in this material /
    # coordinate envelope. This is the former two rectangles and crossed beams.
    return ((lo[:,0]>13.751)&(hi[:,0]<63.231)&(lo[:,2]>-151.242)&
            (hi[:,2]<-93.308)&(lo[:,1]>.001)&(hi[:,1]<13.793))


def _screen(f,c,width,n,terrace=False,base=.429,top=11.373):
    """White three-row structural grid; the end bays have recessed rails."""
    pitch=width/n
    fh=(top-base)/3
    f.pane(c,(base+top)/2,.068,width,top-base,'#293641')
    for j in range(3):
        y=base+(j+.5)*fh
        for i in range(n):
            a=c+(i-(n-1)*.5)*pitch
            gap=pitch-.519
            f.pane(a,y,.089,gap,fh-.492,'#2d424d' if j==0 else '#385461')
            for k in (-1,0,1):
                f.pane(a+gap*.245*k,y,.117,.057,fh-.502,'#223a42')
            f.pane(a,y+.751,.134,gap,.059,'#213039')
            if terrace and j:
                for k in range(5):
                    f.pane(a,y-fh/2+.394+k*.202,.669,gap+.019,.046,'#a9b2ae')
                for k in (-.344,0,.344):
                    f.box(a+gap*k,y-fh/2+.744,.641,.047,.978,.067,'#a7b0ab')
        f.box(c,base+j*fh,.481,width+.485,.438,.932,WHITE)
    for u in np.linspace(-width/2,width/2,n+1):
        f.box(c+u,(base+top)/2,.473,.502,top-base+.53,.952,WHITE)
    f.box(c,top,.483,width+.696,.523,.989,'#e0e1da')


def _zhixing(s):
    g=s.static
    s.edit({59},_zhixing_old,'JK111-wings-and-canopy')
    g.begin('xy-f-JK111')
    grey='#565d62'
    # Retain three floors and both elevations. The north wing wraps a small
    # court, while its long diagonal faces the wedge of open metal beams.
    north=Polygon([(15,-151),(62.956,-151),(62.956,-147.493),(24.309,-111.154),
                   (15,-120.711)],holes=[[(21.092,-143.475),(35.173,-143.475),
                     (39.577,-139.348),(24.553,-124.717),(21.092,-128.34)]])
    south=Polygon([(14,-94),(62,-94),(62,-110.893),(31.468,-110.893)])
    for poly,h in ((north,12.78),(south,12.65)):
        g.poly(poly,h,grey,h-.069)
        g.poly(poly.buffer(.186,join_style=2),h+.082,'#939998',.116)
        g.poly(poly.buffer(.187,join_style=2).difference(poly.buffer(-.139,join_style=2)),
               h+.327,'#c5c9c4',.271)
        s.protect(poly,'JK111-roof',.34)
    open_air=Polygon(north.interiors[0])
    g.poly(open_air,.227,'#79915b')
    g.poly(open_air.difference(open_air.buffer(-.913,join_style=2)),.265,'#c2c1b5')
    # South-east head and westward return in the admissions panorama.
    f=Face(g,62,-102.4465,1,0)
    _screen(f,.83,8.657,2,True)
    _screen(Face(g,38,-94,0,1),6.689,31.927,6,True)
    for y in np.linspace(1.384,11.899,9):
        f.pane(0,y,.022,16.843,.023,'#3b494f')
    for u in np.linspace(-7.686,7.686,11):
        f.pane(u,6.397,.031,.022,12.287,'#414b51')
    for j,ch in enumerate('知行楼'):
        td_signs.text(g,ch,f.p(-5.572,9.608-j*1.479,.064),.637,'#deded6','east')
    for x in (32.5,44.27,56.189,61.24):
        for z in (-95.947,-109.66):
            g.box(x,13.173,z,.348,1.16,.395,STONE)
    g.poly(south.buffer(1.182,join_style=2),13.798,'#d8d9cf',.302)
    g.poly(south.buffer(.924,join_style=2),13.827,'#abaeaa')
    f=Face(g,46.734,-110.893,0,-1)
    _screen(f,0,24.948,5,True)
    _doors(f,0,.474,.237,4.086)
    # Diagonal wall, measured from the roof corners. Its windows overlook the
    # open court and the high-level bridge seen between the two wings.
    a,b=(24.309,-111.154),(62.956,-147.493)
    diag=Face(g,(a[0]+b[0])/2,(a[1]+b[1])/2,a[1]-b[1],b[0]-a[0])
    _screen(diag,-1.304,45.635,8)
    _doors(diag,-1.304,.489,.277,4.338)
    # The exposed north and west elevations retain the prior three rows.
    for f,span in ((Face(g,38.99,-151,0,-1),44.324),(Face(g,15,-135.851,-1,0),26.322)):
        _screen(f,0,span,round(span/4.89))
    for p,q in zip(list(open_air.exterior.coords),list(open_air.exterior.coords)[1:]):
        vx,vz=q[0]-p[0],q[1]-p[1]
        span=hypot(vx,vz)
        if span<5.2:
            continue
        f=Face(g,(p[0]+q[0])/2,(p[1]+q[1])/2,-vz,vx)
        for j in range(3):
            f.pane(0,2.232+j*3.574,.075,span-1.026,2.323,'#344a50')
            f.lines(0,span-1.039,1.137+j*3.574,3.362+j*3.574,.093,
                    max(2,int(span/1.697)),.061,'#839292')
    # A bridge high enough for the passage underneath.
    g.box(29.99,6.234,-112.081,4.729,3.619,12.199,'#34464e')
    for y in (4.482,7.917):
        g.box(30.069,y,-112.11,5.026,.36,12.302,'#b1b6b2')
    for z in np.linspace(-117.554,-106.661,9):
        g.box(32.401,6.208,z,.09,3.406,.083,'#657780')
    # Structural canopy is open: diagonals clipped independently at its
    # triangular footprint. It does not close over the atrium.
    canopy=Polygon([(26.419,-110.133),(57.692,-139.57),(57.692,-110.133)])
    g.poly(canopy,.902,'#c4c3ba',.817)
    cx,cz=47.354,-119.214
    for slope in (1,-1):
        for j in range(-6,7):
            y0=cz+j*8.176
            run=LineString([(cx-50,y0-slope*50),(cx+50,y0+slope*50)])
            q=canopy.intersection(run)
            if q.length<.17 or q.geom_type!='LineString':
                continue
            (x,z),(X,Z)=list(q.coords)[0], list(q.coords)[-1]
            y=13.096+slope*.041
            g.beam((x,y,z),(X,y,Z),.363,.473,WHITE)
            if q.length>11 and slope<0:
                x,z=q.interpolate(.451,normalized=True).coords[0]
                g.post(x,z,12.171,12.986,.023,'#525c61',5)
                g.post(x,z,12.048,12.218,.143,'#475455',8)
    for i,(a,b) in enumerate(zip(list(canopy.exterior.coords),list(canopy.exterior.coords)[1:])):
        height=13.164+i*.019
        g.beam((a[0],height,a[1]),(b[0],height,b[1]),.535,.648,'#dddfd9')
    # Four blue supports stand along the open edge, clear of both solid wings.
    for j,z in enumerate((-115.024,-120.901,-126.778,-132.655)):
        g.box(57.485,6.894,z,.843,12.185,.862,'#2f629f')
        g.box(57.948,6.899,z,.111,12.192,.684,'#4c89cd')
        for y in (3.063,5.517,7.972,10.428,12.877):
            g.box(57.507,y,z,.923,.052,.923,'#344f76')
    for z in (-112.858,-135.351):
        g.box(57.598,6.936,z,.44,12.291,.47,'#afb7b9')
    f=Face(g,57.7,-123.425,1,0)
    _stairs(f,.177,1.431,20.446,.906,5,.394)
    s.protect(canopy.buffer(1.04),'JK111-court')
    s.protect(rect(57,-134,62.073,-112.33),'JK111-entry',.6)
    # The shallow free-standing roof at the north end has a circular cutout.
    roof=Polygon([(54.841,-151.794),(64.772,-151.794),
                  (64.772,-139.623),(53.38,-139.623)])
    g.poly(roof.difference(Point(60.238,-142.787).buffer(1.493,quad_segs=8)),
           13.711,'#c6ccc9',.352)
    g.box(64.203,6.814,-141.188,.717,13.509,.765,'#bfc5c0')


def _library_old(mat,t,lo,hi,mid):
    """V3 had an ovoid and pedestal, V4 added a second printed box."""
    if mat==0:
        return ((abs(abs(t[:,:,0]-142.8)-4.2)<.002)&
                (abs(abs(t[:,:,2]+219.7)-1.6)<.002)&
                (abs(abs(t[:,:,1]-.3)-.225)<.002)).all(1)
    if mat==9:
        return ((lo[:,0]>139.25)&(hi[:,0]<146.34)&(lo[:,2]>-220.94)&
                (hi[:,2]<-218.475)&(lo[:,1]>.014)&(hi[:,1]<2.82))
    return ((lo[:,0]>138.061)&(hi[:,0]<147.915)&(lo[:,2]>-215.884)&
            (hi[:,2]<-214.044)&(lo[:,1]>.218)&(hi[:,1]<2.183))


def _library_stone(g):
    # The inscription uses the project typeface, without tracing the calligraphy.
    g.tile((138.39,-216.744,147.568,-213.243),.327,'#83975a')
    rim=[(-3.58,.424),(-3.776,.816),(-3.491,1.102),(-3.447,1.612),
         (-2.969,2.142),(-2.012,2.216),(-1.124,2.092),(-.372,2.169),
         (.556,2.036),(1.647,2.087),(2.344,1.913),(3.078,1.781),
         (3.483,1.419),(3.385,.861),(2.837,.468),(1.696,.339),
         (.324,.357),(-.953,.412),(-1.447,.78),(-2.02,.855),
         (-2.247,.464),(-2.961,.337)]
    edge=[(143+x,y,-214.123-.072*sin(i*2.175))for i,(x,y)in enumerate(rim)]
    rear=[(143+x*.967,y*.943+.037,-215.883+.154*cos(i*1.722))
          for i,(x,y) in enumerate(rim)]
    center=(143.122,1.203,-213.973)
    for i,a in enumerate(edge):
        j=(i+1)%len(edge)
        g.raw([center,edge[j],a],[[0,1,2]],('#b5afa4','#bcb6ac','#afa99e','#c1bbb2')[i%4])
        g.raw([(143.,1.25,-215.966),rear[i],rear[j]],[[0,1,2]],'#a49d90')
        g.quad(a,edge[j],rear[j],rear[i],('#ada59a','#a39c92','#c0b7a6')[i%3])
    for i,ch in enumerate('图书馆'):
        td_signs.text(g,ch,(141.608+i*1.355,1.332-i*.051,-213.948),.869,'#923a2b','south')
    for k in range(10):
        x=139.671+.123*k
        g.beam((x,.913+.061*(k%3),-214.038),
               (x+.711,.588+.099*(k%2),-214.197),.036,.054,'#888075')


def _library(s):
    g=s.static
    s.edit({0,9,59},_library_old,'JK105-one-inscribed-stone')
    g.begin('xy-f-JK105')
    _library_stone(g)
    f=Face(g,143,-229,0,1)
    # Existing curved wings are kept; a broad central glass lobby and suspended
    # louvers sit between them. A horizontal black band underlines the canopy.
    f.box(0,7.636,.278,18.333,14.671,.134,'#355467')
    f.lines(0,18.178,.36,14.902,.367,16,.037,'#294958')
    for y in np.linspace(1.139,14.869,12):
        f.pane(0,y,.394,18.129,.033,'#233b48')
    for i in range(-7,8,2):
        for y in (7.417,10.992,13.57):
            f.pane(i*1.12,y,.427,.067,.069,'#94a6a4')
    for side in (-1,1):
        f.box(side*6.169,10.522,.668,.227,9.154,.681,'#b9c8c8')
        f.box(side*6.169,3.027,3.072,.299,5.316,.442,'#ced4cd')
        f.box(side*8.71,3.147,4.521,.317,5.222,.46,'#a8b6b5')
        f.box(side*9.213,10.292,.584,.148,8.55,.441,'#c6cecd')
        for y in np.arange(6.372,14.183,.869):
            f.box(side*8.949,y,.568,.462,.065,.375,'#a9babb')
    f.box(0,16.077,1.159,18.697,3.014,.22,'#5c6060')
    for y in np.linspace(14.688,17.522,23):
        f.box(0,y,1.307,18.551,.052,.143,'#88918e')
    f.lines(0,18.572,14.588,17.577,1.406,14,.077,'#c3c9c3')
    for y in (14.603,17.583):
        f.box(0,y,1.332,18.857,.193,.488,'#c3cac8')
    f.box(0,6.106,6.224,24.936,.322,.27,'#a5aca9')
    f.box(0,5.753,8.143,24.914,.109,.103,'#888f8f')
    # Segmented glazed roof underside and front row of recessed fixtures.
    for j in range(-2,3):
        u=j*3.258
        f.box(u,5.639,5.295,3.18,.071,5.376,'#637f86' if j%2 else '#bcbfba')
        for d in (3.384,4.582,5.779,6.978):
            f.box(u,5.564,d,3.242,.093,.069,'#dde0da')
        if not j%2:
            for d in (4.325,6.938):
                f.box(u,5.51,d,1.859,.044,.22,'#545d5c')
    for u in (-8.166,-4.891,-1.629,1.629,4.891,8.166):
        f.box(u,5.517,5.287,.103,.228,5.491,WHITE)
    _doors(f,0,.567,.49,7.169,6)
    f.box(0,3.653,.596,8.014,.399,.473,'#666f6f')
    for side in (-1,1):
        for j in range(3):
            u=side*(4.572+1.53*j)
            f.box(u,2.646,.557,.069,4.301,.173,'#879798')
        f.pane(side*6.352,1.55,.527,5.213,.073,'#7497a3')
    _stairs(f,0,4.423,17.382,.536,3,.447)
    # Right-hand return of the ramp and its two rails.
    f.beam((8.351,.45,3.809),(19.474,.191,3.809),2.131,.178,'#b4b7ab')
    for d in (2.813,4.805):
        for i,u in enumerate(np.linspace(8.613,19.274,8)):
            y=.496-i*.036
            f.bar((u,y-.05,d),(u,y+.913,d),.033,'#999f9e')
        for y in (.924,1.198,1.413):
            f.bar((8.566,y,d),(19.366,y-.256,d),.034,'#acb4b3')
    s.protect(rect(134.479,-226.038,151.676,-198.305),'JK105-stone-and-entrance')
    # Air-side returns: only the eastern elevation has a usable oblique photo.
    g.begin('xy-f-JK106')
    f=Face(g,195.6,-266.789,1,0)
    for k in range(10):
        u=-27.563+k*5.46
        f.box(u,10.017,.363,.576,19.998,.552,'#53616b')
        f.box(u,10.054,.662,.262,19.921,.186,'#344251')
    for j in range(1,5):
        y=j*4+.048
        f.box(-2.912,y,.51,49.515,.169,1.06,'#c6c7b8')
        if j<=3:
            for i in (2,3,6,7,8):
                u=-27.563+(i+.5)*5.46
                f.box(u,y+.517,.469,1.007,.817,.848,'#9da39c')
                f.pane(u,y+.531,.918,.735,.574,'#717e7c')
                for k in (-.175,0,.175):
                    f.pane(u,y+.538+k,.934,.671,.039,'#aab1aa')
    # Dark outer rim and small protruding edges on each lateral roof. The
    # original internal wing heights and the archive annex are not changed.
    for x,z,X,Z,key in ((180,-296,195.6,-237.6,'JK106'),
                        (90,-296,105.6,-236.4,'JK107')):
        g.begin('xy-f-'+key)
        g.border((x+X)/2,(z+Z)/2,X-x-1.237,Z-z-1.133,20.152,.227,'#818583')
        u=X-.814 if key=='JK106' else x+.814
        g.box(u,20.326,(z+Z)/2,.548,.487,Z-z-.807,'#b0b6af')
        for v in np.linspace(z+1.336,Z-1.488,15):
            g.flat(u,v,.528,.047,20.578,'#777f7e')
    g.begin('xy-f-JK108')
    for u,b,w in ((120.317,-285.661,15.342),(149.676,-285.627,7.483)):
        g.box(u,20.057,b,w,.528,4.233,'#adaba1')
        g.box(u,20.391,b,w+.143,.154,4.441,'#c6c5bb')
        g.flat(u,b-.8,w-.322,.149,20.482,'#747c7b')
    for x,X in ((112,153.86),(166.12,178)):
        g.box((x+X)/2,20.121,-301.684,X-x,.236,.427,'#b7b7ae')


class _Around:
    """Adapt the existing sign outlines to a short, curved column of cladding."""
    def __init__(self,g,x,z,r,angle):
        self.g,self.x,self.z,self.r,self.angle=g,x,z,r,angle
    def raw(self,v,f,mat):
        u,y,d=np.asarray(v).T
        a=self.angle+u/self.r
        self.g.raw(np.c_[self.x+(self.r+d)*np.sin(a),y,self.z+(self.r+d)*np.cos(a)],f,mat)


def _old_office_letters(mat,t,lo,hi,mid):
    return ((abs(t[:,:,2]+109.52)<.001)&(t[:,:,1]>5.43)&(t[:,:,1]<6.981)&
            (abs(t[:,:,0]-143)<2.41)).all(1)


def _office(g):
    g.begin('xy-f-L106')
    # The reverse panorama identifies the service hall at No. 8.
    # This portal belongs on the south, facing the two small houses.
    f=Face(g,143,-92,0,1)
    # The original three door groups are set behind the new stone reveal.
    # In the photo only the middle bay is a door; the others have high sills.
    f.box(0,3.019,1.506,14.635,4.735,.157,'#a49a8d')
    for c in (-4.712,4.712):
        f.pane(c,2.945,1.609,2.837,3.559,'#d6cec0')
        f.pane(c,2.957,1.627,2.669,3.357,'#253339')
        f.lines(c,2.653,1.261,4.63,1.651,4,.053,'#c5c3b2')
        f.pane(c,3.996,1.664,2.69,.063,'#cac6b6')
        f.box(c,1.218,1.678,2.982,.103,.266,'#cbc6b9')
    _doors(f,0,.71,1.613,2.871,2,'#1e2a2e','#706c62')
    f.box(0,4.063,1.607,2.98,.977,.155,'#263136')
    for y in (3.616,4.446):
        f.box(0,y,1.713,3.021,.121,.124,'#b3b0a6')
    for u in (-7.266,-2.628,2.628,7.266):
        for k in range(4):
            f.pane(u,1.518+.921*k,2.813,.721,.027,'#a79a84')
    f.box(0,5.976,3.467,16.884,1.372,.206,'#d1c5b5')
    for y in (5.304,6.577):
        f.box(0,y,3.581,16.979,.082,.085,'#b7ac94')
    for u in np.linspace(-7.356,7.356,9):
        f.pane(u,5.92,3.583,.024,1.117,'#b3aa97')
    for j,ch in enumerate('办公楼'):
        td_signs.text(g,ch,f.p((j-1)*3.582,5.928,3.618),.948,'#86642f','south')
    for side in (-1,1):
        for u in (3.364,6.049):
            f.box(side*u,12.751,1.377,.136,12.815,.362,'#5b636a')
        for y in (7.891,10.993,13.902,17.595):
            f.box(side*4.651,y-1.37,1.431,3.043,.185,.524,'#d1cbbd')


def _seven(g):
    g.begin('xy-f-L107')
    # The round south end has two vertical lines of gold characters. The
    # contemporary photo shows it mostly blank, with close horizontal joints.
    def p(a,y,r):
        return (101+r*sin(a),y,-318+r*cos(a))
    for k in range(20):
        a=-pi/2+k*pi/20
        b=a+pi/20
        g.quad(p(a,.168,7.044),p(b,.168,7.044),
               p(b,15.721,7.044),p(a,15.721,7.044),'#dadfdf')
        if k%2==0:
            g.beam(p(a,.25,7.063),p(a,15.683,7.063),.039,.039,'#98a4a8')
        for h in np.linspace(.882,15.387,20):
            g.quad(p(a,h-.014,7.073),p(b,h-.014,7.073),
                   p(b,h+.014,7.073),p(a,h+.014,7.073),'#9aa4a8')
    for alpha,word in ((-.269,'公共管理学院'),(-.091,'人文社会科学学院')):
        pen=_Around(g,101,-318,7.137,alpha)
        for i,ch in enumerate(word):
            offset=i*(1.563 if len(word)==6 else 1.126)
            td_signs.text(pen,ch,(0,12.669-offset,0),.814,'#9b7b3a','south')
    for side in (-1,1):
        x=101+side*7
        f=Face(g,x,-323.778,side,0)
        # The joint and grille rhythm stops at the short wing.
        f.box(0,7.798,.167,11.515,15.448,.173,'#d6d9d7')
        for k in range(4):
            y=2.174+3.835*k
            f.pane(0,y,.268,9.871,1.948,'#455f6e')
            f.lines(0,9.879,y-.963,y+.967,.296,7,.063,'#c0c9cb')
            f.pane(0,y+.519,.316,9.84,.062,'#c4cdd0')
            f.box(-side*4.019,y,.449,1.325,2.369,.358,'#909e9e')
            for m in range(9):
                f.box(-side*4.019,y-.937+m*.233,.722,1.423,.082,.287,'#cbd0cd')
        for y in np.linspace(.881,15.381,20):
            f.pane(0,y,.262,11.462,.029,'#a1acaf')


def _ruxin(g):
    g.begin('xy-f-L108')
    # V4's arc is centred on 188.2, -20.0. The new curtain wall begins above
    # the recessed dark ground level, as in the campus building directory.
    cx,cz=188.2,-20.
    def arc(t,y,r):
        a=.58*pi*t
        return (cx+r*cos(a),y,cz+r*sin(a))
    for k in range(20):
        a,b=k/20,(k+1)/20
        glass=('#286284','#235576','#255d7f','#255674')[k%4]
        g.quad(arc(b,2.904,13.111),arc(a,2.904,13.111),
               arc(a,11.571,13.111),arc(b,11.571,13.111),glass)
        g.quad(arc(b,.319,12.748),arc(a,.319,12.748),
               arc(a,2.957,12.748),arc(b,2.957,12.748),'#273b42')
        for h in (2.974,4.439,5.89,7.313,8.746,10.148,11.562):
            g.beam(arc(a,h,13.147),arc(b,h,13.147),.064,.053,'#183b53')
        g.beam(arc(a,2.947,13.148),arc(a,11.571,13.148),.063,.061,'#12364e')
        g.quad(arc(a,2.896,12.558),arc(a,2.896,13.214),
               arc(b,2.896,13.214),arc(b,2.896,12.558),'#2f4351')
        g.beam(arc(a,11.615,12.899),arc(b,11.615,12.899),.684,.112,'#556978')
    for t in (.117,.347,.577,.803):
        x,_,z=arc(t,0,13.013)
        g.post(x,z,.227,2.902,.271,'#c5c6ba',12)
        g.post(x,z,.224,.431,.297,'#797e79',12)
    for t in (.229,.452,.666):
        x,_,z=arc(t,0,14.066)
        g.orb(x,1.057,z,1.259,1.009,1.191,'#55723e',9,5)
    # The long pale end above the curved room has five visible window pairs.
    f=Face(g,192.48,-20,0,1)
    f.box(0,18.26,.135,16.999,13.394,.206,'#c5cacf')
    f.lines(0,16.864,11.658,24.91,.269,14,.034,'#929da2')
    for j in range(10):
        f.pane(0,11.913+j*1.382,.285,16.965,.029,'#a2abad')
    for c in (1.226,3.405):
        for k in range(5):
            y=13.242+2.481*k
            f.pane(c,y,.303,1.071,1.539,'#727e87')
            f.pane(c,y,.342,.926,1.37,'#31485e')
            f.pane(c,y+.453,.374,.943,.071,'#162b3c')
    # The west return of this block faces the lane between the two structures.
    f=Face(g,184,-29, -1,0)
    for u in (-7.666,-4.681,-1.705,1.313,4.298,7.276):
        f.box(u,13.016,.344,.344,23.605,.943,'#afb9bc')
    for k in range(6):
        y=2.361+4.049*k
        f.box(6.11,y,.722,1.998,1.167,.952,'#8a9195')
        for h in np.linspace(y-.409,y+.417,7):
            f.pane(6.11,h,1.221,1.847,.048,'#687278')
    # The old flat low hall remains behind the curved room. Locate the
    # lettering on the short stone reveal next to the arc, not on its glass.
    f=Face(g,180.807,-9.,0,1)
    f.box(0,2.09,.087,5.053,3.872,.377,'#c0bcad')
    _doors(f,0,.436,.326,4.117,4,'#293842','#6e746d')
    f.box(0,3.712,.378,5.093,.727,.302,'#c5bcac')
    td_signs.text(g,'如心会议中心',f.p(0,3.723,.561),3.251,'#947538','south')
    _stairs(f,0,1.086,5.326,.442,2,.391)


def _one(g):
    # Low glass railing and segmented underside in the east entrance photo.
    # The existing white portal, ten bays and number plaque are retained.
    g.begin('xy-f-G101')
    f=Face(g,120,-447.5,1,0)
    for u in np.linspace(-6.439,6.439,7):
        f.box(u,6.147,3.31,.023,.042,2.862,'#727e7b')
    for d in (2.414,3.391,4.347):
        f.box(0,6.139,d,14.435,.037,.031,'#7a8380')
    for u in (-5.513,-2.76,0,2.76,5.513):
        f.g.pipe(f.p(u,6.093,4.137),f.p(u,6.155,4.137),.093,'#e2e0ce',7)
    f.beam((-10.051,.273,3.164),(-19.514,.136,3.164),2.088,.207,'#b4b8b0')
    for k in range(6):
        a=-19.467+k*1.561
        b=a+1.497
        y=.219+.022*k
        f.g.quad(f.p(a,y,4.183),f.p(b,y+.022,4.183),
                 f.p(b,y+.933,4.183),f.p(a,y+.913,4.183),'cover:#91afb0')
        f.box(a,y+.457,4.202,.063,1.014,.077,'#909c99')
    f.bar((-19.516,1.164,4.188),(-10.044,1.298,4.188),.049,'#767f7b')
    for u in (-2.073,-.792,.792,2.073):
        for y in (.912,3.097):
            f.box(u,y,1.996,.058,.168,.123,'#89918f')


def _spiral(g,x,z):
    # Old image archive: the outside stair wraps a central post and stops at
    # two landings. Storeys and location are aligned to the existing west wing.
    base=.247
    g.post(x,z,base,11.824,.091,'#584537',9)
    n=60
    def v(i,r,y):
        a=i*pi/10
        return x+r*sin(a),y,z+r*cos(a)
    for i in range(n):
        y=base+i*.183
        g.quad(v(i,.098,y),v(i+1,.098,y),v(i+1,1.148,y),v(i,1.148,y),'#685242')
        g.quad(v(i,1.148,y-.082),v(i,1.148,y),v(i+1,1.148,y),
               v(i+1,1.148,y-.082),'#4d4439')
        if i%2==0:
            g.pipe(v(i,1.103,y-.011),v(i,1.103,y+.893),.019,'#56473d',5)
        g.pipe(v(i,1.111,y+.874),v(i+1,1.111,y+1.057),.034,'#483b30',5)
    for i in (20,40,60):
        y=base+i*.183
        g.box(x-.478,y-.021,z+.562,1.634,.13,1.398,'#645242')
        for dx in (-1.29,-.533,.217):
            g.post(x+dx,z-.089,y,y+.926,.019,'#5d4c3f',5)
        g.beam((x-1.29,y+.913,z-.089),(x+.217,y+.913,z-.089),.043,.044,'#594a3c')


def _six(g):
    # Historical appearance only. The most recent campus map marks the area
    # as planned. Do not infer present-day circulation or use of the building.
    g.begin('xy-f-G106-archive')
    p=Face(g,421,-55,0,-1)
    p.box(0,7.649,.149,14.007,15.134,.152,'#d4d3cc')
    p.lines(0,13.915,.257,15.105,.237,48,.018,'#bebfb8')
    for j in range(22):
        p.pane(0,.38+j*.664,.244,13.863,.016,'#bfbdb6')
    p.box(1.369,2.191,.239,5.849,4.033,.161,'#5f8090')
    p.box(1.369,4.284,.426,6.101,.207,.463,'#767b74')
    p.lines(1.369,5.765,.237,4.139,.343,10,.041,'#96a3ad')
    for y in (3.907,7.567,11.227):
        p.box(-5.147,y+1.019,.241,1.416,2.046,.17,'#725042' if y>10 else '#505553')
        p.box(-5.147,y-.021,.782,1.641,.143,1.269,'#695647')
    _spiral(g,427.351,-56.516)
    # A curved metal coping along the top and the lower side bay.
    p.bar((-7.263,15.049,.316),(7.263,15.049,.316),.469,'#b5b2a6',12)
    p=Face(g,477,-49.137,1,0)
    p.box(0,5.009,.661,11.698,9.775,1.477,'#cccac0')
    p.lines(0,11.603,.254,9.374,1.414,41,.021,'#b7b7ae')
    p.bar((-5.716,9.681,1.471),(5.726,9.681,1.471),.677,'#aba99c',12)
    p.bar((-5.765,15.271,.413),(5.762,15.271,.413),.442,'#bcbdb4',12)
    for j,(w,y) in enumerate(((7.557,4.576),(6.102,5.436),(4.546,6.289))):
        p.pane(.252,y,1.448,w,.837,'#25414a')
        p.lines(.252,w-.021,y-.394,y+.396,1.469,10-2*j,.055,'#b1bbb5')
        p.box(.252,y+.42,1.467,w+.037,.043,.08,'#aebcb1')
    p.pane(2.844,2.467,1.447,1.689,3.269,'#19363c')
    p.pane(2.854,2.487,1.472,.057,3.309,'#a1b1ad')
    _doors(p,-.667,.827,1.497,4.936,4,'#213137','#89958e')
    _stairs(p,-.688,2.08,5.143,.871,5,.282)
    for side in (-1,1):
        u=-.688+side*3.115
        p.box(u,.598,2.567,1.093,.916,1.558,'#a29b87')
        p.g.orb(*p.p(u,1.371,2.556),.648,.569,.772,'#68834b',7,4)


def _seven_eight_archive(g):
    # Identify the long clerestories and twin roof bands. Individual doors
    # on the photo return cannot be tied to a measured position.
    g.begin('xy-f-G107-archive')
    f=Face(g,440.5,-78,0,1)
    f.box(0,6.068,.173,41.028,11.477,.245,'#b5aca0')
    for k in range(12):
        u=(k-5.5)*3.337
        f.pane(u,1.974,.324,1.571,2.218,'#394343')
        f.lines(u,1.517,.921,3.019,.362,7,.027,'#7d7a6c')
    for y in (5.817,9.588):
        f.pane(0,y,.345,40.363,3.07,'#465c5c')
        f.lines(0,40.241,y-1.488,y+1.505,.397,42,.079,'#b5b6ae')
        for sign in (-1,1):
            f.pane(0,y+sign*.491,.413,40.259,.078,'#c3c3b8')
    f.box(0,3.859,.801,41.416,.271,1.48,'#c6bfb2')
    for u in np.linspace(-19.804,19.804,16):
        f.box(u,3.631,.695,.156,.271,1.129,'#bcb8ac')
    # Irregular patches, concentrated on the deep horizontal ledges.
    for j,(u,y,n) in enumerate(((-18.64,3.93,9),(-15.04,3.976,8),(-16.546,7.723,13),
                                (-10.76,7.651,6),(-4.74,7.81,5),(4.88,7.72,5),
                                (10.197,11.472,12),(14.302,11.492,9))):
        for k in range(n):
            a=u+k*.393
            b=y+.217*sin(j+1.091*k)-.065*(k%3)
            g.orb(*f.p(a,b,1.258 if y<4.33 else .457),.339+.107*cos(k),
                  .184+.104*(k%3),.141,('#627344','#7b8546','#71804e')[(k+j)%3],5,3)
    g.box(440.5,11.991,-85.613,40.9,.351,.37,'#a4a090')
    g.begin('xy-f-G108-archive')
    f=Face(g,444.532,-107,0,1)
    f.pane(0,4.489,.143,34.957,8.913,'#c5c4b8')
    for y,h in ((2.696,2.672),(6.813,1.97)):
        for i in range(10):
            u=(i-4.5)*3.41
            f.pane(u,y,.166,2.772,h,'#576669')
            f.lines(u,2.694,y-h/2,y+h/2,.193,3,.054,'#787d75')
            f.pane(u,y+h*.187,.202,2.752,.06,'#343f40')
            if y<3:
                f.lines(u,2.681,y-h/2,y+h/2,.219,11,.023,'#8b8a7d')
    for h in (1.246,4.318,5.69,7.866):
        f.box(0,h,.262,35.196,.112,.422,'#93958d')


    # The low rectangular lintel is modelled as an archival approximation.
    f.box(0,2.034,.247,3.976,3.591,.324,'#a7a698')
    _doors(f,0,.37,.443,2.643,2,'#354141','#696f6e')
    f.box(0,3.64,1.094,4.554,.23,2.464,'#7e897e')
    for u in (-1.677,1.677):
        f.box(u,1.949,1.316,.206,3.278,.529,'#aeb0a4')
    _stairs(f,0,1.788,3.702,.392,2,.386)


def build(s):
    if s.key!='xueyuan':
        return []
    data=json.loads(EVIDENCE.read_text(encoding='utf-8'))
    _zhixing(s)
    _library(s)
    s.edit({59},_old_office_letters,'L106-portal-letters')
    g=s.static
    _office(g)
    _seven(g)
    _ruxin(g)
    s.protect(rect(179.096,-17.01,202.786,-7.616),'L108-curve')
    _one(g)
    _six(g)
    _seven_eight_archive(g)
    return [dict(id=v['id'],title=v['title'],description=v['description'],
                 url=data['sources'][v['source']]['url'],eye=v['eye'],
                 target=v['target'],fov=v['fov'],code=v['code'])
            for v in data['views']]
