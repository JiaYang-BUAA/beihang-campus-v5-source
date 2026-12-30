"""Shahe outdoor museum. Public silhouettes on the displayed objects only.

The offsets below are in the existing scene's local coordinate frames and
are illustrative. The photographs do not give measured sizes.
"""
import json
from pathlib import Path
from math import pi,cos,sin
from types import SimpleNamespace
import numpy as np
from sitekit import Geometry,array,digest
import observed_park as park

FILE='evidence/sight-sh.json'
SOURCES=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
WHITE='#deded6'
GREY='#a1aaaa'
BLUE='#23456d'
PANE='pane:#426278'
SEAL='#424e54'
COAT='skin:#d8dbd4'
ANCHORS={
    1:(11368,'503a23bf5bc92a9c9b24fcce8c185369fceff4d14b4b37778124b05bf4667931'),
    2:(4858,'d0ba0c745bf22b46ff026653a314e8896b1cd075ae86fa53f3c884391930b755')}


def photos(num,src,poses):
    q=[]
    for i,name,slug,target,eye,fov,key,detail in poses:
        p=src[key]
        q.append(dict(id='SH-AIR%02d'%i,title=name,code='refine-obs-sightsh'+str(num)+'-'+slug,
                      target=target,eye=eye,fov=fov,aspect=1.452,url=p['url'],
                      sourceTitle=p['title'],description=detail))
    return q


def archive(s,k,choose):
    # Match exactly the still visible portion of the base mesh under this
    # exhibit. Other objects and all of their shared materials must survive.
    i=next(i for i,p in enumerate(s.d['meshes'][0]['primitives'])if p['material']==53)
    data,index,keep=s.cache[i]
    span=slice(park.START,park.START+park.COUNT)
    ids=np.arange(span.start,span.stop)[keep[span]]
    t=data[index[ids]]
    x,z,X,Z=park.ARCS[k]
    within=park.within(t.min(1),t.max(1),(x-.003,z-.003,X+.003,Z+.003))
    t=t[within];ids=ids[within]
    assert (len(t),digest(t.tobytes()))==ANCHORS[k]
    x,z,a,scale=park.SITES[k-1]
    local=(t-[x,.229,z])@park.rotation(a).T/scale
    col=array(s.d,s.b,s.d['meshes'][0]['primitives'][i]['attributes']['COLOR_0'])[index[ids,0],:3]
    def tone(*colors):
        return np.logical_or.reduce([(col==np.frombuffer(bytes.fromhex(c),dtype='u1')).all(1) for c in colors])
    remove=choose(local.min(1),local.max(1),tone)
    keep[ids[remove]]=False
    n=int(np.sum(remove))
    s.strip.append(dict(tag='Shahe | museum exterior %02d'%k,mat=53,removed=n,primitive=i))
    return n


def unplace(s,k,old,bottom,replace_colors=None):
    # Subtract exact local patches transformed by the original builder. Some
    # displays overlap in plan. A rectangular crop could remove neighbouring parts.
    donor=SimpleNamespace(static=Geometry('shahe'),notes=[])
    park.exhibit(donor,k,old,bottom)
    n=0
    for col,values in donor.static.parts.items():
        if replace_colors is not None and col not in replace_colors:continue
        blocks=s.static.parts[col]
        for v in values:
            pos=[i for i,x in enumerate(blocks)if x.shape==v.shape and np.array_equal(x,v)]
            assert len(pos)==1,(col,k,pos)
            n+=len(blocks.pop(pos[0]))
        if not blocks:del s.static.parts[col]
    s.static.stats['Museum | SH-AIR%02d'%k]-=n
    return n


def trace(g,points,r,col,n=6):
    for a,b in zip(points,points[1:]):
        g.pipe(a,b,r,col,n)


def oval(g,x,y,z,ry,rz,r,col,n=32):
    a=np.arange(n)*2*pi/n
    v=[np.c_[np.full_like(a,x),y+(ry+j)*np.sin(a),z+(rz+j)*np.cos(a)]for j in (-r,r)]
    i=np.arange(n);j=(i+1)%n
    g.raw(np.vstack(v),np.c_[i,j,j+n,i,j+n,i+n].reshape(-1,3),col)


def cap(g,x,y,z,ry,rz,col,n=32):
    a=np.arange(n)*2*pi/n
    v=np.c_[np.full_like(a,x),y+ry*np.sin(a),z+rz*np.cos(a)]
    g.raw(np.vstack((v,[x,y,z])),[(n,i,(i+1)%n)for i in range(n)],col)


def silk(g,profile,rings,seg=36):
    # A slanting end and the two visibly different bands of glass are
    # characteristic in the low, three-quarter view of both museum pieces.
    phi=np.arange(seg)*2*pi/seg
    rows=[]
    for x,y,w,h,angle in profile:
        rows.append(np.c_[x+angle*np.sin(phi),y+h*np.sin(phi),w*np.cos(phi)])
    for i,(u,v)in enumerate(zip(rows,rows[1:])):
        for j in range(seg):
            q=(j+1)%seg
            col=rings(i,sin((j+.5)*2*pi/seg),j)
            g.quad(u[j],u[q],v[q],v[j],col)
    return rows




def fillet(g,row,r,col):
    # A continuous rounded painted lip, without visible end caps between facets.
    u=np.asarray(row,float)
    tang=np.roll(u,-1,axis=0)-np.roll(u,1,axis=0)
    tang/=np.linalg.norm(tang,axis=1)[:,None]
    a=np.cross(tang,[1.,0.,0.])
    a/=np.linalg.norm(a,axis=1)[:,None]
    b=np.cross(a,tang)
    body=np.array([u+r*(a*cos(t)+b*sin(t))for t in np.arange(8)*pi/4])
    for i in range(len(u)):
        for j in range(len(body)):
            g.quad(body[j,i],body[j-1,i],body[j-1,i-1],body[j,i-1],col)


def decal(g,p,x,y,w):
    # Retain the existing caption but conform the outline to the visible
    # side of the exhibit. This keeps its end clear of the low glazing.
    from td_signs import text
    for sig in (-1,1):
        class Paint:
            def raw(self,v,f,col):
                g.raw([park.side(p,a,b,sig,.021)for a,b,z in v],f,col)
        text(Paint(),'中国人民解放军',(x,y,0),w,'#a74234','south'if sig>0 else 'north')

def _front(g):
    profile=[(14.2,3.69,1.326,1.35,0),(14.851,3.702,1.234,1.195,.066),
             (15.561,3.706,1.126,1.073,.133),(16.121,3.702,1.045,.985,.19),
             (16.886,3.68,.877,.833,.323),(17.302,3.665,.692,.652,.394)]
    def hue(i,u,j):
        if i<=1:return '#27394b' if u>.512 else COAT
        if u<-.406 and i==2:return COAT
        if u<-.31 and i==3:return 'pane:#667e87'
        return ['pane:#4a687d','pane:#415c71','#526474'][min(i-2,2)]if u>.0 else '#788786'
    rows=silk(g,profile,hue)
    q=rows[-1]
    g.raw(np.vstack([q,[17.32,3.665,0]]),[(36,j,(j+1)%36)for j in range(36)],'pane:#597780')
    for i,w in ((2,.034),(3,.051),(5,.077)):
        v=rows[i]
        fillet(g,v,w,'skin:#dddcd2')
    for j in (0,6,12,18,22,32):
        trace(g,[r[j]for r in rows[2:]],.031 if j not in (0,18)else .046,WHITE)
    # Small white return around the black strip above the blue cheatline.
    for side in (-1,1):
        trace(g,[(14.166,4.226,1.239*side),(14.951,4.216,1.141*side),
                 (15.633,4.194,1.026*side)],.027,'#ddd8c7')
    g.orb(12.761,1.982,0,1.28,.497,1.039,COAT,24,8)
    # The front windows are raked and there is a pale solid strip between
    # the glazing and roof. Work on the external painted surface only.
    for sig in (-1,1):
        def f(x,y,z):return (x,y,z*sig)
        base=[f(10.78,4.555,1.648),f(11.654,4.545,1.596),
              f(12.555,4.562,1.497),f(13.392,4.614,1.297),f(14.474,4.694,.774),f(14.562,4.706,0)]
        roof=[f(10.947,5.615,.816),f(11.869,5.632,.91),
              f(12.555,5.586,.999),f(13.167,5.478,.898),f(13.609,5.377,.498),f(13.744,5.347,0)]
        for i in range(5):
            g.quad(base[i],base[i+1],roof[i+1],roof[i],PANE if i%2 else 'pane:#344e63')
            g.pipe(base[i],roof[i],.045,WHITE,7)
        if sig==1:g.pipe(base[-1],roof[-1],.047,WHITE,7)
        trace(g,roof,.051,WHITE,7)
        trace(g,base,.044,GREY,7)
        for a,b in zip(roof[:-1],roof[1:]):
            v=(a[0],a[1]+.091,0.)
            w=(b[0],b[1]+.091,0.)
            if b[2]:g.quad(a,b,w,v,COAT)
            else:g.raw([a,b,v],[[0,1,2]],COAT)
    g.quad((10.78,4.555,-1.648),(10.78,4.555,1.648),(10.947,5.615,.816),(10.947,5.615,-.816),COAT)


def _tail(g):
    # The old end tapered to a point. The back view instead shows a short,
    # blunt circular face with dark trapezoidal glass above it.
    profile=[(-17.253,5.581,.556,.546,0),(-16.691,5.588,.609,.596,0),
             (-16.045,5.631,.63,.713,0),(-15.424,5.535,.655,.746,0)]
    silk(g,profile,lambda i,y,j:COAT if i else 'skin:#bcc8c7')
    cap(g,-17.261,5.581,0,.529,.528,'#c7cecc')
    for r in (.535,.426):oval(g,-17.274,5.581,0,r,r,.019,'#88989a')
    for a in np.arange(18)*pi/9:
        cap(g,-17.28,5.581+.482*sin(a),.481*cos(a),.016,.016,'#666d6b',7)
    for sig in (-1,1):
        def f(x,y,z):return (x,y,z*sig)
        lower=[f(-17.134,6.053,0),f(-16.997,6.037,.435),f(-16.704,5.99,.59),f(-15.826,5.978,.626)]
        upper=[f(-16.749,6.83,0),f(-16.641,6.765,.343),f(-16.504,6.721,.431),f(-15.984,6.614,.482)]
        for i in range(3):
            g.quad(lower[i],lower[i+1],upper[i+1],upper[i],PANE if i!=1 else '#45535c')
            if i or sig>0:g.pipe(lower[i],upper[i],.03,WHITE,6)
        g.pipe(lower[-1],upper[-1],.039,WHITE,6)
        trace(g,lower,.041,WHITE);trace(g,upper,.042,WHITE)
        for i in range(2):
            a=upper[i+1];b=upper[i+2]
            g.quad(a,b,(b[0],b[1]+.021,0),(a[0],a[1]+.021,0),COAT)
        g.raw([upper[0],upper[1],(upper[1][0],upper[1][1]+.021,0)],[[0,1,2]],COAT)
        trace(g,[(-15.923,6.553,.103*sig),(-15.093,9.76,.103*sig),
                 (-14.72,11.018,.103*sig)],.027,'#9da5a3')
        for y in (7.185,8.194,9.227,10.273):
            x=-15.873+.257*(y-6.57)
            g.box(x+.139,y,.127*sig,.37,.056,.079,'#9fa8a9')
        g.box(-16.168,6.241,.515*sig,.806,.661,.074,'#cdd1cb')
        # The tips of the horizontal tail are red on the rear photograph.
        g.box(-16.147,6.955,6.921*sig,1.873,.094,.087,'#9a3f34')
    g.box(-16.694,6.875,0,.367,.083,.817,'#bcc3be')

def _cloth(g,x,z,w,d,h,phase):
    # Uneven gathered canvas over the stationary display wheels, matching
    # the front lawn and rear oblique photographs. The hem follows the turf.
    n=48
    profile=[(-.012,1.02),(.055,1.071),(.126,1.058),(.274,.969),(.492,.933),
             (.757,.78),(.879,.591),(.943,.424),(.979,.335),(1.,.317)]
    mesh=[]
    for k,(v,r)in enumerate(profile):
        row=[]
        for a in np.arange(n)*2*pi/n:
            fold=sin(11*a+phase+2.2*v)+.35*cos(5*a-6*v)+.46*cos(17*a+2.7*v)
            radius=r+.057*fold*(1.-.4*v)
            y=v*h if not k else v*h+.019*cos(a*7+phase)
            row.append((x+w*radius*cos(a),y,z+d*radius*sin(a)))
        mesh.append(row)
    for i,(a,b)in enumerate(zip(mesh,mesh[1:])):
        for k in range(n):
            shade='skin:#196b50'if i>1 else 'skin:#18533e'
            g.quad(a[k-1],b[k-1],b[k],a[k],shade)
    g.raw(mesh[-1],[(0,k+1,k+2)for k in range(n-2)],'skin:#216347')
    trace(g,[*mesh[2],mesh[2][0]],.015,'#348065',5)
    trace(g,[*mesh[-2],mesh[-2][0]],.014,'#30694d',5)


def _transport(g):
    _front(g);_tail(g)
    _cloth(g,11.015,0,.694,.514,1.125,.64)
    for sign in (-1,1):
        _cloth(g,-2.624,sign*1.476,1.406,.715,1.34,sign*1.159)
        for j,x in enumerate((-5.103,-3.889,-2.675,-1.465,-.245,5.331,6.752,8.069)):
            z=sign*np.interp(x,[-5.2,-4.5,8.41],[1.901,1.933,1.947])
            a=np.arange(24)*pi/12
            for r,w,tone in ((.21,.013,'#a4b3b0'),(.173,.024,'pane:#273e4d'),(.138,.03,'#334c5a')):
                v=[(x+r*cos(t),3.821+r*sin(t),z+sign*(w-.014*sin(t)))for t in a]
                g.raw(v,[(0,i,i+1)for i in range(1,23)],tone)
        # Rounded shoulders are part of the visible lower silhouette.
        g.orb(-2.808,2.383,1.631*sign,2.143,.496,.682,COAT,24,8)
        g.orb(-3.169,2.009,1.752*sign,1.662,.322,.452,'skin:#c3cbc6',22,7)
        angles=(29,47)if sign<0 else(23,38)
        for (x,z),angle in zip(((4.882,5.84),(3.852,11.39)),angles):
            park.screw(g,x,4.68,z*sign,2.224,4,angle,'#496776','#d5ac4d','#b9c6c9')
    # The original stripe ended in mid-air after the glazing revision.
    p=[(-17.2,5.7,.18,.24),(-16.06,5.64,.58,.68),(-12.78,5.11,1.01,1.15),
       (-7.8,3.89,1.69,1.73),(-4.5,3.59,1.932,2.06),(8.41,3.59,1.945,2.06),
       (11.43,3.65,1.766,1.96),(14.2,3.69,1.326,1.35),(14.851,3.702,1.234,1.195),
       (15.561,3.706,1.126,1.073)]
    decal(g,p,6.573,4.598,4.853)
    for d,y in ((.163,0.),(.038,-.139)):
        park.stripe(g,p,[(-15.132,5.44+y),(-12.78,4.848+y),(-7.8,3.65+y),(-4.5,3.302+y),
             (7.82,3.302+y),(9.514,3.35+y),(8.368,4.183+y),(11.43,4.146+y),
             (14.2,4.08+y),(14.878,4.036+y),(15.571,4.005+y)],d,BLUE,.036)
    park.stripe(g,p,[(9.226,3.934),(11.43,3.883),(14.2,3.836),(15.54,3.79)],.053,BLUE,.032)


def spiky(g):
    for j in range(22):
        a=2.4*j
        h=.229+.163*(.5+.5*sin(j*1.463));r=.362-.192*(h-.19)/.24
        u,v=cos(a),sin(a)
        p=np.array((r*u*.57,h*.77,r*v*.57))
        d=np.array((-.024*v,.009,.024*u))
        tip=(r*u,h,r*v)
        start=(.021*u,-.029,.021*v)
        g.quad(start,p-d,tip,p+d,('#587441','#788945','#587748')[j%3])


def _ring(s):
    # The model ring had an exposed drop onto all three branch paths.
    # Keep its axis and lower only the outer shoulder to the path datum.
    g=s.static
    n=0
    for col in ('tile:#c9bfa7','#b49a7c'):
        keep=[]
        for t in g.parts[col]:
            lo=t.min((0,1));hi=t.max((0,1))
            if lo[0]>377.63 and hi[0]<416.39 and lo[2]>49.818 and hi[2]<88.59 and hi[1]<.225:
                n+=len(t)
            else:keep.append(t)
        if keep:g.parts[col]=keep
        else:del g.parts[col]
    assert n==660,n
    g.stats['Museum | grass display, interlocking paver bays, lamps and footpaths']-=n
    g.begin('Shahe | transport circular path with graded connections')
    count=192
    def pt(t,r,y):return (397.02+r*cos(t),y,69.192+r*sin(t))
    for i in range(count):
        a=i*2*pi/count;b=(i+1)*2*pi/count
        for x,X,y,Y,col in ((17.514,17.655,.218,.214,'#b57c68'),(17.655,19.207,.214,.146,'tile:#cabcab'),
                            (19.207,19.361,.146,.14,'#b77a66')):
            g.quad(pt(a,x,y),pt(b,x,y),pt(b,X,Y),pt(a,X,Y),col)
        g.quad(pt(a,19.361,.14),pt(b,19.361,.14),pt(b,19.361,.079),pt(a,19.361,.079),'#aa907b')
        if i%4==0:
            g.quad(pt(a,17.669,.218),pt(a+.0018,17.669,.218),
                   pt(a+.0018,19.191,.151),pt(a,19.191,.151),'#b28775')
    # Reorient the placard so its front looks at the path, not the fuselage.
    rows=s.places['Museum placard']
    assert abs(rows[0][0]-386.356)<.001
    a=2.525
    rows[0]=(387.912,.212,57.715,a,1.122)
    s.kit('Museum low broadleaf clusters',spiky)
    for i,(x,z)in enumerate([(389.38,48.612),(394.198,48.819),(380.126,55.597),
                                (377.483,54.893),(376.064,59.527),(385.371,49.336)]):
        s.place('Museum low broadleaf clusters',x,.08,z,i*1.79,1.284+.121*(i%3))
    return n


def catalog(byid,add,ref,pose):
    b=byid['SH-AIR01']
    b['facade']='环形红边步道围着白色展机。机身有蓝色折线和两组圆窗，前端玻璃斜收，尾部有短圆面和几格小窗。轮下的绿罩有收口和垂褶。'
    b['limits']+=' 机身分色、尾窗、绿色罩布和环路拼接按不同角度的展区实拍作外观近似。'
    b['aliases']=list(dict.fromkeys([*b['aliases'],'运八环道','运八尾窗','展机草坪']))
    b['latestChange']='按沙河馆地面照片修正机头、尾窗和绿色轮罩，用缓坡衔接红边环路与园内步道。'


def build(s):
    if s.key!='shahe':return []
    old=archive(s,1,lambda lo,hi,tone:(lo[:,0]>14.196)|tone('040a11','092a19','630e09'))
    drop=unplace(s,1,park.big,.229,{'#263e69','pane:#365368','pane:#395367','#d6d6cf',
        'pane:#51717e','#40535e','#dbd8c9','#d8d7ce','#27704e','#407f58','#55704e','#31573e','#2b7156','#386345',
        '#839297','#d8b758','#b8c1c2','#bdc6c7'})
    assert old==6158,old
    park.exhibit(s,1,_transport,.229)
    ring=_ring(s)
    s.notes.append(dict(section='Shahe | transport glass, tail silhouette and path',evidence=FILE,
        retired=[old,drop,ring],note='保留展位、原有大翼、机身标志及舷窗图案的总体位置。环路用原范围接到支路。'))
    at=lambda p:park.orient(1,p,.229)
    return photos('',SOURCES,[
       (1,'运八前端的斜面玻璃','glass',at([15.933,3.531,.367]),at([20.941,2.109,4.96]),41,'front',
        '隔着环路看过去，机头前端从上向下斜收。几道浅色分格跨过上方深色带和下方较亮的玻璃。'),
       (1,'从展牌旁看运八','lawn',at([6.081,3.761,.023]),at([22.179,1.785,19.533]),52,'front',
        '草坪上的展机有两组圆舷窗和深蓝色折线，浅色展牌朝向步道，深绿色罩布垂到地面。'),
       (1,'运八的绿色罩布','cloth',at([-2.672,1.171,1.477]),at([-5.577,.892,5.539]),45,'tail',
        '从后侧看，绿色罩布下摆不规则，接近上缘处收紧。这里只用明暗和折线近似照片中的布面。'),
       (1,'尾端圆面和三格侧窗','tail',at([-16.674,6.029,.022]),at([-22.231,5.268,-5.649]),43,'tail',
        '尾部是接近平直的圆面，边缘有两道细圈，向上接几格深色梯形玻璃。小尺寸和分格按照片估计。'),
       (1,'运八机尾的蓝边与红色标志','stripe',at([-8.692,5.929,-.812]),at([-26.162,3.541,-12.148]),47,'tail',
        '垂直尾面顶端是蓝色带，下方可见红色标志与编号。翼尖的细红边和尾端小窗来自相同的斜后方实拍。'),
       (1,'红边环路与园内支路','ring',[393.275,1.102,52.713],[384.197,2.283,48.79],49,'front',
        '浅砖路绕草坪一周，两圈较窄的红褐色砖沿两侧铺开。环路接到北面的支路，具体坡度取模型地面高差。'),
       (1,'两片草坪与环形步道','circle',[390.003,2.39,69.128],[385.384,28.783,27.394],52,'over',
        '从公寓一侧看，运八周围是完整的环路。左侧白色展机和右侧银灰色展机之间有树和弯曲步道。')])
