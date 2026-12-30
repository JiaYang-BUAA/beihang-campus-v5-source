"""Small in-memory foundry for solid bronze details.

Intersect closed sculpting primitives with parallel sample lines. A face
on the outside of the union is emitted once. Average the crossings of a
cell's edges to locate its surface point. The fine, separate ornaments and
inscriptions never pass through this process. No intermediate mesh files.
"""
import numpy as np
from scipy.ndimage import gaussian_filter


def _sample(faces,pitch):
    triangles=np.asarray(faces,dtype=np.float64).reshape(-1,3,3)/pitch
    origin=triangles.min((0,1))-[3.169851,3.715913,3.435518]
    triangles-=origin
    shape=np.ceil(triangles.max((0,1))).astype(int)+5
    volume=np.zeros(shape,'i2')
    # Project each triangle to a local integer grid; the asymmetric origin
    # keeps the rays off shared edges of the original analytic profiles.
    a,b,c=triangles.transpose(1,0,2)
    u=b-a;v=c-a
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    low=np.ceil(triangles[:,:,:2].min(1)).astype(int)
    ext=np.floor(triangles[:,:,:2].max(1)).astype(int)-low+1
    size=ext.prod(1)
    size[abs(det)<1e-12]=0
    src=np.repeat(np.arange(len(det)),size)
    offset=np.arange(len(src))-np.repeat(size.cumsum()-size,size)
    x=low[src,0]+offset%ext[src,0]
    y=low[src,1]+offset//ext[src,0]
    dx=x-a[src,0];dy=y-a[src,1]
    i=(dx*v[src,1]-dy*v[src,0])/det[src]
    j=(dy*u[src,0]-dx*u[src,1])/det[src]
    keep=(i>=0)&(j>=0)&(i+j<=1)
    f=src[keep]
    z=a[f,2]+i[keep]*u[f,2]+j[keep]*v[f,2]
    np.add.at(volume,(x[keep],y[keep],np.ceil(z).astype(int)),np.sign(det[f]).astype('i2'))
    winding=np.cumsum(volume,axis=2,dtype='i2')
    assert not winding[:,:,-1].any(),'open section in sculpting primitives'
    return origin,winding!=0


def cast(faces,pitch,blur=.64,level=.443):
    """Return vertices and triangles of the exterior in the source frame."""
    origin,inside=_sample(faces,pitch)
    grid=gaussian_filter(inside.astype('f'),blur,mode='constant')
    solid=grid>level
    assert solid.any() and not any(solid.take([0,-1],axis=i).any() for i in range(3))
    # In a checkerboard cell diagonal contact would make four faces share
    # an edge. Fill the nearer empty corner, keeping the surface continuous.
    for _ in range(8):
        changed=False
        for side in range(3):
            f=np.moveaxis(solid,side,0)
            w=np.moveaxis(grid,side,0)
            a,b,c,d=f[:,:-1,:-1],f[:,1:,:-1],f[:,1:,1:],f[:,:-1,1:]
            x,y,z=np.nonzero((a==c)&(b==d)&(a!=b))
            if not len(x):continue
            direction=a[x,y,z].astype(int)
            p,q=w[x,y+direction,z],w[x,y+1-direction,z+1]
            right=q>p
            idx=(x,y+np.where(right,1-direction,direction),z+right)
            f[idx]=True
            w[idx]=np.maximum(2*level-w[idx],level+.08)
            changed=True
        if not changed:break
    assert not changed
    # Four adjacent cells share each crossing. A consistent ordering around
    # each grid edge gives the exposed side of the quad.
    axes=np.eye(3,dtype='i')
    fans=[];cuts=[]
    for k in range(3):
        base=np.stack(np.nonzero(np.diff(solid,axis=k)),axis=1)
        s=grid[tuple(base.T)]
        t=grid[tuple((base+axes[k]).T)]
        p=base+((level-s)/(t-s))[:,None]*axes[k]
        a,b=axes[(k+1)%3],axes[(k+2)%3]
        fan=base[:,None,:]-np.array([[0,0,0],a,a+b,b])
        fan[t>s]=fan[t>s,::-1]
        fans.append(fan)
        cuts.append(p)
    flat=np.concatenate(fans).reshape(-1,3)
    pts=np.repeat(np.concatenate(cuts),4,axis=0)
    _,group=np.unique(np.ravel_multi_index(flat.T,grid.shape),return_inverse=True)
    coords=np.array([np.bincount(group,x) for x in pts.T]).T/np.bincount(group)[:,None]
    q=group.reshape(-1,4)
    def dist(i,j):return np.sum((coords[q[:,i]]-coords[q[:,j]])**2,axis=1)
    switch=dist(0,2)>dist(1,3)
    q[switch]=np.roll(q[switch],-1,axis=1)
    f=q[:,[0,1,2,2,3,0]].reshape(-1,3)
    # Tangential smoothing evens out the grid without erasing the hems.
    n=len(coords)
    a,b=np.r_[q.reshape(-1),np.roll(q,1,axis=1).reshape(-1)],np.r_[np.roll(q,1,axis=1).reshape(-1),q.reshape(-1)]
    for step in (.429,-.216,.315):
        mean=np.array([np.bincount(a,x,minlength=n)for x in coords[b].T]).T/np.bincount(a)[:,None]
        coords+=step*(mean-coords)
    return (coords+origin)*pitch,f


def simplify(v,f,target):
    """Thin the newly cast surface by local edge collapses only. Use
    adjacent face planes to rank candidates. Never move a separate part,
    invert a retained face or collapse an edge across an existing hole."""
    from scipy.sparse import csr_matrix
    for _ in range(50):
        n=len(v)
        if len(f)<=target:break
        xyz=v[f]
        norm=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
        norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-10)
        forms=(norm[:,:,None]*norm[:,None,:]).reshape(-1,9)
        q=np.stack([np.bincount(f.ravel(),np.repeat(a,3),minlength=n)for a in forms.T],1)
        s,t=f.ravel(),np.roll(f,1,axis=1).ravel()
        edges=np.minimum(s,t)*n+np.maximum(s,t)
        unique,count=np.unique(edges,return_counts=True)
        a,b=unique//n,unique%n
        adj=csr_matrix((np.ones(len(s),dtype='i1'),(s,t)),shape=(n,n))
        common=adj.multiply(adj@adj)
        ok=(count==2)&(np.asarray(common[a,b]).ravel()==2)
        a,b=a[ok],b[ok]
        d=v[b]-v[a]
        r=(d[:,:,None]*d[:,None,:]).reshape(-1,9)
        qa=np.sum(r*q[a],1);qb=np.sum(r*q[b],1)
        u=np.clip(qb/np.maximum(qa+qb,1.e-10),.185,.815)
        cost=(qa*u*u+qb*(1-u)**2+.032*np.sum(d*d,1)).round(9)
        rank=np.empty(len(a),int)
        rank[np.argsort(cost,kind='stable')]=np.arange(len(a))
        best=np.full(n,len(a))
        np.minimum.at(best,a,rank);np.minimum.at(best,b,rank)
        mutual=(best[a]==rank)&(best[b]==rank)
        chosen=np.flatnonzero(mutual)
        chosen=chosen[np.argsort(rank[chosen])[:max(1,(len(f)-target)//2)]]
        if not len(chosen):break
        i,j=a[chosen],b[chosen]
        nxt=v.copy();nxt[i]+=u[chosen,None]*d[chosen]
        indices=np.arange(n);indices[j]=i
        proposed=indices[f]
        keep=(proposed!=np.roll(proposed,1,axis=1)).all(1)
        shift=nxt[proposed]
        axis=np.cross(shift[:,1]-shift[:,0],shift[:,2]-shift[:,0])
        bad=keep&((norm*axis).sum(1)<np.maximum(.001,.57*np.linalg.norm(axis,axis=1)))
        if bad.any():
            reject=np.zeros(n,bool);reject[proposed[bad]]=True
            frozen=reject[i]
            indices[j[frozen]]=j[frozen]
            nxt[i[frozen]]=v[i[frozen]]
            proposed=indices[f]
            keep=(proposed!=np.roll(proposed,1,axis=1)).all(1)
        ix,new=np.unique(proposed[keep],return_inverse=True)
        f=new.reshape(-1,3);v=nxt[ix]
    return v,f
