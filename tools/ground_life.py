"""Re-register the basketball court fence around the mapped sideline furniture."""
import numpy as np
from refine_xy import Face
from sitekit import Geometry, ROOT, read, rect
from walk_life import replace_detail, views
import observed_athletics as athletics

FILE='evidence/ground-life.json'
DATA=read(ROOT/FILE)
EAST=59.84
DECK=.196
METAL='#455259'
ALU='#a9b3b4'
TIMBER=('#9f7552','#aa805a','#a27b57','#b18a64')


def _frame(g,x):
    e=read(athletics.DATA)['entrances']
    for a,b,key in [((9,57),(x,57),'basketNorth'),((9,217),(x,217),'basketSouth'),
                    ((x,57),(x,217),'basketEast')]:
        bottom=.205 if x==57 else .191
        athletics._panel_run(g,a,b,bottom,3.42 if x==57 else 3.434,e[key],
                             skip_ends=(0,1) if a[0]==b[0] else ())
    # Do not change the two western lights, the three western openings or
    # the locked status of the service gate. Its short drive meets the walk
    # at the same two elevations as the original, beyond the new fence.
    for z in (63.793,179):
        g.box(x+.9+.133,2.079,z,.232,.572,.434,'#bfc5c2')
        g.box(x+.9+.251,2.079,z,.018,.491,.355,'#d0d5cd')
    end=x+2.262
    g.poly(rect(end,65.125,68.439,68.675),.072,'#919999',.206)
    g.quad((x,.196,65.125),(x,.196,68.675),(end,.072,68.675),(end,.072,65.125),'#8b9697')


def _old():
    old=Geometry('xueyuan')
    old.begin(athletics.SECTION)
    _frame(old,57)
    return old


def _bench(g,x,z,arms):
    f=Face(g,x,z,*((-1,0) if arms else (0,1)))
    y=DECK
    for u in (-.706,.706):
        f.box(u,y+.017,0,.107,.041,.533,METAL)
        for d in (-.184,.17):
            f.box(u,y+.199,d,.059,.356,.083,METAL)
        f.box(u,y+.379,0,.081,.057,.522,METAL)
        f.beam((u,y+.351,-.19),(u,y+.834,-.303),.064,.048,METAL)
        if arms:
            f.box(u,y+.517,.19,.041,.283,.04,METAL)
            f.box(u,y+.652,-.015,.055,.046,.491,METAL)
            f.box(u,y+.678,-.012,.072,.024,.48,TIMBER[2])
    for j in range(5):
        f.box(0,y+.433,.21-.099*j,1.78,.057,.088,TIMBER[j%4])
    for j in range(3):
        f.box(0,y+.563+.113*j,-.197-.026*j,1.783,.099,.047,TIMBER[3-j])


def _drinks(g,x,z):
    # Only the exterior of the two dispensers is represented. No logo,
    # model number, prices or particular product selection is documented.
    f=Face(g,x,z,-1,0)
    y=DECK
    f.box(0,y+.067,0,1.058,.149,.767,METAL)
    f.box(0,y+.993,0,1.124,1.745,.813,'#bcc5c7')
    f.pane(0,y+1.009,.408,1.042,1.608,'#304250')
    f.pane(-.127,y+1.153,.416,.721,1.124,'pane:#425763')
    f.box(0,y+1.776,.437,1.069,.096,.066,'#49829e')
    for i in range(5):
        f.pane(-.125,y+.652+i*.204,.421,.719,.018,ALU)
    f.pane(.367,y+1.31,.418,.183,.263,'#7493a6')
    f.pane(.371,y+1.043,.422,.12,.036,'#b6c3c3')
    f.pane(-.1,y+.419,.419,.668,.182,'#1d2e36')
    f.box(-.1,y+.31,.437,.674,.035,.084,ALU)


def _bin(g,x,z):
    f=Face(g,x,z,-1,0)
    y=DECK
    f.box(0,y+.484,0,.926,.976,.502,'#293842')
    f.box(0,y+1.011,0,.969,.105,.567,'#35434b')
    for s in (-1,1):
        f.pane(s*.22,y+.371,.254,.402,.678,'#b4bec0')
        f.pane(s*.223,y+.839,.257,.337,.137,'#172a2d')
        f.pane(s*.22,y+.609,.259,.131,.076,'#71848b')
    for s in (-1,1):
        f.fin(s*.467,y+.068,y+.76,-.23,.232,ALU)


def _edge(s):
    g=s.static
    old=_old()
    n=replace_detail(g,old,2352)
    for a in old.net:
        g.net.remove(a)
    g.begin('Basketball | east apron and pedestrian link')
    _frame(g,EAST)
    # Closure skirt to the grass at grade. Keep the walking route behind
    # the benches clear. Do not extrude a kerb across the gated slope.
    g.tile([57,57,EAST,217],DECK,'#79878f')
    for z in (57,217):
        g.quad((57,-.139,z),(57,DECK,z),(EAST,DECK,z),(EAST,-.139,z),'#929b9d')
    for a,b in ((57,65.125),(68.675,217)):
        g.quad((EAST,-.139,a),(EAST,DECK,a),(EAST,DECK,b),(EAST,-.139,b),'#929b9d')
    for z in (65.125,68.675):
        g.quad((EAST,-.142,z),(EAST,.196,z),(EAST+2.262,.072,z),(EAST+2.262,-.142,z),'#808b8e')
    lamps=s.places['Court lights']
    changed=[]
    for i,(x,y,z,r,k) in enumerate(lamps):
        if abs(x-57.9)<.001:
            x=EAST+.9
            lamps[i]=(x,y,z,r,k)
            g.box(x,-.014,z,.462,.258,.473,'#999e99')
            changed.append(z)
    assert changed==[63.793,124,179,214]
    rng=np.random.default_rng(4309)
    for a,b in [(69.04,110.31),(128.37,141.32)]:
        g.box(EAST+.553,.207,(a+b)/2,.684,.704,b-a,'#425f3b')
        for z in np.linspace(a+.352,b-.35,round((b-a)/.597)):
            g.orb(EAST+.567,.562,z,.434,.236+rng.uniform(-.031,.033),.517,
                  rng.choice(['#526c3e','#4a6a3d','#577845']),6,3)
    s.protect(rect(57,57,EAST+.39,217),'basketball perimeter apron',.12)
    return n


def build(s):
    assert s.key=='xueyuan'
    n=_edge(s)
    g=s.static
    g.begin('Basketball | sideline furniture')
    m=DATA['mapping']
    for k in ('east','north'):
        for _,x,z in m[k]:
            _bench(g,x,z,k=='east')
    for _,x,z in m['drinks']:
        _drinks(g,x,z)
    _bin(g,*m['bin'][0][1:])
    s.notes.append(dict(section='Basketball | perimeter and seating',source=FILE,
                        retired=n,east=EAST,seats=len(m['east'])+len(m['north'])))
    return views(DATA,'groundlife')


def extend_entries(byid,ref,pose,data,prefix,namespace,bid):
    """Outdoor venues only become available after site_catalog's first pass."""
    b=byid[bid]
    for key,s in data['sources'].items():
        name=namespace+'.'+key.upper()
        ref(name,s['title'],s['url'],s['observation'],s['date'])
        if name not in b['sourceIds']:
            b['sourceIds'].append(name)
    for row in views(data,prefix):
        if row['id']!=bid:
            continue
        assert all(len(p)<4 or p[3].get('code')!=row['code'] for p in b['near'])
        b['near'].append(pose(row['title'],row['target'],row['eye'],row['fov'],row['aspect'],row['code']))
        b.setdefault('fieldNotes',[]).append([row['title'],row['description']])
        if row['title'] not in b['aliases']:
            b['aliases'].append(row['title'])
    return b


def catalog(byid,add,ref,pose):
    b=extend_entries(byid,ref,pose,DATA,'groundlife','GROUNDLIFE','XY-BASKET')
    b.update(foot=[dict(shell=[[9,57],[EAST,57],[EAST,217],[9,217]])],bounds=[9,57,EAST,217],
             area=round((EAST-9)*160,2),geometryUpdated=True,
             latestChange='补齐东侧和北侧木凳，拓宽东边缓冲带，调整围网、灯杆与接路。')
    b['facade']+='东侧有一排带扶手的木凳和两台饮料机，北边两条长凳两端敞开。'
    b['limits']+=DATA['limits']
