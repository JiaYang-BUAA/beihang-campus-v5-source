"""A5 west garden. Ground-level approach between the two faculty buildings."""
import numpy as np
from sitekit import ROOT, read, rect, sh, Point, LineString, smooth
from final_hz import _teachers
from ground_hz import retire
from observed_verges import vertical_groups

FILE='evidence/ground-hz5.json'
Z=-343.50
N,S=Z-3.025,Z+3.025
CROSS=198.06
WALK=.217
ROOTS=((211.93472,-347.6057),(236.91,-349.72))


def _wells(radius):
    return sh.union_all([Point(x,z).buffer(radius,quad_segs=5)for x,z in ROOTS])


def _former(p):
    # Preserve the earlier A5 door positions, threshold, projecting canopy,
    # side glazing, A3 access pad and the entire north/south plate at x=196.7.
    x,y,z=p.min(0)
    X,Y,T=p.max(0)
    return x>198.044 and (X<242.131 or (x<241.25 and X<242.45)) and z>-351.24 and T<-335.59 and Y<1.32


def _garden(s):
    g=s.static
    g.begin('hz-a5-garden-turn')
    # The north drive curves towards the porch in the ground panorama.
    # Use the overhead image only to approximate the turn behind the trees.
    loop=LineString(smooth([(CROSS,-354.57),(217.25,-354.57),
                            (222.71,-354.57),(226.917,-351.384),
                            (228.075,-348.688),(228.075,-347.107)],3)).simplify(.024)
    drive=loop.buffer(1.972,cap_style='flat',quad_segs=4)
    corner=rect(CROSS,-356.535,207.32,-346.528)
    inner=rect(202.855,-348.13,207.67,-346.52).buffer(4.54,quad_segs=9)
    drive=drive.union(corner.difference(inner))
    # Close only the near edge of the corner, below the short diagonal
    # connection to the old portico. No asphalt crosses the entrance axis.
    return_corner=rect(CROSS,-361.171,204.63,-356.506)
    margin=Point(204.697,-361.19).buffer(4.674,quad_segs=12)
    drive=drive.union(return_corner.difference(margin)).simplify(.006)
    north=rect(CROSS,-362.18,242.978,-341.892)
    ground=north.union(rect(210.91,-342.1,242.977,-332.007))
    g.poly(ground.difference(_wells(.759)),.131,'lawn:#80a04e',.208)
    # Two retained tree wells reach the old lawn below the new edging.
    # The stem and crown keep their original heights at both locations.
    for x,z in ROOTS:
        def ring(r,h):
            return [(x+r*np.cos(a),h,z+r*np.sin(a))for a in np.arange(20)*np.pi/10]
        inner=ring(.436,-.061)
        outer=ring(.719,.178)
        for i in range(20):
            g.quad(inner[i-1],inner[i],outer[i],outer[i-1],'#796442')
    g.poly(drive,.144,'road:#646a6b')
    edge=drive.buffer(.139,quad_segs=3).difference(drive).intersection(north)
    g.poly(edge,.152,'#d9d8ce')
    g.tile((225.78,-364.01,230.427,-356.841),.159,'walk:#b9b8af')
    # Rectangular grates at the two converging curb lines.
    for x,z in ((198.51,-347.183),(199.389,-346.027)):
        g.flat(x,z,.538,.746,.198,'#758583')
        g.border(x,z,.599,.827,.204,.069,'#b6b9b1')
        for i in range(8):
            g.flat(x,z+(i-3.5)*.09,.528,.038,.208,'#a3b1b1')
    g.flat(198.302,Z+.26,.091,5.511,.226,'#dcb33d')
    # Old fixed V2 trees have their own trunks. Only their shallow root
    # plates need support. Do not detach the static forks from their crowns.
    for x in (203.,217.,231.):
        g.poly(Point(x,-348.).buffer(.814,quad_segs=4),.266,'#81755b',.176)
        g.arc(x,-348.,.803,.273,.064,'#a7a07f',n=16)
        g.post(x,-348.,.083,.414,.153,'#70664e',8)
    # Move paired trees clear of both bends and the seat.
    target={943:(199.511,-348.271),945:(223.388,-349.617)}
    moved=[]
    for members in vertical_groups(s.key,s.inst):
        node,i=members[0]
        if node!=3 or i not in target:continue
        x,y,z=s.inst[node][i]
        assert 198.<x<225. and -350.91<z<-347.,(i,x,z)
        assert Point(x,z).distance(drive)<(.29 if i==943 else .356),(i,x,z)
        assert not sh.intersects_xy(drive.buffer(.64),*target[i])
        for j,k in members:s.inst[j][k,[0,2]]=target[i]
        moved.append(i)
    assert set(moved)==set(target)
    return moved


def _paving(g):
    g.begin('hz-a5-limestone-approach')
    # Wider, pale courses with occasional dark inserts replace the single
    # narrow strip. Do not cover the existing door mat.
    edges=(CROSS,213.886,224.796,232.094,240.77,242.504)
    segments=((N,S),(Z-3.683,Z+3.683),(Z-3.69,Z+3.69),
              (Z-3.701,Z+3.701),(Z-3.612,Z+3.612))
    shades=('#c5bdb0','#d2cabe','#c9bfb1','#c9beb1','#d4ccbf','#cbc5b7')
    for j,((x,t),(a,b)) in enumerate(zip(zip(edges,edges[1:]),segments)):
        g.tile((x,a,t,b),WALK,'walk:#a9a496')
        uu=np.linspace(x,t,round((t-x)/1.216)+1)
        vv=np.linspace(a,b,7 if j==0 else 9)
        for i,(u,v) in enumerate(zip(uu,uu[1:])):
            for k,(z,T) in enumerate(zip(vv,vv[1:])):
                key=(i*11+3*k+2*k*i+j*3)%len(shades)
                col=shades[key]
                if (7*i+3*k+5*j)%31==3:col='#af9f8b'
                g.tile((u+.011,z+.009,v-.011,T-.009),.228,'tile:'+col)
        for z in (a+.068,b-.068):
            g.flat((x+t)/2,z,t-x-.022,.092,.235,'#897966')
    # A visible short strip of slightly different stone before the doors.
    g.flat(241.495,Z,1.166,4.718,.247,'#5f6a69')
    for i in range(13):
        g.flat(240.98+i*.084,Z,.022,4.698,.252,'#87908d')
    # The entrance threshold and the central north/south walk are retained.
    g.quad((197.991,.163,N),(198.29,.231,N),(198.29,.231,S),(197.991,.163,S),'#ccc3b4')


def _seat(g,x,z,w,d,axis,sign):
    # Narrow warm timber strips wrap one end of each lower, pale stone seat.
    def box(u,y,p,a,h,b,c):
        if axis:g.box(x+p,y,z+u,b,h,a,c)
        else:g.box(x+u,y,z+p,a,h,b,c)
    box(0,.348,0,w-.123,.392,d-.127,'#a5a6a1')
    box(0,.572,0,w,.117,d,'#c3c4be')
    L=.485*w
    start=(w-L)*.5*sign
    count=max(5,round(L/.174))
    for k in range(count):
        drift=(k+.5)*L/count-L/2
        box(start+drift,.653,-.006,L/count-.008,.074,d+.029,
            '#96624a' if k%3 else '#9b674f')
        box(start+drift,.483,-d/2-.017,L/count-.011,.324,.054,'#8c5941')
    # Two stone joints stop short of the timber section.
    for i in (.145,.374):
        box(-sign*i*w,.635,0,.013,.012,d-.019,'#8a8d88')


def _beds(s):
    g=s.static
    g.begin('hz-a5-staggered-beds')
    # The three low assemblies are staggered across the path, leaving a
    # continuous centre line. The two stone bases nearest the door are
    # already in the V4 shell. Restore just the slatted portions there.
    _seat(g,211.312,-340.317,4.786,.761,False,1)
    _seat(g,216.016,-346.886,4.221,.873,True,-1)
    _seat(g,221.748,-340.237,3.441,.816,True,1)
    for z in (-347.86,-339.18):
        for i in range(12):
            x=233.817+i*.162
            g.box(x,.729,z,.156,.082,1.211,'#9e7056' if i%3 else '#97684e')
    # Frame the garden around the two original trunks. The red leaves are
    # visible together with the low seats in the eastward panorama.
    for x,z,scale in ((214.893,-347.695,1.39),(223.041,-339.642,1.444)):
        s.place('Dwarf maple',x,.181,z,.617*x,scale)
    for x,z,scale in ((207.534,-348.63,.99),(209.876,-336.78,1.041),
                      (216.93,-359.116,1.057),(239.246,-338.347,1.211)):
        s.place('Braced sapling',x,.138 if z<-341.89 else .12,z,x*.391,scale)
    # Low groundcover occupies the breaks between the seats. Keep the
    # central route clear, and leave the older A2 planting undisturbed.
    beds=(rect(200.737,-351.38,215.455,-346.617),
          rect(216.716,-350.465,223.885,-347.262),
          rect(222.288,-339.721,231.64,-337.466),
          rect(232.32,-350.991,240.998,-348.578),
          rect(212.816,-339.807,221.22,-336.513))
    for j,bed in enumerate(beds):
        pad=bed.buffer(-.369).buffer(.362,quad_segs=4)
        g.poly(pad.difference(_wells(.719)),.178 if j not in (2,4) else .17,'lawn:#79963d',.117)
    for i,(x,z) in enumerate(((202.04,-347.27),(205.176,-348.84),(206.479,-348.703),
                 (208.376,-347.729),(215.161,-348.037),(217.853,-347.631),
                 (221.947,-338.975),(223.28,-338.614),(225.465,-338.576),
                 (226.927,-338.297),(215.076,-337.145),(219.163,-337.743),
                 (233.543,-349.201),(239.519,-349.631),(235.81,-349.255))):
        s.place('Privet',x,.163,z,x*1.052,1.302+.221*np.sin(i))
    for j in range(16):
        if j==12:continue  # Retained trunk at (211.935, -347.606).
        x=200.86+j*.904
        z=-347.341+.053*np.sin(j*1.3)
        s.place('Privet',x,.171,z,j*1.397,.927+.179*np.cos(j))
    # The rounded low crowns sit above low stems, not on the paving.
    for x,z in ((205.997,-350.365),(224.812,-337.984),(237.975,-337.23)):
        g.post(x,z,.033,1.209,.074,'#655b42',7)
        for j in range(5):
            r=.396 if j<4 else .051
            u=x+r*np.cos(j*1.571)
            v=z+r*np.sin(j*1.571)
            h=1.07+.122*np.sin(j*3.561) if j<4 else 1.54
            g.pipe((x,.831,z),(u,h+.198,v),.036,'#6d5b48',6)
            s.place('Privet',u,h,v,1.819*j,1.51+.124*np.cos(j))




def build(s):
    if s.key!='hangzhou':return []
    n=retire(s.static,_teachers,'hz-final-A5',_former)
    assert n==946,n
    moved=_garden(s)
    _paving(s.static)
    _beds(s)
    s.notes.append(dict(section='Hangzhou | teacher centre west garden',evidence=FILE,
                   replaced=n,trees=moved,
                   note='保留原 A5 门位、A3 西南角架空廊和十字路西侧庭院，补弯道、暖灰拼砖和错列的石木坐凳。'))
    src=read(ROOT/FILE)['sources']['gallery']
    rows=[
       ('A5','从公寓间的小路看教师发展中心','garden',[229.374,2.173,-343.131],[196.593,1.91,-343.447],54,1.54,
        '穿过南北向的小路，暖灰色拼砖向东铺到两层小楼前。石木坐凳从两侧交错伸出，后面是低矮的树丛。'),
       ('A5','错开的坐凳和两株红叶小树','seats',[217.972,1.006,-343.626],[207.429,2.938,-343.199],54,1.56,
        '近处的长凳顺着路边摆放，稍远的两处矮座改为横向，石座一头包着棕色木板。'),
       ('A5','门前的铺地与玻璃横窗','entry',[242.363,3.147,-343.522],[227.285,2.419,-344.236],43,1.52,
        '走近小楼，方砖路在深色门框前接到一块灰色脚垫。二层玻璃横窗从门口向两侧展开。'),
       ('A3','从架空廊前看树池和弯道','turn',[209.591,.893,-352.893],[201.116,3.561,-362.871],51,1.51,
        '教师公寓的架空角和前庭之间有一道弯路。院里树丛后的路段被遮挡，转向按俯视图衔接。')]
    return [dict(id=id,title=t,code='refine-obs-groundhz5-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=src['url'],sourceTitle=src['title'],description=d)
            for id,t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    for id in ('A3','A5'):
        b=byid[id]
        text=('重做教师发展中心前庭的石材铺地、错列木面坐凳和两侧树池。' if id=='A5'
              else '补西南角架空廊前的弯道和通向教师发展中心的前庭。')
        b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
             review=b.get('review','')+text,
             limits=b.get('limits','')+'树后弯道、坐凳长度和栽植按全景及俯视轮廓估计，未核实通行和室内情况。')
        alias=(['教师发展中心前庭','教师公寓前庭','北区石木坐凳'] if id=='A5'
               else ['教师公寓西南角','A3 架空廊'])
        b['aliases']=list(dict.fromkeys([*alias,*b.get('aliases',[])]))
        b['sourceIds']=list(dict.fromkeys(['HZ.VRP','HZ.M',*b['sourceIds']]))
