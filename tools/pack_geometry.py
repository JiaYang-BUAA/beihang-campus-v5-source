"""Lossless preprocessing for the campus GLBs. Same vertices, materials and ordering."""
from pathlib import Path
import hashlib,struct,gzip,json,zlib,numpy as np,base64
root=Path(__file__).resolve().parents[1]
src=root/'src'
cache=root/'build'/'models'
cache.mkdir(parents=True,exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
def zigzag(arr):
 # First differences are interpreted as fixed-width signed words. Adjacent
 # small positive and negative values then occupy the same low byte lanes.
 a=arr.copy();a[1:]-=arr[:-1]
 v=a[1:]
 a[1:]=(v<<1)^(0-(v>>(8*arr.itemsize-1)))
 return a
def streams(arr,group):
 if group=='index':
  for lag in [6,3,1]:
   a=arr.copy()
   a[lag:]-=arr[:-lag]
   yield lag,1,a.view('u1').T
   yield lag,arr.itemsize,a
 elif group=='vec':
  yield 0,arr.itemsize,arr.T
  yield 0,1,arr.view('u1').T
  a=arr.copy();a[1:]-=arr[:-1]
  yield 1,arr.itemsize,a.T
 # Negative lag is the zigzag form, positive lag the historic unsigned form.
 # The first row of each block is absolute in both cases.
 if group in ('vec','index'):
  folded=zigzag(arr)
  yield -1,1,folded.view('u1').T
 yield 0,0,arr
 if group=='vec' and arr.itemsize==4:
  # Reuse the two existing differences. Half-word lanes separate the
  # high and low halves of VEC components using the same worker buffer.
  yield 0,2,arr.view('u2').T
  yield 1,2,a.view('u2').T
  yield -1,4,folded.T
def decode(b,lag,lane,count,typ,cols):
 x=np.frombuffer(b,dtype='u'+str(lane)).reshape(-1,count).T.copy().view(typ).reshape(count,cols)
 if lag<0:
  v=x[-lag:];x[-lag:]=(v>>1)^(0-(v&1));lag=-lag
 if lag:
  for k in range(lag):np.cumsum(x[k::lag],axis=0,out=x[k::lag],dtype=typ)
 return x.tobytes()
# Bound the single scratch allocation in the browser/worker. Component order
# and integer differences are selected for each *local* part of the array:
# a roof, trees and lettering have quite different repeated float patterns.
PACK_VERSION=5
# Per-campus rows for large accessors, chosen by comparing the Zstandard
# frame plus its range table. Keep the same low-memory browser decoder.
BLOCK_ROWS={'xueyuan':12288,'shahe':12288,'hangzhou':49152}
def windows(arr,rows):
 if arr.nbytes<=920000:
  yield 0,arr,arr[:65000]
  return
 for k in range(0,len(arr),rows):
  part=arr[k:k+rows];L=len(part)
  sample=part if L<13792 else np.vstack([part[j:j+4416] for j in (0,((L//2-2208)//48)*48,L-4416)])
  yield k,part,sample
def repack(blob,rows=49152):
 n=struct.unpack_from('<I',blob,12)[0]
 o=json.loads(blob[20:20+n]);out=bytearray(blob);done=set();table=[]
 for a in o['accessors']:
  idx=a['bufferView'];v=o['bufferViews'][idx]
  assert 'byteStride' not in v and not a.get('byteOffset') and idx not in done
  done.add(idx)
  width={5126:4,5123:2,5125:4,5121:1}[a['componentType']]
  cols={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
  if width==1 or v['byteLength']<2048:continue
  start=28+n+v.get('byteOffset',0);end=start+v['byteLength']
  assert start%width==0 and end-start==width*cols*a['count']
  arr=np.frombuffer(blob,dtype='u'+str(width),offset=start,count=a['count']*cols).reshape(-1,cols)
  group='index' if cols==1 else 'vec'
  level=2 if arr.nbytes>920000 else 4
  for offset,part,sample in windows(arr,rows):
   results=[]
   for i,(l,unit,q) in enumerate(streams(sample,group)):
    score=len(zlib.compress(q.tobytes(),level))
    results.append((score,i,l,unit))
    # Keep blocks which were best as raw bytes out of the range table.
    if not unit and not min(results)[3]:break
   _,i,lag,lane=min(results)
   if not lane:continue
   p=start+offset*width*cols;q=p+part.nbytes
   assert q<=end and part.nbytes<=920000
   selected=next(e for k,e in enumerate(streams(part,group)) if k==i)
   transformed=selected[2].tobytes()
   assert decode(transformed,lag,lane,len(part),arr.dtype,cols)==blob[p:q]
   out[p:q]=transformed
   table.append([p,len(part),width,cols,lag,lane])
 return gzip.compress(out,compresslevel=9,mtime=0),table
def main():
 import sys
 data=json.loads((src/'assets/campuses.json').read_text('utf8'))
 report={};meta={}
 if '--changed' in sys.argv and (root/'qa/pack.json').is_file():
  report=json.loads((root/'qa/pack.json').read_text('utf8'));meta=json.loads((root/'build/geometry.json').read_text('utf8'))
 for key,c in data['campuses'].items():
  a=c['assets']['lite']
  if key in meta and 'gzipSha256' in meta[key]:
   meta[key]['packedSha256']=meta[key].pop('gzipSha256')
   meta[key]['codec']='gzip'
  if key in meta and meta[key]['sha256']==a['sha256'] and report.get(key,{}).get('packVersion')==PACK_VERSION:
   old=cache/Path(meta[key]['path']).name
   if old.is_file() and sha(old.read_bytes())==meta[key]['packedSha256']:continue
  before=(src/a['parts'][0]).read_bytes();blob=gzip.decompress(before);assert sha(blob)==a['sha256']
  compressed,ranges=repack(blob,BLOCK_ROWS[key])
  digest=sha(compressed);path=key+'.'+digest[:14]+'.bin';(cache/path).write_bytes(compressed)
  meta[key]=dict(path='./assets/models/'+path,ranges=ranges,sha256=a['sha256'],packedSha256=digest,codec='gzip',bytes=len(compressed),rawBytes=len(blob),triangles=a['triangles'])
  report[key]=dict(packVersion=PACK_VERSION,blockRows=BLOCK_ROWS[key],maxScratchBytes=max(r[1]*r[2]*r[3] for r in ranges),before=len(before),after=len(compressed),raw=len(blob),sha256=a['sha256'],ranges=len(ranges))
  print(key,report[key],flush=True)
 (root/'qa/pack.json').write_text(json.dumps(report,indent=2),'utf8')
 (root/'build/geometry.json').write_text(json.dumps(meta,separators=(',',':')),'utf8')
if __name__=='__main__':main()
