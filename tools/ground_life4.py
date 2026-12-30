"""Dayuncun, courtyards of Nos. 7–10. Preserve roof, stair cores and ends."""
import numpy as np
from observed_village import Block
from sitekit import ROOT, read, Geometry
from walk_life import views,replace_detail

FILE='evidence/ground-life4.json'
DATA=read(ROOT/FILE)
LIGHT='#dddcd4'
GLASS=['pane:#426671','pane:#4d6d76','pane:#41626f','pane:#547478']
RAIL='#7a8887'
CREAM='#ddd1af'
SIDE='#989b91'


def _retire(s):
    # The old regular windows and the separately spaced boxes occupied
    # different grids. Restrict replacement to the precise depth of the
    # courtyard-facing finishes. Full-width plinths and roof returns remain.
    counts={i:0 for i in range(7,11)}
    def old(m,t,lo,hi,c):
        out=np.zeros(len(t),dtype=bool)
        for i in counts:
            b=Block(i)
            ids=np.flatnonzero((abs(c[:,0]-b.x)<31)&(abs(c[:,2]-b.z)<31)&
                               (lo[:,1]>.10)&(hi[:,1]<b.h+.101))
            if not len(ids):continue
            u,d=b.local(t[ids])
            good=((d.min(1)>b.t*.5+.03)&(d.max(1)<b.t*.5+1.08)&
                  (np.abs(u).max(1)<b.w*.5+.351)&(np.ptp(u,axis=1)<3))
            out[ids[good]]=True
            counts[i]+=int(good.sum())
        return out
    prev=len(s.strip)
    s.edit({59},old,'Dayuncun | glazing behind projecting covers on 7 to 10')
    n=sum(q['removed'] for q in s.strip[prev:])
    assert list(counts.values())==[3650,3608,3680,4874] and n==sum(counts.values()),counts
    # Replay the exact louvres from refine_xy and observed_village so an
    # unrelated panel elsewhere on the same building cannot disappear.
    screens=Geometry(s.key)
    for i in counts:
        b=Block(i)
        f=b.front(screens)
        for u in np.arange(-b.w/2+3,b.w/2-1.5,6.41):
            screens.begin('Dayuncun | south stair housings' if abs(u-.347*b.w)<2.93 else 'xy-r-SS'+str(130+i))
            for y in np.linspace(2.18,b.h-1.72,b.k):
                f.pane(-u,y-.514,b.t*.5+.961,.854,.623,'#a99f80')
                for dy in (-.159,.116):
                    f.pane(-u,y-.514+dy,b.t*.5+.979,.82,.074,'#ddd7bc')
    return n+replace_detail(s.static,screens,6*(7*13+6*15+5*17+6*19))


def _window(f,u,y,d,w,color):
    h=1.474
    f.pane(u,y,d+.083,w+.16,h+.164,LIGHT)
    f.pane(u,y,d+.101,w,h,color)
    f.pane(u-.086*w,y,d+.126,.052,h,'#c1caca')
    f.pane(u+.196*w,y+.38,d+.128,.594*w,.046,'#bdc7c7')
    f.blade(u,y-.811,d+.022,d+.213,w+.185,SIDE)
    f.pane(u,y-.836,d+.213,w+.185,.057,'#c6c9c1')


def _shelf(f,u,y,d,recess):
    width=1.392 if recess else 1.232
    left,right=u-width*.5,u+width*.5
    # Independent slab, opaque front screen and an open, lined return.
    # The lowest rear edge runs inside the wall, not in front of a pane.
    f.blade(u,y,d-.036,d+1.121,width,'#ccc4af')
    f.blade(u,y-.113,d-.031,d+1.121,width,'#a7a495')
    f.pane(u,y-.0565,d+1.121,width,.113,'#d9d1ba')
    f.pane(u,y+.456,d+1.081,width-.063,.914,CREAM)
    f.pane(u,y+.457,d+.994,width-.064,.914,'#b5a989')
    f.blade(u,y+.916,d+.984,d+1.101,width-.045,'#efe1bd')
    for x,k in ((left,1),(right,-1)):
        f.fin(x,y-.113,y,d+.017,d+1.121,'#bcb5a3')
        f.fin(x+k*.033,y,y+.913,d+.994,d+1.081,'#b3a990')
        for dy in (.216,.435,.657,.88):
            f.fin(x+k*.061,y+dy-.019,y+dy+.019,d+.015,d+1.032,RAIL)


def _facade(g,b):
    f=b.front(g)
    d=b.t*.5
    pitch=(b.h-.06)/b.k
    mid=-b.u
    # Close off the old gap between the exterior base and garden lawn.
    f.box(0,.105,d-.01,b.w-.024,.512,.249,'#979c98')
    f.box(mid,.059,d+.694,4.86,.387,1.455,'#a6aaa3')
    f.box(0,.351,d+.064,b.w-.137,.082,.162,'#b1b4ae')
    n=0
    for a,c,count,edge in [(-b.w*.5+.338,mid-2.591,2 if b.n==10 else 1,-1),
                           (mid+2.591,b.w*.5-.338,5 if b.n==7 else 4,1)]:
        assert c-a>7.1
        # The narrow, recessed bay is at the outer end of each run.
        narrow=2.128
        centre=a+narrow*.5 if edge<0 else c-narrow*.5
        f.pane(centre,b.h*.5+.163,d+.087,1.945,b.h-.437,'#9eaaa9')
        for side in (-1,1):
            f.box(centre+side*1.002,b.h*.5+.143,d+.171,.177,b.h-.273,.357,'#bbc0be')
        start=a+narrow if edge<0 else a
        end=c if edge<0 else c-narrow
        span=(end-start)/count
        assert 4.39<span<6.55,(b.n,span)
        w=min(1.546,(span-1.827)*.5-.18)
        for k in range(b.k):
            y=.06+pitch*k
            f.pane(centre,y+2.12,d+.102,1.594,1.34,'pane:#425965')
            f.pane(centre,y+2.12,d+.141,.061,1.34,'#aeb8b4')
            f.pane(centre,y+2.521,d+.138,1.611,.045,'#b4c1c0')
            _shelf(f,centre,y+.642,d,True)
            n+=1
            for j in range(count):
                u=start+(j+.5)*span
                for side in (-1,1):
                    win=u+side*(span*.5+.633)*.5
                    assert abs(win-u)-w/2-.08>.636
                    _window(f,win,y+1.905,d,w,GLASS[(k*13+j*7+side+b.n)%4])
                _shelf(f,u,y+.609,d,False)
                n+=1
    return n


def build(s):
    assert s.key=='xueyuan'
    n=_retire(s)
    g=s.static
    g.begin('Dayuncun | south row garden elevations')
    shelves=[_facade(g,Block(k)) for k in range(7,11)]
    s.notes.append(dict(section='Dayuncun | south garden elevations',source=FILE,
                        retired=n,screenCounts=shelves))
    return views(DATA,'groundlife4')


def catalog(byid,add,ref,pose):
    for num in range(7,11):
        b=byid['SS'+str(130+num)]
        for k in (['property','fire','court','ten'] if num==10 else ['property','fire','court']):
            s=DATA['sources'][k]
            name='GROUNDLIFE4.'+k.upper()
            ref(name,s['title'],s['url'],s['observation'],s['date'])
            if name not in b['sourceIds']:
                b['sourceIds'].append(name)
        b['facade']+='朝庭院一侧有成对的浅框窗，窗组之间可见米黄色挡板、侧边横条和薄挑板。'
        b['limits']+=DATA['limits']
        b['geometryUpdated']=True
        b['latestChange']='调整朝庭院一面的窗间墙和成列的外挑挡板，保留原有竖窗带和屋盖。'
