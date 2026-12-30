"""Read back Shahe east residential geometry and public viewpoints.

Run with python -X utf8 tools/walk-sh-audit.py. Coordinates are local to
this model. The checks cover mesh continuity and placement, including the
visibility of the three red characters on the clinic sign and paths between the doors.
They provide no measurements or guarantees of pedestrian access on site.
"""
from pathlib import Path
import hashlib
import json
import runpy
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
helpers=runpy.run_path(str(ROOT/'tools/field-audit.py'))
Scene,hits,path_check,distinct=[helpers[k]for k in ('Scene','hits','path_check','distinct')]


def clinic(g):
    import walk_sh as o
    t=g.region((422.65,-54,474,-11),-.2,11.8)
    st=g.region((425.1,-53.5,473.4,-12.0),-.2,10.5,[g.static])
    stats={'static':int(distinct(st))}
    steps=t[t[:,:,1].max(1)<.67]
    heights=[]
    for i,p in enumerate(o.C):
        for along in (-2.207,0,2.207):
            xy=p+o.V[i]*along+o.N[i]*np.array([.72,1.43,2.391,2.635,2.86,3.027,3.406])[:,None]
            h=hits(steps,xy)
            assert np.allclose(h[:3],.444,atol=.008) and np.allclose(h[3:5],.293,atol=.003) and np.all((h[5:]>.126)&(h[5:]<.161)),(i,along,xy,h)
            heights.extend(h.tolist())
    stats['levels']=sorted({round(x,3) for x in heights})
    stats['stepSamples']=len(heights)
    # Test through the six shared edges between the seven chord sections.
    ed=[]
    for i in range(1,7):
        for norm,alt in ((2.083,.444),(2.777,.293)):
            xy=o._offset(norm)[i]+o.V[i]*np.linspace(-.095,.095,31)[:,None]
            h=hits(steps,xy)
            assert np.allclose(h,alt,atol=.009),(i,alt,h)
            ed.extend(h)
    stats['seamSamples']=len(ed)
    # Street through to the upper landing, then forecourt to original bridge.
    steps=g.region((416.01,-64.1,471.99,-12),-.41,.65)
    steps=steps[steps[:,:,1].max(1)<.71]
    xy=np.concatenate([np.linspace((421.2,-17.35),(435.9,-17.35),233),np.linspace((435.9,-17.35),o.C[3]+o.N[3]*.61,245)])
    stats['fromRoad']=path_check(steps,xy,.185,.095)
    stats['toBridge']=path_check(steps,np.linspace((431.841,-18.29),(431.841,-62.351),551),.052,.095)
    # The letter baseline and top row sit clear of the central louvre.
    q=t.copy();q[:,:,[0,2]]=(q[:,:,[0,2]]-o.C[3])@np.array([o.V[3],o.N[3]]).T
    sign=q[(q[:,:,2].min(1)>.9122)&(q[:,:,2].max(1)<.9138)&(q[:,:,1].min(1)>3.31)&(q[:,:,1].max(1)<3.91)]
    assert len(sign)==204,len(sign)
    shown=hits(q,sign.mean(1)[:,:2],2)
    assert np.allclose(shown,.913,atol=.001),shown
    stats['letterTriangles']=len(shown)
    return stats

def pairs(g):
    t=g.region((240.,-66.48,410.26,12.86),-.26,24.35)
    static=g.region((283.,-66.14,369.4,-33.11),-.26,23.8,[g.static])
    stats={'static':int(distinct(static))}
    slab=t[t[:,:,1].max(1)<.48]
    stats['cross']=path_check(slab,np.linspace((244.5,-61.364),(409.042,-61.364),1881),.031,.102)
    stats['arm']=path_check(slab,np.linspace((326.069,-63.032),(326.069,12.746),965),.031,.102)
    for i,(start,end,z) in enumerate(((326.069,349.921,-21.5),(326.069,301.299,-20.))):
        stats['court'+str(i+1)]=path_check(slab,np.linspace((start,z),(end,z),601),.05,.105)
    # The two plaques still face each other. Inspect the shifted lettering
    # from the road instead of verifying only the facade materials.
    for n,x,z,sgn in ((1,335.,-48.606,-1),(2,318.,-48.557,1)):
        subset=t.copy()
        subset[:,:,0]=(subset[:,:,0]-x)*sgn
        subset=subset[(subset[:,:,0].max(1)<2.50)&(subset[:,:,0].min(1)>-.3)]
        p=hits(subset,[(4.14,z-.517),(4.444,z+.412),(4.559,z+.257)],0)
        assert np.all(p>.165)&np.all(p<.217),(n,p)
        stats['plate'+str(n)]=p.round(4).tolist()
    cycles=np.concatenate([g.placements(k) for k in ('Cycle blue','Cycle gold')])
    cycles=cycles[(cycles[:,0]>331.)&(cycles[:,0]<337.)&(cycles[:,2]>-32.)&(cycles[:,2]<-8.)]
    assert len(cycles)==8
    ground=hits(slab,cycles[:,[0,2]])
    assert np.allclose(cycles[:,1],ground,atol=.003),ground
    stats['cycles']=len(cycles)
    rear=t[(t[:,:,2].min(1)>-52.)&(t[:,:,2].max(1)<-49.)].copy()
    rear[:,:,2]*=-1
    samples=[(315.972+u,3.046+3.421*i+v) for i in range(1,6)for u in (-.538,.538)for v in (-.504,.504)]
    h=hits(rear,samples,2)
    assert np.allclose(h,50.444,atol=.002),h
    stats['squareLights']=len(samples)
    return stats

def yard(g):
    t=g.region((294.,-155.,362.,-121.),-.26,12.1)
    st=g.region((295.1,-151.191,360.383,-129.442),-.19,8.49,[g.static])
    stats={'static':int(distinct(st))}
    # Verify that no old pillar remains in the rising sweep of either flight.
    low=t[t[:,:,1].max(1)<2.608]
    for n,x,z,k,start,end,level in ((3,296,-141,1,303.732,296.827,2.579),(4,360,-139,-1,349.519,359.202,2.511)):
        def cast(r):
            coords=np.c_[np.linspace(start,end,503),np.full(503,z+r)]
            y=hits(low,coords)
            assert y.min()>.17 and abs(y[-1]-level)<.005,(n,y.min(),y[-1])
            assert np.abs(np.diff(y)).max()<.184,np.abs(np.diff(y)).max()
            return np.round(y[np.r_[True,np.diff(y)>.035]],4).tolist()
        runs=[cast(v) for v in (-4.04,0.,4.04)]
        assert runs[0][1:]==runs[1][1:]==runs[2][1:] and np.ptp(np.array(runs)[:,0])<.02,runs
        stats['rise'+str(n)]=runs[1]
        assert len(runs[1])==(15 if n==3 else 20),runs[1]
        pt=[(x+k*2.36,z+a)for a in (-6.777,-6.223,-5.775,5.775,6.223,6.777)]
        b=hits(low,pt)
        assert (b>2.486).all(),b
        stats['wingBases'+str(n)]=b.round(3).tolist()
        # Look along a cross-section from the road side through the two pier
        # centrelines. The shaft and extended cap must reach the soffit.
        q=t.copy();q[:,:,0]=(q[:,:,0]-x)*k
        pr=q[(q[:,:,0].min(1)>3.2)&(q[:,:,0].max(1)<4.4)]
        for u in ((-5.909,7.289) if n==3 else (-6.785,6.785)):
            top=(7.886+.07375*u) if n==3 else 7.882
            hs=hits(pr,[(y,z-u*k)for y in np.linspace(.287,top,211)],0)
            assert np.isfinite(hs).all()and hs.min()>4.13,(n,u,hs.min())
        intrusions=q[(q[:,:,0].min(1)>2.89)&(q[:,:,0].max(1)<5.06)&(q[:,:,1].max(1)>5.)&(q[:,:,1].min(1)<1.88)&(q[:,:,2].min(1)>z-5.24)&(q[:,:,2].max(1)<z+5.24)]
        assert not len(intrusions),(n,len(intrusions))
    # Read back the route and court fixtures from final geometry.
    slab=t[t[:,:,1].max(1)<.41]
    a=[(303.67,-141.),(324.9,-141.),(330.2,-139.),(349.60,-139.)]
    stats['shared']=path_check(slab,np.concatenate([np.linspace(p,q,376)for p,q in zip(a,a[1:])]),.031,.189)
    pts=g.placements('Garden disc lights')
    p=pts[(pts[:,0]>303.6)&(pts[:,0]<352)&(pts[:,2]>-147)&(pts[:,2]<-132)]
    assert len(p)==8 and (abs(p[:,1]-hits(slab,p[:,[0,2]]))<.019).all(),p
    b=np.concatenate([g.placements(k)for k in ('Cycle blue','Cycle gold')])
    b=b[(b[:,0]>303.6)&(b[:,0]<352)&(b[:,2]>-147)&(b[:,2]<-132)]
    assert len(b)==16 and (abs(b[:,1]-hits(slab,b[:,[0,2]]))<.022).all(),b
    stats.update(lamps=len(p),cycles=len(b),stairSamples=3018,collarSamples=844)
    return stats

def connection(g):
    t=g.region((305.,-141.,353.,-60.),-.32,7.6)
    st=g.region((309.76,-130.52,347.79,-66.09),-.32,8.25,[g.static])
    stats={'static':int(distinct(st))}
    slab=t[t[:,:,1].max(1)<.404]
    # The leg to No.4 passes between the actual instanced lamps and the
    # short benches. A height-only road check would miss a wooden seat.
    for x in (337.282,338.112,339.059):
        pts=np.linspace((x,-62.034),(x,-139.56),1822)
        stats['lane'+str(x)]=path_check(slab,pts,.036,.13)
        assert hits(t,pts).max()<.304,('above lane',x)
    # The join between the two off-axis entry aprons is a short taper.
    # Sample the full width to detect even a narrow strip of exposed soil.
    pts=np.array([(x,z)for x in np.linspace(324.932,330.143,55)
                  for z in np.linspace(-130.481,-136.714,171)])
    h=hits(slab,pts)
    assert np.isfinite(h).all()and h.min()>.177 and h.max()<.263,(h.min(),h.max())
    stats['apronJoint']=dict(samples=len(h),minimum=round(float(h.min()),4))
    # Use the photographed transverse walkway at z=-105.42. A diagonal
    # shortcut would cut across the recess around a braced young tree.
    path=[(326.964,-62.018),(326.964,-105.42),(333.864,-105.42),
          (334.016,-119.931),(338.179,-124.622),(338.179,-139.033)]
    p=np.concatenate([np.linspace(a,b,315)for a,b in zip(path,path[1:])])
    stats['fromJunction']=path_check(slab,p,.038,.13)
    assert hits(t,p).max()<.304
    # Read the five planting shapes independently of the generating module.
    beds=[(315.,-78.),(315.,-96.),(321.,-68.),(331.,-72.07),(331.,-83.45),
          (331.,-95.01),(318.,-114.3),(324.,-122.),(330.27,-126.392),(325.7,-129.)]
    h=hits(slab,beds)
    assert np.allclose(h,.288,atol=.003),h
    opening=hits(slab,[(321.1,-125.297),(326.8,-125.612)])
    assert np.all((opening>.179)&(opening<.216)),opening
    stats['plantingSamples']=len(h)
    for name,n in (('Way tree',4),('Braced sapling',5),('Residence curved arm light',4),
                   ('Cycle blue',4),('Cycle gold',2)):
        a=g.placements(name)
        a=a[(a[:,0]>309.73)&(a[:,0]<347.86)&(a[:,2]>-130.53)&(a[:,2]<-66.16)]
        assert len(a)==n,(name,len(a))
        grade=hits(slab,a[:,[0,2]])
        assert np.all(np.abs(grade-a[:,1])<.029),(name,grade,a[:,1])
        if name in ('Braced sapling','Residence curved arm light'):
            width=1.172 if name=='Braced sapling' else .344
            gap=np.min(np.abs(a[:,0,None]-np.array([310.102,333.912,341.224])))
            assert gap>width,(name,gap)
        # No placement centre lies in the dedicated side road.
        assert not np.any((a[:,0]>334.934)&(a[:,0]<340.422))
        stats[name]=len(a)
    return stats


def catalog(g):
    from sitekit import read
    pack=read(ROOT/'evidence/site-built-shahe.json')
    campus=read(ROOT/'src/assets/campuses.json')['campuses']['shahe']
    assert g.sha==pack['model']['sha256']==campus['assets']['lite']['sha256']
    assert len({b['id']for b in campus['items']})==len(campus['items'])
    ids={b['id']:b for b in campus['items']}
    prefix='refine-obs-walksh'
    additions=[r for r in pack['entries']if r.get('code','').startswith(prefix)]
    assert len(additions)==len({r['code']for r in additions})==28
    for num,count in zip(('',2,3,4),(6,8,7,7)):
        assert sum(r['code'].startswith(prefix+str(num)+'-')for r in additions)==count
        proof=read(ROOT/'evidence'/('walk-sh'+str(num)+'.json'))
        assert proof['campus']=='shahe'
        assert all(k in ids for k in proof['ids'])
        assert all(r.get('url','').startswith('https://')for r in proof['sources'].values())
    for row in additions:
        b=ids[row['id']]
        a=[v for v in b['near']if len(v)>3 and (v[3]or{}).get('code')==row['code']]
        assert len(a)==1 and a[0][0]==row['title']
        assert np.array_equal(a[0][1:3],[row['target'],row['eye']])
        assert a[0][3]['fov']==row['fov'] and a[0][3]['aspect']==row['aspect']
        assert any(k==row['title']and note for k,note in b['fieldNotes'])
        assert any(campus['sources'][key]['url']==row['url']for key in b['sourceIds'])
    # Baseline at 376e2d0. Canonicalise JSON so indentation and object key
    # order do not affect the comparison. Preserve order within a building.
    prior=sorted([[q['id'],v]for q in campus['items']for v in q.get('near')or[]
        if len(v)<4 or not (v[3]or{}).get('code','').startswith((prefix,'refine-obs-groundsh','refine-obs-sightsh'))],key=lambda a:a[0])
    def digest(data):
        canonical=json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':'))
        return hashlib.sha256(canonical.encode('utf8')).hexdigest()
    assert len(prior)==307 and digest(prior)=='ded341aa8d0e99e3e7215573a27e99d0fbab563318a1432d6944d17f59d9c8af'
    assert digest(campus['landmarks'])=='96520603602269339ab2eca9c63536921b7857126c6cf5579bcf79a517766b61'
    return dict(oldPoses=len(prior),landmarks=len(campus['landmarks']),newPoses=len(additions),
                places=sorted({r['id']for r in additions}))


def run(key='shahe'):
    if key!='shahe':raise ValueError('This check is scoped to Shahe.')
    if not __debug__:raise RuntimeError('Assertions are required.')
    g=Scene(key)
    report={'sha256':g.sha}
    for check in (catalog,clinic,pairs,yard,connection):
        report[check.__name__]=check(g)
    return report


if __name__=='__main__':
    result=run()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    (ROOT/'qa').mkdir(exist_ok=True)
    (ROOT/'qa/walk-sh-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
