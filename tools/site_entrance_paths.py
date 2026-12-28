"""Link teaching entrances to their immediate paved forecourts.

Dimensions are fitted in the V5 frame. Differences between archive and campus
photography are described in evidence/site-extra.json.
"""
from sitekit import *

def tile(g,b,h,col='#bebdb1',p=1.79,q=1.33):
 x,z,X,Z=b
 g.poly(rect(*b),h,'tile:'+col,.373)
 for u in np.arange(x+p,X-.056,p):
  g.flat(u,(z+Z)*.5,.021,Z-z,h+.004,'#999f98')
 for v in np.arange(z+q,Z-.031,q):
  g.flat((x+X)*.5,v,X-x,.026,h+.006,'#9ea29d')

def bed(s,b):
 g=s.static
 x,z,X,Z=b
 g.poly(rect(*b).buffer(.143,quad_segs=4),.334,'#a4a098',.312)
 g.poly(rect(*b).buffer(.032,quad_segs=3),.362,'#655950',.089)
 # Reuse the shared branching plant prototype. Small offsets break the
 # regular grid of flat caps without moving planting outside the curb.
 for u in np.linspace(x+.32,X-.32,max(1,round((X-x)/.715))):
  for v in np.linspace(z+.31,Z-.31,max(1,round((Z-z)/.671))):
   a=17*u+22*v
   s.place('Privet',u+.056*sin(a),.344,v+.057*cos(a),a,1.101+.128*sin(2.4*a))

def clinic(s):
 # Earlier V4 spacing put the entire 407 shelter 0.28 m in front of the
 # entrance stairs. The community plan places it on the north side of 407,
 # with the hospital across the access lane. Move it as a single rigid piece.
 g=s.static;g.begin('Clinic and 407 | separation and forecourt')
 prim=next(p for p in s.d['meshes'][0]['primitives']if p['material']==59)
 k=prim['attributes']['POSITION'];pos=array(s.d,s.b,k)
 x,y,z=pos.T
 sel=(x>-324)&(x<-274)&(z>115.1)&(z<121.395)&(y<4.11)
 index=array(s.d,s.b,prim['indices']).reshape(-1,3)
 q=sel[index]
 assert int(sel.sum())==22528 and (q.all(1)==q.any(1)).all() and int(q.all(1).sum())==11264
 assert np.allclose(pos[sel].min(0),[-322.635,.1615,115.165],atol=.001)
 pos[sel,2]+=np.float32(5.591)
 assert np.allclose(pos[sel].max(0),[-275.025,3.77225,126.886],atol=.002)
 s.notes.append(dict(section='407 shelter',accessor=k,triangles=11264,vertices=22528,displacement=[0.,0.,5.591],
    message='按社区图保持 407 北侧的相对位置。平移量由楼间净距估计。保留原棚、支架、栏杆和车辆。'))
 tile(g,(-321.86,109.084,-276.39,115.494),.173,'#b7b6aa',2.454,1.773)
 g.poly(rect(-333.7,115.478,-259.53,120.644),.139,'road:#838781',.316)
 g.poly(rect(-327.98,120.628,-267.13,127.98),.154,'walk:#b4b5a6',.312)
 for x in [-307.148,-293.172]:
  g.flat(x,112.974,.224,4.935,.188,'#858980')
 for x in np.arange(-304.39,-295.54,1.169):g.flat(x,118.075,.525,3.689,.155,'#ede8d7')
 for x in [-311.561,-288.421]:bed(s,(x-3.587,112.438,x+3.587,114.475))
 for x in (-307.572,-306.428,-293.832,-292.554):
  g.post(x,115.13,.14,.927,.089,'#73787a',8)
  g.post(x,115.13,.792,.866,.092,'#b0bbb9',8)
 s.protect(rect(-323.864,108.8,-274.537,127.47),'407 shelter')
def music(s):
 g=s.static;g.begin('PT102 | south apron and side lane')
 tile(g,(344.912,-11.162,401.854,2.16),.154,'#b2b2a8',3.782,2.715)
 tile(g,(345.06,-25.045,376.308,-11.138),.179,'#b9b7ad')
 g.poly(rect(376.281,-18.893,401.91,-11.12),.171,'tile:#bdbba8',.328)
 g.poly(rect(380.772,2.143,395.37,14.323),.139,'walk:#bcbdb2',.311)
 g.poly(rect(338.16,-55.92,345.099,14.321),.142,'walk:#b7b7ac',.319)
 for u in np.arange(346.156,401.497,4.22):g.flat(u,-4.313,.284,12.678,.17,'#a6a8a1')
 for z in (-9.554,-3.968,1.617):g.flat(373.356,z,56.88,.127,.175,'#959b97')
 for xc in [378.013,398.01]:
  for x in [xc-.71,xc+.71]:
   g.post(x,-9.257,.148,.861,.098,'#7c848a',8)
   g.post(x,-9.257,.711,.791,.102,'#e1dfd1',8)
 s.protect(rect(344.885,-25.053,402.177,2.167),'PT102 paving')
 s.protect(rect(380.383,2.,395.673,13.647),'PT102 entry')
def build(s):
 if s.key!='xueyuan':return []
 g=s.static
 clinic(s);music(s)
 g.begin('L108 | Ruxin hall and curved lobby')
 # Sidewalk against the bowed facade, with planting only where the dark
 # masonry receives the short columns. Keep the name and stair return clear.
 tile(g,(172.837,-8.996,184.318,14.127),.163,'#b6b4a7',1.88,1.72)
 g.poly(rect(153.151,-8.957,172.88,-4.171),.152,'tile:#b0afa4',.316)
 g.poly(rect(184.313,-7.281,204.339,14.142),.157,'tile:#bcbaab',.318)
 g.poly(rect(184.328,-19.938,204.337,-7.266),.168,'tile:#aead9f',.319)
 for r in (14.903,15.118,16.884):
  g.arc(188.2,-20,r,.189,.139 if r<16 else .092,'#919690',.331,1.784,34)
 for t in np.linspace(.314,.891,9):
  a=t*1.819
  g.stroke(188.2+13.123*cos(a),-20+13.123*sin(a),188.2+16.91*cos(a),-20+16.91*sin(a),.197,.026,'#a2a597')
 for t in (.229,.452,.666):
  x=188.2+14.066*cos(.58*pi*t);z=-20+14.066*sin(.58*pi*t)
  g.arc(x,z,1.187,.204,.195,'#8d8c80',n=13)
  g.disk(x,z,1.105,.199,'#655b50',n=13)
 g.flat(180.784,-4.752,5.795,.219,.177,'#8a8c84')
 s.protect(rect(172.769,-9.78,204.326,14.119),'L108 forecourt')
 s.protect(rect(153.264,-8.997,173.106,-4.228),'L108 walk')
 g.begin('JK111 | Zhixing court border')
 tile(g,(60.862,-134.37,68.829,-112.312),.173,'#bdbdb5',2.65,2.07)
 for z in [-131.927,-123.3,-114.674]:g.flat(64.71,z,7.608,.202,.184,'#8a8c83')
 bed(s,(58.483,-138.306,66.849,-135.47))
 bed(s,(58.491,-111.621,66.914,-109.422))
 # Low planted triangles around the blue columns in the exterior photos.
 for z in (-132.964,-114.363):
  g.box(58.123,1.122,z,1.182,.484,2.561,'#747b73')
  for i in range(4):g.orb(58.284,1.435,z-.925+i*.613,.485,.33,.512,'#57743a',7,3)
 s.protect(rect(60.082,-134.771,69.074,-111.811),'JK111 square',.533)
 g.begin('L107 | circular end')
 g.poly(rect(79.451,-308.541,111.006,-303.326),.14,'walk:#b6b5ad',.315)
 g.poly(rect(90.648,-322.617,93.634,-308.528),.128,'walk:#b3b3a6',.313)
 g.poly(rect(92.372,-310.935,109.632,-308.47),.157,'tile:#b6b3aa',.319)
 g.arc(101,-318,7.291,.216,.325,'#a7a49a',0,pi,28)
 for a in np.linspace(.195,pi-.156,23):
  g.orb(101+7.84*cos(a),.412,-318+7.84*sin(a),.629,.461+.077*cos(10*a),.592,'#648447',8,4)
 s.protect(rect(79.451,-308.547,111.255,-303.264),'L107 approach')
 return []
