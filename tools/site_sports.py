"""Three distinct recreation grounds. Local X crosses the court, Z runs goal to goal."""
from sitekit import *
WHITE='#fbf8ec';NET='#315750';RUST='#ca7653'
def hoop(g,end,existing=False):
 # Braced backstop, regulation-height rim, open net and backboard target.
 def box(x,y,z,l,h,w,col):g.box(x,y,z*end,l,h,w,col)
 def bar(a,b,r,c,n=7):g.pipe([a[0],a[1],end*a[2]],[b[0],b[1],end*b[2]],r,c,n)
 col='#155e55';dark='#143d3d';rim='#ec5c29'
 b=12.8
 if not existing:
  box(0,.081,14.36,.69,.162,.53,'#83878a')
  box(0,1.6,14.36,.17,3.05,.17,col)
  box(0,.85,14.36,.29,1.38,.282,dark)
  box(0,3.269,b,1.81,1.07,.071,'cover:#acc8cc')
  for dx in (-.89,.89):box(dx,3.269,b,.045,1.12,.094,WHITE)
  for y in (2.731,3.81):box(0,y,b,1.83,.049,.095,WHITE)
  box(0,2.71,b,1.86,.107,.124,dark)
 for x in (-.59,.59):
  bar((0,3.07,13.6 if existing else 14.36),(x,3.51,12.867),.043,col)
  bar((0,2.42,13.6 if existing else 14.36),(x,2.84,12.855),.051,col)
 box(0,3.063,13.28 if existing else 13.62,.15,.135,.86 if existing else 1.58,col)
 if not existing:bar((0,1.745,14.32),(0,3.015,13.09),.071,col)
 for x in (-.291,.291):box(x,3.271,b-.081,.039,.44,.012,dark if existing else WHITE)
 for y in (3.049,3.486):box(0,y,b-.081,.627,.043,.012,dark if existing else WHITE)
 box(0,3.019,12.626,.176,.095,.194,rim)
 def pt(t,h=0,r=.233):return [r*math.cos(t),3.05-h,12.32+r*math.sin(t)]
 for j in range(20):
  t=j*pi/10;bar(pt(t),pt(t+pi/10),.0155,rim,5)
  if not j%2:
   for s in (-1,1):bar(pt(t),pt(t+s*.49,.407,.151),.0068,WHITE,4)
 for t in np.arange(10)*pi/5:bar(pt(t,.398,.149),pt(t+pi/5,.398,.149),.006,WHITE,4)
def basketball(g,width,length,paint,body,existing=False):
 # A rectangular apron stays clear of the adjacent courts.
 r=width/2;h=length/2;w=.085
 if not existing:
  g.flat(0,0,width,length,.004,body);g.border(0,0,width,length,.021,w,WHITE);g.flat(0,0,width-.08,w,.022,WHITE)
 g.disk(0,0,1.775,.007,paint)
 if not existing:g.arc(0,0,1.8,.016,w,WHITE,n=40)
 for end in [-1,1]:
  g.flat(0,end*(h-2.9),4.782,5.78,.006,paint)
  if not existing:g.border(0,end*(h-2.9),4.8,5.8,.019,w,WHITE)
  free=end*(h-5.8)
  a=pi if end==1 else 0
  g.arc(0,free,1.8,.024,w,WHITE,a,a+pi,20)
  for k in range(7):g.arc(0,free,1.8,.025,w,WHITE,a+pi+k*pi/7,a+pi+(k+.52)*pi/7,3)
  for k in (-1,1):
   for t in [1.74,2.55,3.52,4.41]:g.flat(k*2.49,end*(h-t),.18,.064,.017,WHITE)
  radius=min(6.75,r-.32);side=r-.795
  delta=(radius**2-side**2)**.5;phi=math.acos(side/radius)
  g.arc(0,end*12.32,radius,.023,w,WHITE,a+phi,a+pi-phi,39)
  for k in (-1,1):g.flat(k*side,end*((h+12.32-delta)/2),w,h-12.32+delta,.024,WHITE)
  g.arc(0,end*12.32,1.235,.026,.068,WHITE,a,a+pi,18)
  hoop(g,end,existing)
def racket(g,width,length,body,volley=False,existing=False,strip=None):
 r=width/2;h=length/2
 if not existing:
  g.flat(0,0,width,length,.004,body)
  if strip:g.flat(0,0,width-.026,6,.008,strip)
  g.border(0,0,width,length,.016,.083,WHITE)
 if volley:
  if not existing:g.flat(0,0,width,.071,.018,WHITE)
  for end in [-1,1]:g.flat(0,3*end,width-.06,.072,.024,WHITE)
 elif not existing:
  g.border(0,0,8.23,length-.06,.019,.079,WHITE)
  for end in [-1,1]:g.flat(0,6.4*end,8.23,.073,.022,WHITE)
  g.flat(0,0,.082,12.82,.018,WHITE)
  for end in [-1,1]:g.flat(0,(h-.16)*end,.07,.32,.016,WHITE)
 h0=2.434 if volley else 1.07
 if existing:
  for y in np.arange(h0-.955,h0-.052,.121):g.box(0,y,.013,width+1.46,.012,.010,'#394e51')
 else:
  for s in [-1,1]:
   g.post((r+.82)*s,0,0,h0+.124,.066,NET,8)
   g.post((r+.82)*s,0,0,.22,.093,'#798a8b')
  g.mesh(-r-.79,0,r+.79,0,h0-.965,h0-.021);g.box(0,h0,0,width+1.67,.059,.034,WHITE)
  g.box(0,h0-.96,0,width+1.61,.033,.023,WHITE)
 if volley:
  for s in [-1,1]:
   for j in range(7):g.post(s*r,.011,h0-.25+.153*j,h0-.25+.153*(j+1),.016,'#d84b37' if j%2 else WHITE,5)
 else:g.box(0,.5,0,.058,1.001,.064,WHITE)
def goal(g,half,gw,h,depth,side,existing):
 # Net returns include roof and back; leave the mouth open.
 z=half*side;b=z+depth*side
 for s in [-1,1]:
  x=gw*.5*s
  if not existing:g.post(x,z,.0,h,.065,WHITE,8)
  g.pipe((x,h,z),(x,h,b),.037,WHITE);g.pipe((x,h,b),(x,.035,b),.035,WHITE)
  g.pipe((x,.04,z),(x,.04,b),.036,WHITE)
  g.mesh(x,z,x,b,.04,h)
 if not existing:g.pipe((-gw*.5,h,z),(gw*.5,h,z),.06,WHITE)
 g.mesh(-gw*.5,b,gw*.5,b,.037,h)
 g.box(0,h,b,gw,.056,.063,WHITE)
 for x in np.arange(-gw/2+.16,gw/2,.303):g.box(x,h,(z+b)/2,.011,.015,depth,WHITE)
 for z0 in np.arange(.11,depth,.22):g.box(0,h,z+z0*side,gw,.015,.011,WHITE)
def football(g,width,length,small=False,existing=False,existingSmall=False):
 half=length/2;wid=width/2;col='#f8f5e4';w=.126 if not small else .097
 if not existing:
  bands=18 if not small else 10
  for i in range(bands):
   g.flat(0,(i+.5-bands/2)*length/bands,width,length/bands,.013,'#538450' if i%2 else '#4d7e47')
  g.border(0,0,width,length,.025,w,col);g.flat(0,0,width,w,.023,col)
  g.arc(0,0,4.5 if small else 9.15,.021,w,col,n=58);g.disk(0,0,w*2,.026,col,12)
 for s in [-1,1]:
  if not existing:
   for i,(a,b) in enumerate([(40.32,16.5),(18.32,5.5)] if not small else [(min(width*.62,17),6.1),(min(width*.31,9),2.2)]):
    g.flat(0,s*(half-b),a,w,.022+i*.002,col)
    for side in [-1,1]:g.flat(side*a/2,s*(half-b/2),w,b,.021,col)
   sign=pi if s==1 else 0
   g.arc(0,s*(half-(4 if small else 11)),4 if small else 9.15,.026,w,col,sign+.661,sign+pi-.661,23)
   g.disk(0,s*(half-(4 if small else 11)),.155,.026,col,12)
   for k in (-1,1):
    a={(1,1):pi,(-1,1):1.5*pi,(1,-1):.5*pi,(-1,-1):0}[k,s]
    g.arc(wid*k,s*half,.87,.024,w,col,a,a+pi/2,12)
    if not small:
     g.post(wid*k,s*half,.02,1.62,.023,WHITE,6)
     g.raw([[wid*k,1.62,s*half],[wid*k,1.30,s*half],[wid*k+.443,1.433,s*half+.078]],[[0,1,2]],'#e29934')
  goal(g,half,3.43 if small else 7.32,2.06 if small else 2.44,1.03 if small else (1.15 if existingSmall else 1.81),s,existing)
def fence(g,a,b,y,high=3.68,gap=False,spacing=3.34):
 d=np.subtract(b,a);length=np.linalg.norm(d);u=d/length;c='#31655b'
 n=max(1,round(length/spacing));pts=[a+d*t for t in np.linspace(0,1,n+1)]
 for x,z in pts[:-1]:
  g.post(x,z,y-.1,y+high,.049,c,6);g.box(x,y+.12,z,.165,.24,.165,'#8d948b')
 slices=[(a,b)]
 if gap:
  mid=(np.asarray(a)+b)*.5
  left=mid-1.28*u;right=mid+1.28*u;slices=[(a,left),(right,b)]
  for x,z in [left,right]:g.post(x,z,y,y+high,.09,c)
  g.beam((left[0],y+high,left[1]),(right[0],y+high,right[1]),.075,.085,c)
 for (x,z),(X,Z) in slices:
  g.mesh(x,z,X,Z,y+.079,y+high-.022)
  for h in [.087,high]:g.beam((x,y+h,z),(X,y+h,Z),.06,.066,c)
def frame_group(g,b,y,h=3.72):
 x,z,X,Z=b;pts=[(x,z),(X,z),(X,Z),(x,Z)]
 for i in range(4):fence(g,pts[i],pts[(i+1)%4],y,h,i==0 or i==2)
def tower(g):
 steel='#8c969c';dark='#465255'
 g.post(0,0,0,1.11,.209,steel,8);g.post(0,0,1.11,12.56,.104,steel,8)
 for y in (11.29,12.05):
  g.box(0,y,0,2.81,.074,.151,steel)
  for x in np.linspace(-1.02,1.02,4):
   g.box(x,y+.214,.026,.535,.407,.186,dark)
   g.beam((x-.229,y+.181,.108),(x+.229,y+.181,.108),.053,.313,'#f2f1da')
   g.box(x,y+.215,.137,.452,.31,.027,'#ebeedd')
def runway(g,straight,r,shade,existing=False):
 half=straight*.5;outer=r+1.22*8
 if not existing:
  for s in (-1,1):
   g.flat(s*(r+4.88),0,9.76,straight,0,shade)
   a=0 if s==1 else pi
   g.arc(0,s*half,r+4.88,0,9.76,shade,a,a+pi,90)
   for ix in range(9):
    g.flat(s*(r+ix*1.22),0,.081,straight,.021,WHITE)
    g.arc(0,s*half,r+ix*1.22,.021,.081,WHITE,a,a+pi,90)
 # Fill the two infield ends, with alternate jump runway and pits.
 for s in (-1,1):
  a=0 if s==1 else pi
  g.arc(0,s*half,r*.5,-.009,r-.012,shade,a,a+pi,82)
  g.flat(0,s*(half-.47),r*2,.95,-.012,'#4e7d43')
  g.flat(0,s*(half+23),24.2,2.75,.012,'#b59172' if shade[1]=='b' else '#6897ab')
  for z in [-1.2,1.2]:g.flat(0,s*(half+23)+z,24.2,.088,.021,WHITE)
  g.flat(14.86,s*(half+23),5.65,2.66,.019,'#dfc99f')
 for i in range(8):
  x=-r-1.22*(i+.5)
  z=half-7
  g.flat(x,z,1.194,.172,.065,WHITE)
  g.flat(x-1.22,-half+5+i*3.72,.093,.79,.067,'#e0b338')
  # Track numerals are horizontal outlines and face athletes on the home straight.
  class Ground:
   def raw(self,v,f,col):
    v=np.array(v,dtype='d');v[:,[1,2]]=v[:,[2,1]];v[:,1]=.074
    v[:,2]=z+1.27-v[:,2]*1.16;v[:,0]=x+v[:,0]
    g.raw(v,f,col)
  td_signs.text(Ground(),str(i+1),(0,0,0),.559 if i else .314,WHITE,'south')
  for u in [-1,1]:
   for p in [-24,0,24]:g.flat(-x*u,p,1.07,.089,.069,WHITE)
   for p in [-11.,11.]:
    X=u*(r+(i+.5)*1.22)
    g.raw([(X-.21,.071,p),(X+.21,.071,p),(X,.071,p+.41)],[[0,1,2]],'#dba538')
 for side in [-1,1]:
  g.flat(side*(outer+.33),0,.34,straight,.041,'#7c8989')
  for t in np.arange(-half+.43,half,.77):g.flat(side*(outer+.33),t,.36,.066,.047,'#bec9c7')
def clean(s):
 if s.key=='xueyuan':
  s.edit({4,14,15},lambda m,t,lo,hi,c:boxmask(c,[-46.2,39.7,58.2,223])&(hi[:,1]<4.2)&(lo[:,0]>-47.5)&(hi[:,0]<59.3),'court-grid')
  s.edit({15},lambda m,t,lo,hi,c:boxmask(c,[-147,77,-76,189])&(hi[:,1]<3.2)&(lo[:,0]>-149)&(hi[:,0]<-74)&(hi[:,2]<190)&(lo[:,2]>76),'pitch-lines')
 if s.key=='shahe':
  def old(i,t,l,h,c):
   east=boxmask(c,[222,125,470,232])&(l[:,2]>126)&(l[:,0]>220)&(h[:,0]<472)&(h[:,2]<234)
   west=boxmask(c,[-140,-357,-16,-268])&(l[:,0]>-143)&(h[:,0]<-14)&(l[:,2]>-361)&(h[:,2]<-266)
   if i==18:return boxmask(c,[333,202,473,380])
   if i==19:return boxmask(c,[343,201,481,380])|west
   if i==3:
    u=c[:,0]-408;v=c[:,2]-291.55
    oldtrack=(abs(u*.975+v*.221)<46.3)&(abs(v*.975-u*.221)<83)&(h[:,1]<=2.6)
    return oldtrack|((east|west)&(h[:,1]<4.15)&~((h[:,1]<.16)&(h[:,1]>.09)&(h[:,0]-l[:,0]>70)))
   return (east|west)&(h[:,1]<4.7)
  s.edit({3,12,18,19,20,21,31,32},old,'old-sports')
def build(s):
 key=s.key;d=s.srcMeta;g=s.static
 clean(s);g.begin('sports-grounds')
 if key=='xueyuan':
  groups=[dict(id={'basketball':'basket','volleyball':'volley','footballSmall':'soccer','tennis':'tennis'}[r['type']],rect=r['bounds'],size=(r['sizeXZ'][::-1] if r['axis']=='EW' else r['sizeXZ']),base=r['colorInner'],paint=r['colorOuter'],centers=r['centers'])for r in d['sports']['courts']]
  track=(-111.6,133.2,90,37,60,100,.075,0,True,'#6297b3')
  g.tile([-46.55,40,57.68,222.62],.035,'#afac96')
  towers=[(8.1,z)for z in (47,100,148,207)]+[(57.9,z)for z in (66,124,179,214)]
 elif key=='shahe':
  groups=d['courts'];track=(412.65,282.4,84.39,36.5,67.3,104.9,.128,math.radians(12.77),False,'#b8644e')
  towers=[(x,z) for x in [229,306.69,378.31]for z in [134,181.5]]+[(230,226),(305.3,226),(465,175),(466,136),(-55.8,-338),(-19.41,-332),(-19.55,-275),(-92.6,-305)]
 else:
  groups=[dict(id='hz-'+k,centers=v['centers'],size=v.get('inside',v.get('grass')),rect=None,base='#547fab') for k,v in d['sports']['north'].items() if isinstance(v,dict) and 'centers'in v]
  track=(-239.143,349.159,84,34.5,63,103,.075,0,True,'#ba624e')
  towers=[]
 for obj in groups:
  ident=obj['id'];hz=key=='hangzhou';width,length=obj['size'];b=obj.get('rect')
  color=obj['base'];pts=obj['centers'];yaw=0;label=''
  y=.205 if key=='xueyuan' else .234
  if 'basket' in ident:
   label='basketball';fill='#ca704d' if key=='shahe' else ('#4a82b7' if hz else obj['paint'])
   if hz:y=.284
   s.kit(ident,lambda a:basketball(a,width,length,fill,color,hz))
  elif 'tennis' in ident or 'volley' in ident:
   volley='volley' in ident;label='volleyball' if volley else 'tennis'
   if hz:y=.291
   inside=('#edbc68' if ident=='east-volley' else '#435b94' if volley else '#436f9d') if key=='shahe' else color
   s.kit(ident,lambda a:racket(a,width,length,inside,volley,hz,'#d98982' if ident=='east-volley' else None))
  else:
   label='soccer'
   if hz:y=.292
   else:yaw=pi/2
   assert width<length
   s.kit(ident,lambda a:football(a,width,57 if hz else length,not hz,hz,hz))
  for x,z in pts:
   s.place(ident,x,y,z,yaw)
   s.field.append([ident,x,z,width,length])
   if hz:s.protect(rect(x-width*.5-.22,z-length*.5-.21,x+width*.5+.22,z+length*.5+.21),ident)
  if b:
   apron=obj['paint'] if key=='xueyuan' else color
   areas=[b]
   if ident=='west-basket':areas=[[-89.5,-335,-20,-303.98],[-55.78,-303.98,-20,-271.7]]
   if ident=='east-basket':areas=[[229.3,132.8,305.45,227.3]]
   if ident=='east-tennis':areas=[[379.8,134,463.1,175.5]]
   for v in areas:
    g.tile(v,y-.009,apron);s.protect(rect(*v),ident,.43)
    if ident!='west-basket':frame_group(g,v,y,4.11 if label in ['tennis','soccer'] else 3.42)
   if ident=='west-basket':
    for a0,a1 in zip([(-89.5,-335),(-20,-335),(-20,-271.7),(-55.78,-271.7),(-55.78,-303.98),(-89.5,-303.98)],[(-20,-335),(-20,-271.7),(-55.78,-271.7),(-55.78,-303.98),(-89.5,-303.98),(-89.5,-335)]):fence(g,a0,a1,y,3.44,a0[0]==a1[0])
   if label=='soccer' and len(pts)>1:
    for (x,z),(X,Z)in zip(pts,pts[1:]):
     if abs(X-x)<3:fence(g,(b[0],(z+Z)/2),(b[2],(z+Z)/2),y,3.61,True)
     else:fence(g,((x+X)/2,b[1]),((x+X)/2,b[3]),y,3.61,True)
 if towers:
  s.kit('Court lights',tower)
  for x,z in towers:s.place('Court lights',x,.055,z,0 if z<100 else pi)
 if key=='shahe':
  g.begin('training-area');poly=Polygon(d['training']['shell'])
  g.poly(poly,.158,'#899b81',.224);s.protect(poly,'training-area',.16)
  for x in (336,342,348,354):
   for z in (196,204,212,220):
    if not poly.contains(rect(x-1.86,z-1.9,x+1.86,z+1.9)):continue
    g.flat(x,z,3.6,3.68,.164,'#9aa597')
    for u in [-1.05,1.05]:g.post(x+u,z,.14,2.543,.054,'#347e94')
    g.pipe([x-1.09,2.47,z],[x+1.09,2.47,z],.04,'#dde3dc')
    if z!=204:
     for p in range(7):g.pipe([x-1.09,.383+p*.284,z],[x+1.09,.383+p*.284,z],.032,'#ccd9da')
 x,z,straight,r,ww,ll,yy,ang,old,shade=track
 s.kit('Athletics',lambda a:runway(a,straight,r,shade,old));s.place('Athletics',x,yy,z,ang)
 if key!='hangzhou':
  def game(a):
   a.flat(0,0,r*2,straight,.008,'#427647')
   a.flat(0,0,ww+1.68,ll+1.64,.011,'#568a44')
   football(a,ww,ll)
  s.kit('Central turf',game);s.place('Central turf',x,yy+.041,z,ang)
 else:
  s.kit('Stadium goals',lambda a:football(a,ww,ll,False,True));s.place('Stadium goals',-239.1,.291,349.2)
 P=LineString([(x+s*math.sin(ang)*straight/2,z-s*math.cos(ang)*straight/2)for s in (-1,1)]).buffer(r+10.42)
 s.protect(P,'athletics');s.field.append(['pitch',x,z,ww,ll])
 if key=='shahe':
  s.kit('Stadium floodlights',tower)
  for u,v in [(-51,-35),(-51,36),(51,-40),(51,33)]:
   s.place('Stadium floodlights',x+u*cos(ang)-v*sin(ang),.02,z+u*sin(ang)+v*cos(ang),ang+pi/2*(1 if u>0 else -1),1.48)
