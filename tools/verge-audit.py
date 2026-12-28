"""Re-open final GLBs. Check planting after compaction, including real triangle heights."""
from sitekit import *
from observed_verges import vertical_groups,bases
from plan_surfaces import read_faces

def survey(d,b,coords):
    # Independent 2.5-D point query via triangle bounds + barycentrics.
    tree=sh.STRtree(sh.points(coords))
    levels=np.full(len(coords),-np.inf)
    mats=['']*len(coords)
    for node in d['nodes']:
        if 'mesh' not in node or node.get('extensions',{}).get('EXT_mesh_gpu_instancing'):continue
        for part in d['meshes'][node['mesh']]['primitives']:
            label=d['materials'][part['material']]['name']
            v=array(d,b,part['attributes']['POSITION'])
            idx=array(d,b,part['indices']).reshape(-1,3)
            low=(v[:,1]>=-.49)&(v[:,1]<1.05)
            q=v[idx[low[idx].all(1)]].astype(float)
            if not len(q):continue
            q=q[np.ptp(q[:,:,1],axis=1)<.3]
            x,y,z=np.moveaxis(q,2,0)
            dx=x[:,1:]-x[:,:1];dz=z[:,1:]-z[:,:1]
            den=dx[:,0]*dz[:,1]-dx[:,1]*dz[:,0]
            live=np.flatnonzero(abs(den)>.062)
            if not len(live):continue
            keys,rows=tree.query(sh.box(x[live].min(1),z[live].min(1),x[live].max(1),z[live].max(1)))
            ii=live[keys]
            rx,rz=(coords[rows]-q[ii,0][:,[0,2]]).T
            u=(rx*dz[ii,1]-rz*dx[ii,1])/den[ii]
            a=(rz*dx[ii,0]-rx*dz[ii,0])/den[ii]
            sel=(u>=-1e-8)&(a>=-1e-8)&(u+a<=1+1e-8)
            h=y[ii,0]*(1-u-a)+y[ii,1]*u+y[ii,2]*a
            for j,val in zip(rows[sel],h[sel]):
                if val>levels[j]:levels[j]=val;mats[j]=label
    return levels,mats

def run(k):
    blob=(ROOT/f'src/assets/models/{k}-site.glb.gz').read_bytes()
    d,b,_=glb_parts(blob);ins={};scale={}
    for i,n in enumerate(d['nodes']):
        attr=n.get('extensions',{}).get('EXT_mesh_gpu_instancing',{}).get('attributes',{})
        if not attr:continue
        pos=array(d,b,attr['TRANSLATION'])
        ins[i]=pos
        name=d['materials'][d['meshes'][n['mesh']]['primitives'][0]['material']]['name'].split(' |')[0]
        if name in ('Street standard','Way tree','Braced sapling','South Lake willow','Low path light','Garden disc lights','Shahe pair of evergreens'):
            ins[name]=pos
    moves=read(ROOT/'evidence/observed-verges.json')['campuses'][k]
    for m in moves:
        for n,i in m['members']:
            assert np.linalg.norm(ins[n][i,[0,2]]-m['to'])<.00008,(k,n,i)
    trees=list(vertical_groups(k,ins))
    records=[a[0] for a in trees]
    if k=='shahe':records.extend((8,i)for i in range(len(ins[8])))
    for n in ins:
        if isinstance(n,str):records.extend((n,i)for i in range(len(ins[n])))
    xz=np.array([ins[n][i,[0,2]] for n,i in records],dtype=float)
    heights,material=survey(d,b,xz)
    low=bases(d,b,ins,trees)
    gap=low-heights[:len(low)]
    unsupported=np.nonzero(gap>.012)[0]
    print(k,'support',len(trees),'unsupported',len(unsupported),[(records[i],xz[i].round(3).tolist(),round(float(low[i]),3),round(float(heights[i]),3),material[i]) for i in unsupported[:6]])
    layers,_=read_faces(blob,[])
    road=sh.union_all(sh.polygons(np.concatenate(layers['road'])),grid_size=.015)
    water=sh.union_all(sh.polygons(np.concatenate(layers['water'])),grid_size=.015)
    onroad=np.flatnonzero(sh.contains_xy(road,*xz.T))
    onwater=np.flatnonzero(sh.contains_xy(water,*xz.T))
    sky=[]
    for j in onroad:
        x,z=xz[j];v=material[j]
        if k=='xueyuan' and 283<x<482 and abs(z-236.4)<.01 and v=='Lawn' and heights[j]>.22:continue
        if k=='shahe' and abs(x-18.18)<.01 and abs(z-320.2)<.01 and v=='Site | tile' and heights[j]>.345:continue
        sky.append(int(j))
    submerged=[]
    for j in onwater:
        x,z=xz[j]
        if k=='hangzhou' and abs(x+151.235)<.01 and abs(z-46.408)<.01 and material[j]=='V4 | survey finishes' and heights[j]>.615:continue
        submerged.append(int(j))
    if k=='xueyuan':
        assert not sh.contains_xy(rect(-328.4,222,-257.6,247),*xz.T).any()
    for j in (sky+submerged)[:5]:print('unexpected',records[j],xz[j],material[j],heights[j])
    print(k,'overlaps lower layers',len(onroad),len(onwater),'unexpected',len(sky),len(submerged))
    return {'model':digest(gzip.decompress(blob)),'groundTested':len(trees),'checkedPoints':len(xz),
            'withoutSupport':[{'record':records[j],'point':xz[j].round(4).tolist(),'base':float(low[j])} for j in unsupported],
            'maxFiniteGap':round(float(gap[np.isfinite(gap)].max()),4),
            'roadUnderRaisedSurfaces':len(onroad)-len(sky),'pondBehindBank':len(onwater)-len(submerged),
            'surfaceConflicts':len(sky)+len(submerged),'movedLamps':sum('aim'in q for q in moves),
            'movedTrees':sum('aim'not in q for q in moves),'pass':not sky and not submerged and not len(unsupported)}

if __name__=='__main__':
    report={c:run(c) for c in KEYS}
    write(ROOT/'qa/verge-audit.json',report)
    assert all(t['pass']for t in report.values())
