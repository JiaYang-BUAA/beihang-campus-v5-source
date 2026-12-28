"""Photo and plan registration for Siyuan, on the north edge of Green Garden.
The map indicates the north door. Corner lettering orientation and heights are
inferred, with the south return treated as an approximation."""
from sitekit import *
from site_dining import Face
from site_entrance_paths import tile,bed
from site_southwest import wall
PAPER='https://news.buaa.edu.cn/info/1009/60241.htm'
PORCH='https://ltx.buaa.edu.cn/info/1027/11615.htm'
# Relative steps from the campus plan, the west arc from a registered aerial.
WEST=-234.318;R=10.86;CX=WEST+R;CZ=-345.163
BLOCKS=[(-234.318,-345.163,-212.598,-326.32),(-212.608,-345.301,-205.837,-337.673),
        (-205.851,-352.704,-154.948,-333.782),(-179.962,-333.832,-154.948,-326.334),
        (-186.49,-329.62,-179.95,-326.334)]
def outline():
 q=sh.union_all([rect(*a)for a in BLOCKS]+[Polygon([(CX+R*cos(t),CZ-8.122*sin(t))for t in np.linspace(0.,pi,25)])])
 return [[round(x,3),round(z,3)]for x,z in list(q.exterior.coords)[:-1]]
def build(s):
 if s.key!='xueyuan':return []
 def clear(m,t,l,h,c):return (l[:,0]>-233.15)&(h[:,0]<-158.)&(l[:,2]>-358.75)&(h[:,2]<-323.05)&(l[:,1]>-.05)
 s.edit({59},clear,'PT107 | remove road overlap and align multi-wing plan')
 from site_academic import opening,high_light,sheets
 g=s.static;g.begin('PT107 | northern porch and upper return')
 wall(g,BLOCKS[0],10.74,'#bcbdb3','#b4b5ac')
 wall(g,BLOCKS[1],9.001,'#b0bab5','#a3aaa8')
 wall(g,BLOCKS[2],12.098,'#c8c8bd','#b7b8ae')
 wall(g,BLOCKS[3],11.979,'#c7c7bc','#aeb4ac')
 wall(g,BLOCKS[4],10.662,'#c2c3bc','#a4aba4')
 rim=[(CX+R*cos(t),CZ-8.122*sin(t)) for t in np.linspace(0.,pi,25)]
 g.poly(Polygon(rim),10.435,'#aeb4ad',10.343)
 # A raised rim follows the recessed semicircular roof at the west end.
 for i,(a,b)in enumerate(zip(rim,rim[1:])):
  def p(x,y,r):return [CX+(x[0]-CX)*r,y,CZ+(x[1]-CZ)*r]
  for h in (.48,3.708,6.881,10.267,10.677):
   g.beam(p(a,h,1.015),p(b,h,1.015),.22,.239,'#cbd0c9')
  g.beam(p(a,.624,1.018),p(a,10.712,1.018),.152,.166,'#a0aba9')
  if i not in (0,1,22,23):
   for h in (1.22,4.41,7.559):
    g.quad(p(a,h,1.009),p(a,h+1.919,1.009),p(b,h+1.919,1.009),p(b,h,1.009),'pane:#486273')
  g.quad(p(a,10.145,1.008),p(a,10.743,1.008),p(b,10.743,1.008),p(b,10.145,1.008),'#c0c3bd')
 q=Face(g,CX,-326.32,'south')
 for u in np.arange(-8.874,9.224,3.508):
  for y in (2.117,5.241,8.393):opening(q,u,y,2.125,1.636)
 q=Face(g,WEST,-335.68,'west')
 for u in (-6.37,-2.188,2.16,6.376):
  for y in (2.073,5.199,8.322):opening(q,u,y,2.456,1.743)
 for sign in (1,-1):
  q=Face(g,-209.178,-337.685 if sign>0 else -345.319,'south' if sign>0 else 'north')
  for y in (1.944,4.928,7.651):high_light(q,0,y,5.874,1.938,.099,5)
 g.begin('PT107 | inscribed light wall and exposed roof beams')
 f=Face(g,-180.469,-352.705,'north')
 for i in range(12):
  u=(i-5.5)*4.119
  for y in (2.189,6.143,9.937):
   if y<3 and abs(u+2.612)<4.039:continue
   opening(f,u,y,2.564,1.845,.079,'pane:#4c6169',3)
  f.box(u-1.762,6.11,.102,.317,11.769,.163,'#e1e0d6')
 f.box(.014,3.96,.184,51.093,.271,.346,'#b5b8b0')
 f.box(.014,11.704,.174,51.132,.593,.387,'#d1d3cd')
 # Entrance wall is forward of a recessed glazed double door, patterned
 # soffit and side returns; the approach stays outside the traffic lane.
 x=-177.813
 f=Face(g,x,-352.809,'north')
 f.box(0,1.993,.171,8.141,3.944,.277,'#5b6767')
 f.door(0,6.515,h=3.274,b=.465,d=.33,n=6,frame='#9babae',shade='pane:#354c59')
 f.box(0,3.868,1.138,9.055,.454,2.531,'#d4d5d0')
 for side in (-1,1):
  f.box(4.212*side,1.936,1.036,.53,3.738,2.283,'#c4c9c3')
  f.box(4.222*side,1.963,2.238,.672,3.819,.436,'#a8b3b2')
  f.box(4.235*side,.513,2.317,.735,.442,.531,'#858e8a')
  f.box(3.561*side,2.717,.629,.535,.273,.143,'#803a36')
 for v in (.781,1.472,2.158):
  for U in np.linspace(-3.341,3.341,6):
   g.post(x-U,-352.809-v,3.565,3.621,.127,'#e4dfc7',8)
 f.box(0,.331,1.436,8.968,.287,2.799,'#acaea5')
 for i in range(2):
  f.box(0,.259-.036*i,2.941+.233*i,9.05,.211-.059*i,.28,'#b2b3ac')
 # Slender eastern sign on a pale wall, blue lights down the corner.
 side=Face(g,-154.922,-339.511,'east')
 for xj in range(5):
  u=(xj-2)*3.862-2.135
  for k in (0,1,2):
   opening(side,u,2.04+k*3.862,2.543,1.83,.07,'pane:#526a71',3)
  if xj<4:
   side.box(u-1.75,4.305,.603,.47,8.508,1.337,'#c1c4b9')
   for y in (5.281,8.931):
    side.box(u-.778,y,.427,1.143,.639,.721,'#a3a8a4')
    for v in (-.162,.016,.164):side.box(u-.779,y+v,.8,1.107,.048,.037,'#77848a')
 side.box(8.995,6.138,.76,5.371,12.163,1.437,'#cacbc1')
 sheets(side,8.995,5.307,.28,12.048,1.496,1.782,1.976)
 side.box(12.243,6.09,.715,1.357,12.001,1.264,'#7f8f97')
 for t in range(8):
  side.box(12.233,1.217+1.398*t,1.384,1.141,1.324,.102,'pane:#3f647d')
  side.box(12.239,1.897+1.398*t,1.469,1.346,.068,.119,'#c5cdce')
 for k,ch in enumerate('思源楼'):
  side.label(ch,10.19,10.554-k*1.956,1.559,1.373,'#977638')
 side.box(-2.829,11.785,1.429,19.69,.645,.426,'#b4bcb8')
 for z in np.arange(-345.769,-327.037,2.145):
  g.box(-154.121,11.801,z,2.217,.332,.343,'#cccdc0')
 # Short curved translucent skylight recognizable above the east wing.
 for i in range(12):
  def arc(v,x):return (x,12.355+1.977*sin(v*pi/12),-342.291-3.181*cos(v*pi/12))
  a,b=arc(i,-174.621),arc(i,-159.787);c,d=arc(i+1,-159.787),arc(i+1,-174.621)
  g.quad(a,d,c,b,'#9caeae')
  for x in np.linspace(-174.642,-159.794,9):g.beam(arc(i,x),arc(i+1,x),.083,.102,'#b7bdba')
 for x in np.arange(-204.118,-155.113,3.519):
  f=Face(g,x,-326.334 if x>-179.962 else -333.782,'south')
  if -186.57<x<-179.92:continue
  for y in (2.073,6.035,9.878):opening(f,0,y,2.396,1.817)
 for z in [-344.236,-340.887,-337.427]:
  q=Face(g,-205.885,z,'west')
  for y in (5.465,9.89):opening(q,0,y,1.637,1.496)
 g.begin('PT107 | northern entry path and eastern garden path')
 tile(g,(-207.53,-355.808,-153.069,-352.679),.169,'#bfbeba',2.135,1.228)
 tile(g,(-154.969,-355.77,-148.644,-326.02),.145,'#b9b8a8',1.436,2.11)
 g.poly(rect(-236.486,-355.791,-207.523,-353.237),.155,'walk:#bab5a6',.292)
 g.poly(rect(-174.055,-326.325,-148.603,-323.148),.153,'walk:#b2b4a7',.292)
 for u in (-153.022,-150.197):g.flat(u,-340.54,.105,28.104,.163,'#8d9188')
 bed(s,(-153.212,-350.773,-152.327,-346.44))
 bed(s,(-153.144,-345.261,-152.212,-341.174))
 s.protect(Polygon(outline()).buffer(.382),'Siyuan revised footprint')
 s.protect(rect(-209.612,-355.878,-149.037,-352.191),'Siyuan north')
 s.protect(rect(-155.011,-355.641,-148.55,-323.179),'Siyuan side')
 return [
 dict(id='PT107',code='refine-siyuan-corner',title='思源楼转角',target=[-156.234,6.228,-342.163],eye=[-142.424,3.153,-360.723],fov=55,
      description='浅色转角墙上竖排楼名，蓝玻璃自上而下连成一列。侧边可见伸出的横梁与矮绿篱，朝向由照片与图面关系推定。',
      url=PAPER,sourceTitle='北航 · 思源楼晨光照片'),
 dict(id='PT107',code='refine-siyuan-entrance',title='思源楼北侧门廊',target=[-177.853,3.204,-353.583],eye=[-177.264,2.484,-363.119],fov=48,
      description='玻璃门退入浅色门廊，顶棚下有多排圆灯。门位采用公开地图北侧标记，门厅尺寸按照片估计。',url=PORCH)]
