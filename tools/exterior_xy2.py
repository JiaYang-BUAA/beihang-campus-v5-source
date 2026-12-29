"""Xueyuan, the two sides of the New North court.

The through opening is on the outdoor deck of 13. Its soffit and daylit
opposite mouth are both visible from the garden. The lower gallery and
its stairs belong to observed_newnorth; do not cut or relocate them.
"""
from collections import Counter
from math import cos, sin, pi
from pathlib import Path
from types import SimpleNamespace
import json
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, box as rect
import site_residence
import observed_newnorth as courtyard
from sitekit import Geometry
from refine_xy import Face

FILE='evidence/exterior-xy2.json'
DATA=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))
XC, W, E = -82.945, -125.172, -40.718
SIDE15, SIDE13, STREET13 = -461.697, -390.094, -374.264
PITCH=3.86
HALF=9*PITCH
OPEN=3*PITCH
TOP, GROUND=25.172,.219
METAL, LIP, JOINT='#c8cfd1','#dee2df','#69757b'
FRAME, DARK, GLASS='#99a9b1','#414e52','#486d87'


def _retire_base(s):
    """Original indexed triangles remain untouched outside the three
    residence materials below. Identify whole window and trim solids by
    their 12-face runs, plus only three full-span vertical wall planes.
    The roof, the north street elevation and west outer faces are retained.
    """
    removed=Counter()
    def old(m,t,lo,hi,mid):
        if m==19:
            # The ground sill extends below terrain. Selecting by positive
            # height alone would leave a 0.695 m obstacle across the opening.
            group=((lo[:,1]>3.34)&(hi[:,1]<22.31) |
                   np.isclose(lo[:,1],-.255)|np.isclose(hi[:,1],.695))
        else:
            group=np.ones(len(t),bool)
        solids=t[group].reshape(-1,12,3,3)
        a,b=solids.min((1,2)),solids.max((1,2))
        assert np.allclose(abs(solids-a[:,None,None])*abs(solids-b[:,None,None]),0,atol=.00015)
        assert (a[:,0]>-140.16).all() and (b[:,0]<-25.72).all()
        assert (a[:,2]>-475.94).all() and (b[:,2]<-374.11).all()
        take=(b[:,0]>=-139.98)&(b[:,2]>=-475.74)
        mask=np.zeros(len(t),bool)
        mask[group]=np.repeat(take,12)
        if m==19:
            for z in (SIDE13,STREET13,SIDE15):
                wall=((hi[:,0]-lo[:,0]>110.)&(hi[:,1]-lo[:,1]>25.)&
                      (np.abs(lo[:,2]-z)<.001)&(np.abs(hi[:,2]-z)<.001))
                assert wall.sum()==2, (z,wall.sum())
                mask |= wall
        removed[m]+=int(mask.sum())
        return mask
    s.edit({19,23,24},old,'xy-north-inner-elevations-and-open-bay')
    # Only the short side runs now cross the four glazed entries. Keep
    # both upper roof screens and the guards around the lower courtyard.
    def old_rail(m,t,lo,hi,mid):
        q=(((lo[:,2]>-460.32)&(hi[:,2]<-460.26))|
           ((lo[:,2]>-391.71)&(hi[:,2]<-391.65)))
        q &= (lo[:,1]>.091)&(hi[:,1]<1.204)&(
             ((lo[:,0]>-124.55)&(hi[:,0]<-113.50))|
             ((lo[:,0]>-52.39)&(hi[:,0]<-41.34)))
        removed[22]+=int(q.sum())
        return q
    s.edit({22},old_rail,'xy-north-link-entrance-obstructions')
    assert removed=={19:18318,22:288,23:10020,24:18312},removed
    return dict(removed)


def _retire_overlays(s):
    """Match original window surrounds, entrance overlays and obsolete
    end screens exactly, keeping the other roofs, paths, doors and lights.
    observed_newnorth has already removed the 40 crossbars and four posts.
    """
    g=s.static
    class Parts(Geometry):
        def raw(self,v,f,mat):
            if self.section=='New North | aluminium returns, vents and casements':
                v=np.asarray(v)
                if v[:,2].max() < -475.42 or v[:,1].min() > 25.36:
                    return
            if self.section==courtyard.SECTION and np.ptp(np.asarray(v)[:,0])>70.:
                return  # original deck and approach slope
            super().raw(v,f,mat)
    probe=Parts(s.key)
    fake=SimpleNamespace(static=probe,d=s.d,b=s.b,notes=[],
                         place=lambda *a:None,kit=lambda *a:None,edit=lambda *a:None)
    site_residence.north(fake)
    probe.begin(courtyard.SECTION)
    courtyard._thresholds(fake)
    unavailable=Counter()
    n=0
    for col,rows in probe.parts.items():
        wanted=Counter(t.tobytes() for t in rows)
        lengths={len(k)//36 for k in wanted}
        keep=[]
        for t in g.parts[col]:
            if len(t) in lengths and wanted.get(key := t.tobytes(),0):
                wanted[key]-=1
                n+=len(t)
            else:
                keep.append(t)
        if keep:
            g.parts[col]=keep
        else:
            g.parts.pop(col,None)
        for k,count in wanted.items():
            if count:
                unavailable[(col,len(k)//36)]+=count
    assert unavailable=={('#9da6a7',12):40,('pier:#bfbbb2',44):2,('#7d8584',44):2},unavailable
    probe.stats['New North | aluminium returns, vents and casements']-=656
    assert sum(probe.stats.values())==n
    for k,count in probe.stats.items():
        g.stats[k]-=count
    frames=0
    for name,poses in s.places.items():
        if name.startswith(('North casement ','North transom ')):
            s.places[name]=[p for p in poses if p[0]<-139.98 or p[2]<-475.74]
            removed=len(poses)-len(s.places[name])
            frames+=removed
            s.counts[name]-=removed
    assert frames==1200,frames
    return n,frames


def _joints(f,u0,u1,y0,y1,d,cols,rows):
    for j in range(1,rows):
        f.pane((u0+u1)/2,y0+(y1-y0)*j/rows,d,u1-u0,.022,JOINT)
    for j in range(1,cols):
        f.pane(u0+(u1-u0)*j/cols,(y0+y1)/2,d+.005,.023,y1-y0,JOINT)


def _window(g,w,flip,open_light):
    """Reusable aluminium panel with real jamb returns, unequal casement
    widths and a raised transom. The narrow pane alternates between bays.
    """
    f=Face(g,0,0,0,1)
    a=w*.258
    b=flip*2*a*.205
    face=.221
    # The base plane at d=0 is already part of the host wall.
    for sign in (-1,1):
        f.pane(sign*(a+w/2)/2,0,face,w/2-a-.008,3.586,METAL)
        f.fin(sign*a,-.948,1.157,.038,face,'#697a83')
        f.pane(sign*(a+.024),.124,.242,.035,2.629,LIP)
        f.pane(sign*(w*.5-.009),0,.232,.016,3.572,JOINT)
    f.pane(0,-1.374,face,2*a,.852,'#bcc5ca')
    f.pane(0,1.481,face,2*a,.637,METAL)
    f.blade(0,1.158,.035,face,2*a,'#647782')
    f.box(0,-.964,.146,2*a+.029,.094,.281,'#b5c1c5')
    f.pane(0,.094,.055,2*a,2.103,'#4b7591' if flip==1 else '#547f97')
    f.pane((b+flip*a)/2,-.111,.089,abs(flip*a-b),1.599,'#344854')
    for x in (-a+.032,b,a-.032):
        f.pane(x,.109,.121,.061,2.06,FRAME)
    f.pane(0,.621,.143,2*a,.078,FRAME)
    f.pane(0,1.119,.136,2*a,.054,'#788b96')
    if open_light:
        x0,x1=sorted((b,-flip*a))
        f.pane((x0+x1)/2,.881,.091,x1-x0-.064,.371,'#253338')
        v=[f.p(x0,1.081,.155),f.p(x1,1.081,.155),
           f.p(x1,.731,.451),f.p(x0,.731,.451)]
        g.quad(*v,'#3d5a6c')
        f.box((x0+x1)/2,.732,.452,x1-x0,.052,.047,'#98a7b2')
        for x in (x0,x1):
            f.beam((x,1.081,.155),(x,.731,.451),.038,.034,'#aeb8be')
    for y in (-1.773,1.456):
        f.pane(0,y,.244,w-.019,.024,JOINT)


def _vent(g):
    f=Face(g,0,0,0,1)
    f.pane(0,0,.258,.857,3.581,DARK)
    for sign in (-1,1):
        f.box(sign*.432,0,.265,.038,3.585,.103,'#a1a8a8')
    for j in range(21):
        f.pane(0,(j-10)*.165,.293,.843,.037,'#8d9191')


def _angle(f):
    if f.nx:
        return -f.nx*pi/2
    return pi if f.nz<0 else 0


def _bay(s,f,u,y,width,index,level):
    flip=1 if index%2==0 else -1
    # Open lights are a visual sample, not a record of occupants.
    opened=(index+level*3)%7==3
    # Three common module widths and the two handednesses share instanced meshes.
    key=f'NN window {width:.3f} {flip} {int(opened)}'
    s.kit(key,lambda g:_window(g,width,flip,opened))
    s.place(key,*f.p(u,y,0),_angle(f))


def _grid(s,f,u,width,count,void=False):
    pitch=width/count
    s.kit('NN louvres',_vent)
    for i in range(count):
        x=u+(i+.5-count/2)*pitch
        for j in range(7):
            if void and j<2 and abs(x-u)<OPEN-.08:
                continue
            _bay(s,f,x,1.963+3.586*j,pitch,i,j)
            if i%2==0:
                v=x+pitch*.5
                if void and j<2 and abs(v-u)<OPEN-.08:
                    continue
                s.place('NN louvres',*f.p(v,1.963+3.586*j,0),_angle(f))
    # The horizontal ties interrupt the shafts after the second and fourth rows.
    for j in (2,4):
        f.box(u,.181+j*3.586,.271,width,.393,.135,'#c2cbd0')
        for i in range(2*count-1):
            f.pane(u+(i+1-count)*pitch/2,.182+j*3.586,.354,.019,.386,JOINT)


def _guard(f,width,d):
    """The existing roof surface and equipment are left in their old positions."""
    for h in (25.95,26.307,26.673):
        f.box(0,h,d,width,.036,.038,'#8a9598')
    for x in np.linspace(-width/2,width/2,round(width/2.34)+1):
        f.box(x,26.112,d,.039,1.178,.036,'#949d9f')


def _link(f,side,number):
    # The narrow glass recess between the projecting wing and the long
    # elevation is seen end-on in the night photograph and obliquely in VR.
    depth=-1.689
    span=42.227-HALF
    u=side*(HALF+span/2)
    f.pane(u,12.574,depth,span,25.132,'#345466')
    for x in (u-span/2,u+span/2):
        f.fin(x,.052,25.19,depth,.217,'#a3b1b7')
    f.blade(u,25.145,depth,.217,span,'#bfcacf')
    for i in range(6):
        x=u+(i-2.5)*span/6
        f.box(x,12.18,depth+.054,.056,24.02,.111,'#5b7583')
        for j in range(5):
            f.pane(x,5.88+3.586*j,depth+.029,span/6-.081,3.437,
                   ('#355669','#3b6173','#466f81')[(i+2*j)%3])
    for i in range(12):
        f.box(u,4.161+1.793*i,depth+.115,span,.076,.121,'#758993')
    for h in (4.065,7.65,11.237,14.824,18.411,22.,24.855):
        f.box(u,h,depth+.182,span,.295,.154,'#7d8f99')
    f.box(u,23.74,depth+.113,span,2.328,.157,METAL)
    _joints(f,u-span/2,u+span/2,22.571,24.872,depth+.218,6,2)
    # Recessed sill and stone threshold meet the original centre deck.
    stage=.25 if f.nz>0 else .225
    f.box(u,stage-.08,-.79,span+.032,.16,1.861,'tile:#b5b6b1')
    # A separate paired glazed entrance below the suspended canopy.
    f.box(u,1.759,depth+.311,4.121,3.064,.136,'#34505a')
    for i in range(5):
        f.box(u+(i-2)*1.015,1.81,depth+.407,.072,3.176,.084,'#8b999d')
    for y in (.344,2.81,3.391):
        f.box(u,y,depth+.441,4.171,.089,.099,'#a0a9aa')
    for x in (-.143,.143):
        f.bar((u+x,1.084,depth+.551),(u+x,1.974,depth+.551),.018,'#beccca')
        for y in (1.152,1.903):
            f.box(u+x,y,depth+.502,.043,.047,.131,'#bac8c7')
    f.box(u,4.006,depth+.291,span,.939,.197,'#3f5660')
    f.g.label(str(number),f.p(u,4.018,depth+.412),.795,'#f2f0de',
              'south' if f.nz>0 else 'north')
    f.box(u,5.237,.179,span+.445,.429,4.216,METAL)
    f.box(u,4.998,.389,span+.403,.088,3.741,'#7c8788')
    for i in range(6):
        f.pane(u+(i-2.5)*(span+.313)/6,5.237,2.302,.026,.407,JOINT)
    for x in (-2.211,0,2.211):
        f.g.post(*f.p(u+x,0.,1.082)[::2],4.869,5.004,.101,'#e5e0cd',8)


def _long(s,num):
    g=s.static
    z,ns=(SIDE15,1) if num==15 else (SIDE13,-1)
    f=Face(g,XC,z,0,ns)
    # Keep the 15 courtyard row continuous through the centre. On 13 only
    # the first two rows stop either side of the outdoor aperture.
    if num==13:
        for sign in (-1,1):
            f.pane(sign*(HALF+OPEN)*.5,12.611,.012,HALF-OPEN,25.126,METAL)
        f.pane(0,16.112,.012,2*OPEN,18.124,METAL)
    else:
        f.pane(0,12.611,.012,2*HALF,25.126,METAL)
    _grid(s,f,0,2*HALF,18,num==13)
    _guard(f,2*HALF-.847,-.67)
    for side in (-1,1):
        _link(f,side,num)
    f.box(0,25.259,.045,2*HALF,.277,.411,'#bfc7c9')


def _southern_opening(s):
    """Rebuild the return walls of the street-level opening, not an indoor
    corridor. The original courtyard soffit, deck and garden are untouched.
    """
    g=s.static
    # Street-facing counterpart. Keep a rim of the original silver reveals
    # and the roof. The first two storeys have no windows through the gap.
    street=Face(g,XC,STREET13,0,1)
    half=57.043
    for sign in (-1,1):
        street.pane(sign*(half+OPEN)*.5,12.611,.014,half-OPEN,25.126,METAL)
    street.pane(0,16.112,.014,2*OPEN,18.124,METAL)
    _grid(s,street,0,half*2,30,True)
    street.box(0,25.251,.04,half*2,.227,.423,'#bbc5c8')
    # The 13 entry opening has deep jambs, a broad horizontal beam and a
    # visible grid of downstands. A daylight gap is preserved all the way.
    span=2*OPEN
    depth=STREET13-SIDE13
    middle=(STREET13+SIDE13)*.5
    for f in (street,Face(g,XC,SIDE13,0,-1)):
        for side in (-1,1):
            f.box(side*(OPEN-.267),3.522,.199,.547,6.671,.363,'#c5cdd1')
            f.box(side*(OPEN-.527),3.16,.336,.054,6.012,.121,'#8b999d')
            _joints(f,side*(OPEN-.267)-.264,side*(OPEN-.267)+.264,.305,6.651,.39,1,5)
        f.box(0,6.678,.139,span,1.057,.413,'#c9d1d5')
        f.box(0,6.149,.153,span-1.063,.132,.47,'#9ca9ac')
        _joints(f,-OPEN+.056,OPEN-.056,6.195,7.176,.364,17,1)
    for sign in (-1,1):
        f=Face(g,XC+sign*(OPEN-.522),middle,-sign,0)
        f.box(0,3.265,-.191,depth,.191+6.098,.358,'#adb8bf')
        _joints(f,-depth/2,depth/2,.251,6.225,.015,12,5)
        f.box(0,.424,.038,depth,.392,.093,'#838e92')
    g.box(XC,6.904,middle,span,.619,depth,'#636f73')
    for x in np.linspace(XC-OPEN+.65,XC+OPEN-.65,8):
        g.box(x,6.357,middle,.634,.547,depth-.159,'#afb7b8')
    for z in np.linspace(SIDE13+.257,STREET13-.257,5):
        g.box(XC,6.36,z,span-1.132,.554,.544,'#a5aeb2')
    g.box(XC,.095,middle,span,.249,depth+.365,'tile:#b9bab4')
    for z in np.linspace(SIDE13+.587,STREET13-.467,10):
        g.flat(XC,z,span-.824,.019,.229,'#8f9595')
    for x in np.linspace(XC-OPEN+.631,XC+OPEN-.631,13):
        g.flat(x,middle,.022,depth,.232,'#979e9e')
    # Short edge to the existing ground. The shadowed distance to the
    # opposite road is not used to invent another path or a gate.
    g.quad((XC-OPEN+.51,.217,STREET13+.159),(XC-OPEN+.51,.035,STREET13+1.459),
           (XC+OPEN-.51,.035,STREET13+1.459),(XC+OPEN-.51,.217,STREET13+.159),
           'tile:#b2b3ae')
    s.protect(rect(XC-OPEN-.21,SIDE13-.29,XC+OPEN+.21,STREET13+1.49),
              'North court | exterior opening below 13')


def _wings(s,num):
    # Each end has six columns of paired casements across its face. The solid
    # panel wall turns the corner into the court, not across these windows.
    g=s.static
    depth,ns=(19.697,1) if num==15 else (15.038,-1)
    end=-442. if num==15 else -405.132
    for x,side in ((-132.586,1),(-33.304,-1)):
        # The previous deck stopped at the lower colonnade line. Fill
        # just the exposed strip between that slab and the return wall.
        corner=x+7.414*side
        g.box(corner+1.121*side,.046,end-ns*(depth/2-.032),2.275,.377,
              depth+.154,'tile:#b9bab6')
        for z0 in np.linspace(.48,depth-.43,round(depth/1.24)):
            g.flat(corner+1.141*side,end-ns*z0,2.192,.02,.245,'#9fa29b')
        p=Face(g,x,end,0,ns)
        _grid(s,p,0,14.81,6)
        p.box(0,25.279,.037,14.86,.26,.38,'#bbc3c6')
        _guard(p,14.29,-.424)
        # Plate joints and narrow slots run down the return beside the
        # recessed glass bay. The outer two thirds are almost entirely plain.
        f=Face(g,x+7.414*side,end-ns*depth/2,side,0)
        f.box(0,12.624,.063,depth-.07,25.132,.153,'#c6cfd5')
        _joints(f,-depth*.5+.046,depth*.5-.046,.229,25.16,.157,
                round(depth/1.293),20)
        f.box(0,.388,.138,depth-.044,.386,.155,'#9ba5aa')
        inner=ns*side
        for j in range(7):
            y=1.994+3.586*j
            for k in range(2):
                u=inner*(depth/2-1.181-k*2.047)
                f.pane(u,y,.187,1.413,2.141,'#365467')
                f.box(u,y+.436,.244,1.444,.062,.11,'#adb8b9')
                f.pane(u+.21,y,.269,.059,2.099,'#b3bfc5')
                f.box(u,y-1.086,.265,1.468,.11,.259,'#b9c3c5')
        f.box(inner*(depth*.5-4.3),12.664,.219,.275,24.989,.354,METAL)


def _east(s,num):
    g=s.static
    span=33.7655 if num==15 else 30.8681
    z=-458.8828 if num==15 else -389.6979
    # Right on a photograph looking west is toward the north (negative z).
    f=Face(g,-25.89,z,1,0)
    mid=-.613 if num==15 else 1.171
    w=15.44
    for a,b in ((-span/2,mid-w/2),(mid+w/2,span/2)):
        f.box((a+b)/2,12.699,.127,b-a,25.118,.289,METAL)
        _joints(f,a+.008,b-.008,.251,25.174,.288,round((b-a)/1.367),20)
        f.box((a+b)/2,.443,.192,b-a,.543,.23,'#a2a9aa')
    # Recesses run between the blank ends and the four-window core.
    _grid(s,f,mid,w,4)
    for sign in (-1,1):
        x=mid+sign*(w/2-.17)
        f.box(x,12.619,.269,.297,25.188,.282,'#a5b4bb')
    # Large blue number, smaller Chinese text and the fine English line.
    pos=(-span*.5+3.286 if num==15 else span*.5-3.251)
    ink='#174586'
    g.label(str(num),f.p(pos-1.342,4.713,.329),1.554,ink,'east')
    g.label('学生公寓',f.p(pos+.73,4.53,.331),2.365,ink,'east')
    g.label('STUDENT DORMITORY',f.p(pos+.73,4.104,.332),2.319,ink,'east')
    # A small door and flat canopy are visible in the photo of the 15 wing.
    if num==15:
        u=mid+1.927
        f.box(u,1.66,.32,2.079,2.91,.168,'#39546a')
        for t in (-.964,0,.964):
            f.box(u+t,1.681,.438,.057,2.82,.115,'#89999f')
        f.box(u,2.717,.431,2.016,.086,.112,FRAME)
        f.box(u,3.179,.717,2.837,.197,1.447,'#879293')
        f.box(u,3.281,.744,2.998,.077,1.565,'#bdc7c9')
        for off in (-.936,.936):
            f.beam((u+off,3.026,.294),(u+off,3.164,1.293),.06,.052,DARK)
    # Only the surveyed narrow space before the existing east lane is paved.
    g.box(-24.97,.09,z,2.133,.31,span-.072,'tile:#abb2b2')
    for j in range(int(span/.531)):
        g.flat(-24.97,z-span/2+.281+.531*j,2.084,.019,.254,'#7b8586')
    if num==15:
        g.box(-24.351,.717,-451.343,.174,1.039,18.318,'#b5aea3')
        g.box(-24.351,1.264,-451.343,.267,.081,18.397,'#d6cfc2')
        for q in np.linspace(-459.923,-442.753,15):
            g.box(-24.251,.743,q,.024,.972,.023,'#736f6b')
    s.protect(rect(-26.052,z-span/2,-23.716,z+span/2),'New North | east wing paving')



def _lane(s):
    """The east lane appears on the campus plan and the dated aerial.
    Its old end stopped opposite the return, 42 m short of the cross street.
    Close the two breaks to the real paved edges, without moving either
    of the two dorm footprints or designating a public access route.
    """
    g=s.static
    # The retired V2 north elevation of 12 left free-standing panes and
    # courses ahead of the V4 building. Do not touch its actual wall,
    # new windows at z=-388 or its entrance on the opposite side.
    counts=Counter()
    def detached(m,t,lo,hi,mid):
        q=((lo[:,0]>-12.06)&(hi[:,0]<61.26)&(lo[:,2]>-390.103)&
           (hi[:,2]<-389.973)&(lo[:,1]>.7)&(hi[:,1]<20.33))
        counts['window' if m==1 else 'course']+=int(q.sum())
        if m==0:
            curb=((lo[:,0]>-23.54)&(hi[:,0]<-15.66)&(lo[:,2]>-366.57)&
                  (hi[:,2]<-366.23)&(lo[:,1]>.091)&(hi[:,1]<.349))
            counts['curb']+=int(curb.sum())
            q |= curb
        return q
    s.edit({0,1},detached,'xy-12-retired-north-glazing-and-east-lane')
    assert counts=={'window':648,'course':60,'curb':24},counts
    g.begin('xy-ext | east lane junction between 12 and 13')
    # Slopes are anchored to the old 0.19 m road, 0.129 m pavers and
    # 0.10 m road crown. A narrow apron joins the elevated side court.
    road='road:#717879'
    g.poly(rect(-23.84,-408.419,-15.243,-370.211),.19,road,.337)
    corners=[(-23.84,.19,-370.211),(-23.604,.105,-366.178),
             (-15.603,.105,-366.178),(-15.243,.19,-370.211)]
    g.quad(*corners,road)
    for i,j in ((0,1),(3,2)):
        a,b=corners[i],corners[j]
        g.quad(a,b,(b[0],-.138,b[2]),(a[0],-.138,a[2]),road)
    g.quad((-15.243,.19,-413.768),(-15.243,.19,-408.596),
           (-4.91,.129,-408.596),(-4.91,.129,-413.768),'tile:#b6b8b0')
    for z in (-413.768,-408.596):
        g.quad((-15.243,.19,z),(-4.91,.129,z),(-4.91,-.141,z),(-15.243,-.141,z),'#a4a59d')
    for x in np.linspace(-14.38,-5.64,9):
        y=.19-(x+15.243)*.061/10.333
        g.flat(x,-411.178,.024,5.073,y+.009,'#949991')
    g.poly(rect(-26.119,-442.099,-23.842,-405.076),.227,'tile:#b7b8b2',.374)
    for z in np.arange(-441.791,-405.264,.564):
        g.flat(-24.995,z,2.214,.019,.235,'#899299')
    # The old building cut left an uncovered strip between the detached
    # pavement of 16 and the east lane. In the east panorama this is a
    # raised pavement with square tree pits, a low hedge and lawn beyond.
    g.poly(rect(-15.258,-454.207,-11.861,-413.764),.236,'tile:#b7b7ae',.39)
    g.poly(rect(-11.872,-454.217,-4.262,-413.768),.144,'lawn:#8da553',.328)
    g.box(-15.204,.108,-433.987,.129,.286,40.441,'#c4c2bd')
    for j,z in enumerate((-450.107,-443.083,-436.128,-429.136,-422.087,-415.993)):
        g.flat(-13.524,z+1.127,3.113,.232,.247,'#a77e71')
        g.flat(-14.004,z,1.328,1.369,.251,'#8b9091')
        for side in (-1,1):
            g.flat(-14.004+side*.645,z,.051,1.365,.257,'#6e7576')
        for dx in np.arange(-.532,.61,.137):
            g.flat(-14.004+dx,z,.044,1.221,.268,'#525e61')
        s.place('Way tree',-14.005,.263,z,j*.86,.699+.074*cos(2.36*j))
    for j,z in enumerate(np.arange(-453.621,-414.,.783)):
        s.place('Privet',-11.467,.16,z,j*.889,.969+.089*sin(j))
    for z in (-453.741,-414.285):
        for j in range(8):
            s.place('Privet',-10.766+.81*j,.163,z,j*.641,.957)
    for z in (-440.256,-429.945,-414.818):
        s.place('Garden disc lights',-24.814,.231,z,pi,1.035)
    # Flushed drains and stone kerbs follow the long, uninterrupted edge.
    for x in (-23.86,-15.21):
        g.box(x,.095,-389.277,.141,.256,38.112,'#b8b6ae')
    for z in (-440.63,-430.201,-419.217,-404.357,-393.36,-382.364,-372.24):
        g.flat(-23.364,z,.377,.871,.205,'#545f5e')
        for j in range(9):
            g.flat(-23.364,z+(j-4)*.091,.322,.026,.215,'#939991')
    for x,z in ((-20.189,-432.619),(-21.186,-431.673),(-19.083,-406.424)):
        g.disk(x,z,.354,.208,'#556063',18)
        g.arc(x,z,.287,.218,.039,'#969f9c',n=18)
    # The old cross street is still real asphalt. Reserve its width as well:
    # otherwise the nearest-point transplant at the tip lands in the road.
    s.protect(sh.union_all([rect(-24.11,-442.11,-15.073,-366.164),
                            rect(-26.91,-366.18,-11.78,-355.7),
                            rect(-15.26,-454.201,-4.27,-413.761),
                            rect(-15.24,-413.767,-4.92,-408.595)]),
              'East lane | continuous link between the two paved approaches')
    return dict(counts)

def _east_letters(g):
    # The two existing apertures were deliberately left unlettered. Viewed
    # from the garden the B and C are reversed, just like D on the west.
    edge,side,_=courtyard.SIDES[1]
    x=edge+side*1.951
    for (z,direction),(letter,col) in zip(courtyard.FLIGHTS,(('B','#148963'),('C','#cd882e'))):
        front=z+direction*.386
        g.label(letter,(x,1.215,front),.713,col,'east')
        for offset in (-.23,.23):
            g.box(x,.766,front+direction*offset,.063,.143,.059,'#626968')


def _garden(s):
    # The summer panorama shows taller flowering drifts around the two
    # forks. Use the actual paving outlines and tree basins as exclusions.
    stones=[]
    for t in s.static.parts['#c1beb3']:
        x,y,z=t[0,0]
        if len(t)==12 and -111.54<x<-54.46 and -446.33<z<-404.11 and -3.25<y<-1.52:
            stones.append(Polygon(t.reshape(-1,3)[:,[0,2]]).convex_hull)
    assert len(stones)==124
    rng=np.random.default_rng(13152019)
    xy=np.mgrid[-110.35:-55.77:.638,-445.26:-405.12:.638].reshape(2,-1).T
    xy+=rng.uniform(-.133,.133,xy.shape)
    trees=[sh.Point(x,z).buffer(.782,quad_segs=4) for x,y,z,_,_ in s.places['Braced sapling']
           if -112<x<-54 and -446<z<-402]
    path=sh.union_all(stones)
    avoid=sh.union_all([path.buffer(.581,quad_segs=3),*trees])
    drift=path.buffer(3.43,quad_segs=4)
    x,z=xy.T
    ok=sh.intersects_xy(drift,x,z)&~sh.intersects_xy(avoid,x,z)
    # The west mound stays a lawn, as in the courtyard panorama.
    ok &= (x>-91.17)|(z<-431.25)
    for i,(u,v) in enumerate(xy[ok]):
        s.place('New North flower spikes',u,float(courtyard._level(u,v)),v,
                i*2.399,1.062+.214*sin(5.943*i))
    return int(ok.sum())


def build(s):
    if s.key!='xueyuan':
        return []
    overlay,frames=_retire_overlays(s)
    old=_retire_base(s)
    s.static.begin('xy-ext | 13 and 15 courtyard openings and glazed links')
    for n in (13,15):
        _long(s,n)
        _wings(s,n)
        _east(s,n)
    _southern_opening(s)
    _east_letters(s.static)
    flowers=_garden(s)
    junction=_lane(s)
    for row in s.entries:
        if row.get('code')=='refine-xy-13':
            row.update(target=[-119.935,4.833,-390.498],eye=[-113.264,2.114,-403.253],
                       fov=48,description='13 公寓院内一侧，两翼和中间楼体之间的玻璃入口上方有平挑雨篷。')
        if row.get('code')=='refine-xy-15':
            row.update(target=[-25.681,5.18,-446.642],eye=[-16.611,2.13,-441.081],
                       fov=50,description='15 学生公寓的蓝色楼号位于东侧临路墙面。下方是矮墙，玻璃门上有小雨篷。')
    s.notes.append(dict(section='Xueyuan | New North street-level aperture and elevations',
                        evidence=FILE,replacedBaseTriangles=old,replacedOverlayTriangles=overlay,
                        retiredFrameInstances=frames,flowerTufts=flowers,eastLaneRetired=junction,
                        windowInstances=sum(v for name,v in s.counts.items() if name.startswith('NN window ')),
                        note='13 公寓的架空门洞朝向上层平台。15 公寓同一位置为连续排窗。保留下沉庭院的标高、楼梯、柱廊和草坡。'))
    return [dict(id=id,title=title,code='refine-obs-extxy2-'+code,
                 target=t,eye=e,fov=fov,aspect=aspect,
                 url=DATA['sources'][source]['url'],
                 sourceTitle=DATA['sources'][source]['title'],description=note)
            for id,title,code,t,e,fov,aspect,source,note in DATA['views']]


def catalog(byid,add,ref,pose):
    b13,b15,court=byid['SS113'],byid['SS115'],byid['XY-NORTH']
    b13.update(facade='13 公寓临庭院的中部是挑空门洞，梁底有方格。两翼与主楼之间是玻璃连廊。',
               entryInfo='从下沉院看，13 公寓的架空门洞在上层平台。门洞下面另有一层圆柱廊。',
               limits='门洞两端按全景和总务部照片对照。进深、梁格、外墙分缝及入口宽度为估计。')
    b15.update(facade='15 公寓临院一侧有七排窗，窗间是分段的深色百叶，东端临路墙面上有蓝色楼号。',
               entryInfo='15 公寓在下沉院北侧，院内转角处可见玻璃门厅和雨篷。',
               limits='沿用现有楼体定位。窗扇开启角度、雨篷尺寸与转角玻璃分格均为估计。')
    court['facade']='13 公寓在南，中央有架空门洞。15 公寓在北，七排窗一直延伸到楼下平台。环绕庭院的四道折返楼梯旁有彩色字母。'
    for number,b in ((13,b13),(15,b15)):
        row=next(v for v in b['near'] if v[3].get('code')=='refine-obs-extxy2-court'+str(number))
        b['view']=row[1:3]
        b['siteLens']=dict(fov=row[3]['fov'],aspect=row[3]['aspect'])
        court['near'].append(row)
