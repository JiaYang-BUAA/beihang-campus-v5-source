"""Hangzhou north residence gallery, D11 east return and D10/D12 court.
See evidence/observed-dorm.json for image keys, alignment and limitations.
"""
from math import pi, sin, cos
import numpy as np
from shapely.geometry import box as rect

VR = 'https://www.720yun.com/vr/b9ejzgwnvv6?s=15110397'
T = -375.29285
WHITE, STONE, JOINT = '#e5e7e4', '#b5c1c7', '#82939d'
ORANGE, TEAL = '#bf683c', '#287972'


def _strip(s):
    # The base GLB kept these fork meshes when their crown instances were
    # removed. Six actually emerge through the upper walk and one is in A5.
    centres = [(x,-286) for x in (21,35,49,63,77,91,105)]
    centres += [(105,-348),(245,-348),(105,-415),(210,199),(210,139),(210,81)]
    def forks(mat,v,lo,hi,mid):
        mask = np.zeros(len(v),bool)
        for x,z in centres:
            mask |= ((lo[:,0]>x-1.32)&(hi[:,0]<x+1.32)&
                     (lo[:,2]>z-1.17)&(hi[:,2]<z+1.17))
        return mask & (lo[:,1]>.235) & (hi[:,1]<5.92)
    s.edit({26},forks,'hz-dorm-orphan-branches')

    # Strip both old awnings but keep the glass, handles, sill and guard.
    # D11 is the only east end being re-clad. Match its three individual
    # white boxes by height, including vertical sides. Leave the slot behind.
    def ends(mat,v,lo,hi,mid):
        hood = (((lo[:,0]>94.23)&(hi[:,0]<96.32))|
                ((lo[:,0]>107.68)&(hi[:,0]<109.77)))
        hood &= ((lo[:,2]>T-4.58)&(hi[:,2]<T+4.58)&
                 (lo[:,1]>7.42)&(hi[:,1]<7.74))
        cap = ((lo[:,0]>94.454)&(hi[:,0]<95.045)&
               (lo[:,2]>-385.15)&(hi[:,2]<-365.434))
        cap &= (np.isclose(v[:,:,1],12.696,atol=.001)|
                np.isclose(v[:,:,1],48.03,atol=.001)|
                np.isclose(v[:,:,1],12.329,atol=.001)|
                np.isclose(v[:,:,1],12.727,atol=.001)).all(1)
        return hood | cap
    s.edit({70},ends,'hz-dorm-hoods-and-d11-east')

    def east(mat,v,lo,hi,mid):
        # Existing lowered blue D10 uses 3.13 m modules. Remove only the
        # single old lip at 12.64. The white flanks above remain intact.
        blue = ((lo[:,0]>187.192)&(hi[:,0]<187.76)&
                (lo[:,2]>-321.004)&(hi[:,2]<-300.997)&
                (np.isclose(v[:,:,1],12.273,atol=.001)|
                 np.isclose(v[:,:,1],12.671,atol=.001)).all(1))
        # The solid D12 skirt is replaced around a narrow window reveal.
        teal = ((lo[:,0]>187.119)&(hi[:,0]<187.28)&
                (lo[:,2]>-384.294)&(hi[:,2]<-366.29)&
                (lo[:,1]>.118)&(hi[:,1]<15.846))
        return blue | teal
    s.edit({70},east,'hz-dorm-east-corners')

    def court(mat,v,lo,hi,mid):
        return ((lo[:,0]>119.99)&(hi[:,0]<174.87)&
                (lo[:,2]>-354.31)&(hi[:,2]<-328.58)&
                (lo[:,1]>.025)&(hi[:,1]<.312))
    s.edit({1,17},court,'hz-dorm-former-court')

    def crossing(mat,v,lo,hi,mid):
        # One continuous 242 m block rose above all paving from the west
        # wing right through the A5 threshold. Its west part is rebuilt.
        return ((lo[:,0]>14.99)&(hi[:,0]<257.01)&(lo[:,1]>.119)&
                (hi[:,1]<.241)&(lo[:,2]>-344.66)&(hi[:,2]<-341.34)&
                (np.isclose(v[:,:,0],15.)|np.isclose(v[:,:,0],257.)).all(1))
    s.edit({21},crossing,'hz-dorm-long-paving')


def _sheet(g,x,z,Z,low,high,color,direction=1):
    if direction>0:
        z,Z = Z,z
    g.quad((x,low,z),(x,low,Z),(x,high,Z),(x,high,z),color)


def _glass_belt(g,x,z,Z,y,h,sign):
    # Glazing recessed under the lip, with separate dark mullions.
    _sheet(g,x,z,Z,y,y+h,'#425e70',sign)
    for i,q in enumerate(np.linspace(z+.066,Z-.066,round((Z-z)/1.45)+1)):
        _sheet(g,x+sign*.032,q-.038,q+.038,y,y+h,'#213948',sign)
        if i%4==2 and q+.18<Z:
            _sheet(g,x+sign*.015,q+.052,min(Z,q+1.166),y+.052,y+h-.055,
                   '#587887',sign)
    g.box(x+sign*.01,y-.041,(z+Z)/2,.135,.093,Z-z+.024,JOINT)


def _d11(g):
    # HZ.DN, left return. This end has the orange bands of its long facade,
    # unlike the plain west end facing the outdoor courts.
    g.begin('hz-dorm-d11-east')
    z,Z = -385.146,-365.439
    a,b = z+1.154,Z-1.154
    low,high = 15.84,47.28
    for dz in (-1,1):
        p,q = (z,T-1.019) if dz<0 else (T+1.019,Z)
        g.box(94.583,13.436,(p+q)/2,.117,1.492,q-p,STONE)
        for v in np.arange(p+.87,q,1.264):
            _sheet(g,94.656,v-.012,v+.012,12.694,14.183,JOINT)
        _sheet(g,94.667,p,q,13.412,13.438,JOINT)
    _glass_belt(g,94.773,z+.054,Z-.054,14.197,1.267,1)
    g.box(94.824,15.743,T,1.002,.675,Z-z+.102,WHITE)
    g.box(94.862,47.671,T,.966,.781,Z-z+.141,WHITE)
    for edge in (z+.586,Z-.586):
        g.box(94.852,(high+low)/2,edge,.913,high-low,1.177,WHITE)
    for k in range(10):
        y = low+k*3.144
        g.box(94.841,y+.712,T,.371,1.426,b-a,ORANGE)
        _sheet(g,94.774,a,b,y+1.424,y+3.151,'#385163')
        for i,q in enumerate(np.linspace(a,b,9)):
            _sheet(g,94.806,q-.04,q+.04,y+1.424,y+3.15,'#233a49')
            if i<8 and (i*3+k*7)%11<3:
                _sheet(g,94.791,q+.061,q+(b-a)/8-.061,y+1.487,y+3.073,
                       '#526b7a')
        _sheet(g,94.829,a,b,y+1.453,y+1.532,'#637b87')


def _landing(g,x,sign,width,accent):
    # The four existing glazed panels are the registration marks. The
    # projecting soffit, deep reveals and transom surround them on the
    # gallery level. No ground-floor door is inferred below this landing.
    g.begin('hz-dorm-'+('d11' if sign>0 else 'd12')+'-landing')
    def X(u):
        return x+u*sign
    if sign<0:
        _glass_belt(g,X(.46),T-width/2+.107,T+width/2-.107,10.813,1.517,sign)
    dark = '#384d58'
    g.box(X(1.278),7.575,T,1.958,.365,9.228,accent)
    g.box(X(2.251),7.74,T,.133,.074,9.289,'#c6cecd')
    g.flat(X(1.444),T,1.605,8.954,7.377,'#7b888d')
    for side in (-1,1):
        # Resolve the return just inside the clear break in the handrail.
        p = T+side*3.619
        g.box(X(1.124),5.882,p,1.651,3.037,.594,accent)
        g.box(X(1.968),5.886,p,.072,3.03,.613,accent)
        g.box(X(1.394),5.902,T+side*3.313,1.181,2.991,.044,dark)
        g.box(X(.854),5.938,T+side*3.284,.149,2.943,.096,dark)
        for y in (5.361,6.406):
            g.box(X(1.998),y,p,.026,.021,.591,'#655855' if sign>0 else '#184f54')
        # Window caps outside the pale metal profiles of the base model.
        g.box(X(.876),5.947,T+side*1.635,.058,2.878,.066,dark)
    g.box(X(.893),6.845,T,.103,.086,6.516,dark)
    g.box(X(.884),7.318,T,.104,.073,6.511,'#506069')
    g.box(X(1.49),4.388,T,1.429,.066,6.608,'#888f90')
    for i in range(-3,4):
        g.flat(X(1.539),T+i*1.09,1.361,.019,4.427,'#646f71')
    for i in range(-2,3):
        g.flat(X(1.515),T+1.48*i,1.347,.041,7.368,'#506069')


def _court_ends(g):
    g.begin('hz-dorm-d10-d12-returns')
    # Blue D10, viewed looking south from HZ.EA. At the east corner
    # the white reveal turns above the SAME low row as the north face.
    for p,q in ((-321.,-311.98),(-310.02,-301.)):
        g.box(187.443,11.021,(p+q)/2,.523,3.253,q-p-.004,WHITE)
    g.box(187.438,9.447,-311.,.754,.708,20.093,WHITE)
    _glass_belt(g,187.469,-320.976,-301.024,7.814,1.279,1)
    # In HZ.EB the teal D12 corner shows the glass belt directly above
    # the grouted skirt and a shadowed, vertical opening through it.
    z,Z = -384.29,-366.296
    bottom,head = 1.572,12.444
    a,b = T-1.064,T+1.064
    skin = 187.274
    for p,q in ((z,a),(b,Z)):
        g.box(187.201,7.134,(p+q)/2,.146,14.03,q-p,STONE)
        for r in np.linspace(p+.141,q-.115,8):
            _sheet(g,skin+.017,r-.011,r+.011,.133,14.13,JOINT)
        for y in np.arange(.88,14.14,.793):
            _sheet(g,skin+.024,p,q,y-.01,y+.01,JOINT)
    for y,h in ((.847,1.472),(13.308,1.69)):
        g.box(187.206,y,T,.128,h,b-a+.018,STONE)
    _sheet(g,187.159,a,b,bottom,head,'#2c4652')
    for q in (a,b):
        g.box(187.207,7.016,q,.16,10.937,.09,'#465661')
    for y in (3.282,6.426,9.57):
        _sheet(g,187.184,a,b,y-.231,y+.237,'#7c8e97')
    _glass_belt(g,187.263,z+.046,Z-.046,14.186,1.315,1)


def _grilles(g):
    # HZ.EA/B and the facing view of the court show long dark louvres
    # immediately above the lawn. Keep the original D12 threshold clear.
    g.begin('hz-dorm-court-plinths')
    for z,side,start,end,step,finish in (
            (-321.,-1,110.,187.,3.13,'#467da6'),
            (-366.296,1,109.714,186.857,3.144,'#4f8984')):
        def Z(d):
            return z+side*d
        def panel(a,b,y,h,d,color):
            p,q = (a,b) if side>0 else (b,a)
            g.quad((p,y-h/2,Z(d)),(q,y-h/2,Z(d)),
                   (q,y+h/2,Z(d)),(p,y+h/2,Z(d)),color)
        segments = [(start+1.013,145.62),(150.96,end-1.036)]
        if side<0:
            segments = [(start+1.013,end-1.036)]
        for a,b in segments:
            w = b-a
            panel(a,b,.636,.954,.309,'#232f35')
            for y in np.arange(.293,1.058,.151):
                panel(a,b,y,.046,.336,'#41505a')
            for u in np.linspace(a,b,round(w/3.18)+1):
                panel(u-.039,u+.039,.635,.951,.349,'#172930')
            g.box((a+b)*.5,1.317,Z(.312),w+.04,.432,.141,finish)
            g.box((a+b)*.5,1.099,Z(.367),w+.062,.066,.141,'#c2cbc9')
        # Pale end piers turning down from the frame, and the thin lower
        # window lights visible between the existing dark mullions.
        head = .12 + step*(3 if side<0 else 5)
        height = head-.488*step-.118
        g.box(end-.437,.118+height/2,Z(.157),1.088,height,.552,STONE)
        for y in np.arange(.942,height,.837):
            panel(end-.968,end+.097,y,.023,.447,JOINT)
        n = round((end-start)/2.45)
        for i in range(n):
            x = start+.15+(end-start-.3)*(i+.5)/n
            if side>0 and 145.16<x<151.08:
                continue
            for j in (0,1):
                y = .12+step*(j+.728)
                panel(x-.024,x+.024,y,1.57,.111,'#2c414a')
                if (i*7+3*j)%11 in (0,2,4):
                    panel(x-.31,x+.263,y+.142,1.198,.124,'#526973')


def _lane_mark(g):
    from td_signs import contour
    from shapely.affinity import scale, translate
    # Only the four characters legible on the ground in HZ.EB. This is a
    # surface marking in the model, not a vehicle routing instruction.
    gold = '#e4bc42'
    g.border(193.507,-343.37,3.384,12.894,.142,.097,gold)
    for j,c in enumerate('消防车道'):
        shape,_ = contour(c)
        a,b,u,v = shape.bounds
        face = scale(shape,.674/(u-a),-.67/(v-b),origin=(a,b))
        g.poly(translate(face,193.505-a-.337,-345.216+j*1.45-b),.143,gold)


def _drain(g,x,z):
    g.flat(x,z,.827,.384,.193,'#afb7b8')
    g.flat(x,z,.784,.339,.202,'#37454d')
    for i in range(-4,5):
        g.flat(x+.081*i,z,.024,.346,.208,'#adbac0')
    g.flat(x,z,.777,.023,.214,'#a9b7bf')


def _court(s):
    g = s.static
    g.begin('hz-dorm-court')
    # Keep the west section of the straight slab in its original place.
    # At the east end the A5 forecourt and north-south crossing already
    # belong to final_hz._teachers. Meet that walk at x=195.31.
    g.box(62.7,.18,-343.,95.4,.12,3.3,'#aaada8')
    g.quad((110.4,.24,-344.65),(110.4,.24,-341.35),
           (114.17,.126,-341.35),(114.17,.126,-344.65),'#aaada8')
    core = rect(125.99,-349.1,182.55,-338.06)
    island = core.buffer(7.68,quad_segs=7)
    outer = core.buffer(11.82,quad_segs=7).union(
        rect(190.21,-361.872,195.31,-323.86))
    lane = outer.difference(island)
    # Two low lawn strips meet the bases of the ventilated facades. They
    # stop below the landing apron and slip under the asphalt at the edge.
    for x,z,X,Z in ((109.81,-366.315,187.34,-360.736),
                    (110.127,-326.423,187.22,-320.911)):
        g.box((x+X)/2,.011,(z+Z)/2,X-x,.167,Z-z,'#78974e')
    g.poly(lane,.126,'#6b6f73',.199)
    g.poly(island,.128,'#789350')
    stone = core.buffer(7.535,quad_segs=7)
    grass = core.buffer(7.425,quad_segs=7)
    g.poly(island.difference(stone),.148,'#d2d5cb')
    g.poly(stone.difference(grass),.158,'#dec143')
    _lane_mark(g)
    for dz in (-.799,.799):
        g.flat(196.684+dz,-342.836,.136,35.117,.183,'#79878d')
    for z in np.arange(-359.63,-325.8,1.454):
        g.flat(196.684,z,2.707,.026,.192,'#879591')
    # The two paved courses meet at the low stone benches. A short hedge
    # divides the paths in the foreground of the west-facing panorama.
    paving = rect(116.84,-346.566,191.01,-339.248).intersection(grass)
    inset = rect(166.815,-343.659,191.,-342.071)
    beds = [rect(127.41,-344.941,137.57,-341.138),
            rect(144.313,-345.267,155.951,-341.041),inset]
    for bed in beds:
        paving = paving.difference(bed)
    g.poly(paving,.166,'#ccc7b8',.045)
    g.poly(paving.difference(paving.buffer(-.123,join_style=2)),
           .175,'#938f86')
    for x in np.arange(167.322,189.77,1.017):
        for z,Z in ((-346.426,-343.799),(-341.931,-339.388)):
            g.flat(x,(z+Z)/2,.022,Z-z,.181,'#b1ab9d')
    for z in (-345.579,-344.661,-341.074,-340.221):
        g.flat(178.218,z,22.506,.026,.184,'#b0ac9d')
    for x in (119.481,121.234,122.989,124.74,126.489,139.129,140.848,
              142.56,157.319,159.13,160.941,162.752,164.562,166.373):
        g.flat(x,-342.91,.028,7.008,.183,'#aaa799')
    for x,z in ((189.406,-342.388),(189.391,-338.902)):
        _drain(g,x,z)
    g.disk(190.841,-341.167,.416,.146,'#534f48',24)
    g.disk(190.841,-341.167,.372,.153,'#93887a',24)
    g.arc(190.841,-341.167,.331,.163,.026,'#645f54',n=24)
    for dz in (-.167,-.055,.055,.167):
        g.flat(190.841,-341.167+dz,.492,.026,.169,'#676459')
    # Seat caps and planted islands at the confluence of the two paths.
    for x,z,X,Z in (b.bounds for b in beds[:2]):
        g.tile((x,z,X,Z),.147,'#8c795f')
        for a in (x+.233,X-.233):
            g.box(a,.312,(z+Z)/2,.454,.366,Z-z-.092,'#a6a49b')
            g.box(a,.541,(z+Z)/2,.485,.104,Z-z-.027,'#986f51')
            for off in (-.112,.061):
                g.flat(a+off,(z+Z)/2,.018,Z-z-.061,.599,'#6c513c')
    g.tile((166.843,-343.636,189.942,-342.09),.161,'#7c6c54')
    # Keep the driveway clear of any automatic tree redistribution.
    s.protect(lane.union(paving),'D10/D12 court and gallery crosswalk')
    return grass,paving


def _taper(g,x,z,y,Y,r,R,col,n=8):
    a = np.arange(n)*2*pi/n
    u,v = np.cos(a),np.sin(a)
    rings = np.vstack([np.c_[x+r*u,np.full(n,y),z+r*v],
                       np.c_[x+R*u,np.full(n,Y),z+R*v]])
    i = np.arange(n)[:,None]
    j = (i+1)%n
    g.raw(rings,np.hstack([i,i+n,j,j,i+n,j+n]).reshape(-1,3),col)


def _lamp(g):
    # Disc shade above a shallow flared diffuser, on a two-stage metal post.
    g.post(0,0,-.044,.686,.104,'#78878c',8)
    g.post(0,0,.65,3.537,.079,'#9cabae',8)
    g.post(0,0,3.414,3.677,.117,'#8597a1',8)
    _taper(g,0,0,3.644,4.117,.111,.445,'#e7e8da',10)
    g.post(0,0,4.098,4.153,.481,'#6f8185',12)
    _taper(g,0,0,4.15,4.223,.47,.032,'#98a7a9',12)
    for j in (0,1,2):
        a = j*2*pi/3
        g.pipe((.108*cos(a),3.647,.108*sin(a)),
               (.436*cos(a),4.111,.436*sin(a)),.022,'#788b91',5)


def _stakes(g):
    for j in (0,1,2):
        a = j*2*pi/3
        u,v = cos(a),sin(a)
        g.pipe((.964*u,-.017,.964*v),(.116*u,1.719,.116*v),.044,'#8f7157',6)
        g.pipe((.273*u-.359*v,1.526,.273*v+.359*u),
               (.273*u+.359*v,1.526,.273*v-.359*u),.039,'#715c4a',5)


def _planting(s,grass,paving):
    from site_courts import asset_plants
    from site_landscape import lowlight
    if not {'Privet','Braced sapling','Tuft'}<=s.models.keys():
        asset_plants(s)
    s.kit('Low path light',lowlight)
    s.kit('HZ dorm disc lamp',_lamp)
    s.kit('HZ dorm supports',_stakes)
    g = s.static
    g.begin('hz-dorm-planting')
    # The old tall row nearly coincided with the six shorter trees.
    # Move the tall pairs south of the two paths, keeping all crown/stem
    # pairings and scales. Their bases meet the new verge at y=.128.
    targets = [(122.82,-336.44),(134.477,-334.71),(147.95,-336.14),
               (160.52,-335.844),(172.11,-334.953),(184.625,-335.519)]
    for j,(x,z) in enumerate(targets,937):
        old = s.inst[3][j,[0,2]]
        k = np.flatnonzero(np.linalg.norm(s.inst[4][:,[0,2]]-old,axis=1)<.012)
        if not (len(k)==1 and 119<old[0]<187.4 and -348<old[1]<-345.5):
            raise ValueError('Unexpected tree pair in the north residence court')
        s.inst[3][j,[0,2]] = [x,z]
        s.inst[4][k[0],[0,2]] = [x,z]
        if hasattr(s,'treeXY'):
            s.treeXY[j] = [x,z]
        # The existing tapered trunk has a 0.13:2.69 base-to-height ratio.
        r = (float(s.inst[3][j,1])-.12)*.26/2.69+.014
        _taper(g,x,z,.122,1.126,r,r-.019,'#c8c6b6',9)
        s.place('HZ dorm supports',x,.132,z,j*.728)
    for x in (119.,133.,147.,161.,175.,189.):
        g.post(x,-348.,.104,1.03,.144,'#c6c4b7',8)
        s.place('HZ dorm supports',x,.134,-348.,x*.73,.87)
    # Re-seat both rows of low shrubs after removing their raised pads.
    bushes = s.inst[5]
    ids = np.flatnonzero((bushes[:,0]>124)&(bushes[:,0]<165)&
                         (bushes[:,2]>-353)&(bushes[:,2]<-330)&
                         (abs(bushes[:,1]-.75)<.005))
    if len(ids)!=28:
        raise ValueError('Unexpected north residence shrub count')
    for k in ids:
        bushes[k,1] = .482
        if bushes[k,2]>-341:
            bushes[k,2] = -332.88+.354*sin(k*1.494)
    # Narrow strip in the foreground, trimmed hedge to the north and
    # dense low grass at the stone seats. Re-use the garden instances.
    for x,z in ((117.21,-363.429),(131.88,-363.112),(159.072,-363.483),
                (172.869,-363.26),(181.801,-362.951),(124.46,-323.614),
                (141.131,-323.544),(162.928,-323.463),(180.192,-323.547)):
        s.place('Braced sapling',x,.091,z,x*.613,1.021+.121*cos(.78*x))
    for j in range(27):
        s.place('Privet',167.454+.803*j,.157,-342.859+.077*sin(j*1.7),
                j*1.04,.888+.131*cos(j*1.879))
    for j in range(23):
        s.place('Privet',166.289+.903*j,.124,-347.197-.107*sin(j*2.012),
                j*.79,1.043+.061*cos(j*1.864))
    for x,z,w,d in ((128.303,-344.459,8.386,2.909),
                    (145.071,-344.85,10.072,3.243),
                    (167.14,-337.395,18.775,2.867)):
        for j in range(round(w*8)):
            u = x+w*((j*.426489)%1)
            v = z+d*((j*.184961)%1)
            s.place('Tuft',u,.145 if z<-340 else .128,v,j*1.49,
                    (.93 if z>-340 else 1.496)+.266*sin(2.378*j))
    for x,z in ((187.692,-337.899),(160.817,-350.826),(145.687,-338.729),
                (123.287,-349.625)):
        s.place('HZ dorm disc lamp',x,.127,z)
    for x,z in ((165.418,-338.963),(138.872,-347.106)):
        s.place('Low path light',x,.127,z)
    # Verify all tree centres and light poles remain on the planted verge.
    import shapely as sh
    verge = grass.difference(paving)
    registered = [*targets,*[(x,-348) for x in (119.,133.,147.,161.,175.,189.)],
                  *[(x,z) for x,y,z,a,b in s.places['HZ dorm disc lamp']]]
    if not all(sh.contains_xy(verge,x,z) for x,z in registered):
        raise ValueError('North court stem or lamp on a paved course')
    s.notes.append(dict(section='North residence court',tallPairs=6,
                        bushes=28,bracedTrees=12,discLamps=4))


def build(s):
    if s.key!='hangzhou':
        return []
    _strip(s)
    g = s.static
    _d11(g)
    _landing(g,94.28571,1,19.707,ORANGE)
    _landing(g,109.71429,-1,17.994,TEAL)
    _court_ends(g)
    _grilles(g)
    _planting(s,*_court(s))
    return _views()


def _views():
    def near(id,code,title,eye,target,text,fov,aspect=1.26):
        return dict(id=id,code='refine-obs-dorm-'+code,title=title,
                    eye=eye,target=target,description=text,fov=fov,
                    aspect=aspect,url=VR,
                    sourceTitle='北航招生网 · 杭州国际校园北区二层连廊及教师公寓外景')
    return [
        near('D11','d11-east','11 号楼 · 二层东门',
             [102.36,6.166,-371.91],[95.12,5.93,-375.293],
             '从北区二层连廊往西看，橙色门楣在玻璃门两侧向下折转。这里是二层平台，地面层入口未核实。',
             48,1.37),
        near('D12','d12-west','12 号楼 · 二层西门',
             [101.72,6.189,-371.66],[108.88,5.92,-375.293],
             '12 号楼的西侧入口与 11 号楼隔着连廊相对。青绿色雨篷下是二层平台，向南可望见低处的庭院。',
             48,1.37),
        near('D11','turn','11 号楼 · 橙色转角窗',
             [108.51,16.44,-352.376],[94.72,16.36,-371.39],
             '从连廊上方看，橙色窗间板延伸到东侧墙面，浅色挑框下方留有一排横窗。另一端朝向球场，立面以白墙为主。',
             54,1.28),
        near('HZ-DN-LINK','court','从教师公寓一侧望向二层连廊',
             [194.006,1.868,-340.869],[139.39,3.866,-342.461],
             '地面两条浅色铺装路夹着窄绿篱，西侧的二层连廊从树间穿过。左手是蓝色的 10 号楼，右手是青绿色的 12 号楼。',
             61,1.49),
        near('D10','blue','10 号楼 · 蓝色窗带和庭院',
             [195.15,2.089,-338.34],[176.86,7.348,-321.116],
             '蓝色窗带下沿是深色百叶。沿路可见浅色盘灯、用木杆支撑的树和转角处的黄白路缘。',
             60,1.36),
        near('D12','teal','12 号楼 · 东南转角',
             [195.15,2.153,-347.8],[175.661,7.115,-366.146],
             '白色挑框下面的带窗沿转角延伸。灰色墙面留出窄竖窗，面向庭院的一侧可见贴近草坪的百叶。',
             60,1.36),
    ]


def catalog(byid,add,ref,pose):
    for key,change,note in (
        ('D10','按教师公寓前的全景衔接东端白框，补转角横窗、低区百叶和庭院侧灰色端柱。',
         '立面分格及百叶截面按全景估计，树后门洞未核实。'),
        ('D11','保留西侧白色墙面和竖窗，在东侧补橙色转角窗带、灰色分缝和二层入口的折边雨篷。',
         '二层入口朝向及高区转角可由全景辨认。门框、窗间距及背面格数为估计。'),
        ('D12','补西侧二层入口、东端带窗、竖向开口和庭院一面的深色百叶。',
         '按相邻楼顺序识别。楼号近照有遮挡，入口尺寸及低区分格为估计。'),
        ('HZ-DN-LINK','清除穿入桥面的旧树枝，衔接两侧二层入口，补东边庭院的环路、石座与绿篱。',
         '二层步道与地面庭院有高差。台面高度、园路宽度和灯位按图估计。')):
        item = byid[key]
        item.update(latestChange=change,limits=note,geometryUpdated=True)
    byid['D11']['facade'] = '西端白墙之间是竖向窄窗，靠北有 11 号标识。东端橙色条窗绕过转角，下方的二层入口朝向连廊。'
    byid['D12']['facade'] = '青绿色横向窗带，东端白框下方有转角带窗，西端白色山墙和二层入口正对 11 号楼。'
    for key,alias in (('D11','11 号楼二层东门'),('D12','12 号楼二层西门'),
                      ('HZ-DN-LINK','北区二层连廊')):
        item = byid[key]
        item['aliases'] = list(dict.fromkeys([*item.get('aliases',[]),alias]))
