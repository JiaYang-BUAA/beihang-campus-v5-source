"""Road and entrance regressions on the emitted models. No claim of surveyed clearance."""
import runpy
import numpy as np
import shapely as sh
from sitekit import ROOT, read, write, array, KEYS
from plan_surfaces import read_faces

base=runpy.run_path(str(ROOT/'tools/exterior-audit.py'))
Geometry,hits=base['Geometry'],base['hits']
survey=runpy.run_path(str(ROOT/'tools/verge-audit.py'))['survey']


def lamps(g,key):
    blob=(ROOT/'src/assets/models'/(key+'-site.glb.gz')).read_bytes()
    layers,_=read_faces(blob,[])
    road=sh.union_all(sh.polygons(np.concatenate(layers['road'])),grid_size=.001)
    # Independently recover the bottom caps of the shafts and the upper
    # faces of the heads from the original, uninstanced mesh. A remaining
    # cap or orphan head must fail even if its matching pole was deleted.
    post,head,size,dx,y,w,L,count={
        'xueyuan':(4,15,.14,.45,6.475,1.2,.50,15),
        'shahe':(12,3,.13,0.,6.2,.75,.35,37),
        'hangzhou':(7,6,.12,.65,7.625,1.6,.40,14)
    }[key]
    def caps(mat,height,width,depth,xoffset=0.):
        p=next(q for q in g.d['meshes'][0]['primitives'] if q['material']==mat)
        a=array(g.d,g.data,p['attributes']['POSITION'])
        f=array(g.d,g.data,p['indices']).reshape(-1,3)
        t=a[f[(abs(a[:,1]-height)<.0002)[f].all(1)]][:,:,[0,2]].astype(float)
        t=t[(abs(np.ptp(t,1)-[width,depth])<.001).all(1)]
        pos,ns=np.unique(np.round((t.min(1)+t.max(1))/2-[xoffset,0],3),axis=0,return_counts=True)
        assert len(pos)==count and (ns==2).all(),(key,mat,len(pos),ns)
        return pos
    base=caps(post,0.,size,size)
    assert np.allclose(base,caps(head,y,w,L,dx),rtol=0,atol=.0011)
    assert np.min(sh.distance(road,sh.points(base)))>size
    checked=0
    raised=0
    # Check the actual base spread of each lamp, with X/Z scale and
    # rotation allowed for by the circumscribed radius of its low section.
    for node in g.d['nodes']:
        name=node.get('name','')
        if not name.startswith(('Street standard |','Instances · Site streetlamp',
                            'Garden disc lights |','Residence curved arm light |','Low path light |',
                            'PT201 cluster lamp |','New Main | shallow Y lamp |','Main Building garden standard |',
                            'HZ dorm disc lamp |','West garden | short garden lamp |')):continue
        attr=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
        pos=array(g.d,g.data,attr['TRANSLATION'])[:,[0,2]].astype(float)
        scale=array(g.d,g.data,attr['SCALE'])[:,[0,2]].max(1) if 'SCALE' in attr else np.ones(len(pos))
        offsets=np.vstack([v[v[:,1]<.32][:,[0,2]]for _,v,_ in g.parts([node])])
        radii=np.linalg.norm(offsets,axis=1).max()*scale
        gap=sh.distance(road,sh.points(pos))-radii
        checked+=len(pos)
        for i in np.flatnonzero(gap<0.):
            # The raised plaza behind the south gate and the paved corner
            # by SS203 cover earlier buried roadway. Only accept a higher
            # finished surface supporting the entire base, never a road label.
            angles=np.arange(16)*np.pi/8
            points=pos[i]+np.r_[[[0.,0.]],np.c_[np.cos(angles),np.sin(angles)]*radii[i]]
            grade,mat=survey(g.d,g.data,points)
            assert key=='shahe' and (name.startswith('PT201 cluster') or name.startswith('Residence curved'))
            assert grade.min()>.17 and not any('road' in m.lower() or 'asphalt' in m.lower() for m in mat),(key,name,i,grade,mat)
            raised+=1
    assert checked>150
    return dict(legacyPairs=count,instanced=checked,overBuriedRoad=raised)


def residence(g):
    # Follow the connected drive from the north street through both
    # residence pairs, including the short lateral jog between the courts.
    t=g.region((321.,-225.,342.,29.),-.15,3.9)
    slab=t[t[:,:,1].max(1)<.51]
    # The taper lands on the slanted edge of the main street, whose
    # asphalt belongs to the original mesh on both ends of this path.
    mat=np.concatenate([g.region((320.,-223.,342.,27.5),.08,.27,[mesh],label)
                        for mesh,label in ((g.static,'Site | road'),(g.main,'Warm grey asphalt'))])
    strips=[((337.678,-218.81),(337.678,-61.49),2.615,3161),
            ((337.678,-61.49),(326.07,-61.49),2.21,251),
            ((326.07,-61.49),(326.07,26.764),3.41,1801)]
    total=0
    jump=0.
    for a,b,w,n in strips:
        p=np.linspace(a,b,n)
        side=np.array([1.,0.]) if a[0]==b[0] else np.array([0.,1.])
        points=np.concatenate([p+off*side for off in np.linspace(-w,w,9)])
        y=hits(slab,points)
        change=float(np.max(abs(np.diff(y.reshape(-1,n),axis=1))))
        assert np.isfinite(y).all() and y.min()>.098 and y.max()<.27 and change<.032,(a,y.min(),y.max(),change)
        surface=hits(mat,points)
        assert np.isfinite(surface).all(),('asphalt gap',points[~np.isfinite(surface)][:5])
        assert (y-surface).max()<.022,('road covered',points[(y-surface).argmax()])
        total+=len(y)
        jump=max(jump,change)
    # Top views alone miss bicycles, planter corners and tree trunks. Intersect
    # the projected solids down to ankle height inside the through corridor.
    band=sh.box(334.975,-218.78,340.381,-64.1)
    lo,hi=t.min(1),t.max(1)
    tall=t[(hi[:,1]>.315)&(lo[:,1]<2.35)]
    if len(tall):
        shapes=sh.polygons(tall[:,:,[0,2]])
        assert not sh.intersects(shapes,band).any(),tall[sh.intersects(shapes,band)][:2]
    for n in (*[g.d['nodes'][i] for i in (1,8,10,11,12,13)],
              *[g.names[a] for a in ('Way tree','Braced sapling','Street standard','Garden disc lights',
                                     'Residence curved arm light','Privet','Cycle blue','Cycle gold')]):
        attr=n['extensions']['EXT_mesh_gpu_instancing']['attributes']
        pos=array(g.d,g.data,attr['TRANSLATION'])
        local=sh.distance(band,sh.points(pos[:,[0,2]]))<3.
        if not local.any():continue
        scales=array(g.d,g.data,attr['SCALE']) if 'SCALE'in attr else np.ones_like(pos)
        turn=array(g.d,g.data,attr['ROTATION']) if 'ROTATION' in attr else np.tile([0.,0.,0.,1.],(len(pos),1))
        for _,a,f in g.parts([n]):
            for j in np.flatnonzero(local):
                _,s,_,c=turn[j]
                p=(a*scales[j])@np.array([[1-2*s*s,0,-2*s*c],[0,1,0],[2*s*c,0,1-2*s*s]])+pos[j]
                # Include the low section of a trunk even if its top is above eye level.
                q=p[f[(p[f,1].min(1)<2.35)&(p[f,1].max(1)>.25)]]
                if len(q):
                    assert not sh.intersects(sh.polygons(q[:,:,[0,2]]),band).any(),(n['name'],j)
    return dict(samples=total,maxStep=round(jump,5),width=5.406)


def entrances(g):
    campus=read(ROOT/'src/assets/campuses.json')['campuses']['shahe']
    result={}
    for no,x,z in ((3,149.121,149.115),(4,148.142,215.58),(5,148.129,280.165)):
        bid='JK20'+str(no+1)
        b=next(q for q in campus['items'] if q['id']==bid)
        v={p[3]['code']:p for p in b['near'] if len(p)>3 and p[3] and 'code'in p[3]}
        code='refine-obs-sightsh-east-j'+str(no)
        assert 'entrance' in v and np.allclose(v[code][1],[x,2.29,z])
        assert v[code][2][0]>x+10 and v['entrance'][2][0]<115.
        label=next(q for q in campus['names'] if q['id']==bid)
        assert ['看东门',code,v[code][0]] in label['doors']
        t=g.region((x-.05,z-4.,152.8,z+4.),-.1,4.68)
        wall=t[(t[:,:,0].min(1)>x-.05)&(t[:,:,0].max(1)<151.5)]
        for u in (-1.4775,-.4925,.4925,1.4775):
            pane,bar=hits(wall,[(1.4,z+u),(1.924,z+u)],axis=0)
            assert abs(pane-x)<.003 and .20<bar-x<.24,(no,u,pane,bar)
        low=t[t[:,:,1].max(1)<.8]
        trace=np.linspace((x+.214,z),(151.55,z),711)
        y=hits(low,trace)
        steps=np.diff(y)
        assert np.isfinite(y).all() and y.min()>.06 and np.sum(steps<-.095)==4 and np.max(abs(steps))<.168,(no,y.min(),y.max(),steps.min())
        street=hits(low,[(152.48,z)])[0]
        assert .103<street<.13
        result[bid]=dict(view=code,doorLeaves=4,rises=4,level=round(float(street),4))
    return result


if __name__=='__main__':
    checks={}
    for key in KEYS:
        g=Geometry(key)
        checks[key]=dict(sha256=g.sha,lamps=lamps(g,key))
        if key=='shahe':
            checks[key].update(drive=residence(g),entrances=entrances(g))
        print(key,checks[key],flush=True)
        del g
    write(ROOT/'qa/street-audit.json',checks)
