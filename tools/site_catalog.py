"""Derive the outdoor search records and close views from the model survey."""
from pathlib import Path
import json,math,re
ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads((ROOT/path).read_text('utf-8-sig'))
def rectangle(bounds):
 x,z,X,Z=bounds;return [[x,z],[X,z],[X,Z],[x,Z]]
def pose(title,t,e,fov=49,lens=1.1,code='site'):
 return [title,t,e,dict(fov=fov,aspect=lens,code=code)]
def extend(key,area,pack):
 short={'xueyuan':'xy','shahe':'sh','hangzhou':'hz'}[key]
 src=read('evidence/site-'+short+'.json')
 items=area['items'];refs=area['sources'];byid={b['id']:b for b in items}
 def ref(code,title,url,note,date='公开资料'):
  refs[code]=dict(title=title,url=url,observation=note,date=date)
 def add(id,title,bounds,t,e,fov,loc,info,sources,aliases=(),views=(),kind='garden',landmark='',limits='',level='aerial',areas=None,top=1.1):
  x,z,X,Z=bounds;corners=areas or [rectangle(bounds)]
  extra=limits or '按校图、航拍和实景对照建模。边线和设施位置为示意，出入以现场为准。'
  b=dict(id=id,name=title,aliases=list(aliases),level=level,feature=True,op='新增',stage='场地',old='',status='位置近似',bounds=bounds,
      top=top,foot=[dict(shell=loop) for loop in corners],height=None,floors=None,area=round((X-x)*(Z-z),2),near=list(views),
      target=t,distance=round(math.dist(t,e),2),view=[t,e],siteLens=dict(fov=fov,aspect=1.16),groundKind=kind,
      position=loc,facade=info,roof='',limits=extra,dimensions='',sourceIds=sources)
  assert all(s in refs for s in sources),(key,id,sources)
  assert id not in byid
  items.append(b);byid[id]=b
  if landmark:area['landmarks'].insert({'xueyuan':3,'shahe':3,'hangzhou':3}[key],dict(id=id,title=landmark,target=t,eye=e))
  return b
 # One campus panorama or photo essay often includes unrelated buildings.
 # Reuse a description only when this building already cites that source.
 def own_source(b,url):
  return next((k for k in b['sourceIds'] if refs[k]['url']==url),None)
 # Only register new places when their geometry is in this build.
 def observed(prefix):
  return any(p.get('code','').startswith('refine-obs-'+prefix) for p in pack['entries'])
 if key=='xueyuan' and observed('courtacademic-'):
  import court_academic
  court_academic.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('courtlink-'):
  import court_link
  court_link.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('fieldaxis-'):
  import field_axis
  field_axis.catalog(byid,add,ref,pose)
  k=1+next(i for i,o in enumerate(area['landmarks'])if o.get('id')=='XY-PLANE')
  b=byid['XY-BJ2']
  area['landmarks'].insert(k,dict(id=b['id'],title='北京二号（推定）',target=b['target'],eye=b['view'][1]))
 if key=='shahe' and observed('sh-'):
  import observed_sh
  observed_sh.catalog(add,ref,pose)
  byid['SH-TREE']['aliases']=[n for n in byid['SH-TREE'].get('aliases',[]) if n!='南湖']
 if key=='xueyuan' and observed('middle-'):
  import observed_middle
  observed_middle.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('north-'):
  import observed_north
  observed_north.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('garden-'):
  import observed_gardens
  observed_gardens.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('school-'):
  import observed_school
  observed_school.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('court-'):
  import observed_court
  observed_court.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('park-'):
  import observed_park
  observed_park.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('groundvolley-'):
  import ground_volley
  ground_volley.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('groundcourtart-'):
  import ground_court_art
  ground_court_art.catalog(byid,add,ref,pose)
 def add_refinement(b,row):
  code=row['code'];name=row['title']
  assert re.fullmatch(r'[a-z0-9-]+',code)
  assert not any((q[3] or {}).get('code')==code for q in (b.get('near') or []) if len(q)>3),(b['id'],code)
  v=pose(name,row['target'],row['eye'],row['fov'],row.get('aspect',1.24),code)
  b['near']=[*(b.get('near') or []),v]
  b['aliases']=list(dict.fromkeys([*(b.get('aliases') or []),name]))
  b.setdefault('fieldNotes',[]).append([name,row['description']])
  source=own_source(b,row['url'])
  if not source:
   source='SITE.'+short.upper()+'.'+code.removeprefix('refine-').upper()
   assert source not in refs
   ref(source,row.get('sourceTitle',name+' · 图像资料'),row['url'],row['description'])
  if source not in b['sourceIds']:b['sourceIds'].insert(0,source)
 late_views=[]
 for row in pack['entries']:
  id=row['id'];name=row['title']
  code=row.get('code','')
  # These three entries attach their own cameras to the finished records.
  if key=='xueyuan' and id in ('XY-BASKET','XY-SPORT','XY-DY-GARDEN') and code.startswith('refine-obs-groundlife'):
   continue
  # The later gates and sports areas have no record at this point.
  if id not in byid and code.startswith(('refine-obs-ground','refine-obs-sight')):
   late_views.append(row)
   continue
  b=byid[id]
  if code.startswith('refine-'):
   add_refinement(b,row)
   continue
  lab=id in ('JK214','JK215','JK216')
  code='wings' if lab else 'entrance'
  if not b.get('near'):b['near']=[]
  b['near'].insert(0,pose(name,row['target'],row['eye'],row['fov'],1.21 if not lab else 1.39,code))
  b['aliases']=list(dict.fromkeys([*(b.get('aliases') or []),name,b['name']+'入口']))
  if not lab:b['entryInfo']=row['description']
  if re.fullmatch('L10[1-4]',id):
   n=int(id[-1]);zh='一二三四'[n-1]
   b['aliases'] += [zh+'教',zh+'教入口',zh+'教门厅',zh+'号教学楼','第'+zh+'教学楼']
  if id in ('JK202','JK203'):
   for k in ['facade','limits','roof']:
    b[k]=re.sub('六扇(玻璃)?门','四扇玻璃门和两侧固定玻璃',b.get(k,''))
  if re.fullmatch('JK20[2-6]',id):
   n=int(id[-1])-1;b['aliases']+=['一二三四五'[n-1]+'教','一二三四五'[n-1]+'教入口','J'+str(n)+'入口']
  source=own_source(b,row['url'])
  if not source:
   source='VIEW.'+id
   assert source not in refs
   ref(source,('北航总务部 · 实验楼斜俯影像'if lab else name+' · 实景参考'),row['url'],row['description'])
  if source not in b['sourceIds']:b['sourceIds'].insert(0,source)
  if lab:
   b['facade']=row['description'];b['status']='翼部高度为估计'
   b['view']=[row['target'],row['eye']];b['siteLens']=dict(fov=row['fov'],aspect=1.28)
   b['aliases']+=['实验楼'+str(int(id[-2:])-6),'沙河西南角','南区实验楼']
 mapref={'xueyuan':'XY.M','shahe':'SH-26','hangzhou':'HZ.M'}[key]
 import site_gates
 site_gates.catalog(key,byid,add,ref,pose,mapref)
 import site_mobility
 site_mobility.catalog(key,add,ref,pose,mapref)
 import site_north_lane
 site_north_lane.catalog(key,add,ref,pose,mapref)
 area['sportsPlan']=pack['fields']
 if short in ('xy','sh'):ref('GROUNDS','北航后勤 · 两校区体育场馆','https://bhhq.buaa.edu.cn/info/1019/2778.htm','学院路露天球场的类别和数量，以及沙河东西操场的设施分区。','2024')
 else:ref('GROUNDS','北航杭州国际校园 · 体育设施','https://h3i.buaa.edu.cn/info/1253/1509.htm','体育场和南北运动区，场地的几何位置按校园图与实景对照。')
 def court(id,base,title,box,desc,loc,t,e,v,aliases,mark='',extra=()):
  add(id,title,box,t,e,53,loc,desc,['GROUNDS',mapref],aliases,[v,*extra],'sport',mark,top=3.58)
 if key=='xueyuan':
  ref('NORTH.G','北航总务部 · 北区建设图集','https://zwb.buaa.edu.cn/info/1308/3500.htm','对照13、15公寓、开敞庭院、上层平台、柱廊、草坡汀步和楼梯。','2019')
  ref('NORTH.V','北航校园全景 · 北区公寓','https://www.720yun.com/vr/b9ejzgwnvv6?s=15110279','核对走廊与内庭、灯具和上层的栏杆。')
  ref('READ.G','北航总务部 · 晨读园绿化改造','https://zwb.buaa.edu.cn/info/1309/3502.htm','校方位置图和竣工照显示主楼与图书馆之间的休憩空间。','2020')
  ref('STARS.G','北航总务部 · 星空之路','https://zwb.buaa.edu.cn/info/1368/3986.htm','主楼教学区中轴、照明与室外铺装。','2022')
  court('XY-SPORT','pitch','田径场与足球场',[-158.4,41.4,-64.8,225], '蓝色分道围绕足球场，西侧是体育场看台。两端设有球门，弯道内侧可见田赛区域。','学院路校区中部，体育场看台以东，TD 线以西。',[-111,3,133],[-33,122,255],pose('跑道与球门',[-112,2.8,167],[-151.2,3.4,185],49,1.19,'track'),['田径场','操场','大操场','蓝色跑道','体育场','足球场'],'体育场 · 蓝色跑道')
  court('XY-BASKET','basket','篮球场',[9,57,57,217],'十五片篮球场分成三列。浅绿场地、红褐色罚球区和缓冲区，场边有围网和投光灯。','体育场东侧，排球场、网球场和小足球场以东。',[31.8,1.5,137],[131,118,197],pose('篮架和中圈',[32.55,1.75,74],[21,4.5,88],57,1.17,'hoops'),['篮场','室外篮球场','篮球城','篮球场地','球场'],'篮球场 · 场边')
  court('XY-VOLLEY','volley','排球场',[-46,45,7,72],'四片排球场平行排列，浅蓝色内场上有白色场线、球网和标志杆。','TD 线东北侧，网球场北侧。',[-19,1,59],[-2,34,26],pose('网带与界线',[-24.3,1.5,58],[-31,3,49.6],54,1.1,'net'),['排球'])
  court('XY-TENNIS','tennis','网球场',[-46,76,7,106],'四片网球场长边朝南北，场地之间保留浅色缓冲带。','排球场与小足球场之间。',[-19,1,91],[1,34,120],pose('场地中网',[-24,1,91],[-30,3.2,103],57,1.08,'net'),['网球'])
  court('XY-SOCCER','soccer','小足球场',[-46,110,7,220],'三片小足球场沿南北排列，球门朝东和朝西。','TD 线东侧、网球场南侧。',[-18.5,1,165],[18,69,202],pose('场地与球门',[-18,2,153],[3,18,124],56,1.16,'pitch'),['小足球','五人制','小球场'])
  if any(row.get('code','').startswith('refine-xy-') and row['id'].startswith('SS10') for row in pack['entries']):
   homes=read('evidence/second-xy.json')['geometry']
   byid['SS108']['foot'][0]['shell']=homes['SS108Shell']
   if any(r.get('code')=='refine-xy-lib-south' for r in pack['entries']):
    last=read('evidence/final-xy.json')['geometry']
    byid['JK111'].update(foot=last['JK111Foot'],top=last['JK111Top'])
    byid['G109']['top']=last['G109Top']
    if any(r.get('code')=='refine-xy-pool-front' for r in pack['entries']):
     for id,top,bounds,ext,alias in [
       ('PT104',12.7,[88.85,55.86,130.,149.38],[93.38,55.91,125.68,65.3],['游泳池','北航游泳馆','泳馆']),
       ('PT102',18.65,[346.,-57.,400.23,-10.39],[376.22,-19.11,399.964,-10.391],['晨兴','音乐厅']),
       ('PT103',22.6,[139.,70.13,233.,155.],None,['北航体育馆']),
       ('PT105',12.21,[90.66,163.48,125.34,225.52],None,['天行','网球馆']),
       ('PT108',21.96,[-330.,55.,-268.,114.89],[-307.29,109.,-293.38,114.89],['北航校医院','校医院南门'])]:
      b=byid[id];b.update(top=top,bounds=bounds)
      if ext:b['foot'].append(dict(shell=rectangle(ext)))
      b['aliases']=list(dict.fromkeys([*b['aliases'],*alias]))
     byid['PT102'].update(roof='橙色坡顶靠东，西侧屋面稍低。',limits='廊前方墩、拱券和竖向题名据照片。照片未拍全廊，五开间、屋顶坡度及楼梯进深均为推估。')
     byid['PT104']['facade']='浅色外拱下是弧形玻璃端墙，北平台中央下方有两组玻璃门。两侧楼梯通向二层。'
     byid['PT108']['limits']='南门按 2009 年入口照片表现。屋面参考多期航片，现行门诊位置和开放时间请以医院公告为准。'
    for id in ['G106','G107','G108']:
     b=byid[id];b['status']='档案外观';b['limits']='新校图已将这一带列为规划区。保留档案中的外形，当前楼体与通行条件待确认。'
   for bid,high in homes['maxAddedRoofY'].items():
    byid[bid]['top']=max(byid[bid]['top'],high)
  for id,label,names,note in [
    ('ST101','北区食堂',['北食堂','攀岩墙','北区攀岩墙','北区食堂攀岩墙','学三食堂','学三'],'东侧朝学生15公寓，临近路口有外挑的攀岩墙。'),
    ('ST102','南区食堂（合一楼）',['西区食堂','学院路西区食堂','合一楼','合一厅','合一食堂','西区食堂合一楼'],'校图写作南区食堂（合一楼）。学校餐饮页面也用西区食堂指这栋楼。'),
    ('ST103','南区食堂（学二、教工）',['东区食堂','学院路东区食堂','学二食堂楼','教工食堂','学二食堂','航味星语','烘焙坊','航味星语烘焙坊'],'校图写作南区食堂（学二、教工）。学校餐饮页面也用东区食堂、学二食堂楼指这栋楼。')]:
   b=byid[id];b['name']=label
   b['aliases']=list(dict.fromkeys([*(a for a in b['aliases']if not a.startswith('旧称')),*names]))
   b['position']+=note
   b['limits']=b['limits'].replace('2005照片与后续命名不同，','').replace('沿用建筑旧称关键词。','').replace('旧照跨街廊与改造后情况有冲突。','西侧背面开窗按相邻侧墙近似。')
  if any(r.get('code')=='refine-xy-irc-roofs' for r in pack['entries']):
   byid['G110'].update(facade='东墙为蓝灰色板面。南侧入口按公开地图定位。',limits='南门位置采用开放地图。门框、雨棚、背面窗格和采光罩尺寸是估计值。')
   for bid,title in [('JK102','主北'),('JK104','主南')]:
    b=byid[bid]
    b.update(limits='西端和连廊下的门位参考校方历年考场图及开放地图。门扇、踏步、背面窗数与檐饰按可见比例估计。门的使用情况请以现场标识为准。')
    b['aliases']+=[title+'西门',title+'连廊']
   byid['G116']['aliases']+=['十六馆南门','曾宪梓科教楼南门']
  if any(r.get('code')=='refine-nine-south'for r in pack['entries']):
   n=byid['PT106']
   n.update(foot=[dict(shell=rectangle(a))for a in [(87.1,-48.50,136.,-34.3),(87.1,-34.3,109.,-21.),(87.1,-21.,135.5,-7.7),(117.11,-7.72,128.394,-3.141)]],top=28.458,bounds=[84.91,-48.73,136.98,-3.11],
     roof='楼体向东围出内院。南翼中央顶层上抬，西侧阶梯状收进，北翼另有两道局部高起。',
     facade='铝板幕墙和成排的低辐射玻璃窗之间有深色格栅。南面有一层通窗与偏东的门厅，西面另有窄门。',
     limits='门厅、格栅及外墙按 2024 年竣工照和 2025 年迁入报道复原。北侧窗数、屋面局部高度与院内细部为估计。')
   n['aliases']+=['9号楼','原培训中心','原飞行学员楼','文科学院','高等教育研究所','法学院','马克思主义学院']
  if any(r.get('code')=='refine-siyuan-corner' for r in pack['entries']):
   from site_siyuan import outline
   ref('SIYUAN.DOOR','OpenStreetMap · 思源楼北侧入口','https://www.openstreetmap.org/node/12674461524','北侧轮廓线上标记了一个入口。','公开地图')
   ref('SIYUAN.SHAPE','OpenStreetMap · 思源楼轮廓','https://www.openstreetmap.org/way/190562420','北缘弧形、两侧折线与入口方向，结合冬季影像配准。','公开地图')
   ref('NINE.DOOR','OpenStreetMap · 九号楼南侧入口','https://www.openstreetmap.org/node/12672763731','原培训中心南面有入口标记，按改造后照片处理门洞。','公开地图')
   byid['PT106']['sourceIds']+=['NINE.DOOR']
   q=byid['PT107']
   q['sourceIds']+=['SIYUAN.DOOR','SIYUAN.SHAPE']
   q.update(bounds=[-234.411,-355.260,-153.192,-326.32],foot=[dict(shell=outline())],top=14.462,target=[-177.828,6.24,-346.635],
     position='绿园西北侧，北区学生公寓以南。楼北侧临东西向道路。',roof='西翼北沿呈弧形。东侧有较亮的拱形屋面，沿用航片可辨的纵向轮廓。',
     facade='北侧玻璃门退入门廊，转角墙有竖向题名，旁边可见窄窗和绿篱。',
     limits='北侧门位采用公开地图标记，侧面楼名朝向与屋面高度为推定。校方资料可确认至少三层。')
   q['aliases']+=['离退休工作处','老年大学']
  byid['ST102']['foot']=[dict(shell=rectangle([-217,-146,-182,-39])),*[dict(shell=rectangle([-221.394,z-3.57,-217,z+3.57]))for z in (-111.22,-76.55)]]
  byid['ST102'].update(bounds=[-221.394,-146.,-182.,-39.],top=18.453,roof='屋顶南北端较高，中间有浅色顶盖与进退分明的设备区。北侧若干部位被阴影遮挡，形制为估计。')
  byid['ST101'].update(bounds=[-222.13,-475.,-158.88,-419.16],top=15.81)
  byid['ST101']['foot'].append(dict(shell=rectangle([-163.03,-448.64,-158.88,-433.65])))
  byid['ST103']['facade']='浅灰色外墙、东侧成排的拱形深色大窗和角部圆窗。西南角是一层沿街烘焙坊。'
  for id in ['SS113','SS115']:
   byid[id]['roof']='航片可见多排横向条带和边角的设备房，构件类别、规格和净高待核实。'
  add('XY-GREEN','绿园',[-233,-349,64,-204],[-86.4,1,-279.6],[-35,171,-168],58,'校园北路和校园中路之间，校医院东北方向。','绕过中央圆形广场，向东是环湖步道，向西有通向思源楼一带的林间小路。',[mapref,'XY.S'],['绿园小路','绿园湖','林间小道'],[pose('湖岸',[16,2,-270],[-27,36,-217],53,1.1,'water'),pose('中央圆场',[-86,1,-280],[-53,14,-308],50,1.16,'circle')],landmark='绿园 · 环湖步道')
  add('XY-WEISHI','唯实园',[271,248,412,401],[337,3,324],[432,126,406],53,'新主楼南侧，科技园路东侧。','从西北侧圆场进入，沿林间弯路和东侧支路绕行。',[mapref,'XY.S'],['唯实园路','唯实园小径'],[pose('林间弯路',[320,2,310],[291,14,291],54,1.04,'walk')])
  byid['XY-PAVILION']['near']=[pose('晨读园全貌',[239,1,-279],[151,123,-235],54,1.12,'garden'),*(byid['XY-PAVILION'].get('near')or[])]
  byid['XY-PAVILION']['sourceIds'].append('READ.G');byid['JK101']['sourceIds'].append('STARS.G')
  N=add('XY-NORTH','新北宿舍下沉庭院',[-115.15,-452.19,-50.84,-396.76],[-83,.21,-424],[-47,49,-387],60,'北区学生13公寓与15公寓之间，西侧为北区食堂。','两栋公寓共用下沉庭院。上层为玻璃栏杆与平台，下层是圆柱廊、连续排水沟和草坡汀步。',['NORTH.G','NORTH.V',mapref],['新北','新北宿舍','新北公寓','新北地下通道','地下通道','北区地下','下沉庭院','北区宿舍','13、15公寓'],[
  pose('平台看庭院',[-84,1,-442],[-88,2.45,-395.1],54,1.11,'terrace'),
  pose('楼下柱廊',[-115,-1.45,-439],[-117.9,-1.59,-404],61,1.15,'arcade'),
  pose('下层楼梯',[-113.3,-1.13,-448.51],[-98.7,-1.22,-443.87],57,1.1,'stairs'),
  pose('草坡汀步',[-91,-2.19,-423.06],[-95.78,5.36,-446.73],57,1.18,'stones')],'courtyard','新北宿舍 · 下沉庭院','按公开照片和校园图还原可辨认的楼梯、柱廊和内院。下层深度与暗处转折为估计，未确认的内部路线没有标作通道。','direct',top=.52)
  for i in [13,15]:
   b=byid['SS1'+str(i)];b['near']=[N['near'][1],N['near'][0],*(b.get('near') or [])]
   b['aliases']+=['新北'+str(i),'新北'+str(i)+'宿舍']
 if key=='shahe':
  for code,k in [('WEST.D','westDorm'),('WEST.L','ecoland'),('WEST.P','parkWalk'),('NORTH.G','northGarden')]:
   q=src['sources'][k];ref(code,q['title'],q['url'],q['basis'])
  if any(row.get('code')=='refine-sh-dining-west' for row in pack['entries']):
   can=byid['ST202']
   can.update(foot=[dict(shell=[[-312.01,-296.84],[-257.31,-296.84],[-257.31,-286.32],[-241.55,-286.32],[-241.55,-296.84],[-218.81,-296.84],[-218.81,-244.76],[-312.01,-244.76]])],
              facade='西侧的入口有雨篷和弧形墙。东侧低露台沿南北方向展开，临近食堂的六处采光院中，四处在西侧、两处在东侧。',limits='食堂采光院与学生公寓的四处下沉庭院分开。深度和栏杆按影像估计，未确认的地下通道没有标示。')
   can['aliases']+=['西食堂','西区食堂采光院','食堂下沉庭院']
  if any(r.get('code')=='refine-sh-lab2-southwest' for r in pack['entries']):
   from extra_sh import PIECES
   for key0,blocks in PIECES.items():
    row=byid[key0]
    row['foot'].extend(dict(shell=rectangle(b)) for b in blocks)
    ext=[row['bounds'],*blocks]
    row['bounds']=[fn(q[i]for q in ext) for i,fn in enumerate((min,min,max,max))]
   byid['JK208'].update(facade='西南角可见绕过墙角的浅色雨棚与横向窗带，靠近台阶处有一列竖窗。南侧楼梯间突出。',limits='由路口、西边花园及校图轮廓推定全景所见为二号楼西端。外墙可见四排窗，不能据此确认整栋层数。')
   byid['JK207']['limits']='校图南端存在小凸部。根据图面轮廓估计门厅位置，入口方位和窗格未实测。'
  byid['JK221']['facade']='从中庭草坪望向四号楼北面，能看到两层玻璃基座、窄竖窗、靠西的深色窗槽和楼号。右侧的玻璃连桥通向三号楼。'
  byid['JK221']['limits']='按中庭照片中的指路牌和连桥确认朝向，楼号尺寸和入口进深按照片估计。'
  byid['JK219']['aliases']+=['科研楼下沉庭院','一至四号楼下沉庭院','科研楼中庭','科研楼地下','15米下沉庭院']
  ref('SW.W','北航总务部 · 西南建筑组群斜俯照片','https://zwb.buaa.edu.cn/info/1398/4253.htm','科研楼与南侧实验楼同框，以45米楼为参照，结合卫星阴影估计翼部高差。','2023')
  for id,roof,limits,top in [
   ('JK214','北翼和东南翼较高，西南翼为两列采光带的较低屋面。窄连接体围出东侧入口院。','8号实验楼与学生10公寓附近的八号楼是两处建筑。灰砖门廊放在北翼东端，参考历史照片和教学区全景推定。西南低跨的南面开口、楼间连接层数与现状装修仍待核对。',19.96),
   ('JK215','南翼的高跨压过较低的东翼。可见两组天窗、东南角弧形收边和北侧小附房。','高跨按约16米、东翼约11米表现。估计值来自卫星阴影和斜俯图，后期修缮可能改变墙面颜色。',16.43),
   ('JK216','中段为分段浅青色屋面。西侧多组平顶呈高低错落，东侧有数处短翼。','主体按约7至11米表现。树冠遮挡了西侧和南端，竖井高度和外墙细部按可见轮廓推定。',17.7)]:
   b=byid[id];b['roof']=roof;b['limits']=limits;b['height']=None;b['floors']=None;b['top']=top;b['sourceIds'].insert(0,'SW.W')
   b['target']={'JK214':[-240.1,10.7,342.31],'JK215':[-362.13,8.7,370.329],'JK216':[-411.9,6.39,337.454]}[id]
   if id=='JK215':
    b['bounds']=[-379.14,309.21,-317.06,389.18]
    b['foot']=[dict(shell=[[-379.14,354.98],[-337.702,354.98],[-337.702,309.21],[-317.06,309.21],[-317.06,382.06],[-318.4,386.11],[-321,388.8],[-324.17,389.17],[-379.14,389.17]]),dict(shell=rectangle([-362.94,310.12,-355.31,326.74])),dict(shell=rectangle([-351.46,316.23,-341.02,327.44]))]
   if id=='JK214':b['foot']=[dict(shell=rectangle(a))for a in [[-282.4,334,-196.43,350.13],[-288.37,342.28,-282.4,352.04],[-280.21,350.13,-249.95,390.18],[-242.42,372.69,-175.26,389.28],[-219.7,350.13,-208.01,372.69]]];b['bounds']=[-288.37,334,-175.26,390.18]
  for number in range(1,11):
   lab=byid['JK'+str(206+number)]
   han='一二三四五六七八九十'[number-1]
   lab['aliases']=list(dict.fromkeys([*lab.get('aliases',[]),*(w for ch in (str(number),han)for w in [ch+'号实验楼','实验楼'+ch,'实验'+ch,'第'+ch+'实验楼','实验楼'+ch+'号'])]))
  west=byid['JK214']
  for k,v in enumerate(west['near']):
   if v[3].get('code')=='sh3openlab':
    west['near'][k]=pose('门厅和楼梯窗',[-196.41,7.319,342.273],[-177.638,3.14,344.616],56,1.28,'sh3openlab')
  west['aliases']+=['8号实验楼东院','8号实验楼门廊']
  west['foot'].append(dict(shell=rectangle([-196.46,334.1,-195.64,350.124])))
  west['facade']='北翼上部有两道深色大窗。向东的灰砖端墙和竖向楼梯窗参考旧照，东南翼北面有成排白框窗。'
  group=byid['JK215']
  def linked(id,code):
   a=next(v for v in byid[id]['near'] if v[3].get('code')=='wings')
   return [*a[:3],dict(a[3],code=code)]
  group['near']=[pose('8至10号全景',[-333,6,337],[-508,128,301],53,1.27,'labs'),*group['near'],linked('JK214','lab8'),linked('JK216','lab10')]
  area['landmarks'].insert(5,dict(id='JK215',title='8 至 10 号实验楼',target=group['near'][0][1],eye=group['near'][0][2]))
  def oval(x,z,a,b,rot):
   return [[round(x+a*math.cos(t)*math.cos(rot)-b*math.sin(t)*math.sin(rot),3),round(z+a*math.cos(t)*math.sin(rot)+b*math.sin(t)*math.cos(rot),3)]for t in [j*math.pi/20 for j in range(40)]]
  court('SH-SPORT','pitch','东南田径场',[358,194,468,372],'西侧是彩色看台，红色分道围绕足球场。田径场与南北路网有一定夹角。','东门内运动区南部，综合体育馆东侧。',[412.65,3,282.4],[516,140,367],pose('球门与跑道',[412,2,257],[450,8.91,233],55,1.15,'track'),['大操场','400米跑道','体育场','田径场','足球场'],'东南田径场')
  byid['SH-SPORT']['foot']=[dict(shell=oval(412.65,282.4,46.26,88.46,.223))]
  court('SH-BASKET','basket','东区篮球场',[229.3,132.8,305.45,227.3],'十二片球场分成四列，橙色中圈和罚球区与绿色面层相间。','TD 线东段以南的运动区，紧靠校内南北主路。',[266,1,179],[329,83,231],pose('篮架和场线',[277,1,165],[287,7.9,151],50,1.2,'hoops'),['篮球场','东篮球场','篮球城','室外篮球场'],'东区篮球场')
  court('SH-VOLLEY','volley','东区排球场',[307,134,378,187],'两排共八片排球场，黄色端区之间为粉红色中段。','东篮球场和网球场之间。',[343,1,159],[378,63,201],pose('球网和天线',[332,2,147],[325,4.2,138],53,1.2,'volley'),['排球场','东排球场'])
  court('SH-TENNIS','tennis','东区网球场',[379.8,134,463.1,175.5],'浅蓝缓冲区包围四片深蓝球场。','东侧运动区北端。',[421,1,155],[434,63,205],pose('网前',[411,1,154],[417,3,168],54,1.12,'net'),['网球场'])
  court('SH-WEST-GAMES','west','西区球场',[-136.5,-363,-19.5,-271.7],'西侧为两片小足球场，东北两片排球场，篮球区有六片蓝色球场。','在西区食堂东北侧，北部院落东面。',[-73,1,-313],[-61,78,-232],pose('西区篮球场',[-46,1,-316],[-57,8,-297],55,1.14,'west-hoops'),['西区篮球场','西区足球场','西区排球场','西操场'])
  byid['SH-WEST-GAMES']['foot']=[dict(shell=rectangle(r)) for r in [[-136.5,-300,-56,-271.7],[-89.5,-335,-20,-303.97],[-55.78,-303.97,-20,-271.7],[-55.5,-363,-19.5,-335]]]
  add('SH-PARK','西区花园',[-305,72,-179,224],[-249,2,165],[-122,141,227],57,'一至四号楼与原实验楼组团之间。','灰蓝色步道串联环形草坪、树池和林下小路。',['WEST.P',mapref],['西区公园','西区小径'],[pose('环形草坪',[-210,2,201],[-186,10,174],62,1.09,'lawn')],landmark='西区花园')
  angles=[
   pose('第一院',[-398,1,-391.5],[-426,-.82,-391.5],59,1.13,'first'),
   pose('第二院',[-393,-.23,-340],[-422.3,-.93,-339.35],65,1.1,'second'),
   pose('第三院',[-404,.68,-285.13],[-381,-1.126,-286.58],58,1.1,'third'),
   pose('第四院',[-403,-.78,-231.8],[-381,-1.17,-235.7],55,1.15,'fourth'),
   pose('地下连廊',[-432,-1.58,-340],[-432.3,-1.49,-358.2],65,1.09,'arcade')]
  yard=add('SH-WEST','西区公寓下沉庭院',[-432,-402,-373,-224],[-393,-.23,-340],[-422.3,-.93,-339.35],65,'西区学生5至9公寓之间，四处庭院由北向南分布。','下层沿院子设有檐廊，白色圆柱支撑上方的步行平台。可从不同庭院切换到廊下视角。',['WEST.D','WEST.L',mapref],['西区公寓','西区宿舍','西区地下通道','地下通道','西区下沉庭院','下沉广场','宿舍连廊','地下连廊'],angles,'courtyard','西区公寓 · 下沉庭院','按校方说明、景观设计图和照片复原。影像看不到的廊道转折和净空为示意，未标作可通行路线。','direct',areas=[rectangle(o['rect'])for o in src['westRes']['courts']],top=.45)
  yard['target']=[-401,.26,-340]
  for i in range(5,10):
   b=byid['SS20'+str(i)];b['near']=[angles[max(0,i-6)],angles[-1],*(b.get('near')or[])]
  byid['JK204']['near']+=[pose('下层通廊',[67.32,-1.67,176.52],[66.7,-1.65,155.08],61,1.1,'passage')]
 if key=='hangzhou':
  court('HZ-TRACK','pitch','田径场与足球场',[-283.4,262.89,-194.85,435.5],'南部红色跑道环绕足球场，西侧有看台。','西南侧运动区，篮球馆以西。',[-239,2,349],[-347,134,429],pose('终点和内场',[-236,2,361],[-279.89,5.12,380],56,1.14,'track'),['田径场','足球场','体育场','400米跑道','操场'],'田径场')
  b=byid['HZ-N-COURTS'];b['aliases']+=['北区球场','北区篮球场','篮球场','网球场','排球场','北区足球场','室外球场'];b['groundKind']='sport'
  b['near']=[pose('篮球架',[-63,1,-403],[-78,6.6,-392],52,1.18,'hoops'),pose('北区球场',[-44,1,-354],[-21,117,-271],55,1.13,'pitch'),*(b.get('near')or[])]
  b['view']=[b['near'][1][1],b['near'][1][2]];b['siteLens']=dict(fov=55,aspect=1.13)
  b['facade']='北区有十二片篮球场，另有两片足球场、三片网球场和六片排球场。篮球架、三分弧、球门网及球场标线结合照片补充。'
  area['landmarks'].insert(4,dict(id=b['id'],title='北区球场',target=b['view'][0],eye=b['view'][1]))

 if key=='xueyuan' and observed('xy-'):
  import observed_xy
  observed_xy.catalog(byid,ref)
  if any(q.get('section')=='Green Garden | midsummer planting'for q in pack['notes']):
   import observed_lotus
   observed_lotus.catalog(byid,ref,pose)

 # Direct access from the small landmark list. The name still only moves the
 # camera. Its adjacent arrow opens all close views and their references.
 if key=='xueyuan' and observed('north-'):
  for id,title,code in [('G103','校友之家 · 友园','west'),('KJ101','柏彦大厦','baiyan'),
      ('KJ102','世宁大厦','shining'),('XY-NORTH-GARDEN','北侧绿地 · 木质庭廊','pavilion')]:
   row=byid[id];v=next(n for n in row['near']if len(n)>3 and n[3].get('code')=='refine-obs-north-'+code)
   if not row.get('view'):
    row.update(view=v[1:3],siteLens=dict(fov=v[3]['fov'],aspect=v[3]['aspect']))
   area['landmarks'].append(dict(id=id,title=title,target=v[1],eye=v[2]))
  green=byid['XY-GREEN']
  if observed('xy-'):
   v=next(q for q in green['near']if len(q)>3 and q[3].get('code')=='refine-obs-xy-lotus')
   mark=next(q for q in area['landmarks']if q['id']=='XY-GREEN')
   mark.update(title='绿园 · 荷花池石桥',target=v[1],eye=v[2])
  area['description']='从主楼的柱廊望向东门，去绿园看荷花池，再沿北侧步道走到校友之家。'
 if key=='shahe' and observed('sh-'):
  shore=byid['SH-LAKE']['near'][0]
  area['landmarks'].insert(4,dict(id='SH-LAKE',title='南湖 · 临湖平台',target=shore[1],eye=shore[2]))
  if observed('school-'):
   b=byid['SH-STAR'];q=b['near'][0]
   area['landmarks'].insert(13,dict(id=b['id'],title='北航星 · 西侧草坪',target=q[1],eye=q[2]))
   b['view']=q[1:3];b['siteLens']=dict(fov=41,aspect=1.15)
  area['description']='从南门沿中轴经过大钟和南湖，向北看国实楼，往东是沙河馆室外展区。'
 if key=='hangzhou' and observed('garden-'):
  area['description']='沿中央大屋顶看天窗与水庭，到东侧印象园，过小桥就能望见科研三号楼。'
  z=byid['HZ-IMPRESSION']
  for mark in area['landmarks']:
   if mark['id']==z['id']:
    v=next(q for q in z['near'] if len(q)>3 and q[3].get('code')=='refine-obs-garden-overview')
    mark.update(title='印象园 · 三座小桥',target=v[1],eye=v[2])
 assert len(set(v['id'] for v in area['landmarks']))==len(area['landmarks'])

 if key=='shahe' and observed('labs-'):
  import observed_labs
  observed_labs.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('halls-'):
  import observed_halls
  observed_halls.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('south-'):
  import observed_south
  observed_south.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('motto-'):
  import observed_motto
  observed_motto.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('annex-'):
  import observed_annex
  observed_annex.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('guoshi-'):
  import observed_guoshi
  observed_guoshi.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('dorm-'):
  import observed_dorm
  observed_dorm.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('park-case'):
  import observed_exhibits
  observed_exhibits.catalog(byid,add,ref,pose)
 if key=='shahe':
  import observed_love
  observed_love.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('athletics-'):
  import observed_athletics
  observed_athletics.catalog(byid,add,ref,pose)
 if key=='xueyuan' and any(n.get('section')=='Xueyuan | new north recheck' for n in pack['notes']):
  import observed_newnorth
  observed_newnorth.catalog(byid,add,ref,pose)
 if key=='shahe' and any(n.get('section')=='Shahe | west recheck' for n in pack['notes']):
  import observed_west
  observed_west.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('art-'):
  import observed_art
  observed_art.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('term-'):
  import observed_term
  observed_term.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('institutes-'):
  import observed_institutes
  observed_institutes.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('dormlinks-'):
  import observed_dormlinks
  observed_dormlinks.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('faculty-'):
  import observed_faculty
  observed_faculty.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('residences-'):
  import observed_residences
  observed_residences.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('arena-'):
  import observed_arena
  observed_arena.catalog(byid,add,ref,pose)
 if key=='shahe' and any(n.get('section')=='Shahe | gate forecourts' for n in pack['notes']):
  import observed_gates
  observed_gates.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('cottages-'):
  import observed_cottages
  observed_cottages.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('air-'):
  import observed_air
  observed_air.catalog(byid,add,ref,pose)
  for mark in area['landmarks']:
   if mark['id']=='PT101':mark.update(target=byid['PT101']['view'][0],eye=byid['PT101']['view'][1])
 if key=='xueyuan' and observed('library-'):
  import observed_library
  observed_library.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('history-'):
  import observed_history
  observed_history.catalog(byid,add,ref,pose)
  ix=next(i for i,b in enumerate(area['landmarks'])if b['id']=='PT101')
  front=byid['G109']['view']
  area['landmarks'].insert(ix+1,dict(id='G109',title='校史馆 · 逸夫科学馆',target=front[0],eye=front[1]))
 if key=='xueyuan' and observed('quads-'):
  import observed_quads
  observed_quads.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('ramps-'):
  import observed_ramps
  observed_ramps.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('forum-'):
  import observed_forum
  observed_forum.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('northyard-'):
  import observed_northyard
  observed_northyard.catalog(byid,add,ref,pose)
 import observed_walkviews
 observed_walkviews.apply(key,byid,ref,pose)
 if key=='xueyuan' and observed('waterhall-'):
  import observed_waterhall
  observed_waterhall.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('studyhall-'):
  import observed_studyhall
  observed_studyhall.catalog(byid,add,ref,pose)
 if key=='shahe' and any(n.get('section')=='Shahe | eastern and western approaches' for n in pack['notes']):
  import observed_crossings
  observed_crossings.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('village-'):
  import observed_village
  observed_village.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('mainroof-'):
  import match_main
  match_main.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('eastmain-'):
  import match_lane
  match_lane.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('extxy-'):
  import exterior_xy
  exterior_xy.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('exthz-'):
  import exterior_hz
  exterior_hz.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('waterfront-'):
  import match_mirror
  match_mirror.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('extsh-'):
  import exterior_sh
  exterior_sh.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('extxy2-'):
  import exterior_xy2
  exterior_xy2.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('exthz2-'):
  import exterior_hz2
  exterior_hz2.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('exthz3-'):
  import exterior_hz3
  exterior_hz3.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('courtglass-'):
  import match_canopy
  match_canopy.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('workshop-'):
  import match_workshops
  match_workshops.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('extsh2-'):
  import exterior_sh2
  exterior_sh2.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('fieldmain-'):
  import field_main
  field_main.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('fieldgate-'):
  import field_gate
  field_gate.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('fieldvenue-'):
  import field_venue
  field_venue.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('fieldvenue2-'):
  import field_venue2
  field_venue2.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('courtgarden-'):
  import court_garden
  court_garden.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('courthalls-'):
  import court_halls
  court_halls.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('fieldhall-'):
  import field_hall
  field_hall.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('fieldsh-'):
  import field_sh
  field_sh.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('fieldsh2-'):
  import field_sh2
  field_sh2.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('fieldhz-'):
  import field_hz
  field_hz.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('fieldhz2-'):
  import field_hz2
  field_hz2.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('fieldhz3-'):
  import field_hz3
  field_hz3.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('fieldsh3-'):
  import field_sh3
  field_sh3.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('courtlife-'):
  import court_life
  court_life.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('courtlife2-'):
  import court_life2
  court_life2.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('courtlife3-'):
  import court_life3
  court_life3.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('walkarts-'):
  import walk_arts
  walk_arts.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('walkinst-'):
  import walk_institutes
  walk_institutes.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('walkvision-'):
  import walk_vision
  walk_vision.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('walkpark-'):
  import walk_park
  walk_park.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('courtsh-'):
  import court_sh
  court_sh.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('courtsh2-'):
  import court_sh2
  court_sh2.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('courtsh3-'):
  import court_sh3
  court_sh3.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('courtsh4-'):
  import court_sh4
  court_sh4.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('courthz-'):
  import court_hz
  court_hz.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('courthz2-'):
  import court_hz2
  court_hz2.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('courthz3-'):
  import court_hz3
  court_hz3.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('courthz4-'):
  import court_hz4
  court_hz4.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('walklife-'):
  import walk_life
  walk_life.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('walklife2-'):
  import walk_life2
  walk_life2.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('walklife3-'):
  import walk_life3
  walk_life3.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('walklife4-'):
  import walk_life4
  walk_life4.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('groundpav-'):
  import ground_pavilion
  ground_pavilion.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('groundvenue-'):
  import ground_venue
  ground_venue.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('groundfeng-'):
  import ground_feng
  ground_feng.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('groundpod-'):
  import ground_pod
  ground_pod.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('walksh-'):
  import walk_sh
  walk_sh.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('walksh2-'):
  import walk_sh2
  walk_sh2.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('walksh3-'):
  import walk_sh3
  walk_sh3.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('walksh4-'):
  import walk_sh4
  walk_sh4.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('walkhz-'):
  import walk_hz
  walk_hz.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('walkhz2-'):
  import walk_hz2
  walk_hz2.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('walkhz3-'):
  import walk_hz3
  walk_hz3.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('walkhz4-'):
  import walk_hz4
  walk_hz4.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightislet-'):
  import sight_islet
  sight_islet.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightdepot-'):
  import sight_depot
  sight_depot.catalog(byid,add,ref,pose)
 for row in late_views:add_refinement(byid[row['id']],row)
 if key=='xueyuan' and observed('groundlife-'):
  import ground_life
  ground_life.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('groundlife2-'):
  import ground_life2
  ground_life2.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('groundlife3-'):
  import ground_life3
  ground_life3.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('groundlife4-'):
  import ground_life4
  ground_life4.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('groundsh-'):
  import ground_sh
  ground_sh.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('groundsh2-'):
  import ground_sh2
  ground_sh2.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('groundsh3-'):
  import ground_sh3
  ground_sh3.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('groundsh4-'):
  import ground_sh4
  ground_sh4.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('groundsh5-'):
  import ground_sh5
  ground_sh5.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('groundhz-'):
  import ground_hz
  ground_hz.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('groundhz2-'):
  import ground_hz2
  ground_hz2.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('groundhz3-'):
  import ground_hz3
  ground_hz3.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('groundhz4-'):
  import ground_hz4
  ground_hz4.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('groundhz5-'):
  import ground_hz5
  ground_hz5.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightbridge-'):
  import sight_bridge
  sight_bridge.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightspring-'):
  import sight_spring
  sight_spring.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightshore-'):
  import sight_shore
  sight_shore.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightweishi-'):
  import sight_weishi
  sight_weishi.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sighthill-'):
  import sight_hill
  sight_hill.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightfan-'):
  import sight_fan
  sight_fan.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightcafe-'):
  import sight_cafe
  sight_cafe.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sighttea-'):
  import sight_tea
  sight_tea.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightoffice-'):
  import sight_office
  sight_office.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightportico-'):
  import sight_portico
  sight_portico.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightsquare-'):
  import sight_square
  sight_square.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightlife-'):
  import sight_life
  sight_life.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightlife2-'):
  import sight_life2
  sight_life2.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightlife3-'):
  import sight_life3
  sight_life3.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightlife4-'):
  import sight_life4
  sight_life4.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightlife5-'):
  import sight_life5
  sight_life5.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightlife6-'):
  import sight_life6
  sight_life6.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightlife7-'):
  import sight_life7
  sight_life7.catalog(byid,add,ref,pose)
 if key=='xueyuan' and observed('sightlife8-'):
  import sight_life8
  sight_life8.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('sightsh-'):
  import sight_sh
  sight_sh.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('sightsh2-'):
  import sight_sh2
  sight_sh2.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('sightsh3-'):
  import sight_sh3
  sight_sh3.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('sightsh4-'):
  import sight_sh4
  sight_sh4.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('sightsh5-'):
  import sight_sh5
  sight_sh5.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('sightsh6-'):
  import sight_sh6
  sight_sh6.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('sightsh7-'):
  import sight_sh7
  sight_sh7.catalog(byid,add,ref,pose)
 if key=='shahe' and observed('sightsh8-'):
  import sight_sh8
  sight_sh8.catalog(byid,add,ref,pose)
 if key=='shahe' and any(r.get('section')=='East entrance J4' for r in pack['notes']):
  import shahe_east
  shahe_east.catalog(byid,pose)
 if key=='hangzhou' and observed('sighthz-'):
  import sight_hz
  sight_hz.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('sighthz2-'):
  import sight_hz2
  sight_hz2.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('sighthz3-'):
  import sight_hz3
  sight_hz3.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('sighthz4-'):
  import sight_hz4
  sight_hz4.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('sighthz5-'):
  import sight_hz5
  sight_hz5.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('sighthz6-'):
  import sight_hz6
  sight_hz6.catalog(byid,add,ref,pose)
 if key=='hangzhou' and observed('sighthz7-'):
  import sight_hz7
  sight_hz7.catalog(byid,add,ref,pose)
 assert len({m['id']for m in area['landmarks']})==len(area['landmarks'])
