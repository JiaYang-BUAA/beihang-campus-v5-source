"""Visible exterior trim of the southwest group. The image only shows some
sides of these buildings. Roof joints and outer paving are schematic."""
from sitekit import *
from site_dining import Face
from site_southwest import Face as Panel,OBLIQUE
def build(s):
 if s.key!='shahe':return []
 g=s.static
 g.begin('JK215 | threshold and divided rooflights')
 # White framing around dark bands under the skylights. The sill is a
 # shallow projection. The existing two visual arrays remain untouched.
 for row,x0,z0,n,sx,sz,dx,dz,h in [
   ('main',-374.92,365.55,4,9.61,9.966,2.9,3.66,15.828),
   ('east',-330.76,335.24,2,7.42,7.87,2.73,3.89,10.87)]:
  for i in range(n):
   for j in range(2 if row=='main' else 3):
    x=x0+sx*i;z=z0+sz*j
    for sign in (-1,1):
     g.box(x+sign*(dx*.5+.073),h+.143,z,.105,.233,dz+.276,'#d6d4c5')
     g.box(x,h+.147,z+sign*(dz*.5+.071),dx+.192,.243,.104,'#d2cfc1')
 # A thin return and drain around the large door, plus the seams that run
 # down the tall brown walls. The uninterrupted infill is visible in p2.
 f=Panel(g,-379.14,0,'w')
 for u in (367.654,373.269):
  f.box(u,2.324,.183,.275,4.315,.414,'#796b60')
  f.box(u,.716,.248,.321,1.057,.549,'#bba994')
 for u in (362.266,378.986):f.box(u,7.88,.171,.094,15.509,.183,'#d3c8b9')
 f.box(370.464,4.423,.766,5.877,.113,1.58,'#ddd7c9')
 f.box(370.477,.211,2.319,5.482,.086,.279,'#545c60')
 for z in np.arange(367.856,373.143,.222):f.box(z,.257,2.319,.033,.017,.237,'#afb1a7')
 for x in [-376.244,-369.125,-360.086,-349.51]:
  g.box(x,7.96,354.739,.099,15.437,.171,'#b6a995')
  g.box(x,8.627,354.733,.306,.189,.22,'#cdc3b8')
 for z in (332.671,351.586):g.box(-337.947,5.544,z,.161,10.569,.123,'#c5c0b1')
 # The short building across the drive has a white end and the green-blue
 # roof in the image. Model the eave and high windows only on the near face.
 g.begin('JK216 | staggered north profile')
 f=Face(g,-423.978,284.262,'north')
 f.door(.091,4.114,h=3.003,b=.245,d=.457,frame='#8c9391',shade='pane:#52636b')
 f.box(0,.187,1.041,10.857,.183,2.317,'#b4b5a8')
 for z in [289.324,293.978]:
  a=Panel(g,-429.884,0,'w')
  a.box(z,4.482,.711,.151,8.168,.267,'#a3998c')
  a.box(z,8.639,.502,.281,.167,.778,'#c2b7a8')
 # The upper shoulders of the narrow blue roofs catch the light in the
 # photographs. Repeat the independent standing seams in the same direction.
 for x,X,z,Z,h in [(-403.67,-389.522,322.89,333.508,7.942),(-403.67,-395.,335.52,345.06,8.221)]:
  for U in (.04,.23,.55,.78,.91):
   xu=x+U*(X-x)
   y=h+.875*(1-2*abs(U-.5))
   g.box(xu,y+.044,(z+Z)/2,.065,.115,Z-z,'#98b5bc')
 for x,z,w,l in [(-391.377,307.12,22.137,42.154),(-369.517,343.694,18.92,20.047)]:
   for u in np.arange(x-w*.5+.042,x+w*.5,5.191):g.flat(u,z,.051,l,.112,'#a09c8d')
   for v in np.arange(z-l*.5+.043,z+l*.5,5.747):g.flat(x,v,w,.055,.114,'#a29e8d')
 # Rows of trees near the small roofs are corroborated independently by
 # the oblique and the registered winter image.
 for i,(x,z) in enumerate([(-364.61,312.023),(-363.926,319.983),(-360.989,328.484),(-353.592,330.313),(-345.977,330.419),(-341.541,331.335)]):
  g.disk(x,z,1.26,.149,'#827d61',14)
  g.arc(x,z,1.274,.185,.182,'#b2af9e',n=17)
  s.place('Way tree',x,.121,z,x-.11*z,.91+.041*i)
 s.protect(rect(-383.33,364.647,-378.129,375.663),'JK215 west door')
 s.protect(rect(-428.419,277.16,-418.478,285.078),'JK216 entrance')
 return [
 dict(id='JK215',title='高跨山墙与宽门',code='refine-sh-lab9-west',target=[-378,6.194,370.176],eye=[-394.36,3.213,379.681],fov=55,
      description='浅褐墙上是连续的水平分缝，宽门上方有短雨棚。门洞比例按斜航拍估计，墙面色调可能随维修改变。',url=OBLIQUE),
 dict(id='JK215',title='两翼天窗',code='refine-sh-lab9-roof',target=[-347.691,12.47,355.925],eye=[-376.199,79.853,324.617],fov=49,
      description='南侧高跨屋顶有两排、每排四个深色开口。较低的东翼有两列、每列三处。天窗和边框按影像所见表现。',url=OBLIQUE),
 dict(id='JK216',title='北端转角与挑檐',code='refine-sh-lab10-north',target=[-426.027,5.026,286.407],eye=[-432.132,3.687,272.55],fov=52,
      description='北端平顶下是局部深色窗和浅色短挑檐。低处被树遮住，门扇和窗格按可辨轮廓推估。',url=OBLIQUE)]
