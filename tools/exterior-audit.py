"""Checks against the emitted geometry of the 2026-12-29 exterior revision.

The tests below read the GLB vertex streams. A successful test means internal
geometric consistency, not surveyed dimensions or permission to enter a site.
"""
import json
from pathlib import Path
from collections import Counter
import numpy as np
from sitekit import ROOT, glb_parts, array, read

PREFIX={'xueyuan':('mainroof','eastmain','extxy','extxy2'),
        'shahe':('extsh','extsh2','workshop','waterfront'),
        'hangzhou':('exthz','exthz2','exthz3','courtglass')}


class Geometry:
    def __init__(self,key):
        self.d,self.data,self.sha=glb_parts((ROOT/'src/assets/models'/f'{key}-site.glb.gz').read_bytes())
        self.names={r.get('extras',{}).get('kind'):r for r in self.d['nodes'] if r.get('extras',{}).get('kind')}
        self.main=self.d['nodes'][0]
        self.static=self.names['Site']

    def placements(self,kind):
        a=self.names[kind]['extensions']['EXT_mesh_gpu_instancing']['attributes']
        return array(self.d,self.data,a['TRANSLATION'])

    def parts(self,nodes=None,material=''):
        for node in nodes or (self.main,self.static):
            for p in self.d['meshes'][node['mesh']]['primitives']:
                name=self.d['materials'][p['material']]['name']
                if material and material not in name:continue
                v=array(self.d,self.data,p['attributes']['POSITION'])
                idx=array(self.d,self.data,p['indices']).reshape(-1,3)
                yield name,v,idx

    def region(self,rect,low=-.52,high=2.,nodes=None,material=''):
        """All triangles whose bounding boxes intersect the given volume."""
        x,z,X,Z=rect
        pieces=[]
        for _,v,idx in self.parts(nodes,material):
            if v[:,0].max()<x or v[:,0].min()>X or v[:,2].max()<z or v[:,2].min()>Z:continue
            for i in range(0,len(idx),100000):
                t=v[idx[i:i+100000]]
                lo=t.min(1);hi=t.max(1)
                take=((lo[:,0]<=X)&(hi[:,0]>=x)&(lo[:,2]<=Z)&(hi[:,2]>=z)
                      &(lo[:,1]<=high)&(hi[:,1]>=low))
                if take.any():pieces.append(t[take])
        assert pieces,(rect,low,high)
        return np.concatenate(pieces).astype(float)


def hits(t,points,axis=1):
    """Highest triangle intersection along a ray parallel to one axis."""
    t=t[:,:,[k for k in range(3) if k!=axis]+[axis]]
    x,z,y=t.transpose(2,0,1)
    ux=x[:,1]-x[:,0];uz=z[:,1]-z[:,0]
    vx=x[:,2]-x[:,0];vz=z[:,2]-z[:,0]
    den=ux*vz-vx*uz
    ok=np.flatnonzero(abs(den)>1e-9)
    t=t[ok];pts=np.asarray(points,dtype=float)
    out=np.full(len(pts),-np.inf)
    cells,ids=np.unique(np.floor(pts/5.),axis=0,return_inverse=True)
    lo=t[:,:,:2].min(1);hi=t[:,:,:2].max(1)
    for k,cell in enumerate(cells*5):
        q=np.flatnonzero(ids.reshape(-1)==k)
        h=ok[np.all((lo<=cell+5.001)&(hi>=cell-.001),axis=1)]
        if not len(h):continue
        dx=pts[q,0,None]-x[h,0]
        dz=pts[q,1,None]-z[h,0]
        a=(dx*vz[h]-dz*vx[h])/den[h]
        b=(dz*ux[h]-dx*uz[h])/den[h]
        use=(a>=-1e-6)&(b>=-1e-6)&(a+b<=1.000001)
        ht=y[h,0]+a*(y[h,1]-y[h,0])+b*(y[h,2]-y[h,0])
        out[q]=np.where(use,ht,-np.inf).max(1)
    return out


def path_check(t,points,step,lower=.005):
    y=hits(t,points)
    assert np.isfinite(y).all(),('gap',np.asarray(points)[~np.isfinite(y)][:3])
    assert y.min()>lower,(np.asarray(points)[int(y.argmin())],y.min())
    dy=abs(np.diff(y))
    assert dy.max()<step,('step',np.asarray(points)[int(dy.argmax())],dy.max())
    return {'samples':len(y),'min':round(float(y.min()),5),'max':round(float(y.max()),5),
            'maxStep':round(float(dy.max()),5)}


def xueyuan(g):
    high='New Main | high light court'
    low='New Main | podium light court'
    t=g.region((277.8,49.8,497.2,229.),22.9,52.2)
    wells=[]
    for name,expect in ((high,8),(low,6)):
        placements=g.placements(name)
        assert len(placements)==expect
        pts=[(x+dx,z+dz) for x,y,z in placements for dx in (-2.,0.,2.) for dz in (-2.,0.,2.)]
        # Any original concrete roof, core lid, equipment plate or floating
        # seam still crossing a central shaft would be hit by these rays.
        y=hits(t,pts)
        assert np.all(y<np.repeat(placements[:,1],9)-1.),(name,y)
        for x,h,z in placements:wells.append([round(float(x),2),round(float(z),2)])
    # Actual tread tops. Consecutive flights in the same well must alternate.
    a=g.region((-8,-6,-3.6,6),-37,.2,[g.names[high]])
    size=np.ptp(a,axis=1)
    mask=(abs(size[:,0]-1.173)<.001)&(abs(size[:,2]-.454)<.001)&(size[:,1]<.0001)
    rows=np.unique(np.round((a[mask].min(1)+a[mask].max(1))/2,4),axis=0)
    assert len(rows)==432 and len(np.unique(rows[:,0]))==2,len(rows)
    levels=rows[rows[:,1].argsort()][1::2]
    assert levels.shape==(216,3)
    runs=levels[:,0].reshape(18,12)
    assert np.ptp(runs,axis=1).max()<.0002 and np.min(abs(np.diff(runs[:,0])))>1.17
    assert np.all(np.diff(levels[:,1])>.147)
    row=g.placements('New Main | double louvre')
    assert len(row)==12 and np.allclose(np.diff(np.sort(row[:,2]).reshape(3,4)),4.05,atol=.001)
    a=g.region((497,40,539,233),-.1,.8)
    # Exclude vertical side walls and any upper wall not on the apron.
    a=a[a[:,:,1].max(1)<.795]
    tests={}
    for offset in (-4,0,4):
        tests['terrace'+str(offset)]=path_check(a,[(x,139.5+offset)for x in np.linspace(510.071,517.1,1411)],.07)
    tests['longitudinal']=path_check(a,[(506.4,z) for z in np.linspace(63.,232.8,3440)],.09)
    tests['spur']=path_check(a,[(x,174.12) for x in np.linspace(506.7,538.932,654)],.076)
    return dict(roofOpenings=len(wells),roofRays=9*len(wells),stairRunsPerTallCourt=len(runs),
                staircaseGap=round(float(np.min(abs(np.diff(runs[:,0])))-1.173),3),
                louvreGroups=len(row),eastPaths=tests)


def shahe(g):
    jets=g.placements('Sky Mirror | spray study')
    north=g.placements('Sky Mirror | spring study')
    assert jets.shape==(200,3) and north.shape==(36,3)
    assert len(np.unique(jets[:,[0,2]],axis=0))==200
    # Compare actual nozzle tips on the old southern manifolds with every
    # new jet. Their local bases should sit just over the shallow water.
    t=g.region((-10.,-10.,-.3,12.4),.519,.56,[g.main],'spray')
    y=hits(t,jets[:,[0,2]])
    assert np.allclose(y,.551,atol=.004),(y.min(),y.max())
    assert np.allclose(jets[:,1],.583,atol=.0001)
    assert sum(len(f) for _,v,f in g.parts([g.static],'Site | porch'))==1832
    a=g.region((-380.,306.,-316.,390.),10.7,16.8,[g.static])
    size=np.ptp(a,axis=1)
    caps=[]
    for width,depth,x,X,z,Z,deck,n in [(2.83,3.897,-379.14,-346.19,361.65,380.19,15.861,8),
                                       (2.63,3.87,-337.702,-317.072,309.21,354.96,10.881,6)]:
        mask=(abs(size[:,0]-width-.29)<.001)&(abs(size[:,2]-depth-.29)<.001)&(abs(a[:,0,1]-deck-.2495)<.001)
        q=a[mask]
        assert len(q)==n*2,(width,len(q))
        edge=float(min(q[:,:,0].min()-x,X-q[:,:,0].max(),q[:,:,2].min()-z,Z-q[:,:,2].max()))
        assert edge>.3,edge
        caps.append(dict(frames=n,edgeMargin=round(edge,3)))
    hits8=(abs(size[:,0]-.644)<.001)&(abs(size[:,2]-2.583)<.001)&(abs(a[:,0,1]-16.163)<.001)
    assert int(hits8.sum())==16
    assert len(np.unique(np.round(a[hits8,:,0].min(1),3)))==8
    return dict(southJets=len(jets),northSpouts=len(north),nozzlesMatched=len(y),lab9=caps,
                betweenRows=int(hits8.sum())//2)


def hangzhou(g):
    a=g.region((-99,-40,99,40),-.3,.66)
    a=a[(a[:,:,1].min(1)>=-.46)&(a[:,:,1].max(1)<.811)]
    lanes={}
    for east in (-1,1):
        for z in (-37.53,37.62):
            x0,x1=(80.427,93.77) if east==1 else (-80.427,-95.893)
            lanes[('E' if east==1 else 'W')+('N' if z<0 else 'S')]=path_check(
                a,[(x,z+.365) for x in np.linspace(x0,x1,511)],.055,.084)
    f=g.region((31.22,-47.41,79.92,-47.19),4.7,22.5,[g.static],'Site | courtglass')
    take=(abs(f[:,:,2]+47.264)<.002).all(1)
    q=f[take]
    assert len(q)==37*4*2,len(q)
    y=np.unique(np.round(q[:,:,1],3));assert np.allclose(y,[4.75,10.60,14.53,18.45,22.4])
    r=np.diff(np.unique(np.round(q[:,:,0],3)))
    assert len(r)==37 and .494<r[-1]/r[0]<.506 and np.max(abs(r[:-1]-r[0]))<.003
    return dict(cornerProfiles=lanes,c7WindowRows=np.round(np.diff(y),3).tolist(),
                c7WindowBays=36.5)


def run(key):
    g=Geometry(key)
    report=read(ROOT/'evidence'/('site-built-'+key+'.json'))
    assert g.sha==report['model']['sha256']
    rows=[a for a in report['entries'] if a.get('code','').startswith(tuple('refine-obs-'+p+'-' for p in PREFIX[key]))]
    assert rows and len(set(a['code'] for a in rows))==len(rows)
    facts={'xueyuan':xueyuan,'shahe':shahe,'hangzhou':hangzhou}[key](g)
    print(key,len(rows),facts,flush=True)
    return dict(key=key,sha256=g.sha,newViews=len(rows),features=sorted(set(a['id']for a in rows)),checks=facts)


if __name__=='__main__':
    import sys
    assert __debug__
    out={k:run(k) for k in (sys.argv[1:] or PREFIX)}
    if len(out)==3:
        (ROOT/'qa').mkdir(exist_ok=True)
        (ROOT/'qa/exterior-audit.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n','utf8')
