"""Outdoor part of the court between Xueyuan Building Five and Hall One.

The glass roof is closed, the planting and paving are constructed around
it. No basement, stair access or indoor route is inferred.
"""
import json
from math import cos, sin, pi, hypot
from pathlib import Path
import numpy as np
from shapely import union_all
from sitekit import rect

SOURCE=json.loads((Path(__file__).resolve().parents[1]/'evidence/court-garden.json').read_text('utf8'))
X0,X1=150.25,178.343
Z=-424.246
Y=.194
EAST='北部附属建筑-13'
STONE='stone:#dbd8ce'
EDGE='#a6a29a'
FRAME='#32454c'
SILVER='#a0aaa8'
RIM='stone:#b8b2a3'


def _clear(s):
    def test(m,t,l,h,c):
        return (l[:,0]>178.8)&(h[:,0]<200.2)&(l[:,2]>-443.21)&(h[:,2]<-427.77)&(l[:,1]>.04)&(h[:,1]<3.42)
    n=len(s.strip)
    s.edit([59],test,'courts | previous undivided eastern roof')
    assert sum(q['removed']for q in s.strip[n:])==84


def _lightwell(s):
    g=s.static
    g.begin('Courtyard | four glazed strips and two outlined roofs')
    # Both footprints repeat in the two surveys. Exterior elevation and
    # equipment heights are approximate. Do not infer any door usage.
    for x0,x1 in ((139.046,X0),(X1,190.073)):
        mid=(x0+x1)*.5
        w=x1-x0
        h=3.318
        g.box(mid,1.562,Z,w,3.554,16.728,STONE)
        g.box(mid,.529,Z,w+.061,.722,16.804,RIM)
        g.box(mid,h+.066,Z,w+.268,.157,16.926,'#c6c3b9')
        for side in (-1,1):
            g.box(mid,h+.281,Z+side*8.313,w+.118,.444,.264,STONE)
            g.box(mid,h+.502,Z+side*8.313,w+.199,.106,.331,EDGE)
            g.box(mid+side*(w/2-.108),h+.274,Z,.235,.451,16.422,STONE)
            g.box(mid+side*(w/2-.108),h+.503,Z,.322,.084,16.383,EDGE)
            # In the low oblique image only panel breaks are visible.
            for at in np.linspace(x0+.577,x1-.556,8):
                g.box(at,2.1,Z+side*8.365,.018,2.351,.025,EDGE)
            for at in np.arange(-7.64,7.65,1.826):
                g.box(mid+side*w*.5,2.094,Z+at,.027,2.348,.023,EDGE)
        for side in (-1,1):
            g.box(mid+side*2.678,3.592,Z+side*5.894,3.572,.353,2.622,'#ada99f')
            g.box(mid+side*2.678,3.815,Z+side*5.894,3.777,.097,2.726,'#d2cec1')
            for j in range(11):
                g.flat(mid+side*2.678-1.508+j*.299,Z+side*5.894,.157,2.318,3.879,'#939796')
    x=(X0+X1)/2
    w=X1-X0
    g.box(x,.504,Z,w+.029,1.414,9.954,'stone:#9c9f97')
    g.box(x,1.213,Z,w-.013,.147,10.112,STONE)
    # The ridge and two intermediate rails form four sloping strips.
    # All glass is treated as an exterior reflection in the lightweight GLB.
    def level(u):return 2.068-.149*abs(u)
    for sign in (-1,1):
        for j in range(2):
            v0=sign*2.412*j
            v1=sign*2.412*(j+1)
            for k in range(22):
                a=X0+w*k/22
                b=X0+w*(k+1)/22
                material=('pane:#507987','pane:#547f8e','pane:#64929e','pane:#557f8f')[(j+7*k+sign)%4]
                g.quad((a,level(v0),Z+v0),(b,level(v0),Z+v0),(b,level(v1),Z+v1),(a,level(v1),Z+v1),material)
        g.box(x,1.313,Z+sign*4.85,w,.213,.145,FRAME)
        for u in (2.412,4.824):
            g.box(x,level(u)+.045,Z+sign*u,w+.022,.113,.12,FRAME)
        for k in range(23):
            at=X0+w*k/22
            g.beam((at,2.101,Z),(at,1.382,Z+sign*4.828),.141 if k%2==0 else .076,.136,FRAME)
        # Gutter, pronounced curb and low service-side glazing line.
        g.box(x,1.328,Z+sign*4.991,w,.134,.131,SILVER)
    g.box(x,2.159,Z,w,.12,.216,'#62777b')
    for x in np.linspace(X0+.293,X1-.293,19):
        g.box(x,.809,Z+6.621,.049,1.273,.052,'#535d58')
    for h in (.438,.968,1.416):
        g.box((X0+X1)/2,h,Z+6.625,w-.506,.047,.039,'#525957')


def _seat(g):
    # The central deck turns up at both ends. Short planks return down
    # the sides. The tree well is cut out, never drawn on top of wood.
    wood=['#a46850','#925740','#a7634d','#9c6049','#965941','#a96951']
    sections=[(-3.45,.023),(-3.117,.438),(-.945,.438),(-.513,.025),
              (1.763,.025),(2.104,.436),(3.119,.436),(3.45,.023)]
    def top(x):
        for (a,h),(b,k)in zip(sections,sections[1:]):
            if a-.001<=x<=b+.001:return h+(x-a)*(k-h)/(b-a)
        raise ValueError(x)
    for n,((a,h),(b,k)) in enumerate(zip(sections,sections[1:])):
        start=a
        for i in range(11):
            z=-.924+i*.168
            # Opening in the longer raised deck.
            pieces=[(start,b)] if n!=1 or i not in (3,4,5,6,7) else [(a,-2.478),(-1.722,b)]
            for m,M in pieces:
                g.quad((m,top(m),z),(M,top(M),z),(M,top(M),z+.168),(m,top(m),z+.168),wood[(2*n+i)%6])
                g.beam((m,top(m)+.003,z),(M,top(M)+.003,z),.009,.008,'#633c31')
        if n==3:continue
        for sign in (-1,1):
            z=sign*.924
            g.quad((a,.002,z),(b,.002,z),(b,k,z),(a,h,z),wood[(n+2)%6])
            for y in np.arange(.058,.436,.071):
                u=(a+(b-a)*(y-h)/(k-h)) if abs(k-h)>.05 else (a if k>.35 else b)
                left,right=(u,b) if k>h else (a,u)
                if abs(right-left)>.01:
                    g.box((left+right)*.5,y,z+.004*sign,abs(right-left),.011,.014,'#653c31')
    g.box(-2.101,.299,0,.778,.224,.863,'#504535')
    for sign in (-1,1):
        g.box(-2.096,.285,sign*.423,.762,.287,.027,wood[0])
        g.box(-2.096+sign*.387,.279,0,.028,.303,.852,wood[3])


def _tree(g):
    rng=np.random.default_rng(505)
    g.post(0,0,-.106,3.617,.082,'#807158',8)
    g.post(0,0,.144,1.269,.086,'#cfc5af',8)
    for i in range(12):
        a=i*2.39996
        t=1-i*.057
        y=1.906+i*.223
        h=1.297*t
        x,z=cos(a)*t,sin(a)*t
        g.pipe((0,min(y,3.475),0),(x*.643,y+h*.772,z*.643),.043,'#867056',5)
        for j in (-1,1):
            u=x+.284*j*t
            v=z-.202*j*t
            g.pipe((x*.643,y+h*.772,z*.643),(u,y+h,v),.022,'#867056',5)
            g.orb(u,y+h+.27,v,.674*t,.864*t+.146,.609*t,'carved:#5b733c',8,5)
            for _ in range(42):
                ang=rng.uniform(0,2*pi)
                b=rng.uniform(-1.,1.)
                width=rng.uniform(.085,.153)*t
                r=(1-b*b)**.5*t
                X=u+.729*r*cos(ang)
                Z=v+.689*r*sin(ang)
                Y=y+h+.271+b*(.881*t+.071)
                g.raw([(X-width,Y-.06,Z+.012),(X+.021,Y+.235,Z),(X+width,Y,Z-.019),
                       (X-.094,Y+.089,Z+width),(X+.069,Y+.13,Z-width)],
                      [(0,1,3),(1,2,3),(1,2,4),(4,0,1)],
                      ('#627b38','#6b8446','#85944f','#748b3a')[int(rng.integers(4))])


def _bed(g):
    # Three small inflorescences grow above each branching leaf rosette.
    # Use folded leaves and petals so the border still reads close to eye height.
    from observed_planting import _leaf
    rng=np.random.default_rng(5105)
    green=('#577531','#70893b','#698338','#86a154','#466735','#77954b')
    petals=('#bd697f','#e4a1ad','#d3788c','#e2a19c','#df789b','#ec97b3')
    for i in range(16):
        x=(i%4-1.5)*.234+rng.uniform(-.039,.039)
        z=(i//4-1.5)*.265+rng.uniform(-.045,.045)
        y=rng.uniform(.229,.355)
        g.orb(x,y*.426,z,.189,y*.62,.181,'carved:'+green[i%5],6,4)
        for j in range(13):
            t=j/13.
            a=j*2.3999+i*1.872
            _leaf(g,(x,y*(.43+.59*t),z),.036,a,.154-.062*t,.034,.043+.043*t,green[(j*2+i)%6])
        if i%3==1:continue
        a=i*2.4
        r=.055
        X=x+r*cos(a)
        Z=z+r*sin(a)
        Y=y+.143
        g.pipe((x,y*.788,z),(X,Y-.012,Z),.008,'#628639',4)
        for q in range(5):
            u=q*2*pi/5+i*2.3999
            x1=X+.042*cos(u)
            z1=Z+.042*sin(u)
            h=Y+.019*sin(q*1.345)
            g.pipe((X,Y-.027,Z),(x1,h+.004,z1),.004,'#849046',4)
            for j in range(5):
                v=2*pi*(j+.172*i)/5
                dx=.029*cos(v)
                dz=.029*sin(v)
                g.raw([(x1,h,z1),(x1+dx+.41*dz,h+.009,z1+dz-.41*dx),
                       (x1+dx*1.263,h+.018,z1+dz*1.263),
                       (x1+dx-.41*dz,h+.009,z1+dz+.41*dx)],[(0,1,2),(0,2,3)],petals[(q+i+j)%6])
            g.disk(x1,z1,.012,h+.008,'#e7bb72',5)


def _edge_planting(g,shape):
    # Grade only the lawn-facing edge. Keep the stone joints off the
    # centre of the walk and the paved threshold free of banking.
    from sitekit import tri,parts
    from shapely import points,distance
    extra=shape.buffer(1.307,quad_segs=6,join_style='mitre').difference(shape)
    extra=extra.intersection(rect(85.28,-416.896,200.662,-400.107))
    surfaces=[rect(129.,-403.337,141.,-401.98),rect(145.27,-405.318,152.78,-403.97),
              rect(165.062,-405.348,172.991,-403.965),rect(121.44,-410.972,129.213,-409.584)]
    extra=extra.difference(union_all(surfaces))
    for face in parts(extra):
        p,ix=tri(face)
        d=distance(shape,points(p))
        h=.121-.208*d
        g.raw(np.c_[p[:,0],h,p[:,1]],ix[:,::-1],'#829545')
    # Lightly scored stone pads below the four timber seats.
    for x,z,w,d in ((135.4,-407.82,15.673,8.292),(156.96,-408.732,22.847,6.332)):
        for y in np.arange(z-d*.5+.723,z+d*.5,.921):
            g.flat(x,y,w,.014,Y+.009,'#a6a59a')
        for u in np.arange(x-w*.5+.894,x+w*.5,1.841):
            g.flat(u,z,.013,d,Y+.011,'#a6a298')


def _paths(s):
    g=s.static
    g.begin('Courtyard | step-free paved surface, planting and slatted seating')
    s.kit('Fifth court | slatted seat',_seat)
    s.kit('Fifth court | sapling',_tree)
    s.kit('Fifth court | flowering ground cover',_bed)
    # A T-shaped extension to the two small covered thresholds. The
    # central walk reaches the east campus path past the wing end.
    strip=rect(104.116,-415.279,201.571,-411.717)
    zones=[strip,rect(85.259,-413.921,104.646,-411.717),rect(157.049,-412.228,160.249,-401.213),
           rect(153.633,-402.153,164.175,-399.181),
           rect(120.824,-419.71,125.038,-414.12),
           rect(127.342,-412.268,143.458,-403.399),
           rect(145.172,-411.856,168.813,-405.364),
           rect(102.215,-418.944,110.984,-413.549)]
    seats=[(132.488,-406.477,0),(140.581,-407.617,pi),
           (151.814,-409.124,0),(163.896,-407.822,pi)]
    # A separate sub-base visible along the edges prevents an apparent gap
    # near the tall grass of the inherited ground tile.
    shape=union_all(zones)
    g.poly(shape,Y,'walk:#c7c2b6',.381)
    _edge_planting(g,shape)
    g.poly(shape.difference(shape.buffer(-.115,join_style='mitre')),Y+.015,EDGE)
    for j in range(79):
        g.flat(105.07+j*1.224,-413.494,.021,3.24,Y+.012,'#a49d91')
    for z in (-414.187,-412.893):g.flat(152.48,z,95.886,.019,Y+.008,'#aca599')
    for j in range(9):g.flat(158.647,-410.932+j*1.011,2.953,.018,Y+.011,'#a5a092')
    for k,(x,z,rot) in enumerate(seats):
        s.place('Fifth court | slatted seat',x,Y,z,rot)
        s.place('Fifth court | sapling',x-2.102*cos(rot),Y+.36,z,rot+k*.976,.98+.052*k)
    for x0,x1,z in ((129.,141.,-402.661),(145.27,152.78,-404.632),
                    (165.062,172.991,-404.653),(121.44,129.213,-410.263)):
        length=x1-x0
        g.box((x0+x1)/2,-.015,z,length,.416,1.262,'#755f41')
        for sign in (-1,1):
            g.box((x0+x1)/2,.072,z+sign*.643,length+.063,.339,.071,STONE)
        for j in range(int(length/.89)):
            s.place('Fifth court | flowering ground cover',x0+.451+j*.898,Y,z,j*2.417,.973+.051*sin(j))
    # Fine low fence visible on the garden side, broken at both door pads.
    for x0,x1 in ((111.625,153.087),(164.642,177.757)):
        for u in np.linspace(x0,x1,round((x1-x0)/1.614)+1):
            g.box(u,.503,-400.367,.046,1.274,.042,'#6f8487')
        for y in (.192,1.088):
            g.box((x0+x1)*.5,y,-400.365,x1-x0,.046,.069,FRAME)
    for i,x in enumerate([116.818,134.346,148.638,167.833,183.328]):
        s.place('Lecture halls | path light',x,-.124,-410.938 if i in (0,4) else -415.819)
    # Drop to the existing east lane. Two different surface widths and
    # grades avoid the trunk at x=82.8 on the western sidewalk.
    for a,b,z0,z1,grade in ((201.571,204.274,-415.272,-411.726,.119),
                            (85.259,81.329,-413.912,-411.726,.056)):
        g.quad((a,Y,z0),(a,Y,z1),(b,grade,z1),(b,grade,z0),'walk:#c4bfb2')
        for z in (z0,z1):
            g.quad((a,Y,z),(b,grade,z),(b,-.146,z),(a,-.146,z),RIM)
        for j in range(1,4):
            at=a+(b-a)*j*.25
            g.flat(at,(z0+z1)/2,.018,z1-z0-.058,Y+(grade-Y)*j*.25+.012,'#a39f96')
    for a,b,x0,x1 in ((-418.941,-419.473,102.225,110.977),
                       (-419.709,-423.544,120.837,125.026)):
        g.quad((x0,Y,a),(x0,.074,b),(x1,.074,b),(x1,Y,a),'walk:#bcb7af')
        for x in (x0,x1):
            g.quad((x,Y,a),(x,.074,b),(x,-.14,b),(x,-.14,a),RIM)


def build(s):
    assert s.key=='xueyuan'
    _clear(s)
    _lightwell(s)
    _paths(s)
    s.notes.append(dict(section='No. 5 | L-shaped courtyard and lightwell',evidence='evidence/court-garden.json',
                   lightwellX=[X0,X1],bridgeZ=Z,canopyStrips=4,foldedSeats=4))
    return entries()


def catalog(byid,add,ref,pose):
    for src,rec in SOURCE['sources'].items():
        ref('C5G.'+src,rec['title'],rec['url'],rec['note'],rec['date'])
    keys=['C5G.'+k for k in SOURCE['sources']]
    b=byid[EAST]
    b['name']='五号楼北侧采光顶与低屋'
    b['bounds']=[139.046,-432.61,190.073,-415.882]
    b['foot']=[dict(shell=[[a,u],[c,u],[c,v],[a,v]]) for a,u,c,v in (
        (139.046,-432.61,X0,-415.882),(X0,Z-5.06,X1,Z+5.06),(X1,-432.61,190.073,-415.882))]
    b['top']=3.879
    b['area']=round(16.728*(X0-139.046+190.073-X1)+(X1-X0)*10.12,2)
    b['target']=[164.302,1.88,-424.246]
    b['view']=[b['target'],[179.097,19.89,-396.422]]
    b['distance']=round(float(np.linalg.norm(np.subtract(*b['view']))),2)
    b['siteLens']=dict(fov=50,aspect=1.39)
    b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),'五号楼北侧低屋','五号楼和一馆庭院','一馆五号楼采光顶','五号楼北院','下沉采光庭院']))
    b['sourceIds']=keys+b['sourceIds']
    b['position']='五号楼北侧、第一馆以东的庭院。'
    b['facade']='从檐上俯看，中间是长条形玻璃采光顶，两端各有一片浅色低屋面。'
    b['roof']='玻璃面分向两侧微斜，长边之间有深色细框。'
    b['limits']='按屋面影像和竣工实景估读。两端体量、各片高度、铺装范围和树池位置均近似。仅展示可见室外部分。'
    b['work']=b['facade']
    b['review']='沿用原索引，按两期屋顶影像调整外轮廓。'
    b['geometryUpdated']=True
    b['latestChange']='补采光顶、庭院及相邻屋面。'
    byid['L105']['sourceIds']+=keys
    byid['L105']['aliases']=list(dict.fromkeys(byid['L105']['aliases']+['五号楼庭院','五号楼北面']))


def entries():
    shots=[
     ('L105','benches','五号楼庭院的折面木坐凳',[155.541,2.074,-405.724],[144.384,1.602,-412.306],56,1.31,
      '木铺面从地面折起成为坐凳，再绕过树池。相邻建筑外有两处平挑的小雨篷。','works'),
     ('L105','canopies','五号楼北侧两处挑篷',[158.752,3.765,-399.51],[158.661,1.742,-412.772],44,1.21,
      '两扇深色门藏在两道薄挑篷下面。门位和开间按实拍比例估计。','photos'),
     ('L105','border','花境旁的木平台',[151.739,1.453,-409.635],[147.381,1.394,-404.031],55,1.22,
      '从花境侧看木平台的斜边和树池。花木分布按实景近似处理。','photos'),
     (EAST,'court','一馆与五号楼的庭院',[148.925,1.335,-410.074],[192.356,23.784,-429.19],52,1.36,
      '一馆与五号楼围成庭院。条形玻璃顶在五号楼北侧，东西两端各有一块浅色低屋面。','aerial'),
     (EAST,'roof','庭院采光顶',[164.394,1.84,-424.246],[154.893,11.717,-405.08],50,1.325,
      '从庭院上方看采光顶。四条玻璃带向两边微微倾斜，两端的低屋面稍高。','works')]
    return [dict(id=k,code='refine-obs-courtgarden-'+code,title=title,target=t,eye=e,fov=fov,aspect=ratio,
                 description=info,url=SOURCE['sources'][src]['url'],sourceTitle=SOURCE['sources'][src]['title'])
            for k,code,title,t,e,fov,ratio,info,src in shots]
