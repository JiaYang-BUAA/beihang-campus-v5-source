"""Seventh Hall as photographed, retained in the historic precinct only."""
from collections import Counter
from math import sin,cos
from random import Random
from shapely.geometry import box
from sitekit import Geometry,ROOT,read
from refine_xy import Face
import final_xy

DATA=ROOT/'evidence/observed-waterhall.json'
BAY=41./12
DOOR=4.5*BAY
def _remove(s):
    # Replace complete objects from the archived pass. The other half of
    # the old helper is Hall 8 and has already been rebuilt separately.
    old=Geometry('xueyuan')
    final_xy._seven_eight_archive(old)
    n=0
    for col,parts in old.parts.items():
        need=Counter(p.tobytes() for p in parts if p[:,:,2].min()>-100.)
        if not need:continue
        keep=[]
        for item in s.static.parts[col]:
            data=item.tobytes()
            if need[data]:
                need[data]-=1
                n+=len(item)
            else:keep.append(item)
        assert not +need
        if keep:s.static.parts[col]=keep
        else:del s.static.parts[col]
    assert n==old.stats['xy-f-G107-archive']==1968
    s.static.stats['xy-f-G107-archive']-=n
    # The two planes of each former generic window would be visible through
    # the new front and ivy wall. Keep the original walls, roofs and plinth.
    def test(m,t,a,b,v):
        here=(a[:,0]>419.6)&(b[:,0]<461.52)&(a[:,2]>-97.5)&(b[:,2]<-77.49)&(a[:,1]>1)&(b[:,1]<11.2)
        return here&(((a[:,2]==b[:,2])&(a[:,2]>-77.99))|((a[:,0]==b[:,0])&(a[:,0]<419.99)))
    s.edit({59},test,'Seventh hall | paired window planes')
    assert s.strip[-1]['removed']==156

def _door(f):
    x=DOOR
    for k in (-1,1):
        u=x+k*.444
        f.box(u,1.963,.209,.886,2.987,.12,'#252927')
        for y,h in ((1.774,1.192),(2.943,.766)):
            f.pane(u,y,.275,.723,h,'#263837')
            f.pane(u+.329,y,.285,.018,h,'#989d8e')
        f.bar((x+k*.105,1.376,.3),(x+k*.105,1.686,.3),.021,'#b7b69d')
        f.box(x+k*1.223,2.52,.195,.202,.434,.119,'#40372b')
        f.box(x+k*1.223,2.596,.291,.145,.269,.141,'#f7eed7')
        f.box(x+k*1.986,.526,.826,.724,.928,1.477,'#ad9983')
        f.box(x+k*1.986,1.015,.831,.782,.074,1.563,'#d3bfa5')
    f.box(x,3.476,.186,1.953,.084,.174,'#755d48')
    for i in range(3):
        f.box(x,.199+i*.139,1.193-i*.173,3.211,.157,2.272-i*.347,'#c4b7a1')
        f.box(x,.279+i*.139,2.33-.346*i,3.214,.032,.078,'#e5dfd1')
    # Small fans at the sides of the recess are visible from the west.
    for dx,y in [(-2.003,1.532),(2.213,1.597),(2.217,2.541)]:
        u=x+dx
        f.box(u,y,.443,.751,.576,.566,'#e0d9c8')
        f.box(u,y-.321,.397,.838,.044,.674,'#696356')
        f.pane(u,y,.732,.562,.466,'#70716a')
        for j in range(9):f.pane(u,y-.211+j*.052,.741,.563,.02,'#c0bdb2')

def _ground(f):
    f.box(20.498,2.242,.038,40.992,3.66,.145,'#bca88d')
    for i in range(12):
        u=(i+.5)*BAY
        if i==4:continue
        f.pane(u,2.204,.123,1.53,2.291,'#635443')
        f.pane(u,2.204,.135,1.377,2.187,('#344342','#374849','#414c47')[i%3])
        f.pane(u,2.204,.144,.054,2.157,'#cec6af')
        f.pane(u,2.723,.151,1.416,.063,'#dedac6')
        f.box(u,1.028,.194,1.645,.079,.294,'#948572')
        f.lines(u,1.503,1.094,3.378,.376,10,.023,'#5a5545')
        for y in (1.119,2.71,3.347):f.box(u,y,.365,1.546,.029,.032,'#534e42')
        for k in (-1,1):
            f.fin(u+k*.757,1.059,3.366,.145,.367,'#776e54')
    f.box(20.501,3.938,.791,41.062,.297,1.667,'#c4b6a0')
    f.box(20.502,4.132,1.513,41.08,.122,.317,'#897967')
    for k in range(1,12):f.box(k*BAY,3.602,.847,.267,.396,1.478,'#baaa94')
    _door(f)

def _windows(f):
    f.box(20.497,7.88,.676,41.004,7.684,1.476,'#ada290')
    for k,y in enumerate((5.671,9.71)):
        f.box(20.498,y-1.493,1.498,40.99,.134,.252,'#a0947f')
        f.box(20.499,y+1.49,1.504,41.01,.081,.219,'#c6c1b5')
        for i in range(36):
            u=(i+.5)*BAY/3
            opened=not k and i in (8,12,15,29)
            f.pane(u,y,1.433,1.143,2.947,('#677e81','#799091','#6e8486','#758887')[(i+2*k)%4])
            f.pane(u,y+.27,1.46,1.146,.078,'#d1d0c6')
            f.pane(u-BAY/6,y,1.475,.071,2.989,'#d7d9cf')
            if opened:
                f.pane(u-.253,y-.616,1.446,.529,1.681,'#252d2c')
                f.pane(u+.37,y-.616,1.479,.042,1.676,'#d8d6cb')
            elif i%3==1:f.pane(u,y-.604,1.482,.043,1.667,'#c8cabe')
        f.pane(40.963,y,1.488,.067,2.971,'#dad9ce')
    f.box(20.5,11.829,.819,41.102,.266,1.689,'#b0aea5')
    f.box(20.5,7.562,1.443,41.063,.155,.266,'#b6a88e')
    for x in (10.28,30.75):
        f.bar((x,.63,.146),(x,3.8,.146),.06,'#594f44')
        f.bar((x,3.8,1.68),(x,11.85,1.68),.062,'#6c6153')
        f.bar((x,3.802,.15),(x,3.802,1.675),.059,'#675c50')

def _leaves(g):
    rng=Random(530)
    # Uneven drapes rather than a solid green block. The sprig is instanced.
    for j in range(29):
        x,y=rng.uniform(-.38,.38),rng.uniform(-.318,.318)
        z=rng.uniform(-.066,.093)
        a=rng.uniform(-1.23,1.23);l=rng.uniform(.074,.186)
        dx,dy=sin(a)*l,-cos(a)*l
        q=[(x,y,z),(x+dx*.28+dy*.61,y+dy*.28-dx*.61,z+.041),
           (x+dx*.38,y+dy*.38,z+.105),(x+dx,y+dy,z+.052),
           (x+dx*.28-dy*.62,y+dy*.28+dx*.62,z+.027)]
        g.raw(q,[[0,1,2],[2,1,3],[2,3,4],[0,2,4]],rng.choice(('#628637','#5a762c','#3b5f29','#84a13a','#749334')))

def _growth(s,f):
    rng=Random(7226)
    g=s.static
    kit=s.kit('Seventh hall ivy',_leaves)
    for x,y,n,off,step in [(.25,4.122,24,1.72,.341),(.09,7.524,16,1.62,.39),(6.29,7.55,14,1.63,.384),
                           (.23,11.873,49,1.68,.391),(22.8,11.868,33,1.68,.411),(34.1,4.033,13,1.73,.389)]:
        for i in range(n):
            u=x+i*step
            s.place(kit,*f.p(u,y+.119*sin(.909*i)+rng.uniform(-.142,.143),off),0,rng.uniform(.58,1.13))
    for i in range(17):
        y=11.88 if i%2 else 7.62
        start=rng.uniform(.42,20.84)
        last=(start,y,1.728)
        for k in range(1,rng.randint(4,15)):
            p=(last[0]+rng.uniform(-.17,.175),last[1]-rng.uniform(.17,.278),1.711-.022*cos(k))
            f.bar(last,p,.014 if k<6 else .009,'#645830',4)
            s.place(kit,*f.p(*p),0,rng.uniform(.142,.377))
            last=p
    side=Face(g,420.,-78.,-1.,0)
    for j in range(18):
        u=-j*.573+.03
        y0=.23+6.5*(j/17)**2+.465*sin(j*1.62)
        y0=max(y0,.205)
        for k in range(1,19):
            h=y0+k*(12.-y0)/18.
            v=u+.27*sin(j+.86*k)+rng.uniform(-.16,.16)
            if j>=12 and k<8 and rng.random()>.49:continue
            s.place(kit,*side.p(v,h+.187*cos(k*1.126+j),.164),-1.570796327+rng.uniform(-.365,.345),rng.uniform(1.023,1.67))
    for j in range(6):
        for k in range(14-j):
            s.place(kit,*side.p(.215+j*.231,4.156+.56*k+rng.uniform(-.216,.31),.132),-1.56,rng.uniform(.675,1.09))
    for k in range(23):
        u=rng.uniform(.33,16.)
        a=(u,.657,.119)
        for i in range(10):
            b=(a[0]+rng.uniform(-.175,.172),a[1]+.298,.117+rng.uniform(.003,.022))
            if abs(a[0]-DOOR)>1.56 and min(abs(a[0]-((k+.5)*BAY))for k in range(4))>.89:
                f.bar(a,b,.0081,'#877356',4)
            a=b
    for j in range(13):
        u=.089+j*.416
        for k in range(rng.randint(1,7)):
            s.place(kit,*f.p(u,3.993-.23*k,1.74),0,rng.uniform(.187,.464))

def _lane(s):
    g=s.static
    # The archive photos show a warm concrete apron and a walkway between
    # the willows. Its east end and exact width cannot be surveyed.
    for i in range(15):
        a=419.72+i*2.758
        g.box(a+1.373,.045,-76.30,2.744,.209,3.395,('#b6ae9e','#b9b3a5','#b4ae9f','#bab4ab')[i%4])
    for k in range(7):
        z=-74.66+(k+.5)*.564
        g.box(439.62,.062,z,43.216,.191,.556,('#c9bfb0','#c1b7a8','#bdb5a6')[k%3])
        for j in range(36):
            g.flat(418.735+j*1.171+(k%2)*.54,z,.018,.553,.162,'#918b81')
    for x,z,k in [(422.24,-69.1,1.39),(443.61,-69.72,1.52),(458.33,-69.62,1.36),(455.36,-76.87,1.187)]:
        s.place('Way tree',x,-.042,z,x*1.63,k)
    s.place('Reading seat',456.5,.16,-75.198,0,1.056)
    s.place('Low path light',448.32,-.04,-70.07,0,1.25)
    for i in range(10):s.place('Privet',451.61+.87*i,-.047,-70.31,.3*i,.608+.09*cos(i))
    for i in range(8):s.place('Privet',446.65+.945*i,-.038,-76.34,i,.49+.069*cos(i))

def build(s):
    if s.key!='xueyuan':return []
    data=read(DATA)
    _remove(s)
    s.static.begin('Seventh hall | archival facade')
    face=Face(s.static,420.,-78.,0,1)
    _ground(face);_windows(face);_growth(s,face);_lane(s)
    s.protect(box(432.5,-77.995,438.8,-74.9),'G107 archival steps')
    s.notes.append(dict(section='Seventh Hall | historic water tunnel',source='evidence/observed-waterhall.json',
                        oldDetails=1968,retiredPanels=156,position='estimated',archival=True))
    return [dict(id='G107',code='refine-obs-waterhall-'+q['key'],title=q['title'],eye=q['eye'],
                 target=q['target'],aspect=q['aspect'],fov=q['fov'],description=q['description'],
                 url=data['sources'][q['source']]['url'],sourceTitle=data['sources'][q['source']]['title']) for q in data['views']]

def catalog(byid,add,ref,pose):
    row=byid['G107'];d=read(DATA);src=d['sources']['walk']
    ref('XY.SEVENTH.WALK',src['title'],src['url'],src['observation'],src['date'])
    row['sourceIds']=list(dict.fromkeys(['XY.SEVENTH.WALK',*row['sourceIds']]))
    row['aliases']=list(dict.fromkeys([*row.get('aliases',[]),'第7馆','七馆','水洞楼','大水洞实验室']))
    row.update(status='档案外观',geometryUpdated=True,position='旧址在第六、八馆之间。此处按规划调整前的外观展示。',
        facade='旧影里的两条长窗向外挑出，下面是带护栏的窄窗和一扇深色双门。山墙和挑檐上有大片攀缘植物。',
        limits='2026 年 3 月，航空学院记录这里即将拆迁。10 月校图已标为规划区。当前存续状况未确认。檐口、门窗朝向和位置均为旧影推定，不能据此寻找现用入口。')
