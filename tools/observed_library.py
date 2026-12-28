"""Photo-registered details of the old campus library.

No new outside door on the west or north wing is inferred. The north archive
and academic hall remain separate records. The local coordinates use metres.
"""
from collections import Counter
from math import cos, sin, pi
from types import SimpleNamespace
import numpy as np
from shapely.geometry import Point, box
from shapely.ops import unary_union

from sitekit import ROOT, read, Geometry, parts, tri
from refine_xy import Face
import final_xy

DATA = ROOT/'evidence'/'observed-library.json'
PALE, TRIM = '#d2d4cf','#abb4b7'
METAL, DARK = '#869595','#354453'
WHITE = '#eaebe2'
BLUE = '#316884'


# Retire the obsolete flat trim, small triangular windows, the V3 wedges,
# and the much narrower V4 panels covering them. The south stone, main
# shell, all three roof shapes, and east/west footprints remain intact.
def template(m,t,l,h,c):
    if m==1:
        return ((l[:,0]>195.66)&(h[:,0]<195.7)&(l[:,2]>-289.3)&(h[:,2]<-238.84)&(l[:,1]>1.07)&(h[:,1]<19.09))
    if m==25:
        side=((l[:,0]>125.175)&(h[:,0]<160.425)&(l[:,2]>-228.581)&(h[:,2]<-223.91)&
              (((l[:,1]>.142)&(h[:,1]<9.96)&(h[:,2]<-226.529))|((l[:,1]>18.5)&(h[:,1]<20.17))))
        canopy=((l[:,0]>130.15)&(h[:,0]<155.425)&(l[:,2]>-227.607)&(h[:,2]<-222.78)&(h[:,1]<6.53)&
                ((l[:,1]>6.27)|(l[:,2]>-223.45)))
        louver=((l[:,0]>133.74)&(h[:,0]<151.86)&(l[:,2]>-228.756)&(h[:,2]<-227.944)&
                (l[:,1]>15.1)&(h[:,1]<18.583))
        return side|canopy|louver
    if m==26:
        return (l[:,0]>125.27)&(h[:,0]<160.4)&(l[:,2]>-229.31)&(h[:,2]<-224.0)&(h[:,1]<18.81)
    if m==27:
        return (l[:,0]>130.39)&(h[:,0]<155.21)&(l[:,2]>-228.2)&(h[:,2]<-226.632)&(h[:,1]<9.95)
    if m==59:
        side=(l[:,0]>125.63)&(h[:,0]<160.361)&(l[:,2]>-229.27)&(h[:,2]<-225.943)&(h[:,1]<17.6)
        canopy=(l[:,0]>130.542)&(h[:,0]<155.46)&(l[:,2]>-227.15)&(h[:,2]<-220.86)&(l[:,1]>5.67)&(h[:,1]<6.17)
        return side|canopy


def _retire(s):
    removed=Counter()
    glazing=set()
    def select(m,v,lo,hi,mid):
        # Read the outer faces of the original window boxes. The court was
        # shortened in an earlier survey, so the fitted pitches differ on
        # opposite sides. Collect both triangles as one physical opening.
        if m==1:
            for x in (89.9035,105.6965):
                q=((abs(lo[:,0]-x)<.0006)&(abs(hi[:,0]-x)<.0006)&
                   (hi[:,2]-lo[:,2]>.7)&(hi[:,1]-lo[:,1]>1.88)&
                   (lo[:,2]>-296.)&(hi[:,2]<-236.39))
                for a,b in zip(lo[q],hi[q]):
                    if x>100 and b[2]>-251.:
                        continue
                    glazing.add(('west',x,float((a[2]+b[2])*.5),float(b[2]-a[2]),
                                 float(a[1]),float(b[1])))
        if m==59:
            for z in (-282.918,-295.918,-289.918):
                q=((abs(lo[:,2]-z)<.0007)&(abs(hi[:,2]-z)<.0007)&
                   (lo[:,0]>111.95)&(hi[:,0]<178.11)&(hi[:,0]-lo[:,0]>2.4)&
                   (hi[:,1]-lo[:,1]>2.388)&(hi[:,1]-lo[:,1]<2.423))
                for a,b in zip(lo[q],hi[q]):
                    glazing.add(('north',float((a[0]+b[0])*.5),z,float(b[0]-a[0]),
                                 float(a[1]),float(b[1])))
        q=template(m,v,lo,hi,mid)
        removed[m]+=int(q.sum())
        return q
    s.edit({1,25,26,27,59},select,'Library | legacy entrance surfaces and east strips')
    assert removed=={1:1140,25:576,26:24,27:24,59:320},removed

    # Compare complete components against the former pass. This is
    # deliberately independent of other new modules using the same finish.
    old=Geometry('xueyuan')
    final_xy._library(SimpleNamespace(static=old,edit=lambda *args:None,protect=lambda *args:None))
    south={'#a8b6b5','#a5aca9','#888f8f','#bcbfba','#dde0da','#545d5c',
           '#637f86','#d6d9d3','#999993','#a3a19a','#c2c1b7','#757d78',
           '#b4b7ab','#999f9e','#acb4b3'}
    east={'#53616b','#344251','#c6c7b8','#9da39c','#717e7c','#aab1aa'}
    g=s.static
    for code,colors,total in [('xy-f-JK105',south,1034),('xy-f-JK106',east,588)]:
        n=0
        for color in sorted(colors):
            want=Counter(part.tobytes() for part in old.parts[color])
            keep=[]
            for part in g.parts[color]:
                raw=part.tobytes()
                if want[raw]:
                    want[raw]-=1
                    n+=len(part)
                else:
                    keep.append(part)
            if +want:
                raise ValueError(('Library source finish changed',code,color,sum(want.values())))
            if keep:
                g.parts[color]=keep
            else:
                del g.parts[color]
        assert n==total,(code,n)
        g.stats[code]-=n
        removed[code]=n
    return {str(k):n for k,n in removed.items()},sorted(glazing)


def _arc_walls(g):
    """Two staggered curved walls with a double-height side light on each.
    Top lights descend towards the central glass hall, as in both views.
    """
    for s in (-1,1):
        def depth(u):
            if u<=14.02:
                q=(u-9.18)/4.84
                return .537+4.111*(1-(1-q)**1.68) if q<=1 else 4.648
            return 3.875-.537*((u-14.02)/3.62)**2
        def p(u,y,d=0,outer=False):
            v=3.875 if outer and u==14.02 else depth(u)
            return [143+s*u,y,-229+v+d]
        def height(u,outer=False):
            if outer:
                return 19.01-.152*((u-16.)/2)**2
            return 18.188+1.553*((u-9.18)/4.84)**.759
        def ribs(u,y,Y,col,outer=False,offset=.03):
            g.beam(p(u,y,offset,outer),p(u,Y,offset,outer),.066,.066,col)
        low=.246
        end=12.387
        for outer,span in ((False,[9.18,9.718,10.338,10.919,11.412,11.927,end,
                                    12.886,13.454,14.02]),
                           (True,[14.02,14.793,15.475,16.281,17.002,17.64])):
            for j,(a,b) in enumerate(zip(span,span[1:])):
                y,Y=height(a,outer),height(b,outer)
                def panel(c,d,C,D,col,off=0.):
                    g.quad(p(a,c,off,outer),p(b,d,off,outer),p(b,D,off,outer),p(a,C,off,outer),col)
                # The glass replaces the lower part of the wall, rather
                # than being added in front of the old solid faceting.
                window=b<=end and not outer
                start=lambda u:9.242+(u-9.18)*.371 if window else .652
                if window:
                    levels=[.642,2.201,3.892,5.715,7.961]
                    shades=['#346481','#2f5874','#3c6780','#3a7498','#437f9e']
                    for k,bottom in enumerate(levels):
                        top0=levels[k+1] if k+1<len(levels) else start(a)
                        top1=levels[k+1] if k+1<len(levels) else start(b)
                        panel(bottom,bottom,top0,top1,shades[k])
                        g.beam(p(a,top0,.022),p(b,top1,.022),.074,.076,'#253745')
                    if j in (0,3):
                        ribs(a,.626,start(a),DARK)
                    if b==end:
                        ribs(b,.643,start(b),DARK)
                panel(low,low,.641 if window else .652,.641 if window else .652,
                      '#b8b6aa' if not window else '#52646c')
                panel(start(a),start(b),y-1.278,Y-1.278,'#3d5264' if not outer else '#465565')
                panel(y-1.278,Y-1.278,y,Y,PALE,.006)
                # Short radial returns and narrow panel joints at the cap.
                g.quad(p(a,y,.006,outer),p(b,Y,.006,outer),
                       (143+s*b,Y,-229.131),(143+s*a,y,-229.131),'#c4c9c5')
                g.beam(p(a,y,.024,outer),p(b,Y,.024,outer),.103,.068,'#ced1cc')
                if j%2==1:
                    ribs(a,y-1.242,y-.04,'#9ea9a9',outer,.015)
                if not window:
                    for level in (3.959,7.739,11.529,15.321):
                        g.beam(p(a,level,.006,outer),p(b,level,.006,outer),.016,.022,'#394f5e')
        # A recessed joint between the two arcs is plainly visible in
        # oblique light. Close the exposed side up to the retained wall.
        x=143+s*14.02
        for a,b,c,d,col in [(3.875,4.648,low,18.452,'#314353'),
                            (3.875,4.648,18.452,height(14.02),TRIM)]:
            g.quad((x,c,-229+a),(x,c,-229+b),(x,d,-229+b),(x,d,-229+a),col)
        for u,outer in ((9.18,False),(17.64,True)):
            H=height(u,outer)
            for y,Y,col in ((low,H-1.279,DARK),(H-1.279,H,TRIM)):
                g.quad(p(u,y,0,outer),p(u,Y,0,outer),(143+s*u,Y,-229.14),
                       (143+s*u,y,-229.14),col)
        # Finish the ends of the two levels of roof deck at the junction.
        g.quad((x,height(14.02,True),-229.131),(x,height(14.02),-229.131),
               (x,height(14.02),-225.125),(x,height(14.02,True),-225.125),TRIM)


def _canopy(g):
    f=Face(g,143,-229,0,1)
    # Five suspended coffers. On both the published front photograph
    # and the oblique view the centre and ends have three circular recesses,
    # while the two intermediate panels let light through the steel grid.
    for i in range(-2,3):
        x=143+i*3.184
        if not i%2:
            circles=[Point(x,z).buffer(.677,quad_segs=6) for z in (-225.689,-223.959,-222.229)]
            panel=box(x-1.524,-226.584,x+1.524,-221.329).difference(unary_union(circles))
            v,t=tri(panel)
            for y,c in [(5.414,'#b6bdb9'),(5.791,'#d2d5cf')]:
                g.raw(np.column_stack((v[:,0],np.full(len(v),y),v[:,1])),t,c)
            for j,loop in enumerate((panel.exterior,*panel.interiors)):
                for (a,b),(A,B) in zip(loop.coords,list(loop.coords)[1:]):
                    g.quad((a,5.414,b),(A,5.414,B),(A,5.791,B),(a,5.791,b),
                           '#939c98' if j==0 else '#616e6c')
            for z in (-225.689,-223.959,-222.229):
                g.disk(x,z,.679,5.769,'#3b4445',24)
                g.arc(x,z,.702,5.399,.045,'#7b8583',n=24)
        else:
            g.box(x,5.915,-223.957,3.082,.048,5.245,'cover:#94b3bf')
            for u in (-1.026,0.,1.026):
                g.box(x+u,5.811,-223.957,.058,.137,5.273,TRIM)
            for z in np.linspace(-226.55,-221.372,6):
                g.box(x,5.884,z,3.11,.083,.082,PALE)
    for x in np.linspace(135.04,150.96,6):
        g.box(x,5.733,-223.947,.133,.525,5.44,'#ced3cf')
    f.box(0,5.988,1.429,16.417,.305,2.166,TRIM)
    f.box(0,5.942,7.945,24.943,.358,.518,'#ededdf')
    f.box(0,5.779,8.234,24.985,.077,.109,'#818b8b')
    for u in np.linspace(-11.368,11.368,13):
        f.pane(u,5.987,8.211,.019,.262,'#a2aba8')
    for sign in (-1,1):
        # The thick grey rectangular reveals stand outside the narrower
        # pair of pale steel supports that were already present.
        u=7.865*sign
        f.box(u,3.151,4.244,1.736,5.206,7.044,'#46545b')
        f.box(u,.766,4.259,1.777,.443,7.055,'#d2cbc0')
        f.box(u,5.506,4.315,1.781,.453,7.084,PALE)
        f.box(u,5.739,7.672,1.947,.177,.426,'#ebe9df')
        f.box(10.61*sign,5.973,5.871,3.53,.204,3.686,PALE)
        for d in (4.577,5.793,6.989):
            f.box(10.61*sign,5.819,d,3.481,.108,.096,TRIM)
        for v in (9.033,10.611,12.202):
            f.box(v*sign,5.816,5.865,.076,.095,3.711,PALE)
        f.box(12.383*sign,5.991,5.776,.167,.339,4.367,'#d6dad5')
        for x in (10.43,12.12):
            g.post(143+sign*x,-221.383,5.517,5.769,.071,'#797d76',6)
            g.post(143+sign*x,-221.383,5.429,5.519,.111,'#e6e3c7',7)
    # A narrow metal head surrounds the clerestory. The upper rail
    # replaces the exposed grille left behind by the earlier assembly.
    f.box(0,18.162,1.075,18.972,.96,.927,'#cad2d2')
    f.box(0,17.694,1.216,19.005,.091,.888,'#7d8d91')
    for u in np.linspace(-9.179,9.179,19):
        f.box(u,18.144,1.552,.033,.905,.036,'#8a999d')


def _entrance(g):
    g.begin('Library | glass porch and folded returns')
    _arc_walls(g)
    _canopy(g)
    f=Face(g,143,-229,0,1)
    # Keep the existing six doors but seat the threshold and frame at
    # the head. Paired shallow blue strips replace no glass or door leaves.
    f.box(0,3.717,.872,7.552,.137,.117,PALE)
    for sign in (-1,1):
        f.box(3.718*sign,2.095,.806,.107,3.132,.134,'#ccd5d0')
        for j in range(3):
            u=(4.058+.97*j)*sign
            f.pane(u,1.534,.735,.912,.104,'#2c7297')
            f.pane(u,1.596,.736,.917,.036,'#e7eadb')
        for x in (4.491,5.528):
            f.box(x*sign,2.891,.603,.047,4.568,.105,'#697c7b')
    # Paired clamps on the uninterrupted upper panes, as seen in the
    # close photo. All fixings sit outside the existing curtain wall.
    for i in range(-6,7):
        u=i*1.131
        for j in range(4):
            y=7.307+1.935*j
            if abs(u)>5.98:
                continue
            for d in (-1,1):
                f.beam((u-.087,y-.089*d,.466),(u+.087,y+.089*d,.466),.035,.028,'#adbab8')
    g.begin('Library | south steps and accessible ramp')
    # The previous inner rail passed through the outer curve of the wall.
    # Place both rails and the entire ramp outside its foremost projection.
    landing=.558
    f.box(0,(landing+.122)/2,3.712,20.326,landing-.122,7.336,'#a69f92')
    for i in range(3):
        top=landing-i*(landing-.26)/3
        v=7.38+(i+.5)*.409
        w=20.329+.253*i
        f.box(0,(top+.123)/2,v,w,top-.123,.409,'#949892')
        f.box(0,top-.021,v+.018,w+.064,.043,.396,'#c6c4ba')
        f.box(0,top-.057,v+.226,w+.029,.041,.038,'#8f938d')
        for x in np.linspace(-8.973,8.973,11):
            f.blade(x,top+.004,v-.172,v+.198,.016,'#838680')
    for x in np.linspace(-6.297,6.297,13):
        f.blade(x,landing+.006,.839,7.356,.017,'#86897f')
    for u in (-3.294,3.294):
        f.box(u,.574,.851,.427,.034,1.054,'#777f7b')
    # Taper to the actual stone-paved plaza elevation, not to the lawn.
    start,finish=10.163,19.653
    def level(u):
        return landing-(landing-.264)*(u-start)/(finish-start)
    for z0,z1 in [(5.146,6.942)]:
        g.quad(f.p(start,landing,z0),f.p(start,landing,z1),
               f.p(finish,.264,z1),f.p(finish,.264,z0),'#b0b1a9')
        for d in (z0,z1):
            g.quad(f.p(start,.215,d),f.p(finish,.215,d),
                   f.p(finish,.264,d),f.p(start,landing,d),'#a1a197')
            for x in np.linspace(start+.031,finish-.034,8):
                f.bar((x,level(x)-.03,d),(x,level(x)+.884,d),.032,'#9da9aa',6)
            for dy in (.344,.595,.891):
                f.bar((start,landing+dy,d),(finish,.264+dy,d),.033,'#c1c8c7',7)
        for x in np.arange(start+.497,finish-.212,.816):
            f.blade(x,level(x)+.005,z0+.04,z1-.04,.018,'#888d89')


def _frames(g,glazing):
    # The west meeting-room photograph supports pale, recessed three-
    # light casements with a sill. It does not show a particular entrance
    # or prove all panes are identical. Keep the original opening sizes.
    counts=Counter()
    for side,x,z,w,y,Y in glazing:
        if side=='west':
            f=Face(g,x,z,1 if x>100 else -1,0)
            g.begin('JK107 | existing window bays')
        else:
            f=Face(g,x,z,0,1)
            g.begin('JK108 | existing court window bays')
        counts[side]+=1
        width=.038 if w<1.9 else .047
        for u in (-.491,-.159,.159,.491):
            f.pane(u*w,(y+Y)*.5,.024,width,Y-y+.051,PALE if side=='west' else '#bdbdb5')
        for h in (y,Y-.287*(Y-y),Y):
            f.pane(0,h,.031,w+.021,.045,TRIM)
        f.box(0,y-.045,.007,w+.194,.071,.198,'#b1b4ad')
        if side=='north':
            f.pane(0,Y+.061,.009,w+.214,.056,'#a2a79f')
    assert counts=={'north':80,'west':160},counts
    return dict(counts)


def _gallery(g):
    g.begin('JK107 and JK108 | retained raised gallery')
    # Retain both original gallery roofs, all supports and the clear span
    # at grade. Short mullions are set inside the existing structural bays.
    for X,Z,width in [(108.815,-290.8,6.61),(179.025,-293.,2.21)]:
        for sign in (-1,1):
            f=Face(g,X,Z+sign*2.125,0,sign)
            for k in (-1,1):
                u=k*width*.25
                for d in (-.154,.154) if width>3 else (0.,):
                    f.box(u+width*d*.5,6.208,.044,.062,2.99,.074,'#bfc6c5')
            for y in (4.81,5.661,7.616):
                f.box(0,y,.051,width-.149,.052,.089,'#a2adb0')
            f.box(0,4.493,.382,width+.045,.126,.056,'#abaeac')
            f.box(0,7.884,.434,width+.092,.098,.071,'#c0c1b8')
            if width>3.:
                for u in (-2.329,-1.355,1.355,2.329):
                    f.blade(u,4.235,-2.101,.333,.046,'#929da2')


def _east_doors(f,u,photographed):
    # The northern bay has a photograph. Only the position of the other
    # is known, so it gets a simple frame and threshold, not a second sign.
    g=f.g
    w=3.191 if photographed else 2.644
    base=.594 if photographed else .33
    f.box(u,(base+3.604)/2,.302,w+.319,3.604-base,.167,'#38434b')
    for d in (-1,1):
        v=u+d*w/4
        f.pane(v,base+1.343,.409,w/2-.094,2.253,'#2f505a')
        f.box(v,base+.168,.432,w/2-.061,.293,.048,'#b1b5a9')
        f.box(v,base+1.032,.453,w/2-.056,.092,.067,'#a7c4c4')
        f.box(u+d*.123,base+1.277,.522,.041,.647,.069,PALE)
        for y in (.991,1.577):
            f.box(u+d*.123,base+y,.483,.041,.047,.113,TRIM)
    for d in (-1,0,1):
        f.box(u+w*.5*d,base+1.395,.426,.094,2.837,.119,'#d2d3ca')
    for y in (base+.031,base+2.468,base+2.823):
        f.box(u,y,.434,w+.146,.084,.098,PALE)
    f.box(u,3.648,.581,w+.636,.153,.835,'#7f8c91')
    if photographed:
        f.box(u,3.777,1.362,5.184,.176,2.568,'#475962')
        f.box(u,3.849,2.632,5.234,.093,.124,PALE)
        for dx in (-2.197,2.197):
            f.box(u+dx,2.024,.751,.262,3.337,.543,'#40515a')
            for j in range(3):
                f.box(u+dx,1.816+.387*j,1.04,.688,.315,.069,['#385562','#2b4b57','#426363'][j])
                f.pane(u+dx,1.728+.387*j,1.082,.545,.022,'#839b9c')
        f.box(u,3.475,.893,3.633,.33,.145,'#355564')
    end=2.101 if photographed else 1.008
    f.box(u,(base+.074)/2,end*.5,4.971,base-.074,end,'#9b9d96')
    n=3 if photographed else 1
    for i in range(n):
        y=base-(base-.225)*i/n
        d=end+(i+.5)*.357
        f.box(u,(y+.103)*.5,d,5.026+.19*i,y-.103,.357,'#9b9f96')
        f.box(u,y-.016,d+.01,5.09+.19*i,.036,.347,'#c4c3b7')


def _east(site):
    g=site.static
    g.begin('JK106 | reading garden frontage')
    # Fit to the north end of the existing model, not to the displaced
    # east-west origin of the open map. The two bays are five pitches apart.
    f=Face(g,195.6,-287.10,1,0)
    pitch=5.46
    for k in range(10):
        u=pitch*(.5-k)
        f.box(u,10.033,.354,.518,19.984,.597,'#465461')
        f.box(u,10.071,.668,.228,19.871,.137,'#32424f')
    for z,w in [(5.789,6.105),(-47.946,3.041)]:
        f.box(z,10.026,.15,w,19.931,.239,'#495563')
    for j in range(5):
        floor=4*j
        for i in range(9):
            u=-i*pitch
            if j==0 and i in (0,5):
                _east_doors(f,u,i==0)
                continue
            f.box(u,floor+2.002,.173,4.932,3.918,.201,'#3c464c')
            f.box(u,floor+.637,.279,4.887,1.132,.135,'#b8bab0')
            f.pane(u,floor+2.217,.312,4.864,1.961,'#344c53' if i%3 else '#42595f')
            for k in range(5):
                f.box(u+(k-2)*1.207,floor+2.228,.337,.066,1.999,.088,'#c9cabf')
            for h in (1.251,2.747,3.216):
                f.box(u,floor+h,.349,4.861,.056,.087,'#bdc3ba')
            f.box(u,floor+1.175,.388,4.917,.097,.332,PALE)
            if j:
                f.box(u,floor+.069,.556,4.961,.144,1.084,PALE)
            if 1<=j<=3 and i in (1,2,3,6,7):
                for dx in (-.84,.84):
                    x=u+dx
                    f.box(x,floor+.537,.655,1.096,.787,.707,'#a6aba3')
                    f.pane(x-.057,floor+.534,1.019,.797,.655,'#657477')
                    for r in range(6):
                        f.pane(x-.057,floor+.303+.092*r,1.031,.773,.022,'#a0a8a3')
        if j:
            for edge in (.502,-8.502):
                f.box(pitch*edge,floor+.071,.747,.48,.142,.693,TRIM)
    # Meet the two short forecourts without changing the existing road lane.
    # The old cross-campus strip at z=-279.6 remains unchanged.
    path=unary_union([box(198.895,-295.14,201.206,-227.42),
                      box(182.787,-228.366,202.889,-226.427),
                      box(195.604,-290.024,202.889,-284.169),
                      box(195.604,-262.667,202.889,-256.923)])
    g.poly(path,.224,'walk:#b1b0a3',.372)
    for z in np.arange(-294.69,-228.438,1.117):
        if -290.08<z<-284.1 or -262.757<z<-256.815:
            continue
        g.flat(200.05,z,2.286,.018,.231,'#868c84')
    for x in np.arange(183.778,198.816,1.377):
        g.flat(x,-227.396,.019,1.889,.232,'#898d84')
    for z in (-287.1,-259.8,-227.395):
        g.quad((202.889,.224,z-.924),(202.889,.224,z+.924),
               (204.168,.051,z+.924),(204.168,.051,z-.924),'walk:#b1b0a3')
    g.quad((198.895,-.12,-297.342),(198.895,.224,-295.14),
           (201.206,.224,-295.14),(201.206,-.12,-297.342),'walk:#b1b0a3')
    site.protect(path,'JK106 historical approaches',.063)


def _west_walk(s):
    g=s.static
    g.begin('JK107 | side path')
    # OSM 1368356831 follows the outside of the existing line of trees.
    # Use only the reach abutting the library and join the plaza to the
    # south. No opening is made in this wing without independent evidence.
    walk=unary_union([box(86.439,-303.07,88.571,-225.43),
                      box(86.452,-227.524,102.834,-225.43)])
    g.poly(walk,.238,'walk:#bcb9ab',.394)
    g.quad((86.439,-.12,-305.374),(86.439,.238,-303.07),
           (88.571,.238,-303.07),(88.571,-.12,-305.374),'walk:#bcb9ab')
    for z in np.arange(-302.243,-227.802,1.354):
        g.flat(87.505,z,2.114,.017,.245,'#8f9086')
    for x in np.arange(89.512,102.619,1.341):
        g.flat(x,-226.478,.02,2.073,.246,'#8f9086')
    s.protect(walk,'JK107 street path',.079)


def build(s):
    if s.key!='xueyuan':
        return []
    data=read(DATA)
    removed,glazing=_retire(s)
    _entrance(s.static)
    count=_frames(s.static,glazing)
    _gallery(s.static)
    _east(s)
    _west_walk(s)
    s.notes.append(dict(section='Library | Xueyuan court and porches',removed=removed,
                        windows=count,eastBays=data['registration']['eastEntryXZ'],
                        source='evidence/observed-library.json'))
    result=[]
    for v in data['views']:
        src=data['sources'][v['source']]
        result.append(dict(id=v['id'],code='refine-obs-library-'+v['key'],title=v['title'],
                           target=v['target'],eye=v['eye'],fov=v['fov'],aspect=v['aspect'],
                           description=v['description'],url=src['url'],sourceTitle=src['title']))
    return result


def catalog(byid,add,ref,pose):
    data=read(DATA)
    for bid,keys in [('JK105',['front','frontPoint']),('JK106',['eastOutline','eastNorth','eastSouth','eastPath']),
                     ('JK107',['west','westWorks','map']),('JK108',['archive','west'])]:
        b=byid[bid]
        for key in keys:
            src=data['sources'][key]
            code='XY.LIB.'+key.upper()
            if code not in b['sourceIds']:
                ref(code,src['title'],src['url'],src['observation'],src.get('date','公开资料'))
                b['sourceIds'].append(code)
        b['geometryUpdated']=True
    main,east,west,north=(byid['JK10'+str(i)] for i in (5,6,7,8))
    main.update(facade='南面中央是玻璃门厅。两段弧墙在两侧向前伸出，内侧嵌着斜顶蓝玻璃窗。雨棚下有三组圆形凹槽和两列透光格，东侧设有坡道。',
                latestChange='恢复侧向玻璃窗、宽柱脚和雨棚透光格，调整东侧坡道与台阶的衔接。')
    main['limits']+='入口尺寸、雨棚开孔和坡道高差按照片估算。'
    east.update(facade='面向晨读园的一侧有深色竖框、长窗、浅色窗下板和室外机。北端门廊前有台阶。',
                latestChange='核对东侧窗列与门廊，衔接楼前步行区。')
    east['limits']+='北端门廊可见于全景，南段门位只有地图点位支持，通行请以现场为准。'
    west.update(facade='校园东路一侧有成排的窗，楼前步道朝南接到图书馆广场。浅色分格窗和窗台参考旧室内照片。',
                latestChange='保留已有开间，增补窗框、窗台和楼外步道。')
    west['limits']+='缺少近期完整立面，分格和用色仅为近似，未标定外门。'
    north.update(facade='朝向内院的一侧有两段短翼，窗列随墙面进退。西北角的架空连廊通向西配楼。',
                 latestChange='核对内院墙面转折与原窗位，细化两侧连廊。')
    north['limits']+='未取得北配楼外门实拍，连廊边框和窗格按既有结构示意，通行情况未核实。'
