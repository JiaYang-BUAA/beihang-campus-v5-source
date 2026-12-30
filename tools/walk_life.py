"""Street-side elevations and through walk of No. 11, Xueyuan campus.

The passage is an exterior paved footway. The two residential vestibules end
at opaque door panels. No permissions or occupant spaces are inferred.
"""
from collections import Counter
from math import hypot
import numpy as np
from shapely.geometry import Polygon, box, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from refine_xy import Face
from sitekit import Geometry, ROOT, read

FILE='evidence/walk-life.json'
DATA=read(ROOT/FILE)
TOP=20.33
PITCH=(TOP-.06)/6.
AXIS=-82.256
HALF=2.398
SOUTH=-9.514
NORTH=-24.
WING=-16.393
SHELL=[(-144,WING),(-111,WING),(-111,NORTH),(-50,NORTH),(-50,WING),(-18,WING),
       (-18,-2),(-51,-2),(-51,SOUTH),(-110,SOUTH),(-110,-2),(-144,-2)]
# Registered to each wing, between the exterior end and the turn into the
# centre bay. Door widths are estimates.
DOORS=(round(-144+33*(142.9-126.6)/(142.9-109.6),3),
       round(-18-32*(34.5-18.5)/(51.-18.5),3))
PLATE='#c9cfcf'
TRIM='#dedfdb'
STONE='stone:#b0aea3'
FRAME='#919da1'
SEAM='#929d9f'
EDGE='#677279'
RETURN='#848c8d'
GLASS=('pane:#456579','pane:#496676','pane:#3b556a','pane:#405c6c')


def replace_detail(g,old,count):
    """Retire exact previously generated batches, not other objects in a box."""
    removed=0
    for col,parts in old.parts.items():
        wanted=Counter(t.tobytes() for t in parts)
        keep=[]
        for t in g.parts[col]:
            q=t.tobytes()
            if wanted.get(q,0)>0:
                wanted[q]-=1
                removed+=len(t)
            else:
                keep.append(t)
        assert not +wanted,(col,sum(wanted.values()))
        if keep:g.parts[col]=keep
        else:del g.parts[col]
    for name,n in old.stats.items():
        if n:g.stats[name]-=n
    assert removed==count,removed
    return removed


def _retire(s):
    from second_xy import _eleven
    def old(m,t,lo,hi,c):
        # Include the five solid stair blocks starting at Y=.030. The
        # middle one alone spans the full height across the old door.
        return ((lo[:,0]>-144.186)&(hi[:,0]<-17.814)&(lo[:,2]>-24.186)&
                (hi[:,2]<.15)&(lo[:,1]>.023)&(hi[:,1]<20.647))
    k=len(s.strip)
    s.edit({59},old,'No. 11 | old intersecting shells, staircase plugs and wrong-side doors')
    count=sum(row['removed'] for row in s.strip[k:])
    assert count==4280,count
    ref=Geometry('xueyuan')
    _eleven(ref)
    return count,replace_detail(s.static,ref,2592)


def sheet(f,a,b,lo,hi,d,col):
    if b-a>.0005 and hi-lo>.0005:
        f.pane((a+b)*.5,(lo+hi)*.5,d,b-a,hi-lo,col)


def window(f,a,b,y,Y,i,j,depth=-.158,silver=True):
    """Recesses with side returns, drained sill and a short upper vent."""
    width=b-a
    mid=(a+b)/2
    bar=mid+(-1 if j%2 else 1)*width*.103
    frame='#c1caca' if silver else '#d9d8cd'
    for side,u in ((-1,a),(1,b)):
        f.fin(u,y,Y,depth,.015,RETURN)
        f.pane(u+side*.029,(y+Y)/2,.026,.065,Y-y+.092,frame)
    f.blade(mid,y,depth,.107,width,'#9fa6a4')
    f.pane(mid,y-.046,.107,width+.068,.092,TRIM)
    f.blade(mid,y-.092,-.021,.107,width+.068,RETURN)
    f.blade(mid,Y,depth,.019,width,'#7d8586')
    f.pane(mid,Y+.037,.021,width+.11,.074,TRIM)
    f.pane(mid,(y+Y)/2,depth,width,Y-y,frame)
    glass=GLASS[(i*3+j)%4]
    if silver:
        for u,v in ((a+.057,bar-.03),(bar+.03,b-.057)):
            sheet(f,u,v,y+.061,Y-.079,depth+.022,glass)
        f.pane(mid,Y-.137,depth+.04,width-.072,.121,'#2c414b')
    else:
        for u,v in ((a+.06,bar-.026),(bar+.026,b-.06)):
            sheet(f,u,v,y+.066,Y-.469,depth+.023,glass)
            sheet(f,u,v,Y-.411,Y-.059,depth+.024,'pane:#59727e')


def door(f,u,half=1.722,depth=-.342,base=.263,top=2.884,colour=PLATE,project=1.39):
    """Exterior face only. The recess ends at the leaves, with no back room."""
    for side in (-1,1):
        v=u+side*half
        f.fin(v,base,top,depth,.073,RETURN)
        f.box(v+side*.126,1.64,.036,.249,2.865,.213,colour)
        f.box(v+side*.125,.393,.077,.293,.406,.233,STONE)
    f.blade(u,top,depth,.036,2*half,EDGE)
    f.pane(u,(top+base)*.5,depth,2*half,top-base,'#44535a')
    for j in range(4):
        v=u+(j-1.5)*half/2
        w=half/2-.069
        f.pane(v,(base+2.304)*.5,depth+.021,w,2.238-base,'pane:#2c444f' if j in (1,2) else 'pane:#38515c')
        f.pane(v,(top+2.35)*.5,depth+.028,w,top-2.427,'pane:#4b606b')
        f.pane(v,base+.145,depth+.034,w,.154,'#6a767a')
        f.pane(v,1.286,depth+.032,w,.061,'#9aabae')
    for side in (-1,1):
        v=u+side*.127
        for h in (.969,1.72):
            f.box(v,h,depth+.109,.046,.063,.189,FRAME)
        f.box(v,1.347,depth+.202,.044,.824,.056,'#c3c6c5')
    f.box(u,base-.05,.408,half*2+.614,.1,1.613,STONE)
    f.box(u,base-.086,1.319,half*2+.782,.081,.226,'#aaa9a1')
    f.box(u,top+.123,(project-.074)/2,half*2+.811,.222,project+.158,FRAME)
    f.box(u,top+.237,(project-.041)/2,half*2+.902,.077,project+.214,colour)
    f.pane(u,top+.06,project+.052,half*2+.774,.037,'#5f696c')


def _equipment(f,u,y):
    # Slotted metallic cover in the narrow dark strip, with a lighter
    # square behind it as seen in the sports photographs.
    f.pane(u,y,.068,1.062,1.387,'#626f73')
    f.pane(u,y+.023,.082,.877,.842,'#a9ada5')
    for side in (-1,1):
        f.box(u+side*.535,y,.064,.063,1.46,.165,'#92999a')
    for j in range(7):
        v=y+(j-3)*.186
        f.blade(u,v,.047,.157,1.054,'#b9bfba')
        f.pane(u,v-.02,.157,1.052,.04,'#959e9b')
    f.box(u,y-.795,.077,1.237,.088,.252,FRAME)


def _south_wing(g,x,X):
    pitch=(X-x-.76)/5
    f=Face(g,(x+X)*.5,-2,0,1)
    w=X-x
    f.pane(0,.146,0,w,.656,STONE)
    for j in range(5):
        u=(j-2)*pitch
        f.pane(u,10.112,.004,1.236,19.312,'#757e80')
        for i in range(6):
            y=.06+i*PITCH
            Y=min(y+PITCH,19.579)
            base=max(y,.47)
            bot,head=y+.849,min(y+2.719,19.453)
            _equipment(f,u,y+1.807)
            for side in (-1,1):
                a,b=sorted((u+side*.618,u+side*pitch/2))
                v=u+side*pitch*.252
                A,B=v-.886,v+.886
                sheet(f,a,A,base,Y,0,PLATE)
                sheet(f,A,B,base,bot,0,PLATE)
                sheet(f,A,B,head,Y,0,PLATE)
                sheet(f,B,b,base,Y,0,PLATE)
                window(f,A,B,bot,head,i,2*j+(side>0),-.216)
            if i:
                for sgn in (-1,1):
                    f.pane(u+sgn*(pitch/2+.638)*.5,y,.021,pitch/2-.642,.025,SEAM)
        f.pane(u+pitch/2-.015,10.056,.034,.029,19.142,SEAM)
    for sgn in (-1,1):
        f.box(sgn*(w/2-.19),10.061,.013,.403,19.813,.206,'#bac4c6')
    f.box(0,20.006,.064,w+.089,.941,.322,PLATE)
    f.pane(0,19.569,.233,w+.07,.065,EDGE)
    f.lines(0,w-.139,19.62,20.432,.241,23,.026,'#a4abad')


def _clad(f,a,b,portal=None,end=False):
    """Pale side and north courses. Keep the marked opening in the first bay."""
    span=b-a
    count=max(1,round((span-.773)/(5.776 if end else 3.497)))
    pitch=(span-.917)/count
    w=min(pitch*.61,1.512 if end else 1.924)
    for i in range(6):
        y=.06+i*PITCH
        Y=y+PITCH
        low=y+.836
        high=min(y+2.735,19.461)
        apertures=[]
        for j in range(count):
            u=a+.4585+pitch*(j+.5)
            if portal is not None and i==0 and abs(u-portal)<2.417+w/2:continue
            apertures.append((u-w/2,u+w/2,low,high,False))
        if portal is not None and i==0:
            apertures.append((portal-1.722,portal+1.722,.263,2.884,True))
        last=a
        for j,(l,r,L,H,entry) in enumerate(sorted(apertures)):
            sheet(f,last,l,y,Y,0,PLATE)
            sheet(f,l,r,y,L,0,PLATE)
            sheet(f,l,r,H,Y,0,PLATE)
            if entry:door(f,portal)
            else:window(f,l,r,L,H,i,j)
            last=r
        sheet(f,last,b,y,Y,0,PLATE)
        if i:sheet(f,a,b,y-.024,y+.008,.016,SEAM)
    sheet(f,a,b,-.179,.06,0,STONE)
    pieces=[(a,b)] if portal is None else [(a,portal-1.769),(portal+1.769,b)]
    for l,r in pieces:
        sheet(f,l,r,.041,.49,.028,'#999f9e')
        sheet(f,l,r,.499,.567,.032,FRAME)
    for i in range(1,count):
        v=a+.4585+i*pitch
        f.pane(v,11.866,.025,.024,16.745,'#a6afae')
        if portal is None or abs(v-portal)>2.16:
            f.pane(v,1.926,.024,.021,2.714,'#a6afae')
    sheet(f,a,b,19.582,20.313,.043,'#d1d6d5')
    f.lines((a+b)/2,span-.05,19.606,20.29,.058,count*2,.026,'#a6afaf')


def _arcade(g):
    # Map nodes 12873266806 and 12872760914 lie on opposite faces. The
    # cross-section here is an estimate from one existing storey and the
    # width of the adjacent lane. Cut both ground walls all the way through.
    span=SOUTH-NORTH
    for n,v,l,r in [(1,SOUTH,-110.,-51.),(-1,NORTH,-111.,-50.)]:
        f=Face(g,AXIS,v,0,n)
        a,b=sorted(((l-AXIS)*n,(r-AXIS)*n))
        _clad(f,a,-HALF-.254)
        _clad(f,HALF+.254,b)
        for side in (-1,1):
            f.box(side*(HALF+.127),10.06,.014,.254,20.455,.491,'#aeb8ba')
            f.box(side*(HALF+.138),.411,.077,.296,.497,.541,STONE)
        f.box(0,3.397,.047,2*HALF+.659,.356,.831,'#b4bfbe')
        f.pane(0,3.522,.474,2*HALF+.623,.049,TRIM)
        for i in range(5):
            low=3.566+i*3.351
            f.pane(0,low+1.677,.013,HALF*2,3.351,PLATE)
            f.pane(0,low+1.721,.057,4.458,2.386,'#6d777b')
            for j in range(4):
                u=(j-1.5)*1.089
                f.pane(u,low+1.73,.079,1.028,2.227,GLASS[(j//2+i)%4])
                f.pane(u,low+2.532,.103,1.025,.079,FRAME)
            f.box(0,low+.501,.106,4.516,.097,.279,'#c2caca')
            f.pane(0,low+.109,.031,4.771,.026,SEAM)
    for side in (-1,1):
        f=Face(g,AXIS+side*HALF,(SOUTH+NORTH)/2,-side,0)
        f.pane(0,1.622,0,span,3.326,'stone:#a4a7a2')
        f.box(0,.442,.018,span-.197,.532,.159,STONE)
        f.pane(0,.734,.049,span-.34,.035,EDGE)
        for u in np.linspace(-span/2+.816,span/2-.816,9):
            f.pane(u,1.982,.018,.023,2.432,'#848681')
        for y in (1.535,2.403):
            f.pane(0,y,.028,span-.18,.021,'#8b8c86')
    g.flat(AXIS,(SOUTH+NORTH)*.5,2*HALF,span,3.269,'#b8b7ae')
    for u in np.linspace(NORTH+.832,SOUTH-.832,5):
        g.box(AXIS,3.23,u,2*HALF+.042,.126,.196,'#a3a8a6')
    for u in np.linspace(NORTH+2.471,SOUTH-2.471,4):
        g.box(AXIS,3.238,u,1.226,.085,.289,'#878984')
        g.flat(AXIS,u,1.086,.21,3.19,'#e8e4d4')


def building(g):
    shape=orient(Polygon(SHELL),sign=1.)
    assert shape.is_valid
    points=list(shape.exterior.coords)
    g.begin('Residence 11 | new wing depths and two northern thresholds')
    for (a,b),(c,d) in zip(points,points[1:]):
        if b==d and b in (NORTH,SOUTH):continue
        if b==d==-2:
            _south_wing(g,min(a,c),max(a,c))
            continue
        f=Face(g,(a+c)/2,(b+d)/2,d-b,a-c)
        h=hypot(c-a,d-b)*.5
        u=None
        if b==d==WING:
            x=DOORS[int(a>-80.)]
            u=(x-f.x)*f.nz
        _clad(f,-h,h,u,a==c)
    g.begin('Residence 11 | exterior passage and upper glazing')
    _arcade(g)
    g.poly(shape,20.318,'#979994')
    g.poly(shape.buffer(.064,join_style=2).difference(shape.buffer(-.232,join_style=2)),20.549,'#bdc5c4',.263)
    g.poly(shape.buffer(.091,join_style=2).difference(shape.buffer(-.263,join_style=2)),20.606,'#d9dbd4',.069)
    return shape

def pavers(g,outline,y=.197):
    g.poly(outline,y,'walk:#b5b2a6',.363)
    rim=outline.difference(outline.buffer(-.124,join_style=2))
    g.poly(rim,y+.008,'stone:#c9c6bc')


def _land(s,shape):
    g=s.static
    g.begin('Residence 11 | stone footways and campus south frontage')
    # The existing inner lane is level .197. The original road strip below
    # the building (.047) and yellow/white centreline (.120) stay buried.
    lanes=[box(AXIS-2.342,-27.675,AXIS+2.342,13.114),
           box(-151.236,11.966,-12.546,14.797)]
    for x in DOORS:
        lanes.extend([box(x-1.941,-27.675,x+1.941,WING),
                      box(x-4.217,WING-4.366,x+4.217,WING)])
    walk=unary_union(lanes)
    assert walk.is_valid
    pavers(g,walk)
    # A taper on the north side meets the approach from the circular garden.
    # The south edge runs level with the existing sidewalk along South Road.
    for x,X,z,Z,y,Y in [(AXIS-2.291,AXIS+2.291,-34.54,-32.325,.047,.197),
                        (-151.236,-12.546,14.797,16.412,.197,.046)]:
        g.quad((x,y,z),(X,y,z),(X,Y,Z),(x,Y,Z),'walk:#bdb9ac')
        for u in (x,X):
            g.quad((u,y,z),(u,Y,Z),(u,-.142,Z),(u,-.142,z),'#a6a69b')
    for z in np.arange(-27.11,11.75,.981):
        g.flat(AXIS,z,4.357,.019,.207,'#998f88')
    for z in np.arange(-26.674,11.79,.981):
        for dx in (-1.072,.042,1.112):
            g.flat(AXIS+dx,z,.017,.944,.209,'#a3a096')
    for x in DOORS:
        for z in np.arange(-27.204,WING-1.723,.912):
            g.flat(x,z,3.566,.018,.206,'#a19e96')
    for x in np.arange(-150.28,-12.9,1.254):
        if abs(x-AXIS)>2.4:g.flat(x,13.394,.021,2.533,.208,'#a5a39a')
    s.protect(walk,'Residence 11 | keep the paved axis and both thresholds clear',.594)
    # Planting on the unpaved shoulders only. Leave the whole passage and
    # both of the original long lines of view open between the tree crowns.
    area=box(-146.16,-27.667,-16.551,11.97)
    planting=area.difference(unary_union([shape,walk]))
    g.poly(planting,.092,'lawn:#7c994f',.269)
    for x in DOORS:
        for side in (-1,1):
            hedge(g,x+side*8.715,WING-2.163,7.069,.997)
    for x,w in [(-128.,27.),(-100.76,12.69),(-63.86,16.49),(-34.795,26.7)]:
        z=1.17 if abs(x+80.)>34 else -5.911
        hedge(g,x,z,w,1.346)
    for j,x in enumerate((-139.361,-114.831,-46.922,-21.344)):
        p=Point(x,-22.378)
        assert walk.distance(p)>2.7 and shape.distance(p)>2.697
        s.place('Way tree',x,.091,-22.378,j*2.399,.738+.04*(j%3))
    # Low granite margins return at the passage mouths. The hedge boxes
    # stop well short of the uninterrupted footway.
    for side in (-1,1):
        for z,w in [(-25.677,2.51),(-4.932,7.51)]:
            g.box(AXIS+side*2.587,.161,z,.207,.229,w,STONE)
    return walk


def hedge(g,x,z,w,d):
    """Short clipped hedges with continuous planted beds and varied tops."""
    base=box(x-w/2,z-d/2,x+w/2,z+d/2).buffer(.092,quad_segs=3)
    g.poly(base,.174,STONE,.302)
    g.poly(base.buffer(-.117),.182,'lawn:#778947')
    rng=np.random.default_rng(round((x+330.)*17.39+d*182.))
    sections=[]
    for v in np.linspace(x-w*.5+.098,x+w*.5-.098,round(w/.214)):
        h=.71+.043*np.sin(v*2.311)+.028*rng.uniform(-1,1)
        span=.424*d
        sections.append([(v+rng.uniform(-.019,.019),y+rng.uniform(-.014,.014),
                          z+off*span+rng.uniform(-.022,.022))
                         for off,y in [(-.674,.18),(-1.,.316),(-.924,h-.138),
                               (-.68,h-.034),(-.16,h),(.35,h+.007),(.69,h-.028),
                               (.958,h-.147),(1.,.366),(.74,.183)]])
    for a,b in zip(sections,sections[1:]):
        for k in range(len(a)-1):
            colors=('#667b46','#617944','#647e3f','#6a8243') if 2<=k<=6 else (
                    '#4e6432','#4b6536','#506934','#46612e')
            g.quad(a[k],b[k],b[k+1],a[k+1],colors[int(rng.integers(4))])
    for p in (sections[0],sections[-1]):
        g.raw(p,[(0,j,j+1)for j in range(1,len(p)-1)],'#4c6836')
    for v in np.linspace(x-w/2+.238,x+w/2-.238,max(1,round(w/.622))):
        s=1 if rng.uniform()<.5 else -1
        g.orb(v,.537+rng.uniform(-.041,.079),z+s*.361*d,.292,.148,.156,
              ('#596d36','#5b723e','#5d773a')[int(rng.integers(3))],5,3)


def views(data,prefix):
    result=[]
    for bid,code,title,target,eye,fov,aspect,key,note in data['views']:
        ref=data['sources'][key]
        result.append(dict(id=bid,code='refine-obs-'+prefix+'-'+code,title=title,
                           target=target,eye=eye,fov=fov,aspect=aspect,description=note,
                           url=ref['url'],sourceTitle=ref['title']))
    return result


def register(byid,ref,data,namespace,footprints):
    for bid,parts in data['buildings'].items():
        b=byid[bid]
        poly=Polygon(footprints[bid])
        assert poly.is_valid and not poly.is_empty
        b.update(foot=[dict(shell=footprints[bid])],bounds=list(poly.bounds),
                 area=round(poly.area,2),facade=parts['facade'],roof=parts['roof'],
                 limits=parts['limits'],latestChange=parts['change'],geometryUpdated=True)
        b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),*parts['aliases']]))
        for k in parts['sources']:
            src=data['sources'][k]
            name=namespace+'.'+k.upper()
            ref(name,src['title'],src['url'],src['observation'],src['date'])
            b['sourceIds']=[name,*[i for i in b['sourceIds'] if i!=name]]


def build(s):
    assert s.key=='xueyuan'
    retired=_retire(s)
    shape=building(s.static)
    walk=_land(s,shape)
    s.notes.append(dict(section='Residence 11 | pedestrian connection through the middle bay',
        retired=retired,northDoors=list(DOORS),axis=AXIS,pavedArea=round(walk.area,2),source=FILE))
    return views(DATA,'walklife')


def catalog(byid,add,ref,pose):
    register(byid,ref,DATA,'WALKLIFE',{'SS111':SHELL})
