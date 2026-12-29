"""Visible roofs above the 8, 9 and 10 laboratory buildings at Shahe.

Fit the repeated roof lights against the individual roof rectangles. Do
not transfer a pitch from the longer wing to the shorter one.
"""
from sitekit import ROOT, read, np, pi, cos, sin

FILE='evidence/lab-roofs-shahe.json'
REF=read(ROOT/FILE)

MAIN=(-379.14,361.65,-346.19,380.19)
EAST=(-337.702,309.21,-317.072,354.96)
EIGHT=(-280.21,350.131,-249.95,390.18)
TRIM='#d2d0c0'
METAL='steel:#a8acab'


def nine_layout():
    # Exterior frame bounds, including the flashing on all four sides.
    # The 2D positions are read on a local rectification, not a scale
    # extrapolated from the adjacent yards at ground level.
    for name,span,top in [('main',MAIN,15.861),('east',EAST,10.881)]:
        x,z,X,Z=span
        info=REF['survey'][name]
        left,right=info['edgesX']
        cols=[x+(px-left)*(X-x)/(right-left) for px in info['centresX']]
        for r in info['modelZ']:
            for i,u in enumerate(cols):
                w,d=info['opening']
                bounds=[u-w/2-.162,r-d/2-.162,u+w/2+.162,r+d/2+.162]
                assert x+.31<bounds[0]<bounds[2]<X-.31
                assert z+.31<bounds[1]<bounds[3]<Z-.31
                yield name,u,r,w,d,top,bounds


def nine(g):
    # Narrow roof upstands, a glazed strip on the darker half, a second
    # shorter group of paired opaque lights and raised aluminium edge trim.
    for name,x,z,w,d,y,bounds in nine_layout():
        g.box(x,y+.118,z,w+.29,.263,d+.29,'#b9b8aa')
        g.box(x,y+.281,z,w,.154,d,'#879189')
        for sign in (-1,1):
            g.box(x+sign*(w/2+.052),y+.34,z,.124,.228,d+.199,TRIM)
            g.box(x,y+.325,z+sign*(d/2+.064),w+.12,.239,.131,TRIM)
        split=z+d*.107
        for i,(b,B) in enumerate([(z-d/2,split),(split,z+.5*d)]):
            q=y+.392
            g.flat(x,(b+B)/2,w-.036,B-b,q,'skin:#758586' if i==0 else '#b3b5ab')
            for t in (-1,1):
                g.box(x+t*w*.25,q+.036,(b+B)/2,w*.5-.103,.046,B-b-.084,
                      'skin:#6c7d7e' if i==0 else 'skin:#9ba6a5')
            g.box(x,q+.079,(b+B)/2,.065,.115,B-b,'#bdc4c2')
        g.box(x,y+.487,split,w+.103,.111,.09,TRIM)
        g.box(x,y+.478,z+(.25+.107*.5)*d,w,.087,.068,TRIM)
    # Eight slim interruptions are visible between the two rows, running
    # down the axis of the short span on the registered overhead.
    left,right=REF['survey']['main']['edgesX']
    for px in REF['survey']['main']['slitsX']:
        x=MAIN[0]+(px-left)*(MAIN[2]-MAIN[0])/(right-left)
        g.box(x,16.009,370.41,.644,.308,2.583,'#736d64')
        for d in (-1,1):g.box(x+d*.296,16.166,370.41,.05,.072,2.558,'#d2ccc0')
        for z in np.linspace(369.313,371.505,9):
            g.box(x,16.174,z,.511,.071,.082,'#98998d')


def eight(g):
    # Long, shallow lights with external rims and a small central ridge.
    # Six round forms are retained by their outline, without an assigned use.
    y=12.291
    for s,x in ((-1,-272.51),(1,-257.43)):
        for j,z in enumerate((361.5,367.5,373.5,379.5,385.5)):
            w,d=8.83,1.493
            g.box(x,y+.137,z,w+.16,.321,d+.106,'#bdbeb2')
            for side in (-1,1):
                a=z+side*d/2
                g.quad((x-w/2,y+.39,a),(x+w/2,y+.39,a),(x+w/2,y+.56,z),
                       (x-w/2,y+.56,z),'skin:#96a39d')
                g.box(x,y+.34,a,w+.15,.124,.071,TRIM)
                u=x+side*w/2
                g.raw([(u,y+.29,z-.75),(u,y+.29,z+.75),(u,y+.561,z),
                       (u,y+.385,z-.75),(u,y+.385,z+.75)],[[0,2,3],[0,1,2],[1,4,2]],'#b2b1a5')
                for u in np.linspace(x-w/2,x+w/2,7):
                    g.beam((u,y+.409,a),(u,y+.577,z),.051,.044,'#c3c7be')
            g.box(x,y+.58,z,w+.092,.076,.087,'#c2c3bd')
            if j in (1,2,4):
                u=x+s*3.098;Z=z+2.226
                g.post(u,Z,y-.016,y+.443,1.244,'#adb0a5',16)
                g.post(u,Z,y+.434,y+.574,1.322,TRIM,16)
                g.disk(u,Z,1.19,y+.584,'#6e7776',16)
                for i in range(8):
                    a=i*pi/4
                    g.beam((u,y+.61,Z),(u+1.166*cos(a),y+.61,Z+1.166*sin(a)),.041,.045,METAL)
                g.arc(u,Z,1.081,y+.607,.068,'#9caaa5',n=16)
    # The three bars around the smaller court have different parapet
    # returns. Dark inside faces give the low step in the roof an edge.
    for x,z,X,Z,h in ((-282.4,334.,-196.43,350.13,18.61),(-242.42,372.69,-175.26,389.28,18.93),
                        (-219.7,350.15,-208.01,372.67,16.29)):
        for a in (x+.218,X-.218):g.box(a,h+.112,(z+Z)/2,.092,.189,Z-z-.47,'#737a78')
        for b in (z+.215,Z-.215):g.box((x+X)/2,h+.129,b,X-x-.51,.178,.077,'#6c7370')
        for a in np.arange(x+2.86,X-.32,3.126):
            g.flat(a,(z+Z)/2,.018,Z-z-.572,h+.034,'#717777')
        for b in np.arange(z+1.71,Z-.51,2.128):
            g.flat((x+X)/2,b,X-x-.637,.018,h+.042,'#777977')


def folded(g,x,z,X,Z,base,drop):
    # Additional ridge and eight narrow folded joints on each side of
    # the visible light-coloured gables. A darker bottom lip is continuous.
    mid=(x+X)*.5
    g.box(mid,base+drop+.074,(z+Z)*.5,.179,.094,Z-z-.055,'#dce1dc')
    for sign in (-1,1):
        for i in range(1,9):
            f=i/9
            h=base+(1-f)*drop+.019
            g.box(mid+sign*(X-x)*.5*f,h,(z+Z)*.5,.042,.051,Z-z-.052,'#859da8')
        u=mid+sign*((X-x)*.5+.048)
        g.box(u,base-.069,(z+Z)/2,.127,.124,Z-z-.039,'#808c90')
    for v in (z,Z):
        for u in (x,X):
            g.beam((mid,base+drop+.049,v),(u,base+.065,v),.119,.086,TRIM)


def ten_west(g,x,z,X,Z,h):
    # The oblique and winter photo show separate flat trays and a
    # continuous light-coloured lip rather than a uniform pale plane.
    for u in (x+.302,X-.302):
        g.box(u,h+.103,(z+Z)/2,.242,.176,Z-z-.492,'#707777')
        for q in np.arange(z+.53,Z-.394,1.372):
            g.box(u,h+.229,q,.173,.081,.083,'#b1b7b1')
    for v in (z+.292,Z-.292):g.box((x+X)/2,h+.105,v,X-x-.881,.166,.221,'#777b76')
    for i,v in enumerate(np.arange(z+1.311,Z-.4,1.625)):
        g.flat((x+X)/2,v,X-x-.973,.038,h+.038,'#858a85')
    for u in np.linspace(x+.538,X-.536,5):g.flat(u,(z+Z)/2,.032,Z-z-.92,h+.032,'#818481')


def catalog(byid,add,ref,pose):
    b=byid['JK215']
    b['top']=16.431
    b['roof']='南侧高跨的八扇天窗分两排，排间另有八条窄长构件。转向北伸的低翼，可看到另两列、共六扇天窗。东南角有圆弧收边。'
    for num in ('JK214','JK215','JK216'):
        b=byid[num]
        b['limits']+='屋面比对采用 2026 年 1 月影像及较早校方斜拍。边框、接缝和色差为比例复原。'


def build(s):
    if s.key!='shahe':return []
    spans=list(nine_layout())
    s.notes.append(dict(section='Shahe | lab roof registration',evidence=FILE,
                        nineFrames=[dict(wing=n,bounds=b,deck=h) for n,x,z,w,d,h,b in spans]))
    src=REF['sources']['overhead']
    shots=[
     ('JK214','east','8 号实验楼的三面高檐',[-234.74,12.9,364.45],[-307.49,78.51,423.47],46.5,1.41,
      '三面高楼围着院子。较低的西南角有两列窄采光带，和北边的平顶有高差。'),
     ('JK215','south','9 号实验楼的八扇天窗',[-362.616,15.84,370.07],[-370.46,43.2,387.31],48,1.37,
      '南侧的两排各有四扇，短边尽头有完整的屋面余量。两排之间还能看到八条较窄的构件。'),
     ('JK216','west','10 号实验楼的平顶与折坡',[-411,8.24,333.72],[-467.55,60.85,354.45],46,1.53,
      '西侧几段平顶错落，靠内的浅青色轻屋面有连续坡脊，南端另有较低的短翼。')]
    return [dict(id=bid,title=title,code='refine-obs-workshop-'+code,target=t,eye=e,
                 fov=f,aspect=asp,url=src['url'],sourceTitle=src['title'],description=note)
            for bid,code,title,t,e,f,asp,note in shots]
