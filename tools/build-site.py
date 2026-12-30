"""Build the public site or the local two-file bundle, from the same latest GLBs."""
from pathlib import Path
import json, re, subprocess, shutil, hashlib, gzip, base64, os, sys, html, time
root=Path(__file__).resolve().parents[1]
os.chdir(root)
src=root/'src';build=root/'build'
out=Path(sys.argv[1]).resolve()
if out.parent!=root or out.name not in ('site-next','dist','site-rebuild','offline-next'):raise ValueError(out)
offline=out.name=='offline-next'
out.mkdir(exist_ok=True)
assetdir=out/'assets'
def get(p):return p.read_text('utf8')
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if isinstance(b,str):b=b.encode('utf8')
 p.write_bytes(b)
def fmt(v):return json.dumps(v,separators=(',',':'),ensure_ascii=False)
def inline(b):return base64.b64encode(b).decode()
def esc(s):return s.replace('</script>',r'<\/script>')
def asset(tag,name,raw):
 key='assets/'+tag+'/'+name+'.'+sha(raw)[:14]+'.bin'
 write(out/key,raw)
 return './'+key
def clean(t):
 for a,b in [('调整六层屋面的收分及下方檐口。',''),('校名红字及门廊金字保留自 V4。','屋顶有校名红字，门廊上方有金色题字。'),('V4约30×64的纵向塔体把部分低裙房并成高楼，并压缩了应有的东西宽度。',''),('原 V4 的驳岸较简化。',''),('保留原 V4 主体平面。',''),('原 V4 车行道','模型中的车行道'),('沿用本栋V4约32米','估计约为32米'),('沿用 V4 老主楼轴线','按老主楼轴线推定'),('沿用 V4。','依据校图估算。'),('，原 V4 立柱位置',''),('V4 道路','校园道路'),('V4 折壳','折壳屋面')]:
  t=t.replace(a,b)
 return t
web='--web' in sys.argv[2:]
if web and offline:raise ValueError('Offline packaging needs the complete build')
data=root/'snapshot' if web else build
camp=json.loads(get(data/'campuses.json' if web else src/'assets/campuses.json'))
if web:
 # Include only the compiled preview data in this mode. Keep a single copy of the two study GLBs.
 artdata={a['id']:a['glb'] for a in json.loads(get(root/'evidence/base.json'))['artwork']}
 for row in camp['artwork']:row['glb']=artdata[row['id']]
info=json.loads(get(data/'geometry.json'))
embedded=[]
licenses='\n\n'.join(t.read_text('utf-8-sig') for t in sorted((src/'assets/vendor').glob('*.txt')))
for c,d in camp['campuses'].items():
 old=d.pop('assets')['lite'];model=info[c];d['model']=model
 assert old['sha256']==model['sha256']
 raw=(data/'models'/Path(model['path']).name).read_bytes()
 assert sha(raw)==model['packedSha256']
 if offline:embedded.append('<script type="application/octet-stream" id="'+model['path']+'">'+inline(raw)+'</script>')
 else:
  target=(out/model['path']).resolve()
  if target.parent!=(assetdir/'models').resolve():raise ValueError('Invalid model path')
  write(target,raw)
 for b in d['items']:
  for k in ('work','review','placement','stage','op','latestChange','geometryUpdated'):b.pop(k,None)
  for k in ('position','facade','roof','limits','dimensions'):
   if b.get(k):b[k]=clean(b[k])
study=json.loads(get(data/'study-models.json')) if all(m.get('codec')=='zstd' for m in info.values()) else {}
for art in camp['artwork']:
 raw=base64.b64decode(art['glb']);assert sha(raw)==art['sha256']
 if not offline:
  art.pop('glb')
  if study:
   cfg=study[art['id']].copy()
   payload=(data/'models'/cfg.pop('file')).read_bytes()
   assert sha(payload)==cfg['packedSha256'] and sha(raw)==cfg['sha256']
   art['package']=cfg
  else:payload=gzip.compress(raw,compresslevel=6,mtime=0)
  art['file']=asset('art',art['id'].lower(),payload)
write(build/'campuses.json',fmt(camp))
exe=os.environ.get('ESBUILD_BINARY_PATH') or shutil.which('esbuild')
if not exe:raise RuntimeError('Set ESBUILD_BINARY_PATH to esbuild 0.28.2')
os.environ['GOMAXPROCS']='1'
def compile_file(filename,output,args):
 # On Windows the next launch of the same binary can briefly fail with
 # error 5. Retry only creation of this process, never a build failure.
 for attempt in range(4):
  try:
   subprocess.run([str(exe),filename,'--minify','--charset=utf8','--legal-comments=inline','--target=es2020','--log-level=warning','--outfile=build/'+output,*args],check=True)
   break
  except PermissionError as exc:
   if getattr(exc,'winerror',None)!=5 or attempt==3:raise
   time.sleep(.18*(2**attempt))
 return get(build/output)
js=compile_file('src/app.js','viewer.min.js',['--bundle','--format=iife','--alias:three=./src/assets/vendor/three.module.js'])
css=compile_file('src/style.css','style.min.css',[])
manifest={k:{i:v[i] for i in ['path','bytes','packedSha256']}for k,v in info.items()}
write(build/'transport.js',get(src/'transport.js').replace('__MODEL_FILES__',fmt(manifest)))
early=compile_file('build/transport.js','early.min.js',['--format=iife'])
text=get(src/'index.html')
total=sum(len(d['names']) for d in camp['campuses'].values())
text,n=re.subn(r'<span id="guide-label-total">\d+</span>',f'<span id="guide-label-total">{total}</span>',text)
assert n==1
plan=clean(get(build/'map.html'))
def inline_html(text):
 text=text.replace('./assets/favicon.svg','data:image/svg+xml;base64,'+inline((src/'assets/favicon.svg').read_bytes()))
 text=text.replace('<link rel="stylesheet" href="./style.css">','<style>'+css+'</style>')
 return text
text=inline_html(text);plan=inline_html(plan)
script='<script>'+esc(early)+'</script>'
if offline:
 title='北航三校区导览-V5楼名导航版.html'
 plan=plan.replace('href="./"','href="'+title+'"').replace("href='./?names='","href='"+title+"?names='")
 mod='\n'.join(embedded)+'\n<template id="libraries"><pre>'+html.escape(licenses)+'</pre></template>\n<script>'+esc(js)+'</script>'
else:
 title='index.html'
 key='assets/viewer.'+sha(js.encode())[:14]+'.js'
 write(out/key,js)
 write(assetdir/'licenses.txt',licenses)
 script='<link rel="preload" as="script" href="./'+key+'">'+script
 mod='<script src="./'+key+'" defer fetchpriority="high" onerror="document.getElementById(\'loading-detail\').textContent=\'载入失败，可刷新或先用平面图\';document.getElementById(\'retry\').hidden=false;document.getElementById(\'retry\').onclick=()=>location.reload()"></script>'
text=re.sub(r'<script type="importmap">.*?</script>',lambda m:script,text)
text=text.replace('<script type="module" src="./app.js"></script>',mod)
for page in [text,plan]:
 for word in ['原 V4','本次精校','上次精校','quality-group','data-mode=','assets/original/','assets/previous/','切换版本']:assert word not in page,word
write(out/title,text)
write(out/'map.html',plan)
if not offline:write(out/'.nojekyll','\n')
print(out.name,'html',len(text.encode()),'js',len(js.encode()),'plan',len(plan.encode()),'total',sum(p.stat().st_size for p in out.rglob('*') if p.is_file()))
