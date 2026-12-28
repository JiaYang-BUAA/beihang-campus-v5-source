"""Shahe teaching halls 1 and 2, west forecourt.

The photograph identifies the side of each incline and the rounded rail
ends. Keep the surveyed door widths, plaques, landings and stair treads.
The low ends meet the existing shared courtyard in model coordinates.
"""
from pathlib import Path
from math import pi,sin,cos
import json

FILE='evidence/observed-ramps.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
# Door centre, jamb spacing, direction away from the door, end of
# the existing paved court, limits of the recessed wall behind the rail.
HALLS=((280.095,9.97,-1,264.19,264.14,275.11),
       (215.715,10.35,1,231.69,220.89,231.66))
X0,X1=34.145,36.075
HIGH,LOW=.686,.2035
BASE=-.081
STEEL='steel:#656866'


def _retire(s):
    """Remove whole pieces only. No other entrance or plaque is cut."""
    import numpy as np
    counts={53:0,55:0}
    def select(mat,t,lo,hi,mid):
        drop=np.zeros(len(t),dtype=bool)
        if mat==53:
            # The oblique deck side and both pairs of square posts and
            # rails can be identified by their original x coordinates.
            x=t[:,:,0]
            family=np.zeros_like(x,dtype=bool)
            for q in (X0,X1,34.171,34.221,34.1755,34.2165,
                      35.999,36.049,36.0035,36.0445):
                family |= abs(x-q)<.00008
            for a,b in ((264.99,273.39),(222.68,230.82)):
                drop |= (family.all(1)&(lo[:,2]>a)&(hi[:,2]<b)&
                         (lo[:,1]>-.001)&(hi[:,1]<1.75))
        else:
            # Two strips of 20 panels beneath the suspended grey and
            # ivory walls. The plaque and its frame are separate surfaces.
            face=((abs(lo[:,0]-36.733)<.00008)&(abs(hi[:,0]-36.733)<.00008)&
                  (lo[:,1]>.19)&(hi[:,1]<4.78))
            for *_,a,b in HALLS:
                drop |= face&(lo[:,2]>a)&(hi[:,2]<b)
        counts[mat]+=int(drop.sum())
        return drop
    s.edit({53,55},select,'sh-j1-j2-west-ramps-and-low-stone')
    assert counts=={53:552,55:80},counts

    # The later entry pass supplied a second pair of rails and base plates.
    # Remove just those complete groups, including their section counts.
    g=s.static
    retired=[0,0]
    for color,n in (('#75797a',28),('#656764',12)):
        keep=[]
        for q in g.parts[color]:
            drop=False
            if len(q)==n:
                x,y,z=q.min((0,1))
                X,Y,Z=q.max((0,1))
                for index,(a,b) in enumerate(((264.94,273.44),(222.63,230.86))):
                    if (z>a and Z<b and x>34.11 and X<36.11 and
                            y>.14 and Y<1.77 and
                            min(abs((x+X)*.5-u) for u in (34.196,36.024))<.00012):
                        retired[index]+=n
                        drop=True
                        break
            if not drop:keep.append(q)
        if keep:
            g.parts[color]=keep
        else:
            g.parts.pop(color,None)
    assert retired==[248,248],retired
    for i,n in enumerate(retired):
        g.stats['sh-J'+str(i+1)]-=n
    return counts,retired


def _wall(g,first,z,Z):
    # The plaque is between joints in the J2 photo. The bay next to
    # the doorway is a little wider than the bays continuing around it.
    palette=(('#82786a','#807769','#857c6d','#817668') if first else
             ('#eadcc4','#eee1ca','#e9ddc7','#ecdfca'))
    outer=2.31 if first else 2.367
    step=(Z-z-outer)/4
    edges=([z+i*step for i in range(5)]+[Z] if first else
           [z]+[z+outer+i*step for i in range(5)])
    levels=(.19,1.086,2.355,3.659,4.78)
    # The retained stone backing is at x=36.748. Mortar shows in the
    # actual gaps, never as a second set of lines over the same surface.
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        for j,(y,Y) in enumerate(zip(levels,levels[1:])):
            u,v=a+.009,b-.009
            h,H=y+.008,Y-.008
            x=36.732-.001*((i+j)%3)
            g.quad((x,h,u),(x,h,v),(x,H,v),(x,H,u),palette[(i*3+j*j+2*j)%4])


def _closed_rail(g,x,z,sign,length,grade):
    """One swept tube along the two rails with a curved return at each end.

    The centreline stays in the vertical plane. Adjacent bends use a shared
    ring of vertices, so the ends have no coincident caps or dangling rods.
    """
    import numpy as np
    curve=[]
    bottom,top=.802,1.037
    r=.069
    a,b=-.146,length+.109
    def bend(u,y,start):
        for i in range(6):
            angle=start-i*pi/10
            curve.append((u+r*cos(angle),y+r*sin(angle)))
    bend(a+r,HIGH+top-r,pi)
    curve.extend([(.273,HIGH+top),(length-.281,LOW+top)])
    bend(b-r,LOW+top-r,pi/2)
    bend(b-r,LOW+bottom+r,0.)
    curve.extend([(length-.281,LOW+bottom),(.273,HIGH+bottom)])
    bend(a+r,HIGH+bottom+r,-pi/2)
    n=10
    pts=np.array([[x,h,z+sign*u] for u,h in curve])
    tangent=np.roll(pts,-1,axis=0)-pts
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    e=tangent+np.roll(tangent,1,axis=0)
    e/=np.linalg.norm(e,axis=1)[:,None]
    v=np.c_[np.zeros(len(pts)),e[:,2],-e[:,1]]
    theta=np.arange(n)*2*pi/n
    rings=pts[:,None,:]+.0265*(np.cos(theta)[None,:,None]*[1.,0.,0.]+
                               np.sin(theta)[None,:,None]*v[:,None,:])
    faces=[]
    for i in range(len(pts)):
        j=(i+1)%len(pts)
        for m in range(n):
            q=(m+1)%n
            faces.extend([[i*n+m,i*n+q,j*n+q],[i*n+m,j*n+q,j*n+m]])
    g.raw(rings.reshape((-1,3)),faces,STEEL)
    for i in range(9):
        u=.184+i*(length-.378)/8
        h=grade(u);p=z+sign*u
        # Dark feet on the slope; each standard terminates in the upper
        # tube. The lower longitudinal rail crosses it at the same level.
        g.box(x,h+.022,p,.127,.057,.148,'#55534e')
        g.post(x,p,h+.043,h+top,.0225,'steel:#646768',8)
        g.post(x,p,h+.041,h+.089,.036,'steel:#5d5d5a',8)


def _ramp(g,number,row):
    z0,span,sign,court,a,b=row
    start=z0+sign*span*1.365/2
    toe=z0+sign*15.06
    length=abs(toe-start)
    def z(u):return start+sign*u
    def grade(u):
        t=min(1.,max(0.,(u-.273)/(length-.554)))
        return HIGH+(LOW-HIGH)*t
    def top(x,X,u,v,h,H,c):
        p=[(x,h,z(u)),(x,H,z(v)),(X,H,z(v)),(X,h,z(u))]
        g.quad(*(p if sign==1 else p[::-1]),c)
    def edge(x,u,v,y,Y,h,H,c,west):
        p=[(x,y,z(u)),(x,Y,z(v)),(x,H,z(v)),(x,h,z(u))]
        g.quad(*(p if (sign==1)==west else p[::-1]),c)

    # The adjoining original walkway has a thin raised cap. Support its
    # underside locally; the old cap and all five stair treads are unchanged.
    end=abs(court-start)
    g.begin('Teaching 0%d | west incline and court tie'%number)
    g.box(31.9995,.083,z((end+.264)/2),3.927,.342,end+1.544,'#948a7c')
    # The landing is already a solid block to y=-.004. Close the shallow
    # opening between its bottom and the surrounding model lawn at y=-.06.
    g.box(35.634,-.036,z0,4.069,.111,span*1.365-.029,'#8e8578')
    # Two narrow side strips meet the existing steps, wall and footway.
    # The through landing at the bottom is flush with the actual courtyard.
    for x,X in ((33.956,X0),(X1,36.739)):
        top(x,X,0,length,LOW,LOW,'#b2aa9b')
    top(33.956,36.739,length,end,LOW,LOW,'#b5ae9f')
    for x,west in ((33.956,True),(36.739,False)):
        edge(x,0,end,BASE,BASE,LOW,LOW,'#958c7d',west)
    # The court side itself closes the upper portion of the last edge.
    # The strip beneath it continues to just below the model's ground.
    g.quad((33.956,BASE,court),(36.739,BASE,court),
           (36.739,.0905,court),(33.956,.0905,court),'#988e7f')

    # Solid side returns all the way down. Architectural joints subdivide
    # the mesh itself. There is no overlay on the inclined paving.
    edges=[0.,.273,length-.281,length]
    joints=[length*j/6 for j in range(1,6)]
    for joint in joints:
        edges.extend((joint-.008,joint+.008))
    edges.sort()
    for i,(u,v) in enumerate(zip(edges,edges[1:])):
        h,H=grade(u),grade(v)
        joint=v-u<.02
        top(X0,X1,u,v,h,H,'#91897f' if joint else ('#b0a899','#b4ac9e')[(i//2)%2])
        for x,west in ((X0,True),(X1,False)):
            tone='#867b6c' if joint else ('#a39888','#a39988','#a5998a')[(i//2)%3]
            edge(x,u,v,BASE,BASE,h-.058,H-.058,tone,west)
            edge(x,u,v,h-.058,H-.058,h,H,'#928879' if joint else '#b1a99b',west)
    # The deck terminates against the retained front landing and opens
    # directly into the lower pad, not an extension of the public stairs.
    g.begin('Teaching 0%d | two rounded steel rails'%number)
    for x in (X0+.082,X1-.082):
        _closed_rail(g,x,start,sign,length,grade)
    g.begin('Teaching 0%d | stone below the suspended wall'%number)
    _wall(g,number==1,a,b)
    return dict(id='JK20'+str(number+1),high=[35.11,HIGH,start],
                low=[35.11,LOW,toe],courtZ=court,skirtBottom=BASE)


def catalog(byid,add,ref,pose):
    # The two dated Commons sources already belong to these records.
    for id,side,src in (('JK202','北','SH-J1'),('JK203','南','SH-J2')):
        b=byid[id]
        b['sourceIds']=list(dict.fromkeys([src,*b['sourceIds']]))
        b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),b['name']+'西门坡道']))
        b['entryInfo']='西门中间的四扇玻璃门配横向拉手。坡道在台阶'+side+'侧，上下两道金属扶手在端部连成圆弯。'
        if id=='JK203':
            b['entryInfo']+='门框两侧的铜牌按 2018 年照片保留。'
        b['limits']=b.get('limits','')+'坡脚接院坪的短平台和石材分缝按照片与现有模型估计。'


def build(s):
    if s.key!='shahe':
        return []
    removed,overlays=_retire(s)
    g=s.static
    ramps=[_ramp(g,n,row) for n,row in enumerate(HALLS,1)]
    s.notes.append(dict(section='Shahe | J1 J2 west inclines',evidence=FILE,
                        replacedBaseTriangles=removed,replacedRailTriangles=overlays,
                        ramps=ramps,note='保留原门扇、楼牌、入口平台和正面台阶。'))
    views=[
        ('JK202','一号楼西门北侧的坡道','one',[35.488,1.113,268.655],[27.901,1.614,261.083],38,1.38,'SH-J1',
         '一号楼西门的坡道从北侧接到门前平台。沿石材侧面向上看，两道金属扶手在台阶旁向下回弯。'),
        ('JK203','二号楼西门南侧的坡道','two',[35.972,1.551,226.753],[28.083,1.798,233.352],42,1.42,'SH-J2',
         '二号楼的坡道在西门南侧，靠近黄铜色楼牌。向下的一端接到两座教学楼之间的院坪，扶手端部能看到圆弯。')
    ]
    return [dict(id=key,title=title,code='refine-obs-ramps-'+code,target=t,eye=e,
                 fov=fov,aspect=aspect,url=SRC[src]['url'],sourceTitle=SRC[src]['title'],description=note)
            for key,title,code,t,e,fov,aspect,src,note in views]
