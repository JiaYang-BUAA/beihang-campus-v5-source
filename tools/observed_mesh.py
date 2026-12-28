"""Reuse selected, vertex-coloured triangles of the archived V4 survey.

All changes go through Site.edit, which maintains the original indices in
order on every unaffected face. The underlying models are never rewritten.
"""
from sitekit import *

def within(low,high,r):
 x,z,X,Z=r
 return (low[:,0]>x)&(high[:,0]<X)&(low[:,2]>z)&(high[:,2]<Z)

def select(s,mat,region,expected,tag):
 """Return world triangles and their original linear RGB, in survey order."""
 prim=[p for p in s.d['meshes'][0]['primitives'] if p['material']==mat]
 assert len(prim)==1
 p=prim[0]
 v=array(s.d,s.b,p['attributes']['POSITION'])
 col=array(s.d,s.b,p['attributes']['COLOR_0'])
 f=array(s.d,s.b,p['indices']).reshape(-1,3)
 mask=boxmask(v,region)[f]
 assert not np.any(mask.any(1)^mask.all(1)),(tag,'cut edge')
 a=f[mask.all(1)]
 assert len(a)==expected,(tag,len(a),expected)
 assert np.all(col[a[:,0]]==col[a[:,1]]) and np.all(col[a[:,1]]==col[a[:,2]]),tag
 s.edit({mat},lambda m,v,l,h,c:within(l,h,region),tag)
 assert s.strip[-1]['removed']==expected and s.strip[-1]['tag']==tag
 return v[a].astype('d'),col[a[:,0],:3].copy()

def reuse(g,v,colors,prefix=''):
 if not len(v):return
 c,i=np.unique(colors,axis=0,return_inverse=True)
 i=i.ravel()
 for j,rgb in enumerate(c):
  r=rgb.astype('d')/255.
  srgb=np.where(r<=.0031308,12.92*r,1.055*r**(1/2.4)-.055)
  name=prefix+'#'+np.rint(srgb*255).astype('u1').tobytes().hex()
  tri=v[i==j].astype('f')
  g.parts[name].append(tri)
  g.stats[g.section]+=len(tri)

def screen(g,a,b,base,top,col):
 x,z=a;X,Z=b
 g.quad((x,base,z),(x,top,z),(X,top,Z),(X,base,Z),col)

def ringwalls(g,p,base,top,col):
 for a,b in zip(p,list(p[1:])+[p[0]]):screen(g,a,b,base,top,col)

def curve(x,z,rx,rz,a,b,n):
 return [(x+rx*cos(u),z+rz*sin(u)) for u in np.linspace(a,b,n+1)]

def shade(g,x,z,base,top,dark='#455156',light='#ddd9c9',r=1.47):
 """Brushed metal circular door with a split glazed drum and a flush step."""
 for y,h,col in [(base,.113,'#777c7e'),(base+.129,.04,light),(top-.54,.046,dark),
                (top-.488,.435,light),(top-.05,.046,'#939897')]:
  g.post(x,z,y,y+h,r+.04,col,32)
 for i in range(4):
  a=.42+i*pi/2
  X=x+(r-.06)*cos(a);Z=z+(r-.06)*sin(a)
  screen(g,(x,z),(X,Z),base+.16,top-.54,'#354f5c')
  g.post(X,Z,base+.16,top-.54,.048,dark,7)
 for i in (0,1):
  ps=curve(x,z,r,r,-.86+pi*i,.86+pi*i,10)
  for a,b in zip(ps,ps[1:]):screen(g,a,b,base+.17,top-.51,'#526873')
  for X,Z in (ps[0],ps[-1]):g.post(X,Z,base+.13,top-.496,.082,'steel:#bdc5c7',9)
 g.post(x,z,base+.119,top-.511,.102,dark,12)
