"""West pitches and the public frontage south of the ancillary building."""
import json
from pathlib import Path
from math import pi,sin
import numpy as np
from shapely.geometry import Polygon,box
from sitekit import Geometry
import site_sports
from ground_sh3 import retire,fence,lights,EDGE

FILE='evidence/ground-sh4.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
PITCH=[-136.5,-300.,-56.,-271.7]
LINE='#fcf9ec'
PALE='#e8e8de'


def _football(s):
    # This older white material held a complete offset pitch outline, with
    # another pair of goals in the new goal mouths. Leave other white paint.
    tag='west-pitch-offset-lines'
    s.edit({28},lambda m,t,l,h,c:(l[:,0]>-135.26)&(h[:,0]<-65.37)&(l[:,2]>-293.27)&
           (h[:,2]<-274.51)&(h[:,1]<2.3),tag)
    assert sum(r['removed']for r in s.strip if r['tag']==tag)==852
    g=s.static
    donor=Geometry('shahe');donor.begin('old pitch fence')
    site_sports.frame_group(donor,PITCH,.234,4.11)
    site_sports.fence(donor,(-96.5,-300.),(-96.5,-271.7),.234,3.61,True)
    donor.tile(PITCH,.225,'#51834c')
    n=retire(g,donor)
    # Retain the two placements and the four physical nets, but replace the
    # generic penalty rectangles with the rounded marks visible in the photo.
    kit=s.models['west-soccer']
    kit.parts.pop('#f8f5e4')
    kit.parts['#387f36']=kit.parts.pop('#4d7e47')
    kit.parts['#85b938']=kit.parts.pop('#538450')
    half=18.35;w=.09;mouth=1.715;r=5.756
    kit.border(0,0,22.2,36.7,.025,w,LINE)
    kit.flat(0,0,22.12,w,.023,LINE)
    kit.arc(0,0,3.62,.021,w,LINE,n=58)
    kit.disk(0,0,.143,.026,LINE,14)
    for end in (-1,1):
        kit.disk(0,(half-9.45)*end,.139,.026,LINE,14)
        kit.flat(0,end*(half-r),2*mouth,w,.022,LINE)
        for side in (-1,1):
            a=(pi if side<0 else 1.5*pi)if end==1 else (0 if side>0 else pi/2)
            kit.arc(side*mouth,end*half,r,.022,w,LINE,a,a+pi/2,n=32)
        # White frame wheels at the base of the movable net.
        for side in (-1,1):
            kit.pipe((side*mouth-.055,.077,end*(half+.873)),(side*mouth+.055,.077,end*(half+.873)),.069,'#525d5b',8)
    g.tile([-136.5,-300.,-55.78,-271.7],.225,'#42883e')
    anchors={(-55.78,-300.),(-55.78,-271.7)}
    for start,stop,gate in [
        ((-136.5,-300.),(-96.5,-300.),(36.824,2.418)),
        ((-96.5,-300.),(-55.78,-300.),(5.83,2.418)),
        ((-136.5,-271.7),(-96.5,-271.7),(36.824,2.418)),
        ((-96.5,-271.7),(-55.78,-271.7),(36.87,2.418)),
        ((-136.5,-300.),(-136.5,-271.7),None),
        ((-96.5,-300.),(-96.5,-271.7),(25.247,2.33)),
        ((-55.78,-300.),(-55.78,-271.7),None)]:
        fence(g,anchors,start,stop,gate)
    lights(g,[(x,-271.988,-1)for x in (-133.,-116.11,-101.975,-91.907,-76.931,-63.034)]+
             [(x,-299.709,1)for x in (-133.,-116.11,-103.7,-94.013,-76.913,-58.35)])
    # Open gate leaves sit against the perimeter and clear both walkways.
    for x,z,k in [(-59.63,-271.7,1),(-99.676,-271.7,1),(-90.67,-300.,-1),(-99.676,-300.,-1)]:
        for side in (-1,1):
            a=x+side*1.227;u=a+.913*side;v=z-.535*k
            g.post(u,v,.329,2.711,.035,EDGE)
            for h in (.372,2.655):
                g.beam((a,h,z),(u,h,v),.053,.06,EDGE)
            g.mesh(a,z,u,v,.392,2.65)
            g.beam((a,.412,z),(u,2.618,v),.045,.042,EDGE)
    return n



def _road_bends(g):
    # Three old axis-aligned road strips stopped at their centreline joints.
    # Fill ONLY their uncovered outside wedges. Match asphalt, curbs and path.
    for origin,a,b in [((-147.05,-263.5),(-152.149963,-263.475128),(-147.866364,-258.465759)),
                       ((-115.6,-258.4),(-116.416364,-253.365759),(-115.6,-253.3)),
                       ((-57.8,-258.4),(-57.8,-263.5),(-57.21263,-263.46606))]:
        x,z=origin
        u=np.array([a,b])-origin
        first,last=np.unwrap(np.arctan2(u[:,1],u[:,0]))
        if last<first:first,last=last,first
        angles=np.linspace(first,last,max(2,1+round((last-first)/.132)))
        def at(phi,r,y):return (x+r*np.cos(phi),y,z+r*np.sin(phi))
        for t,q in zip(angles,angles[1:]):
            g.raw([(x,.101,z),at(t,5.109,.101),at(q,5.109,.101)],[[0,2,1]],'road:#7c8383')
            g.quad(at(t,5.09,.068),at(q,5.09,.068),at(q,8.5,.068),at(t,8.5,.068),'tile:#cbcac0')
            for radius in (5.11,5.33):
                g.quad(at(t,radius,.062),at(t,radius,.26),at(q,radius,.26),at(q,radius,.062),'#d8d7cb')
            g.quad(at(t,5.11,.26),at(q,5.11,.26),at(q,5.33,.26),at(t,5.33,.26),'#d8d7cb')


def _paving(s):
    g=s.static
    # Join the elevated sport slabs to the two sidewalks. The graded outer
    # band meets the existing sidewalk along its curved edge.
    pads=box(-136.5,-300.,-55.78,-271.7).union(box(-55.78,-335,-20.,-271.7)).union(box(-89.5,-335.,-55.78,-303.98))
    g.poly(pads,.208,'#aeb49a',.29)
    concrete='#c1bcab';edge='#a69e8b'
    slabs=[(-138.018,-306.117,-136.5,-271.7),(-136.5,-306.117,-89.5,-300),
           (-89.5,-303.98,-55.78,-300),(-100.213,-308.659,-89.5,-306.117),
           (-100.213,-334.785,-89.5,-308.659),(-20.,-334.916,-17.848,-271.7),
           (-131.724,-308.566,-100.213,-306.117)]
    walk=Polygon()
    for b in slabs:walk=walk.union(box(*b))
    g.poly(walk,.193,concrete,.275)
    for x in np.arange(-136.49,-90.15,3.376):
        g.flat(x,-303.058,.027,6.117,.1965,edge)
    for z in np.arange(-307.33,-334.68,-3.279):
        g.flat(-94.862,z,10.672,.028,.1965,edge)
    boundary=-269.329
    for x,z,X,Z in ((-136.5,-271.7,-125,-268.413),(-125,-271.7,-113.41,-266.532),
                    (-113.41,-271.7,-69.43,-266.198),(-69.43,-271.7,-57.11,-265.706),
                    (-57.11,-271.7,-36.0,-263.954),(-36.,-271.7,-17.848,-262.598)):
        # The previous outer edge height is carried across the joins.
        g.quad((x,.207,z),(x,.086,boundary),(X,.086,Z),(X,.207,z),concrete)
        g.quad((x,.086,boundary),(x,-.079,boundary),(X,-.079,Z),(X,.086,Z),edge)
        boundary=Z
    g.quad((-139.229,.091,-306.117),(-139.229,.091,-271.7),(-138.018,.193,-271.7),(-138.018,.193,-306.117),concrete)
    for x in (-99.676,-90.67):
        g.flat(x,-300.597,2.236,.985,.202,'#b4b19d')


def _grove(s):
    g=s.static
    for j,x in enumerate((-132.41,-126.43,-120.318,-114.39,-108.051,-102.881,
                           -95.672,-89.438,-82.912,-76.486,-70.37,-63.992,
                           -55.92,-48.58,-41.46,-34.37,-27.54,-20.83)):
        z=(-270.35 if j<2 else -269.734 if j<4 else -268.863 if j<13 else -267.541)
        h=.217
        scale=1.083+.183*abs(sin(1.117*j))
        g.box(x,.069,z,1.381,.277,1.387,'#9b9886')
        g.flat(x,z,1.247,1.249,h,'lawn:#786d4b')
        s.place('Way tree',x,h,z,1.359*j,scale)
        g.post(x,z,h-.021,1.679+.09*sin(j),.171*scale,'#e2e0d2',8)
    for j,(x,z)in enumerate(((-135.089,-301.293),(-128.599,-301.48),(-105.35,-301.36),
                              (-95.213,-305.702),(-83.148,-302.129),(-92.905,-326.743))):
        g.box(x,.219,z,2.153,.093,1.864,'#9d9785')
        g.flat(x,z,1.958,1.726,.273,'lawn:#778443')
        s.place('South Lake willow' if j in (0,2,3)else 'Way tree',x,.255,z,1.037*j,.967+.156*(j%3))
        for i in (-1,1):s.place('Privet',x+.684*i,.271,z-.287,.72*j,.837)
    # Only sample the visible row of parked cycles. Keep the diagonal access
    # to the open south gates and leave the asphalt carriageway free.
    j=0
    for x0,num in ((-117.437,4),(-110.945,3),(-93.3,5),(-86.735,5),(-80.612,3),(-74.44,2)):
        for x in np.arange(num)*.763+x0:
            z=-270.416+.069*sin(j*2.76)
            s.place('Cycle gold'if j%4==1 else 'Cycle blue',x,.184,z,1.373+.092*sin(2.8*j),.926)
            j+=1
    for x,z in [(-78.484,-271.151),(-91.935,-300.708),(-57.019,-302.846)]:
        s.place('Twin bins',x,.205,z,0,.815)


def _frontage(s):
    """Keep the white annex footprint and roof. Reuse its existing bay axes."""
    tag='west-annex-older-two-row-screens'
    def old(mat,t,l,h,c):
        place=(l[:,0]>-132.)&(h[:,0]<-100.)&(l[:,2]>-331.)&(h[:,2]<-307.5)
        if mat==11:return place&(h[:,1]<7.1)
        if mat==53:
            stripe=(l[:,1]>3.94)&(h[:,1]<4.126)
            blocks=(l[:,1]>3.75)&(h[:,1]<4.494)&(l[:,2]>-308.54)
            return place&(stripe|blocks)
    s.edit({11,53},old,tag)
    g=s.static
    # Three lines of dark lights with cream frames and pale transoms.
    axes=np.linspace(-129.336,-102.714,9)
    def wall(x,z,dx,dz,stations,front=False):
        def panel(u,y,v,w,h,d,col):
            g.box(x+u*dx-v*dz,y,z+u*dz+v*dx,w if dx else d,h,d if dx else w,col)
        for j,u in enumerate(stations):
            for k in range(3):
                y=1.542+2.559*k
                if j==4 and front and not k:
                    panel(u,1.341,.079,2.27,2.311,.143,'#5c7071')
                    for w in (-1.165,0,1.165):panel(u+w,1.345,.161,.074,2.347,.061,PALE)
                    for h in (.433,2.062,2.497):panel(u,h,.161,2.381,.075,.061,PALE)
                    for w in (-.116,.116):panel(u+w,1.224,.228,.034,.357,.062,'#b9c2ba')
                    continue
                panel(u,y,.041,1.565,1.461,.107,['#536662','#637372','#4d6767'][(j+k)%3])
                panel(u,y+.493,.102,1.438,.367,.027,'#779083')
                for p in (-.765,.765):panel(u+p,y,.127,.083,1.538,.101,PALE)
                for p in (-.724,.251,.729):panel(u,y+p,.127,1.612,.074,.101,PALE)
                panel(u,y-.239,.121,.057,.932,.099,PALE)
                panel(u,y-.797,.135,1.714,.084,.239,'#b5b8aa')
                if front and k and (j+k)%3!=1:
                    # Pale boxes on the outer wall, without internal detail.
                    panel(u-.397,y-.613,.364,.877,.463,.512,'#dbddd2')
                    panel(u-.465,y-.613,.628,.487,.307,.021,'#87918a')
                    for p in np.arange(5):panel(u-.465,y-.73+p*.058,.644,.49,.021,.022,'#bcc1b8')
    wall(0,-308.548,1,0,axes,True)
    wall(0,-330.651,-1,0,-axes)
    ends=np.linspace(-328.183,-311.017,6)
    wall(-131.752,0,0,1,ends)
    wall(-100.298,0,0,-1,-ends)
    # Two plinth sections flank the retained door.
    for x in (-124.478,-107.572):
        g.box(x,.486,-308.431,14.159,.572,.138,'#b6b8af')
    g.box(-116.015,7.521,-308.502,31.384,.095,.141,PALE)
    return sum(r['removed']for r in s.strip if r['tag']==tag)


def catalog(byid,add,ref,pose):
    b=byid['SH-WEST-GAMES']
    b['facade']+=' 小足球场的深浅草带横贯球场，白色弧线绕过球门前方。南侧围网外有自行车和树带。'
    b['aliases']=list(dict.fromkeys(b.get('aliases',[])+['西区小足球场','西操场足球场','西区足球场南门']))
    b=byid['NORTH-03']
    b['facade']='朝向球场的白墙上可见三排浅色框窗，下扇分成两格，上方有浅色横窗。树梢遮挡了两端。'
    b['limits']+=' 仅据全景核对南面可见区。其余立面沿用模型窗轴，按三排近似延续。门位和窗数没有独立量测。'
    b['latestChange']='保留原来的白色墙体和屋面。按足球场全景把两排通用窗改成三排带上亮的浅色框窗。'
    b['aliases']=list(dict.fromkeys(b.get('aliases',[])+['西区足球场北侧白楼','西区球场附房']))


def build(s):
    if s.key!='shahe':return []
    g=s.static;g.begin('Shahe | west pitches, gates and tree-lined paths')
    old=_football(s)
    _road_bends(g);_paving(s);_grove(s)
    g.begin('Shahe | north auxiliary public white frontage')
    n=_frontage(s)
    s.notes.append(dict(section='Shahe | west pitch apron, tree belt and white facade',evidence=FILE,
        retiredWhiteTriangles=852,retiredFenceTriangles=old,retiredAnnexTriangles=n,
        note='校正两块小场的旧球门叠影和双重划线。场外补树带和铺装，保留原附房结构并校正球场侧窗列。'))
    views=[
        ('SH-WEST-GAMES','turf','小足球场的深浅草带',[-59.677,1.223,-286.598],[-74.608,1.881,-287.349],53,'pitch',
         '场地由一深一浅的横向草带组成。白色边线在球门前绕出两段圆弧，门后能看到篮球区。'),
        ('SH-WEST-GAMES','pair','两场相接的球门',[-96.503,1.275,-286.284],[-101.989,2.831,-281.155],50,'pitch',
         '两块球场中间用深绿色围网分开。球门各自朝向场内，门口的白线只保留一套。'),
        ('SH-WEST-GAMES','gate','面向树带的场边门',[-59.576,1.913,-271.97],[-65.377,1.992,-277.184],54,'trees',
         '南边的围网上可以看见有斜杆的门扇，向外是铺地和浅色树干。开口依影像近似布置。'),
        ('SH-WEST-GAMES','row','树下的自行车',[-87.65,1.064,-270.921],[-83.754,1.961,-268.537],50,'trees',
         '球场南边隔着围网就能看到路边树带和一排自行车。车辆仅按拍摄时的场景作少量示意。'),
        ('SH-WEST-GAMES','walk','从篮球场走向小足球场',[-91.357,1.921,-303.024],[-96.233,2.034,-316.437],51,'pitch',
         '篮球场和足球场之间的硬地接到白色小楼前。岔路一侧有低灌木和下垂的树冠。'),
        ('SH-WEST-GAMES','fields','西区球场和林荫路',[-93.54,.817,-295.197],[-121.349,42.822,-238.832],54,'aerial',
         '两片小足球场东西并排。靠南的一边与道路转弯处之间留有一条铺地和树带。'),
        ('NORTH-03','white','从场边望向附房白墙',[-116.118,4.31,-308.457],[-111.563,2.526,-293.286],43,'front',
         '从足球场看，白墙上可见三行窗，树冠遮住了楼两端。沿用旧模型的建筑范围和窗间距。'),
        ('NORTH-03','windows','浅色窗框和横窗',[-115.984,4.582,-308.49],[-111.114,2.69,-301.532],53,'front',
         '朝球场的窗子上面有一块浅色横窗，下方是带竖梃的两格窗。墙面下方为浅灰色基座。')]
    return [dict(id=bid,title=t,code='refine-obs-groundsh4-'+tag,target=target,eye=eye,
                 fov=fov,aspect=1.435,url=SRC[k]['url'],sourceTitle=SRC[k]['title'],description=note)
            for bid,tag,t,target,eye,fov,k,note in views]
