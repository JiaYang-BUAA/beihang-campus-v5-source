"""Correct road paint left above the V5 road elevations.

These are visual road surfaces. The code makes no claims about priority
or safe crossings. See evidence/court-markings.json. Coordinates are tied
to the retained road mesh. Preserve all unaffected pieces verbatim.
"""
import numpy as np
from shapely.geometry import box
from shapely import union_all, intersects_xy
from sitekit import array
from observed_crossings import _original_colour

WHITE='#dbdbd2'
# Centre, dimensions of one stripe, x/z pitch, road level and stripe count.
def bands(key):
    if key=='xueyuan':
        for z,x,n,level in [(-361.2,74.16,7,.104),(-195.6,-240.6,4,.104),
                              (-195.6,74.16,7,.104),(-195.6,208.56,7,.104),
                              (22.8,-243.84,7,.104),(22.8,74.16,7,.104),
                              (22.8,258.96,7,.104)]:
            yield x,z,.96,7.2,2.16,0,level,n
    elif key=='hangzhou':
        # The dining-hall pass already reset the six north-east stripes.
        for x,z,y in [(-98.6,-229.,.103),(-98.6,252.,.103),(96.,252.,.102)]:
            yield x,z,8.,.65,0,1.2,y,6
    else:
        # The longitudinal streets have different widths. The narrower
        # one is 6.8 m wide at the old 10.3 m stripes.
        for x,z,w,y in [
            (154.86,-115.,6.47,.1109),(154.89,-95.,6.47,.1109),
            (155.1,32.,6.47,.1109),(155.14,53.,6.47,.1109),
            (207.59,-115.,10.3,.1013),(207.55,-95.,10.3,.1013),
            (207.34,20.57,10.3,.1013),(207.29,51.,10.3,.1013),
            (207.13,121.,10.3,.1013),(207.10,141.,10.3,.1013),
            (206.76,306.,10.3,.1013),(206.72,326.,10.3,.1013)]:
            yield x,z,w,.43,0,.85,y,7
        # Only the branches actually present in the model. On the east
        # street the opposing branches are offset in z by roughly 12 m.
        for x,z,w,y in [(145.,-105.4,7.19,.1106),(145.,42.93,8.4,.1083),
                        (165.,42.19,8.4,.1083),(197.,41.1,8.4,.1083),
                        (218.31,28.96,7.85,.1058)]:
            yield x,z,.43,w,.85,0,y,7


def _old_paint(s):
    # Each row is (material, height of centre, half thickness, expected
    # triangles). The position test on Shahe also excludes a different
    # white finish below the central axis.
    targets={'xueyuan':[(15,.18,.0075,552)],'shahe':[(28,.15,.0175,2016)],
             'hangzhou':[(20,.27,.0175,216),(19,.24,.0175,1272),
                         (19,.18,.014,96),(20,.18,.014,8064)]}
    g=s.static
    for m,y,r,n in targets[s.key]:
        chunks=[]
        def match(mat,t,l,h,c):
            ok=(abs(abs(t[:,:,1]-y)-r)<.0002).all(1)
            if s.key=='shahe':ok&=l[:,0]>140
            if ok.any():chunks.append(t[ok])
            return ok
        s.edit({m},match,'courts | reset original road paint to the carriageway')
        found=sum(map(len,chunks))
        if found!=n:raise ValueError(('road marking selection',s.key,m,y,found))
        if s.key=='hangzhou' and (m==19 or y==.18):
            # Preserve the long outer boundary lines and the number, exact
            # placement and finish of the interior yellow dashes.
            t=np.concatenate(chunks)
            ground=.155 if y==.18 else .102
            t[:,:,1]=np.where(t[:,:,1]>y,ground+.014,ground-.003)
            g.raw(t.reshape(-1,3),np.arange(t.size//3).reshape(-1,3),_original_colour(s,m))


def _dashes(s,polygons):
    # Retire full three-metre dash solids at the mouths. Membership is
    # locked to their four plan corners so an oblique dash is never cut
    # in half. Keep far-away street paint and stop bars unchanged.
    footprint=union_all(polygons).buffer(1.521)
    materials={'xueyuan':[15],'shahe':[3,4],'hangzhou':[11]}[s.key]
    count=0
    for mid in materials:
        for i,p in enumerate(s.d['meshes'][0]['primitives']):
            if p['material']!=mid:continue
            if i in s.cache:
                v,f,keep=s.cache[i]
                f=f[keep]
            else:
                v=array(s.d,s.b,p['attributes']['POSITION'])
                f=array(s.d,s.b,p['indices']).reshape(-1,3)
            t=v[f]
            mask=((abs(abs(t[:,:,1]-.112)-.008)<.00009).all(1))
            t=t[mask]
            top=t[(np.abs(t[:,:,1]-.12)<.00009).all(1)]
            # On a rectangular dash the long diagonal uniquely determines
            # its centre. Both top triangles identify the same midpoint.
            lengths=np.linalg.norm(top-np.roll(top,-1,axis=1),axis=2)
            use=abs(lengths.max(1)-3.00326)<.004
            top=top[use]
            ii=lengths[use].argmax(1)
            jj=np.arange(len(top))
            ctr=(top[jj,ii]+top[jj,(ii+1)%3])*.5
            within=intersects_xy(footprint,ctr[:,0],ctr[:,2])
            if not within.any():continue
            wanted=np.ascontiguousarray(top[within][:,:,[0,2]]).view('V8').ravel()
            def match(mat,faces,l,h,c):
                yy=(abs(abs(faces[:,:,1]-.112)-.008)<.00009).all(1)
                subset=faces[yy]
                keys=np.ascontiguousarray(subset[:,:,[0,2]]).view('V8').reshape(-1,3)
                yy[yy]=np.isin(keys,wanted).all(1)
                return yy
            start=len(s.strip)
            s.edit({mid},match,'courts | keep crossing paint separate from centreline dashes')
            n=sum(q['removed'] for q in s.strip[start:])
            # The inherited south dash is already missing one end cap.
            # Check it by the centre of both surviving top triangles.
            lost=0
            if s.key=='shahe' and mid==3:
                selected=ctr[within][:,[0,2]]
                at=np.linalg.norm(selected-[206.721,323.148],axis=1)<.004
                assert int(at.sum())==2
                lost=2
            if n+lost!=6*int(within.sum()):raise ValueError((s.key,mid,'partial dash',n,int(within.sum())))
            count+=(n+lost)//12
    return count


def _shahe(s,polygons):
    g=s.static
    name=s.d['nodes'][5]['name']
    assert 'Site crosswalk'in name
    old=s.inst[5]
    assert old.shape==(4,3) and np.allclose(old[:,1],.16,atol=.001)
    # A former corner group was left in a garden. A second strip was
    # centred partly on a sidewalk. Retain the old shared mesh and scale.
    for i,(x,z,level) in enumerate([(-69.7,50.15,.1083),(184.45,41.49,.1083),
                                 (191.623,317.007,.1137),(-331.5,59.5,.1063)]):
        old[i]=x,level-.002,z
        polygons.append(box(x-4.275,z-2.,x+4.275,z+2.))
    # Close the two narrow pavement/grass interruptions within existing
    # branch mouths. Align to the sloping ends, without widening the roads.
    for a,b,z0,z1,lo,hi in ((196.291,200.861,312.054,322.037,.116,.1036),
                           (213.166,215.132,24.76,33.122,.1038,.1081)):
        g.quad((a,lo,z0),(a,lo,z1),(b,hi,z1),(b,hi,z0),'road:#73777d')


def build(s):
    g=s.static
    g.begin('Court streets | paint on the existing road surface')
    _old_paint(s)
    spans=[]
    groups=[]
    for x,z,w,h,dx,dz,level,n in bands(s.key):
        for k in range(n):
            step=k-(n-1)*.5
            xx,zz=x+dx*step,z+dz*step
            g.box(xx,level+.005,zz,w,.017,h,WHITE)
        spans.append(box(x-(w+dx*(n-1))*.5,z-(h+dz*(n-1))*.5,
                         x+(w+dx*(n-1))*.5,z+(h+dz*(n-1))*.5))
        groups.append(dict(x=x,z=z,count=n))
    if s.key=='shahe':_shahe(s,spans)
    count=_dashes(s,spans)
    s.notes.append(dict(section='Court streets | attached road paint',
                  evidence='evidence/court-markings.json',crossingRows=groups,
                  interruptedDashes=count,retainedInstances=4 if s.key=='shahe'else 0))
