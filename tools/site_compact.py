"""Retire orphan vertex rows only after the last spatial edit of the survey.

Only used in the derived site GLB. Preserve every indexed attribute value, every
triangle and its order, as well as the frozen TD inputs and all instance meshes.
A compact live mask lets the independent audit compare with the original survey.
"""
from collections import Counter
from sitekit import array
import numpy as np
import base64,zlib
def compact(doc,raw):
 # Every edited attribute and its view must be private to its own primitive.
 refs=Counter(i for m in doc['meshes']for p in m['primitives']for i in [p['indices'],*p['attributes'].values()])
 views=Counter(a['bufferView'] for a in doc['accessors'])
 metadata=[];slices={}
 bytes0=len(raw)
 def replace(i,t):
  a=doc['accessors'][i];view=a['bufferView']
  assert views[view]==1 and refs[i]==1 and view not in slices
  t=np.ascontiguousarray(t)
  slices[view]=t.tobytes()
  a['count']=len(t)
  if 'min' in a:a['min']=t.min(0).tolist()
  if 'max' in a:a['max']=t.max(0).tolist()
 for p in doc['meshes'][0]['primitives']:
  idx=p['indices'];f=array(doc,raw,idx)
  pos=p['attributes']['POSITION'];size=doc['accessors'][pos]['count']
  live=np.zeros(size,bool);live[f.ravel()]=True
  # Do not allocate a per-primitive mask unless geometry actually vanished.
  if live.all():continue
  used=int(live.sum());assert 0<used<size
  order=np.cumsum(live,dtype=np.int32)-1
  remap=order[f].astype(f.dtype)
  assert np.array_equal(np.flatnonzero(live)[remap],f)
  replace(idx,remap)
  for i in p['attributes'].values():
   a=array(doc,raw,i)
   assert len(a)==size,('attribute size',p['material'],i)
   replace(i,a[live])
  metadata.append(dict(index=idx,total=size,kept=used,mask=base64.b64encode(zlib.compress(np.packbits(live).tobytes(),6)).decode('ascii')))
 # Repack views in their original order, discarding the zero-filled index gaps.
 dst=bytearray()
 for i,v in enumerate(doc['bufferViews']):
  assert v.get('buffer',0)==0 and not v.get('byteStride')
  start=v.get('byteOffset',0);n=v['byteLength']
  chunk=slices.get(i)
  if chunk is None:chunk=memoryview(raw)[start:start+n]
  dst.extend(b'\0'*(-len(dst)%4));v.update(byteOffset=len(dst),byteLength=len(chunk))
  dst.extend(chunk)
 dst.extend(b'\0'*(-len(dst)%4));doc['buffers'][0]['byteLength']=len(dst)
 saved=bytes0-len(dst);assert saved>=0
 return dst,dict(bytesSaved=saved,pruned=sum(t['total']-t['kept'] for t in metadata),sets=metadata)
