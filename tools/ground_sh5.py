"""Shahe's Century Bell, with independent photographs of both inscriptions.

Keep the surveyed axis, the stepped stone plinth and the existing heights.
Profiles follow the two public obliques and a south-facing close view. This
is a visual interpretation of a casting, not a survey or a glyph tracing.
"""
import json
from pathlib import Path
from math import pi,cos,sin
import numpy as np
from shapely.geometry import Polygon,LineString
from shapely.geometry.polygon import orient
from sitekit import Geometry,parts,tri,rings
from td_signs import text

FILE='evidence/ground-sh5.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
ORIGIN=np.array([-2.21,.904,242.42])
CAST='patina:#505248'
FACE='patina:#56574b'
EDGE='patina:#706c5a'
LIT='patina:#817b62'
DEEP='patina:#303834'
ROOT='patina:#46483c'


def _solid(g,p,front,back,col=CAST,edge=DEEP):
    """Extrude the outline. Front and back are signed depths in bell space."""
    for shape in parts(p if hasattr(p,'exterior')or hasattr(p,'geoms')else Polygon(p)):
        q=orient(shape,sign=1)
        v,f=tri(q)
        n=len(v)
        g.raw(np.c_[v,np.full(n,front)],f,col)
        g.raw(np.c_[v,np.full(n,back)],f[:,::-1],col)
        for ring in rings(q):
            for (x,y),(X,Y)in zip(ring,np.roll(ring,-1,axis=0)):
                g.quad((x,y,front),(x,y,back),(X,Y,back),(X,Y,front),edge)


def _ribbon(g,path,width,front,back,col=CAST):
    p=LineString(path).buffer(width/2,quad_segs=6,cap_style=2,join_style=1)
    _solid(g,p,front,back,col)


def _loft(g,profile,col,segments=64):
    a=np.linspace(0,2*pi,segments,endpoint=False)
    belts=[np.c_[centre+rx*np.sin(a),np.full_like(a,y),rz*np.cos(a)]for y,centre,rx,rz in profile]
    idx=np.arange(segments)
    for k in range(len(belts)-1):
        i=idx;j=(idx+1)%segments
        v=np.concatenate((belts[k],belts[k+1]))
        g.raw(v,np.c_[i,j,j+segments,i,j+segments,i+segments].reshape(-1,3),col)
    for k in (0,-1):
        y,centre,_,_=profile[k]
        f=np.c_[np.full(segments,segments),idx,(idx+1)%segments]
        g.raw(np.vstack([belts[k],[centre,y,0]]),f if k==0 else f[:,::-1],col)


def _casting(g):
    # A closed drum inside the asymmetric pierced frame. The right foot
    # turns upwards, while the west support sweeps down to the stone.
    _loft(g,[(.009,.165,1.009,.854),(.708,.163,.995,.856),(3.384,.148,.837,.721),
             (3.692,.108,.783,.67),(3.974,.093,.692,.61),(4.173,.057,.432,.516),
             (4.332,.047,.192,.391)],CAST)
    _loft(g,[(.001,.167,1.131,.994),(.074,.167,1.128,.993),
             (.686,.167,1.058,.926),(.741,.167,1.049,.916)],FACE)
    west=[(-2.46,.003),(-2.423,.153),(-2.364,.226),(-2.292,.28),(-2.052,.343),
          (-1.925,.402),(-1.834,.512),(-1.787,.681),(-1.585,3.208),(-1.526,3.705),
          (-1.459,3.944),(-1.371,4.095),(-1.233,4.218),(-1.003,4.315),(-.683,4.349),
          (.183,4.355),(.212,4.118),(-.443,4.021),(-.754,3.939),(-.922,3.827),
          (-1.037,3.678),(-1.101,3.441),(-1.343,.003)]
    east=[(1.353,.003),(2.324,.003),(2.415,.108),(2.38,.463),(2.226,.547),
          (2.147,.31),(1.96,.297),(1.823,.353),(1.749,.462),(1.688,.66),(1.481,3.548),
          (1.408,3.91),(1.317,4.12),(1.166,4.293),(.976,4.353),(.139,4.381),
          (.283,4.125),(.698,4.033),(.853,3.948),(.957,3.799),(1.059,3.388)]
    _solid(g,west,.327,-.84,CAST)
    _solid(g,east,.213,-.764,CAST)
    # Five round bosses and the visible rolling return on the west flank.
    _solid(g,[(-.871,.011),(-.848,3.203),(-.789,3.348),(-.579,3.446),
              (-.368,3.582),(-.231,3.767),(-.213,3.915),(-.284,4.095),
              (-.451,4.22),(-.138,4.292),(.035,4.167),(.096,3.978),(.067,3.811),
              (-.067,3.587),(-.311,3.353),(-.511,3.184),(-.536,.011)],.975,.488,FACE)
    for j in range(5):
        g.orb(-.842,.856+j*.464,.842,.131,.146,.124,EDGE,14,8)
    for y in (1.781,2.439):
        g.box(-1.049,y,.318,.706,.322,.52,ROOT)
        for h in (-.141,.141):g.box(-1.049,y+h,.596,.674,.029,.052,EDGE)
        for x in (-1.254,-1.037,-.82):
            path=[(x-.095,y-.098),(x+.093,y-.098),(x+.093,y+.091),(x-.055,y+.091),
                   (x-.055,y-.032),(x+.022,y-.032),(x+.022,y+.027)]
            _ribbon(g,path,.023,.621,.57,EDGE)
    # In the photograph from the north the crown runs into a broad,
    # reverse curl which overhangs the top of the inscribed panel.
    _solid(g,[(-.812,.012),(-.812,2.921),(-.995,3.37),(-1.069,3.81),
              (-1.048,4.064),(-.927,4.219),(-.684,4.291),(-.423,4.256),
              (-.167,4.194),(.342,4.124),(.716,4.051),(.761,3.809),(-.16,3.795),
              (-.344,3.743),(-.462,3.614),(-.392,3.456),(-.142,3.295),(.566,3.198),
              (.612,2.974),(-.497,2.921),(-.557,.012)],-.462,-.994,FACE)


def _crown(g):
    def arc(x,y,r,a,b):return [(x+r*cos(t),y+r*sin(t))for t in np.linspace(a,b,21)]
    # Keep clear channels between the front and returned bands; they are
    # visible against the sky in the square and from the low west side.
    _ribbon(g,[(-.694,4.276),(.83,4.276)]+arc(.83,4.721,.445,-pi/2,pi/2)+[(-.246,5.166)],
            .334,.329,-.456)
    _ribbon(g,[(-.472,5.195),(.681,5.195)]+arc(.681,5.557,.362,-pi/2,pi/2)+[(-.546,5.919)],
            .305,.243,-.438)
    _ribbon(g,[(.437,5.029),(.437,4.578),(.362,4.501),(-.381,4.501)]+
            arc(-.381,4.847,.346,-pi/2,-1.5*pi)[1:]+[(.311,5.193)],.24,.918,.191,FACE)
    _ribbon(g,[(-.073,5.188)]+arc(-.4,5.49,.302,-pi/2,-1.5*pi)+[(.406,5.792)],
            .244,.824,.138,FACE)
    # Back return behind the front inscription and two terminal blocks.
    _ribbon(g,[(-.486,4.467),(.336,4.467)]+arc(.336,4.783,.316,-pi/2,pi/2)[1:]+
            [(-.273,5.099),(-.361,5.608)],.217,-.33,-.812,FACE)
    for y in (4.684,5.336):
        g.box(-1.032,y,-.055,.852,.247,.727,CAST)
        g.box(-1.467,y,-.133,.288,.334,.714,FACE)
        g.box(-1.454,y,.241,.25,.287,.061,EDGE)
    g.box(-.056,5.939,0,2.893,.108,1.25,DEEP)
    g.box(-.056,6.035,0,3.025,.198,1.311,FACE)


def _face_z(x,y,side):
    # A shallow cylindrical skin lets an outlined stroke follow the bronze.
    return side*(.98-.031*np.asarray(y)-.125*(np.asarray(x)-.137)**2)


def _panel(g,side):
    lo,hi=(-.535,.857)if side>0 else(-.606,.899)
    bot=.711;top=3.485 if side>0 else 3.119
    u=np.linspace(lo,hi,33)
    for a,b in zip(u,u[1:]):
        p,q,r,h=(np.array([x,y,_face_z(x,y,side)])for x,y in ((a,bot),(b,bot),(b,top),(a,top)))
        if side>0:g.quad(p,q,r,h,FACE)
        else:g.quad(h,r,q,p,FACE)
        for u,v in ((p,q),(r,h)):
            g.quad(u,v,(v[0],v[1],.291*side),(u[0],u[1],.291*side),ROOT)
    for x in (lo,hi):
        g.quad((x,bot,.291*side),(x,top,.291*side),(x,top,_face_z(x,top,side)),
               (x,bot,_face_z(x,bot,side)),ROOT)
    class Letters:
        def raw(self,v,f,col):
            x,y=np.asarray(v)[:,:2].T
            a=np.c_[x,y,_face_z(x,y,side)+.024*side]
            g.raw(a,f,col)
            edges=np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
            _,ix,count=np.unique(np.sort(edges,axis=1),axis=0,return_index=True,return_counts=True)
            u,w=edges[ix[count==1]].T
            base=a-[0,0,.038*side]
            m=np.stack((a[u],base[u],base[w],a[w]),axis=1)
            g.raw(m.reshape(-1,3),(np.arange(len(m))[:,None]*4+[0,1,2,0,2,3]).reshape(-1,3),DEEP)
    cols=((.529,'尚德务实'),(-.032,'求真拓新'))if side>0 else ((-.154,'德才兼备'),(.428,'知行合一'))
    for x,word in cols:
        for i,ch in enumerate(word):
            y=3.039-.623*i if side>0 else 2.695-.506*i
            text(Letters(),ch,(x,y,0),.455 if side>0 else .401,LIT,'south'if side>0 else'north')


def _ornament(g):
    # Model the lower relief as a repeated angular meander. The small
    # eroded marks in the original casting are deliberately not transcribed.
    def point(t,y,offset=.012):
        rx=1.137-.115*y+offset;rz=1.001-.11*y+offset
        return np.array([.167+rx*sin(t),y,rz*cos(t)])
    for y in (.084,.646):
        a=np.linspace(0,2*pi,81)
        for t,q in zip(a,a[1:]):
            g.quad(point(t,y-.017),point(q,y-.017),point(q,y+.017),point(t,y+.017),EDGE)
    for side in (0,pi):
        for k in range(-6,7):
            t=side+k*.183
            for j in range(2):
                y=.241+j*.233
                path=[(-.076,.093),(.074,.093),(.074,-.08),(-.053,-.08),
                      (-.053,.039),(.019,.039),(.019,-.025)]
                for (u,v),(U,V)in zip(path,path[1:]):
                    d=.012 if u==U else 0.;e=.012 if v==V else 0.
                    g.quad(point(t+u-d,y+v-e),point(t+U-d,y+V-e),
                           point(t+U+d,y+V+e),point(t+u+d,y+v+e),EDGE)


def _spots(g):
    for x,z in ((2.81,3.133),(3.178,3.149),(-3.093,-3.131)):
        sign=1 if z>0 else -1
        # Plinth top in local coordinates is zero. Light feet meet the
        # surrounding granite at 0.4235 m in model coordinates.
        g.box(x,-.449,z,.254,.061,.173,'#43473f')
        g.beam((x,-.426,z),(x,-.206,z+.131*sign),.237,.165,'#363c39')
        g.beam((x,-.362,z-.069*sign),(x,-.177,z+.042*sign),.181,.027,'#c6c9b8')


def catalog(byid,add,ref,pose):
    b=byid['SH-BELL']
    b['facade']='灰白色石台上是镂空的铜钟。朝主楼方向望去，南面竖排写着“尚德务实、求真拓新”。绕到北面，可见“德才兼备、知行合一”。'
    b['limits']+=' 两侧题字分别核对照片，用通用字体示意。上下交错的回纹、支脚曲率和近地小灯位置按照片近似。'
    b['geometryUpdated']=True
    b['latestChange']='保留原中轴位置和三层石阶。补上朝向主楼的另一面校训，校正钟肩曲面、顶部回钩和下缘纹带。'
    b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),'沙河大钟','世纪之声铜钟','大钟北面校训']))


def build(s):
    if s.key!='shahe':return []
    tag='shahe-bell-original-casting'
    s.edit({68},lambda m,t,l,h,c:((l[:,0]>-4.697)&(h[:,0]<.221)&(l[:,2]>241.305)&
           (h[:,2]<243.47)&(l[:,1]>.89)&(h[:,1]<7.06)),tag)
    n=sum(r['removed']for r in s.strip if r['tag']==tag)
    assert n==7679,n
    g=Geometry('shahe')
    g.begin('bell')
    _casting(g);_crown(g);_panel(g,1);_panel(g,-1);_ornament(g);_spots(g)
    s.static.begin('Shahe | Century Bell, inscriptions on both faces')
    for col,blocks in g.parts.items():
        marks=(np.concatenate(blocks).astype(float)+ORIGIN).astype('f')
        s.static.parts[col].append(marks)
        s.static.stats[s.static.section]+=len(marks)
    s.notes.append(dict(section='Shahe | Century Bell, inscriptions on both faces',
        evidence=FILE,retired=n,
        note='保留原三层石台，分别按两侧实景校正铜钟外轮廓与下缘纹带。原有题字、补入的北面校训均沿钟面排布。'))
    views=[
        ('north','朝向主楼的校训',[-2.091,2.817,241.568],[-2.527,2.804,237.129],43,'north',
         '从主楼一侧走到铜钟前，右列是“德才兼备”，左列是“知行合一”。字形按项目通用字体示意。'),
        ('school','以教学楼为背景的大钟北面',[-2.21,3.721,242.418],[-9.381,2.245,234.619],44,'north',
         '钟脚在石台上向外翻。北面校训上方的回钩沿钟肩伸出，回钩旁边可以看到教学楼前面的高挑门架。'),
        ('south','南面两列题字',[-1.931,2.941,243.287],[-.971,2.753,247.736],45,'south',
         '面向国实楼，铜钟上的两列字从右向左是“尚德务实、求真拓新”。下缘有一圈较密的几何纹带。'),
        ('hook','钟顶的镂空回钩',[-2.289,6.133,242.543],[1.586,4.804,246.461],33,'close',
         '铜钟顶端的回钩前后错开，两道空隙之间有一道横带。最上方是一条平伸的顶板。'),
        ('west','铜钟侧边的圆钉和回纹',[-3.07,3.113,243.063],[-5.708,2.584,245.39],39,'close',
         '钟肩一侧沿弯折的边缘排列着圆钉。两道纹带伸到支脚之间，近看可以分辨回纹的转折。'),
        ('square','从石阶前望向大钟和主楼',[-2.078,3.477,242.421],[.914,2.36,255.533],43,'south',
         '灰白色石阶分为三层，草坪旁有低矮小灯。从这一面抬头看，主楼两翼之间的玻璃连楼在远处。')]
    return [dict(id='SH-BELL',title=t,code='refine-obs-groundsh5-'+tag,target=target,eye=eye,
                 fov=fov,aspect=1.435,url=SRC[k]['url'],sourceTitle=SRC[k]['title'],description=note)
            for tag,t,target,eye,fov,k,note in views]
