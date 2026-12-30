"""Lab 1, west face and the waterside path round to the Lab 3 opening."""
import numpy as np
from sitekit import ROOT, read, rect, sh, LineString, Polygon, smooth
from second_hz import _Face, _tilt
from final_hz import _south_labs
from observed_verges import vertical_groups
from ground_hz import retire, YELLOW
from ground_hz2 import C,OUT,y as ramp
from ground_hz3 import CYAN

FILE='evidence/ground-hz4.json'
RIM=C+OUT
FLAT=122.762
TILE=.217
BLUE=.231


def _replace(s):
    # Keep the projecting fin array, roof guard and main structural shell.
    # Isolate the original two tall ground courses and the glazed sheets
    # and four generic open lights, including their matching bottom rails.
    def pick(m,t,lo,hi,c):
        x,y,z=lo.T
        X,Y,T=hi.T
        inside=(z>390.184)&(T<421.979)
        if m==71:return inside&(x>132.495)&(X<132.91)&(y>.319)&(Y<23.282)
        lower=(x>132.849)&(X<132.884)&(y>.261)&(Y<4.298)
        light=(x>132.47)&(X<132.55)&(y>13.55)&(Y<21.16)
        return inside&(lower|light)
    start=len(s.strip)
    s.edit({70,71},pick,'Hangzhou | west end of laboratory 1')
    counts={k['mat']:k['removed']for k in s.strip[start:]}
    if counts!={70:86,71:228}:raise ValueError(('Original L1 west panes',counts))
    def old(p):
        x,y,z=p.min(0)
        X,Y,T=p.max(0)
        return x>224.09 and X<229.594 and z>424.08 and T<437.928 and Y<.16
    n=retire(s.static,_south_labs,'hz-final-L1-L4',old)
    assert n==6,n
    return {**{str(m):n for m,n in counts.items()},'formerCrossing':n}


def _return(g):
    g.begin('hz-lab1-recessed-west-glass')
    f=_Face(g,133.,0,-2)
    # Sixteen tall bays between the retained structural fins. The upper
    # awning lights appear in groups in the southwest panorama close-up.
    openlights={1:(1,2,3),3:(2,3)}
    for k in range(16):
        z=391.3+k*1.96
        for j in range(5):
            base=4.45+j*3.766
            f.pane(z,base+1.883,.112,1.932,3.744,
                   ('#617d89','#62828e','#617984','#526e7c')[(k*3+j)%4])
            # Lower safety rail and high transom on the recessed glazing.
            for h,w in ((.797,.073),(2.636,.086)):
                f.box(z,base+h,.176,1.762,w,.14,'#a1afb1')
            for u in np.linspace(z-.704,z+.704,7):
                f.pane(u,base+.454,.163,.022,.624,'#7f8c8e')
            if k in openlights.get(j,()):
                f.pane(z,base+2.885,.21,1.459,.496,'#2f4347')
                _tilt(f,z,base+2.993,.245,1.433,.671,.486)
            if j==0 or k in (1,2,3,10,11,12):
                f.pane(z,base+3.382,.204,1.682,.044,'#93a5ae')
    # Through the trees the bottom of the curtain has much finer horizontal
    # divisions than the other floors, with two lighter tilted panels.
    edges=np.linspace(390.25,421.75,16)
    levels=(.284,1.738,2.641,3.445,4.218)
    for a,b in zip(edges,edges[1:]):
        for j,(y,Y) in enumerate(zip(levels,levels[1:])):
            f.pane((a+b)/2,(y+Y)/2,.103,b-a-.032,Y-y-.014,
                   ('#657d83','#506a73','#486672','#718587')[j])
    for i,p in enumerate(edges):
        f.box(p,2.28,.149,.078,3.988,.129,'#82939b')
    for y in levels:
        f.box(406.,y,.206,31.576,.066,.098,'#8899a0')
    for y in (2.213,3.044):
        _tilt(f,404.003,y,.242,1.927,.753,.292)


def _stripe(g,route,w,h,paint):
    edge=LineString(smooth(route,3)).simplify(.009)
    band=edge.buffer(w/2,quad_segs=4,cap_style='flat',join_style=2)
    g.poly(band,h,paint)
    return edge


def _turn(g):
    g.begin('hz-lab1-southwest-turn')
    # Both ends meet the existing north/south walkway and the long
    # riverside path. The flank opens onto the blue strip, not the lawn.
    east=[(119.704,409.127),(119.704,415.342),(120.096,419.247),
          (123.698,424.001),(129.092,427.542),(134.836,428.768)]
    bend=_stripe(g,east,5.694,TILE,'tile:#bdbfc2')
    for d in np.arange(.73,bend.length-2.019,.943):
        a=bend.interpolate(d-.28)
        b=bend.interpolate(d+.28)
        theta=np.arctan2(b.y-a.y,b.x-a.x)
        u,v=-np.sin(theta)*2.739,np.cos(theta)*2.739
        p=bend.interpolate(d)
        g.stroke(p.x-u,p.y-v,p.x+u,p.y+v,.227,.071,'#91989e')
    edge=bend.offset_curve(-2.784).simplify(.003)
    g.poly(edge.buffer(.048,cap_style='flat',join_style=2),.229,YELLOW)
    # The narrow pavement beside the road continues to the beginning of
    # the ramp, then to its graded sidewalk. All four corners have support.

    g.quad((107.915,.249,410.489),(110.259,.249,410.489),
           (110.709,.377,414.84),(107.908,.377,414.84),'#b3b6b4')
    for q,p in ((107.931,107.928),(110.266,110.71)):
        g.quad((q,.179,410.492),(q,.251,410.492),
               (p,.379,414.84),(p,.169,414.84),'#aeb2ae')


def _mount(x,z):
    return TILE+(ramp(z)+.137-TILE)*max(0.,min(1.,(FLAT-x)/(FLAT-RIM)))


def _mount_path(g):
    g.begin('hz-lab1-ramp-link')
    v=np.linspace(RIM,FLAT,15)
    z=np.array([426.199,427.969,429.649,431.379])
    base=[(426.199,427.969,'tile:#b9bdbc'),(427.969,429.649,'walk:'+CYAN),
          (429.649,431.379,'tile:#bdbfbc')]
    def patch(a,b,u,v,h,c):
        g.quad((a,_mount(a,u)+h,u),(a,_mount(a,v)+h,v),
               (b,_mount(b,v)+h,v),(b,_mount(b,u)+h,u),c)
    for a,b in zip(v,v[1:]):
        for u,w,c in base:patch(a,b,u,w,0.,c)
        for i in (0,-1):
            q=z[i]
            g.quad((a,.11,q),(a,_mount(a,q),q),(b,_mount(b,q),q),(b,.11,q),'#a7adaa')
        for q in z[1:3]:patch(a,b,q-.033,q+.033,.01,'#f2f0dc')
    for u in np.arange(RIM+.297,FLAT-.191,1.013):
        patch(u,u+.475,428.758,428.841,.015,'#ebede6')


def _promenade(g):
    g.begin('hz-laboratories-waterside-walk')
    # This side is visible looking east from the gate. The east return is
    # limited by the lab footprint on the inside and the canal on the outside.
    south=[(FLAT-.011,428.793),(246.308,428.793),(255.369,428.793),
           (260.844,427.062),(264.187,422.139),(265.009,416.872),
           (265.009,304.149)]
    _stripe(g,south,5.114,TILE-.002,'walk:#b9bdba')
    # The stripe ends next to the laboratory. At the corner it meets the
    # ramp link in the middle of the paving.
    blue=[(FLAT-.008,428.809),(167.53,428.809),(208.637,428.809),
          (244.973,428.809),(256.397,428.809),(260.421,426.282),
          (263.278,421.512),(263.244,413.869),(263.244,306.219)]
    r=_stripe(g,blue,1.68,BLUE,'walk:'+CYAN)
    for i in (-1,1):
        g.poly(r.offset_curve(i*.754).simplify(.004).buffer(.033,cap_style='flat',join_style=2),.239,'#d0e4db')
    for h in np.arange(.682,r.length-.449,1.63):
        u,v=r.interpolate(h-.315),r.interpolate(h+.315)
        g.stroke(u.x,u.y,v.x,v.y,.246,.073,'#e0e8dd')
    for x in np.arange(134.,252.,1.017):
        for z in (426.909,430.675):
            g.flat(x,z,.025,1.151,.225,'#9ca2a6')
    for z in np.arange(306.829,418.35,1.137):
        g.flat(265.762,z,3.284,.021,.224,'#9da4a4')
    # Keep the two verified openings on the east and the south. Use
    # shallow tapered pads to join the stone paving beneath the two links.
    g.quad((224.118,.141,423.42),(229.663,.141,423.42),
           (229.663,.217,426.235),(224.118,.217,426.235),'tile:#babdb7')
    g.quad((261.271,.164,339.154),(261.271,.164,342.195),
           (262.484,.226,342.195),(262.484,.226,339.154),'tile:#969997')


def _terrain(s):
    g=s.static
    g.begin('hz-lab1-riverbank')
    # The existing outer canal is oblique to the building. Follow the
    # actual northern edge of that mesh instead of a constant-z waterline.
    bank=Polygon([(110.718,410.477),(132.923,410.477),(132.923,422.12),
                  (261.272,422.121),(261.278,306.251),(267.813,306.25),
                  (267.911,420.368),(264.691,429.877),(258.879,442.896),
                  (110.718,443.048)])
    bank=bank.difference(rect(223.864,422.103,232.771,426.284)).difference(
         rect(261.222,335.914,262.531,345.018))
    g.poly(bank,.181,'lawn:#82a459',.312)
    g.quad((107.973,.152,410.485),(110.742,.152,410.485),
           (110.742,.152,414.854),(107.973,.152,414.854),'lawn:#85a959')
    # The narrow waterside walk in the gate view is edged by a short rail
    # near the abutment and grasses farther east.
    def shore(x):return 443.094+(261.20572-x)*.0071301
    for x,t in ((110.718,189.247),(189.247,257.788)):
        z,Z=shore(x),shore(t)
        g.quad((x,.311,z-.726),(x,.209,z+.093),(t,.209,Z+.093),(t,.311,Z-.726),'lawn:#7d8f40')
        g.quad((x,.319,z-.727),(t,.319,Z-.727),(t,.319,Z-2.242),(x,.319,z-2.242),'walk:#bfbeb4')
        g.quad((x,.181,439.868),(x,.313,z-2.239),(t,.313,Z-2.239),(t,.181,439.868),'lawn:#85a347')
    for x in np.arange(111.164,257.22,1.549):
        g.flat(x,shore(x)-1.48,.029,1.467,.327,'#9f9f9b')
    u,v=110.881,124.791
    for x in np.linspace(u,v,10):
        g.box(x,.723,shore(x)-.845,.047,.846,.051,'#687573')
    for h in (.543,.779,1.094):
        g.beam((u,h,shore(u)-.845),(v,h,shore(v)-.845),.05,.042,'#889595')
    for i,x in enumerate(np.arange(114.726,252.821,6.719)):
        z=shore(x)-.066
        g.orb(x,.311,z,.63,.287,.412,('#b2a383','#bba580','#b69c7b')[i%3],7,3)
        for j in range(4):
            g.orb(x+.991+j*.359,.367,z-.263-.071*np.cos(j*2.119),.429,.285,.307,
                  ('#647d38','#6c843e','#7b9145','#879844')[j],6,3)
    # Remap only the 13 old crowns in the blue path, two by the
    # return, and three conflicting roots along the river bank.
    moved=[]
    offsets={i:(float(s.inst[3][i,0]),432.931+(i%3)*.464) for i in range(913,925)}
    offsets.update({913:(132.743,424.29),914:(140.387,424.61),
                    918:(189.381,424.53),922:(233.136,432.817),
                    925:(260.439,432.342),319:(268.131,362.53),
                    405:(268.357,346.663),381:(256.391,434.385),
                    92:(258.395,436.615),348:(130.698,433.148)})
    for members in vertical_groups(s.key,s.inst):
        node,i=members[0]
        if node!=3 or i not in offsets:continue
        x,_,z=s.inst[node][i]
        assert (110<x<268 and 345<z<438), (i,x,z)
        for j,k in members:s.inst[j][k,[0,2]]=offsets[i]
        moved.append(i)
    assert set(moved)==set(offsets)
    standards=s.places['Street standard']
    lamps=[]
    for i,(x,h,z,a,k) in enumerate(standards):
        if 111.<x<257. and abs(z-437.188)<.001:
            standards[i]=(x,.181,z,a,k)
            lamps.append(i)
    # Small curved planting bed visible between the main bend and bridge.
    hedge=LineString(smooth([(112.141,418.682),(113.783,422.641),(115.937,424.161),
                             (119.104,424.553),(121.164,425.086)],2))
    g.poly(hedge.buffer(.764,quad_segs=3),.202,'lawn:#6a8930',.071)
    for q in np.linspace(.2,hedge.length-.22,32):
        p=hedge.interpolate(q)
        s.place('Privet',p.x,.202,p.y,q,1.393)
    for x,z in ((127.636,413.177),(128.591,419.883),(117.413,424.067),
                (113.495,415.581),(146.571,424.63),(169.493,424.758)):
        s.place('Braced sapling',x,.18,z,x+z,1.232)
    return moved,lamps


def build(s):
    if s.key!='hangzhou':return []
    removed=_replace(s)
    g=s.static
    _return(g)
    _turn(g)
    _promenade(g)
    _mount_path(g)
    trees,poles=_terrain(s)
    assert len(poles)==5,poles
    s.notes.append(dict(section='Hangzhou | south laboratory end and waterside path',
                  evidence=FILE,retired=removed,trees=trees,poles=poles,
                  note='保留西翼大框架，校正外开扇、底层横档和桥头缓坡。蓝色步道绕过实验楼西南角，接入楼前铺地。'))
    src=read(ROOT/FILE)['sources']['gallery']
    rows=[
        ('L1','实验楼西南角与滨河步道','bend',[124.473,1.725,417.227],[116.785,23.416,393.875],56,1.57,
          '从实验二号楼前向南看，浅色小路绕过草地上的树丛，接入南侧的蓝色步道。'),
        ('L1','玻璃转角的外开窗','windows',[132.763,11.799,399.968],[119.861,14.604,388.281],42,1.56,
          '连廊南边的竖向窗肋之间，有几扇相邻的小窗向外撑开。再往下看，首层玻璃分成四段。'),
        ('L1','蓝色步道和深色横条','blue',[124.008,1.256,427.955],[113.613,3.452,430.465],55,1.56,
          '走过桥头向东看，一条带白色虚线的蓝色步道贴着河岸延伸，实验楼前的条纹小路在这里汇入。'),
        ('L1','河岸石块和桥侧的低栏','shore',[117.559,1.541,442.942],[139.647,4.959,450.844],47,1.57,
          '靠河一侧还有一道窄路，浅色低栏在桥边收住。蓝色步道和水面之间留着树带、石块和低矮的灌木。'),
        ('L3','东侧步道与短桥下的通道','east',[257.676,2.045,340.338],[267.131,3.133,345.037],57,1.55,
          '从东侧看向内院，短桥下的通道接到沿楼步道。两端转角能看到蓝色铺装，中间路段的颜色和宽度按航片及连续关系估计。')]
    return [dict(id=id,title=t,code='refine-obs-groundhz4-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=src['url'],sourceTitle=src['title'],description=d)
            for id,t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    for id in ('L1','L3'):
        b=byid[id]
        text=('校正西侧窗格、成组外开扇及首层玻璃，接回桥边的蓝色步道和沿河窄路。' if id=='L1'
              else '沿楼步道接到实验三号楼短桥下方，沿河一侧向南转向实验一号楼。')
        b.update(geometryUpdated=True,latestChange=text,work=b.get('work','')+text,
            review=b.get('review','')+text,limits=b.get('limits','')+'步道色带依两个转角全景。东侧中段被楼体遮挡，按楼边、航片和两端衔接估计，未确认沿途通行情况。')
        alias=(['实验楼滨河步道','实验一号楼西南角','南实验楼蓝道'] if id=='L1' else ['实验楼东侧步道'])
        b['aliases']=list(dict.fromkeys([*alias,*b.get('aliases',[])]))
        b['sourceIds']=list(dict.fromkeys(['HZ.VRP','HZ3.SW',*b['sourceIds']]))
