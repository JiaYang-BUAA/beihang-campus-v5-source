"""A single east residence lane, linked across the entrances of SS203/4.

The control lines come from refine_sh and walk_sh4. Keep the quiet paving
outside the approach, and the passage's original two-metre jog. The two
edges now follow the same centre and width all the way through the court.
"""
from math import pi, sin, cos
import numpy as np
from shapely.geometry import box, Polygon
from observed_crossings import _original_colour

LEFT, RIGHT = 334.935, 340.421
PAVEMENT = 'road:#7c8383'
SOUTH = (322.48,329.66)
THROUGH = box(LEFT,-218.53,RIGHT,-64.041)
# Reserve the same opening for the old tile apron, its grid and the seats.
COURT = box(LEFT,-148.,RIGHT,-130.)
MOUTH = 1.72


def kerb_z(x):
    # Southern edge of the slightly oblique east-west road.
    return -219.30002+(x-204.834)*.85/274.55


def _mouth(s):
    g=s.static
    # The yellow-white stripe and raised stone coping in the base mesh
    # run all the way to the east gate. Rebuild just those two narrow
    # strips with breaks at the lane, preserving both far-end sections.
    first,last=204.834,479.384
    start,stop=LEFT-MOUTH,RIGHT+MOUTH
    for mid,offset,width,bottom,top in ((23,.12,.22,.060,.260),(28,-.4,.10,.1125,.1375)):
        count=0
        def match(m,t,l,h,c):
            nonlocal count
            z=kerb_z(t[:,:,0])+offset
            keep=(np.abs(abs(t[:,:,2]-z)-width/2)<.0003).all(1)
            keep&=(np.abs(abs(t[:,:,1]-(top+bottom)/2)-(top-bottom)/2)<.0002).all(1)
            keep&=(l[:,0]>204.8)&(h[:,0]<479.41)
            count+=int(keep.sum())
            return keep
        s.edit({mid},match,'East residence | open old northern curb and edge stripe')
        assert count==12,(mid,count)
        shade=_original_colour(s,mid)
        if mid==28:bottom,top=.108,.125
        for x,X in ((first,start),(stop,last)):
            g.beam((x,(top+bottom)/2,kerb_z(x)+offset),
                   (X,(top+bottom)/2,kerb_z(X)+offset),width,top-bottom,shade)
    # Rounded apron meets the cut edge at grade. Both arcs are tangent
    # to the main street and to the side lane, with no transverse cap.
    r=MOUTH
    def arc(x,sign):
        return [(x+sign*r*(1-sin(t)),kerb_z(x+sign*r*(1-sin(t)))-.004+r*(1-cos(t)))
                for t in np.linspace(0,pi/2,13)]
    mouth=Polygon([*arc(LEFT,-1),(LEFT,-216.45),(RIGHT,-216.45),*reversed(arc(RIGHT,1))])
    g.poly(mouth,.115,PAVEMENT,.063)
    return mouth


def _south(s):
    # The museum lane pass (sight_sh2) clips the south curb. Break the
    # surviving north edge line at this opening and at the museum junction.
    g=s.static
    def street(x):return 24.65081+(x-215.132)*5.1/265.2
    def stripe(m,t,l,h,c):
        ok=(np.abs(abs(t[:,:,2]-street(t[:,:,0])-.4)-.05)<.0005).all(1)
        return ok & (l[:,0]>215.) & (h[:,0]<480.5)
    tag='East residence | south edge line at two side streets'
    s.edit({28},stripe,tag)
    assert sum(r['removed'] for r in s.strip if r['tag']==tag)==12
    left,right=SOUTH
    for a,b in ((215.124,left-MOUTH),(right+MOUTH,416.714),(423.38,480.324)):
        # Match the adjoining zebra stripes, 14 mm above the visible street.
        g.beam((a,.1113,street(a)+.4),(b,.1113,street(b)+.4),.1,.017,_original_colour(s,28))
    def arc(x,sign):
        for t in np.linspace(0,pi/2,13):
            p=x+sign*MOUTH*(1-sin(t))
            yield p,street(p)+.005-MOUTH*(1-cos(t))
    flare=Polygon([*arc(left,-1),(left,24.16),(right,24.16),*reversed(list(arc(right,1)))])
    g.poly(flare,.115,PAVEMENT,.051)
    g.quad((left,.151,21.),(left,.115,24.16),(right,.115,24.16),(right,.151,21.),PAVEMENT)
    return flare


def lane(s,shapes):
    """Emit the visible walk and lane separately. No transverse tile over the road."""
    g=s.static
    g.begin('Shahe | uninterrupted lane at the east residence court')
    mouth=_mouth(s)
    south=_south(s)
    # Only crossing passage and minor entry branches are paved in sandstone.
    # The southern alley jogs west to continue between SS201 and SS202.
    main=shapes[0].union(shapes[2]).union(shapes[5])
    # walk_sh2 supplies the raised junction itself. Keep one visible
    # wearing surface at each grade, tapering back into the straight.
    junction=box(242.331,-64.041,410.178,-58.941).union(box(322.486,-58.99,329.655,11.881))
    cross=main.difference(THROUGH).difference(junction).difference(box(322.,21.,330.,26.))
    g.poly(cross,.151,PAVEMENT,.143)
    other=shapes[3].union(shapes[4]).union(shapes[6]).union(shapes[7])
    g.poly(other.difference(main.union(THROUGH)),.113,'#9e9c92',.184)
    # Grade into the raised footway before the two sets of lamps, and
    # match the existing south leg and north pavement at their endpoints.
    sections=[(-216.45,.115),(-211.6,.156),(-150.,.156),(-147.47,.202),
              (-143.583,.247),(-134.417,.247),(-130.536,.193),
              (-66.157,.193),(-64.041,.171)]
    for (z,a),(Z,b) in zip(sections,sections[1:]):
        g.quad((LEFT,a,z),(LEFT,b,Z),(RIGHT,b,Z),(RIGHT,a,z),PAVEMENT)
        for x in (LEFT,RIGHT):
            g.quad((x,.035,z),(x,.035,Z),(x,b,Z),(x,a,z),PAVEMENT)
    # Continuous, narrow inset strips. Stop at every side path.
    def height(z):
        return float(np.interp(z,*zip(*sections)))+.009
    for x in (LEFT+.152,RIGHT-.152):
        for z,Z in ((-215.6,-176.18),(-171.24,-148.),(-130.536,-107.798),(-103.13,-65.243)):
            levels=[z,*[u for u,_ in sections if z<u<Z],Z]
            for a,b in zip(levels,levels[1:]):
                g.quad((x-.035,height(a),a),(x-.035,height(b),b),
                       (x+.035,height(b),b),(x+.035,height(a),a),'#e3e2d8')
    # Carry the paving around the bell-mouth rather than across its throat.
    return main.union(other).union(THROUGH).union(mouth).union(south)


def trim_beds(s):
    # The upper planter soil and bike racks are separate from four broad
    # legacy concrete boxes, which would otherwise protrude through the lane.
    def match(m,t,l,h,c):
        keep=(l[:,0]>331.37)&(h[:,0]<344.23)&(l[:,1]>.234)&(h[:,1]<.906)
        keep&=(np.abs(abs(t[:,:,1]-.57)-.335)<.0002).all(1)
        keep&=(np.abs(abs(abs(t[:,:,2]+139)-5.79)-.86)<.0003).all(1)
        return keep
    s.edit({53},match,'East residence | clear four old planter plinths')
    assert sum(r['removed'] for r in s.strip if r['tag']=='East residence | clear four old planter plinths')==48
