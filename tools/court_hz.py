"""North dining hall. Reconstruct the visible south and west elevations.

The two contours on the south wall turn at different stations. Keep the
original roof and east connection to the gallery. No interior access.
"""
from collections import Counter
from math import cos, sin, pi
from random import Random
import numpy as np
from sitekit import ROOT, read, Geometry, Polygon, rect, sh, tri, parts
from second_hz import _Face, _tilt, _north, _rail, _doors
from observed_planting import _shrub

FILE='evidence/court-hz.json'
SRC=read(ROOT/FILE)['sources']['gallery']
W, E, S = 16.52, 94.7, -236.05
DECK=1.461
WHITE='#e3e3df'
REVEAL='#aeb8bd'
CAP='#c3ccce'
STONE='#cdb494'
METAL='#536674'
BROWN='#6c3b30'
SILL='#679440'


def _retire(s):
    """Remove the legacy strip and bring the two internal slabs back
    behind the recessed base without disturbing the roof or east walkway.
    """
    start=len(s.strip)
    def pick(m,v,lo,hi,mid):
        x,y,z=lo.T
        X,Y,Z=hi.T
        zone=(x>15.9)&(X<95.94)&(z>-280.18)&(Z<-231.69)
        if m==70:
            # South steps and obsolete lights under the new gallery edge.
            return zone&(z>-238.151)
        if m==8:
            slabs=((y>=2.85)&(Y<=3.15))|((y>=5.31)&(Y<=5.73))
            slabs&=(abs(x-17.028)<.002)|(abs(x-94.686)<.002)
            return zone&(slabs|(X<17.)|((z>-237.37)&(Z<-237.35)))
        if m==44:
            return zone&((z>-239.8)|(X<17.3))&(Y<4.25)&(x<94.4)
        if m==47:
            return zone&(z>-238.98)&(X-x<1.51)
        if m==43:
            return zone&(z>-238.87)
        if m==45:
            return zone&(X<18.1)
        if m==48:
            return zone&((X<18.45)|((z>-238.81)&((x<92.1)|(abs(x-94.095)<.001))))
    s.edit({8,43,44,45,47,48,70},pick,'Hangzhou | north canteen historic south and west elevations')
    counts={str(r['mat']):r['removed'] for r in s.strip[start:]}
    expected={'8':34,'43':120,'44':996,'45':300,'47':48,'48':24,'70':1842}
    if counts!=expected:
        raise ValueError(('North canteen base changed',counts))

    # The later detail pass contributed different panes, doors and terrace.
    # Identify its pieces by exact content, keeping all the roof furniture.
    g=s.static
    old=Geometry(s.key)
    _north(old)
    removing=Counter((c,t.tobytes()) for c,rows in old.parts.items()
                     for t in rows if t[:,:,1].min()<11.54)
    n=0
    for c in old.parts:
        keep=[]
        for t in g.parts[c]:
            key=(c,t.tobytes())
            if removing[key]:
                removing[key]-=1
                n+=len(t)
            else:
                keep.append(t)
        if keep:
            g.parts[c]=keep
        else:
            g.parts.pop(c,None)
    if sum(removing.values()):
        raise ValueError('Unmatched earlier canteen details')
    g.stats['hz-detail-north-canteen']-=n
    counts['formerDetails']=n
    g.begin('hz-north-food-return')
    for y,h in ((3.,.28),(5.52,.40)):
        g.box(56.55,y,-259.458,76.272,h,41.078,WHITE)
    return counts


def _surface(f,p,n,col):
    for shape in parts(p):
        uv,faces=tri(shape)
        f.g.raw([f.point(u,y,n) for u,y in uv],faces,col)


def _shell(f,p,openings,dx,dy,ink=WHITE):
    """Thin cut stone cladding. Panel joints terminate at every reveal."""
    holes=sh.union_all([rect(a,y,A,Y) for a,y,A,Y,t in openings])
    wall=p.difference(holes)
    if abs(p.area-wall.area-sum((A-a)*(Y-y) for a,y,A,Y,t in openings))>1.e-5:
        raise ValueError('Apertures overlap or fall outside the envelope')
    _surface(f,wall,0,ink)
    a,b,A,B=wall.bounds
    joint='#cfd1cd' if ink==WHITE else '#af9c82'
    for k in np.arange(a+dx,A-.03,dx):
        _surface(f,wall.intersection(rect(k-.007,b,k+.007,B)),.009,joint)
    for k in np.arange(b+dy,B-.03,dy):
        _surface(f,wall.intersection(rect(a,k-.007,A,k+.007)),.014,joint)
    for a,y,A,Y,tilt in openings:
        d=min(.18,(A-a)*.55)
        u,h=(a+A)/2,(y+Y)/2
        f.pane(u,h,-d,A-a,Y-y,'#2d4049')
        f.pane(u,h,-d+.012,(A-a)*.81,(Y-y)*.81,'#496777' if Y-y>.3 else '#31414a')
        for l,r,k,K,col in [(a,A,y,y,CAP),(A,a,Y,Y,'#76818c'),
                             (a,a,y,Y,REVEAL),(A,A,Y,y,REVEAL)]:
            f.g.quad(f.point(l,k,0),f.point(l,k,-d),f.point(r,K,-d),f.point(r,K,0),col)
        if tilt:
            _tilt(f,u,h,-.057,A-a-.05,Y-y-.057,.463)


def _corner(f):
    # Large near-corner sashes and the smaller irregular apertures.
    points=[(18.32,10.04,1.18,.807,1),(19.82,8.94,1.13,.826,1),
            (19.82,10.52,.48,.33,0),(19.82,10.02,.48,.37,0),
            (21.76,10.47,.41,.36,0),(21.42,9.43,.41,.36,0),
            (21.42,8.92,.41,.36,0),(20.56,8.35,.43,.38,0)]
    for i in range(3):
        points.append((18.32,9.44-i*.51,.43,.38,0))
    for u,y in [(19.,9.44),(19.,8.42)]:
        points.append((u,y,.43,.38,0))
    for u,y in [(20.54,10.7),(20.98,10.7),(21.33,10.7),(20.54,10.46),
                (20.54,10.21),(20.99,9.98),(20.54,9.98),(19.21,9.17),
                (19.,8.94),(19.29,8.94),(21.28,8.11),(21.62,7.89),
                (18.32,8.09),(18.66,8.09),(19.08,8.09),(19.39,8.09),
                (18.32,7.811),(18.66,7.811),(19.08,7.811)]:
        points.append((u,y,.166,.141,0))
    holes=[(u,y,u+w,y+h,t) for u,y,w,h,t in points]
    p=Polygon([(W,6.85),(36.,6.85),(44.65,10.53),(91.04,10.53),
               (91.04,8.20),(E,8.20),(E,11.81),(W,11.81)])
    _shell(f,p,holes,1.52,.757)
    # Return the top and side edges into the roof and the east wall.
    g=f.g
    g.box((W+E)/2+.018,11.692,-236.906,E-W-.036,.236,1.678,WHITE)
    g.box(94.568,9.884,-236.913,.26,3.368,1.718,WHITE)
    for title,x,y,w,h in [('北区食堂',25.60,10.08,5.15,.869),
                          ('RESTAURANT UNIVERSITAIRE NORD',28.195,9.136,10.302,.414),
                          ('NORTH CANTEEN',25.535,8.565,5.041,.402)]:
        f.text(title,x,y,.107,w,h,ink='#394d5a')
    return len(holes)


def _ramp(x,a,b,low,high):
    return low+(high-low)*min(1.,max(0.,(x-a)/(b-a)))


def _bands(f,west=False):
    """The head rises roughly 16 m ahead of the sill. Use real channels,
    deep glazing and separately clipped vertical blades across both slopes.
    """
    g=f.g
    if west:
        start,end,count=-264.085,S-.729,19
        sill=lambda x:4.80
        head=lambda x:6.85
        breaks=[start,end]
        opened={1,9,18}
    else:
        start,end,count=W+.729,91.04,56
        sill=lambda x:_ramp(x,51.64,68.78,4.80,8.20)
        head=lambda x:_ramp(x,36.,44.65,6.85,10.53)
        breaks=[start,36.,44.65,51.64,68.78,end]
        opened={0,3,20,21,40,45,49}
    def panel(a,b,y,Y,t,T,n,c):
        g.quad(f.point(a,y,n),f.point(b,Y,n),f.point(b,T,n),f.point(a,t,n),c)
    def across(a,b,y,Y,n,N,c):
        g.quad(f.point(a,y,n),f.point(b,Y,n),f.point(b,Y,N),f.point(a,y,N),c)
    for a,b in zip(breaks,breaks[1:]):
        l,r=sill(a),sill(b)
        t,T=head(a),head(b)
        panel(a,b,l-.815,r-.815,l-.064,r-.064,0,WHITE)
        panel(a,b,l-.064,r-.064,l,r,.009,SILL)
        across(a,b,l,r,.009,-.728,'#64933e')
        # Butt-joint the returns below the two faces at the inner wall.
        u=a if west or a!=start else W
        v=S-2.85 if west else b
        across(u,v,l-.815,r-.815,0,-2.85,'#adb5b5')
        across(u,S-.78 if west else b,t,T,0,-.78,REVEAL)
        panel(a,b,l,r,t,T,-.733,'#283c48')
    # Continuous light return at the right reveal.
    u=91.04
    if not west:
        g.quad(f.point(u,8.20,0),f.point(u,8.20,-.77),
               f.point(u,10.53,-.77),f.point(u,10.53,0),REVEAL)
        f.box((u+E)/2,7.791,-1.386,E-u,.803,2.77,WHITE)
    step=(end-start)/count
    for i in range(count):
        a=start+i*step
        b=a+step
        u=(a+b)/2
        l,r=sill(a),sill(b)
        t,T=head(a),head(b)
        col=('#3a5863','#3b6270','#455e65','#35545d','#375761')[i%5]
        panel(a,b,l+.048,r+.048,t-.05,T-.05,-.716,col)
        # Transoms stay level on the double height bays, and terminate
        # against the two slopes. No glass is drawn across either cladding.
        base=max(l,r)
        top=min(t,T)
        ys=[v for v in [6.17,7.57,9.08] if v>base+.21 and v<top-.41]
        for h in ys:
            f.box(u,h,-.673,step-.024,.057,.113,'#889698')
        for k in (a,b) if i==count-1 else (a,):
            y=sill(k)
            delta=.004 if west else 0.
            btm,high=y+.006+delta,head(k)-.006-delta
            f.box(k,(btm+high)/2,-.646,.109,high-btm-.018,.157,'#526770')
            f.box(k,(btm+high)/2,-.365,.128,high-btm,.661,BROWN)
            f.box(k,(btm+high)/2,-.036,.138,high-btm-.013,.029,'#825146')
        # The partly open sash is behind the blades, inside the reveal.
        if i in opened and top-base>.9:
            _tilt(f,u,top-.332,-.663,step-.286,.56,.511)
        if not west and i==24:
            _tilt(f,u,6.62,-.662,step-.279,.635,.436)
    return count


def _west(g):
    f=_Face(g,W,0,-2)
    # Tower, punched corner, recessed slot and glaze which wraps to the south.
    openings=[]
    for j,row in enumerate(('12012','12010','01201','11100','10200','01000')):
        for i,size in enumerate(row):
            if size=='0':
                continue
            p=-279.67+i*.462
            h=11.104-j*.396
            t=.28 if size=='2' else .157
            openings.append((p,h-t,p+t,h,0))
    _shell(f,rect(-280.,-.04,-267.06,11.733),openings,1.362,.795)
    f.box(-273.532,5.849,-1.14,12.956,11.759,1.81,WHITE)
    f.box(-273.53,11.643,-.169,12.958,.165,.323,WHITE)
    for u in (-280.,-267.06):
        g.quad(f.point(u,-.042,0),f.point(u,-.042,-2.17),
               f.point(u,11.733,-2.17),f.point(u,11.733,0),WHITE)
    _shell(f,rect(-264.085,6.85,S,11.81),[],1.536,.774)
    f.box(-250.896,11.687,-.484,26.438,.23,.935,WHITE)
    f.box(-265.576,11.403,-.455,2.981,.809,.907,WHITE)
    f.box(-265.576,7.914,-.82,2.991,6.216,.072,'#3b5765')
    for u in (-266.856,-265.614,-264.31):
        f.box(u,7.942,-.375,.152,6.163,.693,BROWN)
    f.box(-265.569,4.38,-1.316,3.004,.812,2.61,WHITE)
    f.box(-265.565,4.775,-.342,2.983,.064,.699,SILL)
    g.quad(f.point(-264.085,6.85,0),f.point(-264.085,6.85,-.83),
           f.point(-264.085,11.673,-.83),f.point(-264.085,11.673,0),WHITE)
    # Continuous white, green and glazed corner, without a structural gap.
    f.box(S-.364,4.36,-.366,.721,.751,.72,WHITE)
    f.box(S-.364,4.769,-.366,.73,.073,.729,SILL)
    f.box(S-.449,5.827,-.449,.565,2.063,.565,'#415969')
    f.box(S-.152,5.824,-.202,.159,2.042,.312,BROWN)
    f.box(S-.391,6.893,-.392,.777,.083,.777,REVEAL)
    return _bands(f,True)



def _stairs(g,x,X,z,w,y,Y,n,both=True):
    """Continuous treads, risers, bearing walls and rail at the outer edge."""
    step=(X-x)/n
    dh=(Y-y)/n
    a,b=z-w/2,z+w/2
    for j in range(n):
        u,v=x+j*step,x+(j+1)*step
        h=y+j*dh
        g.quad((u,h,a),(u,h,b),(u,h+dh,b),(u,h+dh,a),'#8f9291')
        g.tile((u,a,v,b),h+dh,'#c8c7c3')
        g.tile((u+.012,a+.027,u+.041,b-.027),h+dh+.007,'#878f91')
        for r in (a,b):
            g.quad((u,y-.083,r),(u,h+dh,r),(v,h+dh,r),(v,y-.083,r),'#b7b7b3')
    for v in (a+.054,b-.054) if both else (b-.054,):
        _rail(g,(x,y+.067,v),(X,Y+.022,v),.942)


def _base(g):
    """Sand-coloured plinth. Two narrow bays, a long shaded section and
    shorter canopies inside the raised end of the white fold."""
    g.begin('hz-north-food-base')
    f=_Face(g,0,-236.88,1)
    w=_Face(g,17.35,0,-2)
    _shell(w,rect(-261.78,-.02,-236.88,3.985),[],1.42,.598,STONE)
    _shell(f,rect(17.35,-.02,24.16,3.985),[],1.38,.598,STONE)
    _shell(f,rect(28.91,-.02,35.08,3.985),[],1.51,.598,STONE)
    for u in (24.16,26.49,28.91,35.08):
        if u==26.49:
            f.box(u,2.715,-.81,.137,2.5,1.615,'#c3cbcc')
        else:
            g.quad(f.point(u,DECK,0),f.point(u,3.985,0),
                   f.point(u,3.985,-1.665),f.point(u,DECK,-1.665),
                   '#b6bec7' if u==28.91 else '#9ca6b1')
    # Close the two notches in shade, without modelling rooms.
    for a,b in ((24.16,26.42),(26.56,28.91)):
        f.pane((a+b)/2,2.708,-1.651,b-a,2.513,'#596474')
        f.pane((a+b)/2,2.676,-1.629,b-a-.21,2.346,'#45505c')
        f.box((a+b)/2,1.516,-1.601,b-a-.014,.101,.147,'#707b82')
    # Upper sill above the side service door, and landing at the foot of
    # the narrow full-height slot. The ground continues under the steps.
    g.box(17.345,.677,-263.655,2.31,1.558,3.758,'#a2a9aa')
    w.pane(-263.656,2.692,-.83,3.884,2.615,'#5e6a74')
    w.pane(-263.657,2.615,-.808,2.534,2.263,'#47535d')
    w.box(-266.297,1.854,-.541,1.538,4.206,1.326,REVEAL)
    for z in (-261.78,-265.531):
        g.quad((17.35,-.03,z),(18.373,-.03,z),
               (18.373,3.985,z),(17.35,3.985,z),CAP)
    _stairs(g,13.158,16.19,-263.655,3.758,.195,1.456,8)
    for v in (-265.481,-261.829):
        _rail(g,(16.226,1.455,v),(17.331,1.455,v),.958)
    # Deep shaded glazing under the low edge of the fold and the rising bay.
    p=Polygon([(35.08,DECK),(56.69,DECK),(56.69,4.984),
               (51.64,3.985),(35.08,3.985)])
    _surface(f,p,-1.441,'#263a41')
    for j,u in enumerate(np.arange(35.18,56.1,1.398)):
        top=_ramp(u,51.64,68.78,3.985,7.385)
        f.pane(u+.687,(top+DECK)/2,-1.429,1.324,top-DECK-.094,
               ('#364953','#39464d','#34464d')[j%3])
        f.box(u,(top+DECK)/2,-1.394,.059,top-DECK-.019,.106,'#66777d')
    f.box(45.667,1.502,-1.391,21.17,.083,.183,'#667581')
    f.box(45.69,3.58,-1.381,21.23,.053,.074,'#84969e')
    # Elevated terrace with railing following the rise. The outer face of
    # the stair, its parapet and the wall are separate from the white fold.
    p=Polygon([(56.25,1.43),(94.67,1.43),(94.67,7.385),
               (68.78,7.385),(56.25,4.897)])
    _shell(f,p,[],1.416,.617,STONE)
    g.box(74.039,.657,-237.767,41.23,1.528,2.115,'#b9a080')
    g.quad((56.25,DECK,-238.326),(56.25,DECK,-236.88),
           (56.25,4.897,-236.88),(56.25,4.897,-238.326),'#aaadae')
    g.box(60.03,1.917,-235.834,7.54,.982,2.146,'#c5ac8c')
    g.box(69.73,1.853,-235.868,11.876,.868,2.047,'#bba17d')
    _stairs(g,63.8,75.683,-235.843,2.132,2.408,4.38,14,False)
    _rail(g,(56.409,2.398,-236.808),(56.409,2.398,-234.835),.985)
    _rail(g,(56.459,2.412,-234.835),(63.77,2.412,-234.835),.99)
    for u in (58.09,59.76,61.43,63.10):
        g.box(u,1.913,-234.769,.014,.872,.021,'#ad967e')
    g.box(85.127,4.273,-235.827,18.889,.215,2.171,'#cac7ba')
    g.box(85.127,2.746,-235.934,18.881,2.85,1.967,'#c2a682')
    _rail(g,(75.715,4.389,-234.838),(94.5,4.389,-234.838),.98)
    _rail(g,(94.535,4.389,-234.884),(94.535,4.389,-236.831),.98)
    p=Polygon([(63.8,1.439),(75.683,1.439),(75.683,4.319),(63.8,2.361)])
    ramp=_Face(g,0,-234.764,1)
    _shell(ramp,p,[],1.48,.544,'#c9b397')
    # Two narrow horizontal awnings on the street face, at distinct levels.
    front=_Face(g,0,-234.95,1)
    _shell(front,rect(75.7,1.438,94.57,4.131),[],1.356,.53,STONE)
    front.pane(85.27,2.622,.042,13.786,2.414,'#293941')
    for j in range(13):
        u=78.795+j*1.056
        front.pane(u,2.667,.062,.983,2.307,
                   ('#46606b','#415567','#475f64')[j%3])
        front.box(u-.515,2.669,.111,.056,2.36,.137,'#4c5d66')
    _doors(front,83.52,DECK,.141,4.246,2.295,4)
    front.awning(87.145,3.863,.14,9.093,.992)
    front.awning(78.569,3.183,.14,2.721,.904)
    f.pane(84.927,5.842,.021,18.35,2.884,'#38545e')
    for j in range(15):
        u=76.418+j*1.214
        f.pane(u,5.84,.041,1.134,2.773,('#4c6571','#405d68')[j%2])
        f.box(u-.597,5.859,.089,.048,2.886,.117,'#869799')
    _doors(f,84.32,4.384,.11,4.739,2.334,4)
    # Close the end cheeks below the soffit and continue the terrace floor.
    g.quad((94.59,1.441,-236.878),(94.59,4.269,-236.878),
           (94.59,4.269,-234.777),(94.59,1.441,-234.777),'#b69a7d')
    g.quad((E,0,-238.936),(E,7.385,-238.936),
           (E,7.385,-236.877),(E,0,-236.877),'#cdb99b')
    g.quad((94.678,.106,-238.954),(94.678,.106,-234.732),
           (94.678,1.46,-234.732),(94.678,1.46,-238.954),'#998e81')


def _terrace(g):
    g.begin('hz-north-food-street-terrace')
    a,b=24.16,94.61
    z,Z=-238.789,-233.282
    # Plinth skirt and strip paving. Maintain the steps' open head.
    g.box((a+b)/2,.665,(z+Z)/2,b-a,1.549,Z-z,'#757f89')
    g.tile((a,z,b,Z),DECK,'#d7d4cc')
    g.box((a+b)/2,1.421,Z+.007,b-a-.023,.085,.083,'#aeb7bd')
    for q,w,c in ((-237.817,.647,'#969896'),(-236.621,.208,'#beb8ae'),
                  (-235.535,.698,'#a6a39f'),(-234.438,.524,'#888a8b'),
                  (-233.649,.182,'#b9b7b1')):
        end=56.32 if q<-234.73 else b
        g.tile((a,q-w/2,end,q+w/2),DECK+.009,c)
    for k in np.arange(24.78,b,.941):
        g.flat(k,-234.02 if k>56.21 else -235.779,.012,1.3 if k>56.21 else 4.913,
               DECK+.015,'#b3b1ab')
    for x in (28.036,39.827,51.822,63.70,75.781,87.958):
        g.box(x,1.465,-234.264,.464,.026,.336,'#9b9b98')
        g.border(x,-234.264,.387,.272,1.484,.02,'#c3c1bb')
    _stairs(g,21.33,24.16,-234.424,2.152,.19,DECK,9,False)
    _rail(g,(24.179,DECK,-233.347),(94.49,DECK,-233.347),1.005)
    _rail(g,(24.208,DECK,-235.506),(24.208,DECK,-236.866),.999)
    _rail(g,(94.522,DECK,-233.394),(94.522,DECK,-234.733),1.003)
    for x in np.arange(25.32,94.3,1.311):
        g.box(x,.827,-233.274,.017,1.131,.022,'#64707a')
    for x in (33.89,64.957,90.132):
        g.box(x,.738,-233.25,.028,1.139,.044,'#b8c2bd')


def _spray(g,rng,point,size,tone):
    # Dark core and irregular fans on the outer twigs. Connect every fan
    # to the core to keep the crown intact in the close views.
    x,y,z=point
    sx,sy,sz=size
    g.orb(x,y,z,.81*sx,.826*sy,.83*sz,tone,6,3)
    palette=('#688c42','#78a447','#638c3e','#93ab45','#82a74a','#739a39')
    for k in range(16):
        a=k*2.399963+(.413*rng.random())
        h=(k+.29)/8-1
        r=(1-h*h)**.5
        u=r*cos(a)
        v=r*sin(a)
        rad=rng.uniform(.785,1.42)
        s=(x+.46*sx*u,y+.45*sy*h,z+.46*sz*v)
        d=(x+rad*sx*u,y+rad*sy*h+.06,z+rad*sz*v)
        w=rng.uniform(.069,.141)
        bend=rng.uniform(-.044,.056)
        b=(d[0]-w*sin(a),d[1]+bend,d[2]+w*cos(a))
        c=(d[0]+w*sin(a),d[1]-bend,d[2]-w*cos(a))
        tip=(d[0]+.086*u,d[1]+rng.uniform(-.13,.118),d[2]+.086*v)
        g.raw([s,b,c,tip],[[0,1,2],[1,3,2]],rng.choice(palette))


def _sapling(g):
    """Young tree with a slender, forked crown and three tied stakes."""
    rng=Random(411)
    bark='#735d49'
    trunk=[(0,-.16,0),(.024,1.531,-.03),(-.087,2.629,.051),(.132,3.581,.015),(.06,4.719,-.165)]
    for i,(p,q) in enumerate(zip(trunk,trunk[1:])):
        g.pipe(p,q,.081-.012*i,bark,6)
    g.post(0,0,-.032,.961,.088,'#bec4bf',7)
    g.post(.017,-.027,1.477,1.656,.095,'#835f47',7)
    for a in (0,2.094,4.189):
        g.pipe((.511*cos(a),-.011,.511*sin(a)),(.033*cos(a),1.584,.033*sin(a)),.026,'#655640',5)
    g.post(.02,-.028,1.536,1.622,.102,'#327068',7)
    cols=('#538341','#7f9e3c','#719346','#668f39','#97a84d')
    for j in range(10):
        a=j*2.399963
        r=.538+rng.random()*.571
        x,y,z=(r*cos(a),2.748+j*.205+rng.uniform(-.22,.1),r*sin(a))
        height=1.907+j*.212
        for c,d in zip(trunk,trunk[1:]):
            if c[1]<=height<=d[1]:
                alpha=(height-c[1])/(d[1]-c[1])
                p=tuple(C+(D-C)*alpha for C,D in zip(c,d))
                break
        q=(x,y,z)
        g.pipe(p,q,.031,bark,5)
        for k in (-1,1):
            u=(x+.261*cos(a+.96*k),y+rng.uniform(.5,.91),z+.34*sin(a+1.18*k))
            g.pipe(q,u,.019,bark,4)
            _spray(g,rng,u,(rng.uniform(.245,.434),rng.uniform(.346,.575),
                   rng.uniform(.288,.477)),cols[(j+k)%5])
    _spray(g,rng,(.067,5.144,-.101),(.516,.611,.541),'#77a148')


def _turn():
    return Polygon([(8.244,-232.829),(8.352,-232.18),(8.741,-231.656),
                    (9.387,-231.304),(10.325,-231.103),(14.558,-230.952),
                    (14.558,-233.363),(13.128,-233.363),(13.128,-232.829)])


def _kerb(s):
    # The old, straight road extended 3.26 m under the new canteen apron.
    # Clip only the covered strip of asphalt to the real edges of the
    # terrace, landing, bent corner and pavement. Keep both ends on their
    # original coordinates, elevation and asphalt finish.
    g=s.static
    g.begin('hz-north-food-kerb')
    apron=sh.union_all([_turn(),rect(8.245,-235.,13.169,-232.787),
                       rect(13.077,-235.,21.361,-233.321),
                       rect(21.313,-235.,24.168,-233.31),
                       rect(24.16,-235.,94.606,-233.289),
                       rect(14.53,-233.358,91.858,-230.942)])
    patches=[]
    def clip(m,v,lo,hi,mid):
        mask=((lo[:,0]<94.61)&(hi[:,0]>8.24)&(lo[:,2]<-230.93)&
              (hi[:,2]>-234.23)&(abs(mid[:,1]-.102)<.0001))
        change=np.zeros(len(mask),bool)
        for i in np.flatnonzero(mask):
            face=Polygon(v[i][:,[0,2]])
            if not face.intersects(apron):
                continue
            patch=face.difference(apron)
            if face.area-patch.area<.0001:
                continue
            patches.append(face.area-patch.area)
            change[i]=True
            g.poly(patch,float(mid[i,1]),'road:#7c8383')
        return change
    s.edit({12},clip,'Hangzhou | roadway at dining hall kerb')
    if len(patches)!=1 or not 250<patches[0]<280:
        raise ValueError(('Check dining hall kerb and original asphalt',patches))
    return round(patches[0],3)


def _crossing(s):
    # Six pale stripes immediately east of the dining pavement had been
    # placed at the old paving elevation. Keep the surveyed XZ extents and
    # seat the repeated stripe on the asphalt (y=.102) beneath it.
    def stripe(m,v,lo,hi,mid):
        x,y,z=lo.T
        X,Y,Z=hi.T
        return ((x>91.99)&(X<100.01)&(z>-232.33)&(Z<-225.67)&
                (y>.252)&(Y<.288))
    start=len(s.strip)
    s.edit({20},stripe,'Hangzhou | six markings east of the dining pavement')
    found=sum(r['removed'] for r in s.strip[start:])
    if found!=72:
        raise ValueError(('Check dining hall crossing',found))
    g=s.static
    g.begin('hz-north-food-crossing')
    for i in range(6):
        g.box(96,.105,-232.+i*1.2,8.,.018,.65,'#dadbd4')
    return found


def _street(s):
    g=s.static
    g.begin('hz-north-food-sidewalk')
    # The former pavement beneath this terrace is retained as sub-base.
    # A dark band tracks the court fence, with a pale footway beside it.
    g.box(10.707,.034,-257.72,4.925,.311,49.866,'#c9c8c3')
    g.tile((11.053,-282.623,13.09,-232.816),.2,'#675f5b')
    g.tile((10.935,-282.621,11.04,-232.822),.202,'#999894')
    g.tile((13.005,-282.635,13.101,-232.811),.211,'#e1af37')
    for z in np.arange(-282.221,-232.8,1.26):
        g.flat(9.58,z,2.643,.016,.199,'#a9aba9')
    g.tile((13.151,-282.632,15.166,-279.39),.215,'#c7c4c0')
    g.box(14.08,.061,-281.011,2.112,.273,3.233,'#b7b6b3')
    g.border(10.683,-242.566,4.795,3.312,.222,.083,'#e1ae35')
    for x in (9.214,11.986):
        for z in (-243.569,-242.572,-241.57):
            g.flat(x,z,.227,.095,.227,'#e0ad44')
    # The short stair opens onto a light path. Preserve a pocket of planting
    # between its first riser and the street. Keep the zebra crossing clear.
    g.box(53.194,-.016,-232.15,77.34,.349,2.418,'#bbb7b2')
    g.tile((14.534,-233.326,91.851,-231.02),.193,'walk:#c5c2bb')
    g.box(17.219,.034,-234.39,8.284,.301,2.169,'#c4c4c0')
    g.tile((13.13,-235.453,21.429,-233.318),.2,'walk:#cfcfc9')
    g.poly(_turn(),.191,'walk:#c7c3bd',.295)
    g.tile((13.133,-233.379,14.561,-232.717),.201,'#cbc8c3')
    g.box(53.197,.139,-230.974,77.331,.16,.125,'#d2d1cb')
    g.flat(53.219,-231.247,77.184,.035,.207,'#9d9d99')
    for x in np.arange(15.117,91.84,.879):
        g.flat(x,-232.176,.014,2.206,.203,'#aeaba6')
    for u in (-232.522,-231.684):
        g.flat(53.136,u,77.331,.013,.204,'#aeaba6')
    # The lawn meets the beige walls. Rounded shrubs and the narrow avenue
    # have different scales and planting intervals in the photograph.
    green=sh.union_all([rect(13.173,-279.47,17.423,-265.546),
                        rect(13.173,-261.77,17.419,-236.737),
                        rect(13.173,-236.881,24.14,-235.484)])
    g.poly(green,.197,'lawn:#739542',.319)
    g.poly(rect(21.30,-233.332,24.17,-232.991),.218,'lawn:#769547',.117)
    shr=s.kit('HZ north garden shrub',_shrub)
    tree=s.kit('HZ dining street tree',_sapling)
    row=[(14.992,-277.783),(14.889,-274.682),(14.63,-270.812),
         (15.14,-267.976),(15.15,-251.42),(14.941,-244.85),
         (15.273,-239.335),(18.723,-236.035),(21.765,-236.088)]
    for i,(x,z) in enumerate(row):
        s.place(shr,x,.167,z,2.37*i,[1.04,.96,1.16,1.11][i%4])
    for i,z in enumerate((-259.461,-254.817)):
        s.place(tree,15.22,.19,z,1.34*i,.777)
    for i,x in enumerate((25.91,31.573,37.64,43.812,49.932,56.23,62.16,68.231,74.412,80.43,86.55)):
        z=-231.874
        g.box(x,.169,z,1.026,.103,1.038,'#a5a29d')
        g.flat(x,z,.926,.934,.227,'lawn:#687e47')
        g.border(x,z,1.068,1.08,.234,.083,'#dfded8')
        s.place(tree,x,.224,z,2.4*i,.906+.075*sin(i*2.31))
    for x in (34.897,65.419,89.355):
        s.place('Street standard',x,.191,-231.849,pi/2,.956)
    # Small round-topped light at the corner of the planting strip.
    g.post(14.217,-236.032,.146,2.515,.039,'#a3b2b5')
    g.post(14.217,-236.032,2.473,2.541,.283,'#edf0df',12)
    g.post(14.217,-236.032,2.54,2.583,.202,'#b2bfc3',10)


def build(s):
    if s.key!='hangzhou':
        return []
    counts=_retire(s)
    g=s.static
    g.begin('hz-north-food-folded-bands')
    f=_Face(g,0,S,1)
    holes=_corner(f)
    south=_bands(f)
    west=_west(g)
    _base(g)
    _terrace(g)
    asphalt=_kerb(s)
    counts['crossing']=_crossing(s)
    _street(s)
    s.notes.append(dict(section='Hangzhou | north dining hall and court walk',evidence=FILE,
                        retired=counts,asphaltCutArea=asphalt,cornerApertures=holes,southBays=south,westBays=west,
                        note='按西南侧航拍分别定位上、下两道折线，重做竖片、两侧窗墙、底层凹口、台地和球场旁步道。'))
    rows=[
        ('窗带上下沿的两道折线','fold',[47.8,6.86,-236.38],[35.44,8.51,-211.56],45,1.58,
         '白墙下沿先向上折起，绿边在更东侧才抬高。中段红褐色竖片最长，可以看到后面的多层窗框。'),
        ('方孔和外开窗','corner',[21.978,8.35,-236.151],[14.572,8.553,-225.248],49,1.48,
         '食堂名称左侧散布着大小不等的方孔，两扇较大的窗向外支开。竖片下方的绿边从南墙转到西墙。'),
        ('街边短梯和条纹露台','landing',[25.96,2.151,-235.99],[18.55,3.417,-229.023],52,1.48,
         '从街边小路上短梯，露台沿街向东延伸。西端两处窄凹口之间隔着一道浅色薄墙。'),
        ('球场旁的小路和西侧楼梯','west',[16.95,4.2,-263.312],[8.856,3.132,-255.338],55,1.49,
         '球场东边的小路有一深一浅两条铺地。两边的灌木在台阶处断开，台阶上方是窄而高的窗。'),
        ('沿窗下的台地向东','terrace',[52.83,3.496,-235.44],[39.217,2.965,-234.221],55,1.5,
         '露台铺地上的长条色带与栏杆平行。向东可以看到逐渐升高的白色檐边和下方的浅色台地。')]
    return [dict(id='N-CANTEEN',title=t,code='refine-obs-courthz-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=SRC['url'],sourceTitle=SRC['title'],description=d)
            for t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    b=byid['N-CANTEEN']
    b.update(geometryUpdated=True,
        facade='南面窗带的上沿先抬高，下沿的绿边再向东爬升。楼名旁有成组方孔，红褐色竖片沿西南角转向球场。',
        review='西侧小路靠球场，台阶上方是一道高窗。南侧短梯通向有条纹铺地的露台，靠近转角处有两个窄凹口。',
        work='重建西南角方孔、上下错开的窗带折线、玻璃后的阴影、两处凹口和条纹露台，补球场边小路、绿带和沿街树池。',
        latestChange='按北区食堂航拍分开校正上下折线，重做南侧露台及西侧步道。',
        limits='窗格、竖片间距、露台和花坛按全景估计。西南端凹口与东端台地只表达外观。楼内用途和实际通行情况未核实。')
    b['sourceIds']=list(dict.fromkeys(['HZ.NC','HZ.M',*b['sourceIds']]))
