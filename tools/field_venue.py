"""Exterior at the Olympic gym, Xueyuan Road. Readings are in field-venue.json.

Work is confined to the front shell and forecourt. The inherited roof, the
two public sculptures, their plinths and the two return stairs are retained.
"""
import os
from math import sin, cos, radians, pi, atan2
from collections import Counter
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon, box as rect
import td_signs
from sitekit import ROOT, read, parts, tri
from refine_xy import Face

SOURCE=read(ROOT/'evidence/field-venue.json')
STEEL='steel:#afb8be'
EDGE='#7b8893'
WARM='#d4cab9'


def _subset(lo,hi,x,X,y,Y,z,Z):
    return ((lo[:,0]>x)&(hi[:,0]<X)&(lo[:,1]>y)&(hi[:,1]<Y)&
            (lo[:,2]>z)&(hi[:,2]<Z))


def _remove(s):
    total=Counter()
    def cut(m,t,a,b,mid):
        if m==0:
            # Fourteen box treads inside the middle of the broader side flights.
            remove=_subset(a,b,169.99,202.01,.28,4.28,61.,70.15)
        elif m==59:
            # Side treads, planted bands and old upright sign only. In
            # particular the two sculpture plinths finish north of z=58.33.
            steps=_subset(a,b,148.451,223.549,-.001,5.52,58.67,70.29)
            slot=_subset(a,b,161.23,210.77,13.01,15.19,70.88,71.78)
            lateral=((_subset(a,b,160.86,160.891,9.69,12.42,77.91,92.17)|
                      _subset(a,b,211.11,211.14,9.69,12.42,77.91,92.17)))
            rear=_subset(a,b,150.21,221.82,9.69,12.42,92.652,92.682)
            panels=(_subset(a,b,139,235,4.25,19.2,92.707,92.725)|
                    _subset(a,b,160.91,160.945,4.34,19.22,77.25,92.733)|
                    _subset(a,b,211.065,211.082,4.34,19.22,77.25,92.733))
            remove=steps|slot|lateral|rear|panels
        elif m==60:
            # The flat 50.1 m ribbon becomes an actual recessed 9-bay slot.
            slot=_subset(a,b,160.94,211.06,13.13,15.08,71.04,71.72)
            lateral=(_subset(a,b,160.901,160.914,9.73,12.38,77.91,92.17)|
                     _subset(a,b,211.089,211.099,9.73,12.38,77.91,92.17))
            rear=_subset(a,b,150.24,221.77,9.73,12.38,92.69,92.702)
            remove=slot|lateral|rear
        total[m]+=int(remove.sum())
        return remove
    s.edit({0,59,60},cut,'PT103 north apron, nine clerestory bays and paired side windows')
    assert dict(total)=={0:168,59:1714,60:50}, total
    # The former 0.65 m connector is superseded by the full-width top tread.
    g=s.static
    tiles=g.parts['#bbbbb6']
    old=[i for i,q in enumerate(tiles)if len(q)==12 and
         np.allclose(q.min((0,1)),[169.9755,.0245,70.13],atol=.001) and
         np.allclose(q.max((0,1)),[202.0245,4.3935,70.812],atol=.001)]
    assert len(old)==1,old
    del tiles[old[0]]
    if not tiles:del g.parts['#bbbbb6']
    return dict(total)


def _slit(g):
    g.begin('Gym | turned nose with nine deeply recessed lights')
    edges=np.linspace(160.95,211.05,10)
    # The outer vertices coincide with the retained folded aluminium shell.
    # A long soffit, sloping sill and short dividers stand forward of the glass.
    bot,top=13.140,15.067
    z0,z1=71.712,71.043
    back=72.975
    for i,(x,X) in enumerate(zip(edges,edges[1:])):
        g.quad((x,bot,z0),(x,13.403,back),(X,13.403,back),(X,bot,z0),'#a5afba')
        g.quad((x,top,z1),(X,top,z1),(X,14.964,back),(x,14.964,back),'#747f8c')
        g.box((x+X)*.5,14.180,back+.043,X-x-.014,1.628,.115,'#202f3c')
        for j in range(3):
            mx=x+(X-x)*(j+.5)/3
            g.box(mx,14.178,back-.022,(X-x)/3-.063,1.508,.037,
                  ('pane:#294762','pane:#29465d','pane:#33495f')[(j+i*2)%3])
        for u in [x+(X-x)/3,x+2*(X-x)/3]:
            g.box(u,14.184,back-.069,.049,1.539,.09,EDGE)
        for y in (13.435,14.865):
            g.box((x+X)/2,y,back-.067,X-x-.169,.08,.088,'#97a6b4')
        # Metal lip below each group carries the same finish as the upper roll.
        for y,z,Y,Z,colour in [(13.145,71.663,13.159,71.725,'#afb9bc'),
                                (13.159,71.725,13.398,72.798,'#c5cbcf')]:
            g.quad((x+.067,y,z),(x+.067,Y,Z),(X-.067,Y,Z),(X-.067,y,z),colour)
    for i,x in enumerate(edges):
        w=.088 if i in (0,9) else .174
        x=max(160.95+w*.5,min(211.05-w*.5,x))
        contour=[(13.102,71.675),(15.108,70.999),(15.028,73.094),(13.344,73.094)]
        ring=[(x-w/2,y,z)for y,z in contour]
        opposite=[(x+w/2,y,z)for y,z in contour]
        g.quad(*ring,'#8e99a3')
        g.quad(*reversed(opposite),'#a6b1b8')
        for j in range(4):
            k=(j+1)%4
            g.quad(ring[j],opposite[j],opposite[k],ring[k],STEEL if j==0 else '#8a979e')
    # Recessed round lights follow the bottom two profile facets.
    for row,(ay,az,by,bz,num) in enumerate(((8.61,77.27,9.390,75.503,6),
                                              (10.552,73.884,11.965,72.483,9))):
        y,z=(ay+by)/2,(az+bz)/2
        length=np.hypot(by-ay,bz-az);dir=np.array([0,(bz-az)/length,-(by-ay)/length])
        for x in np.linspace(164.7,207.3,num):
            p=np.array([x,y,z]);r=.193 if not row else .122
            g.pipe(p-.025*dir,p+.041*dir,r,STEEL,12)
            g.pipe(p+.038*dir,p+.049*dir,r*.71,'#e5dbc7',12)


def _shoulder(g):
    g.begin('Gym | wing ends, curved blue windows and external landing')
    # Work outward from the re-entrant corner. The outer edge of the pane
    # is an oblique tangent to a circular return, not a rectangular corner.
    for side in (-1,1):
        edge=186+side*25.05
        for north in [True,False]:
            def point(u,y,d):
                if north:return edge+side*u,y,92.74-d
                return edge+side*d,y,92.74-u
            cx=8.856 if north else 8.612
            rad=1.272
            aperture=Polygon([(.904,14.688),(cx,14.688),
                *[(cx+rad*cos(a),13.416+rad*sin(a))
                  for a in np.linspace(pi/2,-1.004,19)[1:]],
                (3.807,9.298),(.904,9.298)])
            def sheet(shape,d,c):
                for piece in parts(shape):
                    v,ix=tri(piece)
                    verts=[point(u,y,d)for u,y in v]
                    g.raw(verts,ix,c)
            # A complete dark gasket remains behind the slotted outer glazing.
            sheet(aperture.buffer(.081,quad_segs=2,join_style='mitre'),.093,'#374a57')
            for j in range(7):
                x=.923+1.361*j
                for k in range(4):
                    y=9.32+1.351*k
                    cell=aperture.intersection(rect(x,y,x+1.325,y+1.313))
                    sheet(cell,.118,('pane:#28617d','pane:#275c79','pane:#275e7c','pane:#2c637c')[(j*3+k)%4])
            # The return still has a shallow curved tail beyond the corner
            # of the straight metal cladding. Continue only across the flat face.
            if north:
                for j,y in enumerate(np.arange(5.48,18.8,1.04)):
                    end=np.interp(y,[5.48,8.61,9.39,10.55,11.965,13.14,15.9,16.876,17.7,18.32,18.718,18.94],
                                 [15.37,15.37,17.083,18.702,20.103,20.874,21.66,21.51,21.06,20.28,19.29,18.02])
                    g.quad(point(.031,y,.041),point(end-.18,y,.041),
                           point(end-.18,y+.031,.041),point(.031,y+.031,.041),'#798997')
                for j,u in enumerate(np.arange(1.39,20.1,1.39)):
                    high=np.interp(u,[1.,15.37,17.0,18.0,19.10,20.48],[18.91,18.91,18.92,18.90,18.64,18.11])
                    low=np.interp(u,[1.,15.20,15.3,17.,18.71,20.4],[4.44,4.44,8.635,9.52,10.66,12.58])
                    if u<15.3:low=4.48
                    g.quad(point(u,low,.047),point(u+.029,low,.047),
                           point(u+.029,high,.047),point(u,high,.047),'#818d95')
            else:
                # Cladding seams stop at the side boundaries.
                for y in np.arange(5.48,18.8,1.04):
                    g.quad(point(.039,y,.028),point(15.47,y,.028),
                           point(15.47,y+.023,.028),point(.039,y+.023,.028),'#89949e')
                for u in np.linspace(1.27,14.54,10):
                    g.quad(point(u,4.53,.034),point(u+.022,4.53,.034),
                           point(u+.022,18.911,.034),point(u,18.911,.034),'#8a949d')
        # Side landing to the west can be seen from the hall-to-hall bridge.
        if side==-1:
            x=149.66
            g.box(x,7.518,91.846,2.232,.248,1.849,'#b8c0c6')
            g.box(x,8.782,92.533,1.573,2.403,.196,'#538199')
            for j in (-.789,0,.789):
                g.box(x+j,8.806,92.41,.081,2.494,.146,STEEL)
            for h in (7.719,9.773,10.046):g.box(x,h,92.399,1.686,.095,.123,STEEL)
            for j in (-1.073,0,1.073):g.post(x+j,90.965,7.576,8.684,.038,STEEL)
            for y in (7.83,8.141,8.419,8.678):
                g.box(x,y,90.965,2.21,.043,.044,STEEL)
                g.box(x-1.075,y,91.86,.046,.053,1.901,STEEL)
            # Down-flight seen between the bridge and the shell.
            for j in range(18):
                y=7.654-j*(7.654-4.401)/18
                g.box(x+.518,y-.067,90.781-j*.301,1.074,.142,.311,'#adb5ba')
            for dx in (-.027,1.063):
                g.beam((x+dx,7.557,90.91),(x+dx,4.208,85.46),.077,.19,EDGE)
                for j in range(4):
                    g.post(x+dx,90.813-j*1.774,7.56-j*1.058,8.609-j*1.058,.023,STEEL,6)
                g.beam((x+dx,8.644,90.943),(x+dx,5.327,85.398),.056,.066,STEEL)


def _threshold(g):
    g.begin('Gym | threshold strips and lettering')
    for j in range(9):
        x=186+(j-4)*50.1/9
        for du in np.linspace(-2.668,2.668,5):
            g.box(x+du,6.199,76.972,.095,3.604,.104,'#c2cacb')
            g.box(x+du,7.351,76.876,.051,1.065,.024,'#bac6ca')
        for y in (4.48,6.904,7.862):
            g.box(x,y,76.9,5.428,.078,.124,'#acb6ba')
        if j in (0,8):
            g.box(x,7.337,76.793,2.45,.834,.104,WARM)
            td_signs.text(g,'观众入口',(x,7.403,76.726),1.774,'#343d42','north')
            # Small lower band only. The second line is too small to identify.
            g.box(x,7.083,76.729,1.893,.031,.036,'#86786f')
    for x in np.linspace(160.995,211.005,10):
        g.box(x,6.407,76.987,.157,4.025,.353,'#c1ccd0')
    for y in (4.445,7.968,8.367):
        g.box(186,y,77.039,50.205,.126,.394,'#b4bdc2')

def _stairs(g):
    g.begin('Gym | broad front steps, planted notches and rails')
    # The two sculptures stand clear of the front step and the inscription.
    # Heights are tied to the inherited plinth and plaza rather than assuming
    # the same number of risers as on the pool landing.
    z0,z1,base,top=60.214,70.8,.235,4.4
    N=24;run=(z1-z0)/N;rise=(top-base)/N
    bands=[(147.41,173.66),(176.51,195.49),(198.34,224.59)]
    for k in range(N):
        z=z0+k*run; y=base+(k+1)*rise
        for a,b in bands:
            x=(a+b)*.5; w=b-a
            # One tread, one face and a narrow contrasting nosing. Retain
            # only the exposed side triangles along the planter recesses.
            g.quad((a,y,z),(a,y,z+run),(b,y,z+run),(b,y,z),
                   ('#bfb1a1','#c4b6a6','#c2b4a3')[k%3])
            g.quad((a,y-rise,z),(a,y,z),(b,y,z),(b,y-rise,z),'#a19082')
            g.box(x,y-.018,z-.013,w,.041,.052,'#cbbeae')
            for u in (a,b):
                g.quad((u,.044,z),(u,.044,z+run),(u,y,z+run),(u,y,z),'#968c80')
            for u in np.arange(a+(1.57 if k%2 else .81),b-.171,1.57):
                g.flat(u,z+run/2,.011,run-.095,y+.0045,'#908a83')
    for a,b in [(173.66,176.51),(195.49,198.34)]:
        mid=(a+b)/2
        def level(z):return base+(z-z0)*(top-base)/(z1-z0)
        for i in range(3):
            za=z0+i*8*run;zb=za+8*run
            z=(za+zb)*.5
            # Three inset planted strips on the pitch of the steps.
            # The thin border sits on the sloping retaining walls.
            for x0,x1 in [(a+.005,a+.196),(b-.196,b-.005)]:
                for x in (x0,x1):
                    g.quad((x,.027,za),(x,.027,zb),
                           (x,level(zb)+.319,zb),(x,level(za)+.319,za),'#b48e7f')
                g.quad((x0,level(za)+.319,za),(x0,level(zb)+.319,zb),
                       (x1,level(zb)+.319,zb),(x1,level(za)+.319,za),'#d7c2ac')
            for p in (za+.124,zb-.121):
                y=level(p)+.284
                g.box(mid,(y+.173)/2,p,b-a-.028,y-.173,.265,'#bf9989')
                g.box(mid,y+.015,p,b-a-.392,.043,.257,'#dad1bf')
            for j,col in enumerate(('#608441','#668b44','#678943')):
                x=a+.192+j*(b-a-.384)/3
                x1=x+(b-a-.384)/3
                v,V=za+.218,zb-.224
                g.quad((x,level(v)+.229,v),(x,level(V)+.229,V),
                       (x1,level(V)+.229,V),(x1,level(v)+.229,v),col)
        # Two lamps per bed at the high end.
        for offset in (-.743,.743):
            x=mid+offset
            g.post(x,69.138,level(69.138)+.188,5.483,.045,EDGE)
            g.box(x,5.295,69.147,.386,.341,.217,'#7d8685')
            g.box(x,5.318,69.031,.308,.239,.044,'#ebe0bd')
    for x in (154.59,170.371,201.629,217.41):
        for j in [0,6,12,18,23]:
            y=base+(j+1)*rise
            v=z0+(j+.47)*run
            g.post(x,v,y-.017,level(v)+1.126,.038,STEEL)
        g.pipe((x,base+1.111,z0-.033),(x,top+1.149,z1+.064),.052,STEEL,8)
    for x in (147.367,224.633):
        for j in (0,6,12,18,23):
            y=base+(j+1)*rise
            g.box(x,y+.508,z0+(j+.5)*run,.11,1.057,.097,STEEL)
        for y in (.181,.443,.704,.963):
            g.beam((x,base+y+.082,z0),(x,top+y+.082,z1),.05,.061,STEEL)


def _sign(g):
    g.begin('Gym | sloped granite name stone')
    # The bronze lettering slants with the slab and is raised clear of it.
    w=12.215;L=186-w/2;R=186+w/2
    low,hi,y0,y1=57.943,59.486,.553,2.447
    g.box(186,.386,59.067,w+.42,.307,2.345,'#583e3d')
    g.box(186,.536,59.042,w+.209,.079,2.284,'#85544e')
    p=[(low,y0),(hi,y1),(60.04,y1),(60.04,y0)]
    for x in (L,R):
        g.quad(*[(x,y,z)for z,y in p],'#9c584f')
    for i in range(4):
        z,y=p[i];Z,Y=p[(i+1)%4]
        g.quad((L,y,z),(L,Y,Z),(R,Y,Z),(R,y,z),('#ab6158','#b87568','#834c42','#80564e')[i])
    a=atan2(hi-low,y1-y0)
    class Tilt:
        def raw(self,v,f,mat):
            x,y,z=np.array(v).T
            g.raw(np.c_[x+186,(y0+y1)*.5+y*cos(a)-z*sin(a),
                        (low+hi)*.5+y*sin(a)+z*cos(a)],f,mat)
    font=os.environ.get('CAMPUS_MOTTO_FONT','C:/Windows/Fonts/STXINGKA.TTF')
    if not Path(font).is_file():font=None
    for i,char in enumerate('北航体育馆'):
        x=(2-i)*2.254
        td_signs.text(Tilt(),char,(x+.018,.003,-.022),1.488,'#673b30','north',font)
        td_signs.text(Tilt(),char,(x,.044,-.052),1.476,'#edbd62','north',font)
    for j in range(8):
        x=180.667+j*1.522
        g.box(x,.286,57.448,.284,.119,.427,EDGE)
        g.box(x,.377,57.486,.207,.104,.355,'#505453')
        g.box(x,.443,57.529,.161,.037,.191,'#daccaf')


def _plaza(s):
    g=s.static;g.begin('Gym square | paving joints and bollards')
    # The previous centre row had four trunks in the unobstructed apron.
    # Retain each tree as one rigid group and move it to a gap on the edge.
    moves=[(198.902,50.795,182.212,31.875),(198.76,59.593,111.317,30.169),
           (216.91,49.886,151.83,30.671),(216.427,59.446,205.12,30.927)]
    for oldx,oldz,x,z in moves:
        for n in (3,4):
            a=s.inst[n]
            indices=np.flatnonzero((abs(a[:,0]-oldx)<.002)&(abs(a[:,2]-oldz)<.002))
            assert len(indices)==1,(oldx,oldz,n)
            a[indices[0],[0,2]]=[x,z]
    # Existing stripes occupy a single sparse row across the through lane.
    def marks(m,t,a,b,mid):
        return _subset(a,b,90.95,224.05,.236,.263,39.49,48.51)
    s.edit({15},marks,'Gym square | replace markings crossing side driveway')
    for lo,hi in ((89.28,126.51),(143.2,229.34)):
        for z0,gap in [(39.14,2.731),(49.696,2.651)]:
            end=hi if z0<45 else hi-4.73
            cols=round((end-lo)/gap)
            dx=(end-lo)/cols
            for j in range(cols+1):
                x=lo+j*dx
                if abs(x-186)<4.85:continue
                g.flat(x,z0+2.324,.083,4.649,.251,'#eee9d9')
                if x+dx<end+.01 and abs(x+dx-186)>4.85:
                    g.flat(x+.5*dx,z0,dx-.094,.075,.251,'#f0ebd8')
    for i,x in enumerate(np.arange(91.137,229.2,2.81)):
        if 125.1<x<143.1 or abs(x-186)<3.6 or i in (5,6,22,45):continue
        z=37.996
        g.post(x,z,.212,.38,.195,'#9a8c7e',10)
        g.orb(x,.601,z,.265,.27,.265,'skin:#b39f8e',10,6)
    for z in (54.57,55.639,56.707,57.786,58.824,59.915):
        for a,b in [(145.887,163.91),(167.63,179.211),(192.93,204.174),(207.97,229.539)]:
            g.flat((a+b)/2,z,b-a,.027,.246,'#aea598')


def build(s):
    assert s.key=='xueyuan'
    removed=_remove(s)
    g=s.static
    _slit(g);_shoulder(g);_threshold(g);_stairs(g);_sign(g);_plaza(s)
    s.notes.append(dict(section='Gym | northern facade and apron',
                        notice='Replaced front stair and specific openings based on publicly visible exterior views.',
                        removed=removed,evidence='evidence/field-venue.json'))
    result=[]
    for code,title,t,e,f,a,key,note in SOURCE['views']:
        src=SOURCE['sources'][key]
        result.append(dict(id='PT103',code='refine-obs-fieldvenue-'+code,title=title,
                           target=t,eye=e,fov=f,aspect=a,description=note,
                           url=src['url'],sourceTitle=src['title']))
    return result


def catalog(byid,add,ref,pose):
    b=byid['PT103']
    b['facade']='北侧银灰色外壳向下卷起，下方的九格横窗和深窗台藏在挑檐里。正面石阶中间是斜置的馆名石，外侧两组折梯通到翼墙的门口。'
    b['limits']='北窗分格、斜撑、翼墙转角、门廊和台阶参照校方全景及北侧照片。分格深度、石材、灯具、树位和车位线依比例估计。南面与远端保留原模型。'
    b['aliases']=list(dict.fromkeys(b.get('aliases',[])+['奥运举重馆','举重馆','北航体育馆北门','学院路体育馆']))
