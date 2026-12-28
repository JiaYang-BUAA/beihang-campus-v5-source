"""Arrange private vertex buffers by first draw, without changing any triangle.

The old-to-new association is kept only for independent local verification.
It is not needed to download, decode, draw or pick the model.
"""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import numpy as np
import zlib
from sitekit import array,ROOT

def sha(buf):
    return sha256(buf).hexdigest()

def entries(doc):
    return [p for m in doc['meshes']for p in m['primitives']]

def optimize(doc,data,key):
    refs=Counter(i for p in entries(doc) for i in (p['indices'],*p['attributes'].values()))
    views=Counter(v['bufferView']for v in doc['accessors'])
    reserved={j for n in doc['nodes']for j in n.get('extensions',{}).get('EXT_mesh_gpu_instancing',{}).get('attributes',{}).values()}
    assert not doc.get('animations')and not doc.get('skins')
    baseline=sha(data)
    records=[];file=bytearray()
    for p in entries(doc):
        attrs=p['attributes'];idx=p['indices']
        size=doc['accessors'][attrs['POSITION']]['count']
        use=(idx,*attrs.values())
        if (size<1024 or p.get('targets') or p.get('extensions') or
            any(i in reserved or refs[i]!=1 or views[doc['accessors'][i]['bufferView']]!=1 for i in use)):
            continue
        faces=array(doc,data,idx).reshape(-1)
        # argsort of the first position of each vertex produces one stable,
        # complete permutation. A sparse legacy buffer is left untouched.
        unique,first=np.unique(faces,return_index=True)
        if len(unique)!=size:continue
        assert unique[0]==0 and unique[-1]==size-1
        order=np.argsort(first).astype(faces.dtype)
        if np.array_equal(unique,order):continue
        inverse=np.empty_like(order)
        inverse[order]=unique
        recoded=inverse[faces]
        assert np.array_equal(order[recoded],faces)
        for a in attrs.values():
            rows=array(doc,data,a)
            assert len(rows)==size
            changed=rows[order]
            assert np.array_equal(changed[inverse].view('u1'),rows.view('u1'))
            rows[:]=changed
        faces[:]=recoded
        file.extend(order.tobytes())
        records.append(dict(indices=idx,vertices=int(size),triangles=int(len(faces)//3)))
    path=ROOT/'qa/vertex-order'/(key+'.zlib')
    path.parent.mkdir(exist_ok=True,parents=True)
    packet=zlib.compress(file,1)
    tmp=path.with_suffix('.tmp')
    tmp.write_bytes(packet);tmp.replace(path)
    return dict(before=baseline,after=sha(data),mapSha256=sha(packet),sets=records,
                vertices=sum(r['vertices']for r in records),triangles=sum(r['triangles']for r in records))

def verified_original(doc,blob,key,proof):
    """Invert the stored permutations, then verify the entire pre-order binary.
    Compare all corners byte for byte, including originally signed zeroes.
    """
    data=bytearray(blob)
    assert sha(data)==proof['after']
    packet=(ROOT/'qa/vertex-order'/(key+'.zlib')).read_bytes()
    assert sha(packet)==proof['mapSha256']
    saved=zlib.decompress(packet)
    index={p['indices']:p for p in entries(doc)}
    offset=total=0;seen=set()
    for r in proof['sets']:
        i=r['indices'];p=index[i];n=r['vertices']
        assert i not in seen
        seen.add(i)
        ids=array(doc,data,i).reshape(-1)
        order=np.frombuffer(saved,dtype=ids.dtype,count=n,offset=offset)
        offset+=order.nbytes
        assert len(ids)==3*r['triangles'] and ids.max()<n
        assert int(order.max())<n and np.bincount(order,minlength=n).min()==1
        # Consecutive first-use indices must be in ascending order.
        first=np.full(n,len(ids),dtype=np.int32)
        np.minimum.at(first,ids,np.arange(len(ids),dtype=np.int32))
        assert first[-1]<len(ids) and np.all(first[1:]>first[:-1])
        original=order[ids]
        for a in p['attributes'].values():
            current=array(doc,data,a)
            assert len(current)==n
            prior=np.empty_like(current);prior[order]=current
            for start in range(0,len(ids),131072):
                s=slice(start,start+131072)
                assert np.array_equal(prior[original[s]].view('u1'),current[ids[s]].view('u1')),(key,i,a,start)
            current[:]=prior
        ids[:]=original
        total+=n
    assert total==proof['vertices'] and offset==len(saved) and sha(data)==proof['before']
    return memoryview(data)
