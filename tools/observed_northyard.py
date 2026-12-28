"""Hangzhou. The two low buildings between the north basketball courts and the river.
Orthophoto envelopes are cross-checked in evidence/observed-northyard.json.
The gate in the wall is a visible break, not an assertion about public access.
"""
from math import ceil, pi, sin, cos
import numpy as np
from shapely.geometry import box as rect
from sitekit import tri

WEST=(-58.45,-454.83,-31.05,-437.76)
EAST=(-13.38,-452.46,2.49,-437.57)
YARD=(-77.02,-458.46,7.16,-428.54)
GAP=(-21.42,-17.32)
Y=.152
VR='https://www.720yun.com/vr/b9ejzgwnvv6?s=15110397'
AERIAL='https://h3i.buaa.edu.cn/__local/7/BA/B1/437EC07A994F07327DE4D3AD66C_3F2205D8_4E8634.jpg'
PANEL='#e7e4dc'
BAND='#c6c9c6'
SLATE='#899298'
FRAME='#bac1c3'
REVEAL='#9ca2a1'

def _strip(s):
    def old(mat,v,lo,hi,mid):
        return ((lo[:,0]>=-81)&(hi[:,0]<=4.6)&(lo[:,2]>=-460)&(hi[:,2]<=-432.4)&(hi[:,1]>.03))
    start=len(s.strip)
    s.edit({70,71},old,'hz-northyard-former-low-buildings')
    n={r['mat']:r['removed'] for r in s.strip[start:]}
    assert n=={70:1452,71:64},n

class Side:
    """A pierced wall on a cardinal axis. The last coordinate measures outward."""
    def __init__(self,g,x,z,nx,nz):
        self.g,self.x,self.z,self.nx,self.nz=g,x,z,nx,nz
    def p(self,u,h,out=0):
        return (self.x+u*self.nz+out*self.nx,h,self.z-u*self.nx+out*self.nz)
    def block(self,u,h,out,w,height,depth,col):
        x,y,z=self.p(u,h,out)
        self.g.box(x,y,z,depth if self.nx else w,height,w if self.nx else depth,col)
    def wall(self,length,top,openings):
        panel=rect(0,Y-.035,length,top)
        for u,w,b,t,_ in openings:
            panel=panel.difference(rect(u-w/2,b,u+w/2,t))
        assert panel.is_valid and panel.geom_type=='Polygon'
        v,f=tri(panel)
        self.g.raw([self.p(u,h) for u,h in v],f,PANEL)
        lo=.009
        for start,end in sorted((u-w/2,u+w/2)for u,w,b,_,_ in openings if b<.48)+[(length-.013,length)]:
            if start>lo:self.block((lo+start)*.5,Y+.161,.018,start-lo,.353,.072,'#a3a5a0')
            lo=end
        self.block(length/2,top-.405,.038,length+.012,.12,.088,BAND)
        for u,w,b,t,style in openings:self.inset(u,w,b,t,style)
    def inset(self,u,w,b,t,style):
        g=self.g;p=self.p;box=self.block
        deep=.19 if style=='pane' else .287
        h=t-b;mid=(b+t)*.5
        a=u-w/2;c=u+w/2
        for xx in (a,c):g.quad(p(xx,b),p(xx,t),p(xx,t,-deep),p(xx,b,-deep),REVEAL)
        for y in (b,t):g.quad(p(a,y),p(c,y),p(c,y,-deep),p(a,y,-deep),'#b8b9b0')
        col={'pane':'#354854','service':'#a49f93','shade':'#364047','north':'#62757a'}[style]
        g.quad(p(a,b,-deep),p(c,b,-deep),p(c,t,-deep),p(a,t,-deep),col)
        for xx in (a+.039,c-.039):
            box(xx,mid,-deep+.038,.074,h-.005,.106,FRAME)
        for y in (b+.043,t-.043):
            box(u,y,-deep+.041,w-.126,.084,.087,FRAME)
        if style=='pane':
            # Two leaves divided by a shallow transom. The sill is proud of the stone.
            box(u,mid,-deep+.05,.061,h-.085,.074,'#bac5c9')
            box(u,b+h*.685,-deep+.064,w-.102,.065,.053,FRAME)
            box(u,b-.018,.053,w+.167,.073,.213,BAND)
            box(u,t+.048,.04,w+.116,.073,.128,'#f4f3eb')
            for d in (-1,1):
                box(u+d*w*.225,b+h*.8,-deep+.006,w*.395,h*.185,.016,'#526570')
        else:
            if style!='shade':
                box(u,mid,-deep+.079,.054,h-.11,.064,'#a6ada9')
                box(u,t-.386,-deep+.041,w-.143,.381,.052,'#465862')
                for j in range(4):
                    box(u,t-.245-j*.082,-deep+.076,w-.191,.022,.058,FRAME)
            else:
                # The shadow of the recess hides the leaf in the panorama.
                box(a+.185,mid,-deep+.118,.24,h-.092,.125,'#55595a')
            box(u,b-.017,-.044,w+.039,.066,.512,'#a1a7a5')

def _cap(g,bounds,h):
    x,z,X,Z=bounds;w=X-x;depth=Z-z;m=(x+X)/2;n=(z+Z)/2
    g.tile([x+.1,z+.1,X-.1,Z-.1],h-.246,'#c7c9c5')
    for t in (z+.104,Z-.104):
        g.box(m,h-.091,t,w+.043,.327,.253,'#d9d8cf')
        g.box(m,h+.103,t,w+.177,.071,.365,'#f3f3eb')
    for r in (x+.1,X-.1):
        g.box(r,h-.087,n,.234,.341,depth-.404,'#dadbd6')
        g.box(r,h+.101,n,.337,.073,depth-.511,'#eceee7')
    for i in range(1,int(w/3.3)):
        g.flat(x+i*3.3,n,.023,depth-.5,h-.24,'#b6b9b6')

def _west(g):
    x,z,X,Z=WEST;w=X-x;d=Z-z;h=5.64
    front=Side(g,x,Z,0,1)
    # Six slim openings, in two groups either side of the ladder.
    xs=[5.78,7.65,9.52,17.82,19.69,21.56]
    front.wall(w,h,[(u,1.14,1.496,3.48,'pane') for u in xs])
    for u in (23.12,25.52):
        front.block(u,4.091,.208,1.05,.568,.439,'#656b6d')
        front.block(u,4.121,.441,.882,.279,.07,'#d8d9d1')
    for u in (13.451,14.057):
        front.block(u,3.26,.282,.052,6.361,.055,'#939995')
        for y in (.95,2.77,4.58,5.49):front.block(u,y,.14,.037,.04,.29,SLATE)
    for t in range(20):front.block(13.754,.62+t*.294,.304,.655,.042,.052,'#929895')
    front.block(w/2,4.845,.172,w+.01,.108,.36,'#c5c5bd')
    for u in (1.023,10.23,23.93,26.96):
        front.block(u,2.634,.054,.108,4.922,.129,'#e0ded3')
    for u in (.28,w-.27):
        g.post(x+u,Z+.17,.211,5.283,.078,FRAME)
    back=Side(g,X,z,0,-1)
    back.wall(w,h,[(u,1.271,.198,2.56,'north') for u in (1.9,5.22,8.49,11.77,15.22,18.51,21.86,25.41)])
    Side(g,X,Z,1,0).wall(d,h,[(u,1.56,.205,2.825,'north') for u in (3.64,8.48,13.36)])
    Side(g,x,z,-1,0).wall(d,h,[])
    _cap(g,WEST,h)
    # Light covers project over both side passages. Northern section is only
    # modelled from oblique photos. No interior or service use is inferred.
    for edge,k in ((X,1),(x,-1)):
        centre=edge+1.864*k
        g.box(centre,3.78,-445.65,3.867,.149,13.27,'#dfe4e4')
        g.box(edge+3.764*k,3.688,-445.65,.122,.237,13.336,'#a5afb1')
        for a in (-451.68,-448.78,-445.61,-442.543,-439.582):
            g.box(centre,3.62,a,3.843,.135,.111,SLATE)
            g.box(edge+3.666*k,1.915,a,.092,3.514,.111,'#a4aca9')
            g.beam((edge+k*.066,3.004,a),(edge+k*1.963,3.678,a),.076,.092,FRAME)
    g.box(-44.578,3.553,z-1.01,26.272,.173,2.104,'#c4cecf')
    for j in range(9):
        u=x+(.934+j*3.224)
        g.box(u,1.879,z-1.872,.117,3.47,.125,'#acb0b0')
    for dx in (0,.625):
        g.post(X+.17,Z-1.16-dx,.231,5.909,.102,SLATE,9)
        g.pipe([X+.17,5.855,Z-1.16-dx],[X-1.09,5.855,Z-1.16-dx],.094,SLATE)
    # Three groups of slender capped stacks are visible from the courts.
    for u,cnt in ((2.48,3),(12.745,4),(23.42,5)):
        for j in range(cnt):
            a=x+u+(j-(cnt-1)/2)*.985
            b=Z-3.161
            y=8.321+.03*(j%2)
            g.box(a,5.572,b,.561,.442,.62,'#abaea6')
            g.post(a,b,5.703,y,.139,'#a9b2b3',10)
            g.post(a,b,y-.092,y+.229,.23,'#c2c9cb',10)
            g.post(a,b,6.7,6.793,.181,'#848f94',8)
        g.box(x+u,6.643,Z-3.343,cnt*.984,.083,.105,'#8e9493')
    g.box(-44.71,5.773,-448.024,18.864,.833,6.693,'#d7d7d1')
    g.box(-44.71,6.233,-448.024,19.005,.104,6.835,'#e3e5e0')
    for r in (-56.74,-32.816):
        for a in (-451.89,-448.02,-444.16):
            g.box(r,5.667,a,1.367,.49,1.894,'#adb5b6')

def _east(g):
    x,z,X,Z=EAST;w=X-x;d=Z-z;h=5.49
    south=Side(g,x,Z,0,1)
    south.wall(w,h,[(2.147,1.043,1.18,3.166,'pane'),(6.10,1.814,.195,3.02,'service'),
                    (10.05,1.91,.195,3.02,'shade'),(13.97,1.036,1.18,3.166,'pane')])
    for u in (6.10,10.05):
        south.block(u,3.136,.651,2.5,.147,1.358,'#e3ddce')
        south.block(u,3.073,1.32,2.542,.122,.083,'#bfb9ad')
        for t in (-.914,.914):
            g.beam(south.p(u+t,2.863,.035),south.p(u+t,3.066,.926),.045,.071,'#aeaaa1')
    north=Side(g,X,z,0,-1)
    north.wall(w,h,[(u,1.34,.185,2.51,'north') for u in (1.425,3.77,6.485,11.85)])
    Side(g,x,z,-1,0).wall(d,h,[(u,.937,1.317,3.236,'pane') for u in (2.12,6.73,11.42)])
    Side(g,X,Z,1,0).wall(d,h,[])
    _cap(g,EAST,h)
    for a in (x+.161,X-.159):
        g.post(a,Z+.115,.185,5.33,.061,'#d6d4cb')

def _yard(site):
    g=site.static
    l,b,r,f=YARD;a,A=GAP
    # Paving is cut around the buildings. No floor at the court is raised.
    yard=rect(l,b,r,f).difference(rect(*WEST)).difference(rect(*EAST))
    g.poly(yard,Y,'#d5cdc0',.226)
    for j in range(1,8):
        z=b+j*3.74
        joint=rect(l+.194,z-.013,r-.173,z+.013).intersection(yard)
        if not joint.is_empty:g.poly(joint,Y+.004,'#b4ac9f')
    for j in range(1,17):
        x=l+j*4.968
        joint=rect(x-.012,b+.17,x+.012,f-.18).intersection(yard)
        if not joint.is_empty:g.poly(joint,Y+.006,'#beb8af')
    # Narrow grilles in the paving trace three sides of the larger footprint.
    for q in (-62.87,-26.43):
        g.flat(q,-446.618,.177,21.274,Y+.022,'#686f6d')
        for i in range(36):
            g.flat(q,-456.99+i*.592,.18,.045,Y+.028,'#acada5')
    g.flat(-44.636,-435.881,36.604,.21,Y+.018,'#757a76')
    for i in range(61):g.flat(-62.37+i*.592,-435.881,.045,.214,Y+.027,'#a8aca8')
    # The low return wall faces the courts. Keep the gap and bridge leg clear.
    def fence(u,v,offset,side=False):
        n=max(1,round((v-u)/4.21))
        def block(t,h,width,height,thick,col):
            if side:g.box(offset,h,t,thick,height,width,col)
            else:g.box(t,h,offset,width,height,thick,col)
        block((u+v)/2,1.163,v-u,2.206,.217,'#dcdad2')
        block((u+v)/2,2.309,v-u+.04,.103,.311,'#efede7')
        block((u+v)/2,.243,v-u+.03,.25,.245,'#b8b6ad')
        for i in range(1,n):
            block(u+(v-u)*i/n,1.163,.14,2.157,.268,'#e7e5dc')
    fence(l,a,f);fence(A,r,f)
    for t in (a,A):
        g.box(t,1.16,f,.327,2.306,.364,'#e9e6dc')
        g.box(t,2.357,f,.371,.112,.425,'#f1f0eb')
    for t in (l,r):fence(b+.075,f-.129,t,True)
    fence(l-.073,r+.076,b)
    # The path terminates on the existing north court boundary at z=-425.
    # Leave strips of turf between wall and path on both sides of the gap.
    g.tile([-90.69,-426.871,9.061,-425.008],.126,'#797e80')
    for z in (-426.91,-425.057):
        for x,X in [(-90.65,a-.09),(A+.12,9.063)]:
            g.box((x+X)/2,.066,z,X-x,.161,.083,'#c9c9c4')
    g.quad((a,Y,f),(a,.126,-426.871),(A,.126,-426.871),(A,Y,f),'#a59e90')
    for u,v in [(a-.103,-1),(A+.109,1)]:
        g.box(u,.065,(f-426.851)/2,.079,.179,-426.843-f,'#cbcac3')
    # The external path adjoins grass over the long axis. Cap the visible sides.
    for pos in (-426.871,-425.008):
        g.quad((-90.69,-.064,pos),(9.061,-.064,pos),(9.061,.123,pos),(-90.69,.123,pos),'#85847d')
    for pos in (-90.69,9.061):
        g.quad((pos,-.064,-426.871),(pos,-.064,-425.008),(pos,.126,-425.008),(pos,.126,-426.871),'#85847d')
    # The basketball fence and the full-size yard are different enclosures.
    # Keep room for the court lamps already in the baseline.
    site.protect(rect(l-.19,b-.22,r+.2,f+.2),'hz-northyard')
    site.protect(rect(-90.74,-427.02,9.18,-425.008),'hz-northyard-path')
    site.protect(rect(a-.1,f-.026,A+.1,-426.842),'hz-northyard-gap')

def build(site):
    if site.key!='hangzhou':return []
    _strip(site)
    g=site.static
    g.begin('hz-northyard-west')
    _west(g)
    g.begin('hz-northyard-east')
    _east(g)
    g.begin('hz-northyard-court')
    _yard(site)
    site.notes.append(dict(section='HZ-NG',evidence='evidence/observed-northyard.json',
        formerFootprints=[[-78,-456,-35,-434],[-15,-456,2,-434]],
        shells=[WEST,EAST],compound=YARD,wallGap=GAP,
        useConfirmed=False,publicEntryClaimed=False))
    return _views()

def _views():
    def frame(code,title,eye,target,fov,ratio,text,source=VR):
        return dict(id='HZ-NG',code='refine-obs-northyard-'+code,title=title,eye=eye,
            target=target,description=text,fov=fov,aspect=ratio,url=source,
            sourceTitle='北航招生网 · 杭州北区球场全景' if source==VR else '北航国新院 · 北岸向南航拍')
    return [
        frame('court','球场北侧的两座低楼',[-49.71,19.05,-388.31],[-34.3,1.44,-442.29],50,1.66,
              '从蓝色篮球场上方向北看，围墙后是两幢浅色低楼。西座屋面露出三簇竖管，东座前有两处短檐，院墙在两楼之间留有缺口。'),
        frame('west','窄窗与屋面竖管',[-36.7,6.68,-417.28],[-44.89,3.71,-437.58],49,1.44,
              '西座外墙上有两组三联窄窗，中间靠墙设爬梯，侧边的浅色雨棚沿着楼身向北延伸。'),
        frame('east','东座的两个门篷',[-19.03,3.652,-430.37],[-6.316,2.044,-439.163],55,1.44,
              '沿院内硬地向东北望，西侧墙面有窄窗。南墙两扇门各有一块短雨篷，两端各有一扇窗。'),
        frame('roof','从北岸看屋面与侧廊',[-24.621,37.6,-505.91],[-32.55,1.61,-443.21],44,1.47,
              '从北岸向南看，较宽的西座在右，东座在左。浅色屋面之外是朝向球场的院墙。北侧照片摄于施工期间，后续的地面与开口按俯视图估计。',AERIAL)
    ]

def catalog(byid,add,ref,pose):
    b=byid['HZ-NG']
    def outline(foot):
        x,z,X,Z=foot
        return {'shell':[[x,z],[X,z],[X,Z],[x,Z]]}
    b.update(name='北门内侧附房',geometryUpdated=True,foot=[outline(WEST),outline(EAST)],
        bounds=[WEST[0],WEST[1],EAST[2],EAST[3]],area=round(sum(rect(*t).area for t in (WEST,EAST)),2),
        target=[-43.67,2.9,-445.12],distance=92,top=8.67,
        position='杭州国际校园北门桥以东、北区篮球场北边。两幢低楼分处同一座浅色院子内。',
        facade='西座两组三联窄窗之间有爬梯，两侧有雨棚。东座南面是两处短檐，西墙有窄窗。',
        roof='西座高低两层浅色屋面，南沿可见三组金属竖管。东座为带矮女儿墙的平屋顶。',
        latestChange='按北岸航拍、球场全景和俯视影像调整两座低楼的轮廓，补南侧围墙、窄路与院内铺装。',
        review='北侧施工照片和球场全景从两个方向显示同一座院墙开口。屋面标高和墙体分段均为近似。',
        limits='校图未标楼号和用途。院内视角用来说明建筑外形，不能据此判断能否进入。门窗尺寸和管道分组按照片估计，北面施工后的变化未测。')
    b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),'北门内侧未标注建筑','北门附房','球场北侧附房','北区球场附房']))
