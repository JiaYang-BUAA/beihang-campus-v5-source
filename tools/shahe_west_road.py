"""Blend the Shahe west dining drive into the road beside the sports courts.

Use the retained street directions and widths at the four cuts. The old
survey strips ended short of one another. Corner radii are estimates in the
model, not measured kerb positions or instructions for driving on campus.
"""
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import substring
from observed_crossings import _original_colour

# Original strip centres, in the local X,Z plane (metres).
A,B,C,D,J,N,E=np.array([(-303.45,-84.15),(-274.55,-153.),(-219.3,-209.95),
                         (-144.5,-245.65),(-147.05,-263.5),(-147.9,-437.75),(-115.6,-258.4)])
START,NORTH,EAST=41.5,62.75,20.5
WEST=(-161.5,-310.25)
TAG='Shahe | west dining drive to the west pitches'


def _unit(v):
    return v/np.linalg.norm(v)


def _side(v):
    return np.array([-v[1],v[0]])


def _cut(s,colour):
    """Separate the five source slabs by local station, width and height.

    Re-emit the outside parts of the three long boxes at exactly their old
    level. Always retire entire dashes, including their sides and bottom.
    """
    g=s.static
    # Material 1 is the pale underlay, 2 asphalt, 23 kerb, 28 edge stripe.
    def select(m,t,l,h,c):
        remove=np.zeros(len(t),bool)
        area=((l[:,0]>-315)&(h[:,0]<-113)&(l[:,2]>-439)&(h[:,2]<-80)
              &(l[:,1]>0)&(h[:,1]<.261))
        ii=np.flatnonzero(area)
        if not len(ii):return remove
        for a,b,w,cut,tail in ((A,B,5.525,START,True),(B,C,5.525,0,False),
                               (C,D,5.525,0,False),(J,N,5.1,NORTH,False),
                               (J,E,5.1,EAST,False)):
            u=_unit(b-a)
            span=np.linalg.norm(b-a)
            local=t[ii][:,:,[0,2]].astype(float)-a
            station=local@u
            side=abs(local@_side(u))
            if m==3:
                on=(side<.072).all(1)&(station.min(1)>0)&(station.max(1)<span)
                on&=(abs(abs(t[ii,:,1]-.112)-.008)<.0001).all(1)
                if cut:
                    on&=(station.min(1)>cut if tail else station.max(1)<cut)
            else:
                outer,inner={1:(w+3.4,w+3.4),2:(w,w),23:(w+.23,w+.01),28:(w-.35,w-.45)}[m]
                on=(np.minimum(abs(side-outer),abs(side-inner))<.001).all(1)
                on&=(np.minimum(abs(station),abs(station-span))<.001).all(1)
                if cut and on.any():
                    rows=t[ii[on]].copy()
                    shift=station[on]
                    selected=(shift>cut if tail else shift<cut)
                    # One flat cap on the retained straight and the long sides.
                    rows[:,:,0]+=np.where(selected,cut-shift,0)*u[0]
                    rows[:,:,2]+=np.where(selected,cut-shift,0)*u[1]
                    g.raw(rows.reshape(-1,3),np.arange(rows.size//3).reshape(-1,3),colour[m])
            remove[ii[on]]=True
        return remove
    s.edit(set(colour),select,TAG)
    counts={q['mat']:q['removed']for q in s.strip if q['tag']==TAG}
    assert counts=={28:96,23:78,1:60,2:60,3:444},counts

    # The gate and residence work already clipped and re-emitted three
    # kerbs. Shorten the replayed ends by exactly the same station cut.
    for a,b,old,cut,w in ((A,B,np.linalg.norm(B-A),START,5.645),(J,N,0.,NORTH,5.22)):
        u=_unit(b-a)
        moved=0
        for part in g.parts[colour[23]]:
            rel=part[:,:,[0,2]]-a
            row=(abs(rel@u-old)<.002)&(abs(abs(rel@_side(u))-w)<.111)
            if row.any():
                part[:,:,0][row]+=(cut-old)*u[0]
                part[:,:,2][row]+=(cut-old)*u[1]
                moved+=int(row.sum())
        assert moved,('replayed kerb missing',a)
    return counts


def _directions(u,v,n):
    """Rotate between unit vectors on the short arc."""
    a,b=np.unwrap(np.arctan2([u[1],v[1]],[u[0],v[0]]))
    phi=np.linspace(a,b,n+1)
    return np.c_[np.cos(phi),np.sin(phi)]


def _line():
    """Circular fillets between successive tangent points, with true normals."""
    north=_unit(N-J)
    direction=_unit(D-C)
    # Intersect the actual diagonal and the northbound centreline; do not
    # extend the old dead end through the triangular garden to its east.
    cross=np.linalg.solve(np.column_stack([direction,-north]),J-C)
    vertex=C+direction*cross[0]
    points=[A+START*_unit(B-A)]
    normals=[_side(_unit(B-A))]
    for a,p,b,d,n in ((A,B,C,12.,14),(B,C,vertex,14.,16),
                      (C,vertex,J,np.linalg.norm(vertex-J)-11.35,32)):
        u,v=_unit(a-p),_unit(b-p)
        bis=_unit(u+v)
        o=p+d*bis/np.dot(u,bis)
        start=p+d*u-o
        rays=_directions(start,p+d*v-o,n)
        points.extend(o+np.linalg.norm(start)*rays)
        normals.extend(rays*np.sign(np.dot(_side(-u),start)))
    pts=np.array(points)
    station=np.linalg.norm(pts-pts[-1],axis=1)
    width=5.1+.425*np.clip(station/50.,0.,1.)
    return pts,np.array(normals),width


def _junction(a,b,offset):
    """Round the two inner corners about fixed centres shared by every band."""
    u=_unit(a+b)
    o=J+9.1*u/np.dot(u,_side(a))
    return o+(4.-offset)*_directions(-_side(a),_side(b),18)


def _west_return(sign,offset):
    """Match the narrower west arm to the sloping north road at both kerbs."""
    north=_unit(N-J)
    east=_side(north)
    z=WEST[1]+sign*(3.4+4.)
    station=(z-J[1]+9.1*east[1])/north[1]
    centre=J+station*north-9.1*east
    return centre+(4.-offset)*_directions(east,np.array([0.,-sign]),18)


def _outline(points,normals,width,offset):
    north,east=_unit(N-J),_unit(E-J)
    full=5.1+offset
    dev=normals*(width+offset)[:,None]
    # From the diagonal to the north arm, around the east branch, then back.
    # Each open edge is a cross section; no line or kerb may run across it.
    left=points-dev
    right=points+dev
    a,b=J+NORTH*north,J+EAST*east
    arc=_junction(north,east,offset)
    back=_junction(east,-north,offset)
    # The low curb of the dining lane ended across a grass gap. Carry the
    # surface, both kerbs and the walks through to the retained 6.8 m lane.
    south=_west_return(1,offset)
    top=_west_return(-1,offset)
    cap=np.array(WEST)+np.array([[0.,3.4+offset],[0.,-3.4-offset]])
    border=np.vstack((left,south,cap,top[::-1],a-full*_side(north),a+full*_side(north),arc,
                      b-full*_side(east),b+full*_side(east),back,right[::-1]))
    assert Polygon(border).is_valid
    west=len(left)+len(south)
    north_cut=west+2+len(top)
    return border,[west,north_cut,north_cut+2+len(arc),len(border)-1]


def _road(s,colour):
    g=s.static
    points,normals,width=_line()
    outline,openings=_outline(points,normals,width,0.)
    road=Polygon(outline)
    g.poly(road,.107,colour[2])
    def band(start,end,y,mat):
        a,_=_outline(points,normals,width,start)
        b,_=_outline(points,normals,width,end)
        def at(row,h):return row[0],h,row[1]
        for i in range(len(a)-1):
            if i in openings:continue
            g.quad(at(a[i],y),at(a[i+1],y),at(b[i+1],y),at(b[i],y),mat)
            if start==0:
                g.quad(at(a[i],.107),at(a[i+1],.107),at(a[i+1],y),at(a[i],y),mat)
                g.quad(at(b[i],y),at(b[i+1],y),at(b[i+1],.074),at(b[i],.074),mat)
            elif start>0:
                g.quad(at(b[i],y),at(b[i+1],y),at(b[i+1],-.064),at(b[i],-.064),mat)
    band(-.45,-.35,.12,colour[28])
    band(0.,.23,.26,colour[23])
    band(.23,3.4,.074,colour[1])
    line=LineString(points)
    # The last old dash is centred at 38 m. Follow arc length from the cut,
    # stop at the throat, and keep the interior of the junction unpainted.
    for u in np.arange(45.-START,line.length-1.51,7.):
        dash=substring(line,u-1.5,u+1.5).buffer(.07,cap_style='flat')
        g.poly(dash,.120,colour[3])
    for arm,stations in ((E,(17.,)),(N,(17.25,24.25,31.25,38.25,59.25))):
        v=_unit(arm-J)
        for station in stations:
            g.stroke(*(J+(station-1.5)*v),*(J+(station+1.5)*v),.120,.14,colour[3])
    g.stroke(-161.15,WEST[1],-158.15,WEST[1],.120,.14,colour[3])
    return road


def build(s):
    if s.key!='shahe':return
    s.static.begin(TAG)
    colours={m:_original_colour(s,m)for m in (1,2,3,23,28)}
    colours[1]='tile:'+colours[1]
    colours[2]='road:'+colours[2]
    counts=_cut(s,colours)
    road=_road(s,colours)
    # Move the assigned standard and its inventory entry together. The head
    # still faces the road and the shaft now stands beyond the west return.
    lights=s.places['Street standard']
    x,y,z,angle,k=lights[96]
    assert np.allclose((x,z),(-153.96,-310.),atol=.001,rtol=0)
    assert np.allclose(s.lamps[96],(x,z),atol=.001,rtol=0)
    lights[96]=(x,y,-322.25,angle,k)
    s.lamps[96]=(x,-322.25)
    inventory=next(row['standardLampPositions']for row in s.notes if 'standardLampPositions'in row)
    inventory[96]=[round(x,2),-322.25]
    s.notes.append(dict(section=TAG,retired=counts,area=round(road.area,3),
                        junction=J.tolist(),westReturn=list(WEST),lamp=inventory[96],
                        note='西区食堂的斜路和北侧横路分别接入球场周边道路。圆角半径按原模型路幅估计。'))
