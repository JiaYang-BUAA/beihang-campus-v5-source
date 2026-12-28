"""Last pass on street furniture and planting after survey masks have been applied."""
from collections import Counter
import numpy as np
import shapely as sh
from sitekit import ROOT, read, array

# First group denotes paired meshes, the second group denotes self-contained
# trees. Exclude the 491 low bushes in the separately instanced Hangzhou grove.
GROVES = {
    'xueyuan': ([(4,[3]),(8,[9])], [11,12]),
    'shahe': ([(1,[2])], [10,11,12,13]),
    'hangzhou': ([(3,[4,5,6])], [7])
}

def apply_plan(s, moves):
    seen=set()
    for move in moves:
        x,z=move['to']
        for node,idx in move['members']:
            assert (node,idx) not in seen, (s.key,node,idx)
            seen.add((node,idx))
            old=s.inst[node][idx] if isinstance(node,int) else s.places[node][idx]
            if np.max(np.abs(np.array([old[0],old[2]])-move['from']))>.00081:
                raise ValueError(('Stale streetscape offset',s.key,node,idx,move['from'],old))
            if isinstance(node,int):
                s.inst[node][idx,[0,2]]=[x,z]
            else:
                _,height,_,angle,scale=old
                s.places[node][idx]=(x,height,z,move.get('aim',angle),scale)

def vertical_groups(key,instances):
    """Every freestanding trunk in a grove has exactly one matching crown."""
    pairs,singles=GROVES[key]
    for node,others in pairs:
        lookup={}
        for cn in others:
            for j,(x,y,z) in enumerate(instances[cn]):
                k=(round(float(x),3),round(float(z),3))
                lookup.setdefault(k,[]).append((cn,j))
        for i,(x,_,z) in enumerate(instances[node]):
            k=(round(float(x),3),round(float(z),3))
            assert len(lookup.get(k,[]))==1, (key,'detached or duplicated crown',node,i,k)
            yield [(node,i),lookup.pop(k)[0]]
        if key=='hangzhou':assert len(lookup)==601  # independent bushes or static branch sets
        else:assert not lookup
    for n in singles:
        for j in range(len(instances[n])):yield [(n,j)]

def terrain_faces(site):
    """Use the retained surfaces, including additions, not the original flat site."""
    for n in site.d['nodes']:
        if 'mesh' not in n or 'EXT_mesh_gpu_instancing' in n.get('extensions',{}):continue
        assert not any(k in n for k in ('matrix','scale','translation','rotation'))
        for i,p in enumerate(site.d['meshes'][n['mesh']]['primitives']):
            if n['mesh']==0 and i in site.cache:
                v,idx,keep=site.cache[i]
                idx=idx[keep]
            else:
                v=array(site.d,site.b,p['attributes']['POSITION'])
                idx=array(site.d,site.b,p['indices']).reshape(-1,3)
            keep=(v[:,1]>=-.43)&(v[:,1]<.94)
            yield v[idx[keep[idx].all(1)]]
    for parts in site.static.parts.values():
        if parts:yield np.concatenate(parts)

def elevations(xz,triangles):
    # Interpolate local surface elevation. Small plates, bench slats and
    # vertical faces cannot safely serve as terrain.
    pos=sh.STRtree(sh.points(xz))
    level=np.full(len(xz),-np.inf)
    for chunk in triangles:
        a=chunk[:,:,1]
        q=chunk[(a.min(1)>=-.43)&(a.max(1)<.94)&(np.ptp(a,axis=1)<.24)].astype('d')
        if not len(q):continue
        normal=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        keep=(abs(normal[:,1])>.071)&(np.linalg.norm(normal[:,[0,2]],axis=1)<abs(normal[:,1])*.29)
        q=q[keep]
        if not len(q):continue
        ii,jj=pos.query(sh.polygons(q[:,:,[0,2]]),predicate='intersects')
        if not len(jj):continue
        n=normal[keep][ii];p=q[ii,0]
        y=p[:,1]-((xz[jj]-p[:,[0,2]])*n[:,[0,2]]).sum(1)/n[:,1]
        np.maximum.at(level,jj,y)
    return level

def bases(doc,buf,instances,groups):
    y={}
    for node in {row[0][0] for row in groups}:
        n=doc['nodes'][node];obj=doc['meshes'][n['mesh']]
        attrs=n['extensions']['EXT_mesh_gpu_instancing']['attributes']
        if 'ROTATION' in attrs:
            R=array(doc,buf,attrs['ROTATION'])
            # Only horizontal rotations occur on these instances.
            assert abs(R[:,[0,2]]).max()<.001,(node,'tree not upright')
        dy=min(float(array(doc,buf,p['attributes']['POSITION'])[:,1].min()) for p in obj['primitives'])
        y[node]=instances[node][:,1]+dy*array(doc,buf,attrs['SCALE'])[:,1]
    return np.array([y[node][idx] for (node,idx),*rest in groups])

def seat(s):
    groups=list(vertical_groups(s.key,s.inst))
    xz=np.array([s.inst[n][i,[0,2]] for (n,i),*rest in groups],dtype='d')
    floor=elevations(xz,terrain_faces(s))
    base=bases(s.d,s.b,s.inst,groups)
    gap=base-floor
    moved=0
    for row,dy in zip(groups,gap):
        if not .011<dy<.91:continue
        # Translate the pair as one rigid unit. Leave embedded trunks in
        # place, seat hovering bases just inside the ground (18 mm).
        for n,i in row:s.inst[n][i,1]-=np.float32(dy+.018)
        moved+=1
    return {'checked':len(groups),'seated':moved,'noSupport':int(np.sum(~np.isfinite(floor))),
            'maxGapBefore':round(float(gap[np.isfinite(floor)].max()),4)}

def build(s):
    plan=read(ROOT/'evidence/observed-verges.json')['campuses'][s.key]
    apply_plan(s,plan)
    if s.key=='xueyuan':
        # The old diagonal lawn ends on a different bearing than the
        # sandstone footpath. Cover the exposed strip of dark plinth.
        from shapely.geometry import Polygon
        g=s.static
        g.begin('xy-dayun-outer-verge')
        verge=Polygon([(-415.0,429.4),(-414.28,429.4),(-312.76,535.31),(-345.64,535.31)])
        g.poly(verge,-.135,'lawn:#91aa63',.38)
        # Continuous low stone edging at the inner edge of the pavement.
        g.stroke(-408.982,439.47,-345.81,534.47,.059,.181,'#bcbab1')
    if s.key=='hangzhou':
        # The V2 bark mesh retains a branch fork centred here, but lacks
        # the lower shaft. Restore the missing link into the grass bank.
        x,h,z=s.inst[5][200]
        assert np.allclose([x,h,z],[-257,4.6125,-23],atol=.002)
        g=s.static
        g.begin('hz-west-rejoined-trunk')
        g.post(x,z,.471,1.22,.137,'#c2c4b6',8)
        g.post(x,z,1.214,3.89,.123,'#77614b',8)
        for a in (0,2.0944,4.1888):
            g.pipe((x,2.756,z),(x+1.162*np.cos(a),4.375,z+1.162*np.sin(a)),.069,'#766448',6)
    checked=seat(s)
    corrections=Counter(move['cause']for move in plan)
    poles=sum('aim'in move for move in plan)
    s.notes.append({'section':'Street and court clearance','evidence':'evidence/observed-verges.json',
                     'moved':dict(corrections),'trees':len(plan)-poles,'lamps':poles,'vertical':checked})
    print(s.key,'streets',len(plan)-poles,poles,checked,flush=True)
