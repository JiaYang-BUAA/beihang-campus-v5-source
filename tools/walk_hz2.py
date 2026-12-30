"""South stair below the long canopy. Surveyed exterior appearance only."""
from math import sin,cos,pi
import numpy as np
from sitekit import Geometry, ROOT, read
from court_hz4 import _frame

FILE='evidence/walk-hz2.json'
LOW,HIGH=.27,6.22
TOE,HEAD,REST=222.396,199.754,1.811
FLIGHT=(TOE-HEAD-REST)/2
RISE=(HIGH-LOW)/36
PITCH=FLIGHT/18
BROAD=2.002
SIDE=15.73
STONE='#d3d6d4'
GREY='#adb7ba'
DARK='#46555c'
EDGE='#dfe0db'
CAP='steel:#b4c2c5'
CLEAR='caseglass:#89b3b5'


def _select(mat,v,lo,hi,mid):
    x,y,z=lo.T
    X,Y,Z=hi.T
    if mat==44:
        return (((z>176.413)&(Z<176.589)&(x>-20.75)&(X<20.69)&
                 (y>6.10)&(Y<37.8))|
                ((z>175.969)&(Z<176.125)&(y>35.1)&(Y<37.8)&(x>-20.4)&(X<20.4)))
    take=((x>-19.015)&(X<19.015)&(z>199.49)&(Z<222.51)&(y>-.025)&(Y<7.58))
    if mat==21:
        take|=(x>-33.51)&(X<33.51)&(z>222.44)&(Z<234.87)&(y>.273)&(Y<.322)
    if mat==70:
        take|=(x>-32.29)&(X<32.29)&(z>235.04)&(Z<246.14)&(y>.245)&(Y<.286)
    return take


def _retire(s):
    start=len(s.strip)
    s.edit({8,18,20,21,22,25,44,70},_select,'Hangzhou | south stair and glass grid')
    found={str(a['mat']):a['removed'] for a in s.strip[start:]}
    if found!={'8':384,'18':192,'20':192,'21':612,'22':48,'25':192,
              '44':576,'70':102}:
        raise ValueError(('Recheck the central stairs',found))
    return found


def _stone(g,x,X,z,Z,y,h,k,wide=False):
    # Exposed surfaces only. Offset the visible joints from row to row.
    # The pale projecting lip is a separate section above a darker riser.
    H=y+h
    g.tile((x,Z,X,z),H,EDGE if wide else STONE)
    g.quad((x,y,z),(x,H,z),(X,H,z),(X,y,z),GREY if wide else '#b4b9b9')
    g.box((x+X)/2,H-.026,z+.012,X-x-.01,.044,.036,'#e2e3df')
    g.flat((x+X)/2,z-.036,X-x-.009,.053,H+.006,'#d2d8d5')
    g.quad((x+.004,H-.062,z+.004),(X-.004,H-.062,z+.004),
           (X-.004,H-.045,z+.004),(x+.004,H-.045,z+.004),'#8f9a9e')
    if wide:
        joints=np.linspace(x,X,5)[1:-1]
    else:
        joints=np.arange(x+.347+.32*(k%3),X-.041,1.191)
    for u in joints:
        g.flat(u,(Z+z)/2,.012,z-Z-.014,H+.011,'#a7aeae')
        g.quad((u-.007,y+.004,z+.011),(u+.007,y+.004,z+.011),
               (u+.007,H-.053,z+.011),(u-.007,H-.053,z+.011),'#8b9596')


def _stair(g):
    g.begin('hz-south-stair-stones')
    mid=(LOW+HIGH)/2
    z1=TOE-FLIGHT
    g.tile((-SIDE,z1-REST,SIDE,z1),mid,STONE)
    for u in np.arange(-15,15.3,1.5):
        g.flat(u,z1-REST/2,.021,REST-.008,mid+.011,'#a7adad')
    for d in (-1,1):
        a=SIDE*d
        g.quad((a,.168,z1-REST),(a,.168,z1),(a,mid,z1),(a,mid,z1-REST),GREY)
    for index,(z0,y0) in enumerate(((TOE,LOW),(z1-REST,mid))):
        for i in range(18):
            z=z0-i*PITCH
            Z=z-PITCH
            y=y0+i*RISE
            Y=y+RISE
            centre=y0+RISE*3*(1+i//3)
            for d in (-1,1):
                a,b=BROAD*d,SIDE*d
                _stone(g,min(a,b),max(a,b),z,Z,y,RISE,i)
                g.quad((b,.168,z),(b,.168,Z),(b,Y,Z),(b,Y,z),GREY)
                if centre-Y>.01:
                    g.quad((a,Y,z),(a,Y,Z),(a,centre,Z),(a,centre,z),'#a2acae')
            if i%3==0:
                _stone(g,-BROAD,BROAD,z,z-3*PITCH,y,RISE*3,i,True)
    for d in (-1,1):
        for flight,z0 in enumerate((TOE,z1-REST)):
            for i in range(4):
                start=1+i*4
                z=z0-(start+2)*PITCH
                y=LOW+(18*flight+start)*RISE
                _flowers(g,d*14.719,z,y,i+flight*4+(d+1)*4)


def _flowers(g,x,z,y,i):
    w,h,D=1.918,RISE*4+.28,PITCH*3.92
    g.box(x,y+h/2-.09,z,w,h+.18,D,'#c9ccc8')
    g.box(x,y+h-.076,z,w+.045,.128,D+.038,'#d8dcd8')
    g.flat(x,z,w-.134,D-.124,y+h+.012,'lawn:#6a7638')
    g.border(x,z,w-.084,D-.088,y+h+.018,.12,'#ecebe5')
    for side in (-1,1):
        g.box(x+side*w*.238,y+h*.48,z+D*.5,.013,h*.91,.014,'#a0aab0')
    rng=np.random.default_rng(1200+i)
    for k in range(12):
        a=x+(k%3-1)*.542+.028*sin(31*k)
        b=z+(k//3-1.5)*.467+.057*cos(k+1)
        u=y+h+.066+rng.uniform(-.012,.066)
        g.orb(a,u,b,.362,.181,.337,('#879e34','#85a840','#9cad3e','#708d33')[(i+k)%4],7,4)
        # Short, overlapping leaf fans belong to the planting body.
        for j in range(7):
            t=2*pi*j/7+1.234*i+.277*k
            dx,dz=cos(t),sin(t)
            base=a+.057*dx,u+.098,b+.057*dz
            x1,z1=a+.181*dx,b+.169*dz
            tip=a+.307*dx,u+rng.uniform(.108,.21),b+.288*dz
            h0=u+rng.uniform(.149,.213)
            g.raw([base,(x1+.089*dz,h0,z1-.089*dx),tip,
                   (x1-.089*dz,h0-.023,z1+.089*dx)],[[0,1,2],[0,2,3]],
                   ('#a1b645','#91a93f','#abc455','#7d9a36')[(i+j+k)%4])
        if (i+3*k)%7 in (1,2,4):
            for j in range(3):
                pos=a+.128*cos(j*2.094),u+.184+.018*sin(i+j),b+.132*sin(j*2.094)
                g.orb(*pos,.103,.067,.098,('#e5979f','#ca6278','#d87f98')[(i+j+k)%3],6,4)


def _bend(g,x,y,z,d,curve):
    # A single folded handrail with shared rings around the half circle.
    # This avoids the intersecting mitres of short rectangular chords.
    previous=None
    for j,(w,h) in enumerate(curve):
        p=np.array(curve[max(0,j-1)])
        q=np.array(curve[min(len(curve)-1,j+1)])
        dx,dy=(q-p)/np.linalg.norm(q-p)
        row=[(x+s*.056,y+h+t*.043*dx,z+d*(w-t*.043*dy))
             for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        if previous:
            for k in range(4):
                g.quad(previous[k-1],previous[k],row[k],row[k-1],'#29353b')
        previous=row
    g.quad(*previous,'#314147')


def _short_rails(g,d):
    y=HIGH
    silver='steel:#a9b5b5'
    points=[[(19.443*d,HEAD-.042),(19.443*d,202.106)],
            [(15.776*d,HEAD-.169),(13.791*d,HEAD-.169),(13.791*d,HEAD-.931)]]
    for chain in points:
        for a,z in chain:
            g.box(a,y+.546,z,.071,1.148,.071,silver)
        for (a,z),(b,Z) in zip(chain,chain[1:]):
            dx,dz=(np.asarray([b,Z])-[a,z])/np.hypot(b-a,Z-z)
            u,v=a+.031*dx,z+.031*dz
            U,V=b-.031*dx,Z-.031*dz
            g.quad((u,y+.136,v),(U,y+.136,V),(U,y+1.022,V),(u,y+1.022,v),CLEAR)
            g.beam((u,y+.066,v),(U,y+.066,V),.07,.14,'#78888e')
            g.beam((u,y+1.052,v),(U,y+1.052,V),.066,.074,silver)


def _slopes(g,d):
    # No sloping slab over the step run. Curved ends are joined to the
    # long top line, with a sheet of glass above each metal stringer.
    x=d*17.35
    n=41
    z0,z1=TOE-.845,HEAD+.841
    dy=(HIGH-LOW)/n
    dz=(z0-z1)/n
    for j in range(n):
        z=z0-dz*j
        y=LOW+dy*(j+1)
        g.tile((x-1.147,z-dz,x+1.147,z),y,'#3e484d')
        g.quad((x-1.147,y,z),(x+1.147,y,z),(x+1.147,y-dy,z),(x-1.147,y-dy,z),'#252d32')
        g.flat(x,z-.028,2.277,.039,y+.007,'#a1adae')
        for i in range(13):
            g.flat(x+(i-6)*.172,z-dz*.5,.028,dz-.11,y+.009,'#536268')
    for z,Z,y in ((TOE,z0,LOW),(z1,HEAD,HIGH)):
        g.tile((x-1.542,Z,x+1.542,z),y+.009,'#839297')
        for k in range(17):
            g.flat(x+(k-8)*.127,(z+Z)*.5,.02,z-Z-.12,y+.017,'#617179')
    for side in (-1,1):
        a=x+side*1.147
        b=x+side*1.556
        u=(a+b)/2
        y,Y=LOW+.179,HIGH+.179
        g.quad((a,y,z0),(a,Y,z1),(b,Y,z1),(b,y,z0),CAP)
        for p in (a,b):
            g.quad((p,.178,z0),(p,.178,z1),(p,Y,z1),(p,y,z0),DARK)
        g.quad((u,y+.05,z0),(u,Y+.05,z1),(u,Y+.834,z1),(u,y+.834,z0),CLEAR)
        g.beam((u,y+.066,z0),(u,Y+.066,z1),.189,.159,CAP)
        g.beam((u,y+.855,z0),(u,Y+.855,z1),.116,.089,'#233237')
        for q,r,sign in ((z0,LOW,1),(z1,HIGH,-1)):
            g.box(u,r+.167,q+sign*.341,.416,.386,.705,'#58676f')
            g.box(u,r+.348,q+sign*.268,.223,.092,.561,CAP)
            curve=[(0,1.034),(.348,1.034)]
            for t in np.linspace(pi/2,-pi/2,10)[1:]:
                curve.append((.348+.34*cos(t),.694+.34*sin(t)))
            curve.append((0,.354))
            _bend(g,u,r,q,sign,curve)
            for (w,h),(W,H) in zip(curve,curve[1:]):
                g.raw([(u,r+.694,q+sign*.204),(u,r+h,q+sign*w),
                       (u,r+H,q+sign*W)],[[0,1,2]],CLEAR)
            g.raw([(u,r+.694,q+sign*.204),(u,r+1.034,q),
                   (u,r+.354,q)],[[0,1,2]],CLEAR)
        for q,r,k in ((z0,LOW,TOE),(z1,HIGH,HEAD)):
            g.quad((a,r,q),(b,r,q),(b,r+.174,q),(a,r+.174,q),DARK)
            if side==d:
                g.quad((b,.179,q),(b,r,q),(b,r,k),(b,.179,k),GREY)


def _sidewall(g,d):
    # Stone cheeks meet the sides of the stair, independently of the
    # different setbacks of C1 and C2. A short level run carries the rail.
    a,b=18.932*d,19.95*d
    z0,z1=222.27,202.16
    y0,y1=.342,HIGH
    for u in (a,b):
        g.quad((u,-.093,z0),(u,y0,z0),(u,y1,z1),(u,-.093,z1),'#b9bdbf')
        g.quad((u,-.093,z1),(u,y1,z1),(u,y1,HEAD),(u,-.093,HEAD),'#bec3c3')
        for j in range(1,10):
            q=j/10.
            h=y0+q*(y1-y0)
            t=z0+q*(z1-z0)
            v=u+(.015 if u==b else -.015)*d
            g.quad((v,h,HEAD),(v,h+.023,HEAD),(v,h+.023,t-.092),(v,h,t-.092),'#8c9398')
        for z in np.linspace(201.23,221.07,13):
            v=u+(.018 if u==b else -.018)*d
            h=min(y1,y0+(z0-z)*(y1-y0)/(z0-z1))
            g.quad((v,.113,z),(v,h,z),(v,h,z+.025),(v,.113,z+.025),'#959ca2')
    g.quad((a,y0,z0),(a,y1,z1),(b,y1,z1),(b,y0,z0),EDGE)
    g.quad((a,.073,z0),(a,y0,z0),(b,y0,z0),(b,.073,z0),GREY)
    g.tile((min(a,b),HEAD,max(a,b),z1),y1,STONE)
    for u in (a,b):
        g.beam((u,y0+.004,z0),(u,y1+.004,z1),.106,.092,'#e4e7e3')
    _short_rails(g,d)


def _upper(g):
    g.begin('hz-south-stair-upper-deck')
    # The south curtain has the same span as its companion facing the north
    # court, with its outer glass face at +176.422. Reuse the mullion and
    # truss layout in reflection. Keep the original south entrance beneath
    # the canopy: the lower doors are partly hidden in the available images.
    other=Geometry('hangzhou')
    layout=_frame(other)
    for c,rows in other.parts.items():
        for t in rows:
            v=t.copy()
            v[:,:,2]=4.7-v[:,:,2]
            x,y,z=np.moveaxis(v,2,0)
            low=(abs(x)<14.317)&(y<9.377)
            y[low]=9.405+(y[low]-HIGH)
            g.raw(v.reshape(-1,3),np.arange(v.size//3).reshape(-1,3)[:,::-1],c)
    for j in range(-15,16):
        x=j*1.275
        g.flat(x,188.181,.028,23.01,HIGH+.014,'#989f9e')
    for z in np.arange(177.149,199.56,1.032):
        g.flat(.01,z,39.785,.021,HIGH+.017,'#8f9a9b')
    for u in (-11.543,-3.827,3.827,11.543):
        g.flat(u,188.852,.172,21.725,HIGH+.023,'#78868a')
    g.flat(0.,199.184,31.401,.153,HIGH+.026,'#8a9696')
    return layout


def _apron(s):
    g=s.static
    g.begin('hz-south-stair-banded-paving')
    # The old top finish stopped short of both the entry apron and the
    # north kerb of the cross street. Fill both breaks with a single bed.
    g.box(0,.096,240.901,68.026,.308,12.145,'#bebdb6')
    g.tile((-34.,234.874,34.,246.963),.261,'#a7aaa5')
    g.quad((-34.,.263,246.956),(34.,.263,246.956),(34.,.103,247.343),(-34.,.103,247.343),'#d7d9d3')
    g.flat(0.,246.849,67.984,.211,.27,'#d8dcd7')
    # The paving has several narrow stones in each dark and pale band.
    # Their deliberately offset joints are drawn separately from the bed.
    for j in range(21):
        u=-32.277+j*64.554/21
        unit=64.554/(21*8)
        for k in range(8):
            x=u+unit*(k+.5)
            g.flat(x,240.815,unit-.012,11.771,.273,
                   (('#998d86','#928782','#988d88') if k<3 else
                    ('#dad3c9','#ded8d1','#d3cfc6'))[(j+k)%3])
            for z in np.arange(235.4+.26*((j+k)%3),246.52,1.237):
                g.flat(x,z,unit-.017,.014,.279,'#afa9a1' if k>2 else '#7b776e')
    for j in range(-19,20):
        x=j*1.716
        g.flat(x,228.612,.019,12.29,.279,'#b9bcb9')
    for z in np.arange(222.87,234.819,1.238):
        g.flat(0,z,67.963,.016,.283,'#b0b4ad')
    g.box(0,.26,222.696,37.554,.064,.203,'#8b9392')
    for x in np.arange(-18.692,18.73,.139):
        g.flat(x,222.696,.033,.155,.3,'#58666c')
    # Low freestanding end panels match the two visible grey silhouettes.
    # No unverified writing on these panels.
    for side in (-1,1):
        x=21.071*side
        g.box(x,.305,222.84,.676,.131,.479,'#aaa9a5')
        g.beam((x,.309,222.966),(x,1.975,222.732),.515,.105,'#98a2a3')
        g.box(x,1.963,222.716,.514,.067,.14,'#858c8d')
    # Move the single generic pole out of the striped area, adjacent to the
    # trees on the east grass strip seen from the foot of the steps.
    lamps=s.places['Street standard']
    idx=[i for i,(x,y,z,a,k) in enumerate(lamps)
         if abs(x-12.86)<.03 and abs(z-246.324)<.035]
    if len(idx)!=1:
        raise ValueError(('Check south stair lamp',idx))
    i=idx[0]
    _,_,_,a,k=lamps[i]
    lamps[i]=(34.937,.244,245.893,a,k)
    for side in (-1,1):
        g.box(side*35.492,.063,240.734,2.996,.362,12.211,'lawn:#83a04b')
        for j in range(4):
            g.box(side*35.25,.171,235.26+j*1.47,2.472,.242,.049,'#bcc3b0')
    return [12.86,34.937]


def build(s):
    if s.key!='hangzhou':
        return []
    src=read(ROOT/FILE)['sources']['gallery']
    cuts=_retire(s)
    g=s.static
    _stair(g)
    g.begin('hz-south-stair-glazed-sides')
    for d in (-1,1):
        _slopes(g,d)
        _sidewall(g,d)
    frame=_upper(g)
    move=_apron(s)
    s.notes.append(dict(section='Hangzhou | south stair beneath the central canopy',
                        evidence=FILE,retired=cuts,curtainGrid=frame,
                        mainFlights=[18,18],centralBlocks=[6,6],flowerBoxes=16,
                        lampShiftX=move,note='按南面朝北的全景、侧面地拍和学校活动照片恢复中间宽阶、花箱、侧面玻璃及条带铺地。未沿用临时阶面图案。'))
    rows=[
        ('南区大台阶和中央大屋顶','front',[.31,9.973,205.433],[2.14,6.552,263.157],51,1.59,
         '从南门沿中轴北望，深浅条带从路边伸到台阶前。两排花箱夹住台阶，尽头的玻璃幕墙一直升至屋檐。'),
        ('中央宽阶和前沿石板','risers',[-1.513,2.87,213.486],[6.142,3.65,225.216],48,1.55,
         '中央宽阶约跨过两旁三级较密的踏步。石板前沿略向外挑，各排竖缝互相错开。'),
        ('东侧玻璃扶手与花箱','flowers',[15.51,3.279,213.754],[9.123,3.094,224.885],48,1.41,
         '东侧一排石质花箱随台阶升高，黄绿色的植株间夹着粉花。玻璃栏板外侧是浅灰色石墙。'),
        ('从西侧看上平台','landing',[-15.157,5.985,201.691],[-6.044,9.671,209.724],49,1.49,
         '花箱在上平台前收住，窄玻璃栏板沿着侧面折回。向内可以看到高台铺地和下方的条带式踏步。'),
        ('大台阶前的条带铺地','bands',[-4.412,.815,237.57],[14.68,13.938,249.875],52,1.56,
         '宽路一侧有纵向的浅色和灰褐色石材条带。向北与较平整的浅色大石板相接，再到台阶前的细格栅。'),
        ('南幕墙与屋盖下的斜撑','glass',[1.127,31.436,176.446],[9.643,23.721,200.282],48,1.52,
         '沿幕墙向上看，明亮的竖框和细暗横缝交错排布。最上方的斜撑连接两道横梁，后面能望见天窗。')]
    return [dict(id='ROOF',title=t,code='refine-obs-walkhz2-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=src['url'],sourceTitle=src['title'],description=d)
            for t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    b=byid['ROOF']
    change='按南面全景和校方照片修正大台阶的中央宽阶、两侧花箱、扶梯外观和玻璃幕墙，接齐路口的条带铺地。'
    b.update(geometryUpdated=True,latestChange=change,
        work=b.get('work','')+change,
        review=b.get('review','')+'大屋顶南端的中央大台阶位于会议中心和图书馆之间，从南门直望可见两列花箱和深浅条带铺地。',
        limits=b.get('limits','')+'南面照片分属不同时间，按裸露石面表达台阶，未复刻全景上的活动图案。级数、分格、灯位与花箱尺寸按图估计，未确认通行条件。')
    b['sourceIds']=list(dict.fromkeys(['HZ3.CAMP','HZ.VRP',*b['sourceIds']]))
    b['aliases']=list(dict.fromkeys(['南区大台阶','中央组团南区大台阶','中央组团南区','南侧大台阶','南幕墙',*b.get('aliases',[])]))
