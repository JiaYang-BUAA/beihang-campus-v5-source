"""Shahe. West ends of laboratories 3/4 and the face across the garden.

The two low western wings are scale estimates. Existing stair treads, doors
and two sheltered sets of return windows are retained as complete objects.
Only the local part of a cross-wing roof is cut; east courtyards stay put.
"""
from collections import Counter
from pathlib import Path
import json
import numpy as np
from sitekit import Geometry,array,rect
from refine_sh import _Face

FILE='evidence/court-sh4.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
CUT=-152.892
H4=13.45
H6=13.75
MOVE=3.12
OLD='JK210 to JK213 | bridges, steps and roof strips'
STONE='#cdd0c9'
SEAM='#a2aaa7'
FRAME='#606b6e'
DARK='pane:#40545b'
LIGHT='pane:#4b626b'


def _cut_face(t):
    # Sutherland-Hodgman against a single vertical plane. Interpolation
    # operates on the old triangles, respecting both orientation and seams.
    out=[]
    for a,b in zip(t,np.roll(t,-1,axis=0)):
        if a[0]>=CUT:
            out.append(a)
        if (a[0]>=CUT)!=(b[0]>=CUT):
            p=a+(b-a)*((CUT-a[0])/(b[0]-a[0]))
            p[0]=CUT
            out.append(p)
    return out


def _srgb(mat,channels):
    v=channels.astype(float)/255.
    c=np.rint(255*np.where(v>.0031308,1.055*v**(1/2.4)-.055,12.92*v))
    return ('pane:' if mat==54 else '')+'#'+''.join('%02x'%int(k) for k in c)


def _boundaries(s):
    g=s.static
    g.begin('JK210 and JK212 | close clipped roof junctions')
    counts=Counter()
    # Restrict to individual active triangles from the two V4 materials.
    # Never translate a shared vertex of the parent mesh. Transfer clipped
    # faces to the new layer in the source colours, preserving all old UV-free
    # frame detail immediately east of the splice.
    for pi,p in enumerate(s.d['meshes'][0]['primitives']):
        mat=p['material']
        if mat not in (53,54):
            continue
        if pi not in s.cache:
            v=array(s.d,s.b,p['attributes']['POSITION'])
            tri=array(s.d,s.b,p['indices']).reshape(-1,3)
            s.cache[pi]=v,tri,np.ones(len(tri),bool)
        v,tri,keep=s.cache[pi]
        hit=(v[:,0]>-180.)&(v[:,0]<CUT)&(v[:,2]>91.)&(v[:,2]<247.)
        idx=np.flatnonzero(keep&hit[tri].any(1))
        t=v[tri[idx]]
        x,y,z=t.min(1).T
        X,Y,Z=t.max(1).T
        c=array(s.d,s.b,p['attributes']['COLOR_0'])[tri[idx,0],:3]
        three=(x>-167.80)&(X<-167.071)&(z>230.2)&(Z<245.8)&(y>.833)&(Y<19.89)
        four=(x>-179.2)&(z>179.73)&(Z<203.21)&(x<CUT)
        six=(x>-164.05)&(z>92.123)&(Z<159.89)&(x<CUT)
        # Two storeys of the old side windows are compatible with the new
        # upper volume; the set-back ground level keeps the innermost bays.
        flank=four&(x>-172.71)&(X<CUT)&((Z<181.06)|(z>201.90))&(
            ((y>4.81)&(Y<11.83))|((y>.821)&(Y<3.809)&(x>-168.01)))
        front=four&(X<-173.3)&(z>194.38)&(Z<202.27)&(Y<4.54)&(
              (X<-174.284)|((x>-173.915)&(X<-173.896))|
              ((X>-173.518)&(X<-173.498))|(x<-174.394))
        mask=(three|four|six)&~flank
        cross=mask&(X>CUT)
        # The last projecting cube on the old south return straddled
        # the new sill. Retire both its outer face and its end cap.
        cube=(x>-154.01)&(X<-152.681)&(z>159.07)&(Z<159.83)&(y>.731)&(Y<1.553)
        mask |= cube
        cross &= ~cube
        for key,q in (('3',three),('4',four),('56',six),('keptFrames',flank),
                      ('movedPortal',front),('clip',cross),('cube',cube)):
            counts[key]+=int(q.sum())
        for j in np.flatnonzero(cross|front):
            colour=_srgb(mat,c[j])
            if front[j]:
                g.raw(t[j].astype(float)+[MOVE,0,0],[[0,1,2]],colour)
            else:
                poly=_cut_face(t[j].astype(float))
                assert 3<=len(poly)<=4
                g.raw(poly,[[0,n,n+1]for n in range(1,len(poly)-1)],colour)
        keep[idx[mask]]=False
        if mask.any():
            s.strip.append(dict(tag='shahe-western-end-sections',mat=int(mat),removed=int(mask.sum()),primitive=pi))
    # The previous site pass placed nine flat strips across both sides
    # of the setback. Re-seat the western pieces on the lower roof.
    donor=Geometry('shahe')
    donor.begin(OLD)
    for z in np.arange(140.74,158.,1.952):
        donor.box(-151.084,21.31,z,20.58,.143,.071,'#a5aeac')
    original=donor.parts['#a5aeac']
    need=Counter(t.tobytes() for t in original)
    left=[]
    for t in g.parts['#a5aeac']:
        k=t.tobytes()
        if need.get(k,0):
            need[k]-=1
        else:
            left.append(t)
    assert not +need
    g.parts['#a5aeac']=left
    g.stats[OLD]-=donor.stats[OLD]
    for t in original:
        z=float(t[:,:,2].mean())
        g.box((CUT-140.794)/2,21.31,z,-140.794-CUT,.143,.071,'#a5aeac')
        if z>149.523:
            g.box((-161.317+CUT)/2,H6+.077,z,CUT+161.317,.145,.071,'#9fa9a6')
    counts['roofStrips']=len(original)
    return dict(counts)


def _clad(f,a,b,y,Y,d,c,hparts=1,vparts=1,depth=.217):
    u,h=(a+b)*.5,(y+Y)*.5
    f.block(u,h,d-depth*.5,b-a,Y-y,depth,c)
    for k in range(1,hparts):
        f.pane(a+(b-a)*k/hparts,h,d+.009,.021,Y-y,SEAM)
    for k in range(1,vparts):
        f.pane(u,y+(Y-y)*k/vparts,d+.013,b-a,.021,SEAM)


def _three(g):
    g.begin('JK209 | solid west end with stacked narrow lights')
    # Wide light side panels are visible on both sides of the vertical
    # notch. Only the upper punches are clear above the trees.
    f=_Face(g,-167.,0,'west')
    a,b=236.328,239.037
    for u,U in ((229.943,a),(b,246.017)):
        _clad(f,u,U,.149,20.862,.508,STONE,5,16,.555)
        f.block((u+U)*.5,.43,.514,U-u,.548,.119,'#96998f')
    f.block((a+b)*.5,10.538,.112,b-a,20.758,.256,'#727d7e')
    for j in range(5):
        low=1.232+3.974*j
        high=low+1.873
        u=(a+b)/2
        if not j:
            _clad(f,a,b,.179,low,.386,'#b6bcb9',2,1,.231)
        _clad(f,a,b,high,min(20.861,low+3.974),.386,'#bfc4c1',2,2,.246)
        f.block(u,(low+high)/2,.26,b-a,high-low,.084,'#3e494b')
        for i in (-1,1):
            f.pane(u+i*.633,low+.96,.311,1.153,1.663,DARK if j%2==0 else LIGHT)
        f.block(u,low+.961,.34,.058,1.741,.09,FRAME)
        f.block(u,high-.452,.343,2.484,.057,.081,'#4c595e')
        f.block(u,low+.009,.398,2.687,.094,.32,'#a4aaa7')
    for z in (a+.035,b-.035):
        f.block(z,10.381,.464,.073,20.355,.121,'#858e8d')
    f.block(237.981,20.93,.254,16.185,.266,.709,'#d4d6cd')
    f.block(237.981,21.058,.42,16.193,.108,.456,'#c6cbc5')
    g.poly(rect(-168.994,229.846,-167.007,246.162),.177,'tile:#bfbfb5',.288)
    for z in np.arange(230.145,246.07,1.45):
        g.flat(-168.136,z,1.685,.022,.188,'#999c97')


def _four(g):
    g.begin('JK210 | low west overhang with recessed plinth')
    # A separate cap stops at the bridge-side roof, sealing the exposed
    # west edge of the high wing without extending into the crossing.
    g.box(CUT+.042,10.514,191.501,.1,20.913,20.996,'#c4c7c1')
    g.box(CUT+.037,21.025,191.506,.211,.345,21.228,'#d6d4c8')
    g.box(CUT+.049,20.725,191.491,.18,.394,21.286,'#bfc4be')
    for y in np.arange(14.683,20.833,1.259):
        g.box(CUT-.023,y,191.5,.032,.026,20.946,'#a2a9a4')
    # Actual bottom of the new roof meets the original canopy at 4.44.
    # The original 234 triangles of threshold, pulls, six lights and eave
    # have been moved together, maintaining their separation and clearances.
    high=H4
    g.box((-174+CUT)/2,(high+4.429)/2,191.5,CUT+174,high-4.429,21.,'#c5cac5')
    g.box((-170.88+CUT)/2,2.246,191.5,CUT+170.88,4.377,21.,'#a3aaa7')
    g.box(-172.274,4.428,191.5,3.532,.162,21.017,'#aaa99f')
    for z in (181.426,193.678,201.697):
        g.box(-173.722,2.274,z,.453,4.411,.414,'#bcc2be')
        g.box(-173.721,.387,z,.502,.524,.446,'#838c87')
        g.box(-173.712,4.278,z,.479,.246,.474,'#a0a7a3')
    f=_Face(g,-174.,0,'west')
    _clad(f,181.,202.,4.464,7.846,.224,'#c9cec9',14,3,.251)
    _clad(f,181.,202.,9.054,high,.221,STONE,14,4,.247)
    _clad(f,181.,183.275,7.845,9.058,.227,STONE,2)
    _clad(f,191.408,202.,7.846,9.057,.229,STONE,7)
    f.block(187.342,8.45,.072,8.157,1.257,.18,'#425153')
    for j in range(5):
        u=184.109+1.615*j
        f.pane(u,8.462,.169,1.515,1.062,'pane:#46575c' if j%2 else 'pane:#50626a')
        f.pane(u,8.674,.192,1.522,.053,FRAME)
    f.block(187.342,7.834,.239,8.217,.085,.199,'#9ba6a3')
    f.block(191.5,4.524,.242,21.121,.254,.216,'#d3d5cc')
    f.block(191.5,4.369,.163,21.094,.067,.233,'#90968e')
    # Three shadowed lower windows continue the old module, set back to
    # the face of the relocated portal. Tree cover precludes exact counts.
    q=_Face(g,-170.88,0,'west')
    for j in range(3):
        u=183.555+4.035*j
        q.block(u,2.208,.093,3.54,2.835,.196,'#495659')
        for k in (-1,0,1):
            q.pane(u+1.121*k,2.196,.208,1.063,2.639,'pane:#3d5359')
        q.block(u,2.915,.241,3.333,.067,.078,'#657172')
        q.block(u,.833,.241,3.663,.108,.277,'#9ca29d')
    q.block(194.862,2.185,.294,.822,4.307,.598,'#a8b0ab')
    q.block(201.546,2.145,.276,.91,4.254,.581,'#a8b0ab')
    q.block(198.427,2.039,.149,5.614,3.676,.337,'#626d6a')
    g.poly(rect(-174.631,180.909,-170.847,202.213),.167,'tile:#b5b4aa',.252)
    for z in np.arange(181.212,194.417,1.461):
        g.flat(-172.65,z,3.568,.022,.178,'#989b96')
    # The optical break in the roof is preserved in aerial mode. Do not
    # fill in the gap underneath with another ground-floor glass template.
    g.tile([-174.042,180.954,CUT,202.054],high+.022,'#aaa79b')
    for z in (181.05,201.94):
        g.box((-174+CUT)/2,high+.141,z,174+CUT,.273,.198,'#d4d6cf')
    g.box(-173.98,high+.14,191.499,.209,.288,21.076,'#d6d7cf')
    for x in np.arange(-171.934,CUT,2.224):
        g.flat(x,191.499,.029,20.497,high+.032,'#8f9189')
    for z in (181.001,201.999):
        for y in (4.516,8.232,12.251):
            g.box((-174+CUT)/2,y,z,174+CUT,.284,.304,'#ced1c9')
        for i in range(5):
            g.box(-172.681+4.918*i,8.99,z,.212,8.771,.196,'#c7c9c1')


def _garden_bay(f,a,b,n):
    # Corners at the two ends of the recessed west face carry separate
    # panes. Foliage hides most transoms in the middle register.
    u=(a+b)*.5
    w=b-a
    for i,(y,Y) in enumerate(((1.121,4.128),(5.43,8.316),(9.368,12.491))):
        _clad(f,a+.186,b-.186,y-.745,y,.431,'#aaa69c',max(2,n*2),1,.19)
        light=(w-.656-.612*(n-1))/n
        for j in range(n):
            l=a+.328+j*(light+.612)
            middle=l+light*.5
            f.block(middle,(y+Y)*.5,.341,light,Y-y,.157,'#434e53')
            f.pane(middle,(y+Y)*.5,.437,light-.159,Y-y-.167,
                 (DARK,LIGHT,'pane:#495e65')[(i+j)%3])
            f.block(middle,Y-.682,.491,light-.088,.069,.109,FRAME)
            for k in range(1,3):
                f.block(l+light*k/3,(y+Y)*.5,.485,.066,Y-y-.036,.11,FRAME)
            f.block(middle,y-.021,.526,light+.042,.095,.344,'#b7bcb6')
            f.pane(middle,y-.152,.441,light,.048,'#848a85')
        if n==2:
            _clad(f,u-.263,u+.263,y-.094,Y,.537,'#a4a397',1,3,.301)
        for s in (-1,1):
            f.block(u+s*(w/2-.242),(y+Y)*.5,.528,.186,Y-y,.496,'#aaa9a3')
    for p in (a+.084,b-.08):
        f.block(p,6.845,.583,.146,13.29,.413,'#d2d4cb')


def _garden(g):
    g.begin('JK211 and JK212 | west garden elevation and two raised strips')
    # The bright inner spine carries the old long roof rails. The lower
    # side sits against its west face, as seen over the garden.
    g.box((-162+CUT)/2,(H6+.096)/2,126,CUT+162,H6-.096,66.,'#b9beb7')
    g.box(CUT+.056,10.538,126,.133,20.96,66.037,'#c8ccc5')
    g.box(CUT-.045,21.161,126,.275,.643,66.159,'#c7ccc5')
    q=_Face(g,CUT,0,'west')
    for k in range(6):
        c=107.863+k*5.808
        for j in (-1,0,1):
            u=c+.969*j
            q.block(u,17.472,.105,.589,2.314,.238,'#647274')
            q.pane(u,17.473,.239,.493,2.104,LIGHT)
            q.pane(u,17.978,.254,.533,.066,'#374951')
            q.block(u,16.322,.213,.637,.089,.264,'#c1c4be')
    for y in (14.79,15.883,19.141,20.297):
        q.pane(126,y,.023,65.995,.019,'#abaeaa')
    for z in np.arange(94.197,158.88,1.427):
        q.pane(z,17.407,.025,.018,6.835,'#a7aca7')
    f=_Face(g,-162,0,'west')
    # Continuous wall backs and spandrels keep the shared edges between
    # windows free of duplicate caps or intermediate interior surfaces.
    for a,b,count in ((93.23,101.573,1),(104.971,146.257,6),(149.863,158.79,1)):
        f.block((a+b)/2,6.824,.143,b-a,13.462,.379,'#91938e')
        for y,h in ((.461,.596),(4.39,.535),(8.491,.377),(13.106,1.255)):
            _clad(f,a,b,y-h/2,y+h/2,.76,STONE,4*count,2 if h>1 else 1,.512)
    _garden_bay(f,93.23,101.573,2)
    for a,b in zip((104.971,111.851,118.733,125.614,132.495,139.376),
                   (111.851,118.733,125.614,132.495,139.376,146.257)):
        _garden_bay(f,a,b,2)
    _garden_bay(f,149.863,158.79,2)
    for c in (93.129,158.872):
        _clad(f,c-.192,c+.192,.119,H6,.822,'#cdd1c8',1,10,.858)
    # The west-facing vertical slots are darker than the shallower
    # clerestories of the raised central spine. Cap both cut edges.
    for a,b,H in ((101.561,104.979,17.433),(146.255,149.874,17.172)):
        u=(a+b)*.5
        g.box((CUT-162.103)*.5,(H+H6)*.5,u,CUT+162.103,H-H6,b-a,'#c4cac7')
        g.box((CUT-162.899)*.5,H+.052,u,CUT+162.899,.16,b-a+.13,'#d4d7cf')
        _clad(f,a,a+.573,.123,H,.902,'#d1d4cd',1,12,.953)
        _clad(f,b-.559,b,.123,H,.902,'#d3d6cc',1,12,.946)
        _clad(f,a+.573,b-.559,H-1.263,H,.896,'#d7d8ce',2,1,.888)
        w=b-a-1.108
        f.block(u,7.991,.229,w,15.689,.253,'#414b4c')
        for k in range(8):
            lo=.303+(H-1.68)*k/8
            hi=lo+(H-1.68)/8
            for sign in (-1,1):
                f.pane(u+sign*w*.25,(lo+hi)/2,.37,w/2-.089,hi-lo-.104,
                       'pane:#3a505b' if (k+sign)%3 else 'pane:#425b67')
            f.block(u,hi-.042,.402,w-.017,.064,.106,FRAME)
        f.block(u,(H-1.018)/2,.452,.081,H-1.608,.152,'#485858')
        f.block(u,.349,.604,w,.373,.617,'#a6aca4')
    g.begin('JK211 and JK212 | low roof, end cladding and sill lines')
    for z,bearing in ((93,'north'),(159,'south')):
        edge=_Face(g,0,z,bearing)
        a,b=((-CUT,162.687) if bearing=='north' else (-162.692,CUT))
        _clad(edge,a,b,.154,H6,.248,'#c8cac6',7,11,.298)
        edge.block((a+b)/2,.449,.277,b-a,.556,.168,'#899088')
        edge.block((a+b)/2,H6-.105,.259,b-a,.147,.125,'#d1d4ca')
        edge.block(a+.13 if bearing=='north' else b-.13,10.501,.154,.281,20.766,.334,'#c4c9c7')
    for z,Z,colour in ((93.,101.574,'#717873'),(104.98,135.017,'#c2c1b5'),
                       (135.026,146.252,'#757c78'),(149.877,159.018,'#c8c7bd')):
        g.tile([-162.661,z,CUT,Z],H6+.018,colour)
        g.box(-162.637,H6+.107,(z+Z)/2,.221,.235,Z-z,'#d6d9d0')
        for a in (z+.058,Z-.061):
            g.box((-162.726+CUT)/2,H6+.104,a,CUT+162.726,.207,.143,'#bcc2bc')
        for x in np.arange(-161.61,CUT,1.513):
            g.flat(x,(z+Z)/2,.034,Z-z-.218,H6+.026,'#979d99')
    # Keep the parking spaces and the existing line of pedestrian trees.
    g.poly(rect(-165.691,93.466,-162.035,158.918),.171,'tile:#b7b9af',.235)
    for z in np.arange(94.872,158.58,1.584):
        g.flat(-164.217,z,2.692,.019,.181,'#999d99')
    for z in (103.261,148.101):
        g.flat(-164.087,z,2.982,.265,.188,'#d1d0c6')


def _upper_return(s):
    # The formerly generic strip behind the park is visible above the low
    # roof. The two images place only its upper part, so leave the rest.
    def old(m,t,l,h,c):
        return ((l[:,0]>-136.2)&(h[:,0]<-136.073)&(l[:,2]>95.39)&(h[:,2]<114.61)&
                (l[:,1]>20.59)&(h[:,1]<31.48))
    start=len(s.strip)
    s.edit({53,54},old,'shahe-seven-upper-west-slots')
    n=sum(row['removed'] for row in s.strip[start:])
    assert n==192,n
    g=s.static
    g.begin('JK213 | upper west wall visible beyond the garden')
    f=_Face(g,-136.,0,'west')
    for a,b in ((94.026,103.874),(106.102,116.027)):
        _clad(f,a,b,20.536,32.647,.481,'#c7cdc9',7,9,.556)
    f.block(104.988,26.517,.186,2.271,12.074,.282,'#31464b')
    for i in range(6):
        y=21.556+i*1.958
        for d in (-.538,.538):
            f.pane(104.988+d,y,.341,.999,1.83,'pane:#35474f')
        f.block(104.988,y+.953,.351,2.174,.059,.078,FRAME)
    f.block(104.988,26.577,.374,.066,11.912,.113,FRAME)
    f.block(104.988,32.515,.281,2.255,.283,.536,STONE)
    f.block(105.068,32.746,.307,22.078,.148,.492,'#d0d3cc')


def catalog(byid,add,ref,pose):
    three,four,five,six=[byid[k] for k in ('JK209','JK210','JK211','JK212')]
    three['facade']='西端的宽墙板夹着一列窄窗，南侧与二号实验楼相接。往北看，四号楼西端的屋面更低。'
    three['limits']='西侧一列窄窗的上半部见于校方斜俯图背景，树梢以下的窗格按相邻开口推定。保留原模型的屋面高度与东向入口。'
    four['facade']='西端短翼比靠近连廊的楼体低。朝西的浅色墙面上有横向窄窗，底层向内退，檐下有细柱和台阶。'
    four['roof']='西端短翼是平顶，向东接较高的主体屋面。北侧两条连廊通向五号实验楼。'
    four['limits']='校图与西面斜俯图能辨认西端高差和横缝。短翼檐高约十三至十四米，为照片拟合值。树后底层按原有门组退入檐下，门扇与进深尚缺正面照片。'
    five['facade']+='西端的窗带与六号实验楼相连。'
    six['facade']+='朝西区花园的一边有两道高出的竖窗，中间是带浅色边框的横向窗组。'
    six['roof']='临花园侧比内院一侧低。靠北和靠南的两处窄体高出低翼，原有屋面纵向条带留在内侧。'
    byid['JK213']['limits']+='花园方向只核对西端露出低屋面的部分，下面的墙面沿用原模型。'
    for item in (five,six):
        item['limits']+='临花园的低翼和竖窗按全景、斜俯图与航片定位，树冠遮挡的中段窗格为估计。'
    ref('SH.WEST.PROFILE',SRC['hill']['title'],SRC['hill']['url'],SRC['hill']['observation'],'2022')
    for item in (three,four,five,six,byid['JK213']):
        if 'SH.WEST.PROFILE' not in item['sourceIds']:
            item['sourceIds'].append('SH.WEST.PROFILE')


def build(s):
    if s.key!='shahe':
        return []
    stats=_boundaries(s)
    assert stats=={'3':240,'4':1440,'56':2330,'keptFrames':356,'movedPortal':234,
                   'clip':492,'cube':12,'roofStrips':9},stats
    for fn in (_three,_four,_garden):
        fn(s.static)
    _upper_return(s)
    s.notes.append(dict(section='Shahe | west ends opposite the garden',evidence=FILE,
        retained=stats,note='只裁短靠花园的两个低顶。保留东侧院墙、原连廊和四号楼西端门组，门组随底层退进整体平移。'))
    rows=[
        ('JK209','西端墙上的窄窗','three',[-167.238,10.507,237.65],[-184.336,7.81,247.103],66,1.35,'hill',
         '三号楼西端的浅色墙板中间有一列窄窗。在俯视图中上方几处开口较清楚，靠地面的窗格按相同节奏推定。'),
        ('JK209','从西边看三号和四号实验楼','gap',[-157.19,8.957,216.744],[-207.517,30.615,214.661],43,1.44,'hill',
         '面向东侧，两栋楼之间有一条东西向横路。左侧的四号楼西端较低，右侧三号楼端墙上是一列窄窗。'),
        ('JK210','窄横窗和内退的底层','four',[-173.826,7.068,188.815],[-180.418,4.231,183.981],71,1.39,'hill',
         '四号实验楼西端向车道挑出，浅色端墙偏北有一段窄横窗。树后底层看不完整，门组沿用旧模型的相对位置。'),
        ('JK210','低翼接到连廊的转折','low',[-156.99,13.661,188.935],[-199.996,38.53,228.396],41,1.49,'aerial',
         '从花园上空看，四号楼西端的平屋顶低于东侧。南北两边的连廊和横路仍沿用校图轮廓。屋面高差按斜照估计。'),
        ('JK210','西端檐下的台阶','door',[-171.292,2.345,198.198],[-179.83,1.834,195.719],48,1.36,'hill',
         '柱子立在挑出的上层楼板下面，后方是内退的门组和短台阶。树冠挡住了门前细部，门扇和台阶沿用原模型。'),
        ('JK212','西区花园望向两道竖窗','garden',[-162.467,9.53,125.5],[-212.48,14.693,131.293],46,1.53,'park',
         '从西边花园朝东看，低翼上有两处高出的白色窗框。横向窗组沿停车带延伸，靠北是六号楼。'),
        ('JK212','北端竖窗与灰窗间板','north-slot',[-162.649,9.008,106.184],[-178.314,3.852,99.372],54,1.42,'park',
         '白色外框抱住深色竖窗，旁边的灰色窗间板退在浅色横梁背后。树后中段的窗格按两侧可见部分拟合。'),
        ('JK211','靠五号楼的南端竖窗','south-slot',[-162.682,8.226,147.934],[-178.197,4.057,155.633],54,1.39,'park',
         '往南靠近五号楼，西墙再次抬高。竖窗旁的宽窗退在石材边框后方，顶面颜色参考俯视影像。')]
    return [dict(id=bid,title=title,code='refine-obs-courtsh4-'+code,target=t,eye=e,
            fov=fov,aspect=aspect,url=SRC[src]['url'],sourceTitle=SRC[src]['title'],description=note)
            for bid,title,code,t,e,fov,aspect,src,note in rows]
