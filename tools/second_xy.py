"""Photo and ortho registration for Xueyuan student housing.

This module operates on the original V5 housing groups only. It leaves the
shared 13/15 courtyard, the refectories and their paths untouched.
"""
from math import sin, cos, pi
from pathlib import Path
import json
import numpy as np
import td_signs
from shapely.geometry import box as rect
from refine_xy import Face

EVIDENCE = Path(__file__).resolve().parents[1]/'evidence'/'second-xy.json'

# V4 east.py uses a 3.28 m grid, the pre-existing floor count and a .65 m cap.
# These are registration datums for the mesh, not measured building heights.
TOP6, TOP7, TOP4 = 20.33, 23.61, 13.77


def _old_portals(mat, vertices, lo, hi, mid):
    """Retire both sets of overlapping doors: generic dorm blocks and V4 signs."""
    out = np.zeros(len(mid),dtype=bool)
    for x,special,z in ((29.5,18.,-373.),(37.5,39.5,-419.)):
        idx=np.flatnonzero((lo[:,0]>special-14.5)&(hi[:,0]<x+10.1)&
                           (lo[:,2]>z-.148)&(hi[:,2]<z+2.148)&
                           (lo[:,1]>.012)&(hi[:,1]<6.711))
        if not len(idx):
            continue
        t=vertices[idx]-[x,0,z]

        def block(u,y,d,w,h,b):
            v=abs(abs(t-[u,y,d])-[w/2,h/2,b/2])
            return (v<.0015).all(axis=(1,2))

        select=(block(0,1.57,.2,5.9,3.,.21)|
                block(0,3.05,1.,6.75,.23,2.27)|
                block(0,.17,1.,6.9,.22,2.06)|
                block(0,1.49,.34,.1,2.85,.12))
        for sign in (-1,1):
            select|=block(sign*5.9*.49,1.61,1.74,.19,2.95,.23)
        u=special-x
        select|=block(u,3.01,.42,12.63,5.29,.99)|block(u,1.91,1.04,7.12,3.73,.27)
        select|=((abs(t[:,:,2]-1.12)<.0015).all(1)&(abs(t[:,:,0]-u)<1.17).all(1)&
                 (t[:,:,1]>3.37).all(1))
        if z==-373.:
            # Old arched() panels on either side of the 12 sign.
            du=abs(t[:,:,0]-u)
            select|=((du>7.55)&(du<12.45)&(t[:,:,2]>.444)&(t[:,:,2]<.967)&
                     (t[:,:,1]>.37)&(t[:,:,1]<5.549)).all(1)
        else:
            # Short aluminium blades across the old solid block.
            for v in np.arange(-4,4.13,.51):
                select|=block(u+v,2.18,1.2,.11,4.07,.21)
        out[idx]=select
    return out


def _old_vents(mat, vertices, lo, hi, mid):
    # Previously every flat roof received the same central 6.4 x 4 m box.
    # Shape matching here cannot remove the adjoining parapet or wall panels.
    out=np.zeros(len(mid),dtype=bool)
    for x,z,h in ((-195,-12,TOP6),(-131,-54,TOP6),(-131,-137,TOP7),
                  (-225,-169,TOP6),(27,-8,TOP7),(-32.5,-56.5,TOP6),
                  (-32.5,-139,TOP6),(30.5,-177.5,TOP6),(-126,-179,TOP6),
                  (-45.5,-179,TOP6),(-81,-13.5,TOP6),(-129,-97,TOP4),(-32.5,-99.5,TOP4)):
        q=np.flatnonzero((abs(mid[:,0]-x)<3.401)&(abs(mid[:,2]-z)<2.201)&
                         (lo[:,1]>h-.002)&(hi[:,1]<h+1.722))
        if not len(q):
            continue
        t=vertices[q]-[x,h,z]
        box0=abs(abs(t-[0,.81,0])-[3.2,.8,2])<.0015
        box1=abs(abs(t-[0,1.65,0])-[3.325,.065,2.125])<.0015
        out[q]=box0.all(axis=(1,2))|box1.all(axis=(1,2))
    return out


def _chiller(f,u,y,d,w=.871):
    # Only used where individual exterior boxes can be made out in the source.
    f.box(u,y,d,w,.625,.537,'#d5d6ce')
    f.pane(u+w*.27,y,d+.285,.193,.479,'#b8b8b0')
    f.g.pipe(f.p(u-w*.12,y,d+.253),f.p(u-w*.12,y,d+.296),.237,'#7b8889',9)
    for side in (-1,1):
        f.box(u+side*w*.367,y-.357,d-.068,.047,.058,.684,'#797f7c')


def _clear_window(f,u,y,d,w,h,panes=3):
    f.pane(u,y,d,w+.118,h+.11,'#e2e0d5')
    f.pane(u,y,d+.019,w,h,'#425f6d')
    for k in range(1,panes):
        f.pane(u-w*.5+k*w/panes,y,d+.043,.051,h,'#dedfd8')
    f.pane(u,y+h*.193,d+.048,w,.055,'#d7dcd6')


def _short_steps(f,u,d,w,y0,run,count):
    f.box(u,(y0+.115)*.5,(d+.235)*.5,w,y0-.115,d-.235,'#8e8f88')
    for k in range(count):
        y=y0-k*(y0-.176)/count
        q=d+run*(k+.5)
        base=.107-.009*k
        f.box(u,(y-.011+base)/2,q,w+.148*k,y-.011-base,run+.026,'#9c9b95')
        f.box(u,y-.017,q+.033,w+.148*k+.038,.047,run-.021,'#b4b6b0')
        f.pane(u,y-.034,q+run/2+.046,w+.134*k,.029,'#686c6a')


def _twelve_gate(s):
    g=s.static
    g.begin('xy-dorm-12')
    # The previous automatic roadside tree stood directly across the passage.
    # The site builder relocates crown and trunk together to the nearest verge.
    s.protect(rect(14.671,-373.051,25.382,-360.816),'SS112-approach')
    # Retain the V4 landscape.py portal group at x=18. The door and sign sit in
    # its right pair of bays. The independent generic centre door is removed.
    f=Face(g,18,-373,0,1)
    terracotta,cream,beige='#c4987e','#e1dfd1','#caa68e'
    pitch=3.506
    f.box(0,10.587,.052,28.329,20.65,.342,'#c7ac97')
    for sign in (-1,1):
        for u in (2.5*pitch,3.5*pitch):
            a=u*sign
            _clear_window(f,a,1.987,.249,2.838,1.661)
            _clear_window(f,a,5.057,.25,2.872,1.695)
            # Rounded arch, radially mounted keystone and deep reveal.
            for i in range(12):
                t0,t1=i*pi/12,(i+1)*pi/12
                f.beam((a+1.555*cos(t0),4.956+1.486*sin(t0),.635),
                       (a+1.555*cos(t1),4.956+1.486*sin(t1),.635),
                       .903,.205,'#bd9376')
            f.box(a,6.473,1.004,.363,.521,.442,'#e2ceb0')
            f.box(a,3.267,.464,3.331,.283,.54,'#d0b297')
            _chiller(f,a-sign*.92,4.198,.651,.907)
        for u in (3*pitch,4*pitch):
            f.box(sign*u,3.74,.63,.408,6.787,.875,terracotta)
    for u in (-7.046,-3.502,0,3.502,7.046):
        f.box(u,3.775,1.113,.517,6.836,1.869,terracotta)
        f.box(u,.521,1.212,.562,.212,1.781,'#9a806e')
    # Two-storey rectangular opening and stepped stone cornice.
    for y,d,w,h,b,col in ((6.841,1.093,28.22,.361,1.874,beige),
                           (7.113,1.206,28.257,.147,2.113,cream),
                           (7.314,1.123,28.174,.197,1.963,terracotta),
                           (7.491,1.282,14.907,.158,2.312,cream)):
        f.box(0,y,d,w,h,b,col)
    for k in (-1.5,-.5,.5,1.5):
        u=k*pitch
        _clear_window(f,u,5.108,.247,2.818,1.611)
        _chiller(f,u+.61,4.285,.646)
    f.pane(-1.752,2.089,.262,1.648,1.434,'#465256')
    f.pane(-1.752,2.077,.287,.061,1.454,cream)
    f.pane(-1.752,2.396,.287,1.647,.048,cream)
    f.box(pitch,3.588,1.947,6.894,.963,.425,'#e5d7bc')
    td_signs.text(g,'12',f.p(2.18,3.598,2.18),1.117,'#193d6d','south')
    td_signs.text(g,'学生公寓',f.p(4.095,3.749,2.181),2.211,'#263e61','south')
    td_signs.text(g,'STUDENT DORMITORY',f.p(4.095,3.346,2.183),2.139,'#263e61','south')
    for u,col in ((1.59,'#243c38'),(5.134,'#957958')):
        f.box(u,1.623,.308,1.647,2.339,.161,col)
        for dx in (-.805,.805):
            f.box(u+dx,1.65,.416,.064,2.437,.103,'#867b64')
        f.box(u,2.828,.421,1.668,.089,.193,'#94886e')
        f.box(u,1.608,.408,.039,2.207,.064,'#696c5c')
        for dx in (-.111,.111):
            f.box(u+dx,1.478,.48,.034,.456,.062,'#c3bfad')
    # No invented vendor markings on the small red cabinet to the left.
    f.box(-5.254,1.652,.86,1.951,2.402,1.181,'#846055')
    f.pane(-5.254,1.586,1.463,1.723,2.07,'#37454a')
    f.pane(-5.254,2.618,1.472,1.928,.391,'#b64c3e')
    for k in range(5):
        f.pane(-5.254,.845+k*.297,1.481,1.46,.044,'#9eaba7')
    _short_steps(f,.339,2.488,15.548,.501,.31,3)

    # The central two window bays bow towards a shared vertical mullion.
    for sign in (-1,1):
        for u in (0,3.508,7.012):
            if u or sign==1:
                f.box(sign*u,14.039,.941 if u==0 else .539,
                      .469,13.309,1.526 if u==0 else .944,cream)
        for j in range(4):
            y=8.756+j*3.424
            for k in (1.5,2.5,3.5):
                u=sign*k*pitch
                _clear_window(f,u,y,.251,pitch-.649,1.729)
                if j<3:
                    _chiller(f,u-sign*.862,y-.781,.637)
            p=Face(g,18+sign*pitch*.5,-372.234,sign*.328,1)
            p.box(0,y-.086,.046,3.698,3.414,.149,'#c39f8b')
            _clear_window(p,0,y,.131,3.113,1.839)
            p.box(0,y-1.362,.113,3.692,.173,.235,'#ded8ca')
            if j<3:
                _chiller(p,sign*.901,y-.792,.46)
            for dx in (-.422,.422):
                u=dx-sign*.685
                p.pane(u,y-.744,.253,.777,.643,'#9aabb0')
                for tilt in (-1,1):
                    p.beam((u-.371,y-.744-tilt*.314,.29),
                           (u+.371,y-.744+tilt*.314,.29),.026,.034,'#303e4d')
                for dy in (-.312,.312):
                    p.pane(u,y-.744+dy,.312,.782,.048,'#36454e')
    for j in range(4):
        f.box(0,7.611+j*3.424,.327,28.19,.173,.397,cream)



def _sixteen(s):
    g=s.static
    g.begin('xy-dorm-16')
    # West end, facing the walk between the residence groups. The visible
    # pale end face has one stack of six short, paired openings.
    f=Face(g,12,-428.5,-1,0)
    f.box(0,9.92,.23,19.171,19.675,.405,'#c9ced1')
    for k in range(1,15):
        f.pane(-9.513+k*1.359,9.947,.446,.022,19.412,'#9da5a9')
    for k in range(1,12):
        f.pane(0,.19+k*1.624,.448,19.142,.024,'#909a9e')
    for k in range(6):
        y=1.881+3.231*k
        f.pane(.13,y,.47,1.368,1.591,'#a3a9a9')
        f.pane(.13,y,.49,1.266,1.448,'#3f515d')
        f.pane(.13,y,.517,.077,1.439,'#a6adaf')
        f.box(.13,y-.741,.513,1.447,.074,.148,'#cdd2d1')
    td_signs.text(g,'16',f.p(5.683,4.788,.485),1.147,'#224779','west')
    td_signs.text(g,'学生公寓',f.p(7.418,4.527,.488),1.914,'#203e69','west')

    f=Face(g,37.5,-438,0,-1)
    f.box(0,9.845,.229,51.136,19.579,.319,'#c7ced1')
    # Two short end frames, slight setbacks, and a longer middle rhythm.
    for a,b,n in ((-25.46,-15.323,3),(-14.739,14.742,10),(15.331,25.419,3)):
        pitch=(b-a)/n
        f.pane((a+b)/2,9.855,.416,b-a,19.533,'#b5bec4')
        for j in range(n):
            u=a+pitch*(j+.5)
            for i in range(6):
                y=1.851+i*3.237
                f.pane(u,y,.441,pitch*.672,1.894,'#9ca6ab')
                f.pane(u,y,.463,pitch*.626,1.668,'#39576d' if (i+j)%3 else '#416477')
                f.pane(u,y+.582,.49,pitch*.647,.084,'#243a4a')
                f.pane(u-.163*pitch,y,.485,.067,1.678,'#b9c7cd')
                f.box(u,y+.943,.549,pitch*.731,.101,.38,'#d6dada')
        for u in np.linspace(a,b,n+1):
            f.box(u,9.854,.677,.289,19.686,.534,'#87969e')
            f.pane(u,9.869,.964,.179,19.612,'#b0bbbf')
        for y in (3.406,6.67,13.192,19.572):
            f.box((a+b)/2,y,.692,b-a+.062,.155,.414,'#cdd3d2')
    for u in (-15.03,15.033):
        f.box(u,9.871,.917,.703,19.598,.986,'#6c7983')
        f.box(u,19.619,.831,.813,.343,1.239,'#c5d0d3')

    # Aerial view shows two rows of eight small square roof details. Their
    # use and clearance are not legible, so keep these as short, unlabelled caps.
    for z in (-431.946,-425.94):
        for x in np.linspace(15.972,59.127,8):
            g.box(x,19.891,z,.931,.408,.958,'#929d9c')
            g.box(x,20.135,z,.979,.104,1.019,'#69797a')
    for x in (15.7,59.75):
        g.box(x,19.773,-428.38,.047,.129,17.775,'#a0a6a2')
    # At the south door the photo shows the opening at the left of the deep
    # vertical screen. Local x follows the existing 16 sign in landscape.py.
    f=Face(g,39.5,-419,0,1)
    f.box(0,2.923,.297,9.113,5.589,.259,'#bcc3c6')
    f.pane(0,2.145,.459,6.316,3.433,'#252f37')
    for side in (-1,1):
        f.box(side*3.274,2.836,1.174,.373,5.461,1.684,'#cbd0d1')
        f.box(side*3.967,2.813,.683,1.093,5.375,.566,'#bac4c9')
        f.pane(side*3.971,1.491,.975,1.059,.028,'#6f797d')
        _clear_window(f,side*2.063,5.191,.528,1.826,1.811,2)
    for u in (-1.854,-.987,2.537):
        f.box(u,4.782,.594,.054,1.658,.269,'#78888f')
    f.box(0,3.733,1.218,6.75,.369,1.859,'#b7c0c5')
    f.box(0,3.883,2.201,6.899,.315,.184,'#d3d8d9')
    f.box(0,4.762,1.386,1.748,1.514,1.481,'#d2d7d7')
    for u in (-2.232,0,2.232):
        f.box(u,3.552,1.304,.031,.048,1.577,'#687277')
    for u in (-2.488,-.83,.83,2.488):
        f.g.pipe(f.p(u,3.491,1.519),f.p(u,3.556,1.519),.092,'#f4f0db',10)
    for u in np.linspace(-1.267,2.907,21):
        f.box(u,2.029,.827,.079,3.057,.295,'#899297')
        f.pane(u,2.032,.988,.061,3.04,'#b8bdbd')
    for d in np.linspace(1.065,1.937,5):
        f.box(3.046,2.03,d,.234,3.073,.069,'#8b9397')
    f.box(-2.195,1.93,.551,1.627,2.903,.16,'#2a393c')
    for u in (-2.962,-2.458,-1.436):
        f.box(u,1.929,.681,.063,2.901,.172,'#a5adb0')
    for y in (.534,3.264,3.397):
        f.box(-2.202,y,.672,1.631,.067,.154,'#a5a9a8')
    f.box(-1.354,2.097,.866,.084,.232,.143,'#344247')
    f.box(-1.601,1.821,.778,.044,.742,.052,'#cfcdbf')
    td_signs.text(g,'16',f.p(0,4.949,2.151),.748,'#205290','south')
    td_signs.text(g,'学生公寓',f.p(0,4.528,2.153),.897,'#194880','south')
    td_signs.text(g,'STUDENT DORMITORY',f.p(0,4.346,2.152),.796,'#244369','south')
    _short_steps(f,-.669,2.622,4.716,.52,.32,2)
    f.beam((2.387,.449,2.436),(2.387,.197,5.725),1.446,.148,'#b1b5b3')
    for u in (1.676,3.111):
        for i,d in enumerate((2.464,4.113,5.613)):
            y=.51-.122*i
            f.bar((u,y-.054,d),(u,y+.95,d),.029,'#929f9f')
        for lift in (.643,.942):
            f.bar((u,.517+lift,2.396),(u,.249+lift,5.777),.035,'#a6afaf')
        f.bar((u,.892,5.776),(u,1.191,5.776),.034,'#95a09f')


def _hip_u(g,x,X,z,inner,south,left,right,h):
    """A continuous U-shaped hipped roof, with mitred valleys at both turns."""
    y,r=h+.382,h+2.172
    x-=.355
    X+=.355
    z-=.355
    inner+=.355
    south+=.355
    left+=.71
    right+=.71
    a,b=(x,y,z),(X,y,z)
    c,d=(X,y,south),(X-right,y,south)
    e,f=(X-right,y,inner),(x+left,y,inner)
    v,w=(x+left,y,south),(x,y,south)
    i,j=(x+left/2,r,(z+inner)/2),(X-right/2,r,(z+inner)/2)
    m,n=(x+left/2,r,south-2.76),(X-right/2,r,south-2.76)
    g.quad(a,i,j,b,'#bcb9ac')
    g.quad(e,j,i,f,'#d1cdbf')
    g.quad(b,j,n,c,'#c4bfb1')
    g.quad(d,n,j,e,'#bcb8ab')
    g.quad(f,i,m,v,'#c4beb1')
    g.quad(w,m,i,a,'#b3afa2')
    g.raw([c,n,d,v,m,w],[[0,1,2],[3,4,5]],'#d6d1c4')
    for p,q in ((i,j),(j,n),(i,m),(a,i),(b,j),(f,i),(e,j),(w,m),(v,m),(c,n),(d,n)):
        g.beam(p,q,.137,.125,'#dcd8cc')
    for p,q in ((a,b),(b,c),(c,d),(d,e),(e,f),(f,v),(v,w),(w,a)):
        g.beam((p[0],y-.129,p[2]),(q[0],y-.129,q[2]),.244,.29,'#ccc9ba')


def _four_eight(g):
    g.begin('xy-dorm-04')
    _hip_u(g,-230,-161,-186,-176,-162,10,10,TOP6)
    g.begin('xy-dorm-08')
    # The eastern return is visible on all three overhead dates, whereas the
    # former footprint stopped on the straight wall. Retain the west return.
    x,X=52.611,60.978
    z,Z=-171.113,-163.312
    cx,cz=(x+X)/2,(z+Z)/2
    g.box(cx,(TOP6+.065)/2,cz,X-x,TOP6-.065,Z-z,'#c4b8a4')
    for f,span in ((Face(g,cx,Z,0,1),X-x),(Face(g,X,cz,1,0),Z-z),
                   (Face(g,x,cz,-1,0),Z-z)):
        f.box(0,.427,.011,span,.549,.059,'#928d82')
        for k in range(6):
            y=.06+(TOP6-.06)*(k+.54)/6
            for side in (-1,1):
                _clear_window(f,side*1.709,y,.064,2.336,1.938,2)
            if k<5:
                f.box(0,.06+(TOP6-.06)*(k+1)/6,.119,span,.153,.179,'#e6ded0')
    _hip_u(g,0,61,-184,-171,-163.146,13,8.389,TOP6)


def _paired_rectangles(g):
    # Roof projections are not evidence for the function of these structures.
    for n,x,z,near,far in ((9,-126,-179,-136.44,-106.66),(10,-45.5,-179,-54.71,-25.33)):
        g.begin('xy-dorm-'+str(n).zfill(2))
        for u in (near,far):
            g.box(u,TOP6+.765,z-1.665,4.971,1.538,7.67,'#bebeb2')
            g.box(u,TOP6+1.556,z-1.665,5.294,.178,7.909,'#e1e0d6')
            for dx in (-1.283,0,1.283):
                g.flat(u+dx,z-1.665,.027,7.759,TOP6+1.661,'#bbbdb4')
        # Very narrow raised rear rim, clear of the two light rectangles.
        g.box(x,TOP6+.342,z-6.342,46.537,.104,.287,'#cac8bc')


def _three_bays(g):
    # Matching light patches separated by parallel bars on four roofs. Model
    # the visible envelope and leave its mechanical/service function unspecified.
    for n,x,z,h,length in ((3,-130.211,-136.71,TOP7,13.44),
                            (5,27.558,-7.997,TOP7,14.513),
                            (6,-30.458,-56.271,TOP6,13.61),
                            (7,-30.807,-138.933,TOP6,12.811)):
        g.begin('xy-dorm-'+str(n).zfill(2))
        crown=3.113 if n==5 else 2.246
        g.box(x,h+crown/2,z,13.13,crown,length-.115,'#c7c7bd')
        g.box(x,h+crown+.067,z,13.488,.212,length+.139,'#d7d5c9')
        g.box(x,h+crown+.172,z-length*.36,12.893,.103,.216,'#aaa99d')
        if n==5:
            p=Face(g,x,z+length*.5,0,1)
            p.pane(0,h+1.398,.03,9.192,1.259,'#364f5a')
            p.lines(0,9.14,h+.794,h+2.004,.053,7,.075,'#8c989b')
        for side in (-1,1):
            u=x+side*16.978
            g.box(u,h+.729,z+2.896,5.342,1.474,7.116,'#aeb1a8')
            g.box(u,h+1.546,z+2.896,5.659,.194,7.42,'#d9d7c9')
            g.box(u,h+.671,z-3.908,4.903,1.365,4.796,'#9d9e97')
            for j in range(3):
                g.box(u,h+1.398,z-3.91+(j-1)*1.251,4.819,.162,.512,'#d5d3c7')
            for i in range(4):
                a=x+side*(7.416+1.742*i)
                g.box(a,h+.416,z,.588,.826,length-.203,'#b3b3a9')
                g.box(a,h+.886,z,.682,.111,length-.045,'#d3d0c3')
            for dz in (-length*.449,length*.449):
                g.box(x+side*10.056,h+.458,z+dz,7.84,.348,.268,'#a1a69f')
        for u in (-4.391,-2.186,0,2.186,4.391):
            g.flat(x+u,z,.044,length-.04,h+crown+.192,'#b7b7ad')


def _flat_roofs(g):
    # Both dates show plain roofs at 20 and 21. Do not invent a new doorway
    # or a continuous raised housing at the centre of these two blocks.
    for n,x,z,X,Z in ((20,-156,-104,-102,-90),(21,-66,-107,1,-92)):
        g.begin('xy-dorm-'+str(n))
        g.tile((x+.283,z+.284,X-.283,Z-.285),TOP4+.029,'#9a9c91')
        g.border((x+X)/2,(z+Z)/2,X-x-1.089,Z-z-1.069,TOP4+.056,.209,'#babbb1')
        for a in (x+2.401,X-2.476):
            g.flat(a,(z+Z)/2,.094,Z-z-1.151,TOP4+.067,'#818780')


def _sun_roof(g,x,z,w,h,depth):
    """Shallow curved upper cover at the centre of the balcony elevations."""
    def p(t,a,d=0):
        return (x+a*w/2,h+2.431+.84*(1.-(2*t-1)**2)+d,z+.639-depth*t)
    for k in range(10):
        t,b=k/10,(k+1)/10
        g.quad(p(t,-1),p(t,1),p(b,1),p(b,-1),'#d0d1c8')
        g.quad(p(t,1,-.194),p(t,-1,-.194),p(b,-1,-.194),p(b,1,-.194),'#a4a59b')
        for side in (-1,1):
            g.quad(p(t,side,-.194),p(b,side,-.194),p(b,side),p(t,side),'#dddccf')
    for t in (0,1):
        g.quad(p(t,-1,-.194),p(t,1,-.194),p(t,1),p(t,-1),'#dddccf')
    for a in (-.847,-.423,.423,.847):
        for t in (.082,.893):
            x1,y1,z1=p(t,a)
            g.box(x1,(y1+h)/2,z1,.292,y1-h+.021,.322,'#d1d1c6')
    g.box(x,h+.571,z-.491,w*.83,1.167,.238,'#c5c3ba')


def _one_two(g):
    for n,x,z,span in ((1,-195,-3,69.538),(2,-131,-46,63.556)):
        g.begin('xy-dorm-0'+str(n))
        # The two regular groups of small roof caps flank a broader central bay.
        for side in (-1,1):
            for i in range(7):
                u=x+side*(8.924+i*(span/2-11.325)/6)
                for dz in (-8.682,-6.282):
                    g.box(u,TOP6+.313,z+dz,.896,.639,.953,'#9f9d94')
                    g.box(u,TOP6+.679,z+dz,1.049,.147,1.032,'#d2d0c1')
        _sun_roof(g,x,z,13.222,TOP6,8.632)
        g.box(x,TOP6+.887,z-7.743,6.744,1.796,4.038,'#bcbdb0')
        g.box(x,TOP6+1.841,z-7.743,7.011,.204,4.243,'#cdcec3')
        for side in (-1,1):
            u=x+side*18.646
            g.box(u,TOP6+1.038,z-13.413,4.134,2.091,3.43,'#b6b7ab')
            g.box(u,TOP6+2.154,z-13.413,4.341,.217,3.752,'#dddacc')
        if n!=1:
            continue
        f=Face(g,x,z,0,1)
        # The field photographs show open balconies on the two sides of the
        # central double-window bay. Keep the recessed original ground entrance.
        f.box(0,11.79,.78,11.68,16.971,1.712,'#b9b5a8')
        for j in range(5):
            y=5.222+j*3.359
            for side in (-1,1):
                _clear_window(f,side*1.235,y,1.656,1.012,1.655,2)
                _clear_window(f,side*4.173,y,1.66,2.312,1.598,2)
                _chiller(f,side*4.502,y-.847,1.913,.852)
                _chiller(f,side*3.52,y-.847,1.913,.858)
            f.box(0,y-1.634,1.659,11.767,.163,.145,'#d5d2c9')
        for u in (-5.871,-3.11,3.11,5.871):
            f.box(u,11.721,1.579,.282,17.415,.385,'#d8d7cc')
        for side in (-1,1):
            for j in range(5):
                y=3.526+j*3.35
                f.box(side*20.38,y,.823,28.963,.192,1.706,'#d5d2c4')
                for k in range(6):
                    u=side*(8.349+4.755*k)
                    f.box(u-side*2.29,y+1.65,.733,.187,3.284,1.488,'#c7c7bc')
                    f.box(u+side*1.636,y+.564,1.608,1.347,.973,.164,'#cecdbd')
                    for h in (.324,.594,.856,1.102):
                        f.pane(u-side*.752,y+h,1.615,3.097,.046,'#bbbfbb')
                    for dx in (-1.215,.086):
                        f.pane(u+side*dx,y+.65,1.626,.052,1.018,'#a9afae')
            f.box(side*20.383,20.159,.772,28.993,.533,1.781,'#dddcd0')


def _eleven(g):
    g.begin('xy-dorm-11')
    # The 2026 sports photos show silver panels with recessed paired windows
    # and slatted equipment bands on both forward wings. The former staircase
    # position and lettering in the recessed central part are not altered.
    for x in (-127,-34.5):
        f=Face(g,x,-2,0,1)
        width=33.964 if x==-127 else 32.945
        pitch=(width-.638)/5
        f.box(0,11.898,.183,width,16.83,.207,'#bcc4c8')
        for j in range(5):
            u=(j-2)*pitch
            f.pane(u,11.882,.296,1.432,16.243,'#7c8383')
            for k in range(5):
                y=5.223+k*3.345
                for sign in (-1,1):
                    d=u+sign*1.662
                    f.pane(d,y,.298,1.904,1.927,'#909da5')
                    f.pane(d,y,.322,1.759,1.788,'#456276' if (k+j)%2 else '#4a6978')
                    f.pane(d+sign*.174,y,.341,.054,1.777,'#ced4d3')
                    f.pane(d,y+.786,.351,1.763,.089,'#263d47')
                    f.blade(d,y+.941,.249,.537,1.972,'#cdd0c9')
                f.pane(u,y+.082,.319,1.247,1.719,'#717a79')
                for l in range(6):
                    f.pane(u,y-.559+l*.26,.335,1.237,.068,'#afb2a7')
                f.pane(u+pitch*.499,y,.31,.036,3.336,'#9aa3a8')
                f.pane(u,y-1.617,.35,pitch,.034,'#9ca8ad')
        f.box(0,19.941,.26,width+.181,1.014,.547,'#d0d3d0')
        f.box(0,19.421,.339,width+.187,.103,.414,'#6a7679')
        f.lines(0,width,19.513,20.399,.555,23,.028,'#a5aaac')
        for sign in (-1,1):
            f.box(sign*(width*.5-.275),11.859,.239,.522,16.929,.493,'#c3cccc')
    # Across the upper span the tall central glazing returns behind the wing.
    f=Face(g,-80.497,-6,0,1)
    for side in (-1,1):
        u=side*15.382
        f.pane(u,13.182,.199,27.541,13.307,'#c5cdcd')
        for j in range(4):
            y=8.541+j*3.38
            for k in range(7):
                v=u+(k-3)*3.868
                f.pane(v,y,.225,2.739,1.839,'#405e70')
                f.pane(v,y+.013,.257,.066,1.839,'#b5c0c2')
                f.pane(v,y+.674,.266,2.714,.054,'#283c43')
            f.pane(u,y-1.551,.238,27.404,.067,'#929e9f')
        f.box(u,19.895,.195,27.645,.901,.512,'#d0d5d3')
        f.lines(u,27.504,19.459,20.308,.474,18,.029,'#a3adb0')


def _five(g):
    g.begin('xy-dorm-05')
    # The C rooftop photo sees the east end wall and the bands just around
    # the corner; the 2026 track photos show the square upper cap to the west.
    f=Face(g,61,-12.467,1,0)
    f.box(0,11.803,.096,24.947,23.261,.241,'#c6cdd0')
    for u in np.linspace(-11.078,11.078,15):
        f.pane(u,11.864,.243,.027,23.103,'#a1abae')
    for k in range(7):
        y=1.935+k*3.334
        f.pane(0,y-1.513,.259,24.785,.033,'#a3adae')
        f.pane(0,y+.187,.266,24.785,.024,'#abb3b5')
        for u in (-.672,.672):
            f.pane(u,y,.292,.624,1.639,'#395161')
            f.pane(u,y+.378,.304,.648,.05,'#a2adb0')
    f=Face(g,46.878,0,0,1)
    f.box(0,11.831,.217,28.196,23.424,.32,'#c9cecd')
    pitch=5.492
    for k in range(5):
        u=(k-2)*pitch
        f.box(u+2.26,11.847,.664,.506,23.588,.842,'#a0afb3')
        for i in range(7):
            y=1.929+i*3.326
            f.pane(u,y,.413,4.036,2.344,'#263d48')
            f.pane(u,y+.14,.431,3.825,1.831,'#46677b')
            f.pane(u-.439,y+.16,.453,.071,1.834,'#8a9b9e')
            f.pane(u+.714,y+.16,.456,.071,1.834,'#8a9b9e')
            f.box(u,y-1.223,.699,4.265,.891,.849,'#d0d5d4')
            f.pane(u,y-1.182,1.141,.038,.854,'#9eacb1')
            f.pane(u,y+.797,.485,3.806,.06,'#869598')
    for u in (-13.779,13.873):
        f.box(u,11.865,.423,.533,23.411,.667,'#d2d4d2')
    f.box(0,23.167,.531,28.435,.941,1.236,'#cfd5d4')
    f.lines(0,28.18,22.76,23.573,1.182,16,.038,'#9ba6aa')
    # The long pale upper band continues to the west of the roof cap.
    f=Face(g,12.848,0,0,1)
    f.box(0,22.784,.322,39.497,1.557,.79,'#d0d5d4')
    f.lines(0,39.326,22.087,23.523,.741,24,.037,'#b0b5b7')


def _island(s):
    # Keep the original sandstone ring. Its centre was fitted to the surviving
    # vertices in material 8. Both 2022 and 2025 imagery show a wooded centre.
    from site_landscape import rowtree
    g=s.static
    g.begin('xy-dorm-20-21-green')
    x,z=-81.889,-91.2
    g.disk(x,z,12.432,.208,'#758e51',52)
    g.arc(x,z,12.392,.224,.201,'#aba887',n=52)
    s.kit('Way tree',rowtree)
    for j,(dx,dz,scale) in enumerate(((-5.32,-4.29,1.179),(1.228,-4.859,1.233),
                                      (6.427,-.585,1.074),(-.412,1.135,1.48),
                                      (-5.58,2.449,.892),(1.676,6.27,.936))):
        s.place('Way tree',x+dx,.212,z+dz,j*2.1,scale)
    for k in range(22):
        a=2*pi*k/22.0
        r=9.859+.453*sin(4*a)
        g.orb(x+r*cos(a),.668+.115*cos(3*a),z+r*sin(a),1.642,.81,1.586,
              ('#5a793f','#758947','#6f8c4e')[k%3],6,3)


def build(s):
    if s.key!='xueyuan':
        return []
    data=json.loads(EVIDENCE.read_text(encoding='utf-8'))
    s.edit({59},_old_portals,'SS112-116-portal-replacement')
    s.edit({59},_old_vents,'SS-southern-roof-centres')
    _twelve_gate(s)
    _sixteen(s)
    g=s.static
    _four_eight(g)
    s.protect(rect(52.613,-170.946,60.98,-163.311),'SS108-return',2.094)
    _paired_rectangles(g)
    _flat_roofs(g)
    _three_bays(g)
    _one_two(g)
    _eleven(g)
    _five(g)
    _island(s)
    return [dict(id=v['id'],title=v['title'],description=v['description'],
                 url=data['sources'][v['source']]['url'],eye=v['eye'],
                 target=v['target'],fov=v['fov'],code=v['code'])
            for v in data['views']]
