"""Exterior details shared by the 1950s lecture buildings on Xueyuan Road.

Frames face out along local +Z. On the north fronts s.place turns them
through pi. All openings are opaque, modelled externally.
"""
from math import pi, sin, cos, atan2, hypot
import numpy as np
from refine_xy import Face

STONE='stone:#ded4bf'
LIGHT='stone:#efe6d4'
BASE='stone:#b7af9f'
EDGE='#8e7c65'
FRAME='#443934'
GLASS='pane:#334950'
TEAK='#50332e'
RAFTER='#e0c58d'
GOLD='#b38457'


def _lift(u,half,h):
    return h*max(0,(abs(u)-half+2.38)/2.38)**2


def _beam_shape(f,width,y,depth,reach,lift):
    """Swept upper and lower profiles share one run of vertices at the eaves."""
    half=width*.5
    spans=np.r_[np.linspace(-half,-half+2.38,9),np.linspace(half-2.38,half,9)]
    # (height, outward projection), read from back to front in section.
    profile=[(-.141,.04),(-.141,depth-.482),(.022,depth-.228),
             (.104,depth-.135),(.208,depth-.133),(.229,depth+.029),
             (.311,depth+.067),(.386,depth+.061),
             (.505,reach-.164),(.529,reach-.124),(.539,reach+.023),
             (.642,reach+.066),(.824,reach+.067),(.901,reach+.099),
             (.934,reach+.092),(.888,.047)]
    finishes=[LIGHT,STONE,BASE,STONE,TEAK,TEAK,TEAK,'#907356',RAFTER,TEAK,
              '#442c2c',TEAK,STONE,LIGHT,'#ae9e83',STONE]
    def point(u,i):
        v,t=profile[i]
        raised=_lift(u,half,lift)
        return f.p(u,y+v+raised,t+raised*.17)
    for a,b in zip(spans,spans[1:]):
        for j,m in enumerate(finishes):
            f.g.quad(point(a,j-1),point(a,j),point(b,j),point(b,j-1),finishes[j-1])
    # Close the two gable returns with an interior fan of faces.
    for u in (-half,half):
        core=f.p(u,y+.49+lift,depth-.86+lift*.17)
        f.g.raw([core]+[point(u,i) for i in range(len(profile))],
                [[0,i+1,(i+1)%len(profile)+1] for i in range(len(profile))],STONE)
    # The real tips alternate cream soffits and dark end grain.
    count=round(width/.268)
    for k in range(count):
        u=width*((k+.5)/count-.5)
        h=_lift(u,half,lift)
        angle=h*.17
        f.beam((u,y+.331+h,depth+.051+angle),(u,y+.479+h,reach+.026+angle),
               .166,.174,RAFTER)
        f.box(u,y+.492+h,reach+.039+angle,.181,.193,.161,TEAK)
    # Side rafters return to the wall at the two free ends.
    for side in (-1,1):
        for at in np.arange(.454,depth-.211,.31):
            u=side*(half-.518)
            f.beam((u-side*.656,y-.105+lift*.243,at),(u+side*.544,y+.094+lift,at),
                   .151,.132,'#d6be8c')


def _cloud(g):
    """Recessed geometric spandrel relief seen between the wide windows."""
    f=Face(g,0,0,0,1)
    f.box(0,.019,.021,.184,.145,.064,STONE)
    for sign in (-1,1):
        path=[(.036,.078),(.425,.078),(.425,.009),(.349,.009),
              (.349,-.056),(.236,-.056),(.236,.007),(.146,.007),(.146,-.116),(.055,-.116)]
        for a,b in zip(path,path[1:]):
            x,y=a
            X,Y=b
            f.pane(sign*(x+X)/2,(y+Y)*.5-.022,.016,abs(X-x)+.044,abs(Y-y)+.045,'#b6a789')
            f.box(sign*(x+X)*.5,(y+Y)*.5,.052,abs(X-x)+.033,abs(Y-y)+.033,.067,LIGHT)


def _bracket(g):
    # Layered capitals form the ochre and cream motif under the projecting roof.
    f=Face(g,0,0,0,1)
    f.box(0,.082,.021,1.202,.407,.111,TEAK)
    f.box(0,.143,.126,.125,.366,.245,RAFTER)
    f.box(0,.229,.158,.336,.118,.298,LIGHT)
    f.box(0,.114,.279,.187,.093,.169,TEAK)
    f.box(0,-.015,.187,.265,.084,.233,LIGHT)
    for sign in (-1,1):
        for y,w,u in ((.251,.422,.433),(.155,.172,.362),(.044,.228,.295),(-.061,.21,.212)):
            f.box(u*sign,y,.121,w,.083,.144,RAFTER)
        f.beam((sign*.321,-.063,.194),(sign*.475,.266,.194),.127,.067,STONE)
        f.box(sign*.099,-.103,.192,.127,.074,.186,RAFTER)


def _knot(g):
    # Side screens in the two narrow entrance bays.
    f=Face(g,0,0,0,1)
    f.box(0,0,.024,1.188,1.367,.106,TEAK)
    f.pane(0,0,.087,1.086,1.274,'#342e2a')
    for j in (-1,0,1):
        f.pane(j*.311,0,.094,.042,1.207,'#9e7755')
        f.pane(0,j*.36,.099,1.031,.044,'#916b50')
        for k in (-1,0,1):
            for side in (-1,1):
                x,y=.309*k,.351*j
                f.pane(x+side*.088,y,.112,.023,.182,'#b99f75')
                f.pane(x,y+side*.094,.116,.198,.025,'#b99f75')


def _lawnlight(g):
    for side in (-1,1):
        g.box(side*.083,.296,0,.029,.592,.068,'#74766d')
    g.box(0,.589,0,.203,.038,.074,'#a29e92')
    g.box(0,.514,0,.134,.095,.049,'#ebddbe')
    g.box(0,.03,0,.252,.072,.182,BASE)


def _bush(g):
    rng=np.random.default_rng(3034)
    g.orb(0,.414,0,.695,.541,.688,'carved:#405725',10,6)
    for j in range(25):
        t=j/25
        x,y=cos(2.4*j),sin(2.4*j)
        w=.59*(1.-t*t)**.5
        g.orb(w*x,.287+t*.65,w*y,.242,.223,.244,
              'carved:'+['#5b713d','#6e803e','#647939','#415f34','#647331'][int(rng.integers(5))],6,4)


def kits(s):
    for k,method in [('cloud',_cloud),('capital',_bracket),('screen',_knot),('path light',_lawnlight),('boxwood',_bush)]:
        s.kit('Lecture halls | '+k,method)


def canopy(s,f,width,y,depth,reach,lift=.337):
    _beam_shape(f,width,y,depth,reach,lift)
    nx,nz=f.nx,f.nz
    turn=atan2(-nx,nz)
    count=13
    pitch=(width-1.125)/count
    f.box(0,y+.117,depth+.062,width-1.634,.437,.127,TEAK)
    for k in range(count):
        u=(k-6)*pitch
        s.place('Lecture halls | capital',*f.p(u,y+.143+_lift(u,width*.5,lift),depth+.125),turn,1.13)
    # Narrow bright fascia above the dark rafter ends.
    for sign in (-1,1):
        for k in range(3):
            u=width*.5-.757+k*.215
            f.box(sign*u,y+.198+_lift(u,width*.5,lift),depth+.176,.131,.296,.318,RAFTER)


def course(f,width,y,front,rise):
    # A dark drip edge, exposed underside and narrow top capping. All
    # levels terminate at the adjoining roof, including the short wings.
    half=width*.5
    f.box(0,y-.535,front*.436,width+.044,.235,front*1.024,STONE)
    f.box(0,y-.35,front*.54,width+.325,.117,front*1.277,TEAK)
    f.box(0,y-.245,front*.54,width+.451,.119,front*1.356,RAFTER)
    f.box(0,y-.105,front*.502,width+.514,.187,front*1.498,LIGHT)
    n=round(width/.338)
    for k in range(n):
        u=(k+.5)*width/n-half
        off=_lift(u,half,rise)
        f.beam((u,y-.601+off,.054),(u,y-.384+off,front*1.219),.134,.143,RAFTER)
        f.box(u,y-.369+off,front*1.232,.138,.15,.089,TEAK)
    for at in np.arange(-half+.927,half-.377,1.981):
        f.box(at,y-.671,.151,.267,.373,.352,TEAK)
        f.box(at,y-.702,.344,.478,.099,.181,RAFTER)
        f.box(at,y-.773,.269,.332,.076,.196,LIGHT)


def rainpipe(f,u,bottom,top,depth):
    f.bar((u,bottom+.285,depth),(u,top-.172,depth),.068,'#94897a',8)
    f.bar((u,bottom+.299,depth),(u,bottom+.144,depth+.214),.071,'#a29584',8)
    f.bar((u,top-.212,depth),(u,top+.022,depth+.363),.068,'#908374',8)
    for y in np.arange(bottom+.67,top-.208,2.638):
        f.box(u,y,depth*.5,.07,.078,depth*1.113,BASE)
        f.bar((u,y-.056,depth),(u,y+.056,depth),.085,'#c7b8a0',8)
