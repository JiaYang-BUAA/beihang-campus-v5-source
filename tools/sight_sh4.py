"""Shahe museum, the two university-built displays and their paved circles."""
from pathlib import Path
from math import cos,sin,pi
import json
import numpy as np
import observed_park as park
from sight_sh import photos,unplace,trace,oval,cap,SEAL

FILE='evidence/sight-sh4.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
SCARLET='#c04131'


def _windshield(g,lower,upper,frame,glaze):
    # Each rearward-facing side is split into two vertically divided lights.
    for side in (-1,1):
        a=np.asarray(lower)*[1,1,side]
        b=np.asarray(upper)*[1,1,side]
        for j in range(len(a)-1):
            g.quad(a[j],a[j+1],b[j+1],b[j],glaze[j%len(glaze)])
            g.pipe(a[j],b[j],.024,frame)
            v,u=b[j],b[j+1]
            if j<len(a)-2:g.quad(v,u,(u[0],u[1]+.022,0),(v[0],v[1]+.022,0),'skin:'+frame)
            else:g.raw([v,u,(v[0],v[1]+.022,0)],[[0,1,2]],'skin:'+frame)
        trace(g,a,.027,frame);trace(g,b,.03,frame)
    g.pipe(a[-1],b[-1],.028,frame)
    x,y,z=lower[0];X,Y,Z=upper[0]
    g.quad((x,y,-z),(x,y,z),(X,Y,Z),(X,Y,-Z),'skin:'+frame)



def star(g,p,x,y,side,r,tilt=0):
    # The small red-and-yellow painted mark is a surface, not a round part.
    for rad,off,col in ((r,.043,'#e2b03b'),(r*.768,.053,'#b54330')):
        def point(j):
            a=pi/2+tilt+j*pi/5
            f=rad*(1 if j%2==0 else .412)
            return park.side(p,x+f*cos(a),y+f*sin(a),side,off)
        v=[park.side(p,x,y,side,off),*[point(j)for j in range(10)]]
        g.raw(v,[(0,j+1,(j+1)%10+1)for j in range(10)],col)


def _paint(g,p):
    from td_signs import text
    for sig in (-1,1):
        def point(u,v):return park.side(p,3.006+sig*u,v,sig,.039)
        class Mark:
            def raw(self,v,f,c):
                g.raw([point(x+.27*(y-1.894),y)for x,y,z in v],f,c)
        text(Mark(),'北京-1',(.128,1.927,0),1.087,SCARLET,'south')
        for y,w in ((1.858,.071),(1.994,.027)):
            for a,b in ((-1.518,-.762),(.68,1.124)):
                g.quad(point(a,y-w*.5),point(b,y-w*.5),point(b,y+w*.5),point(a,y+w*.5),SCARLET)
        v=[point(x,y)for x,y in [(-.621,2.228),(-.522,2.248),(-.661,2.331),
                  (-.349,2.299),(-.577,1.828),(-.548,2.187),(-.683,2.167)]]
        g.raw(v,[(0,1,5),(1,2,3),(1,3,5),(3,4,5),(0,5,6)],SCARLET)
        v=[point(-.718,2.011)]
        for j in range(10):
            r=.088 if j%2==0 else .036
            v.append(point(-.718+r*cos(pi/2+j*pi/5),2.011+r*sin(pi/2+j*pi/5)))
        g.raw(v,[(0,j+1,(j+1)%10+1)for j in range(10)],SCARLET)
        trace(g,[point(-.761,1.896),point(-.706,1.757),point(-.338,1.723),point(.678,1.742)],.013,SCARLET,5)


def _bands(g,side):
    # Fit the pale paint to the existing leading edge. The contact print
    # shows two separated light bands, not rods projecting from the wing.
    def uv(z,a):
        t=z/(6.387*.824)
        x=-1.177+.007*t
        X=1.835-.064*t
        return (x+(.5+.5*cos(a))*(X-x)+.017*cos(a),
                1.412+.046*t+((.36-.095*t)*(.42+.112*cos(a))+.018)*sin(a),z*side)
    for r in (3.746,4.892):
        angles=np.linspace(-1.061,1.061,9)
        for a,b in zip(angles,angles[1:]):
            g.quad(uv(r,a),uv(r,b),uv(r+.212,b),uv(r+.212,a),'skin:#e5e2d7')
    for u in (.01,1.451):
        g.pipe((u,3.215,.49*side),(u-.463,1.433,4.843*side),.009,'#959988',5)
        g.pipe((u,1.441,.49*side),(u+.011,3.283,5.341*side),.009,'#959988',5)


def _one(g):
    # Reuse both existing main wings, the tail with the original flag, and
    # the red flash and lettering. Select the small separate face groups.
    park.beijing(g)
    for col in ('#c6ccca','pane:#365368','pane:#395367','#808c8a','#253a47'):
        del g.parts[col]
    assert len(g.parts['skin:#dedfd8'][0])==260 and len(g.parts['skin:#c3c8c2'])==1
    g.parts['skin:#dedfd8'].pop(0)
    g.parts.pop('skin:#c3c8c2')
    g.parts['#dedfd8']=[t for t in g.parts['#dedfd8']if t[:,:,0].max()<-3. and not np.allclose(t[:,:,0],-6.56)]
    g.parts['#bd3a2d']=g.parts['#bd3a2d'][:18]
    # The old pointed tip and square lights differ from both photographs.
    p=[(-6.56,2.581,.113,.15),(-5.283,2.313,.406,.469),(-3.894,2.144,.56,.609),
       (-1.918,2.107,.795,.826),(.279,2.142,.916,.942),(2.314,2.103,.88,.887),
       (3.553,2.018,.756,.747),(4.351,1.945,.704,.634),(4.983,1.914,.629,.521),
       (5.349,1.887,.511,.422),(5.606,1.876,.397,.329),(5.793,1.873,.236,.191),
       (5.86,1.874,.101,.084),(5.875,1.874,.032,.038)]
    park.shell(g,p,'#e1e0d9',40,lower='#cdd2cc')
    _paint(g,p)
    for level,width in ((1.874,.053),(2.016,.047)):
        park.stripe(g,p,[(3.617,level),(4.352,level),(4.981,level-.018),
                         (5.315,level-.033),(5.609,level-.059),(5.826,1.879)],width,SCARLET,.015)
    # Narrow circular seam around the nose and a second one by the red lips.
    oval(g,4.349,1.945,0,.642,.712,.007,'#a1a5a5',48)
    for side in (-1,1):
        z=2.735*side
        for x,r,c in ((2.714,.512,'#9e392e'),(2.747,.436,'#5b3631'),(2.768,.398,'#272d30')):
            oval(g,x,1.786,z,r,r,.018,c)
        for j in range(4):
            trace(g,[(1.337+.087*j,1.631,z+.496*side),(1.429+.087*j,1.436,z+.453*side)],.015,SEAL)
        cap(g,3.189,1.787,z,.103,.103,SCARLET,18)
        # Four softly rounded upper windows sit in the red band.
        for x in (.603,-.457,-1.517,-2.577):
            def rect(cx,cy,rx,ry,offset,col):
                pts=[]
                for t in np.arange(28)*pi/14:
                    u=np.sign(cos(t))*abs(cos(t))**.477
                    v=np.sign(sin(t))*abs(sin(t))**.477
                    pts.append(park.side(p,cx+rx*u,cy+ry*v,side,offset))
                g.raw([park.side(p,cx,cy,side,offset),*pts],
                      [(0,i+1,(i+1)%28+1)for i in range(28)],col)
            rect(x,2.277,.159,.164,.049,'#abb5ab')
            rect(x,2.277,.136,.144,.06,'pane:#52707d')
        for x in (3.873,4.044):
            g.box(x,.419,side*.059,.037,.388,.032,'#969e9c')
        g.box(2.967,1.238,.328*side,1.037,.215,.056,'#c6c9c5')
    g.box(3.123,1.291,0,1.103,.259,.61,'#b7b9b4')
    _windshield(g,[(1.733,2.347,.888),(2.296,2.346,.869),(2.783,2.354,.808),
                   (3.146,2.358,.734),(3.474,2.412,.482),(3.571,2.437,0)],
                  [(1.904,3.041,.577),(2.353,3.043,.588),(2.756,3.041,.553),
                   (2.998,2.978,.472),(3.112,2.976,.263),(3.135,2.989,0)],
                  '#c8cdc9',('pane:#8d989b','pane:#697982','pane:#344750','pane:#445863','pane:#465b68'))


def _five(g):
    park.biplane(g)
    p=[(-5.73,.715,.16,.174),(-4.46,.978,.268,.337),(-1.995,1.546,.571,.635),(.527,2.243,.78,.882),
       (2.43,2.551,.793,.932),(3.594,2.641,.701,.777),(4.569,2.861,.651,.676)]
    for col in ('#5c6c5b','pane:#365368','pane:#395367','#808c8a','#253a47','#a64829'):
        del g.parts[col]
    del g.parts['#8c927f']
    for block in g.parts['#b9b59f']:
        # End the visible wheel strut at the underside, not through it.
        mask=block[:,:,1]>1.6
        block[:,:,1][mask]-=.335
    # Keep the original span. Fine raised leading edges catch the light,
    # with a pair of cream markings on the much shorter lower wing.
    for s in (-1,1):
        for x,y,r in ((-.866,1.893,.119),(-.296,2.064,.127),(.266,2.214,.139)):
            for ratio,offset,c in ((1.23,.024,'#7b8475'),(.99,.031,'pane:#354850')):
                pts=[park.side(p,x+ratio*r*cos(t),y+ratio*r*sin(t),s,offset)for t in np.arange(24)*pi/12]
                g.raw(pts,[(0,i,i+1)for i in range(1,23)],c)
        # A narrow red motif, visible below the rear wing in the oblique.
        for u,v in ((-3.832,-3.53),(-3.53,-3.201),(-3.201,-2.842)):
            def y(x):return 1.199+.238*(x+3.832)
            g.quad(*(park.side(p,x,y(x)+h,s,.032)for x,h in
                   [(u,.097),(v,.097),(v,-.097),(u,-.097)]),'#aa412e')
        star(g,p,-3.352,1.309,s,.224,.148)
        _bands(g,s)
        trace(g,[(2.219,3.22,.692*s),(2.16,3.264,6.668*s),
                 (1.771,3.301,7.657*s),(1.524,3.329,8.035*s)],.034,'#707660')
        for k in range(7):
            r=1.198+.813*k
            g.beam((-.692,3.269+r*.009,r*s),(1.837,3.319+r*.009,r*s),.018,.017,'#5d6a54')
        # A shallow ground prop next to the shorter lower panel.
        g.post(1.051,s*5.55,-.013,1.426,.024,'#7d8b76',6)
        g.post(1.051,s*5.55,-.011,.035,.087,'#748075',8)
        for x in (-3.91,-2.062):
            center=np.interp(x,[-4.46,-1.995,.527],[.978,1.546,2.243])
            trace(g,[park.side(p,x,center+.324*cos(t),s,.021)for t in np.linspace(.315,2.706,10)],.008,'#5d6459',5)
    _windshield(g,[(1.599,2.637,.824),(2.136,2.736,.788),(2.686,2.88,.773),
                   (3.199,2.989,.673),(3.566,3.044,.368),(3.629,3.064,0)],
                  [(1.788,3.546,.512),(2.137,3.664,.474),(2.569,3.776,.466),
                   (2.961,3.815,.413),(3.246,3.788,.232),(3.312,3.792,0)],
                  '#626f60',('pane:#7f928d','pane:#71857f','pane:#95a29e'))
    for side in (-1,1):
        trace(g,[(1.789,3.124,.722*side),(2.727,3.267,.643*side),(3.293,3.364,.537*side)],
              .023,'#45544b')
    # The rounded front rim is open and dark behind the yellow-tipped blades.
    for x,r,col in ((4.694,.619,'#6d7b61'),(4.738,.559,'#7f8e75'),(4.764,.496,'#344437')):
        oval(g,x,2.903,0,r,r,.021,col,36)
    for k in range(5):
        x=3.447+k*.152
        trace(g,[(x,2.712,.715),(x+.035,2.55,.716)],.013,'#435042',6)


def _garden(s):
    g=s.static
    # Retain the two rounded permeable surfaces. Their pale joints, edge
    # lights and evergreen clumps appear beside the same red dormitory facade.
    for i,r,phi in ((6,6.238,.416),(7,6.423,-.54)):
        x,z=park.SITES[i-1][:2]
        for angle in (phi,phi+pi/2):
            a=(r-.158)*cos(angle);b=(r-.158)*sin(angle)
            g.stroke(x-a,z-b,x+a,z+b,.151 if angle==phi else .155,.083,'#bcb4a3')
        for a in np.arange(24)*pi/12:
            g.stroke(x+(r-.14)*cos(a),z+(r-.14)*sin(a),x+r*cos(a),z+r*sin(a),
                     .161,.019,'#938d7e')
    for x,z in ((299.126,61.57),(311.641,56.377),(307.942,66.533),
                (334.537,60.827),(344.507,51.386),(342.174,63.693)):
        s.place('Museum ground spot',x,.068,z,float(np.arctan2(x-(305.83 if x<320 else 340.26),
                                                               (60.16 if x<320 else 56.83)-z)))
    # The gaps between tree belts line up with the old footpaths. Avoid
    # the footprint of the nearby stone monument and the wingtip shadows.
    for j,(x,z)in enumerate(((289.252,50.153),(299.569,49.71),(303.011,51.043),
                              (328.076,48.739),(346.125,49.586),(349.681,49.026),
                              (295.654,56.568),(316.35,63.74),(331.196,58.241))):
        s.place('Shahe pair of evergreens',x,.081,z,j*1.319,.817+.169*abs(cos(j*1.953)))
        for k in range(4):
            a=k*1.397
            s.place('Tuft',x+1.167*cos(a),.081,z+1.204*sin(a),a,.817+.48*abs(cos(k+j)))
    # A few isolated lights face the small paved circles.
    for x,z in ((295.573,63.229),(314.879,55.088),(348.296,58.934)):
        s.place('Garden disc lights',x,.084,z,0,.831)


def catalog(byid,add,ref,pose):
    b=byid['SH-AIR06']
    b['facade']='前端两道细红线沿圆弧收拢，侧边的红色窗带向下折转。头部上方有并排的斜窗，两侧各有一圈红色包边。'
    b['limits']+=' 机头弧度、窗带明暗和折线宽度按两个实拍角度近似。'
    b['latestChange']='校正过尖的前端，细化闪电纹、斜窗和红色罩环。'
    b=byid['SH-AIR07']
    b['facade']='深绿色双翼展机的上翼更长，下翼前缘有浅色条带。斜向窗棂下方是几枚小圆窗，翼间有细斜线。'
    b['limits']+=' 白色条带和支撑位置按影像估计，照片中看不清的文字未添加。'
    b['latestChange']='补侧窗、浅色短带、窗棂与圆形铺地边的常绿树。'


def build(s):
    if s.key!='shahe':return []
    n=unplace(s,6,park.beijing,.153)+unplace(s,7,park.biplane,.155)
    park.exhibit(s,6,_one,.153);park.exhibit(s,7,_five,.155)
    s.static.begin('Shahe | museum paver joints and evergreen belt')
    _garden(s)
    s.notes.append(dict(section='Shahe | two university displays',evidence=FILE,retired=n,
        note='保留既有展位、舷侧标记和板面范围，按照片修正窗形、分色和场边常绿树。'))
    a=lambda p:park.orient(6,p,.153)
    b=lambda p:park.orient(7,p,.155)
    return photos(4,SRC,[
      (6,'北京一号的圆头与闪电纹','one',a([2.305,1.969,.023]),a([9.179,1.017,9.834]),39,'one',
       '红色窗带在靠近机头的位置向下折转，机头前面两条细红线沿圆弧收拢。近旁是红圈和竖直的黑色桨叶。'),
      (6,'红色窗带上的四扇小窗','windows',a([-.301,2.203,.751]),a([-1.687,3.151,5.561]),44,'class',
       '从侧面可以看到红带上连续几扇圆角小窗。上方浅色窗框接到机头前面的斜玻璃。'),
      (6,'近看北京一号的斜窗','screen',a([2.791,2.509,.393]),a([6.352,2.767,2.996]),39,'one',
       '侧窗和前窗在转角处分成窄格，几道浅色斜框在上面合拢，下面是红色线条和原有标记。'),
      (6,'植草铺地前的红圈','cowl',a([2.639,1.716,2.688]),a([7.552,1.106,4.232]),42,'one',
       '红色外缘由亮转暗，黑色桨叶的尖端是浅黄色。下方的轮子落在浅色植草铺地上。'),
      (7,'北京五号前窗与舷窗','side',b([1.554,2.608,-.457]),b([3.751,2.703,-8.877]),41,'five',
       '上翼靠近机身处能看到多格斜窗，下方顺着深绿外壳分布着几枚小圆窗。'),
      (7,'北京五号两翼之间的白带','wings',b([.859,2.397,-3.715]),b([7.622,1.724,-7.216]),46,'five',
       '上下两层翼面中，上翼更长。较短一层的前缘可以看到两处浅色短带，旁边有一根较细的地面支撑。'),
      (7,'从圆形铺地看北京五号','five',[340.21,2.333,57.84],[340.75,1.761,71.797],53,'five',
       '深绿色展机微微上扬，双翼下面是浅色圆形铺地。周围常绿树和地灯的位置参照展陈照片。'),
      (6,'从公寓侧看两块圆形铺地','trees',[321.818,1.398,59.068],[332.44,32.287,29.784],55,'garden',
       '两块圆形植草铺地位于展区北面，与弯曲步道相接。靠公寓的一侧有一排高矮错落的常绿树。')])
