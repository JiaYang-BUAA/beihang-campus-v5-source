"""Xueyuan Road. Swimming hall shell, north light wall and shared outer gallery.
The two doors and the inscription above the lower entry are retained.
Coordinates are local scene metres. Camera evidence is in field-venue2.json.
"""
from collections import Counter
import numpy as np
from shapely.geometry import Polygon, box as rect
from sitekit import ROOT, read, tri, parts
from field_venue import _subset, STEEL, EDGE

FILE='evidence/field-venue2.json'
REF=read(ROOT/FILE)
NORTH=63.909
SOUTH=149.54
WALL=125.936
POSTS=(127.38,130.652,135.538,140.79,145.34)


def _retire(s):
    removed=Counter()
    def old(m,t,a,b,mid):
        if m==0:
            mask=_subset(a,b,88.795,129.605,-.002,3.152,65.296,149.15)
        elif m in (35,39):
            # These materials also occur on other buildings. Limit the test
            # to the bounds enclosing the original roof and glazing.
            mask=_subset(a,b,88.79,129.61,3.15,12.68,65.20,149.35)
        else:
            body=_subset(a,b,88.50,130.30,.115,12.96,63.605,146.683)
            bridge=_subset(a,b,127.51,141.48,3.68,5.47,74.35,83.61)
            mask=body|bridge
        removed[m]+=int(mask.sum())
        return mask
    s.edit({0,35,39,59},old,'PT104 | replace inherited tube and competing mullion grids, move bridge')
    assert removed=={0:12,35:82,39:720,59:1592},removed
    # The short south wall and temporary 12 glass guard sheets were created
    # before this pass, not taken from the immutable GLB.
    g=s.static
    counts={}
    for colour in ('#395562','#637983','#687982','cover:#91afb3'):
        keep=[];n=0
        for p in g.parts[colour]:
            lo=p.min((0,1));hi=p.max((0,1))
            x,y,z=lo;X,Y,Z=hi
            south=x>88.501 and X<129.8 and z>149.193 and Z<149.382 and .31<y<13
            wall=colour!='cover:#91afb3' and south
            rail=(colour=='cover:#91afb3' and 128.33<x<X<140.27 and
                  (abs(z-74.748)<.001 or abs(z-83.348)<.001) and
                  abs(y-4.441)<.001 and abs(Y-5.273)<.001)
            if wall or rail:n+=1
            else:keep.append(p)
        if keep:g.parts[colour]=keep
        else:g.parts.pop(colour)
        counts[colour]=n
    assert list(counts.values())==[1,27,9,12],counts
    return dict(removed)


def _profile():
    def bez(a,b,c,d,n):
        t=np.arange(n)[:,None]/n
        return ((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*d)
    outside=np.vstack([
        bez([88.705,4.402],[88.719,10.262],[94.547,12.777],[106.24,12.777],18),
        bez([106.24,12.777],[114.89,12.777],[122.631,11.301],[128.882,9.194],17),
        [[128.882,9.194],[130.201,8.11],[131.51,7.032],[132.827,5.934]]])
    tangent=np.gradient(outside,axis=0)
    n=np.c_[tangent[:,1],-tangent[:,0]]/np.linalg.norm(tangent,axis=1)[:,None]
    inside=outside+n*.519
    return outside,inside


def _cover(g,p,q):
    g.begin('Natatorium | rolled west end and faceted east eave')
    n=NORTH;a=SOUTH
    def xyz(xy,z):return (xy[0],xy[1],z)
    for j,(u,v) in enumerate(zip(p,p[1:])):
        r,s=q[j:j+2]
        g.quad(xyz(u,n),xyz(u,a),xyz(v,a),xyz(v,n),'#c3c9cb' if j%3 else '#bec7c9')
        g.quad(xyz(r,n),xyz(s,n),xyz(s,a),xyz(r,a),'#858d91')
        for z in (n,a):
            g.quad(xyz(u,z),xyz(v,z),xyz(s,z),xyz(r,z),STEEL)
            # Silver cover plates are laid transversely across the arc.
            bias=-.012 if z==n else .012
            g.quad(xyz(u,z+bias),xyz(u*.978+v*.022,z+bias),
                   xyz(r*.978+s*.022,z+bias),xyz(r,z+bias),'#66747e')
        normal=(u-r)*.028
        g.quad(xyz(u+normal,n+.019),xyz(u+normal,a-.019),
               xyz(u*.983+v*.017+normal,a-.019),xyz(u*.983+v*.017+normal,n+.019),'#a3aeb3')
    for u,v in ((p[0],q[0]),(p[-1],q[-1])):
        g.quad(xyz(u,n),xyz(v,n),xyz(v,a),xyz(u,a),EDGE)
    # Transverse steel brackets visible below the projecting east canopy.
    for j,z in enumerate(np.linspace(64.851,148.933,18)):
        root=125.925
        h=lambda x:float(np.interp(x,q[:,0],q[:,1]))
        for zz in (z-.092,z+.092):
            g.quad((root,h(root)+.054,zz),(128.551,h(128.551)+.052,zz),
                   (128.551,8.408,zz),(root,8.048,zz),'#b5b9bb')
        g.quad((root,8.048,z-.092),(128.551,8.408,z-.092),
               (128.551,8.408,z+.092),(root,8.048,z+.092),'#81878a')
        g.beam((126.147,4.203,z),(127.585,8.754,z),.193,.368,STEEL)
        g.beam((126.319,4.273,z),(127.785,8.732,z),.253,.093,'#d6d6d2')
        g.box(126.182,4.333,z,.375,.322,.478,'#acb1b4')
        # One long vertical joint at each lower level bay division.
        if j<17:
            g.box(WALL+.122,2.223,z,.351,4.329,.298,'#c9c3b5')
        g.beam((128.51,8.451,z),(132.278,5.715,z),.122,.163,STEEL)


def _wall(g,q,north):
    # Continuous end walls share a single non-overlapping grid. Cut all
    # panes and bars against the inner edge of the roof, including the crown.
    g.begin('Natatorium | '+('north curtain and lights'if north else 'south curtain'))
    z=64.187 if north else 149.241
    sign=-1 if north else 1
    low=4.354 if north else .224
    x0=q[0,0]
    area=Polygon([(x0,low),*q.tolist(),(q[-1,0],low)]).intersection(rect(x0,low,WALL+.03,14))
    def sheet(shape,d,c):
        for piece in parts(shape):
            vertices,ids=tri(piece)
            if len(ids):g.raw(np.c_[vertices,np.full(len(vertices),z+sign*d)],ids,c)
    sheet(area,0,'#23394a')
    colours=('pane:#175a83','pane:#2572a4','pane:#175281','pane:#236693')
    xx=np.linspace(x0,WALL+.03,32)
    yy=np.arange(low,13.91,1.281 if north else 1.344)
    for i,(x,X) in enumerate(zip(xx,xx[1:])):
        for j,(y,Y) in enumerate(zip(yy,yy[1:])):
            pane=rect(x+.017,y+.017,X-.017,Y-.017)
            sheet(area.intersection(pane),.032,colours[(i//3+j//2+i//7)%4])
        if i>0:
            top=float(np.interp(x,q[:,0],q[:,1]))
            if top-low>.06:
                g.box(x,(low+top)/2,z+sign*.053,.046,top-low,.069,'#344c5a')
    for y in yy[1:]:
        sheet(area.intersection(rect(x0,y-.026,WALL+.024,y+.026)),.093,'#304451')
    for x in [x0+.021,WALL-.052]:
        top=np.interp(x,q[:,0],q[:,1])
        g.box(x,(low+top)/2,z+sign*.009,.095,top-low,.141,'#75838b')
    if north:
        # The diagonal struts and the two rows of four and two floodlights
        # meet the centre mast of the earlier surveyed entrance platform.
        for k in (-1,1):
            g.beam((109.46,5.77,57.582),(109.46+k*1.194,6.294,57.582),.064,.055,STEEL)
            g.box(109.46+k*3.236,7.525,63.678,6.141,.151,.837,'#c5c1b3')
            for l in (-1,1):
                g.box(109.46+k*3.236+l*3.001,5.948,63.768,.133,3.129,.713,'#afa897')
    else:
        for i,x in enumerate((96.18,118.984)):
            g.box(x,1.792,149.487,3.261,3.158,.271,'#65777c')
            for j in range(4):
                g.box(x+(j-1.5)*.746,1.671,149.661,.698,2.789,.101,'#374d59')
            g.box(x,1.417,149.739,2.996,.073,.079,'#b4c5c3')
            g.box(x,3.411,149.793,3.545,.122,1.114,STEEL)
    if not north:
        g.box((x0+WALL)*.5,.271,z+.01,WALL-x0+.044,.126,.142,EDGE)


def _sides(g,q):
    g.begin('Natatorium | inset east wall and shaded walkway')
    end,south=64.187,149.241
    width=WALL-q[0,0];mid=(q[0,0]+WALL)*.5;length=south-end
    g.box(mid,2.168,(end+south)/2,width,4.335,length-.121,'#bab8b0')
    # The old landing covers only the central width of the end wall.
    g.box(q[0,0]+1.431,3.995,64.188,2.879,.786,.236,'#b3b3ac')
    high=np.interp(WALL,q[:,0],q[:,1])
    g.quad((WALL,4.26,end),(WALL,high,end),(WALL,high,south),(WALL,4.26,south),'pane:#304c5a')
    g.box(WALL+.019,4.094,(end+south)/2,.49,.473,length,'#c4c0b4')
    g.box(WALL+.038,4.423,(end+south)/2,.366,.198,length,'#a4aaa8')
    for y in (5.667,6.916,8.16,9.407):
        if y<high:g.box(WALL+.046,y,(end+south)*.5,.104,.063,length,'#536878')
    g.box(q[0,0]-.08,4.043,(end+south)/2,.424,.661,length+.036,'#aeb1ae')
    for j,(z,Z) in enumerate(zip(np.linspace(64.851,148.933,18),np.linspace(64.851,148.933,18)[1:])):
        d=Z-z;v=(z+Z)*.5
        g.box(WALL+.043,(high+4.315)*.5,z,.139,high-4.315,.087,EDGE)
        for zx in (z+.333*d,z+.666*d):
            g.box(WALL+.038,(high+4.335)*.5,zx,.12,high-4.335,.052,EDGE)
        if j<2:
            # Sheltered lower level entrance seen underneath the bridge.
            g.box(WALL+.021,1.74,v,.118,3.059,3.861,'#455464')
            for u in (-1.752,-.876,0,.876,1.752):
                g.box(WALL+.119,1.718,v+u,.096,3.028,.083,STEEL)
            g.box(WALL+.141,1.339,v,.054,.076,3.507,'#4481a4')
            g.box(WALL+.135,2.868,v,.114,.079,3.604,STEEL)
        else:
            g.box(WALL+.048,2.469,v,.174,1.826,2.453,'#928c84')
            g.box(WALL+.156,2.461,v,.087,1.624,2.284,'pane:#375263')
            for dv in (-.392,.392):g.box(WALL+.238,2.462,v+dv,.101,1.659,.049,STEEL)
            g.box(WALL+.242,1.625,v,.236,.083,2.528,'#9e9e9a')
        # Keep the west strip windows and pilasters on their original rhythm.
        g.box(q[0,0]-.105,2.025,v,.215,4.135,.17,'#b9bcb6')
        g.box(q[0,0]-.011,2.273,v,.111,1.47,d-.026,'pane:#475e72')
        g.box(q[0,0]-.084,3.032,v,.157,.102,d-.036,'#b8bbb9')
        g.box(q[0,0]-.103,1.476,v,.193,.094,d-.036,'#b1b5b2')


def _stairs(g,x,X):
    # Thin nosing over a continuous inclined flight rather than a filled wall.
    width=X-x;c=(x+X)*.5;low=.235;top=4.40
    az=57.115;bz=65.393;count=24
    dy=(top-low)/count;dz=(bz-az)/count
    for i in range(count):
        z=az+dz*i;y=low+(i+1)*dy
        g.box(c,y-dy*.68,z+dz*.5,width,dy*1.36,dz,'#b0aca5')
        g.box(c,y-.029,z-.016,width+.009,.058,.046,'#cecac2')
    for a,b in ((x+.058,X-.058),(x-.015,x+.139),(X-.139,X+.015)):
        # Side boards also mask the ends of the individual treads.
        y1=low-.073;y2=top-.073
        h=.346 if b-a>1 else .595
        colour='#8a9194' if b-a>1 else '#bac1c7'
        for z0 in (a,b):
            g.quad((z0,y1,az),(z0,y2,bz),(z0,y2-h,bz),(z0,y1-h,az),colour)
        g.quad((a,y1-h,az),(a,y2-h,bz),(b,y2-h,bz),(b,y1-h,az),EDGE)
        if b-a<1:
            g.quad((a,y1,az),(a,y2,bz),(b,y2,bz),(b,y1,az),STEEL)
    for m in (x+.095,X-.095):
        for i in [0,4,8,12,16,20,23]:
            z=az+(i+.5)*dz;y=low+(i+1)*dy
            g.post(m,z,y-.127,y+1.002,.036,STEEL,7)
        for h in (.407,.68,1.077):
            g.pipe((m,low+h,az),(m,top+h,bz),.031 if h<1 else .044,STEEL,7)


def _bridge(g):
    g.begin('Pool bridge | through passage and lower lobby')
    # The north plaza stops at z=63. Keep its surface level all the way to
    # the southern edge and leave two clear lanes between the bridge columns.
    for x,X,z,Z in [(WALL,139.2,63,149.236),(139.2,147.412,63,70.8),
                    (89.262,139.2,149.236,152.117)]:
        g.box((x+X)*.5,.065,(z+Z)*.5,X-x,.34,Z-z,'#979695')
    for z in np.arange(75.644,146,2.802):
        g.flat(128.24,z,4.123,.077,.25,'#e3dfce')
    for z in np.arange(76.03,151,4.51):
        g.flat(138.33,z,.118,2.225,.249,'#efe7d8')
    for j in range(8):
        z=72.476+j*2.746
        g.box(139.105,1.941,z,.221,3.441,2.714,'#586467')
        g.box(138.938,1.923,z,.149,3.345,2.491,'pane:#425863')
        for v in (z-.604,z+.604):
            g.box(138.819,1.938,v,.157,3.351,.067,'#9d9f9c')
        g.box(138.799,2.927,z,.186,.097,2.673,'#a7aba6')
        g.box(138.794,1.252,z,.185,.051,2.646,'#b1b4ad')
        g.box(138.715,1.939,z-1.366,.721,3.569,.329,'#c8c3b7')
    g.box(138.694,3.982,82.09,1.093,.699,22.574,'#d1cdc1')

    # The full-height plinth facing the north plaza is interrupted by a line
    # of shaded glass under a pale lintel, bisected by the round piers.
    g.box(143.36,1.692,70.765,7.977,2.931,.096,'#405864')
    g.box(143.357,3.373,70.689,8.15,.619,.374,'#c4beb1')
    g.box(143.35,2.983,70.694,8.123,.115,.326,'#a8aaa7')
    for j in range(10):
        u=139.372+j*.884
        g.box(u,1.611,70.671,.071,2.798,.131,STEEL)
        if j in (0,3,7,9):
            g.box(u,1.959,70.507,.28,3.455,.576,'#b7b3a9')
    g.box(143.355,1.432,70.639,7.974,.053,.093,'#b7bebb')
    for u in (141.475,144.198,146.546):
        g.box(u,3.367,70.443,.193,.121,.189,'#777979')
        g.box(u,3.337,70.34,.149,.066,.047,'#e2e1d4')

    g.begin('Pool bridge | exposed round columns, parapet, split approaches')
    x=125.946;X=147.395;z=65.393;Z=70.8
    g.box((x+X)*.5,4.037,(z+Z)*.5,X-x,.726,Z-z,'#b6b5b1')
    g.box((x+X)*.5,4.12,z-.041,X-x,.569,.127,'#c5c5c1')
    g.box((x+X)*.5,3.743,z-.015,X-x,.103,.085,'#878b8e')
    # Return around the top of the older west steps, without overlapping
    # their original top paving.
    g.box(126.676,4.175,65.368,1.43,.378,.05,'#afafaa')
    for k in range(1,22):
        g.box(x+(X-x)*k/22,4.12,z-.107,.017,.532,.013,'#898b8b')
    for v,row in ((65.86,POSTS),(70.32,POSTS[1:4])):
        for u in row:
            g.post(u,v,.225,3.715,.221,'#a8abae',14)
            g.post(u,v,.207,.479,.263,'#818688',14)
            g.post(u,v,3.528,3.68,.262,'#888e90',14)
    for u,U,v in ((129.497,144.141,z+.145),(126.439,139.094,Z-.126)):
        for px in np.linspace(u,U,1+round((U-u)/1.329)):
            g.post(px,v,4.381,5.469,.036,STEEL,6)
        for h in (4.511,4.729,4.938,5.156,5.454):
            g.box((u+U)*.5,h,v,U-u,.047 if h<5.3 else .081,.057,STEEL)
    _stairs(g,127.215,129.531)
    _stairs(g,144.115,147.376)


def build(s):
    assert s.key=='xueyuan'
    removed=_retire(s)
    g=s.static;p,q=_profile()
    _cover(g,p,q);_sides(g,q)
    _wall(g,q,True);_wall(g,q,False)
    _bridge(g)
    s.notes.append(dict(section='Natatorium | folded canopy and two-venue link',
                        notice='Only exterior shell and passage. Lower doors and north approach kept.',
                        removed=removed,evidence=FILE))
    result=[]
    for code,title,t,e,f,a,key,note in REF['views']:
        src=REF['sources'][key]
        result.append(dict(id='PT104',code='refine-obs-fieldvenue2-'+code,title=title,
                           target=t,eye=e,fov=f,aspect=a,description=note,
                           url=src['url'],sourceTitle=src['title']))
    return result


def catalog(byid,add,ref,pose):
    b=byid['PT104']
    b['facade']='北面是蓝色的弧顶玻璃墙。台阶中间写着“游泳馆”，上面两组门前有六盏投光灯。往东看，步桥连着体育馆。'
    b['roof']='银灰色屋面在西边卷起，到东边折成一段斜檐，下面能看见沿墙排开的支架。'
    b['limits']='端面、灯架、东檐与桥前五根圆柱参考现场照片和校园全景。长边窗格、后排柱、南门和台阶尺度为近似。'
    b['aliases']=list(dict.fromkeys(b.get('aliases',[])+['体育馆游泳馆连桥','学院路游泳馆','游泳馆北门']))
