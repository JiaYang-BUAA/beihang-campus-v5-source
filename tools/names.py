"""Generate public wayfinding data from the reviewed V4 footprints."""
from pathlib import Path
from collections import Counter
import json,re,math,hashlib
root=Path(__file__).resolve().parents[1]
def read(name): return json.loads((root/'evidence'/name).read_text(encoding='utf-8-sig'))
def write(path,data,pretty=False):
 (root/path).write_text(json.dumps(data,ensure_ascii=False,indent=2 if pretty else None,separators=None if pretty else (',',':')),encoding='utf-8')
def inside(x,z,p):
 v=False
 for (a,b),(c,d) in zip(p,p[1:]+p[:1]):
  if (b>z)!=(d>z) and x<(c-a)*(z-b)/(d-b)+a:v=not v
 return v
def fits(x,z,b):
 return any(inside(x,z,p['shell']) and not any(inside(x,z,h) for h in p.get('holes',[])) for p in b['foot'])
def assign_blocks(b,anchors):
 # The east side of the north court is one continuous shell in the source.
 # Separate the two wings along the ends of the intervening narrow corridor.
 # These are joint coordinates from the actual outline, not a new survey.
 from shapely.geometry import Polygon,box
 from shapely import union_all
 if b['id']=='NORTH-COMPLEX':
  old=b['foot'][0]
  shell=Polygon(old['shell'],old.get('holes',[]))
  x,z,X,Z=shell.bounds
  cuts=[z,-399.8,-357.5,Z]
  assert all(any(abs(y-v)<1e-4 for _,y in old['shell']) for v in cuts)
  # A cut coincident with the eaves can also yield zero-area boundary lines.
  q=[shell.intersection(box(x-1,a,X+1,c)).buffer(0) for a,c in zip(cuts,cuts[1:])]
  assert all(p.geom_type=='Polygon' and not p.interiors and p.area>1 for p in q)
  assert union_all(q).symmetric_difference(shell).area<1e-6
  b['foot'][:1]=[dict(shell=[list(p) for p in e.exterior.coords[:-1]])for e in q]
 keys=set()
 for part in b['foot']:
  matches=[n['key']for n in anchors if n['key']!=b['id'] and fits(n['at'][0],n['at'][2],{'foot':[part]})]
  if len(matches)==1:
   part['nameKey']=matches[0]
   keys.add(matches[0])
 assert keys=={n['key']for n in anchors if n['key']!=b['id']},(b['id'],keys)

def anchor(b):
 x,y,z=b['target']
 if fits(x,z,b) or b.get('feature') or not b['foot']:return [x,b['top'],z]
 # Avoid placing an irregular building's name over a central courtyard.
 candidates=[]
 for p in b['foot']:
  X,Z=zip(*p['shell']);w,h=max(X)-min(X),max(Z)-min(Z)
  for u,v in [(0.5,0.5),(.25,.5),(.75,.5),(.5,.25),(.5,.75),(.12,.12),(.88,.12),(.12,.88),(.88,.88)]:
   a,c=min(X)+u*w,min(Z)+v*h
   if fits(a,c,b):
    candidates.append((math.hypot(a-x,c-z)+3*math.hypot(u-.5,v-.5)-.09*min(w,h),round(a,2),round(c,2)))
 if candidates:_,x,z=min(candidates)
 return [x,b['top'],z]
data=read('base.json')
data.update(modelVersion='V5',deliveryEdition='三校区楼名导览')
# Add each reviewed corridor exactly once; the base survey remains unchanged.
data.update(modelDate='2026-12-29')
for key in ['xueyuan','shahe']:
 td=read('td-built-'+key+'.json');info=read('td-'+key+'.json')
 assert td['baseline']==data['campuses'][key]['assets']['lite']['sha256']
 area=data['campuses'][key];b=td['record']
 area['assets']['lite']=td['model']
 refs=[dict(title='北航 · 走，一起刷 TD！',url='https://www.thepaper.cn/newsDetail_forward_9650942',date='2020-10-21',observation='对照两校区入口和十关实景，确定器械类型与先后顺序。'),
       dict(title='北航 · 校庆归航日校园打卡路线',url='https://www.thepaper.cn/newsDetail_forward_25041175',date='2023-10',observation='学院路和沙河两处体能锻炼走廊的矮墙、网栏和周边环境。')]
 if key=='shahe':
  refs.extend([dict(title='北航新闻网 · 体能锻炼走廊涂绘活动',url='https://news.buaa.edu.cn/info/1004/29313.htm',date='2015',observation='沙河彩绘矮墙及球场一侧的围网、树篱。'),dict(title='北航后勤 · 沙河校区 TD 线电缆采购公示',url='https://bhhq.buaa.edu.cn/info/1019/2307.htm',date='2023',observation='确认路灯、打卡机及东端电箱。'),dict(title='OpenStreetMap · 体能锻炼走廊',url='https://www.openstreetmap.org/way/446085853',date='2024-04',observation='轮廓参照。© OpenStreetMap contributors / ODbL。')])
 for i,source in enumerate(refs):
  code=b['id']+'.'+str(i+1)
  area['sources'][code]=source;b['sourceIds'].append(code)
 b['sourceIds'].append('XY.M' if key=='xueyuan' else 'SH-26')
 area['items'].append(b)
 area['landmarks'].insert(2,dict(id=b['id'],title='TD 线 · 体能锻炼走廊',target=b['view'][0],eye=b['view'][1]))
for key,c in data['campuses'].items():
 package=read('site-built-'+key+'.json')
 assert package['base']==c['assets']['lite']['sha256'],key
 c['assets']['lite']=package['model']
 c['subgrade']=package['subgrade']
 if (root/'tools/site_catalog.py').exists():
  from site_catalog import extend
  extend(key,c,package)
 # Keep the first link for each URL, then attach the other scenes on that page.
 # Different query strings and fragments still lead to different sources.
 for b in c['items']:
  pages={}; extras={}
  for k in dict.fromkeys(b['sourceIds']):
   url=c['sources'][k]['url']
   primary=pages.setdefault(url,k)
   if primary!=k:extras.setdefault(primary,[]).append(k)
  b['sourceIds']=list(pages.values())
  if extras:b['sourceNotes']=extras
wings=read('v5-main.json')+read('v5-guoshi.json')
h={'AS座':12.7,'E座':45.5,'FS座':11.6,'DS座':11.6,'学术会议中心':15,'训练馆':17.3}
labels={'JK101':'主楼（老主楼）','JK112':'新主楼（新主）','JK201-E':'沙河主楼一期（国实楼）','JK201-W':'沙河主楼二期（国实楼）','JK217':'沙河校区图书馆','PT101':'航空航天博物馆','ST102':'南区食堂（合一楼）','ST103':'南区食堂（学二、教工）','SH-SZ':'神舟雕塑（推定）','XY-BJ2':'北京二号（推定）','SH-DELIVERY-EAST':'快递服务中心（示意）','NORTH-COMPLEX':'学生11公寓与会议中心','PT201':'综合体育馆与训练馆'}
labels.update({'G109':'逸夫科学馆（校史馆）','XY-TD':'TD线','SH-TD':'TD线'})
more={'JK101':['老主楼','历史主楼'],'JK102':['主楼北翼','主楼北座'],'JK103':['主M','主楼中部'],'JK104':['主楼南翼','主楼南座'],'JK112':['新主'],'JK201-W':['国实','国实二期','沙河主楼二期'],'JK201-E':['国实一期','沙河主楼一期'],'C5':['美育中心'],'PT201':['咏曼剧场','文艺馆','大学生活动中心','沙河综合馆','沙河校区大学生活动中心','沙河大学生活动中心'],'JK217':['沙河图书馆'],'SH-SG':['沙河校区南门']}
for n in range(1,6):labels[f'JK{201+n}']='一二三四五'[n-1]+'号教学楼（J'+str(n)+'）'
priority={'xueyuan':['JK112','JK101','JK105','XY-EAST','PT101','PT103','ST102','JK111','PT108','L103','L102','L108','ST101','PT102','KJ102','G109','SS140','JK103','ST103','KJ101','PT104','L106','JK104','JK102'],'shahe':['JK201-E','JK217','JK204','SH-SG','ST202','ST201','PT201','PT202','JK201-W','JK202','JK206','L208','JK203','JK205','JK201','SH-DELIVERY-EAST','NORTH-COMPLEX','SH-AXIS','SH-SZ'],'hangzhou':['C2','C1','HZ-SG','C5','C3','N-CANTEEN','S-CANTEEN','C8','R1','C4','C7','S2','A5','C9','C6','L1','D1','HZ-RIPPLES']}
priority['xueyuan'].insert(3,'XY-TD')
priority['shahe'].insert(3,'SH-TD')
priority['shahe'].extend(['SH-LAKE','SH-STAR','SH-AIR06','SH-AIR07'])
priority['xueyuan'].extend(['XY-GREEN','G103'])
priority['hangzhou'].append('HZ-IMPRESSION')
report={}
quick={}
for key,c in data['campuses'].items():
 items=c['items'];p=priority[key];codes=set();ns=[];skip=[];moved=[];fallback=[]
 rootIds={'JK112','JK201-E','JK201-W','NORTH-COMPLEX','PT201'}
 for b in items:
  bid=b['id']; name=b['name']
  if not b.get('target') or b.get('op')=='并入':
   skip.append([bid,b.get('mergedInto')]);continue
  pos=anchor(b)
  if [pos[0],pos[2]]!=b['target'][::2]:moved.append(bid)
  if not fits(pos[0],pos[2],b):fallback.append(bid)
  title=labels.get(bid,name)
  if key=='hangzhou' and re.fullmatch('[CLR][0-9]+',bid):title=name+'（'+bid+'）'
  if bid=='ROOF':pos=[0,44.6,0]
  if bid in ('JK112','JK201-E','JK201-W'):pos=[b['target'][0],b['top'],b['target'][2]]
  aliases=(b.get('aliases') or [])+more.get(bid,[])
  aliases+=re.findall('（([^）]+)）',title)
  if bid in ('JK201-E','JK201-W'):aliases+=['国实楼','国实','沙河主楼']
  if name.startswith('学生') and '公寓' in name:aliases+=[name.replace('学生',''),name.replace('学生','').replace('公寓','宿舍')]
  if name.startswith('第') and '馆' in name:aliases+=[name.split('（')[0][1:]]
  b['aliases']=list(dict.fromkeys(aliases))
  labelPriority=120-p.index(bid) if bid in p else 70 if bid.isascii() and not b.get('feature') else 48 if '住宅' in name else 35 if b.get('feature') else 25
  if b.get('groundKind')=='gate':labelPriority=82
  if bid=='ROOF':labelPriority=9
  parent=dict(id=bid,key=bid,title=title,at=pos,priority=labelPriority,group=bid in rootIds)
  if bid=='NORTH-COMPLEX':
   courtyard=next(v for v in b['near'] if v[3].get('code')=='sh3northyard')
   x,y,z=courtyard[1]
   parent.update(title='北部下沉庭院',short='北部院落',aliases=['会议庭院','北部院落','唯实下沉庭院','北区下沉庭院'],
                 at=[x,y+.8,z],priority=76)
  if bid!='PT201':ns.append(parent)
  for r in [v for v in wings if v['id']==bid]:
   s=r['label']
   assert fits(r['x'],r['z'],b),r
   main=bid=='JK112';letter=s.endswith('座')
   prefix='新主楼' if main else '国实楼'
   extras=[s]
   if letter:
    short=s.removesuffix('座')
    for a in (['新主楼','新主'] if main else ['国实楼','国实','沙河主楼','主楼']):
     extras.extend([a+s,a+short,a+short+'区'])
    extras.extend([short,short+'区'])
   if main and letter and short in 'ABCDEFG':
    side='北门' if short=='A' else '东门' if short in 'BC' else '平台入口' if short=='D' else '西门'
    extras.extend(p+short+suffix+side for p in ['新主楼','新主']for suffix in ['','座'])
   if s=='综合体育馆':extras+=['咏曼剧场','文艺馆','大学生活动中心','沙河综合馆','沙河校区大学生活动中心','沙河大学生活动中心']
   b['aliases']=list(dict.fromkeys(b['aliases']+extras))
   wing=dict(id=bid,key=bid+'~'+s,title=prefix+s if letter else s,short=s,at=[r['x'],b['top'] if main else h.get(s,b['top']),r['z']],priority=90 if letter else 88,wing=letter,aliases=extras)
   ns.append(wing)
  if bid in rootIds:assign_blocks(b,[n for n in ns if n['id']==bid])
  if '（' in name:b['aliases']=list(dict.fromkeys(b['aliases']+re.split('[、，]',name.split('（',1)[1].split('）')[0])))
 assert len(ns)==len(set(n['key']for n in ns))
 c['names']=ns
 report[key]=dict(index=len(items),anchored=len(items)-len(skip),merged=sum(bool(r[1])for r in skip),unplaced=sum(not bool(r[1])for r in skip),labels=len(ns),wings=sum(1 for n in ns if n.get('wing')),reanchored=len(moved),manualReview=fallback)
 # Small, script-free data subset for the lightweight interactive plan.
 byid={b['id']:b for b in items}
 from entrance_index import attach
 report[key]['withDoorViews']=attach(byid,ns)
 quick[key]=dict(title=c['title'],north=c['north'],names=ns,sportsPlan=c.get('sportsPlan',[]),items=[dict(id=b['id'],name=b['name'],foot=b['foot'],aliases=b.get('aliases',[]),feature=bool(b.get('feature')),position=b['position'],top=b['top'],**({'groundKind':b['groundKind']} if b.get('groundKind') else {}),**({'td':dict(axis=b['td']['axis'],stops=b['td']['stops'])}if b.get('td') else {}))for b in items if b.get('target') and b['op']!='并入'])
for c in data['campuses'].values():c['assets']={'lite':c['assets']['lite']}
write('src/assets/campuses.json',data)
write('qa/names.json',report,True)
write('evidence/plan.json',quick)
print(report)
