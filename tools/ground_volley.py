"""Outdoor sculpture at the swimming-hall plaza.

Proportions in the local drawing refer to the university's single front
view. Swept solids model the three athletes in the round. The side profiles,
occluded limbs and setback within the plaza are interpretations. This is a
visual landmark, not a surveyed position. No source photograph is bundled.
"""
from math import pi,sin
from shapely.geometry import box
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from sitekit import ROOT,Geometry,read
from observed_art import unit
from walk_street import views

FILE='evidence/ground-volley.json'
DATA=read(ROOT/FILE)
X,Z=89.648,55.857
BASE=.235
PLATE=BASE+.6
ID='XY-VOLLEY-ART'
B='patina:#83604d'
B1='patina:#896650'
B2='patina:#674d42'
B3='patina:#74564b'
CUFF='patina:#99725d'
OX='patina:#604f42'
GILT='glint:#dfb55c'


def tube(g,rows,col=B,n=12,sub=3,fold=0):
    """Rows give x, down, depth and two section radii. Construct a moving
    orthogonal frame. The second cross-section axis is towards the viewer."""
    a=np.array([list(v)if len(v)==5 else [*v,v[-1]]for v in rows],float)
    c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:3],axis=0),axis=1))]
    sample=np.r_[np.concatenate([np.linspace(i,j,sub,endpoint=False)for i,j in zip(c,c[1:])]),c[-1]]
    spline=CubicSpline(c,a[:,:3],bc_type='natural')
    p=spline(sample);t=unit(spline(sample,1))
    rx,ry=PchipInterpolator(c,a[:,3:])(sample).T
    v=unit(np.cross(t,[0,0,1]))
    w=unit(np.cross(v,t))
    phi=np.arange(n)[None,:,None]*2*pi/n
    factor=1+fold*np.sin(phi*5+sample[:,None,None]*.028)
    q=p[:,None,:]+factor*(v[:,None,:]*rx[:,None,None]*np.cos(phi)+w[:,None,:]*ry[:,None,None]*np.sin(phi))
    i=np.arange((len(q)-1)*n).reshape(-1,n)
    j=np.roll(i,-1,axis=1)
    g.raw(q.reshape(-1,3),np.stack([i,i+n,j+n,i,j+n,j],axis=-1).reshape(-1,3),col)
    f=[[0,k,k+1]for k in range(1,n-1)]
    g.raw(q[0],f,col)
    g.raw(q[-1],np.array(f)[:,::-1],col)


def seam(g,rows,r=1.3,col=CUFF):
    tube(g,[(*p,r)for p in rows],col,6,2)


def face(g,head,neck,col):
    # The source shows smooth bronze ovoids rather than portrait features.
    a=np.array(neck);b=np.array(head);v=unit(b-a)
    tube(g,[(*a,10.1,9.8),(*(b-v*13),9,9),(*(b-v*7),10.7,11.5)],col)
    tube(g,[(*(b+v*t),r,s)for t,r,s in
        [(-18,4,5),(-11,12.6,12),(-1,15.3,14.7),(8,14.7,14),(15,9.1,10),(18,.9,.91)]],col,16)


def digits(g,wrist,centre,tips,col):
    w=np.array(wrist);p=np.array(centre)
    tube(g,[(*w,6.4,5.1),(*((w+p)/2),10.2,5.8),(*p,11.1,5.7),
               (*(p+(p-w)*.414),7.7,4.1)],col,12)
    for j,tip in enumerate(tips):
        a=np.array(tip)
        b=p+.254*(a-p)
        if j==0:b=.55*w+.45*p+.097*(a-p)
        k=b+(a-b)*.56+np.array([0,.41,1.2])
        tube(g.fingers,[(*(p+.17*(a-p)),2.9),(*b,3.03),(*k,2.17),(*a,1.77),(*(a+unit(a-k)),.84)],'patina:#786151',8,2)


def _attack(g):
    # Left figure, back to camera, both feet lifted and hands spread.
    tube(g,[(108,322,1,23,15),(111,301,1,25,20),(124,266,0,27,23),
            (135,243,2,30,20),(146,227,3,32,19),(149,218,5,23,14),(150,216,5,11,10)],B1,18,3,.044)
    face(g,[150,207,-2],[144,230,1],B1)
    tube(g,[(125,231,1,16),(127,211,0,13.4),(138,189,2,9.8)],B1,13,3,.068)
    tube(g,[(133,200,2,10.6),(143,173,3,9.4),(148,161,3,8.55),
            (158,144,5,7.53),(174,109,9,5.28),(177,102,10,5.51)],B,12)
    digits(g,[176,108,10],[168,93,10],[(184,84,16),(168,76,12),(158,75,11),
                                         (154,79,9),(148,81,8)],B)
    tube(g,[(153,232,5,18),(172,222,10,15.78),(187,214,14,12.51)],B1,12,3,.058)
    tube(g,[(180,220,12,10.59),(198,203,14,9.59),(213,185,16,8.26),
            (224,172,19,8.09),(243,152,19,5.75)],B,12)
    digits(g,[241,155,19],[250,143,19],[(231,131,21),(251,122,18),(260,126,17),
                                      (266,132,14),(272,142,15)],B1)
    # Waist seam and individually flared short legs with irregular cuffs.
    tube(g,[(111,303,0,23,15),(111,318,2,26.1,18),(114,338,4,28,19),
            (113,352,5,23,15)],B3,16,3,.071)
    tube(g,[(111,298,2,25,18),(110,305,3,24,18),(109,310,4,25,19)],CUFF,14,2,.035)
    for rows in [[(101,329,-8,16,17),(101,354,-10,18,17),(99,373,-9,15.2,17.6)],
                 [(115,328,12,18.3,16),(129,349,18,19.9,16),(137,377,17,21.3,19.8)]]:
        tube(g,rows,B3,15,4,.085)
        u,v,w,r,s=rows[-1]
        tube(g,[(u-1,v-4,w,r+.31,s),(u,v,w,r+.52,s+.64)],CUFF,14,2,.065)
    seam(g,[(100,310,19),(110,324,23),(121,341,34),(139,359,36)],1.563)
    tube(g,[(102,366,-8,11.6),(108,390,-9,11.8),(114,404,-10,9.5),
        (121,424,-10,8.6),(126,452,-11,9.1),(136,481,-9,7.68),(143,501,-7,6.85)],B)
    tube(g,[(139,493,-6,6.4),(145,507,-6,8.64),(157,506,-6,7.57),
            (175,503,-5,6.43),(185,499,-4,2.77)],B2)
    tube(g,[(135,366,18,14),(150,391,18,13),(163,420,19,10),
            (175,446,21,8.6),(180,463,21,9.2),(193,491,16,7.9),(198,506,15,6.9)],B1)
    tube(g,[(195,498,16,6.2),(196,509,14,8.22),(207,515,13,6.3),
            (222,525,13,4.32),(229,528,13,2.03)],B)
    seam(g,[(190,510,18),(202,515,20),(222,528,13),(229,529,13)],.97,B2)


def _block(g):
    # Rear jumper. One arm meets the ball; the other goes behind the receiver.
    tube(g,[(224,300,-41,20,16),(236,277,-39,26,19),(245,249,-39,31,21),
            (247,230,-39,25,18),(243,218,-38,13.8,12.8)],B3,17,3,.053)
    face(g,[261,211,-34],[247,234,-35],B3)
    tube(g,[(246,237,-37,20),(237,212,-38,17),(222,181,-32,12.8)],B3,13,3,.076)
    tube(g,[(226,192,-31,11.56),(213,161,-23,10.2),(201,135,-17,10.7),
            (191,105,-14,8.89),(186,85,-12,6.46)],B2,13)
    digits(g,[187,89,-12],[180,64,-16],[(196,55,-13),(185,41,-14),(171,39,-18),
                                         (163,46,-18),(157,53,-16)],B3)
    tube(g,[(255,242,-34,17),(267,262,-33,15.7),(268,280,-32,13.6)],B3,14,2,.08)
    tube(g,[(267,274,-33,11.8),(273,300,-29,9.2),(260,325,-19,8.6),
            (244,347,-17,6.47),(237,355,-12,6.21)],B3)
    tube(g,[(240,350,-14,6),(233,358,-11,8.6),(222,367,-10,3.4)],B3,9)
    # Folds remain legible when viewed past the foreground player's arms.
    seam(g,[(223,196,-24),(232,222,-20),(247,241,-16),(261,248,-16)],1.55)
    seam(g,[(216,258,-29),(222,271,-23),(239,281,-18),(243,291,-24)],1.63,B2)
    tube(g,[(236,278,-41,23.7,19),(228,296,-39,26,21),(222,310,-39,25,20)],B2,15,3,.082)
    tube(g,[(215,306,-36,15),(208,327,-30,20),(207,354,-25,19)],B3,16,3,.063)
    tube(g,[(231,302,-48,16),(235,321,-49,20),(238,349,-52,16)],B3,14,3,.088)
    tube(g,[(208,346,-24,12.97),(206,374,-23,10.8),(203,409,-20,9),
            (199,435,-17,8.4),(193,470,-16,6.4),(191,499,-12,5.75)],B3)
    tube(g,[(192,493,-12,6),(190,502,-12,7.86),(183,507,-10,5.33),(168,513,-7,2.5)],B2)
    tube(g,[(239,342,-51,12.39),(241,370,-48,13),(243,402,-45,9.1),
            (248,432,-41,10.72),(254,453,-39,7.47),(261,465,-37,6.2)],B2)
    tube(g,[(258,461,-37,6.3),(264,471,-35,8.21),(262,475,-31,6.85),
            (252,481,-28,3.97)],B3)
    # The polished sphere is held between two opposed palms.
    g.orb(177,74,3,21.36,21.36,21.36,GILT,27,16)


def _receive(g):
    # Bent-knee defender. The torso twists away from the overlapped wrists.
    tube(g,[(251,412,44,23.2,19),(264,385,44,21.7,17.7),(274,352,41,21,17),
            (273,328,41,25,19),(267,309,41,22,18),(260,304,40,13,13)],B1,17,3,.036)
    face(g,[290,295,38],[270,318,39],B1)
    tube(g,[(264,311,34,16),(246,319,26,14),(235,331,25,13)],B3,13,3,.061)
    tube(g,[(238,328,25,10.93),(212,347,25,11.19),(197,363,24,9.1),
            (177,376,22,8.5),(155,392,24,6.21)],B3)
    tube(g,[(262,307,49,15),(245,312,57,19),(229,325,56,16)],B1,15,3,.072)
    tube(g,[(232,322,55,11.3),(214,337,54,10.4),(197,354,51,8.56),
            (178,373,44,8.03),(156,389,34,6.8)],B)
    seam(g,[(219,316,61),(226,328,67),(240,337,66)],1.352)
    tube(g,[(159,386,29,6),(149,394,29,9.27,7),(141,400,28,4.61)],B,10)
    for i in range(4):
        x=152+i*2.8
        t=393+i*1.725
        tube(g,[(x,t,35,2.28),(x-6.53,t+6.16,33,1.94),(x-8.77,t+5.6,30,1.386)],CUFF,7,2)
    seam(g,[(285,327,56),(286,340,53),(270,366,57),(258,380,59)],1.72,B3)
    tube(g,[(264,388,43,21,16),(260,397,42,21,18),(250,418,39,24.6,20)],B3,15,3,.057)
    tube(g,[(250,405,35,22.2),(239,424,24,19.54),(235,450,8,15.47)],B3,14,3,.078)
    tube(g,[(255,409,46,22.4),(235,422,52,19.48),(215,430,52,19.6)],B1,17,3,.06)
    tube(g,[(216,429,52,19.73),(212,431,52,19.22)],CUFF,15,2,.079)
    tube(g,[(223,427,52,14),(200,433,51,13.1),(178,442,49,11.51),
            (165,450,48,10.81),(159,462,49,10.03),(151,492,48,9.88),
            (141,529,46,7.98),(138,548,44,7.87)],B)
    tube(g,[(139,539,44,7.6),(137,553,44,9.7),(126,555,44,5.97),
            (112,556,42,5.27),(103,557,41,3.12)],B1,14,3)
    tube(g,[(236,441,9,12.8),(240,462,3,11.4),(248,490,1,9.96),
            (254,517,-4,8.68),(259,543,-10,7.69)],B3)
    tube(g,[(259,539,-11,7.5),(262,550,-11,8.72),(272,555,-12,5.08),(279,556,-13,3.76)],B3,12)
    # Low, flat soles continued into the granite. They carry the group.
    for x,z,r in [(125,43,20),(266,-12,15)]:
        g.orb(x,557,z,r,5.69,9.76,B2,16,6)


def _group(g):
    model=Geometry('xueyuan')
    model.fingers=Geometry('xueyuan')
    _attack(model);_block(model);_receive(model)
    from ground_cast import cast,simplify
    solids=np.concatenate([np.concatenate(q)for col,q in model.parts.items()if col!=GILT])
    pts,f=simplify(*cast(solids,2.27,.67,.438),17364)
    # Check the reduced bronze, before adding the polished ball and fingers.
    edges=np.sort(np.stack([f.ravel(),np.roll(f,1,axis=1).ravel()],axis=1),axis=1)
    counts=np.unique(edges,axis=0,return_counts=True)[1]
    assert np.all(counts==2),np.unique(counts,return_counts=True)
    # Two sole patches extend into the stone. The crown is measured from
    # the horizontal cap, not from the undersides of the hidden anchors.
    high=min(float(a[:,:,1].min())for q in model.fingers.parts.values()for a in q)
    k=3./(558.-min(pts[:,1].min(),high))
    def to_site(t):
        return np.array([X,PLATE,Z])+k*np.stack([t[:,2]-1,558.-t[:,1],191.-t[:,0]],axis=1)
    g.raw(to_site(pts),f[:,::-1],'patina:#745e52')
    for col,patches in model.fingers.parts.items():
        t=np.concatenate(patches).reshape(-1,3)
        g.raw(to_site(t),np.arange(len(t)).reshape(-1,3)[:,::-1],col)
    for tri in model.parts[GILT]:
        t=tri.reshape(-1,3)
        g.raw(to_site(t),np.arange(len(t)).reshape(-1,3)[:,::-1],GILT)


def _granite(g):
    g.box(X,BASE+.289,Z,1.026,.579,1.117,'stone:#807168')
    g.box(X,BASE+.584,Z,1.036,.032,1.13,'stone:#9f968e')
    g.box(X+.523,BASE+.369,Z,.024,.163,.372,'patina:#cb9d4b')
    g.label('永恒的搏击',(X+.543,BASE+.37,Z),.314,'#3d3026','east')
    # The source shows a grey paving edge and evergreen foliage behind the plinth.
    g.box(88.119,.341,Z,.223,.218,4.142,'stone:#968e84')



def build(s):
    assert s.key=='xueyuan'
    s.static.begin('Volleyball | bronze group, granite and the small plaque')
    _granite(s.static)
    s.static.poly(box(84.12,53.668,88.05,58.053),.147,'lawn:#71864c',.36)
    for j in range(9):
        s.place('Privet',87.599,.143,Z-1.79+.441*j,j*2.33,1.12+.143*sin(j*1.687))
    for x,z,turn,scale in [(86.189,55.875,.671,.893),(86.511,54.124,1.25,.602),
                            (86.455,57.491,.32,.557)]:
        s.place('Lecture halls | slender cedar',x,.146,z,turn,scale)
    _group(s.static)
    s.notes.append(dict(section='Volleyball | three athletes, one ball',
             source=FILE,reportedHeights=[3.,.6],location='plaza only, exact spot unknown'))
    return views(DATA,'groundvolley')


def catalog(byid,add,ref,pose):
    src=DATA['sources']['xcb']
    sid='GROUND.VOLLEY'
    ref(sid,src['title'],src['url'],src['note'],src['date'])
    v=DATA['views'][0]
    b=add(ID,'永恒的搏击（位置推定）',[X-.518,Z-.565,X+.518,Z+.565],
        v['target'],v['eye'],v['fov'],'校方记载在游泳馆广场。图中位置为示意。',
        '锡铜群雕取材于排球攻防，前方运动员屈膝接球，另外两人跃起争球。主体高 3 米，基座高 0.6 米。',
        [sid],aliases=['北航体育精神雕塑','永恒的搏击','排球运动员','游泳馆排球雕塑','排球群雕'],
        kind='art',limits='按校方正面照片近似塑形。具体摆位、朝向、背面及现状未核实，不作精确导航。',top=PLATE+3,level='direct')
    b.update(status='位置推定',placement='游泳馆广场，落点待核',geometryUpdated=True,
             dimensions='校方公布主体高 3 米，基座高 0.6 米。',stage='地标')
