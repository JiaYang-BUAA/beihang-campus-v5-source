"""Historic eastern block and courtyard profiles, Xueyuan.

The public landscape plan, two orthophoto mosaics and the older oblique photo
agree on the returns at both ends. Preserve the inscription, front elevations
and entrance groups. Exchange the deep stock body and the blind end walls.
"""
from math import pi, sin, cos
import numpy as np
from shapely.geometry import box
from sitekit import ROOT, read
from refine_xy import Face

REC=read(ROOT/'evidence/field-main.json')
C=-279.6
XI,XO=344.48,364.8
NORTH,SOUTH=-343.2,-214.8
STONE='stone:#d9cebb'
DRIP='#c3b9a6'
PIER='stone:#ada99c'
SILL='#cac1ad'
ASH='#bcb5a7'
BACK='#58514a'
PAVILIONS=[(-1,-348.27,-325.79), (1,-233.26,-210.78)]


def _exchange(s):
    # The source static mesh contains all complexes at once. Match the old
    # block and exact x planes of its three parapet boxes at each step.
    before=len(s.strip)
    def strip(mat,t,l,h,c):
        inside=(l[:,2]>-343.396)&(h[:,2]<-214.637)
        if mat in (0,1):
            return inside&(l[:,0]>331.045)&(h[:,0]<364.891)
        lamps=(l[:,0]>372.2)&(h[:,0]<374.51)&(l[:,1]>.30)&(h[:,1]<8.551)&(abs(abs(c[:,2]-C)-21.71)<1.12)
        scale=np.zeros(len(t),bool)
        for a,b in [(330.95,331.21),(331.15,364.85),(331.27,364.73)]:
            scale|=np.all((abs(t[:,:,0]-a)<.001)|(abs(t[:,:,0]-b)<.001),axis=1)
        top=inside&scale&(l[:,1]>21.43)&(h[:,1]<26.01)
        return lamps|top
    s.edit({0,1,59},strip,'Old Main | three depths, roof returns and lights')
    counts={k:sum(q['removed'] for q in s.strip[before:] if q['mat']==k) for k in (0,1,59)}
    assert counts=={0:844,1:2568,59:1920},counts
    return counts


def _light(f,u,y,index,w=2.047,h=2.162,wide=False):
    # A dark box, a sill with a drip edge, a blue transom and three
    # separately recessed panes. All elevations are modelled on both axes.
    d=.054
    f.box(u,y,d,w+.182,h+.207,.153,'#887e71')
    f.box(u,y,.14,w+.07,h+.105,.065,'#3a3b39')
    lo=y-h/2
    f.pane(u,y+.335*h,.183,w-.066,.286*h,'pane:'+('#466989','#405d77','#3e6581')[index%3])
    f.pane(u,y+.164*h,.197,w+.01,.065,'#4f514f')
    for j in (-1,0,1):
        glass=('#264151','#233846','#2d4c60','#39586c')[(index+j)%4]
        f.pane(u+j*w*.337,y-.167*h,.187,w*(.27 if j else .37),.618*h,'pane:'+glass)
    for sign in (-1,1):
        f.pane(u+.192*w*sign,y-.17*h,.204,.035,h*.621,'#7b7468')
        f.box(u+sign*(w*.5+.076),y,.157,.113,h+.148,.202,DRIP)
    f.box(u,lo-.075,.163,w+.329,.134,.38,SILL)
    f.pane(u,lo-.118,.362,w+.27,.026,'#9a9589')
    if wide:
        f.box(u,y+h*.5+.093,.14,w+.299,.142,.266,'#d6cdbc')
        for sign in (-1,1):
            f.pane(u+sign*.288*w,y+h*.338,.209,.033,.28*h,'#675f52')


def _coursing(f,a,b,openings,d=.297,h=4.495):
    # The cladding courses return into the reveals. Intersect each row
    # with the piers only, so joints never cross the glass.
    def bands(y):
        x=a
        for m,span in sorted(openings):
            if 1.215<y<3.782:
                if m-span>x:yield x,m-span
                x=max(x,m+span)
        if b>x:yield x,b
    for i,y in enumerate([.506,1.026,1.375,1.772,2.179,2.59,2.985,3.391,3.787,4.19]):
        if y>h:continue
        top=min(y+.397,h)
        for l,r in bands(y):
            f.pane((l+r)/2,y,d,r-l,.019,'#a59c8e')
        for l,r in bands(y+.16):
            if y<1.2:continue
            for x in np.arange(a+.68+(i%2)*.537,b-.06,1.079):
                if l+.052<x<r-.052:
                    f.pane(x,(y+top)*.5,d+.004,.018,top-y-.019,'#aaa192')


def _base(f,width):
    f.box(0,2.323,.025,width,4.271,.048,STONE)
    f.box(0,.617,.079,width,.935,.108,'#bbb2a3')
    f.box(0,4.412,.121,width+.027,.221,.266,'#d8cfbe')
    f.box(0,4.61,.14,width+.057,.164,.344,'#c3b69e')


def _row(f,width,centres,levels,top,skip=None,shared=False):
    a,b=-width/2,width/2
    def enabled(j,u):return not skip or not skip(j,u)
    if not shared:_base(f,width)
    spans=[(u,1.192 if enabled(0,u) else 2.458)for u in centres]
    _coursing(f,a,b,spans,.145)
    for j,y in enumerate(levels):
        for k,u in enumerate(centres):
            if enabled(j,u):
                _light(f,u,y,k+3*j,wide=True)
        if j and j<len(levels)-1:
            f.pane(0,y+1.975,.013,width,.033,'#b4aa9b')
    for y,dep,h,col in [(top-.72,.268,.22,DRIP),(top-.46,.425,.24,'#e2d9c5'),
                        (top-.264,.738,.168,'#635245'),(top-.09,.852,.129,'#d5ccb6')]:
        f.box(0,y,dep*.5-.016,width+dep*.93,h,dep,col)
    for u in np.arange(a+.077,b-.05,.336):
        f.pane(u,top-.256,.73,.149,.153,'#b99b65')


def _roof(g,x0,x1,z0,z1,top,turn=0,packs=(),color='#84a596'):
    # Low standing seams and white upstands match the broad green fields
    # seen in both dates. Do not infer a rooftop plant type from a shadow.
    x,z=(x0+x1)/2,(z0+z1)/2
    w,h=x1-x0,z1-z0
    g.box(x,top+.043,z,w,.165,h,color)
    for side in (-1,1):
        g.box(x+side*(w/2-.171),top+.181,z,.343,.394,h,'#c2bbab')
        g.box(x+side*(w/2-.171),top+.396,z,.413,.091,h+.083,'#ddd5bf')
        g.box(x,top+.222,z+side*(h/2-.136),w-.689,.446,.278,'#dbd4c2')
    if turn:
        for xx in np.arange(x0+.915,x1-.51,1.241):
            g.flat(xx,z,.039,h-.639,top+.138,'#779589')
    else:
        for zz in np.arange(z0+.938,z1-.571,1.482):
            g.flat(x,zz,w-.709,.039,top+.139,'#76968a')
    for a,b,l,d,p in packs:
        g.box(a,top+.091+p/2,b,l,p,d,'#b1b4a6')
        g.box(a,top+p+.156,b,l+.257,.149,d+.248,'#c8c5b7')
        for xx in np.arange(a-l*.5+.421,a+l*.5,.673):
            g.flat(xx,b,.025,d+.221,top+p+.235,'#aaafa4')


def _link(g,n):
    # The teaching passage lands on the old wing. Keep the surveyed doors
    # of closing_xy and the over-street bridge exactly at their own x and z.
    n0,n1=(NORTH,-319.2) if n<0 else (-240.,SOUTH)
    x0,x1=331.166,XI+.017
    x,z=(x0+x1)/2,(n0+n1)/2
    g.box(x,8.752,z,x1-x0,17.494,n1-n0,'stone:#c1baa9')
    for outward in (-1,1):
        face=Face(g,x,n0 if outward<0 else n1,0,outward)
        _row(face,x1-x0,[-4.23,0,4.23],[2.412,6.68,11.04,15.37],17.526,
             (lambda j,u:abs(u)<.5 and j<2) if outward==n else None)
    _roof(g,x0,x1,n0+.052,n1-.046,17.519,1)
    # The upper glazing is inset behind the first two rails of the bridge.
    f=Face(g,337.8,n0 if n<0 else n1,0,n)
    f.box(0,6.366,.061,3.36,2.741,.103,'pane:#334751')
    for a in (-1.181,0,1.181):
        f.pane(a,6.439,.144,.097,2.583,'#a7a599')


def _middle(g):
    # Thin neck seen on the published plan between Main M and the main.
    x,w=337.724,13.526
    g.box(x,9.858,C,w,19.689,9.174,'stone:#b5ae9e')
    _roof(g,x-w*.5,x+w*.5,C-4.587,C+4.587,19.732,1,color='#b2b5aa')
    for n in (-1,1):
        f=Face(g,x,C+n*4.587,0,n)
        _row(f,w,(-4.361,0,4.361),[2.381,6.101,9.821,13.541,17.261],19.725)


def _bodies(g):
    g.begin('Main Building | three courtyard elevations and two bridge returns')
    _base(Face(g,XI,(NORTH+SOUTH)/2,-1,0),SOUTH-NORTH)
    for i,(a,b,top) in enumerate([(NORTH,C-21.76,21.5),(C-21.76,C+21.76,25.5),(C+21.76,SOUTH,21.5)]):
        # The original dressed east facade remains at x=364.80.
        x,z=(XI+XO)/2,(a+b)/2
        g.box(x,top/2,z,XO-XI,top,b-a,'stone:#c6beac')
        wall=Face(g,XI,z,-1,0)
        floors=[2.54+j*(3.882 if i==1 else 3.805)for j in range(6 if i==1 else 5)]
        if i==1:
            openings=[k*3.805 for k in range(-5,6)]
            omit=lambda j,u:abs(u)<5.4 and j<5
            packs=[(346.43,C-9.24,2.589,2.326,.84),(346.41,C+7.734,2.082,2.114,.72)]
        else:
            openings=list(np.linspace(a+1.96,b-1.96,10)-z)
            omit=lambda j,u:(z+u<-318.35 if i==0 else z+u>-240.84)and j<4
            packs=[(346.561,-313.431,2.821,6.772,.682)]if i==0 else [(346.611,-247.465,2.451,6.378,.675)]
        _row(wall,b-a,openings,floors,top,omit,shared=True)
        _roof(g,XI,XO-.22,a,b,top,0,packs)
    for side,end in ((-1,NORTH),(1,SOUTH)):
        out=Face(g,(XI+XO)/2,end,0,side)
        _row(out,XO-XI,[-7.916,-3.961,0,3.961,7.916],[2.54+j*3.805 for j in range(5)],
             21.5,lambda j,u:j<3 and u*side>-.32)
        _link(g,side)
    _middle(g)


def _pavilion(s,side,a,b):
    # At each eastern end a lower pavilion projects beyond the five-floor
    # facade. Five front bays and three floors are visible in the archive.
    g=s.static
    x0,x1=355.53,371.07
    h=13.182
    w=x1-x0
    x,z=(x1+x0)/2,(a+b)/2
    g.begin('Old Main | lower east pavilion '+str(side))
    s.protect(box(x0,a,x1,b),'East pavilion '+str(side),1.13)
    g.box(x,h*.5,z,w,h,b-a,'stone:#aeaea4')
    floor=[2.578,6.526,10.474]
    front=Face(g,x1,z,1,0)
    _row(front,b-a,[-7.896,-3.948,0,3.948,7.896],floor,h)
    for k in (-1,1):
        out=Face(g,x,a if k<0 else b,0,k)
        # Only the two outer returns are exposed on the recessed garden side.
        _row(out,w,[-5.592,-1.864,1.864,5.592],floor,h,
             lambda j,u:k!=side and (x+u*k<XO+1.32))
    back=Face(g,x0,z,-1,0)
    corner=(a+NORTH)*.5 if side<0 else (b+SOUTH)*.5
    for j,y in enumerate(floor):
        _light(back,corner-z,y,j,w=1.863,wide=True)
    for u in (-9.889,-5.921,-1.974,1.974,5.921,9.889):
        front.box(u,8.5,.068,.311,7.638,.103,'#b6b3a7')
    for y in (6.338,8.44,10.293,12.061):
        front.pane(0,y,.069,b-a,.016,'#9e9d8f')
    for k in (-1,1):
        u=k*((b-a)/2-.242)
        front.box(u,6.518,.146,.38,11.91,.235,'#b3aea1')
        front.box(u,2.344,.249,.411,4.356,.156,STONE)
    _roof(g,x0-.033,x1+.043,a-.077,b+.082,h,1,color='#749b8e')


def _dress(g):
    g.begin('Old Main | broken-bond base and historic wing spandrels')
    # There are ten bays in each of the existing secondary elevations.
    # Preserve the underlying opening centres, the return walls and their
    # overlights. Do not extend a scored course onto the window surface.
    for a,b in ((NORTH,C-21.76),(C+21.76,SOUTH)):
        z=(a+b)/2
        f=Face(g,XO,z,1,0)
        centres=np.linspace(a+1.9,b-1.9,10)-z
        pitch=centres[1]-centres[0]
        for j,u in enumerate(centres):
            if z-u<-325.79 or z-u>-233.26:continue
            for sign in (-1,1):
                # One shared side on adjacent bays avoids stacking dividers.
                if sign==-1 and j>0:continue
                v=u+sign*(pitch/2 if (j not in (0,9) or sign*u<0) else 1.59)
                f.box(v,10.173,.214,1.317,11.271,.373,'stone:#a8a698')
                f.pane(v,10.145,.417,1.252,11.15,'stone:#b1ada2')
                for q in (-1,1):
                    f.pane(v+q*.62,10.146,.426,.036,11.178,'#ccc7b4')
                for y in np.arange(4.752,15.77,.618):
                    f.pane(v,y,.434,1.174,.017,'#9e9c91')
            for k in (1,2,3):
                y=4.477+3.805*k
                f.box(u,y,.134,2.134,.979,.093,'stone:#ded8ca')
                for sign in (-1,1):
                    f.pane(u+sign*1.022,y,.19,.015,.896,'#c4bcab')
                for sign in (-1,1):
                    f.box(u+sign*.122,y,.204,.191,.071,.054,'#c5bdaa')
                    f.box(u+sign*.109,y+.064,.219,.186,.077,.058,'#eee5d1')
            v0=max(a-z,u-pitch*.5+.013)
            v1=min(b-z,u+pitch*.5-.013)
            # Scored blocks around the punched ground-floor opening.
            for l,r in [(v0,u-1.174),(u+1.174,v1)]:
                f.box((l+r)/2,2.577,.208,r-l,2.57,.37,STONE)
            for y,ht in ((.828,1.021),(4.14,.657)):
                f.box((v0+v1)*.5,y,.192,v1-v0,ht,.397,STONE)
            _coursing(f,v0,v1,[(u,1.173)],.404)
            f.box(u,1.338,.342,2.383,.127,.349,DRIP)
            f.pane(u,1.324,.535,2.374,.021,'#716c61')
    # Refine the joints of the six stone piers, preserving the vertical
    # tablet on the central southern pier and the raised inscription.
    for z in (-9.805,-6.09,-1.95,1.95,6.09,9.805):
        for y in (2.749,3.491,4.223,4.955,5.687,6.419):
            if abs(z)==1.95 and 3.58<y<5.175:continue
            g.box(371.76 if y>3.18 else 371.822,y,C+z,.016,.019,.93,'#a29481')


def _lantern(g):
    bronze='steel:#544437'
    dark='steel:#362f29'
    gold='#b19867'
    g.box(0,.192,0,.928,.414,.928,'stone:#aaa594')
    for start,end,r,col in [(.388,.453,.356,bronze),(.444,.638,.27,dark),(.63,.758,.235,bronze),
                            (.751,1.48,.189,bronze),(1.47,1.533,.198,gold),(1.52,1.707,.163,bronze),
                            (1.698,7.436,.119,bronze),(6.713,6.86,.183,dark),
                            (6.882,6.93,.158,gold),(7.012,7.287,.198,bronze),
                            (7.315,7.522,.231,dark),(7.436,8.254,.102,bronze)]:
        g.post(0,0,start,end,r,col,12)
    for i in range(8):
        a=i*pi/4
        g.post(.186*cos(a),.186*sin(a),.782,1.47,.021,'#816143',5)
    for i in range(5):
        a=i*pi/2+.47
        u,v=cos(a),sin(a)
        x,z,y=(.764*u,.764*v,7.72)if i<4 else(0,0,8.181)
        if i<4:
            def v3(r,h):return (r*u,h,r*v)
            q=[v3(.086,6.87),v3(.176,7.061),v3(.351,7.276),v3(.61,7.39),v3(.769,7.621)]
            for start,end in zip(q,q[1:]):
                g.pipe(start,end,.061,bronze,7)
            g.pipe(v3(.17,7.31),v3(.741,7.508),.043,gold,6)
            # Curved backs of the leaf-shaped metal cups.
            g.beam(v3(.212,7.417),v3(.557,7.521),.226,.074,bronze)
            g.beam(v3(.557,7.521),v3(.859,7.652),.305,.092,bronze)
            g.beam(v3(.859,7.652),v3(1.062,7.807),.214,.041,'#877860')
        g.post(x,z,y-.176,y-.015,.121,dark,9)
        g.post(x,z,y-.053,y+.043,.179,gold,12)
        g.orb(x,y+.219,z,.209,.279,.209,'#f6f0db',12,6)
        g.post(x,z,y+.475,y+.518,.052,gold,8)


def _cedar(g):
    # Slender dense conifer silhouette flanking the hall. Taper, sparse
    # branch tips and irregular tier edges stay geometric in the GLB too.
    rng=np.random.default_rng(1973)
    g.post(0,0,-.19,6.94,.192,'#615143',8)
    g.post(0,0,6.85,15.817,.117,'#58493d',6)
    tones=['#46663e','#3d5a38','#334e33','#314d3a','#486942','#546c41']
    for j in range(16):
        y=2.248+j*.86
        reach=2.769*(1-(j/17)**1.39)+.087
        for k in range(9):
            a=k*2*pi/9+j*1.44+.071*rng.normal()
            r=reach*rng.uniform(.74,1.107)
            c,d=cos(a),sin(a)
            ty=y+rng.uniform(-.332,.193)
            g.pipe((0,y+.588,0),(.83*r*c,ty,.83*r*d),.036,'#544634',4)
            for sample in range(2):
                a0=a+sample*.133
                f=cos(a0);h=sin(a0)
                m=r*(.71 if sample else .118)
                w=r*(.261 if sample else .343)
                # Each spray is a biconvex tuft, darker on the underside.
                verts=[(m*f,ty+.481,m*h),(m*f-w*h,ty+.017,m*h+w*f),
                       (m*f+w*h,ty+.081,m*h-w*f),
                       (r*f,ty+.164,r*h),(.204*r*f,y+1.341,.204*r*h),
                       (.211*r*f,ty-.274,.211*r*h)]
                g.raw(verts,[(0,1,4),(4,2,0),(1,0,3),(0,2,3)],tones[(j+k+sample*2)%len(tones)])
                g.raw(verts,[(1,5,4),(5,2,4),(3,5,1),(2,5,3)],tones[(j+k)%3])
        g.orb(0,y+.802,0,reach*.524,1.362,reach*.524,'#3b5638',8,4)


def _front(s):
    g=s.static
    g.begin('Main Building | lamps, tree borders and forecourt paving')
    s.kit('Main Building garden standard',_lantern)
    s.kit('Courtyard cedar',_cedar)
    for side in (-1,1):
        x,z=380.964,C+side*21.485
        s.place('Main Building garden standard',x,.021,z)
        s.protect(box(x-.724,z-.724,x+.724,z+.724),'Main Building globe light',.452)
        s.place('Courtyard cedar',369.968,.273,C+side*25.157,.513*side,1.264)
        s.place('Courtyard cedar',376.638,.272,C+side*29.771,1.713*side,1.207)
        s.place('Courtyard cedar',369.812,.273,C+side*37.781,.925*side,1.137)
        # Continue the granite from the stair edge up to the garden.
        center=C+side*16.292
        g.box(391.598,.248,center,27.786,.24,5.917,'stone:#bdb6a9')
        for xx in np.arange(378.176,405.35,.966):
            g.flat(xx,center,.015,5.853,.379,'#a7a193')
        for offset in (-1.962,-.967,.077,1.014,2.0):
            g.flat(391.577,center+offset,27.629,.017,.384,'#aba597')
        for xx in (383.099,390.353,397.739,404.635):
            g.flat(xx,center,.232,5.917,.391,'#837e75')
            for half in (-1,1):
                g.flat(xx,center+half*2.684,.384,.419,.397,'#635f5a')
                g.flat(xx,center+half*2.684,.236,.28,.404,'#dad4c4')
        for j in range(15):
            s.place('Tuft',378.284+.207*sin(.82*j),.292,C+side*(19.99+.347*j),
                    .798*j,1.54+.27*cos(j*.741))
        for j in range(10):
            s.place('Privet',379.151+.799*cos(j*.714),.184,C+side*(20.495+.517*j),.77*j,1.56)
    s.protect(box(377.758,C-19.422,405.443,C+19.422),'Stone square',.37)

def _porch(g,x,z,n):
    # Landings and flights on the court-facing elevation of the transverse
    # block in the published ground plan. No room numbers or access status.
    f=Face(g,x,z,0,n)
    f.box(0,3.211,.176,2.847,3.42,.134,'#4d4a42')
    for j in (-1,1):
        f.pane(.665*j,2.936,.254,1.231,2.505,'pane:#29404a')
        f.pane(.665*j,4.56,.259,1.222,.57,'pane:#3d5866')
        f.box(.097*j,2.928,.316,.041,.611,.085,'#aeafa2')
    f.box(0,.799,1.274,3.712,1.546,2.371,'stone:#a69c88')
    f.box(0,1.587,1.274,3.708,.059,2.394,'stone:#c8c0ad')
    for j in range(8):
        y=1.616-(j+1)*.154
        d=2.661+j*.376
        f.box(0,y/2,d,3.323,y,.388,'stone:#a39d90')
        f.box(0,y-.035,d+.025,3.352,.083,.399,'#d2c9b7')
    for k in (-1,1):
        u=k*1.796
        f.box(u,1.464,1.448,.237,2.1,2.546,'stone:#aaa08d')
        f.box(u,2.515,1.398,.261,.068,2.543,'#cfbfaa')
        f.beam((u,2.52,2.636),(u,1.202,5.6),.254,.103,'#d4c4ac')
        for j in range(8):
            h=2.431-.1646*j
            f.box(u,h/2,2.765+j*.376,.196,h,.382,'stone:#a79e8e')


def _courts(s):
    # The campus plan and the built courtyard views agree on a broad path
    # along the two atria, shaded beds and a short, shallow white shelter.
    from shapely import union_all
    from shapely.geometry import Point
    g=s.static
    rnd=np.random.default_rng(6211)
    for n in (-1,1):
        g.begin('Old Main | courtyard paths and planting '+str(n))
        z=-296.0 if n<0 else -266.0
        mid=-309.353 if n<0 else -252.355
        w=2.954 if n<0 else 2.771
        x1=327.663
        p=[box(274.709,mid-w,x1,mid+w),
           box(x1-.193,mid-w-.479,x1+10.94,mid+w+.374)]
        for x in (299.562,324.312):
            _porch(g,x,z,n)
            l,r=sorted([z+n*5.326,mid])
            p.append(box(x-1.869,l,x+1.867,r))
        # Reach the landings at the inner edges of the north and south arms.
        for x in (294.303,337.763):
            a,b=sorted([mid,-318.84 if n<0 else -240.416])
            p.append(box(x-1.334,a,x+1.334,b))
        edge=union_all(p)
        s.protect(edge,'Main Building courtyard paving',.324)
        g.poly(edge,.227,'walk:#c5c1b5',.301)
        border=edge.difference(edge.buffer(-.13,join_style='mitre'))
        g.poly(border,.24,'#a6a092')
        for x in np.arange(275.75,327.53,1.394):
            g.flat(x,mid,.016,2*w-.356,.239,'#aba398')
        for r in (-1.262,0,1.262):
            g.flat(301.194,mid+r,52.461,.016,.246,'#b3ac9a')
        # South courtyard, outside the transverse block. The exact use of
        # the covered area is not visible in the photographs.
        if n>0:
            left,right=307.15,317.988
            centre=(left+right)/2
            g.box(centre,.16,z+3.09,right-left+.379,.189,4.591,'walk:#a79e90')
            for sx in np.linspace(left+.1,right-.1,5):
                for dz in (1.292,4.884):
                    g.box(sx,1.89,z+dz,.167,3.294,.174,'#d3cfb9')
                    g.box(sx,.392,z+dz,.242,.339,.257,'#b6b09f')
            for dz in (1.295,4.897):
                g.box(centre,3.473,z+dz,right-left+.268,.177,.211,'#dfd8c5')
            for j in range(16):
                g.box(left+.197+.693*j,3.608,z+3.071,.151,.184,4.022,'#dfdacb')
            g.box(centre,3.708,z+3.069,right-left+.483,.113,4.202,'#d7d4cb')
            g.box(centre,3.732,z+5.198,right-left+.582,.217,.086,'#e1dfd5')
        # Offset the rows where paths enter the square. Use instanced models
        # so that extra planting does not multiply transfer size.
        group=[(293.86,mid-n*4.883),(303.431,mid+n*6.39),(311.41,mid+n*5.761),
               (319.148,mid+n*5.938),(325.846,mid+n*5.831),(335.89,mid-n*5.19),
               (340.787,mid+n*.473),(337.897,z+n*2.76)]
        for i,(tx,tz) in enumerate(group):
            if edge.distance(Point(tx,tz))>1.448:
                s.place('Way tree',tx,.061,tz,i*.491,1.069+.286*(i%4))
        for j in range(178):
            tx=rnd.uniform(291,343.2)
            tz=mid+rnd.uniform(3.259,5.948)*(-1 if j%2 else 1)
            if edge.distance(Point(tx,tz))<.471:continue
            if (tx>297 and min(abs(tx-m) for m in (299.562,324.312))<2.158)or(tx<297 and abs(tz-z)<6.534):continue
            if n>0 and 306.57<tx<318.73 and tz<z+5.52:continue
            s.place('Tuft' if j%4 else 'Privet',tx,.073,tz,j*.515,rnd.uniform(1.16,2.59) if j%4 else rnd.uniform(.877,1.52))
        for j in range(7):
            xx=302.817+3.177*j
            g.post(xx,mid+n*(w+.661),.032,.738,.056,'steel:#655c4b',6)
            g.post(xx,mid+n*(w+.661),.703,.785,.085,'#d5cdac',7)


def build(s):
    if s.key!='xueyuan':return []
    counts=_exchange(s)
    _bodies(s.static)
    for args in PAVILIONS:_pavilion(s,*args)
    _dress(s.static)
    _front(s)
    _courts(s)
    s.notes.append(dict(section='Main Building roof steps and courtyards',evidence='evidence/field-main.json',
                        removed={str(k):v for k,v in counts.items()},clearWidth=round(XO-XI,3),
                        easternPavilions=PAVILIONS,lanterns=2))
    shots=[
        ('JK101','front','主楼前广场',[365.,12.963,C],[405.566,2.371,C],59,1.52,
         '正门两侧的常绿树和花瓣形灯托沿广场分列。可对照设计团队公布的改造前后照片。','finished'),
        ('JK101','wreath','枝形庭灯',[380.96,7.581,-301.085],[383.181,5.229,-297.131],41,1.,
         '深色灯杆在上部向外分枝，浅色灯罩下有上卷的叶片形灯托。','finished'),
        ('JK101','roof','主楼群的屋顶',[330.,13.,-279.74],[434.51,112.48,-298.4],53,1.31,
         '主楼沿南北展开。主北、主南两翼之间是主M楼。主楼背后的两个小院留有狭窄的连接段。','finished'),
        ('JK101','band','首层石墙与窗台',[365.,3.126,-307.381],[370.48,1.821,-307.871],63,1.32,
         '浅石材绕首层窗洞分行错缝。二层以上是灰色竖向壁柱和浅色窗间饰板。','finished'),
        ('JK102','pavilion-n','主北东端三层楼',[363.41,9.749,-337.231],[395.053,16.751,-360.711],51,1.45,
         '对照校史照片和总平图，东端低楼有三层窗，朝花园的一面为五开间。','heritage'),
        ('JK104','pavilion-s','主南东端与连廊',[359.757,8.763,-221.63],[386.491,11.742,-185.65],49,1.45,
         '楼体在靠花园的一端向南、向东突出。沿校园中路向西看，可以看到二层连廊。','project'),
        ('JK103','veranda','主M楼院侧小径',[308.,2.724,-258.529],[328.623,2.03,-252.275],55,1.28,
         '从主楼和主南之间的内院看主M楼侧墙。沿步道布置的浅色顶架和成片地被参考中庭建成实拍。','finished'),
        ('JK102','court-n','主北与主楼围出的庭院',[339.,6.95,-306.474],[301.542,18.21,-308.535],60,1.2,
         '从主北内院上方望向主楼，可以看出主楼、主M楼和连接段的宽度差。庭院侧窗数为估计。','finished'),
        ('JK104','court-s','主南内院',[340.68,10.74,-250.138],[315.006,14.265,-255.148],57,1.23,
         '主南内院墙面有成排深窗，靠主M楼处留出转角。窗套深度和窗扇分格按相邻墙面估算。','finished')]
    return [dict(id=i,title=t,code='refine-obs-fieldmain-'+k,target=p,eye=q,fov=f,aspect=a,
                 description=n,url=REC['sources'][src]['url'],sourceTitle=REC['sources'][src]['title'])
            for i,k,t,p,q,f,a,n,src in shots]


def catalog(byid,add,ref,pose):
    def area(x,z,X,Z):
        return {'shell':[[x,z],[X,z],[X,Z],[x,Z]]}
    core=byid['JK101']
    core.update(bounds=[XI,-319.2,377.78,-240.],foot=[area(XI,-319.2,XO,-240.),
                area(331,C-4.587,XI,C+4.587),area(XO,C-10.48,373.314,C+10.48)],
        facade='中央六层，正面每排十一组窗。六根方柱后有三组双扇门，台阶两侧为石栏、针叶树和枝形庭灯。',
        roof='主楼两侧各降一层，靠主北、主南的两端再降至三层。中部通过一段较窄的楼体接主M楼。',
        limits='正面、端部与庭院按总图、校方旧照和竣工实景估绘。屋面颜色受影像影响，院内开窗、树位、灯距与连段尺度为近似。')
    for key,(_,lo,hi) in zip(('JK102','JK104'),PAVILIONS):
        b=byid[key]
        north=key=='JK102'
        z0,z1=(NORTH,-319.2) if north else (-240.,SOUTH)
        b['bounds']=[274.8,min(z0,lo,NORTH if north else -248.019),371.07,max(z1,hi,-313.214 if north else SOUTH)]
        b['foot']=[area(274.8,z0,XO,z1),area(355.53,lo,371.07,hi),
                   area(274.8,z1,289.932,-313.214) if north else area(274.8,-248.019,289.932,z0)]
        b['facade']='东端的三层楼朝静园一侧挑出，正面五开间。侧面连廊下有门，西端另有一处入口。'
        b['roof']='东端小楼与上方五层楼面分开收檐，西端短翼向内院折回。'
        b['limits']='两端三层体量与朝向参考校方老照片、总平及两期影像。侧面窗数、檐饰与门扇尺寸为估绘，出入以现场为准。'
        b['aliases']+=['主北东端'if north else'主南东端']
        # Match the sight line from below the existing mature tree crowns.
        for row in b['near']:
            if len(row)>3 and (row[3] or {}).get('code')=='refine-xy-'+('north'if north else'south')+'-wing-west':
                z=-326.7 if north else -232.5
                row[1:3]=[[274.8,2.109,z],[266.,2.4,z-1.2]]
                row[3].update(fov=54,aspect=1.153)
    # Model footprints include the projecting end blocks. Keep the summed
    # footprint area and plan outline consistent at joined corners.
    from shapely import union_all
    from shapely.geometry import Polygon
    for bid in ('JK101','JK102','JK104'):
        b=byid[bid]
        outline=union_all([Polygon(f['shell']) for f in b['foot']])
        assert outline.geom_type=='Polygon' and not outline.interiors
        b['foot']=[dict(shell=[list(p) for p in list(outline.exterior.coords)[:-1]])]
        b['area']=round(outline.area,2)
