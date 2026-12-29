"""C8 music hall on the north plaza. Recess the entrance and articulate
the bank, stair, return ramp and paving without inferring an interior.
"""
from collections import Counter
import numpy as np
from sitekit import Geometry, ROOT, read, rect
from second_hz import _Face, _portal, _PORTS, _tilt
from observed_forum import _approach

FILE='evidence/court-hz2.json'
SRC=read(ROOT/FILE)['sources']['gallery']
W,E,C=-71.53,-29.61,-50.57
Z=-192.36
TOP,LOW=1.206,.27
FRONT=-211.50
STEP_W,STEP_E=-56.72,-43.86
WHITE='#e1e4e3'
SILVER='#bcc7ca'
PANEL='#bbc2c4'
METAL='steel:#9cabae'
BLUE='#24589a'
CAP='#c2cbcd'
PALE='#d7d7d3'


def _retire(s):
    start=len(s.strip)
    def pick(m,v,lo,hi,mid):
        x,y,z=lo.T
        X,Y,Z=hi.T
        if m==20:
            return ((x>-80.58)&(X<-20.56)&(z>-216.19)&(Z<-192.35)&
                    (y>-.01)&(Y<1.16))
        if m==70:
            # Three transoms and the thin aluminium profiles. Retain the
            # original glass behind the new mullions, including both returns.
            return ((z>-192.69)&(Z<-192.51)&(x>-80.52)&(X<-20.62)&
                    (y>1.15)&(Y<9.43))
        return ((z>-213.57)&(Z<-192.62)&(x>-80.41)&(X<-71.51)&
                (y>.176)&(Y<7.81))
    s.edit({8,17,18,20,70},pick,'Hangzhou | C8 terrace, sloping lawn and glazing frames')
    counts={str(r['mat']):r['removed'] for r in s.strip[start:]}
    if counts!={'8':4,'17':2,'18':4,'20':72,'70':480}:
        raise ValueError(('C8 apron changed',counts))
    g=s.static
    old=Geometry(s.key)
    _portal(old,*next(p for p in _PORTS if p[0]=='auditorium'))
    undo=Counter((c,t.tobytes())for c,rows in old.parts.items()for t in rows)
    n=sum(old.stats.values())
    # The short straight footpath has a pair of placeholder cheeks. Leave
    # the opposite path, central stair, escalator, flowers and east bank intact.
    temp=Geometry(s.key)
    _approach(temp)
    k=0
    for c,rows in temp.parts.items():
        for t in rows:
            x,y,z=t.min((0,1))
            X,Y,Z1=t.max((0,1))
            if x>=-34.001 and X<-29.6 and z>-219.83 and Z1<-213.74:
                undo[(c,t.tobytes())]+=1
                k+=len(t)
    if k!=26:
        raise ValueError(('C8 east landing changed',k))
    for c in sorted({c for c,t in undo}):
        keep=[]
        for t in g.parts[c]:
            token=(c,t.tobytes())
            if undo[token]:
                undo[token]-=1
            else:
                keep.append(t)
        if keep:
            g.parts[c]=keep
        else:
            g.parts.pop(c,None)
    if sum(undo.values()):
        raise ValueError('Unmatched original C8 portal or path')
    g.stats['hz-detail-auditorium']-=n
    if g.stats['hz-detail-auditorium']!=0:
        raise ValueError('A different C8 doorway occupies the landing')
    del g.stats['hz-detail-auditorium']
    g.stats['hz-forum-north-stairs']-=k
    counts.update(portal=n,landing=k)
    return counts


def _entry(g):
    """Three pairs of glazed leaves and a narrow glazed transom underneath
    a segmented white canopy. Shallow returns keep the old dark backing."""
    f=_Face(g,C,Z,-1)
    y=TOP
    w=5.94
    top=3.885
    for j in range(6):
        u=(j-2.5)*w/6
        f.pane(u,(y+top)/2,.316,.967,top-y,'#587580' if j%2 else '#628090')
        f.pane(u,2.307,.355,.956,.105,BLUE)
        f.pane(u,2.309,.36,.189,.021,'#c5d2d4')
        f.box(u,1.289,.353,.972,.126,.092,'#acb6bb')
        p=u+(.386 if j%2==0 else -.386)
        f.box(p,2.46,.489,.039,1.245,.044,METAL)
        for h in (1.879,3.04):
            f.box(p,h,.409,.038,.048,.162,'#869296')
    for u in np.linspace(-w/2,w/2,7):
        f.box(u,2.554,.395,.081,2.674,.129,'#c4ccce')
        f.box(u,4.163,.372,.064,.477,.094,'#bbc6c7')
    f.box(0,top+.023,.382,w+.121,.091,.16,SILVER)
    f.pane(0,4.166,.291,w+.03,.49,'#64828c')
    f.box(0,1.228,.498,w+.124,.049,.426,'#8b999f')
    for side in (-1,1):
        f.box(side*3.041,2.792,.444,.079,3.158,.442,SILVER)
        f.box(side*3.102,2.803,.585,.057,3.164,.181,WHITE)
    # Name and independent support rails, instead of a large backing sign.
    for text,y,w,h in [('音乐厅',5.432,2.284,.581),('AUDITORIUM',4.866,3.376,.348)]:
        f.text(text,0,y,2.762,w,h,ink='#e3e4dc')
    for y,w in ((4.746,3.424),(4.957,3.406),(5.274,2.303),(5.592,2.292)):
        f.box(0,y,2.673,w,.031,.043,'#687579')
    for u in (-.947,0,.947):
        f.box(u,5.078,2.639,.047,1.113,.059,METAL)
        g.beam(f.point(u,4.582,1.716),f.point(u,5.409,2.636),.037,.038,METAL)
        f.box(u,4.587,1.908,.143,.047,.577,'#8b9699')


def _canopy(g):
    """Metal fascia, individual soffit panels and a light upper skin."""
    a,b=W+.026,E-.026
    n=30
    pitch=(b-a)/n
    g.box(C,4.475,-193.853,b-a,.151,2.596,'#89989d')
    g.box(C,4.489,-195.166,b-a+.024,.165,.074,'#d6dedd')
    g.box(C,4.403,-195.102,b-a+.016,.054,.062,'#a8b1b5')
    for j in range(n):
        u=a+(j+.5)*pitch
        g.flat(u,-193.86,pitch-.021,2.526,4.559,
               ('#c4c5bd','#cacac1','#c7c9c1','#c9c8c0')[j%4])
        g.flat(u,-193.829,pitch-.023,2.453,4.392,'#b0bec2')
        if j%2:
            g.box(u,4.383,-194.284,.244,.038,.091,'#6b7b81')
            g.flat(u,-194.284,.19,.055,4.359,'#e7ded2')
        if j:
            g.box(a+j*pitch,4.387,-193.819,.026,.065,2.455,SILVER)
    for sign in (-1,1):
        g.box(C+sign*(b-a)/2,4.486,-193.894,.044,.186,2.64,CAP)


def _glass(g):
    """Retain the survey backing. Give every light a real frame and sill.
    The reflective colours follow the light/dark split in the reference."""
    f=_Face(g,0,Z,-1)
    step=(E-W)/30
    for j in range(31):
        u=W+j*step
        f.box(u,6.942,.305,.063,4.767,.131,'#b6c4c8')
        if j in (0,30):
            f.box(u,6.949,.36,.103,4.769,.161,'#e1e5e3')
        if j==30:
            continue
        x=u+step/2
        f.pane(x,6.939,.227,step-.024,4.726,('#6d8c94','#65828d','#76939a','#62858b')[j%4])
        # Shallow shadow channels and pale edges of recessed glazing.
        f.box(x,4.646,.288,step-.053,.072,.105,'#90a3a5')
        f.box(x,9.225,.277,step-.052,.061,.088,'#728991')
        f.pane(u+.084,6.93,.254,.073,4.614,'#789699')
        f.pane(x,5.048,.246,step-.154,.624,
               ('#546f70','#5e776e','#637964','#536f71')[j%4])
        f.pane(x,8.91,.243,step-.059,.483,'#547873')
        f.box(x,5.417,.289,step-.066,.048,.103,'#8d9ea4')
    # Window groups stop at the entrance and at the recessed bank of fins.
    for a,b,n in [(W,-66.358,4),(-63.832,C-3.137,7),(C+3.137,E,13)]:
        pitch=(b-a)/n
        for j in range(n):
            u=a+(j+.5)*pitch
            f.pane(u,2.803,.379,pitch-.013,3.196,('#4d6c73','#456773','#56757c')[j%3])
            f.pane(u,2.3,.424,pitch-.066,.105,BLUE)
            for v in (-.254,.254):
                f.pane(u+v,2.304,.433,.133,.019,'#aec8da')
            f.box(u,1.256,.432,pitch-.047,.079,.127,SILVER)
            f.pane(u-pitch/2+.074,2.807,.411,.049,3.115,'#536f77')
            f.box(u,4.317,.425,pitch-.051,.06,.11,'#9bacb0')
        for u in np.linspace(a,b,n+1):
            f.box(u,2.788,.455,.065,3.165,.127,'#aab9bf')
    # The low west grille interrupts the blue line. Parallel metal blades
    # turn around a short cheek. The dark slot closes at the original pane.
    f.pane(-65.095,2.791,.203,2.522,3.183,'#304049')
    for u in (-66.31,-63.881):
        f.box(u,2.788,.612,.056,3.154,.808,SILVER)
    for k in range(21):
        h=1.315+k*.1478
        a,b=-66.276,-63.913
        g.quad(f.point(a,h+.06,.543),f.point(a,h-.042,.764),
               f.point(b,h-.042,.764),f.point(b,h+.06,.543),PANEL)
        f.box(-65.094,h-.042,.765,2.367,.028,.047,'#d0d1ca')
        f.box(-63.895,h-.007,.519,.054,.041,.532,'#a5aeaf')
    # Glass return at the heads of both grass banks.
    for a,b in ((-80.49,W),(E,-20.65)):
        for u in np.linspace(a+.062,b-.062,7):
            f.box(u,8.542,.294,.067,1.581,.115,'#98afb4')
        f.box((a+b)/2,7.859,.269,b-a,.081,.141,SILVER)
    return 30


def _blades(g):
    # Keep the existing stiles and solid end cheeks. Fold the front face
    # into separate lengths at the four visible horizontal shadow breaks.
    f=_Face(g,0,Z,-1)
    levels=(9.824,14.96,20.098,25.236,30.373)
    for i in range(30):
        x=-70.722+i*1.38984
        for k,(a,b) in enumerate(zip(levels,levels[1:])):
            h=b-a-.174
            w=.68 if 3<=i<=25 else .883
            f.box(x,(a+b)/2-.072,1.248,w,h,.109,
                  ('#d7dfe0','#dfe6e6','#dce4e6','#dde4e7')[k])
            f.box(x-w/2+.043,(a+b)/2-.071,1.168,.07,h-.02,.123,'#8f9da6')
            f.box(x+w/2-.036,(a+b)/2-.067,1.166,.071,h-.038,.126,'#b1bec1')
        if i in (7,10,13,16,19,22):
            _tilt(f,x+.696,16.238,.372,.587,1.182,.762)
    return 30


def _wall(g,x,z,Z,h,H,bottom=.118,w=.226,stone=PANEL):
    """Clad sloping retaining wall along z, with short vertical joints."""
    for side in (-1,1):
        u=x+side*w/2
        g.quad((u,bottom,z),(u,h,z),(u,H,Z),(u,bottom,Z),stone)
        for k in np.arange(z+1.272,Z-.031,1.272):
            t=h+(H-h)*(k-z)/(Z-z)
            if t<bottom+.075:
                continue
            v=u+side*.009
            g.quad((v,bottom,k),(v,t-.047,k),(v,t-.047,k+.013),
                   (v,bottom,k+.013),'#899598')
        for y in np.arange(bottom+.604,max(h,H)-.071,.604):
            k=z if y<min(h,H) else z+(Z-z)*(y-h)/(H-h)
            a,b=(k,Z) if H>h else (z,Z+z-k)
            if b-a<.021:
                continue
            v=u+side*.013
            g.quad((v,y,a),(v,y+.014,a),(v,y+.014,b),(v,y,b),'#8b999d')
    for a,y in ((z,h),(Z,H)):
        g.quad((x-w/2,bottom,a),(x-w/2,y,a),
               (x+w/2,y,a),(x+w/2,bottom,a),stone)
    g.quad((x-w/2,h,z),(x-w/2,H,Z),(x+w/2,H,Z),(x+w/2,h,z),WHITE)


def _bank(g):
    """Retain the surveyed high coping. The west bank turns towards the
    stair at the outer corner, as seen from the north canteen panorama."""
    g.begin('hz-music-bank-and-corner')
    a,b=-80.4,W
    z,Z=FRONT,-192.779
    low,high=1.44,7.788
    _wall(g,a+.158,z,Z,low,high,w=.316)
    _wall(g,b-.158,z+.007,Z,low,high,w=.316)
    g.quad((a+.316,low-.046,z),(a+.316,high-.036,Z),
           (b-.316,high-.036,Z),(b-.316,low-.046,z),'lawn:#819a49')
    edge=-216.722
    for x,X,col in ((a,a+.316,WHITE),(a+.316,STEP_W-.304,'lawn:#839d44'),
                    (STEP_W-.304,STEP_W,WHITE)):
        g.quad((x,.48,edge),(x,low,z),(X,low,z),(X,.48,edge),col)
    _wall(g,a+.166,edge+.009,z-.008,.481,low,w=.33)
    _wall(g,STEP_W-.154,edge+.015,z-.01,.484,low,w=.301)
    g.box((a+STEP_W)/2,.29,edge-.062,STEP_W-a-.018,.393,.124,'#b8c0c2')
    # Low wall and cap where the grass runs alongside the front landing.
    g.box((STEP_W+W)/2,1.269,FRONT-.025,STEP_W-W-.04,.296,.149,WHITE)
    g.box((STEP_W+W)/2,.607,FRONT-.007,STEP_W-W-.062,1.071,.123,PANEL)
    for u in (-77.46,-71.667,-69.01):
        g.orb(u,.291,-217.144,.354,.193,.238,'#bcaf78',7,4)


def _court(g):
    g.begin('hz-music-paving-and-stair')
    # Rejoin the original sandstone concourse (1.19) and the side bank.
    # Paving joints are cut back at each crest and at the open ramp head.
    extent=rect(W-.014,FRONT,E-.003,-192.572).union(rect(-39.61,-213.476,E-.003,FRONT))
    g.poly(extent,TOP,'tile:#dadbd8',1.15)
    g.box(-50.57,.57,-207.017,E-W-.042,1.116,8.945,'#a7afb3')
    for x in np.arange(W+.685,E-.033,.685):
        g.poly(extent.intersection(rect(x-.005,-213.46,x+.005,-192.736)),
               TOP+.006,'#b5babc')
    for z in np.arange(-212.93,-192.707,.684):
        g.poly(extent.intersection(rect(W,z-.005,E,z+.005)),TOP+.008,'#b1b7b9')
    for x in (-63.711,-54.761,-46.328,-37.405):
        g.tile((x-.117,FRONT+.084,x+.117,-192.725),TOP+.014,'#6b7278')
    # The entrance steps occupy the middle third. Dark risers alternate
    # with light treads. Close the edge towards each grass slope.
    a,b=STEP_W,STEP_E
    step=.443
    for i in range(6):
        z=FRONT-(6-i)*step
        h=LOW+(TOP-LOW)*i/6
        H=LOW+(TOP-LOW)*(i+1)/6
        g.quad((a,h,z),(b,h,z),(b,H,z),(a,H,z),'#888e91')
        g.tile((a,z,b,z+step),H,'#d4d6d5')
        g.flat((a+b)/2,z+.039,b-a-.064,.038,H+.007,'#91989c')
        for x in (a,b):
            g.quad((x,.095,z),(x,H,z),(x,H,z+step),(x,.095,z+step),PANEL)
        for x in np.linspace(a,b,11)[1:-1]:
            g.flat(x,z+step/2,.015,step-.038,H+.01,'#adb1b2')
    for j in range(6):
        z=FRONT-2.658-(j+.5)*1.612
        for i in range(9):
            w=(b-a)/9
            g.flat(a+w*(i+.5),z,w-.021,1.588,.278,
                   ('#baa292','#b6a396','#c1ad9d','#b99f88')[(j*5+i*3)%4])
    g.box((a+b)/2,.089,-219.018,b-a,.362,9.72,'#c1ab96')
    # Light side strips meet the curb on the north cross street.
    g.quad((a,.104,-224.21),(a,LOW,-223.878),(b,LOW,-223.878),
           (b,.104,-224.21),'#c2b8ac')
    for x in (a+.083,b-.083):
        g.flat(x,-219.03,.146,9.689,.286,'#d3d5cc')


def _cheek(g,x,X,z,y,Y,w=.224):
    """Capped wall parallel to x. Both faces are divided into stone slabs."""
    for side in (-1,1):
        v=z+side*w/2
        g.quad((x,.136,v),(X,.136,v),(X,Y,v),(x,y,v),PANEL)
        for k in np.arange(x+.996,X-.038,.996):
            t=y+(Y-y)*(k-x)/(X-x)
            g.quad((k,.267,v+side*.008),(k,t-.02,v+side*.008),
                   (k+.014,t-.02,v+side*.008),(k+.014,.267,v+side*.008),'#949da5')
        for h in np.arange(.719,min(y,Y)-.034,.473):
            q=v+side*.014
            g.quad((x,h,q),(X,h,q),(X,h+.014,q),(x,h+.014,q),'#959ca3')
    for u,h in ((x,y),(X,Y)):
        g.quad((u,.131,z-w/2),(u,.131,z+w/2),(u,h,z+w/2),(u,h,z-w/2),PANEL)
    g.quad((x,y,z-w/2),(X,Y,z-w/2),(X,Y,z+w/2),(x,y,z+w/2),WHITE)


def _ramp(g):
    g.begin('hz-music-turnback')
    # Low north opening, west return, then east to the threshold level.
    # A single return connects continuous floor planes at both ends.
    x0,x1,x2,x3=-39.43,-37.56,-31.77,-29.804
    z0,z1,z2=-217.894,-215.644,-213.46
    mid=(TOP+LOW)/2
    g.box((x0+x1)/2,.393,(z0+z2)/2,x1-x0,.69,z2-z0,'#babfc2')
    g.tile((x2,z0,x3,z1),LOW,'#b8bcb8')
    g.tile((x2,-219.804,x3,z0),LOW,'#c8c5bb')
    g.tile((x2,z1,x3,z2-.016),TOP,PALE)
    g.box((x2+x3)/2,.517,(z1+z2)/2,x3-x2,1.095,z2-z1,'#a9b1b5')
    for z,Z,h in ((z0,z1,LOW),(z1,z2,TOP)):
        g.quad((x1,mid,z),(x2,h,z),(x2,h,Z),(x1,mid,Z),'#c0c4c7')
        for i in range(1,8):
            u=x1+(x2-x1)*i/8
            y=mid+(h-mid)*i/8
            g.flat(u,(z+Z)/2,.014,Z-z-.29,y+.011,'#9ba2a6')
    _cheek(g,x0-.108,x2+.049,z0,1.672,1.549,.218)
    _cheek(g,x1+.011,x3-.046,z1,1.652,2.067,.188)
    _cheek(g,x0-.121,x2-.042,z2,2.146,2.104,.221)
    _wall(g,x0-.073,z0+.012,z2-.022,1.672,2.144,.137,.202)
    _wall(g,x2-.035,-219.829,z0-.014,.975,1.549,.146,.213)
    _wall(g,x3+.054,-219.834,z2-.046,.966,2.095,.141,.192)
    # The visible handrails track the ramp, independent of the sloping caps.
    for z,h,direction in ((z0+.165,LOW,-1),(z2-.157,TOP,1)):
        g.pipe((x1-.578,mid+.733,z),(x1,mid+.733,z),.027,METAL,7)
        g.pipe((x1,mid+.733,z),(x2,h+.733,z),.027,METAL,7)
        for j in range(5):
            u=x1+(x2-x1)*j/4
            y=mid+(h-mid)*j/4
            g.pipe((u,y+.731,z),(u,y+.659,z+direction*.097),.021,METAL,6)
    # Folded turf flanks the ramp. Splay the cap into the stair cheek.
    a,b=STEP_E,-39.59
    edge=-219.794
    _wall(g,a+.12,edge,FRONT-.019,.532,1.516,.11,.243)
    _wall(g,b-.127,edge+.013,FRONT-.017,.526,1.505,.102,.246)
    u,U=a+.233,b-.248
    g.quad((u,.468,edge),(u,1.442,FRONT),(U,1.442,FRONT),(U,.468,edge),
           'lawn:#789346')
    g.box((a+b)/2,.306,edge-.053,b-a-.035,.434,.101,'#b2b9bb')
    g.box((a+b)/2,1.327,FRONT-.056,b-a-.047,.319,.123,WHITE)
    # A narrow triangular verge between ramp cheek and parapet.
    g.tile((-39.59,-219.798,-31.902,-218.018),.345,'lawn:#759042')
    g.box(-35.73,.298,-219.813,7.606,.242,.126,'#adbac1')
    g.box(-35.721,.427,-219.815,7.642,.044,.172,'#d6dcd9')


def _ground(s):
    g=s.static
    g.begin('hz-music-road-edge')
    # A T junction in the pedestrian path. Neither landing is inferred
    # to enter the building. The path ends on the existing forum walk.
    g.box(-38.93,.065,-220.987,9.95,.409,2.374,'#b39e8b')
    g.tile((-43.824,-222.135,-34.021,-219.83),.279,'#bda594')
    for u in np.arange(-43.55,-34.11,.685):
        g.flat(u,-220.985,.015,2.317,.289,'#a48f80')
    g.flat(-38.943,-222.092,9.752,.099,.29,'#cecbc1')
    # Keep the original street lamps. Walkway, low grass, and planting
    # wells follow the photo. Avoid blocking the foot of the main stair.
    g.box(-69.006,.041,-223.136,24.568,.376,2.033,'#c7c4bb')
    g.box(-38.842,.074,-223.116,9.672,.381,1.974,'#c4bbae')
    g.tile((-81.231,-224.098,-56.757,-222.184),.236,'#bec0bb')
    for u in np.arange(-80.819,-56.819,.731):
        g.flat(u,-223.134,.014,1.915,.251,'#9d9f9d')
    g.flat(-69.061,-224.032,24.37,.111,.254,'#e1dfd7')
    for i,x in enumerate((-78.789,-72.173,-65.648,-59.212,-41.513,-35.894)):
        z=-223.277
        g.box(x,.173,z,1.06,.215,1.04,'#a5a29c')
        g.flat(x,z,.929,.926,.289,'lawn:#718b48')
        g.border(x,z,1.027,1.03,.302,.086,'#dad8d2')
        s.place('Way tree',x,.285,z,.44+2.32*i,.643+.031*(i%3))
    g.poly(rect(-81.252,-222.167,STEP_W-.012,-216.78),.197,'lawn:#87a051',.308)
    g.poly(rect(-81.25,-216.822,-80.385,-202.75),.201,'lawn:#83a052',.314)
    for u,v in ((-57.651,-217.414),(-43.295,-219.436)):
        g.post(u,v,.146,.79,.049,'#919f9d')
        g.post(u,v,.784,.843,.079,'#e1e7db')
        g.post(u,v,.839,.874,.083,'#acb7b9')
    # The original curved grass bank had a thin outer apron. Close its heel.
    g.box(-25.07,.489,-207.789,8.839,1.086,10.475,'#a6acaf')
    g.box(-25.068,1.081,-207.79,8.786,.092,10.469,'#b5b7b9')


def build(s):
    if s.key!='hangzhou':
        return []
    count=_retire(s)
    g=s.static
    g.begin('hz-music-curtain')
    bays=_glass(g)
    _entry(g)
    _canopy(g)
    g.begin('hz-music-upper-screens')
    fins=_blades(g)
    _bank(g)
    _court(g)
    _ramp(g)
    _ground(s)
    s.notes.append(dict(section='Hangzhou | C8 north music hall',evidence=FILE,
                        retired=count,upperBays=bays,foldedProfiles=fins,
                        floorHeights=[LOW,(TOP+LOW)/2,TOP],risers=6,
                        note='复核门前回转坡道、绿坡折角、窄台阶、墙面竖片、金属格栅和门头。保留中央台阶和檐顶。'))
    views=[
        ('音乐厅北侧全貌','court',[-47.28,4.814,-203.286],[-13.759,19.72,-231.29],49,1.54,
         '从北广场回望，音乐厅前的草坡包住两侧，门前台阶只占中间一段。靠向大台阶的一侧有折返坡道。'),
        ('两道低墙间的折返坡道','turn',[-34.11,1.17,-215.87],[-26.36,6.92,-222.58],46,1.49,
         '沿矮墙向西，坡道在草地边转身，再朝东接到厅前的浅色平台。两道坡面之间隔着一段窄墙。'),
        ('挑檐上的两行字','name',[-50.52,4.196,-194.27],[-56.405,4.941,-201.87],47,1.49,
         '浅色挑檐从门上方经过。中文和英文排成两行，细支架落在檐面上。玻璃门扇和两侧长窗都有一道蓝色横带。'),
        ('西端挑檐和金属格栅','grille',[-64.86,3.57,-192.975],[-59.91,3.416,-201.229],51,1.46,
         '从入口向西，蓝色横带在浅色金属格栅前断开。格栅旁是沿草坡向上收起的侧墙。'),
        ('从临街步道上台阶','steps',[-50.53,2.71,-200.337],[-54.33,2.281,-221.06],49,1.51,
         '从街边的暖色步道向南看，浅色台阶通往深色条带分格的广场。两边低墙的高度随草坡变化。')]
    return [dict(id='C8',title=t,code='refine-obs-courthz2-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=SRC['url'],sourceTitle=SRC['title'],description=d)
            for t,k,p,e,f,a,d in views]


def catalog(byid,add,ref,pose):
    b=byid['C8']
    b.update(geometryUpdated=True,
        facade='音乐厅朝北，入口有一排玻璃门，挑檐上立着两行字。浅色百叶打断了西端的蓝色横带。两道草坡向门前的平台转折。',
        review='正对入口的宽台阶位于临街步道中段。靠大台阶一侧可见折返的露天坡道，西侧草坡沿平台转向门前台阶。',
        work='校正入口门窗和横向挑檐，重建西端金属格栅、厅前台阶和分格铺地，补折返坡道与临街绿带。',
        latestChange='按北区实景重建六扇门、挑檐、转角草坡、前场和折返坡道。',
        limits='台阶数、坡度、幕墙开间与低墙尺寸按全景估计。保留原檐顶和门槛标高。坡道用途、通行条件和室内情况未核实。')
    b['sourceIds']=list(dict.fromkeys(['HZ.C8','HZ.M',*b['sourceIds']]))
