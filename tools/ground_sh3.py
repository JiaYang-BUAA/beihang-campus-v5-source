"""West courts at Shahe. Keep the six backboard positions and the newer hoarding."""
import json
from pathlib import Path
from collections import Counter
import numpy as np
from sitekit import Geometry
import site_sports

FILE='evidence/ground-sh3.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
EDGE='#31765f'
GOLD='#ebbf42'
POST='#149869'
WRAP='#245997'
APRON='#22ad7f'
L_SHAPE=[(-89.5,-335),(-20,-335),(-20,-271.7),(-55.78,-271.7),(-55.78,-303.98),(-89.5,-303.98)]


def retire(g,donor):
    """Subtract the exact west-only contributor, without touching similar east fixtures."""
    n=0
    def without(entries,old,key):
        pending=Counter(map(key,old))
        kept=[]
        for item in entries:
            code=key(item)
            if pending[code]:pending[code]-=1
            else:kept.append(item)
        assert not +pending
        return kept
    for mat,records in donor.parts.items():
        rest=without(g.parts[mat],records,lambda a:a.tobytes())
        if rest:g.parts[mat]=rest
        else:del g.parts[mat]
        n+=sum(map(len,records))
    g.net=without(g.net,donor.net,lambda a:np.asarray(a[0],dtype='<f4').tobytes())
    g.stats['sports-grounds']-=n
    return n+len(donor.net)*2


def _clear(s):
    g=s.static
    donor=Geometry('shahe');donor.begin('old courts')
    for a,b in zip(L_SHAPE,L_SHAPE[1:]+L_SHAPE[:1]):
        site_sports.fence(donor,a,b,.234,3.44,a[0]==b[0])
    b=[-55.5,-363,-19.5,-335]
    site_sports.frame_group(donor,b,.234,3.42)
    donor.tile(b,.225,'#509d7d')
    for b in ([-89.5,-335,-20,-303.98],[-55.78,-303.98,-20,-271.7]):
        donor.tile(b,.225,'#4568a0')
        g.tile(b,.225,APRON)
    n=retire(g,donor)
    # The photograph predates the enclosure. Keep the 2026 hoarding intact.
    assert len(s.places['west-volley'])==2
    s.places.pop('west-volley');s.counts.pop('west-volley')
    s.field[:]=[f for f in s.field if f[0]!='west-volley']
    lights=s.places['Court lights']
    previous=len(lights)
    lights[:]=[a for a in lights if a[0]>0]
    assert previous-len(lights)==4
    s.counts['Court lights']=len(lights)
    return n


def _bars(s):
    kit=s.models['west-basket'].parts
    for a,b in (('#4568a0','#176dc4'),('#ca704d','#e14a39'),('cover:#acc8cc','caseglass:#a1c4c8')):
        kit[b]=kit.pop(a)
    kit.pop('#83878a');kit.pop('#155e55')
    kit['#20685d']=[t for t in kit.pop('#143d3d')if t[:,:,1].min()>2]
    assert len(kit['#20685d'])==2
    # The facing backboards share a single forked standard between end lines.
    g=s.static
    anchors={}
    for x,_,z,*_ in s.places['west-basket']:
        for end in (-1,1):
            between=(x>-50 and ((z<-300 and end>0) or (z>-300 and end<0)))
            pole=-303.875 if between else z+15.02*end
            anchors.setdefault((x,pole),[]).append(z+12.8*end)
    assert sorted(map(len,anchors.values()))==[1]*8+[2]*2
    for (x,z),boards in anchors.items():
        g.box(x,2.263,z,.165,4.074,.165,POST)
        g.box(x,1.077,z,.281,1.696,.287,WRAP)
        g.box(x,.292,z,.401,.126,.405,'#20477a')
        g.box(x,1.914,z,.291,.061,.297,'#3167a2')
        g.box(x,4.284,z,.194,.074,.197,'#237c5e')
        for b in boards:
            end=np.sign(z-b)
            target=b+.069*end
            g.beam((x,3.251,z),(x,3.251,target),.131,.149,POST)
            g.box(x,3.314,b+.075*end,.286,.728,.081,'#187962')
            if len(boards)==1:g.box(x,3.251,z+.11*end,.181,.259,.061,'#16855c')
            joint=target+(z-target)*.36
            g.beam((x,4.285,z),(x,3.315,joint),.048,.062,POST)
            g.beam((x,3.971,z),(x,3.315,joint),.037,.045,'#258162')
            for side in (-1,1):
                p=(x+side*.835,4.007,target)
                mid=(p[0],p[1],target+.38*end)
                g.pipe((x,3.304,joint+.165*end),mid,.027,POST,6)
                g.pipe(mid,p,.029,POST,6)
                g.beam((x,3.253,target+.28*end),(p[0],2.99,target),.047,.052,'#177b58')
                g.box(p[0],3.156,target,.075,.383,.083,POST)
                g.box(x+side*.068,3.259,target+.564*end,.015,.068,.351,'#eacf76')


def fence(g,posts,a,b,gap=None,height=4.44):
    """Horizontal or vertical perimeter. Share one post at each return."""
    x,z=a;X,Z=b;dx=X-x;dz=Z-z;d=np.hypot(dx,dz)
    ux=dx/d;uz=dz/d
    end=.226+height
    def point(t,h):return (x+t*ux,h,z+t*uz)
    spans=[(0,d)]
    if gap:
        at,width=gap
        start=at-width*.5;stop=at+width*.5
        assert .1<start<stop<d-.1
        spans=[(0,start),(stop,d)]
        g.beam(point(start,end),point(stop,end),.099,.094,EDGE)
        for t in (start,stop):
            px,_,pz=point(t,0)
            g.post(px,pz,.227,end+.062,.093,EDGE)
            posts.add((round(px,3),round(pz,3)))
        g.beam(point(start,2.915),point(stop,2.915),.088,.086,EDGE)
        g.beam(point(at-.428,3.178),point(at+.428,3.178),.079,.364,'#316ca1')
        g.beam(point(at-.264,3.172),point(at+.264,3.172),.085,.044,'#bfdadf')
        g.mesh(*point(start,0)[::2],*point(stop,0)[::2],2.95,end-.03)
    for first,last in spans:
        g.mesh(*point(first,0)[::2],*point(last,0)[::2],.304,end-.028)
        for y in (.309,2.11,end):
            g.beam(point(first+.016,y),point(last-.016,y),.055,.058,EDGE)
        for t in np.linspace(first,last,round((last-first)/3.13)+2):
            px,_,pz=point(t,0)
            tag=(round(px,3),round(pz,3))
            if tag in posts:continue
            posts.add(tag)
            g.post(px,pz,.18,end+.056,.062,EDGE,7)
            for y in (.321,2.102,end-.018):
                g.box(px,y,pz,.16,.079,.16,GOLD)


def lights(g,posts):
    for x,z,s in posts:
        g.post(x,z,.193,8.053,.091,'#246353')
        g.post(x,z,.224,1.999,.138,WRAP,8)
        g.box(x,7.953,z,1.743,.093,.127,'#223c41')
        for dx in (-.675,0,.675):
            a=(x+dx,8.107,z-s*.096);b=(x+dx,8.371,z+s*.13)
            g.beam(a,b,.452,.122,'#38494d')
            g.beam((a[0],a[1]-.042,a[2]+s*.048),(b[0],b[1]-.042,b[2]+s*.048),.398,.027,'#e1e4cf')
        g.box(x,4.911,z+.107*s,.202,.183,.125,'#d6d8ca')


def _lights(g):
    lights(g,((-88.93,-327,1),(-71.79,-318,1),(-54.37,-318,1),
                  (-36.78,-318,-1),(-36.78,-291,1),(-55.25,-278,-1),
                  (-20.58,-325,1),(-20.58,-280,-1)))
    for x in (-71.37,-53.944,-36.32):
        for z in np.arange(-334.6,-304.2 if x<-60 else -272,.524):
            g.flat(x,z,.037,.228,.237,'#236855')


def catalog(byid,add,ref,pose):
    b=byid['SH-WEST-GAMES']
    b['facade']='篮球区有六片蓝色内场，北排四片、南排两片。绿色缓冲带中能看到共用立柱的双向篮架。西侧是两片小足球场。'
    b['limits']+=' 北面的原排球场在 2026 年围挡范围内，未作为现用场地展示。围网是否已拆除缺少近照。'
    b['bounds']=[-136.5,-335,-20,-271.7]
    b['foot']=[p for p in b['foot'] if min(z for x,z in p['shell'])>=-335]
    b['area']=round(sum((max(x)-min(x))*(max(z)-min(z)) for x,z in [zip(*p['shell'])for p in b['foot']]),2)
    b['aliases']=list(dict.fromkeys(b.get('aliases',[])+['西区双向篮架','西区篮球场入口','西区旧排球场']))


def build(s):
    if s.key!='shahe':return []
    g=s.static;g.begin('Shahe | west basketball apron and shared uprights')
    n=_clear(s)
    _bars(s);_lights(g)
    poles=set()
    for i,(a,b)in enumerate(zip(L_SHAPE,L_SHAPE[1:]+L_SHAPE[:1])):
        # The football side shares a fence with the south pair of courts.
        if i==3:
            fence(g,poles,(-55.78,-300.),b,(2.02,2.013))
            continue
        fence(g,poles,a,b,{1:(31.125,2.64),5:(15.61,2.64)}.get(i))
    s.notes.append(dict(section='Shahe | west basketball apron and shared uprights',evidence=FILE,
        retiredStaticTriangles=n,retiredFields=['west-volley']*2,
        note='六场保留原球板、篮圈与白线，按全景改为绿边蓝场。围挡以北两片旧排球场不再显示，实物拆除情况不明。'))
    views=[
      ('double','场地之间的双向篮架',[-45.25,2.548,-303.875],[-39.226,1.894,-303.211],48,'basket',
       '从两片场地之间看过去，向两边伸出的绿梁共用一根带蓝色包垫的立柱。斜撑接到透明篮板上沿。'),
      ('rim','篮圈与透明篮板',[-45.238,3.44,-306.181],[-42.296,2.087,-308.726],40,'basket',
       '篮圈后面是带白色边框的透明篮板。下方的绿色包边在侧面向上折起。'),
      ('strip','篮球场间的绿色边带',[-36.791,1.526,-317.793],[-40.565,1.871,-301.552],62,'basket',
       '蓝色内场的中圈和篮下涂成橘红色，两场之间的绿带内有间断的深色细线。立杆上方是三联灯。'),
      ('west','篮球场西侧开口',[-89.513,2.194,-319.599],[-84.932,1.948,-316.2],53,'basket',
       '深绿色围网转过场地边角。出入口仅按场地关系近似表示，蓝色小牌不写未经核实的文字。'),
      ('six','西区六片篮球场',[-54.68,.77,-308.232],[-26.107,48.217,-262.658],58,'plan',
       '北排有四块蓝色场地，南排两块沿东侧延伸。旁边的白色围挡分开了篮球场和北面的建设区。'),
      ('edge','向北望原排球场一侧',[-39.78,2.25,-336.127],[-28.977,6.985,-324.759],48,'notice',
       '校方 2026 年 3 月公布的围挡范围包含北面原排球场所在区域。模型按围挡图保留封闭边界，围内现况未作推断。')]
    return [dict(id='SH-WEST-GAMES',title=t,code='refine-obs-groundsh3-'+tag,target=target,eye=eye,
                 fov=fov,aspect=1.435,url=SRC[k]['url'],sourceTitle=SRC[k]['title'],description=note)
            for tag,t,target,eye,fov,k,note in views]
