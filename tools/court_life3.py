"""Xueyuan Road: north canteen and two student blocks.

Retain the folded climbing surface, its individual grips, the original open
roof court and the separate arrays of equipment. Only exterior geometry.
"""
from collections import Counter
from math import hypot, sin, cos, pi
from types import SimpleNamespace

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import site_dining
from refine_xy import Face
from sitekit import Geometry, ROOT, read

FILE = 'evidence/court-life3.json'
DATA = read(ROOT / FILE)
AL = 'lining:#cdcecc'
STONE = 'stone:#b7b5ab'
MID = '#8d969f'
DARK = '#354049'
STEEL = 'steel:#9caaae'
ONE = -195.105
TEN = -50.993
WEST = -61.59
H = 20.33
TEN_SHAPE = [(-69,-186),(-22,-186),(-22,-172),(WEST,-172),(WEST,-166.29),(-69,-166.29)]


class _Shell(Geometry):
    """Collect only the pre-existing curtain walls at ST101.

    source.north also contributes the climbing panel, apron and rail. Never
    delete a railing or climbing hold by testing a loose coordinate range.
    """
    def raw(self,coords,indices,colour):
        if self.section.startswith('North canteen | fluted metal'):
            a=np.asarray(coords)
            x,y,z=a.min(0)
            X,Y,Z=a.max(0)
            # Perimeter paving, courtyard base and unobserved north facade.
            if y < .08 or Y <= .203 or (z < -474.96 and Z < -474.8):
                return
            super().raw(coords,indices,colour)


def _retire(s):
    count=Counter()
    def old(m,t,lo,hi,mid):
        a=(lo[:,0]>-230.186)&(hi[:,0]<-159.814)&(lo[:,2]>-21.186)&(hi[:,2]<-.85)
        b=(lo[:,0]>-69.186)&(hi[:,0]<-21.814)&(lo[:,2]>-186.186)&(hi[:,2]<-162.85)
        sel=(lo[:,1]>.055)&(hi[:,1]<21.236)
        count['SS101']+=int((a&sel).sum())
        count['SS110']+=int((b&sel).sum())
        return sel&(a|b)
    s.edit({59},old,'Student housing | north access of 1 and west wing of 10')
    assert count=={'SS101':2564,'SS110':1868},count
    g=s.static
    ref=_Shell('xueyuan')
    site_dining.north(SimpleNamespace(static=ref,edit=lambda *v: None))
    snap=Geometry('xueyuan')
    snap.begin('North dining | entry pavement and east walk')
    snap.poly(box(-239.18,-414.94,-140.107,-407.66),.206,'road:#73797c',.364)
    for k in range(6):
        snap.flat(-157.58,-414.29+1.142*k,2.813,.416,.219,'#eae9df')
    for sign in (-1,1):
        snap.box(-192.68,.177,-418.26+sign*.337,57.12,.104,.134,'#aeab97')
    for model in (ref,snap):
        for col,parts in model.parts.items():
            wanted=Counter(t.tobytes() for t in parts)
            keep=[]
            for t in g.parts[col]:
                if not len(t) or t[0,0,2]>-402. or t[0,0,0]>-139.9:
                    keep.append(t)
                    continue
                k=t.tobytes()
                if wanted.get(k,0)>0:
                    wanted[k]-=1
                    count['ST101']+=len(t)
                else:
                    keep.append(t)
            assert not +wanted,(col,sum(wanted.values()))
            if keep:
                g.parts[col]=keep
            else:
                del g.parts[col]
        for section,n in model.stats.items():
            if n:
                g.stats[section]-=n
    assert count['ST101']==10918,count
    # Lower the tops only. The eight original posts protruded through the
    # curved cover of block 1, as happened on the companion roof of block 2.
    posts=0
    for t in g.parts['#d1d1c6']:
        if len(t)!=12:
            continue
        lo,hi=t.min((0,1)),t.max((0,1))
        if abs(lo[1]-20.3195)>.001 or abs((lo[0]+hi[0])*.5+195)>6.1:
            continue
        if min(abs((lo[2]+hi[2])*.5+2.361+8.632*k) for k in (.082,.893))>.001:
            continue
        assert abs(hi[0]-lo[0]-.292)<.001 and abs(hi[2]-lo[2]-.322)<.001
        t[:,:,1][t[:,:,1]>22.5]-=.132
        posts+=1
    assert posts==8,posts
    return dict(count)


def _sheet(f,a,b,y,Y,d,col):
    if b-a>.0001 and Y-y>.0001:
        f.pane((a+b)/2,(y+Y)/2,d,b-a,Y-y,col)


def _slit(f,left,right,y,Y,centres,depth,front,col,width=.375):
    """Cut continuous vertical lights through the light metal skin."""
    prev=left
    for i,u in enumerate(centres):
        a,b=u-width/2,u+width/2
        _sheet(f,prev,a,y,Y,front,col)
        f.fin(a,y,Y,depth-.001,front,'#8a9398')
        f.fin(b,y,Y,depth-.001,front,'#899196')
        f.blade(u,y,depth,front,width,'#acaeae')
        f.blade(u,Y,depth,front,width,'#7b8589')
        f.pane(u,(y+Y)/2,depth,width,Y-y,'#27343b')
        cut=np.linspace(y,Y,7 if Y>10 else 4)
        for j,(v,V) in enumerate(zip(cut,cut[1:])):
            glass=('pane:#446478','pane:#2c4a5a','pane:#385668','pane:#305769')[(i+j)%4]
            f.pane(u,(v+V)/2,depth+.018,width-.046,V-v-.041,glass)
            if Y>10 and ((i==2 and j==3) or (i==3 and j==4) or (i==9 and j==2)):
                # A small number of top-hung vents are tilted outwards in
                # the panorama. The top edge stays on the fixed frame.
                A,B=u-width*.436,u+width*.436
                low=v+.038
                f.g.quad(f.p(A,low,front+.151),f.p(B,low,front+.151),
                         f.p(B,V-.031,depth+.044),f.p(A,V-.031,depth+.044),'pane:#65839a')
                f.box(u,low,front+.148,B-A,.041,.056,DARK)
        prev=b
    _sheet(f,prev,right,y,Y,front,col)
    # Joints are interrupted at the reveals. This avoids drawing horizontal
    # bars across the continuous narrow glazing.
    cells=[left,*sum(([u-width/2,u+width/2]for u in centres),[]),right]
    for v in np.linspace(y,Y,13 if Y>10 else 6)[1:-1]:
        for a,b in zip(cells[::2],cells[1::2]):
            f.pane((a+b)/2,v,front+.012,b-a,.021,'#828b8d' if Y>10 else '#58616a')


def _doors(f,u,w,y,Y,d,frame):
    f.box(u,(y+Y)/2,d-.026,w,Y-y,.107,'#293b45')
    top=Y-.547
    for j in range(4):
        a=u+(j-1.5)*w/4
        f.pane(a,(y+top)/2,d+.044,w/4-.061,top-y-.081,
               'pane:#3c5967' if j in (1,2) else 'pane:#2e4650')
        f.pane(a,(top+Y)/2,d+.055,w/4-.07,Y-top-.085,'pane:#456978')
        f.pane(a,y+.177,d+.061,w/4-.061,.209,'#67757a')
    for k in range(5):
        f.box(u+(k-2)*w/4,(y+Y)/2,d+.091,.063,Y-y,.128,frame)
    for level in (y+.052,top,Y-.061):
        f.box(u,level,d+.085,w+.071,.089,.116,frame)
    for sign in (-1,1):
        door=u+sign*.116
        f.box(door,y+1.193,d+.225,.035,.868,.057,'#cbd1cd')
        for h in (.802,1.56):
            f.box(door,y+h,d+.137,.049,.048,.217,STEEL)
    f.box(u,y-.007,d+.148,w+.09,.036,.365,'#858c8e')


def _ribbon(f,left,right,centres,d):
    # Fixed glazed panels and small transoms between the distinct doors.
    f.box((left+right)/2,1.978,d-.041,right-left,3.578,.133,'#2e3d42')
    last=left
    for j,b in enumerate([v-1.813 for v in centres]+[right]):
        span=b-last
        n=max(1,round(span/1.43))
        for k in range(n):
            u=last+(k+.5)*span/n
            f.pane(u,1.691,d+.051,span/n-.059,2.791,
                   ('pane:#304959','pane:#365465','pane:#39555e','pane:#354e59')[(j+k//3)%4])
            f.pane(u,3.359,d+.049,span/n-.064,.429,'pane:#324750')
            f.box(u-span/(2*n),1.911,d+.092,.041,3.418,.094,DARK)
        if j<len(centres):
            _doors(f,centres[j],3.574,.233,3.692,d+.013,'#6c7579')
            last=centres[j]+1.813
    for h in (.252,3.114,3.665):
        f.box((left+right)/2,h,d+.063,right-left,.057,.067,'#445157')


def _skin(g):
    g.begin('North canteen | recessed ribbon, deep slits and panel courses')
    s=Face(g,-192.29,-419.16,0,1)
    e=Face(g,-162.58,-447.08,1,0)
    w=Face(g,-222.,-447.08,-1,0)
    for wall,span,total in ((s,59.42,25),(e,55.84,24),(w,55.84,30)):
        a,b=-span/2,span/2
        gap=(span-1.01)/total
        wall.box(0,4.037,.227,span+.612,.603,.534,AL)
        wall.box(0,3.727,.224,span+.663,.083,.617,'#98a2a6')
        wall.box(0,13.639,.172,span+.58,.916,.505,AL)
        wall.box(0,14.116,.162,span+.636,.067,.559,'#bcc0be')
        for v in np.linspace(a+.261,b-.261,total+1):
            wall.pane(v,4.048,.515,.019,.553,'#909998')
            wall.pane(v,13.648,.437,.018,.872,'#949993')
        if wall is not w:
            centres=[gap*(j+.5-total*.5)for j in range(total)]
            if wall is e:
                centres=[u for u in centres if u< -13.361 or u>1.759]
            _slit(wall,a-.323,b+.323,4.33,13.192,centres,.049,.324,'#cdcecc')
        else:
            w.pane(0,8.756,.055,span,8.894,'#394d5b')
            for i in range(30):
                u=(i-14.5)*gap
                w.pane(u,8.758,.077,gap-.144,8.811,'pane:#506c79' if i%2 else 'pane:#466371')
                for y in (5.91,7.51,9.178,10.866,12.515):
                    w.pane(u,y,.095,gap-.104,.034,'#344f5c')
            for u in np.linspace(-15*gap,15*gap,31):
                w.box(u,8.769,.539,.103,8.936,1.094,AL)
            for y in (4.345,13.191):
                w.box(0,y,.514,span-.715,.088,1.167,'#c6c9c9')
        for side in (-1,1):
            wall.fin(side*(b+.319),4.333,13.199,-.01,.325,'#b0b5b4')
            wall.box(side*(b-.208),1.953,.101,.513,3.482,.235,MID)
    # Three narrow vertically recessed lights around the southeast corner.
    # Projected door centres follow OSM nodes on the two visible wall runs.
    for f,half,edge,pins in [(s,29.71,19.98,[-17.091,13.867]),(w,27.92,18.762,[1.527])]:
        for side in (-1,1):
            limits=sorted((edge*side,(half+.218)*side))
            centres=np.linspace(limits[0]+1.63,limits[1]-1.63,3)
            _slit(f,*limits,.203,3.724,centres,.047,.217,MID,.331)
        _ribbon(f,-edge,edge,pins,.104)
        # A single shallow overhang follows the long front. The old pair
        # of unrelated canopies, support posts and repeated pulls is gone.
        reach=3.113 if f is s else 2.602
        f.box(0,3.607,reach/2,2*edge+.38,.177,reach+.21,'#a3aaae')
        f.box(0,3.715,reach/2+.086,2*edge+.681,.089,reach+.343,'#c6cacc')
        f.box(0,3.559,reach+.138,2*edge+.548,.191,.092,'#b5bab9')
        for u in np.linspace(-edge+.411,edge-.411,23):
            f.blade(u,3.511,.207,reach+.076,.018,'#83898c')
        for u in np.linspace(-edge+.429,edge-.429,14):
            f.blade(u,3.5,reach-.628,reach-.518,.229,'#dddfd2')
    # Corner glazing is much narrower than the V4 repeat. The separate
    # northmost bay on this facade is visible beyond the climbing panel.
    u=-20.074
    for a,b,slots in [(-28.137,u-1.647,[-25.801,-23.536]),
                      (u+1.647,-13.319,[-16.424]),(1.529,22.135,list(np.linspace(3.017,20.718,8))),
                      (25.67,27.991,[26.87])]:
        _slit(e,a,b,.204,3.712,slots,.039,.219,MID,.303)
    # Opaque sidelight frame, two central leaves and high overlight.
    for v in (u,23.901):
        _doors(e,v,3.308,.237,3.642,.105,'#929d9e')
        e.box(v,3.692,.924,3.704,.182,2.019,'#899499')
        e.box(v,3.813,.977,3.822,.087,2.151,'#c9ccca')
        for side in (-1,1):
            e.box(v+side*1.635,1.956,.234,.117,3.518,.237,'#4c595e')
    # A horizontal rooftop ventilation band with pillars around
    # the opening. The original orthophoto-supported roof grilles remain.
    g.begin('North canteen | upper open beam and rooftop guard')
    e.box(0,15.668,.102,32.668,.356,.537,'#cccfcf')
    for x in (-16.179,-8.941,-2.14,4.661,11.463,16.179):
        e.box(x,14.811,.039,.412,1.678,.493,AL)
    for x in np.linspace(-15.823,15.713,18):
        e.box(x,15.524,-1.219,.117,.159,2.677,'#b9bfbd')
    e.box(0,15.539,-2.535,32.341,.134,.155,'#acb1b1')
    for u in (-16.074,-8.941,-2.14,4.661,11.463,16.074):
        e.box(u,14.571,-2.571,.145,1.989,.14,'#989f9e')
    for wall,span in ((s,59.42),(w,55.84)):
        wall.box(0,14.895,-.263,span-.121,.053,.053,STEEL)
        for x in np.linspace(-span/2+.194,span/2-.194,round(span/2.119)):
            wall.box(x,14.259,-.263,.039,1.319,.043,'#7b8586')

def _climbing(g):
    # Follow the folds already registered by site_dining. The large coloured
    # volumes are anchored by ray intersection on that mesh, not in free air.
    palette={'#1b4f99','#193976','#b8bec9','#a5b1cc','#3b9aad','#3996ab',
             '#1b53a2','#2e579d','#5aaad1','#589ebd','#1a4d88','#28589e',
             '#bae7ef','#2c58ad','#235797','#3590b1','#3d9ab1'}
    panels=[]
    grips=0
    for col,v in list(g.parts.items()):
        if col not in palette and col not in ('#808c8d','#e9bf33','#bf2858','#d26f35','#e0e1da'):
            continue
        rem=[]
        for t in v:
            if not len(t):
                rem.append(t)
                continue
            x,y,z=t[0,0]
            if -163.<x<-154.9 and -449.6<z<-432.7:
                if len(t)==20 and col in ('#e9bf33','#bf2858','#d26f35','#e0e1da'):
                    grips+=1
                    continue
                if len(t)==1 and col in palette:
                    panels.append(t[0].copy())
                    continue
                # Retain one post at each shared corner of the rail.
                if col=='#808c8d' and len(t)==12:
                    a=t.mean((0,1))
                    if abs(a[0]+155.13)<.001 and min(abs(a[2]+449.46),abs(a[2]+432.9))<.001:
                        if any(np.array_equal(b,t)for b in rem):
                            continue
            rem.append(t)
        if not rem:
            del g.parts[col]
        elif len(rem)!=len(v):
            g.parts[col]=rem
    assert len(panels)==70 and grips==4,(len(panels),grips)
    g.stats['North canteen | folded bouldering wall and independent grips']-=174
    g.begin('North canteen | folded climbing faces and fixed colour volumes')
    for j,t in enumerate(panels):
        x,y,z=t.mean(0)
        u=(-z-433.65)/15.02
        h=(y-.182)/12.738
        if h<.46-.241*u and u<.635:
            c='#c2c3d1' if j%3 else '#acb4c4'
        elif u>.553+.429*h:
            c='#b9c0cd' if j%4 else '#c6c7cd'
        elif .48+.426*h<u<.553+.429*h:
            c='#258dbe'
        elif h>.527 and u>.37+.813*(1.-h):
            c='#aeb4c0' if j%3 else '#9ea8b9'
        elif u<.069 and h<.35:
            c='#2984b8'
        elif (u>.39 and h<.593) or (.31*h<u<.266+.125*h and h<.727):
            c=('#183d8c','#14337a','#183c8c')[j%3]
        else:
            c=('#1b51a2','#1e5cb0','#1a4e9a','#224e9c')[j%4]
        g.raw(t,[[0,1,2]],c)
    def surf(u,y):
        z=-441.18-u
        for a,b,c in panels:
            q=np.linalg.solve(np.stack([(b-a)[1:],(c-a)[1:]],axis=1),[y-a[1],z-a[2]])
            if min(q)>-.0001 and q.sum()<1.0001:
                return (float(a[0]+q[0]*(b[0]-a[0])+q[1]*(c[0]-a[0])),y,z)
        raise ValueError((u,y))
    for u,y,r,colour in [(-4.811,7.916,.447,'#f3c623'),(-4.322,4.626,.223,'#efb825'),
                         (-3.97,4.453,.183,'#edb830'),(-.905,3.278,.249,'#1d487e')]:
        x,y,z=surf(u,y)
        g.orb(x+.087,y,z,r*.866,r*.963,r,colour,8,5)
    for u,y,r,col,shade in [(-2.375,4.184,.529,'#b61a65','#791445'),
                            (1.653,3.228,.387,'#b24024','#7a2b1d')]:
        x,y,z=surf(u,y)
        pts=[surf(u+q*r,y+h*r)for q,h in ((-.788,.667),(.578,.926),(.252,-1.084),(-.531,-.449))]
        p=[(X-.063,Y,Z) for X,Y,Z in pts]+[(x+.387,y+.062,z)]
        g.raw(p,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],col)
        g.raw(p,[(0,1,2),(0,2,3)],shade)
    # A low stone sill below the original glazed balustrade. The opening
    # next to the canteen facade stays clear.
    g.box(-155.131,.284,-441.18,.233,.207,16.727,'#93938e')
    for z,x in ((-449.46,-162.42),(-432.9,-159.52)):
        g.box((x-155.147)/2,.279,z,-155.147-x,.204,.234,'#a4a59e')


def _north_approach(s):
    g=s.static
    g.begin('North canteen | south curb, sheltered cycle bays and brick crossings')
    # Preserve the north-south lane beside 15 and the west crossing. The
    # southern paving in the earlier pass stopped at the bicycle wheels.
    block=box(-239.18,-414.94,-140.107,-407.66)
    edge=Polygon([(-225.3,-414.94),(-151.5,-414.94),(-151.5,-411.98),
                  (-152.71,-411.829),(-154.278,-411.659),(-155.841,-411.621),
                  (-221.562,-411.621),(-222.682,-411.867),(-223.83,-412.641)])
    road=block.difference(edge)
    g.poly(road,.206,'road:#73797c',.364)
    g.poly(edge,.229,'tile:#a6a6a2',.261)
    # Narrow terracotta ribbons and intermittent individual red pavers on
    # the grey apron. Keep the older apron and all its original junctions.
    for x in (-159.691,-153.824):
        g.flat(x,-424.195,.153,21.167,.215,'#bb8976')
    for z in (-421.761,-416.356,-429.949):
        g.flat(-156.978,z,10.245,.15,.219,'#b88570')
    for x in (-161.176,-158.672,-156.198,-152.884):
        for z in np.arange(-431.663,-415.451,3.673):
            g.flat(x,z,.237,.231,.219,'#b48370')
    g.flat(-160.372,-413.108,9.385,.142,.242,'#b28776')
    g.flat(-164.991,-414.024,.151,1.765,.246,'#ba8c73')
    g.flat(-164.991,-416.931,.152,4.039,.219,'#b1836d')
    for x,z in [(-162.327,-415.408),(-157.796,-419.658)]:
        g.disk(x,z,.32,.216,'#986f68',18)
        g.arc(x,z,.314,.228,.035,'#715956',n=18)
    # Original cycle groups stay inside the painted lines. The two long
    # landscaped strips are separated at a point aligned with the entrance.
    islands=[]
    for x,X in [(-218.842,-205.851),(-189.266,-165.823)]:
        pocket=box(x+.752,-414.232,X-.753,-413.583).buffer(.729,quad_segs=7)
        islands.append(pocket)
        g.poly(pocket,.345,'stone:#b2b4a7',.238)
        g.poly(pocket.buffer(-.149),.352,'lawn:#7f9346')
        for v in np.arange(x+1.22,X-.978,4.63):
            s.place('Way tree',v,.35,-414.119,v,.719+.075*cos(v))
        for j,v in enumerate(np.arange(x+.782,X-.661,.468)):
            s.place('Tuft',v,.347,-413.277,j,1.031+.05*sin(j))
            if j%5==2:
                s.place('Privet',v,.354,-413.691,1.432*j,.982+.056*cos(j))
        for v in (x+1.41,X-1.39):
            s.place('Garden disc lights',v,.349,-413.349,v,.992)
    for x,X in [(-214.09,-208.117),(-183.08,-176.197)]:
        g.border((x+X)*.5,-416.602,X-x,2.31,.217,.061,'#d5a236')
        for u in np.arange(x+.691,X,.785):
            g.flat(u,-415.719,.044,.506,.218,'#dca537')
    # Relocate only the low posts placed across the two cycle rows. The
    # previous longitudinal row crossed the bicycle stands.
    old=[]
    for i,(x,y,z,a,r) in enumerate(s.places['Low path light']):
        if abs(z+415.77)<.001 and -215<x<-166.:
            old.append(i)
    assert len(old)==11,len(old)
    for i,x in zip(old,[-216.131,-213.38,-210.37,-208.07,-187.51,-183.43,
                         -180.21,-177.12,-173.814,-170.089,-167.976]):
        s.places['Low path light'][i]=(x,.342,-414.736,0,.829)
    # Reproduce the visible rhythm of yellow markings and barriers without
    # inferring the present-day weight limit or any operating restriction.
    yellow='#d79f27'
    for z in (-424.429,-424.036):
        g.flat(-147.94,z,6.743,.135,.244,yellow)
    for z,x in ((-421.294,-149.786),(-418.781,-146.784)):
        g.disk(x,z,.339,.242,'#898885',20)
        g.arc(x,z,.326,.248,.038,'#565b59',n=20)
        for off in (-.15,-.05,.05,.15):
            g.flat(x+off,z,.026,.472,.255,'#686861')
    # The yellow box is set off the exposed red curb.
    yellowbox=box(-164.145,-411.147,-156.181,-407.946)
    g.border(-160.163,-409.5465,7.964,3.201,.218,.107,yellow)
    for sign in (-1,1):
        for j in range(6):
            x=-167.392+2.578*j
            q=LineString([(x,-411.147),(x+sign*3.201,-407.946)]).intersection(yellowbox)
            if q.length>.106:
                (x0,z0),(x1,z1)=q.coords[0],q.coords[-1]
                g.stroke(x0,z0,x1,z1,.224+.002*sign,.088,yellow)
    for j,z in enumerate((-411.073,-409.573,-408.11)):
        x=-154.866
        g.box(x,.216,z,.389,.043,.42,'#9c9b91')
        g.post(x,z,.22,.864,.092,STEEL,12)
        for y in (.691,.787):
            g.post(x,z,y,y+.054,.094,'#e0a827',12)
    for x,z in ((-163.512,-412.337),(-162.083,-412.691),(-160.728,-412.916)):
        g.post(x,z,.205,.324,.229,'#aea397',12)
        g.post(x,z,.32,.421,.165,'#c1baa9',12)
        g.orb(x,.558,z,.229,.216,.229,'skin:#c9c1b4',18,10)
    for j in range(17):
        x=-166.021-1.363*j
        for v in (x-.506,x+.506):
            g.post(v,-411.947,.222,.827,.031,STEEL,6)
            g.post(v,-411.947,.536,.643,.034,'#d8a539',6)
        g.box(x,.824,-411.947,1.078,.064,.063,STEEL)
    # The west strip ended 1.45 m short of the former south slab. Close the
    # rectangular notch seen beside the retained west crossing. Follow the
    # planted outer edge of the west forecourt in the 2019 photograph.
    g.poly(box(-226.746,-418.97,-225.3,-414.94),.182,'walk:#b3b5ae',.331)
    bed=box(-236.55,-474.671,-232.746,-423.846).buffer(.106,quad_segs=4)
    g.poly(bed,.143,'stone:#b3b4a9',.31)
    g.poly(bed.buffer(-.16),.149,'lawn:#77914e')
    for j,z in enumerate(np.linspace(-471.62,-426.114,8)):
        s.place('Braced sapling',-234.416,.146,z,j*1.429,1.226+.108*cos(j))
        for k in range(3):
            s.place('Privet',-233.545,.148,z-.764+.734*k,j+k*.716,.819+.058*k)
    for z in (-469.368,-446.497,-426.023):
        g.flat(-224.618,z,4.113,.104,.211,'#ac8b78')
        g.flat(-229.684,z,5.633,.104,.158,'#ac8b78')
    s.protect(edge,'North canteen south forecourt',.065)

def _portal(f,u,n):
    # Optical estimates only. Both old door sets were generated by centroid.
    # The standing opening here is tied to a specific wall segment.
    frame='#525f60'
    col='#c2c6c4' if n==1 else '#c8bca7'
    left,right=u-1.684,u+1.684
    for v in (left,right):
        f.fin(v,.276,2.923,-.329,.093,'#8a8a81')
    f.blade(u,2.923,-.319,.102,3.369,'#707875')
    _doors(f,u,3.291,.281,2.937,-.269,frame)
    f.box(u,.203,.761,4.42,.155,2.288,STONE)
    f.box(u,.181,2.005,4.497,.119,.235,'#a7a89e')
    reach=1.83 if n==1 else 1.585
    for k in (-1,1):
        f.box(u+k*1.833,1.636,.034,.302,2.859,.317,col)
        f.box(u+k*1.834,.422,.072,.321,.394,.337,'#888579')
        f.beam((u+k*1.852,2.427,.152),(u+k*1.852,2.961,reach-.054),.061,.088,'#767d7b')
    f.box(u,3.019,reach/2,4.737,.177,reach+.269,'#a2a7a1')
    f.box(u,3.149,reach/2+.031,4.801,.102,reach+.322,col)
    f.box(u,3.011,reach+.158,4.745,.034,.081,'#888c86')


def _dorm_wall(g,n,p,q):
    dx,dz=q[0]-p[0],q[1]-p[1]
    length=hypot(dx,dz)
    f=Face(g,(p[0]+q[0])/2,(p[1]+q[1])/2,dz,-dx)
    front=n==1 and f.nz>0
    gate=(n==1 and f.nz<0) or (n==10 and f.nz>0 and abs(f.z+172)<.01)
    u0=((ONE if n==1 else TEN)-f.x)*f.nz
    pitch=(H-.06)/6
    col='#b8c0c0' if n==1 else '#c2bdb2'
    if dz:
        col='#b2bbba' if n==1 else '#b4aea1'
    a,b=-length/2,length/2
    count=max(1,round((length-1.1)/(6.231 if dz else 3.523)))
    step=(length-1.033)/count
    width=1.522 if dz else min(2.427,step*.713)
    _sheet(f,a,b,-.177,.06,0.,'#858580')
    windows=0
    for i in range(6):
        floor=.06+i*pitch
        ceiling=floor+pitch
        y,Y=floor+.79,floor+2.748
        panes=[]
        if gate and i==0:
            panes=[(u0-1.684,u0+1.684,.28,2.923,True)]
        if front and i>0:
            # Align the new recessed lights with the surviving 6+6 open
            # balcony divisions, not with a uniform grid behind every pier.
            for k in range(6):
                for side in (-1,1):
                    u=side*(8.349+4.755*k)
                    panes.append((u-1.416,u+1.416,floor+.381,Y,False))
        else:
            for j in range(count):
                u=(j-.5*(count-1))*step
                if gate and i==0 and abs(u-u0)<2.17+width/2:
                    continue
                panes.append((u-width/2,u+width/2,y,Y,False))
        prev=a
        for j,(l,r,low,high,door)in enumerate(sorted(panes)):
            _sheet(f,prev,l,floor,ceiling,0.,col)
            _sheet(f,l,r,floor,low,0.,col)
            _sheet(f,l,r,high,ceiling,0.,col)
            if door:
                _portal(f,u0,n)
            else:
                windows+=1
                d=-.225 if front and i else -.167
                for v in (l,r):
                    f.fin(v,low,high,d,.011,'#8f958e')
                u=(l+r)/2
                f.blade(u,high,d,.027,r-l,'#6e7778')
                f.blade(u,low,d,.102,r-l,STONE)
                f.pane(u,low-.037,.102,r-l,.074,'#bbbdb7')
                f.pane(u,(low+high)/2,d,r-l,high-low,'#d8dcd5')
                split=u+(.143 if n==10 and j%2 else -.144 if n==10 else .0)
                for left,right in [(l+.031,split),(split,r-.031)]:
                    _sheet(f,left+.031,right-.031,low+.063,high-.562,d+.022,
                           ('pane:#3f5663','pane:#425965','pane:#4b6470')[(i*2+j)%3])
                    _sheet(f,left+.031,right-.031,high-.51,high-.057,d+.021,'pane:#516c7a')
                if front and i:
                    f.pane(u,low+.29,d+.042,r-l-.13,.412,'#bdbfb6')
            prev=r
        _sheet(f,prev,b,floor,ceiling,0.,col)
        if i and not front:
            f.pane(0,floor-.054,.027,length,.081,'#a7afad' if n==1 else '#d7d3c8')
    for l,r in ([(a,u0-1.684),(u0+1.684,b)] if gate else [(a,b)]):
        _sheet(f,l,r,.048,.594,.019,'#82817a')
        _sheet(f,l,r,.594,.661,.027,'#b6b6ac')
    return windows,int(gate)


def _blocks(g):
    out=[]
    for n,coords in [(1,[(-230,-21),(-160,-21),(-160,-3),(-230,-3)]),(10,TEN_SHAPE)]:
        g.begin('Dorm '+str(n)+' | corrected exterior and mapped wall opening')
        shape=Polygon(coords)
        assert shape.is_valid and shape.exterior.is_ccw
        points=list(shape.exterior.coords)
        stats=[_dorm_wall(g,n,a,b) for a,b in zip(points,points[1:])]
        assert sum(v for _,v in stats)==1
        out.append(sum(v for v,_ in stats))
        g.poly(shape,H+.002,'#9b9e98')
        lip=shape.buffer(.138,join_style=2).difference(shape.buffer(-.192,join_style=2))
        g.poly(lip,H+.247,'#c8c8be',.291)
        cap=shape.buffer(.157,join_style=2).difference(shape.buffer(-.227,join_style=2))
        g.poly(cap,H+.301,'#d1d0c4',.063)
        if n==1:
            # Close the end of each group of projecting balconies, which
            # previously read as a stack of unsupported slabs from the side.
            for sign in (-1,1):
                g.box(-195+34.893*sign,11.86,-2.238,.204,16.978,1.705,'#c2c9c5')
                for j in range(5):
                    y=3.526+j*3.35
                    for k in range(6):
                        u=-195+sign*(8.349+4.755*k-.752)
                        g.box(u,y+1.099,-1.369,3.116,.061,.057,'#b7c0c1')
                        for off in (-1.477,1.486):
                            g.box(u+off,y+.594,-1.392,.046,1.069,.064,'#adb5ad')
            # The projecting central crown originally had no return between
            # the upper windows and the elevated fascia below the roof.
            g.box(-195,20.311,-2.312,11.736,.238,1.793,'#c3c8c6')
            g.box(-195,20.398,-1.376,11.832,.113,.221,'#d5d8d4')
        else:
            for x in (-59.65,-53.23,-46.63,-40.14,-33.52,-26.89):
                g.box(x,20.017,-171.689,2.653,.243,.677,'#adaca5')
                g.box(x,20.188,-171.587,2.733,.124,.938,'#d6d7ce')
    return out


def _access(s):
    g=s.static
    g.begin('Dorm 1 and 10 | north link and eastern arm of the student court')
    # The original 1 building is south of the long east-west path. On the
    # map, its opening lies along the northern wall, opposite Heyi.
    link=unary_union([box(ONE-2.23,-27.675,ONE+2.23,-21.),
                      box(ONE-3.592,-24.29,ONE+3.592,-21.)])
    # At the other end of the housing group the 10 return faces 7. The
    # route joins the opposite side of the previous circular garden lane.
    road=box(-78.627,-158.117,-10.387,-153.972).difference(Polygon([
        (-87.1,-159.),(-76.1,-159.),(-74.27,-151.5),(-74.27,-45.),(-93.74,-45.),
        (-93.74,-151.5)]))
    approach=unary_union([box(TEN-2.016,-172,TEN+2.016,-156.093),
                          box(TEN-4.302,-172,TEN+4.302,-168.301),
                          box(-12.908,-185.84,-9.476,-156.337)]).difference(road)
    # The service lane joins the north-east vertical path on its east side.
    road=road.union(box(-12.907,-158.117,-9.476,-153.972))
    approach=approach.difference(road)
    for part in (link,approach,road):
        g.poly(part,.197,'walk:#b3b2a7' if part is not road else 'walk:#9f9d96',.346)
        boundary=part.difference(part.buffer(-.142,join_style=2))
        g.poly(boundary,.204,'stone:#c3c1b8')
    g.quad((-12.908,.197,-185.84),(-12.908,.047,-188.1),
           (-9.476,.047,-188.1),(-9.476,.197,-185.84),'walk:#afa99b')
    for x,z,Z,width in ((ONE,-27.294,-24.306,4.149),
                        (TEN,-167.92,-158.368,3.71),(-11.192,-185.5,-158.371,3.118)):
        for v in np.arange(z,Z,1.082):
            g.flat(x,v,width,.024,.209,'#979588')
    paths=unary_union([link,road,approach])
    ten=Polygon(TEN_SHAPE)
    lawns=unary_union([box(-68.991,-172.015,-22.,-158.092),box(-226.301,-24.497,-162.031,-21.)])
    lawns=lawns.difference(unary_union([paths,ten]))
    g.poly(lawns,.085,'lawn:#7b9054',.266)
    for x,X,z in [(-208.191,ONE-3.901,-22.577),(ONE+3.912,-181.807,-22.577),
                  (-59.708,TEN-4.716,-166.208),(TEN+4.903,-29.564,-166.208)]:
        pocket=box(x,z-.526,X,z+.526)
        assert paths.distance(pocket)>.156
        g.poly(pocket,.183,STONE,.143)
        g.poly(pocket.buffer(-.117),.198,'lawn:#708840')
        for j,v in enumerate(np.linspace(x+.481,X-.481,1+round((X-x-.82)/.605))):
            s.place('Privet',v,.198,z+.043*cos(j*1.741),j*2.117,.914+.117*sin(j))
    for j,x in enumerate((-65.552,-60.232,-55.911,-44.894,-39.178,-33.339,-27.162,-21.68)):
        z=-161.92+.342*sin(j*2.4271)
        assert paths.distance(Point(x,z))>.776 and ten.distance(Point(x,z))>2.6
        s.place('Way tree',x,.071 if x<-22 else -.104,z,j*2.487,.791+.068*cos(j*1.482))
    s.protect(paths,'Dorm 1 north and 10 south walks',.084)


def build(s):
    assert s.key=='xueyuan'
    old=_retire(s)
    _skin(s.static)
    _climbing(s.static)
    _north_approach(s)
    totals=_blocks(s.static)
    _access(s)
    s.notes.append(dict(section='North canteen and student blocks 1 and 10',source=FILE,
                       replaced=old,windowOpens=totals,doors=[[ONE,-21],[TEN,-172]]))
    out=[]
    for bid,code,title,target,eye,fov,aspect,key,note in DATA['views']:
        item=DATA['sources'][key]
        out.append(dict(id=bid,code='refine-obs-courtlife3-'+code,title=title,
                        target=target,eye=eye,fov=fov,aspect=aspect,url=item['url'],
                        sourceTitle=item['title'],description=note))
    return out


def catalog(byid,add,ref,pose):
    for bid,info in DATA['buildings'].items():
        b=byid[bid]
        b.update(facade=info['facade'],roof=info['roof'],limits=info['limits'])
        b['aliases']=list(dict.fromkeys(b.get('aliases',[])+info['aliases']))
        for key in info['sources']:
            item=DATA['sources'][key]
            codes=['SITE.XY.OBS-COURTLIFE3-'+v[1].upper()for v in DATA['views'] if v[0]==bid and v[7]==key]
            code=next((k for k in codes if k in b['sourceIds']),'COURTLIFE3.'+key.upper())
            ref(code,item['title'],item['url'],item['observation'],item['date'])
            if code not in b['sourceIds']:
                b['sourceIds'].append(code)
    ten=Polygon(TEN_SHAPE)
    byid['SS110'].update(bounds=list(ten.bounds),area=round(ten.area,2),foot=[dict(shell=TEN_SHAPE)])
    byid['ST101'].update(top=15.846,bounds=[-223.093,-475.,-158.88,-418.835])
