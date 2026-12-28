"""Shahe monument beside the exhibit lawn. Local north-facing photograph
frame, right to left columns. Geometry only, no embedded image or font file.
"""
from sitekit import *
import os
CX,CZ=319.87,50.42
FACE=49.797
KAI=os.environ.get('CAMPUS_MOTTO_FONT','C:/Windows/Fonts/STXINGKA.TTF')
def pine(g):
 # Broad, layered lower foliage visible on both sides of the granite block.
 g.post(0,0,-.124,3.91,.109,'#594839',7)
 rng=np.random.default_rng(271)
 for k,(r,y) in enumerate([(1.879,1.398),(1.78,2.09),(1.486,2.771),(1.002,3.49),(.599,3.969)]):
  for j in range(6):
   a=j*pi/3+k*.589;R=r*rng.uniform(.55,.84)
   x,z=cos(a)*R,sin(a)*R
   Y=y+float(rng.uniform(-.165,.193))
   g.pipe((0,y-.237,0),(x,Y,z),.071 if k<2 else .036,'#514433',5)
   g.orb(x,Y,z,r*.404,.44+.071*(j%2),r*.423,('#385c38','#476a36','#2f5638','#506d40')[j%4],6,3)
  g.orb(.001,y+.21,0,.46*r,.607,.463*r,'#365b33',6,4)
def outline(g):
 # Photo 667 x 500. Independent front and rear rims. The offset back
 # profile is only a depth estimate. The photo does not show the rear.
 ctr=[(41,339),(39,319),(41,282),(66,262),(83,226),(90,219),(112,194),
      (157,189),(178,185),(239,165),(282,159),(331,164),(362,162),(410,149),
      (433,150),(481,169),(503,178),(533,191),(558,197),(603,221),(637,256),
      (642,279),(635,315),(606,330),(587,358),(578,381),(498,385),(398,383),
      (345,386),(220,385),(143,386),(94,382),(77,360)]
 scale=.00678
 def xy(u,v):return (CX+(340-u)*scale,.563+(386-v)*scale)
 ring=np.array([xy(*p) for p in ctr])
 slot=rect(CX-.788,.777,CX+.788,1.846)
 shape=Polygon(ring).difference(slot)
 assert shape.is_valid and len(shape.interiors)==1
 def face(poly,z,c):
  v,f=tri(poly);g.raw(np.c_[v,np.full(len(v),z)],f[:,::-1],c)
 face(shape,FACE,'granite:#ccb1a2')
 rng=np.random.default_rng(2207)
 def rim(depth,width,height,dx):
  dz=depth+rng.uniform(-.074,.074,len(ring))
  return np.c_[CX+dx+(ring[:,0]-CX)*width,
               np.maximum(.559,.563+(ring[:,1]-.563)*height),FACE+dz]
 front=np.c_[ring,np.full(len(ring),FACE)]
 groups=[front,rim(.154,1.035,1.015,-.013),rim(.73,.988,.959,.014),rim(1.126,.89,.87,.08)]
 for row,(a,b)in enumerate(zip(groups,groups[1:])):
  for j in range(len(a)):
   g.quad(a[j-1],a[j],b[j],b[j-1],('granite:#cfb4a2','granite:#c3a490','granite:#caa995')[(j+2*row)%3])
 p=groups[-1].copy();p[:,2]=FACE+1.127
 for a,b,c,d in zip(groups[-1],np.roll(groups[-1],1,axis=0),p,np.roll(p,1,axis=0)):
  g.quad(a,b,d,c,'granite:#bb9f90')
 v,f=tri(Polygon(p[:,:2]));g.raw(np.c_[v,np.full(len(v),FACE+1.127)],f,'granite:#b99d89')
 for a,b in zip(slot.exterior.coords,slot.exterior.coords[1:]):
  g.quad((*a,FACE),(*b,FACE),(*b,FACE+.049),(*a,FACE+.049),'#74493e')
 face(slot,FACE+.048,'#852d2e')
 # Pale stone border with irregular inset. Larger top and bottom corners.
 trim=slot.buffer(-.026,join_style='mitre')
 pat=[(-.737,.82),(-.727,.831),(-.573,.839),(-.412,.848),(-.236,.84),(-.076,.858),(.111,.85),(.398,.84),(.666,.856),(.711,.893),
      (.728,1.083),(.711,1.248),(.707,1.344),(.728,1.454),(.708,1.653),(.671,1.78),(.456,1.76),(.238,1.779),(-.104,1.77),(-.374,1.755),(-.643,1.772),(-.707,1.708),
      (-.716,1.53),(-.693,1.355),(-.724,1.219),(-.733,.956)]
 inner=Polygon([(CX+a,b)for a,b in pat])
 assert inner.is_valid and trim.contains(inner)
 for t in parts(trim.difference(inner)):face(t,FACE+.035,'#ceab92')
 for u in [-.712,.712]:
  for y in [.858,1.759]:
   g.orb(CX+u,y,FACE+.024,.028,.032,.017,'#e0b895',7,3)
 # The top row visually reads 合 知 兼 德 when viewed from the north.
 # Columns from the viewer's right read 德才 / 兼备 / 知行 / 合一.
 # Only a calligraphic approximation of the inscription, no invented signature.
 for col,chars in enumerate(('德才','兼备','知行','合一')):
  for j,letter in enumerate(chars):
   x=CX-.393+.267*col
   width=(.242,.226,.225,.231)[col] if j==0 else (.234,.238,.227,.241)[col]
   y=(1.497 if j==0 else 1.12)+.014*cos(col*7.9+j)
   td_signs.text(g,letter,[x,y,FACE+.021],width,'#f1dfca','north',KAI)
 for j,q in enumerate('北航校训'):
  td_signs.text(g,q,[CX-.61,1.681-.112*j,FACE+.018],.081,'#dfc4a9','north',KAI)
def rebuild(s):
 g=s.static;g.begin('SH-STONE | inscription reading from the right and granite plinth')
 tag='SH-STONE | reserve the original terrace only'
 # Preserve the pad. Replace the three former steps and the old horizontal lettering.
 def delete(m,t,l,h,c):
  return ((l[:,0]>315.47)&(h[:,0]<324.27)&(l[:,2]>48.065)&(h[:,2]<52.749)&(l[:,1]>.079)
          &(abs(h[:,1]-.1085)>.0002)&(h[:,1]<2.066))
 s.edit({53},delete,tag)
 assert s.strip[-1]['tag']==tag and s.strip[-1]['removed']==599,s.strip[-1]
 # One rectangular block. Reveal and individual fascia joints at the front.
 g.box(CX,.157,CZ,5.393,.115,1.905,'#817872')
 g.box(CX,.362,CZ,5.472,.351,1.969,'#7c5a4f')
 for j in range(7):
  x=CX+(j-3)*.785
  g.box(x,.365,CZ-.969,.776,.288,.098,'granite:#b78e80' if j%2==0 else 'granite:#b08577')
  g.box(x,.532,CZ,.779,.061,2.057,'granite:#c79984')
 outline(g)
 s.kit('Shahe pair of evergreens',pine)
 for x,z,a in [(315.552,53.641,.79),(323.951,53.913,.07)]:s.place('Shahe pair of evergreens',x,.082,z,a,1.05)
 s.notes.append(dict(section='Motto inscription',source='evidence/observed-motto.json',
    inscriptionColumns=['德才','兼备','知行','合一'],inscriptionDirection='topDownRightToLeft',
    visibleFacePlaneZ=FACE,blockCount=1))
