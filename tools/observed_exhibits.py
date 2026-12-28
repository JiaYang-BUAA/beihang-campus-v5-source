"""Additional public exhibit silhouettes from the south lawn and display deck.
Only immobile exterior scenery. No functioning mechanisms or internal detail.
"""
from observed_park import (START,COUNT,rotation,exhibit,orient,shell,canopy,
                           aerofoil,plate,side,wheel,SITES,within,AERIAL)
from sitekit import *
CASES={8:((273.,89.22,295.38,106.),3874,'5ba738c08cbc09a7f0a5dc6882f882e1a7adfe5854d6e0d460624b1e74e9d07c'),
       9:((296.1,87.521,312.807,102.017),3874,'529335ea17c0e88ea1f219125f0f6104da90028aa6057ef8a0da5a7d7ce21752'),
       11:((329.,90.,342.5,102.9),3918,'a49402a1d420fd86081246fd075dd3b9ab99edb2c45dd52b77e694a0930dba98'),
       14:((261.296,46.05,267.84,52.61),5800,'db9d7388ed54157b495da115a26cf83638018a49fdd2bc4e2b878756f5b592dd')}
SRC=read(ROOT/'evidence/observed-exhibits.json')['sources']
def replace(s):
 # The earlier museum layer keeps the immutable survey index order.
 # Refuse to retire any group that no longer matches the input exhibit.
 i=next(i for i,p in enumerate(s.d['meshes'][0]['primitives'])if p['material']==53)
 v,f,mask=s.cache[i];ids=np.arange(START,START+COUNT)[mask[START:START+COUNT]]
 t=v[f[ids]];lo=t.min(1);hi=t.max(1);seen=np.zeros(len(t),bool)
 for k,(box,n,want)in CASES.items():
  part=within(lo,hi,box)
  assert not (part&seen).any() and part.sum()==n and digest(t[part].tobytes())==want,k
  seen|=part
 assert not (seen&within(lo,hi,(246.,53.,267.9,61.3))).any()
 mask[ids[seen]]=False
 s.strip.append(dict(tag='Museum | south lawn silhouettes and circular display glass',mat=53,removed=int(seen.sum()),primitive=i))
def roundels(g,profile,x,y,sig,r):
 # Small weathered red and amber marking on the static silver paint.
 def polygon(q,col,offset):
  shape=Polygon(q)
  vs,fs=tri(shape)
  g.raw([side(profile,u,v,sig,offset)for u,v in vs],fs,col)
 for d in (-1,1):
  for j in (0,1):
   h=(.47 if j==0 else .27)*r;L=(1.96 if not j else 1.91)*r
   polygon([(x+d*a,y+b) for a,b in [(.3*r,-h),(L-.09*r,-h),(L,h),(.32*r,h)]],
           '#d39140' if j==0 else '#b13a2c',.031+.005*j)
 for rad,col,z in [(1.06,'#d59b44',.044),(.84,'#b33929',.048)]:
  polygon([(x+r*rad*cos(pi/2+i*pi/5)*(.498 if i%2 else 1),
            y+r*rad*sin(pi/2+i*pi/5)*(.498 if i%2 else 1))for i in range(10)],col,z)
def transparent_top(g,profile,stations,tone):
 rows=[]
 for x,h,w in stations:
  p=np.asarray(profile).T;y=np.interp(x,p[0],p[1]);top=y+np.interp(x,p[0],p[3])
  rows.append([(x,top-.139,-w),(x,top+h*.606,-.713*w),(x,top+h,0),
               (x,top+h*.606,.713*w),(x,top-.139,w)])
 canopy(g,rows,rim=tone,color='pane:#284251')
def short(g):
 # The short silver display, visible through the gap under the large wing
 # in the School of Transportation photograph. Only this side has a legible number.
 c='#bac3c0';rim='#9eaaa9'
 p=[(-5.24,1.826,.491,.493),(-4.23,1.829,.577,.599),(-2.544,1.804,.707,.754),
    (.92,1.823,.795,.839),(2.83,1.814,.807,.836),(4.578,1.779,.734,.741),(5.163,1.762,.652,.638)]
 shell(g,p,c,24,lower='#a1aaa8')
 g.pipe((5.165,1.762,0),(5.217,1.762,0),.59,'#414849',24)
 g.box(5.223,1.76,0,.056,1.139,.055,rim)
 transparent_top(g,p,[(1.19,.014,.116),(1.94,.237,.352),(2.507,.35,.411),(3.129,.319,.37),(3.733,.021,.162)],c)
 aerofoil(g,[(.32,-2.32,1.17,1.646,.373),(2.04,-3.1,.158,1.683,.316),
   (4.772,-4.909,-3.029,1.599,.142),(5.553,-5.037,-3.88,1.629,.098)],c,'#9da8aa')
 plate(g,[(-5.201,2.004),(-3.588,2.172),(-2.642,2.423),(-4.943,4.297),(-5.763,4.299),
    (-5.306,2.586)],0,.112,c)
 aerofoil(g,[(0,-5.68,-3.67,3.265,.146),(2.158,-6.208,-5.451,3.483,.085)],'#c2c8c4')
 for t in (-1,1):
  wheel(g,-1.214,t*1.72,.331,(-1.451,1.549,t*1.47),shoe=True)
  g.pipe((-1.2,.428,t*1.73),(-.677,1.439,t*.88),.034,'#9ba19a',6)
  roundels(g,p,-2.343,1.822,t,.228)
 class Paint:
  def raw(self,v,f,col):g.raw([side(p,x,y,1,.02)for x,y,_ in v],f,col)
 td_signs.text(Paint(),'7501',[3.912,1.843,0],1.327,'#a33932','south')
 wheel(g,3.933,0,.27,(3.87,1.103,0),shoe=True)
def slender(g,large):
 # The airframes have separate traced plan contours. Silver tones, seams,
 # wheel pads and canopy frames are estimates from oblique photographs.
 r='#bdc8c7' if large else '#c6ccca'
 c='#dcdfd8' if large else '#cfd6d0'
 p=[(-6.13,1.78,.381,.412),(-4.668,1.787,.611,.597),(-3.794,1.774,.629,.631),
   (-1.327,1.751,.696,.777),(.831,1.765,.667,.727),(2.48,1.75,.635,.681),
   (4.046,1.737,.586,.622),(5.721,1.721,.439,.446)]
 if not large:p=[(x*.965,y+.048,w*.94,h*.951)for x,y,w,h in p]
 shell(g,p,c,20,lower=r)
 x0,y0,w,h=p[-1]
 g.pipe((x0+.004,y0,0),(x0+.027,y0,0),w*.91,'#38484c',20)
 g.orb(x0+.029,y0,0,.158,.226,.229,'skin:#56615f',15,6)
 if large:
  glass=[(1.15,.031,.121),(1.946,.286,.341),(2.701,.34,.378),(3.14,.307,.352),(3.73,.006,.18)]
  top=[(.17,-3.564,2.278,1.826,.277),(2.393,-3.479,-.058,1.831,.201),
       (3.544,-3.324,-2.406,1.886,.119),(3.735,-3.285,-2.862,1.921,.077)]
  fin=[(-5.735,2.039),(-5.831,4.151),(-5.21,4.113),(-2.736,2.52),(-.323,2.331),(-.598,2.07)]
  tail=[(.04,-6.121,-3.624,2.089,.173),(2.124,-6.386,-5.644,2.303,.088)]
 else:
  glass=[(.927,.019,.137),(1.924,.299,.386),(2.614,.354,.391),(3.253,.034,.139)]
  top=[(.17,-3.315,2.811,1.784,.26),(3.502,-3.452,-2.894,1.777,.106),(3.63,-3.429,-3.132,1.785,.074)]
  fin=[(-5.146,2.067),(-5.801,4.054),(-5.349,4.061),(-3.005,2.601),(-1.197,2.469),(-1.168,2.168)]
  tail=[(.121,-5.831,-3.845,1.851,.174),(2.097,-6.104,-5.669,1.881,.083)]
 transparent_top(g,p,glass,r)
 aerofoil(g,top,c,r);aerofoil(g,tail,r)
 plate(g,fin,0,.116,c)
 for d in (-1,1):
  wheel(g,-.94,d*1.237,.316,(-1.103,1.718,d*1.214),col='#566d69',shoe=True)
  g.pipe((-.94,.414,d*1.237),(-.132,1.477,d*.584),.038,'#78807a',5)
  for x in (-3.91,-1.83,.72):
   u=np.asarray(p).T;y=np.interp(x,u[0],u[1]);h=np.interp(x,u[0],u[3])
   q=[side(p,x,y+v*h,d,.016)for v in np.linspace(-.91,.91,13)]
   for a,b in zip(q,q[1:]):g.pipe(a,b,.008,'#828f90',4)
  g.pipe(side(p,1.413,2.017,d,.029),side(p,3.66,1.996,d,.045),.013,'#7c8988',4)
 wheel(g,3.519,0,.243,(3.26,1.245,0),col='#546d68',shoe=True)
def vitrine(s):
 # This is a sheltered museum display. The volume inside is a solid,
 # simplified visual form. Only the enclosure and top frame are resolved.
 g=s.static;g.begin('Museum | octagonal orange display frame and curved glass')
 X=264.57;Z=49.33
 def p(r,a,y):return (X+cos(a)*r,y,Z+sin(a)*r)
 def rail(r,y,w,color,n,start=0):
  for j in range(n):
   a=start+j*pi*2/n; b=a+pi*2/n
   g.pipe(p(r,a,y),p(r,b,y),w,color,6)
 g.post(X,Z,-.063,.160,3.247,'#6f5147',56)
 # Parallel boards stop at the rim of the circular apron.
 disk=Point(X,Z).buffer(3.247,quad_segs=16)
 for i in range(43):
  z=Z+(i-21)*.152
  part=disk.intersection(rect(X-3.256,z-.073,X+3.256,z+.073))
  g.poly(part,.171,('#986f60','#997464','#aa806a','#96705b')[i%4],.017)
 g.post(X,Z,.16,.278,1.341,'#433c35',54)
 g.post(X,Z,.27,.344,.634,'#4f5358',28)
 # Dark faceted solid, bounded by a tan painted holder.
 for j,(y,h,r,c) in enumerate([(.314,.603,.502,'#645f55'),(.569,.856,.628,'#696b66'),
    (.789,1.132,.547,'#7c8079'),(1.086,1.51,.374,'#595b57'),(1.46,1.917,.348,'#898b7b'),
    (1.858,2.098,.641,'#4f5652'),(2.05,2.234,.6,'#888473')]):
  g.post(X,Z,y,h,r,'skin:'+c,18)
 for i in range(8):
  a=(i+.5)*pi/4
  g.pipe(p(.604,a,2.218),p(1.461,a,3.569),.028,'#d78e28',6)
  g.pipe(p(.622,a,2.024),p(.713,a,2.077),.061,'#4d4c45',7)
  if i%2==0:
   g.pipe(p(.648,a,2.09),p(.659,a,1.72),.089,'#696b68',7)
   g.pipe(p(.661,a,1.752),p(.687,a,1.628),.109,'#454b4b',8)
 for y,r,tone in [(2.242,.667,'#ba6c17'),(2.301,.604,'#db9325'),(3.569,1.461,'#e39b2e')]:
  rail(r,y,.026,tone,8,pi/8)
 for i in range(64):
  a=i*pi/32;b=a+pi/32
  g.quad(p(1.322,a,.277),p(1.322,b,.277),p(1.322,b,1.644),p(1.322,a,1.644),'caseglass:#9bc2bf')
  if i%8==2:g.pipe(p(1.322,a,.276),p(1.322,a,1.651),.006,'#91a7a5',5)
 rail(1.32,1.647,.007,'#91a8a7',48)
 # The small placard faces the northern walk. No invented plate text.
 g.box(X,.616,Z-1.121,.423,.502,.028,'#bdc7c6')
 g.box(X,.787,Z-1.14,.331,.039,.008,'#8098a6')
 for i in range(6):g.box(X-.021*(i%2),.704-i*.049,Z-1.139,.338-.034*(i%2),.012,.01,'#8c918c')
def build(s):
 if s.key!='shahe':return []
 replace(s)
 for k,fn in [(8,lambda g:slender(g,True)),(9,lambda g:slender(g,False)),(11,short)]:exhibit(s,k,fn,.087)
 vitrine(s)
 s.notes.append(dict(section='Museum | southern lawn',source='evidence/observed-exhibits.json',
                      archivedGroups={str(k):n for k,(_,n,_) in CASES.items()}))
 shots=[
  (8,'南排长机身展机','long',orient(8,[.08,1.818,0]),orient(8,[9,6.44,12.43]),42,'aerial',
   '西侧两架银色展机朝向不同。靠西的一架更长，隔着弯路可以看到机身和高出的垂尾。机型与展位的逐一对应尚待现场铭牌核对。'),
  (9,'南排的三角翼','delta',orient(9,[.08,1.818,0]),orient(9,[4.518,9.016,11.452]),43,'aerial',
   '靠近直翼展机的一架机头偏向东北。从斜前方能分清翼面的三角形轮廓和靠后的尾面。机身细节按远景估计。'),
  (10,'高置直翼与舷窗','wing',orient(10,[.281,1.551,.113]),orient(10,[10.566,2.018,7.819]),41,'garden',
   '在两架银色展机之间，一架浅色小飞机大致朝北。机翼较直，舷窗下有红色细线。外形按远景估计。'),
  (11,'树影下的银色短机身','small',orient(11,[.47,1.791,.24]),orient(11,[9.641,2.035,9.663]),39,'north',
   '从轰六侧面望向球场，短机身展机上可见红色数字。按地面照片与航片中的相对位置推定为这一架，现场展签待核。'),
  (13,'展区西北角','stand',[256.82,1.452,57.32],[255.331,7.53,69.174],55,'display',
   '从草坪上方能看到橄榄色卧式展品和两个矮支架。更靠北的圆形木台上有一圈弧形玻璃。'),
  (14,'圆形木台与玻璃围挡','case',[264.575,1.762,49.35],[266.131,1.903,42.839],42,'glass',
   '圆台上是分段弧形玻璃，橙黄色的八边形展架向外展开。下方留着小展板，罩内只表现展品轮廓。')
 ]
 return [dict(id='SH-AIR%02d'%i,title=t,code='refine-obs-park-'+k,target=at,eye=eye,fov=f,aspect=1.378,
              url=SRC[key]['url'],sourceTitle=SRC[key]['title'],description=note)
         for i,t,k,at,eye,f,key,note in shots]
def catalog(byid,add,ref,pose):
 for i,(shortname,top,desc)in {
  8:('长机身展机',5.75,'南排最西侧，浅色长机身、斜收的机翼与高垂尾。'),
  9:('南排三角翼',4.841,'南排偏西的银色展机，三角形翼面前缘和机身方向均参考俯拍图。'),
  11:('银色短机身',3.785,'机身较短，机头较圆，北面有一组红色编号。编号与展位的对应是照片推定。'),
  13:('东风二号',2.369,'深橄榄色的卧式展品放在两组低支架上，位于室外展区的西北角。'),
  14:('发动机圆台',3.6,'木板铺成的圆台外侧有玻璃围挡。展品上方是橙黄色的八边形架。')}.items():
  b=byid['SH-AIR%02d'%i];b.update(top=top,facade=desc,geometryUpdated=i!=13)
  b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),shortname]))
  if i in (8,9,11):
   b['limits']='展位按航片和展区前后关系估计。照片能辨认外轮廓，机型与具体展位的对应未获展签确认。'
   x,z,_,k=SITES[i-1];w=1.39 if i==8 else 1.31
   shell=[orient(i,[a,0,b0])[::2]for a,b0 in [(-5.9,-w),(5.34,-w),(5.34,w),(-5.9,w)]]
   b['foot']=[dict(shell=shell)]
   b['bounds']=list(Polygon(shell).bounds);b['area']=Polygon(shell).area
   b['target']=[x,round(.458*top,3),z]
  if i==13:
   b['limits']='北航报道确认展区有东风二号。此处展位按俯拍和地面照片推定，未能读到现场展签。'
  if i==14:b['limits']='外部玻璃和展架参照 2021 年实拍，展品为简化外观。局部改动与展板内容不详。'
  for k in ({8:['news','eight'],9:['news','seven'],11:['small','north'],13:['display'],14:['second']}[i]):
   q=SRC[k];code='MUSE.'+k.upper()
   ref(code,q['title'],q['url'],q['observation'],q['date'])
   if code not in b['sourceIds']:b['sourceIds'].append(code)
