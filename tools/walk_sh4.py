"""The planted walk between the two pairs of east dormitories.

The public panorama looks north from the road between Dormitories 1 and 2.
Register the planting shapes against the 2026 campus map. The low furniture,
flower colours and tree spacing are illustrative, not an inventory.
"""
import json
from pathlib import Path
from math import pi,sin,cos
import numpy as np
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from sitekit import parts

FILE='evidence/walk-sh4.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
Y=.183
# Keep the original trunks in the west leg. Leave a walking gap between
# the eastern end of the L and the three smaller beds.
ELBOW=Polygon([(313.944,-101.95),(319.414,-101.95),(319.414,-69.784),
               (325.71,-69.784),(325.71,-66.464),(313.944,-66.464)])
SQUARES=(-72.11,-83.54,-95.01)
LOOP=Polygon([(313.931,-130.405),(331.963,-130.405),(331.963,-120.062),
              (319.534,-120.062),(319.534,-109.137),(313.931,-109.137)],
             [[(319.534,-127.994),(329.137,-127.994),(329.137,-123.728),(319.534,-123.728)]])
GARDEN=[ELBOW,*(box(328.447,z-2.459,333.196,z+2.459)for z in SQUARES),LOOP]
WALK=box(309.76,-130.536,334.935,-66.157)
EAST=Polygon([(340.421,-66.157),(347.787,-66.157),(347.787,-98.16),
              (345.167,-102.257),(345.167,-130.536),(340.421,-130.536)])
ROAD=box(334.935,-130.536,340.421,-63.701)


def _plaza(g):
    g.begin('Shahe | plaza and lane between east dormitories')
    # North end of the pavement meets the existing offset walk to the two
    # entrances. Pave the open part of the old strip below that walk.
    g.poly(WALK,Y,'tile:#aba99e',.276)
    g.poly(EAST,Y,'tile:#aaa99f',.277)
    throat=Polygon([(324.868,-136.992),(330.232,-134.903),
                    (330.232,-130.536),(324.868,-130.536)])
    g.poly(throat,.212,'tile:#b1aba1',.302)
    g.poly(box(242.422,-68.796,309.76,-66.157),.167,'tile:#a6a79f',.252)
    # A raised joint across the entrance road used to continue over the
    # footway. The side road now meets the east-west carriageway directly.
    g.poly(ROAD,.193,'road:#717775',.121)
    for x in (335.087,340.269):
        for z,Z in ((-130.536,-107.798),(-103.13,-65.243)):
            g.flat(x,(z+Z)*.5,.071,Z-z,.205,'#e3e2d8')
    # Taper the final stone strip between the two existing hedge ends.
    g.quad((336.855,.232,-134.461),(336.124,.212,-130.536),
           (339.956,.212,-130.536),(339.655,.232,-134.461),'tile:#b4afa5')
    # Narrow ramps at the surviving transverse path north of No.4.
    for left,right in ((308.396,309.76),(345.167,346.586)):
        a,b=(.124,.184)if left<320 else(.184,.125)
        g.quad((left,a,-107.305),(left,a,-103.536),(right,b,-103.536),
               (right,b,-107.305),'tile:#a9a698')
    for x in (310.102,333.912,341.224):
        g.flat(x,-98.352,.236,64.167,.194,'#c2a673')
        for h in (-.058,.061):
            g.flat(x+h,-98.352,.018,64.115,.203,'#d3b886')
    # Repeat the pale transverse strip at the two places visible in the
    # panorama. The dark flush joints are clipped before the beds.
    free=WALK.union(EAST).difference(unary_union(GARDEN).buffer(.03))
    def cover(shape,level,col):
        for p in parts(free.intersection(shape)):
            if p.area>.001:g.poly(p,level,col)
    for z in (-71.686,-80.287,-91.423,-105.42,-113.956):
        cover(box(310.32,z-.557,345.08,z+.557),.194,'tile:#c5c3b7')
    for z in np.arange(-129.594,-66.319,1.399):
        cover(box(309.833,z-.009,347.811,z+.009),.204,'#8b8a82')
    for x in np.arange(310.922,347.5,1.265):
        cover(box(x-.01,-130.478,x+.01,-66.212),.21,'#96988c')
    for z in (-110.157,-83.201,-74.64):
        g.disk(323.348,z,.327,.219,'#666961',24)
        g.arc(323.348,z,.263,.226,.026,'#888a82',n=24)
        for k in range(5):
            g.flat(323.348,z+.063*(k-2),.341,.021,.232,'#565d58')


def _bench(g,x,z,along=False):
    # Stone ends and five separate slats. Bench length follows the bed.
    def part(u,y,v,w,h,d,col):
        if along:g.box(x+v,y,z+u,d,h,w,col)
        else:g.box(x+u,y,z+v,w,h,d,col)
    for u in (-.861,.861):
        part(u,.377,0,.238,.438,.583,'#b7b5a9')
        part(u,.552,0,.24,.111,.625,'#cccabc')
    part(0,.557,0,2.188,.105,.505,'#837669')
    for i in range(5):
        part(0,.642,(i-2)*.114,2.317,.076,.098,'#946b4b' if i%2 else '#866349')


def _green(s):
    g=s.static
    g.begin('Shahe | planted elbow, seating and tree pits')
    for p in GARDEN:
        assert p.is_valid
        g.poly(p,.269,'#b9b3a6',.161)
        g.poly(p.buffer(-.109,join_style='mitre'),.288,'lawn:#83905a',.033)
    # The planting on the east side of the elbow is seen against
    # the low stone seats. Keep the existing high trees behind this hedge.
    def hedge(a,b,n):
        g.beam((a[0],.467,a[1]),(b[0],.467,b[1]),.549,.372,'#5c7737')
        for i,(x,z)in enumerate(np.linspace(a,b,n)):
            s.place('Privet',x,.489,z,.984*i,.863+.069*sin(i*1.452))
    hedge((318.949,-100.962),(318.949,-70.239),40)
    hedge((319.641,-69.341),(325.103,-69.341),8)
    hedge((314.544,-66.898),(325.083,-66.898),15)
    hedge((314.677,-120.534),(331.335,-120.534),22)
    hedge((319.025,-119.842),(319.025,-109.642),14)
    for i,z in enumerate(SQUARES):
        hedge((328.918,z-1.954),(328.918,z+1.954),6)
        hedge((329.368,z+1.959),(332.672,z+1.959),5)
        for j in range(11):
            s.place('Tuft',329.547+.574*(j%5),.288,z+.288+.417*(j//5),j+.512*i,.905)
    # Orange blooms visible under the trees. Use crossed petals rather
    # than a flat graphic or reproducing any part of the panorama.
    for j,(x,z,dx,dz,n) in enumerate(((319.942,-68.827,.191,0,27),
                   (318.31,-88.68,0,.177,39),(318.334,-97.29,0,.173,27),
                   (329.75,-82.2,.175,0,17),(329.57,-93.771,.175,0,18))):
        for i in range(n):
            u=x+dx*i+.128*cos(i*1.861+j)
            v=z+dz*i+.132*sin(i*.73+j)
            h=.779+.167*sin(i*2.43+j)
            g.quad((u-.024,.273,v),(u+.024,.273,v),(u+.015,h,v+.086),
                   (u-.016,h,v+.086),'#657d30')
            g.orb(u,h,v+.088,.099,.071,.081,('#dc8427','#ebb14b','#d77222')[(i+j)%3],4,2)
    # Timber seats at the corner and along the longer leg.
    for z in (-73.372,-76.108,-85.067,-87.896,-97.472,-100.266):
        _bench(g,320.098,z,True)
    for x,z in ((321.117,-70.35),(323.812,-70.35),(321.61,-119.373),(324.331,-119.373)):
        _bench(g,x,z)
    # A mature and a braced tree alternate between the square lawns and
    # flush pits. Young supports fall within the wider square paving cuts.
    for i,z in enumerate(SQUARES):
        s.place('Way tree',331.615,.292,z-.683,angle=1.423*i,scale=(.824,1.026,.941)[i])
    for i,z in enumerate((-77.68,-89.164,-100.772,-112.086,-117.677)):
        x=332.437
        g.box(x,.182,z,1.998,.099,1.994,'#bdb7ab')
        g.flat(x,z,1.791,1.781,.241,'#75624a')
        g.border(x,z,1.654,1.654,.251,.044,'#877a66')
        s.place('Braced sapling',x,.24,z,angle=.47*i,scale=1.143)
    s.place('Way tree',323.837,.286,-68.155,angle=2.113,scale=1.008)
    for x,z,a in ((312.591,-67.462,pi/2),(334.573,-75.769,0.),
                  (334.573,-102.878,0.),(341.746,-117.049,pi)):
        s.place('Residence curved arm light',x,.197,z,a)
    # The east-side cycle row stops at a crossing and stays clear of the
    # projecting gable. None of these positions claims a marked parking bay.
    for i,z in enumerate((-86.033,-87.213,-88.305,-89.677,-95.531,-96.612)):
        s.place('Cycle blue' if i%3 else 'Cycle gold',346.358+.098*cos(i),.187,z,
                angle=pi+.108*sin(i),scale=.974)


def catalog(byid,add,ref,pose):
    b=byid['SS203']
    b['facade']+=' 南边的铺地沿着折角绿篱展开。条凳靠树荫一侧，三块方形绿地排在通向4公寓的支路边。'
    b=byid['SS204']
    b['facade']+=' 西南角可以看见一列树池、绿地和南北向的支路。'
    for bid in ('SS203','SS204'):
        b=byid[bid]
        b['limits']+=' 校图用于确定绿地形状，树位、灯、花色和座椅按生活区全景近似。'


def build(s):
    if s.key!='shahe':return []
    _plaza(s.static)
    _green(s)
    s.notes.append(dict(section='Shahe | south approach to Dormitories 3 and 4',evidence=FILE,
        beds=[list(np.round(p.bounds,3))for p in GARDEN],note='折形绿地和三处方块取自校图。保留西侧成排树木，铺地与门前步道在转角相接。'))
    views=[
       ('SS203','cross','从横路看公寓前的铺地',[325.157,1.618,-82.821],[326.731,1.811,-60.804],59,'panorama',
        '从学生1公寓与2公寓之间的路口向北看，树下有成排石脚条凳，右侧是较深的南北向支路。'),
       ('SS203','seat','绿篱转角的两张条凳',[321.621,1.041,-70.275],[326.002,1.511,-75.28],48,'panorama',
        '折角绿地的内侧并排摆着浅色石脚、木色坐面的条凳。低矮绿篱后有花丛。'),
       ('SS203','border','从树下看步道边的花带',[318.734,1.124,-84.348],[322.638,1.782,-79.314],43,'panorama',
        '树木与绿篱之间可见橙黄色小花。铺地边缘留有窄道，座椅顺着绿地摆开。'),
       ('SS204','avenue','4公寓西侧的树池与支路',[337.287,1.168,-95.544],[339.081,1.886,-68.985],44,'panorama',
        '两排公寓之间的支路在4公寓一侧。树池沿路排列，幼树有斜撑，靠楼端有自行车。'),
       ('SS204','strip','支路旁的幼树与花坛',[332.152,1.263,-78.597],[327.472,1.637,-73.821],49,'panorama',
        '方形绿地和较小的树池间留有铺地。树池有浅色收边，树干旁的小撑杆按照片近似。'),
       ('SS204','row','三处方形绿地',[327.048,1.021,-85.426],[325.293,53.617,-78.406],51,'campus',
        '从上方可以看见西边绿地在路口折转，东边沿着支路有三片方形绿地。轮廓按校图与旧树位置对齐。'),
       ('SS203','return','楼间步道与围合绿地',[324.127,1.774,-121.122],[308.412,28.561,-105.352],51,'campus',
        '北段绿地围住一块小铺地，一侧延伸到南边的横道。树木和灯的位置仅按全景可见部分补充。')]
    return [dict(id=bid,title=title,code='refine-obs-walksh4-'+code,target=t,eye=e,fov=fov,
        aspect=1.454,url=SRC[key]['url'],sourceTitle=SRC[key]['title'],description=desc)
        for bid,code,title,t,e,fov,key,desc in views]
