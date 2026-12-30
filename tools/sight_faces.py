"""Resolve exactly coincident outdoor faces at the final export boundary.

Keep a single face only when all three positions are equal in binary32.
No proximity test, decimation, material override or global depth offset.
"""
import numpy as np

def keys(t):
    a=np.array(t,dtype='<f4',order='C',copy=True)
    a[a==0]=0
    k=np.sort(a.view('V12').reshape(-1,3),axis=1)
    return np.ascontiguousarray(k).view('V36').ravel()

def opposite_caps(v,f,n,c):
    # A strip end and the next strip's start can store the same cap with
    # opposite normals and different vertex IDs. These paint layers are
    # opaque and double sided. Keep the first occurrence in emission order.
    ids=keys(v[f])
    _,first,inv,count=np.unique(ids,return_index=True,return_inverse=True,return_counts=True)
    if len(first)==len(f):return v,f,n,c
    keep=np.zeros(len(f),bool)
    keep[first]=True
    indices=np.flatnonzero(~keep)
    pairs=first[inv.ravel()[indices]]
    def normal(rows):
        a,b,d=np.asarray(v[f[rows]],float).transpose(1,0,2)
        return np.cross(b-a,d-a)
    # Never merge two same-facing painted surfaces or intersecting seams.
    dot=np.sum(normal(pairs)*normal(indices),axis=1)
    keep[indices[(dot>=0)|(count[inv.ravel()[indices]]!=2)]]=True
    f=f[keep]
    used=np.zeros(len(v),bool);used[f.ravel()]=True
    slots=np.cumsum(used,dtype=np.int32)-1
    return v[used],slots[f],n[used],c[used]

def retire(site):
    if site.key not in ('shahe','hangzhou'):return
    removed=[];retained=[]
    if site.key=='shahe':
        # Three top plates, each exactly duplicated by the wall box below.
        assert site.d['materials'][13]['name'].endswith('residence ivory cladding')
        assert site.d['materials'][36]['name'].endswith('light grey roof membrane')
        def select(m,t,a,b,mid):
            take=((a[:,0]>-455.61)&(b[:,0]<-356.09)&(a[:,2]>-155.91)&(b[:,2]<-105.485)
                  &(a[:,1]>31.393)&(b[:,1]<31.507)&(b[:,0]-a[:,0]>13.))
            if m==36:
                retained.extend(t[take])
                return None
            removed.extend(t[take])
            return take
        site.edit({36,13},select,'SS210 | keep the roof membrane where wall and roof coincide')
        count=6
    else:
        # Internal horizontal joint under the west stand. Keep the upper face.
        assert site.d['materials'][70].get('doubleSided')
        def select(m,t,a,b,mid):
            take=((a[:,0]>-307.978)&(b[:,0]<-303.703)&(a[:,2]>349.942)&(b[:,2]<364.062)
                  &(a[:,1]>5.064)&(b[:,1]<5.076))
            v=t[take]
            down=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])[:,1]<0
            retained.extend(v[~down]);removed.extend(v[down])
            take[take]=down
            return take
        site.edit({70},select,'HZ-STAND | repeated soffit under the stand')
        count=2
    assert len(retained)==len(removed)==count
    assert np.array_equal(np.sort(keys(retained)),np.sort(keys(removed)))
