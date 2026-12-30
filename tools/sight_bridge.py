"""The white bridge at Lü Yuan. Retain the V5 inlet and the springline axis.
Detail is based on the university gallery and the public panorama on the bridge.
Every post has a fluted drum and every pierced panel has a turned central support.
"""
import math
import numpy as np
from shapely.geometry import LineString
from sitekit import ROOT,read
from observed_xy import GARDEN

AX,AZ = math.sin(.27),math.cos(.27)
POSTS = (-6.28,-4.87,-3.46,-2.05,-.64,.64,2.05,3.46,4.87,6.28)
N=16
TREAD=.4025
LANDING=2.57

def local(t,h,w=0.):
    x,z=GARDEN
    return (x+t*AX+w*AZ, h, z+t*AZ-w*AX)

def deck(t):
    return LANDING-.36*max(0.,abs(t)-.64)

def vault(t,r=1.98):
    return .055+(r-.095)*math.sqrt(max(0.,1-(t/r)**2))

def _panels(g):
    def panel(a,b,y0,y1,w,r,mat):
        # A ruled extrusion. Heights are absolute at both ends.
        v=[local(t,y,s)for s in (w-r/2,w+r/2)
           for t,y in ((a,y0[0]),(b,y0[1]),(b,y1[1]),(a,y1[0]))]
        g.raw(v,[(0,1,2),(2,3,0),(4,7,6),(6,5,4),(0,4,5),(5,1,0),
                 (1,5,6),(6,2,1),(2,6,7),(7,3,2),(3,7,4),(4,0,3)],'stone:'+mat)
    def rail(a,b,h,k,w,r,col):
        panel(a,b,(deck(a)+h,deck(b)+h),(deck(a)+k,deck(b)+k),w,r,col)
    def cap(t,w,y):
        # Paired ribs around the drum. Do not duplicate the seam at 360°.
        n=28
        p=[local(t+r*math.cos(i*math.tau/n),y+h,w+r*math.sin(i*math.tau/n))
           for h,scale in [(0.,.91),(.016,1.),(.238,1.),(.257,.91)]
           for i in range(n)for r in [scale*(.084 if i%2 else .097)]]
        for i in range(n):
            j=(i+1)%n
            for k in range(3):
                a,b=i+k*n,j+k*n
                g.quad(p[a],p[a+n],p[b+n],p[b],'stone:'+('#d4cabc' if i%2 else '#f1ecdf'))
            g.raw([local(t,y+.257,w),p[i+3*n],p[j+3*n]],[(0,1,2)],'stone:#e3ded4')
    def spindle(t,w):
        y=deck(t)
        heights=[(.493,.044),(.523,.041),(.585,.026),(.64,.047),(.675,.039),(.709,.061),(.738,.059)]
        ring=[[local(t+r*math.cos(i*math.tau/8),y+h,w+r*math.sin(i*math.tau/8))for i in range(8)] for h,r in heights]
        for R,S in zip(ring,ring[1:]):
            for i in range(8):
                g.quad(R[i-1],S[i-1],S[i],R[i],'stone:#e6dfd4')
    for side in (-1,1):
        w=side*1.139
        for sign in (-1,1):
            for a,b in ((-.64,.64),(.64,7.08)):
                if a<0 and sign<0: continue
                if sign<0:a,b=-b,-a
                rail(a,b,-.178,.085,w,.245,'#d9d4cb')
                rail(a,b,-.117,-.076,side*1.265,.029,'#c3bbab')
                rail(a,b,.061,.106,w,.263,'#ede7dd')
            # Rounded end wing at the foot of the parapet.
            xx=np.linspace(6.368,7.046,12)
            top=lambda u: deck(u)+.105+.601*math.sqrt(max(.0001,1-((u-6.36)/.69)**2))
            for a,b in zip(xx,xx[1:]):
                panel(sign*a,sign*b,(deck(a)+.093,deck(b)+.093),(top(a),top(b)),w,.147,'#e7e1d6')
        for a,b in zip(POSTS,POSTS[1:]):
            a+=.089
            b-=.089
            rail(a,b,.1,.474,w,.135,'#ded8cc')
            rail(a,b,.465,.51,w,.154,'#f1eade')
            rail(a,b,.723,.802,w,.166,'#e4ded5')
            rail(a,b,.800,.831,w,.149,'#f1ebdc')
            for f in (-1,1):
                # Inset border on both faces of the stone apron.
                line=w+f*.068
                for h in (.143,.431):
                    rail(a+.055,b-.055,h,h+.007,line,.004,'#b5aea1')
                for t in (a+.055,b-.062):
                    rail(t,t+.007,.15,.431,line,.004,'#b5aea1')
            for t in (a+.048,(a+b)/2,b-.048):
                spindle(t,w)
                for f in (-1,1):
                    # Stone shoulders turn into the soffit below the handrail.
                    u=t+f*.084
                    g.beam(local(t,deck(t)+.665,w),local(u,deck(u)+.736,w),.083,.039,'stone:#e2dbce')
            if a < 0 < b:
                # The red lettering is too soft to identify. Retain just the dark frame.
                rail(-.349,.349,.17,.457,side*1.214,.037,'#aaa295')
                rail(-.318,.318,.188,.438,side*1.235,.017,'#5e5448')
        for t in POSTS:
            h=deck(t)
            panel(t-.091,t+.091,(h+.038,)*2,(h+.864,)*2,w,.193,'#e4ded5')
            panel(t-.096,t+.096,(h+.846,)*2,(h+.879,)*2,w,.201,'#f0eadd')
            for f in (-1,1):
                for u in (t-.056,t+.056):
                    panel(u-.003,u+.003,(h+.18,)*2,(h+.76,)*2,w+f*.097,.005,'#c3bcaf')
            cap(t,w,h+.872)

def masonry(site):
    g=site.static
    g.begin('Green Garden | one-span white stone footbridge')
    site.protect(LineString([local(t,0)[::2] for t in (-7.08,7.08)]),'Green Garden bridge deck',1.48)
    def plane(P,c):
        v=list(dict.fromkeys(local(*p) for p in P))
        if len(v)>2:g.raw(v,[(0,j-1,j)for j in range(2,len(v))],'stone:'+c)
    knots=sorted(set(np.round(np.r_[-7.08,-2.176,-1.98,-.64,.64,1.98,2.176,7.08,
         1.98*np.sin(np.linspace(-math.pi/2,math.pi/2,33)),np.linspace(-6.74,6.74,17)],6)))
    for j,(a,b) in enumerate(zip(knots,knots[1:])):
        if not b-a>.00001: continue
        h,k=vault(a),vault(b)
        r,s=vault(a,2.176),vault(b,2.176)
        A,B=deck(a)-.152,deck(b)-.152
        if abs((a+b)/2)<1.98:
            plane([(a,h,-1.19),(a,h,1.19),(b,k,1.19),(b,k,-1.19)],['#999183','#a49b8c','#999488'][j%3])
        for f in (-1,1):
            w=f*1.19
            if abs((a+b)/2)<2.176:
                plane([(a,h,w),(b,k,w),(b,s,w),(a,r,w)],['#dcd6ca','#e7e3d7','#e1dbd0'][j%3])
            if A>r and B>s:
                plane([(a,r,w),(b,s,w),(b,B,w),(a,A,w)],'#e1ddd4')
            if abs((a+b)/2)<1.98 and .01<abs(a)<1.975:
                g.beam(local(a,h,f*1.193),local(a,r,f*1.193),.008,.008,'stone:#b8b2a8')
    for sign in (-1,1):
        for f in (-1,1):
            for i in range(8):
                y=.274+.269*i
                start=math.sqrt(max(0.,1-((y-.055)/2.081)**2))*2.176+.008
                end=min(6.8,.64+(2.386-y)/.36)
                if end-start>.02:
                    g.beam(local(sign*start,y,f*1.192),local(sign*end,y,f*1.192),.008,.012,'stone:#bbb6ab')
                    for t in np.arange(2.24+.415*(i%2),end,.834):
                        if t<start:continue
                        edge=min(.267,deck(t)-.171-y)
                        if edge>.01:g.beam(local(t*sign,y,f*1.192),local(t*sign,y+edge,f*1.192),.008,.01,'stone:#bdb6ab')
        # One-piece low water footing beneath both faces.
        for f in (-1,1):
            g.beam(local(sign*1.981,.177,f*1.118),local(sign*4.991,.177,f*1.118),.241,.204,'stone:#a79d8c')
        for i in range(N):
            a=sign*(.64+TREAD*i)
            b=a+sign*TREAD
            h=deck(a)-.085
            g.beam(local(a,h-.127),local(b,h-.127),2.096,.254,'stone:'+['#c9bdaf','#cfc5b9','#cfc1b6'][i%3])
            g.beam(local(b-sign*.048,h-.014),local(b+sign*.008,h-.014),2.115,.037,'stone:#e5dbcf')
        g.beam(local(sign*7.08,.136),local(sign*7.78,.136),2.55,.268,'stone:#d1c9bb')
    g.beam(local(-.64,2.486),local(.64,2.486),2.096,.168,'stone:#d1c4b6')
    for t in (-.58,.58):
        g.beam(local(t,2.573,-1),local(t,2.573,1),.016,.009,'stone:#aca093')
    g.begin('Green Garden | fluted posts, raised panels and cut stone balusters')
    _panels(g)

def views():
    doc=read(ROOT/'evidence/sight-bridge.json')
    return [dict(id=v['id'], code='refine-obs-sightbridge-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]

def build(site):
    return views()

def catalog(byid,add,ref,pose):
    b=byid['XY-GREEN']
    b['aliases']=list(dict.fromkeys(b['aliases']+['绿园白石桥','荷花池拱桥']))
    b['limits']+='石栏竖纹和扶手按全景估计，字牌留空。'
