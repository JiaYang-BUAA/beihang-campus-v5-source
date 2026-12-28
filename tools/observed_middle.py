"""Experimental School • west courts, north entrance, teaching wings and east yard.

XY.S fixes the relative footprints. Use the school photos for wall rhythms
and surface types. No student imagery or street photography is embedded.
"""
from math import atan2, cos, sin, pi, hypot, ceil
import numpy as np
from shapely.geometry import Polygon
from sitekit import ROOT, read, rect
from refine_xy import Face
import site_sports

DATA=ROOT/'evidence/observed-middle.json'
BRICK,RED,DEEP='#ac5240','#a34738','#893d35'
LIMESTONE,WHITE,FAN='#d8d1bd','#e4e2d7','#bfbdb0'
GLASS,BLUE,IRON='pane:#3b535d','#225693','#424c4d'
WEST=(-325.72,-303.61,-281.5)
EAST=(-219.15,-201.32,-183.49)
GROUND=.243

def _erase(s):
    # Remove only the five complete groups in the old campus survey and
    # reterminate the road outside the site of the small football ground.
    # Assert exact counts so another survey cannot be silently overwritten.
    groups=[(-330.6,220.4,-255.4,249.6),(-231.1,255.4,-170.9,292.6),
            (-327,256,-232.4,287),(-227.5,232.5,-165.6,252.6),
            (-162.5,232.5,-145.5,303.5)]
    counts=np.zeros(6,int)
    def select(mat,v,lo,hi,mid):
        if mat==17:
            sel=((lo[:,0]>-467.02)&(hi[:,0]<-164.99)&
                 (lo[:,2]>294.99)&(hi[:,2]<300.01)&(hi[:,1]<.187))
            counts[-1]+=sel.sum()
            return sel
        out=np.zeros(len(v),bool)
        for i,(x,z,X,Z) in enumerate(groups):
            hit=(lo[:,0]>x)&(hi[:,0]<X)&(lo[:,2]>z)&(hi[:,2]<Z)
            counts[i]+=hit.sum()
            out|=hit
        return out
    s.edit({17,59},select,'xy-attached-school-generic-rectangles')
    assert counts.tolist()==[60,60,2876,1516,776,12],counts
    return counts.tolist()

def _frame(g,a,b,y,h,interval=2.97,closed=True):
    length=hypot(a[0]-b[0],a[1]-b[1])
    def at(t,Y):return (a[0]*(1-t)+b[0]*t,Y,a[1]*(1-t)+b[1]*t)
    n=max(1,ceil(length/interval))
    for i in range(n+1):
        x,_,z=at(i/n,0)
        g.post(x,z,y-.071,y+h+.093,.048,'#26584c',6)
        g.post(x,z,y+h+.087,y+h+.138,.057,'#8d9990',6)
    for v in (.097,h*.526,h):
        g.pipe(at(0,y+v),at(1,y+v),.032,'#345f54',5)
    if closed:g.mesh(*a,*b,y+.087,y+h-.025)

def _yards(s):
    g=s.static
    g.begin('xy-school | court clearances')
    g.poly(rect(-467,295,-234.08,300),.185,'road:#6e7372',.08)
    # Keep both grounds separate and stop the access lane at the fence.
    g.poly(rect(-337.02,220.58,-254.49,249.14),.205,'tile:#c1b4a1',.354)
    g.poly(rect(-335.96,221.81,-260.74,248.01),.231,'#b46a54')
    g.poly(rect(-334.65,225.52,-272.31,243.78).buffer(1.94,quad_segs=4),GROUND,'#468476')
    def vo(g):
        site_sports.racket(g,9,18,'#bf6753',volley=True)
    s.kit('School volleyball',vo)
    for x in WEST:
        s.place('School volleyball',x,GROUND,234.65,pi/2)
        s.field.append(['school-volley',x,234.65,9,18])
    for a,b in [((-336.08,220.98),(-259.59,220.98)),
                ((-336.08,221.),(-336.08,248.56)),
                ((-336.,248.56),(-288.21,248.56)),
                ((-285.43,248.56),(-259.6,248.56)),
                ((-259.54,221.01),(-259.54,231.25)),
                ((-259.54,234.9),(-259.54,248.5))]:
        _frame(g,a,b,.202,2.54)
    # East yard: brick apron, small football pitch to the south.
    g.begin('xy-school | basketball and turf')
    g.poly(rect(-232.99,252,-161.01,294.96),.213,'tile:#bbafa0',.376)
    g.poly(rect(-230.51,255.14,-171.46,293.52),.239,'#bf755e')
    def backcourt(group):
        site_sports.basketball(group,15,28,'#c67b5d','#29796d')
        for key,color in (('#155e55',BLUE),('#143d3d','#183e74')):
            group.parts[color].extend(group.parts.pop(key))
        for end in [-1,1]:
            def B(x,y,z,w,h,d,c):group.box(x,y,z*end,w,h,d,c)
            B(0,.245,15.077,.914,.46,1.955,BLUE)
            B(0,.32,15.437,.958,.408,1.122,'#275086')
            for x in [-.244,.244]:
                group.beam((x,.528,end*15.66),(x,2.039,end*14.36),.105,.143,BLUE)
                B(x,.33,15.942,.13,.081,.085,'#2a3334')
            B(0,.955,14.181,.44,1.904,.093,'#3169ac')
            B(0,.738,14.125,.312,.073,.012,WHITE)
    s.kit('School court',backcourt)
    for x in EAST:
        s.place('School court',x,.24,274.68)
        s.field.append(['school-basket',x,274.68,15,28])
    g.poly(rect(-234.04,294.05,-161.01,318.58),.231,'tile:#a79b88',.399)
    g.poly(rect(-231.93,294.46,-166.93,316.62),.245,'#69873d')
    for j in range(10):
        g.flat(-231.70+(j+.5)*6.461,305.455,6.461,21.701,.257,
               'lawn:#8eb94f' if j%2 else 'lawn:#669a3d')
    # The official close-up shows striped turf and small movable goals.
    # Do not add a full-size track or a regulation association football field.
    s.kit('School small goals',lambda q:[site_sports.goal(q,30.32,3.12,1.927,1.06,end,False) for end in (-1,1)])
    s.place('School small goals',-199.443,.263,305.39,pi/2)
    s.field.append(['school-soccer',-199.443,305.39,21.701,64.61])
    for a,b in [((-232.25,294.02),(-232.25,316.97)),((-232.21,317.02),(-166.09,317.02)),
                ((-166.05,316.98),(-166.05,294.03)),((-232.19,293.97),(-211.87,293.97)),
                ((-209.06,293.97),(-189.45,293.97)),((-186.72,293.97),(-166.09,293.97))]:
        _frame(g,a,b,.198,3.011)
    def bench(g):
        for x in (-.658,.658):
            g.pipe((x-.156,.029,.17),(x,.405,0),.027,IRON,5)
            g.pipe((x+.156,.029,-.17),(x,.405,0),.027,IRON,5)
            for j in range(9):
                a=j*pi/9;b=a+pi/9
                g.pipe((x,.429+.206*sin(a),.217*cos(a)),(x,.429+.206*sin(b),.217*cos(b)),.022,IRON,5)
        for z in [-.154,-.052,.052,.154]:g.box(0,.441,z,1.86,.051,.091,'#e6b84b')
    s.kit('School yellow bench',bench)
    for x in (-227.56,-224.86,-205.17,-183.77,-173.13):
        s.place('School yellow bench',x,.258,316.55,pi)
    # Gate apron and paved links, including the two openings in the net.
    g.begin('xy-school | approach')
    ground=rect(-253.17,231.38,-227.06,256.99).union(rect(-256.68,249.16,-227.08,256.99))
    ground=ground.union(rect(-234.98,253.06,-231.11,290.71)).difference(rect(-253,257,-235,286))
    g.poly(ground,.235,'tile:#c2b6a6',.367)
    g.poly(rect(-241.2,227.76,-233.96,256.93),.249,'walk:#cabcaa',.19)
    g.poly(rect(-330.4,249.19,-253.19,256.93),.154,'walk:#b0a597',.29)
    for x in (-252.519,-245.966,-236.4,-252.832,-236.72):
        z={-252.519:234.31,-245.966:244.282,-236.4:245.53,-252.832:252.471,-236.72:252.752}[x]
        g.flat(x,z,1.612,1.612,.274,'#5e694c')
        g.border(x,z,1.684,1.684,.297,.104,'#928a79')

def _bay(g):
    f=Face(g,0,0,0,1)
    f.box(0,0,.055,2.398,2.021,.107,'#70433a')
    f.pane(0,0,.119,2.249,1.929,GLASS)
    f.pane(0,.711,.134,2.226,.403,'#849694')
    for x in (-1.125,-.38,.38,1.125):
        f.box(x,0,.143,.059,1.953,.067,WHITE)
    for y in (-.966,.487,.965):
        f.box(0,y,.151,2.307,.053,.056,WHITE)
    f.box(0,-1.011,.158,2.415,.074,.286,LIMESTONE)
    f.pane(0,-.215,.133,.691,1.36,'#395363')
    for x in (-.71,.704):f.pane(x,-.742,.146,.594,.028,'#718888')

def _fan(g):
    f=Face(g,0,0,0,1)
    f.box(0,0,.247,1.01,.676,.488,FAN)
    f.pane(.34,0,.499,.223,.518,'#dddcd1')
    f.pane(.331,.141,.502,.17,.029,'#56636c')
    g.pipe((-.123,0,.498),(-.123,0,.528),.264,'#5a6261',10)
    g.pipe((-.123,0,.53),(-.123,0,.546),.062,'#b9b9ad',8)
    for j in range(-3,4):
        y=.069*j
        f.pane(-.123,y,.55,2*(.263**2-y*y)**.5,.018,'#bfc0b7')
    for x in (-.355,.355):
        f.box(x,-.385,.253,.05,.063,.567,'#777565')
        f.beam((x,-.397,.488),(x,-.713,.028),.031,.037,'#777565')

def _arched(g):
    f=Face(g,0,0,0,1)
    f.pane(0,.93,.033,1.511,1.87,'#45646a')
    for x in (-.796,.796):
        f.box(x,.927,.077,.083,1.876,.133,WHITE)
    f.pane(0,1.571,.105,1.514,.057,WHITE)
    f.pane(0,.77,.105,.063,1.54,WHITE)
    for j in range(18):
        a=pi*j/18;b=pi*(j+1)/18
        def pt(t,r,d):return f.p(r*cos(t),1.862+r*sin(t),d)
        g.raw([pt(a,.764,.033),pt(b,.764,.033),f.p(0,1.862,.033)],[[0,1,2]],GLASS)
        g.quad(pt(a,.755,.111),pt(a,.855,.111),pt(b,.855,.111),pt(b,.755,.111),WHITE)
        g.quad(pt(a,.855,.111),pt(a,.855,.012),pt(b,.855,.012),pt(b,.855,.111),LIMESTONE)
    f.box(0,-.017,.099,1.732,.079,.203,WHITE)
    g.mesh(-.764,.133,.764,.133,.019,1.823)

def _stamp(s,proto,f,u,y,d=.005,scale=1.):
    x,h,z=f.p(u,y,d)
    s.place(proto,x,h,z,atan2(-f.nx,f.nz),scale)

def _parcel(g,ring,height,brick):
    face=Polygon(ring)
    g.poly(face,height-.136,'greybrick:'+brick,height+.008)
    g.poly(face.buffer(-.138,join_style=2),height-.075,'#9c9c92',.11)
    strip=face.buffer(.101,join_style=2).difference(face.buffer(-.21,join_style=2))
    g.poly(strip,height+.042,'#e6decc',.232)
    g.poly(face.buffer(.066,join_style=2).difference(face.buffer(-.01,join_style=2)),.684,
           '#816652',.702)

def _side(s,f,n,rows,pitch,storey,skip=(),scale=1.,fans=(),blocks=True):
    width=pitch*n
    for row in range(rows):
        y=2.091+row*storey
        if row and blocks:f.box(0,y-storey*.554,.097,width,.109,.178,'#eddfce')
        for j in range(n):
            if (row,j) in skip:continue
            _stamp(s,'School white casement',f,(j-(n-1)/2)*pitch,y,.012,scale)
    for x in fans:
        f.box(x-.49,(rows*storey+.27)/2,.161,.058,rows*storey-.53,.081,'#dbcbb6')
        for row in range(1,rows):
            _stamp(s,'School condenser',f,x,1.61+storey*row,.085,.916)
            if row%2:_stamp(s,'School condenser',f,x,2.57+storey*row,.085,.916)

def _doors(f,u,w,h,base=.282,depth=.16):
    f.box(u,base+h*.5,depth,w+.418,h+.137,.174,'#6d584d')
    f.pane(u,base+h*.5,depth+.099,w,h,'#3c545c')
    f.pane(u,base+h-.317,depth+.109,w-.05,.575,'#647f86')
    for x in np.linspace(-w/2,w/2,5):
        f.box(u+x,base+h*.5,depth+.126,.068,h,.065,'#bab8a9')
    for y in (.104,h-.632,h):
        f.box(u,base+y,depth+.135,w,.073,.077,'#d7ceb8')
    for x in (-.137,.137):
        f.box(u+x,base+1.09,depth+.196,.039,.492,.088,'#c4b89d')

def _campus_wings(s):
    g=s.static
    g.begin('xy-school | Tsang Hin Chi building')
    s.kit('School white casement',_bay)
    s.kit('School condenser',_fan)
    s.kit('School arched light',_arched)
    ring=[(-253,257),(-326,257),(-326,278),(-256,278),(-256,286),(-235,286),(-235,266),(-253,266)]
    _parcel(g,ring,18.16,BRICK)
    # Window rows on the two long wings are broken by grouped piers,
    # matching the projecting end pavilion visible behind the school gate.
    front=Face(g,-289.5,257,0,-1)
    _side(s,front,19,5,3.784,3.54,scale=1.013,blocks=False)
    for u in (-28.371,-9.464,9.464,28.371):
        front.box(u,9.023,.217,.739,17.944,.433,DEEP)
        front.box(u,9.179,.455,.54,17.976,.07,'#be7058')
    _side(s,Face(g,-291.,278,0,1),18,5,3.828,3.54,fans=(-26.79,-11.48,11.48,26.79))
    _side(s,Face(g,-326,267.5,-1,0),5,5,3.954,3.54,blocks=False)
    _side(s,Face(g,-244,266,0,-1),5,5,3.526,3.54,scale=.921,blocks=False)
    _side(s,Face(g,-245.5,286,0,1),5,5,3.855,3.54,blocks=False)
    _side(s,Face(g,-256,282,-1,0),2,5,3.739,3.54,scale=.847)
    _side(s,Face(g,-253,261.5,1,0),2,5,3.52,3.54,blocks=False)
    f=Face(g,-235,276,1,0)
    _side(s,f,6,5,3.101,3.54,scale=.85,skip=[(0,2),(0,3)],blocks=False)
    for u in (-3.196,3.196):
        f.box(u,8.931,.212,.469,17.729,.42,'#873c31')
        f.box(u,2.057,1.931,.268,3.661,.284,'#d1c9b0')
    _doors(f,0,4.71,3.079)
    f.box(0,3.741,1.134,7.43,.205,2.288,'#dbd7c7')
    f.box(0,3.892,1.129,7.509,.124,2.326,'#999d94')
    f.box(0,.236,1.217,7.374,.162,2.443,'#c7bfad')
    f.box(0,.19,2.57,7.38,.111,.287,'#bcb7aa')
    # The south name identifies the school seen from Zhichun Rd. Its
    # lettering and supports are a reconstruction, not logo artwork.
    g.box(-289.3,18.814,277.31,15.131,1.549,.285,DEEP)
    g.label('北航附中',[-289.32,18.814,277.467],7.19,'#fae9bd','south')
    for x in (-312.13,-267.84):
        g.box(x,18.782,264.64,9.33,1.451,9.38,'#c4b7a6')
        g.box(x,19.54,264.64,9.634,.142,9.663,'#bbb8ae')
        g.box(x,19.643,264.64,7.814,.121,7.95,'#979d98')
        for k in range(7):g.flat(x-3.137+k*1.044,264.64,.092,7.97,19.721,'#c4c8c2')
    for x in np.linspace(-302,-277,5):
        g.box(x,18.414,272.01,1.257,.606,1.54,'#d2ccbd')
        g.disk(x,272.01,.442,18.731,'#727775',12)
    g.begin('xy-school | east teaching block')
    _parcel(g,[(-227,233),(-211,233),(-211,238),(-183,238),(-183,233),(-166,233),(-166,252),(-227,252)],15.16,RED)
    south=Face(g,-196.5,252,0,1)
    _side(s,south,16,4,3.734,3.722,scale=1.048,skip=[(0,0),(0,1),(0,14),(0,15)],
          fans=[j*3.734 for j in (-6,-3,0,3,6)])
    for u in (-26.131,26.131):
        _doors(south,u,4.131,2.993)
        south.box(u,3.451,.843,5.129,.202,1.691,'#d6c8b1')
        south.box(u,3.61,.84,5.174,.133,1.718,'#b85240')
    for sign in (-1,1):
        f=Face(g,-196.5+sign*30.5,242.5,sign,0)
        _side(s,f,5,4,3.632,3.722,scale=.94,blocks=False)
    for x,z,length,n in ((-219,233,16,4),(-197,238,28,7),(-174.5,233,17,4)):
        _side(s,Face(g,x,z,0,-1),n,4,(length-.88)/n,3.722)
    for x in (-211,-183):
        _side(s,Face(g,x,235.5,1 if x==-211 else -1,0),1,4,3.579,3.722)
    g.box(-197,15.642,242.266,26.953,1.087,5.17,'#bbb5aa')
    g.box(-197,16.234,242.266,27.224,.144,5.43,'#dcd9c9')
    for j in range(6):g.box(-207.821+j*4.294,15.875,244.89,1.927,.447,.079,'#777f80')
    g.begin('xy-school | hall with arched openings')
    _parcel(g,[(-162,233),(-146,233),(-146,250),(-162,250)],7.44,BRICK)
    for x,z,nx,nz in [(-162,241.5,-1,0),(-146,241.5,1,0),(-154,233,0,-1),(-154,250,0,1)]:
        _side(s,Face(g,x,z,nx,nz),4,2,3.67,3.51)
    _parcel(g,[(-161,269),(-146,269),(-146,303),(-161,303)],13.754,RED)
    f=Face(g,-161,286,-1,0)
    for u in [-14.68,-11.5,-8.32,-5.14,5.14,8.32,11.5,14.68]:
        for y in (5.607,9.018):_stamp(s,'School white casement',f,u,y,.017,.735)
        _stamp(s,'School arched light',f,u,.707)
        if abs(u)==11.5:
            for h in (4.803,8.245):_stamp(s,'School condenser',f,u+1.43,h,.062,.774)
            f.box(u+.98,5.384,.165,.047,10.363,.057,'#d1cebb')
        if abs(u) in (14.68,8.32):
            f.box(u,12.042,.074,5.811,2.536,.151,'#953d30')
            f.pane(u,12.036,.164,5.42,2.162,RED)
    for y in (3.94,7.271,10.664):f.box(0,y,.158,33.93,.115,.139,WHITE)
    for u in (-3.411,3.411):
        f.box(u,6.69,.481,.524,13.04,.947,DEEP)
        f.box(u,6.81,.983,.137,13.344,.061,'#c26f50')
    f.box(0,6.99,.463,6.23,13.712,.919,'#973e34')
    f.box(0,13.99,.444,6.61,.34,1.233,'#b9b8a9')
    for h,txt in zip((9.83,8.34,6.85),'综合楼'):g.label(txt,f.p(0,h,.969),1.083,'#e1bb70','west')
    _doors(f,0,4.186,2.954,.281,1.097)
    f.box(0,3.444,1.748,5.793,.261,1.858,'#bd644d')
    # Low platform, outdoor screen, frame, back and speakers. Do not
    # reproduce the transient content of the school announcement.
    f.box(0,.237,3.182,15.15,.118,6.254,'#bfb5a5')
    for x in (-3.884,3.884):
        f.box(x,1.74,3.26,.181,3.071,.18,'#5b6264')
        f.box(x*1.353,2.95,3.236,.361,1.126,.321,IRON)
    f.box(0,3.115,3.33,9.318,4.773,.284,'#d8d8d1')
    f.pane(0,3.11,3.487,9.161,4.628,'#1e303b')
    f.pane(0,3.083,3.505,8.948,4.388,'pane:#27333b')
    for j in (-3,-2,-1,0,1,2,3):
        f.pane(1.123*j,3.084,3.519,.022,4.368,'#323f43')
    for level in (1.983,3.083,4.183):
        f.pane(0,level,3.523,8.943,.018,'#374549')
    _side(s,Face(g,-146,286,1,0),9,3,3.637,3.421)
    for z,n in [(269,-1),(303,1)]:
        _side(s,Face(g,-153.5,z,0,n),4,3,3.443,3.421)
    for z in (274.1,294.21):
        g.box(-153.504,13.831,z,14.822,.178,9.796,'#b98171')
    g.box(-148.93,14.03,283.68,4.15,.73,7.47,'#c0957c')
    g.box(-149.,14.498,283.68,4.39,.209,7.73,'#dfcdc0')

def _north_gate(s):
    g=s.static
    g.begin('xy-school | north gate')
    f=Face(g,-235.82,230.372,0,-1)
    f.box(0,1.87,0,8.171,3.377,.739,'granite:#948d7f')
    for row in range(9):
        n=7 if row%2 else 6
        w=8.173/n
        for j in range(n):
            d=.394+.024*sin(3.67*j+row)
            f.box((j-(n-1)/2)*w,.403+row*.37,d,w-.025,.346,.143,
                  ('granite:#c8bba4','granite:#d1c7b6','granite:#c6b7a2','granite:#bcb19f')[(j*7+row*3)%4])
    f.box(0,3.63,.047,8.36,.18,1.011,'#d9ccba')
    g.label('北航实验学校',f.p(.233,2.283,.534),5.113,'#b68435','north')
    g.label('中学部',f.p(1.917,1.399,.527),1.452,'#a67630','north')
    # Retractable gate with a repeating, double braced stainless-steel frame.
    for j in range(16):
        x=-246.91+j*.464
        g.post(x,230.387,.237,1.844,.041,'#b5c1c2',7)
        g.orb(x,1.866,230.387,.058,.063,.058,'#d2d3cb',6,3)
        if not j%3:
            g.pipe((x,.297,230.277),(x,.297,230.492),.114,IRON,8)
        if j==15:continue
        for y,Y in ((.62,1.611),(1.611,.62)):
            g.beam((x,y,230.4),(x+.464,Y,230.4),.031,.034,'#aab6b9')
        for y in (.442,1.764):
            g.beam((x,y,230.35),(x+.464,y,230.35),.046,.043,'#dde2df')
    g.box(-249.457,2.093,232.39,4.48,3.736,4.084,BRICK)
    g.box(-249.457,.401,232.39,4.597,.354,4.155,'#494744')
    g.box(-249.457,3.969,232.171,5.981,.689,5.147,'#efe2c4')
    for x in np.linspace(-252.24,-246.79,24):
        g.box(x,3.98,229.583,.028,.683,.059,'#bfb19a')
    for z in np.linspace(229.731,234.641,23):
        g.box(-246.462,3.98,z,.059,.683,.028,'#b5a895')
    _stamp(s,'School white casement',Face(g,-249.457,230.345,0,-1),.321,2.093,.013,.878)
    _doors(Face(g,-247.214,232.394,1,0),0,1.942,2.731,.241,.052)
    g.box(-247.892,2.186,230.271,.594,.961,.164,'#d3ae64')
    for i in range(5):g.box(-247.892,2.431-i*.126,230.182,.351 if i==0 else .45,.043,.026,'#b38356')
    g.poly(rect(-252.614,227.941,-230.951,233.451),.221,'tile:#c5b8a3',.359)
    for x,X in [(-259.41,-251.71),(-231.69,-227.31)]:
        for u in np.arange(x,X-.043,.185):g.post(u,231.52,.211,2.297,.023,IRON,5)
        for y in (.378,2.169):g.beam((x,y,231.52),(X,y,231.52),.076,.053,'#4b4e4a')

def build(s):
    data=read(DATA)
    counts=_erase(s)
    _yards(s)
    _campus_wings(s)
    _north_gate(s)
    s.notes.append(dict(section='Xueyuan | attached school',source='evidence/observed-middle.json',
                        oldGroups=counts,west=3,east=3,turf=1))
    out=[]
    for row in data['views']:
        source=data['sources'][row['source']]
        out.append(dict(id=row['id'],code='refine-obs-middle-'+row['key'],title=row['title'],
                        target=row['target'],eye=row['eye'],fov=row['fov'],aspect=row['aspect'],
                        url=source['url'],sourceTitle=source['title'],description=row['description']))
    return out

def catalog(byid,add,ref,pose):
    data=read(DATA)
    sources=data['sources']
    for k,row in sources.items():
        ref('XY.MS.'+k.upper(),row['title'],row['url'],row['observation'],row['date'])
    def cite(b,*keys):
        b['sourceIds']=list(dict.fromkeys(b['sourceIds']+['XY.MS.'+k.upper() for k in keys]))
    def update(b,keys,aliases,**kw):
        cite(b,*keys)
        b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),*aliases]))
        b.update(kw,status='按校图与校方照片复原',geometryUpdated=True)
        if 'view'in kw:b['distance']=round(hypot(*np.subtract(*b['view'])),2)
    b=byid['PT111']
    update(b,['gate','yard'],['北航附中','附中','北航实验学校中学部','附中主楼','附中曾宪梓楼','附中北门'],
           position='大运村以北、405 住宅以南。中学部入口朝北，主楼在两块运动场之间偏西。',
           facade='校名墙和门房之间有伸缩门。主楼为红色，两侧有成组白窗。2019 年考场示意图将曾宪梓楼入口标在楼的东侧。',
           roof='平顶，西侧长楼连东南角短翼。从知春路一侧能看见附中校名。',
           limits='附中主楼与大学第十六馆曾宪梓楼重名。校方照片能确认校门样式，楼内门扇、背面和屋顶小体量为示意。这里不提供入校或穿行路线。',
           view=[[-265,6.4,258],[-214.17,53.25,191.55]],siteLens=dict(fov=52,aspect=1.31))
    b=byid['XY-MS-N']
    update(b,['east','yard','facade'],['附中东教学楼','附中东教','北航附中东教学楼'],
           position='附中北门以东，篮球场北侧。',facade='四层红墙，白色水平带分隔各层。窗间有竖向管线和成组的外机。',
           roof='平屋面向北收进，中央有一段较高的屋盖。',
           limits='沿用 2019 年考场图楼名。外机数、门位和北侧凹口按旧照与屋面估计。',
           view=[[-197,6.73,251.44],[-217,16.8,296.68]],siteLens=dict(fov=47,aspect=1.34))
    b=byid['XY-MS-E']
    update(b,['assembly','east'],['附中综合楼','中学部综合楼'],
           position='篮球场东侧，印刷部以西。',facade='南段校舍面向球场。竖向的综合楼题字下有室外屏幕，两侧首层为圆拱窗，二、三层是方窗。',
           roof='南北两段保留旧底图的间断。南段为红色高女儿墙，北段仍按低屋表现。',
           limits='校照支持题字、屏幕和拱窗，南段高度按照片比例估算。北段部分门窗、背面及两段之间的连通关系待核。',
           top=14.6,target=[-153.5,6.143,286.12],view=[[-160.88,5.712,286.381],[-205.48,16.7,268.61]],siteLens=dict(fov=46,aspect=1.3))
    for n,x,X,side in [(20,-336.,-314.6,'西'),(21,-314.6,-260.7,'东')]:
        b=byid['西南生活区-'+str(n)]
        old=b['name'];mid=(x+X)/2
        update(b,['works','gate'],[old,'附中西场'+side+'段','附中排球场'+side+'段']+(['附中排球场','中学部排球场'] if n==20 else []),
               name='中学部西场（'+side+'段）',groundKind='sport',feature=True,
               bounds=[x,221.81,X,248.01],target=[mid,1.193,234.735],area=round(26.2*(X-x),2),
               foot=[dict(shell=[[x,221.81],[X,221.81],[X,248.01],[x,248.01]])],
               top=3.56,view=[[mid,1.167,234.65],[mid+8.838,34.466,247.557]],siteLens=dict(fov=53,aspect=1.26),
               position='405 住宅和附中主楼之间。西场长边顺着两排校舍延伸。',
               roof='',facade='橙红色比赛区周围是绿色缓冲带。场边设有绿色拦网，网端有标志杆。',
               limits='改造公告提到排球场，三块场地的排列、比例参照冬季影像。分段只用于定位，线网和精确边界为示意。',
               work='保留两处旧索引，按俯视影像重新划出三块场地。')
    add('XY-MS-BASKET','中学部篮球场',[-230.51,255.14,-171.46,293.52],
        [-200.71,1.21,274.96],[-193.553,56.475,302.265],52,
        '附中东教学楼以南、综合楼以西，与大学篮球城分开。','东院三片篮球场并排，场地绿色，篮下是红色矩形。',
        ['XY.MS.EAST','XY.MS.YARD','XY.S','XY.Exam'],['附中篮球场','北航附中篮球场','附中东院'],
        kind='sport',limits='场地数量可由比赛报道和影像相互印证，画线与篮架型号为示意。',top=4.098)
    add('XY-MS-TURF','中学部小足球场',[-231.93,294.46,-166.93,316.62],
        [-199.66,1.26,305.46],[-186.97,36.523,323.604],57,
        '附中篮球场南边，靠近大运村。','沿东西方向的条纹草坪，两端有低球门，边线外设绿色围网。',
        ['XY.MS.YARD','XY.MS.WORKS','XY.S'],['附中足球场','附中小球场','附中草坪'],
        kind='sport',limits='场地边界按屋顶影像估计，球门位置与数量为示意。',top=3.46)
