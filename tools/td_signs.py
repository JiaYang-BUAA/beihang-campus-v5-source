"""Triangulate Noto Sans SC signs; only finished letter outlines are included."""
import os
from functools import lru_cache
from pathlib import Path
import numpy as np,math
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import shapely as sh
from shapely.geometry.polygon import orient
import mapbox_earcut as earcut
@lru_cache(None)
def font(fontfile=None):
 return TTFont(fontfile or os.environ.get('CAMPUS_FONT','C:/Windows/Fonts/Noto Sans SC Bold (TrueType).otf'))
class Contours(BasePen):
 def __init__(self,gs):
  super().__init__(gs);self.loops=[]
 def _moveTo(self,p):self.loops.append([p])
 def _lineTo(self,p):self.loops[-1].append(p)
 def _curveToOne(self,u,v,w):
  a,b,c,d=map(np.asarray,(self._getCurrentPoint(),u,v,w))
  for t in (.25,.5,.75,1.):self.loops[-1].append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*d)
 def _qCurveToOne(self,u,v):
  a,b,c=map(np.asarray,(self._getCurrentPoint(),u,v))
  for t in (1/3,2/3,1.):self.loops[-1].append((1-t)**2*a+2*(1-t)*t*b+t*t*c)
@lru_cache(None)
def contour(c,fontfile=None):
 f=font(fontfile);gs=f.getGlyphSet();k=f.getBestCmap()[ord(c)]
 pen=Contours(gs);gs[k].draw(pen)
 p=sh.Polygon()
 for loop in pen.loops:
  if len(loop)>=3:p=p.symmetric_difference(sh.Polygon(loop).buffer(0))
 return p.simplify(2.3),f['hmtx'][k][0]
def text(g,label,center,width,mat,normal='east',fontfile=None):
 ps=[];u=0
 for c in label:
  p,w=contour(c,fontfile)
  if not p.is_empty:
   for q in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
    rings=[q.exterior,*q.interiors]
    v=np.concatenate([np.asarray(r.coords)[:-1] for r in rings]).astype('f')
    cnt=np.cumsum([len(r.coords)-1 for r in rings]).astype('uint32')
    f=earcut.triangulate_float32(v,cnt).reshape(-1,3)
    ps.append((v+[u,0],f))
  u+=w+55
 if not ps:return
 vs=np.concatenate([p for p,f in ps])
 s=width/np.ptp(vs[:,0]);o=(vs.max(0)+vs.min(0))*.5
 axis={'east':(0,0,-1),'+x':(0,0,-1),'south':(1,0,0),'+z':(1,0,0),'west':(0,0,1),'-x':(0,0,1),'north':(-1,0,0),'-z':(-1,0,0)}[normal]
 for p,f in ps:
  v=(p-o)*s@np.array([axis,(0,1,0)])+center
  g.raw(v,f,mat)
