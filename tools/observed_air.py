"""South elevation of the aviation museum and plant on its two roofs.

Coordinates are relative to the old V4 wing plane. The side walls and north
brick volume are retained. Dimensions here are proportions fitted to pictures,
not surveyed dimensions or specifications for construction.
"""
from sitekit import ROOT, read, pi, sin, cos, np, Polygon, tri
from refine_xy import Face
import td_signs

DOCUMENT=ROOT/'evidence/observed-air.json'
CX,Z=299.4,-12.
FLOOR,LAND=.23,1.662
PIER,NOTCH=9.63,13.16
WING_UP,WING_DOWN=20.1,5.15
FRONT=1.029
RETURN=-1.68
RECESS=-.281
R0,RI,SPRING=5.12,3.216,11.585
STONE='#dbd1bf'
LIGHT='#e9dfca'
GREY='#b8ac98'
GROOVE='#a49682'
FRAME='#584135'
GLASS='pane:#245064'
BRONZE='patina:#896048'
COPING='granite:#d5c4ac'
STEEL='glint:#a5afb1'

def bays():
    return [(s,idx,s*(15.65+idx*3.115)) for s in (-1,1)for idx in range(6)]

def erase(site):
    # Keep the primary block's roof, gables, lateral window bands, northern
    # brick shed and all objects beyond the museum-specific front materials.
    def south(mat,v,lo,hi,mid):
        return ((lo[:,0]>265.85)&(hi[:,0]<332.95)&(lo[:,2]>=-12.57)&(hi[:,2]<-4.45)&
                (lo[:,1]>=-.01)&(hi[:,1]<=22.01))
    mark=len(site.strip)
    site.edit({34,35,36},south,'PT101 | original front only')
    removed={r['mat']:r['removed'] for r in site.strip[mark:]}
    assert removed=={34:634,35:153,36:2304},removed
    return removed

def sliver(f,u,v,x,y,d,w,paint):
    length=np.hypot(x-u,y-v)
    p=(y-v)*.5*w/length;q=(u-x)*.5*w/length
    f.g.quad(f.p(u+p,v+q,d),f.p(x+p,y+q,d),f.p(x-p,y-q,d),f.p(u-p,v-q,d),paint)

def panel(f,left,right,lo,hi,d,c):
    if hi-lo>.00001 and right-left>.00001:
        f.pane((left+right)/2,(lo+hi)/2,d,right-left,hi-lo,c)

def joints(f,u,w,y0,y1,d,across,up):
    # Keep the scored lines separate at every junction, including the seams
    # turning into the deep window reveals.
    step=(y1-y0)/up
    for i in range(1,up):
        f.pane(u,y0+i*step,d,w,.014,GROOVE)
    for j in range(1,across):
        x=u+w*(j/across-.5)
        for i in range(up):
            f.pane(x,y0+(i+.5)*step,d,.013,step-.014,GROOVE)

def window(f,u,l,h,w,d,back,glass,rows,split=True):
    a,b=u-w/2,u+w/2
    for x in (a,b):
        f.fin(x,l,h,back-.02,d,'#b2a691')
    f.blade(u,l,back-.02,d,w,'#c8bfae')
    f.blade(u,h,back-.02,d,w,'#978d80')
    panel(f,a,b,l,h,back-.019,glass)
    for x in ([a+.036,u,b-.036] if split else [a+.036,b-.036]):
        f.box(x,(l+h)/2,back+.014,.071,h-l-.014,.069,FRAME)
    for v in (l+.033,*rows,h-.033):
        f.box(u,v,back+.058,w-.018,.068,.046,'#58463e')

def wings(g):
    g.begin('air | six stacked pairs per side')
    f=Face(g,CX,Z,0,1)
    for s in [-1,1]:
        # A narrow bay behind the portal. The window line returns under
        # the fascia and is visibly deeper than the two banks of long windows.
        f.fin(s*NOTCH,0,WING_UP,RETURN,0,'#cfc2af')
        f.fin(s*PIER,0,18.714,RETURN,FRONT,'#d5c7b5')
        u=s*((PIER+NOTCH)/2)
        f.blade(u,WING_UP,RETURN,0,NOTCH-PIER,'#b0a495')
        letin=s*11.03
        gap=1.023
        for x,x0 in ((s*PIER,letin-gap*s),(letin+gap*s,s*NOTCH)):
            f.pane((x+x0)/2,WING_UP/2,RETURN,abs(x0-x),WING_UP,'#c7bdab')
        last=0.
        for j,(a,b) in enumerate([(2.05,4.37),(5.45,7.29),(8.97,10.99),
                                   (12.36,14.15),(15.84,17.19),(18.76,19.91)]):
            panel(f,letin-gap,letin+gap,last,a,RETURN,STONE)
            window(f,letin,a,b,2*gap,RETURN,RETURN-.244,'pane:#284651',
                   [b-.54]if j<4 else [])
            last=b
        panel(f,letin-gap,letin+gap,last,WING_UP,RETURN,STONE)
        mid=(NOTCH+33)*.5*s
        span=33-NOTCH
        for y,h,t,d,c in ((4.36,.124,.478,.1,GREY),(4.526,.218,.592,.15,STONE),
                           (4.706,.161,.732,.211,LIGHT),(4.905,.166,.552,.142,'#c6b9a4'),
                           (1.41,.102,.207,.048,GREY)):
            f.box(mid,y,d,span+.126+t*.281,h,t,c)
        panel(f,mid-span/2,mid+span/2,0,2.586,0,STONE)
        panel(f,mid-span/2,mid+span/2,4.08,WING_DOWN,0,STONE)
        joints(f,mid,span,.32,2.56,.014,16,3)
    f.blade(0,WING_UP,RETURN,0,PIER*2,'#b0a495')
    for side,i,x in bays():
        lo=NOTCH if i==0 else abs(x)-3.115/2
        hi=33 if i==5 else abs(x)+3.115/2
        for u,w,l,h,glass in ((x,1.765,WING_DOWN,WING_UP,'pane:#355c73' if i%2 else 'pane:#365b6d'),
                              (x,1.294,2.586,4.08,'pane:#273f46')):
            for left,right in [(lo,abs(u)-w/2),(abs(u)+w/2,hi)]:
                f.pane(side*(left+right)*.5,(l+h)*.5,0,right-left,h-l,STONE)
                if l==WING_DOWN:
                    # Put the joint across the whole pier, not down its centre.
                    for j in range(1,24):
                        f.pane(side*(left+right)/2,l+(h-l)*j/24,.013,right-left,.016,GROOVE)
            rows=[6.394,7.946,9.422,10.814,12.173,13.424,14.762,16.079,17.481,18.731]if h>6 else []
            window(f,u,l,h,w,0,RECESS,glass,rows,split=h>6)
    # Recessed panels and short paired vertical cuts in the upper frieze.
    panel(f,-33,33,WING_UP,22.01,0,STONE)
    g.box(CX,22.378,-36.996,65.99,.784,49.991,'#adaea5')
    for i in range(-12,13):
        u=2.6*i
        p=1.513 if i%2==0 else 1.059
        f.pane(u,21.472,.055,p+.041,1.515,GREY)
        f.box(u,21.52,.067,p,1.409,.062,'#ded4c4')
        if i%2:
            for a in [-.286,.286]:
                f.pane(u+a,21.488,.109,.048,1.175,GROOVE)
        f.pane(u+1.3,21.473,.037,.016,2.068,GROOVE)
    for y,d,w,h,depth,c in [(20.162,.064,66.19,.128,.255,GREY),(20.68,.071,66.45,.096,.326,LIGHT),
            (22.588,.071,66.215,.201,.349,GREY),(22.806,.119,66.47,.218,.48,STONE),
            (23.006,.221,66.802,.177,.669,LIGHT),(23.182,.305,67.087,.178,.802,GREY),
            (23.371,.425,67.426,.211,.974,STONE),(23.502,.524,67.571,.096,1.049,LIGHT)]:
        f.box(0,y,d,w,h,depth,c)

def arc(f,r0,r1,d,c,count=48,cut=0,y0=SPRING):
    for i in range(count):
        a,b=(i+cut)*pi/count,(i+1-cut)*pi/count
        def at(r,t):return f.p(r*cos(t),y0+r*sin(t),d)
        if r0>0:f.g.quad(at(r0,a),at(r1,a),at(r1,b),at(r0,b),c)
        else:f.g.raw([at(0,0),at(r1,a),at(r1,b)],[[0,1,2]],c)

def barrel(f,r,d0,d1,c,n=48):
    for i in range(n):
        a=i*pi/n;b=(i+1)*pi/n
        def p(t,d):return f.p(r*cos(t),SPRING+r*sin(t),d)
        f.g.quad(p(a,d0),p(a,d1),p(b,d1),p(b,d0),c)

def arch(g):
    g.begin('air | arch stones, reveal and radiating bronze bars')
    f=Face(g,CX,Z,0,1)
    # Two outer jambs carry a semicircular opening. The fill above the
    # opening is split on its apex to avoid a false square wall behind it.
    for side in (-1,1):
        u=side*(R0+PIER)/2
        panel(f,min(side*R0,side*PIER),max(side*R0,side*PIER),.161,SPRING,FRONT,STONE)
        f.fin(side*R0,LAND,SPRING,-.61,FRONT,'#bfaf99')
        joints(f,u,PIER-R0,1.68,11.496,FRONT+.014,4,14)
        for y,d,h,w,depth,c in [(11.63,1.065,.141,4.636,.289,GREY),
             (11.815,1.13,.213,4.796,.452,STONE),(12.,1.241,.139,4.917,.639,LIGHT),
             (12.177,1.335,.192,5.092,.808,GREY),(12.334,1.393,.143,5.174,.886,LIGHT)]:
            f.box(u,y,d,w,h,depth,c)
    A=np.linspace(0,pi,49)
    rim=np.c_[R0*np.cos(A),SPRING+R0*np.sin(A)]
    cap=Polygon([[PIER,SPRING],*rim,[-PIER,SPRING],[-PIER,18.733],[PIER,18.733]])
    verts,ix=tri(cap)
    g.raw([f.p(x,y,FRONT)for x,y in verts],ix,STONE)
    f.blade(0,18.733,RETURN,FRONT,2*PIER,LIGHT)
    panel(f,-PIER,PIER,18.733,WING_UP,RETURN,'#887b6c')
    for y in np.arange(12.881,18.645,.661):
        end=np.sqrt(max(0,5.69**2-(y-SPRING)**2))
        for s in (-1,1):
            f.pane(s*(PIER+end)/2,y,FRONT+.014,PIER-end,.011,GROOVE)
    for x in np.arange(-8,9)*1.062:
        bottom=max(12.476,SPRING+np.sqrt(max(0,5.69**2-x*x)))
        f.pane(x,(bottom+18.712)*.5,FRONT+.012,.011,18.712-bottom,GROOVE)
    for y,h,d,w,depth,c in [(18.532,.215,1.139,19.492,.373,GREY),(18.713,.22,1.266,19.715,.73,LIGHT),
                               (18.879,.123,1.327,19.832,.824,STONE)]:
        f.box(0,y,d,w,h,depth,c)
    # Five pale spokes and two layers of masonry precede the glazed fanlight.
    barrel(f,R0,-.628,FRONT,'#a49682')
    arc(f,R0-.037,R0+.558,FRONT+.021,GROOVE)
    arc(f,R0-.035,R0+.54,FRONT+.049,'#d4c9b7',24,.009)
    barrel(f,R0-.035,.858,FRONT+.049,'#ac9c83')
    for x in [-1,1]:
        f.box(x*3.511,(SPRING+LAND-.019)/2,-.067,.565,SPRING-LAND+.019,.962,'#c9bba4')
        for j in range(1,14):
            f.pane(x*3.511,LAND+j*(SPRING-LAND)/14,.431,.564,.012,GROOVE)
        for y in np.linspace(1.87,SPRING+.09,7):
            f.box(x*4.453,y,-.117,1.331,.284,.967,'#c9b99d')
    arc(f,RI,3.812,.417,GROOVE)
    arc(f,RI,3.801,.44,'#cbbca3',24,.017)
    barrel(f,RI,-.638,.44,'#9f907b')
    barrel(f,3.812,-.61,.417,'#baaa91')
    arc(f,0,R0,-.619,'pane:#18384c')
    for a in np.linspace(pi/6,5*pi/6,5):
        f.beam((3.793*cos(a),SPRING+3.793*sin(a),-.132),
               (5.17*cos(a),SPRING+5.17*sin(a),-.132),.925,.268,'#c8b99e')
    panel(f,-R0,R0,1.596,SPRING,-.619,'pane:#1b3c50')
    arc(f,0,RI,-.469,'pane:#296086')
    arc(f,RI-.153,RI,-.331,FRAME)
    arc(f,2.157,2.238,-.312,BRONZE)
    for i,a in enumerate(np.linspace(pi/6,5*pi/6,5)):
        sliver(f,1.089*cos(a),SPRING+1.089*sin(a),3.077*cos(a),SPRING+3.077*sin(a),-.286,.069 if i%2 else .082,'#79543e')
    for x in (-1,1):
        f.box(3.143*x,8.806,-.327,.105,5.54,.228,FRAME)
    for n in range(6):
        u=(n-2.5)*1.05
        panel(f,u-.521,u+.521,6.274,8.774,-.429,'pane:#497282' if n%2 else 'pane:#5f8190')
        panel(f,u-.521,u+.521,8.8,SPRING,-.427,'pane:#284455')
    for v in (6.544,7.338,8.176,9.02,10.432,SPRING):
        f.box(0,v,-.374,6.326,.078 if v!=SPRING else .177,.127,FRAME)
    for j in range(-2,3):
        f.box(j*1.055,8.818,-.347,.098 if abs(j)!=1 else .173,5.497,.215,BRONZE)
    f.box(0,8.844,-.224,6.447,.316,.216,'#78513e')
    for i in range(-16,17):
        f.pane(i*.183,9.154,-.316,.027,.29,'#a59f92')
    emblem(f)
    entrance(f)

def emblem(f):
    # Simplified raised flight motif. No indistinct lettering is invented.
    Y=SPRING-.052
    for d,r,c in ((-.159,1.185,BRONZE),(-.122,1.003,'#362e29'),(-.09,.937,'patina:#5d4a35'),
                    (-.06,.665,'#302e28'),(-.022,.599,'#5a442e')):
        f.g.pipe(f.p(0,Y,d-.043),f.p(0,Y,d),r,c,56)
    for j in range(30):
        a=j*2*pi/30
        sliver(f,.769*cos(a),Y+.769*sin(a),.834*cos(a),Y+.834*sin(a),-.047,.046,'#998161')
    arc(f,0,.462,.001,'#c39147',26,y0=Y-.057)
    for k in range(2):
        f.pane(0,Y-.036-k*.065,.014,.97,.044,'#c69a53')
    f.g.raw([f.p(x,y+Y,.052)for x,y in ((-.21,-.57),(.456,.402),(.015,.147),(-.048,-.01),(.124,.19))],
            [[0,1,3],[3,1,4],[4,2,3]],'#f0c177')
    for x,y,r in [(-.319,.337,.039),(-.003,.555,.049),(.348,.476,.03)]:
        f.g.pipe(f.p(x,y+Y,.017),f.p(x,y+Y,.055),r,'#efd09d',6)

def entrance(f):
    # Four hinged leaves, fixed sidelight on each side, glazed transom and
    # the curved bronze sign. The recessed soffit includes two rows of lights.
    g=f.g
    g.begin('air | bronze canopy and doors')
    for s in (-1,1):
        f.fin(s*3.346,LAND,6.1,-.52,.529,'#594332')
    f.blade(0,LAND,-.508,.164,6.722,'#c5b8a7')
    for k in range(6):
        u=(k-2.5)*1.109
        f.pane(u,3.031,-.307,1.108,2.759,'pane:#142f46'if k in(0,5)else'pane:#142435')
        f.pane(u,4.851,-.317,1.108,.897,'pane:#19405c')
        f.pane(u,3.117,-.277,1.055,.044,'#b4cace')
        for a in (-.368,-.18,0,.18,.368):
            f.pane(u+a,3.177,-.264,.069,.043,'#abc4d7')
        if k not in (0,5):
            x=u+(.433 if k%2 else -.433)
            f.bar((x,2.517,-.177),(x,3.583,-.177),.025,'glint:#b79366',8)
            for y in [2.605,3.502]:f.bar((x,y,-.296),(x,y,-.17),.026,'#ad9368',6)
        else:
            f.pane(u,3.532,-.237,.789,1.207,'#22496b')
            for j in range(8):
                f.pane(u,3.92-j*.093,-.228,.553*(.94 if j%3 else .69),.013,'#6d9ba2')
    for k in range(7):
        u=(k-3)*1.109
        f.box(u,3.46,-.204,.125 if k in (2,4)else .101,3.589,.207,BRONZE)
    for y,t in [(1.697,.054),(4.443,.092),(5.199,.107)]:
        f.box(0,y,-.176,6.741,t,.227,'#664537')
    for x in (-1.89,-.638,.638,1.89):
        for d in (.126,.752):
            g.pipe(f.p(x,5.17,d),f.p(x,5.208,d),.096,'#342c23',10)
            g.disk(CX+x,Z+d,.069,5.154,'lamp:#e7d9bb',10)
    def rise(x):return 1.159-.416*(x/3.579)**2
    xx=np.linspace(-3.578,3.578,31)
    for a,b in zip(xx,xx[1:]):
        for y,h,d,c in [(5.209,.114,.071,'patina:#ad7955'),(5.323,.97,0,'patina:#7d523e'),(6.293,.113,.081,'patina:#c18e60')]:
            f.g.quad(f.p(a,y,rise(a)+d),f.p(b,y,rise(b)+d),f.p(b,y+h,rise(b)+d),f.p(a,y+h,rise(a)+d),c)
            f.g.quad(f.p(a,y,rise(a)+d),f.p(a,y,-.42),f.p(b,y,-.42),f.p(b,y,rise(b)+d),c)
        f.g.quad(f.p(a,6.406,rise(a)+.081),f.p(b,6.406,rise(b)+.081),f.p(b,6.406,-.449),f.p(a,6.406,-.449),GREY)
    for s in (-1,1):f.fin(s*3.578,5.209,6.383,-.426,rise(3.578)+.041,'#76513c')
    import os
    font=os.environ.get('CAMPUS_MOTTO_FONT','C:/Windows/Fonts/STXINGKA.TTF')
    class Letters:
        def raw(self,verts,ix,col):
            pts=np.array(verts)
            x=pts[:,0]-CX
            pts[:,2]+=rise(x)
            g.raw(pts,ix,col)
    for offset,lift,c in [(.014,.046,'#472b1f'),(0,.073,'hall:#d6a86b')]:
        td_signs.text(Letters(),'航空航天博物馆',f.p(offset,5.816-offset,lift),5.619,c,'south',font)

def scroll(f,s):
    # Transverse stone scrolls. Meeting points between the rolled ends and
    # the saddle are C1-continuous. Preserve the upright outer cheek.
    a,b=6.806,10.06
    def bez(points,n=10):
        x,y,z,t=map(np.array,points)
        return [(1-u)**3*x+3*(1-u)**2*u*y+3*(1-u)*u*u*z+u**3*t for u in np.linspace(0,1,n,endpoint=False)]
    chain=np.vstack([*bez([[1.762,1.65],[1.751,2.463],[1.91,2.659],[2.342,2.659]]),
                     *bez([[2.342,2.659],[2.774,2.659],[2.923,2.466],[3.28,1.967]]),
                     *bez([[3.28,1.967],[3.69,1.394],[4.745,1.019],[5.278,1.21]]),
                     *bez([[5.278,1.21],[5.918,1.44],[6.105,1.097],[6.105,.866]]),
                     *bez([[6.105,.866],[6.105,.688],[5.98,.611],[5.832,.592]]),[5.832,.592]])
    chain[:,0]+=.873
    v,ix=tri(Polygon([*chain,[2.635,.592]]))
    for x in (s*a,s*b):
        f.g.raw([f.p(x,y,d)for d,y in v],ix if x==s*a else ix[:,::-1],COPING)
    def cover(x,X,p,q,color):
        (d,y),(D,Y)=p,q
        f.g.quad(f.p(x,y,d),f.p(x,Y,D),f.p(X,Y,D),f.p(X,y,d),color)
    for i,(p,q) in enumerate(zip(chain,chain[1:])):
        cover(s*a,s*b,p,q,'skin:#d5c6ae')
        if i in (10,21,31,40):
            q1=q*.18+p*.82
            cover(s*a,s*b,p+[.003,.006],q1+[.003,.006],GROOVE)
        mid=(a+b)*.5
        cover(s*(mid-.012),s*(mid+.012),p+[.005,.008],q+[.005,.008],GROOVE)
    f.box(s*(a+b)/2,.397,4.703,b-a-.035,.437,4.031,'granite:#b5a894')
    f.pane(s*8.45,.463,6.733,.568,.151,'#224970')
    for j in (-2,-1,0,1,2):f.pane(s*8.45+.081*j,.463,6.748,.04,.059,'#bacacc')

def slope(f,s,start,end,d0,d1,lo,hi):
    # The two runs climb in opposite directions along the facade. No steps
    # under the inclined strips. Intermediate turn and upper landing are level.
    g=f.g
    a,b=s*start,s*end
    g.quad(f.p(a,lo,d0),f.p(a,lo,d1),f.p(b,hi,d1),f.p(b,hi,d0),'granite:#c1b8a7')
    for d in [d0,d1]:
        g.quad(f.p(a,.162,d),f.p(a,lo,d),f.p(b,hi,d),f.p(b,.162,d),'#c5bbac')
    f.fin(a,.162,lo,2.635 if lo>hi else d0,d1,GREY)
    f.fin(b,.162,hi,d0,d1,GREY)

def handrail(f,path):
    for h in [.573,.758,.913]:
        for a,b in zip(path,path[1:]):
            f.bar((a[0],a[1]+h,a[2]),(b[0],b[1]+h,b[2]),.033 if h!=.913 else .045,STEEL,8)
    pts=[]
    for a,b in zip(path,path[1:]):
        length=np.linalg.norm(np.array(a)-b)
        pts.extend(np.linspace(a,b,int(np.ceil(length/1.563)),endpoint=False))
    for u,h,d in [*pts,path[-1]]:
        f.bar((u,h-.017,d),(u,h+.923,d),.037,STEEL,8)
        f.bar((u,h-.013,d),(u,h+.087,d),.065,'#858078',8)

def square(g):
    g.begin('air | scrolls, eight risers and twin returning ramps')
    f=Face(g,CX,Z,0,1)
    # No surface crossing at the threshold or directly behind the lowest
    # riser. The lowest stone reaches the existing footway at 0.23 m.
    from shapely.geometry import box
    from shapely import union_all
    deck=union_all([box(CX-6.82,Z+.164,CX+6.82,Z+3.333),
                    box(CX-10.091,Z+.9825,CX+10.091,Z+2.635)])
    g.poly(deck,LAND,'granite:#c5bda9',1.58)
    for j in range(8):
        y=LAND-j*(LAND-FLOOR)/8
        d=3.333+.381*j
        f.blade(0,y,d,d+.381,13.641,'granite:#ccc1af' if j%2 else 'granite:#c6bda9')
        f.pane(0,y-.0895,d+.381,13.641,.179,'#aa9e88')
        f.pane(0,y-.021,d+.389,13.625,.036,'#e0d3be')
        for u in (-4.528,-2.264,0,2.264,4.528):
            f.blade(u,y+.007,d+.012,d+.358,.012,'#9f927d')
    for s in [-1,1]:
        scroll(f,s)
        # Back strip ascends to the portal, front strip starts from plaza.
        sl1,sl2=10.091,22.624
        h=(LAND+FLOOR)*.5
        slope(f,s,sl1,sl2,1.313,3.396,LAND,h)
        slope(f,s,sl1,sl2,3.418,5.487,FLOOR,h)
        f.box(s*23.66,(h+.18)*.5,3.4,2.068,h-.18,4.174,'granite:#c9bba5')
        handrail(f,[(s*9.72,LAND,1.44),(s*sl1,LAND,1.44),(s*sl2,h,1.44),
                     (s*24.538,h,1.44),(s*24.538,h,5.376),(s*sl2,h,5.376),(s*sl1,FLOOR,5.376)])
        handrail(f,[(s*sl1,LAND,3.257),(s*(sl2-.013),h,3.257),
                    (s*(sl2-.013),h,3.563),(s*sl1,FLOOR,3.563)])
    # The wide walk has darker square borders visible on the 2025 aerial.
    g.flat(CX,-11.75,65.97,.500,.230,'walk:#c8c2b5')
    for u in (-24.962,-12.481,0.,12.481,24.962):
        g.flat(CX+u,.519,.147,10.691,.252,'walk:#a09d96')
    for d in (7.196,12.529,17.838):
        # Split each cross line at the vertical strips.
        for a,b in [(-32.94,-25.048),(-24.869,-12.571),(-12.389,-.085),
                    (.085,12.389),(12.571,24.869),(25.048,32.94)]:
            g.flat(CX+(a+b)*.5,Z+d,b-a,.153,.249,'walk:#a4a19a')
    # Short bollards and spherical stones, from the later street-level view.
    for u in (-2.,0.,2.):
        f.bar((u,.204,18.316),(u,.945,18.316),.122,'glint:#8d9091',10)
        f.bar((u,.927,18.316),(u,.975,18.316),.132,'#bab7ad',10)
    for s in (-1,1):
        for a in [4.37,6.63,8.89,11.15,13.41]:
            g.disk(CX+s*a,Z+18.327,.263,.255,'#8d8c87',14)
            g.orb(CX+s*a,.569,Z+18.327,.368,.367,.368,'skin:#ccc5b8',12,8)
        g.box(CX+s*27.11,.543,Z+3.031,3.221,.634,2.12,'#836850')
        g.box(CX+s*27.11,.862,Z+3.031,3.292,.114,2.153,'#a9906e')
        for i in range(4):
            g.orb(CX+s*(26.083+.675*i),.973,Z+3.028,.565,.405 if i%2 else .523,.84,'hedge:#607124',7,5)

def roofs(g):
    g.begin('air | parapets, two-tier roof and offset roof plant')
    # Keep both parts of the immutable hall. A shallow modern coping replaces
    # the flat reading of the legacy silhouette. Orient the equipment against
    # the roof corners, not against an uncorrected offset satellite footprint.
    for y,z0,z1,depth in [(22.77,-62.,-12.,.72),(19.6,-136.79,-62.16,.55)]:
        for u in [-32.605,32.605]:
            g.box(CX+u,y+depth/2-.021,(z0+z1)/2,.787,depth+.042,z1-z0,'#cac4b4')
            g.box(CX+u,y+depth+.029,(z0+z1)/2,.865,.072,z1-z0+.069,'#e2decd')
        for z in ([z0+.395] if y>20 else [z0+.395,z1-.395]):
            g.box(CX,y+depth/2-.023,z,64.401,depth+.046,.784,'#c7c2ae')
            g.box(CX,y+depth+.025,z,64.402,.065,.837,'#d8d4c7')
        if y>20:
            g.box(CX,23.12,-12.336,64.399,.708,.742,'#c9c4b6')
            g.box(CX,23.493,-12.34,64.30,.109,.802,'#e6deca')
    for x in [-17.27,17.32]:
        for z in [-117.61,-99.45,-80.92]:
            g.box(CX+x,19.84,z,.893,.556,1.071,'#a6a193')
            g.post(CX+x,z,20.08,20.91,.203,'#b6b4a6',10)
            g.post(CX+x,z,20.81,20.983,.279,'#ded8c0',10)
    for x,z in [(-23.8,-49.11),(10.5,-43.62),(-11.58,-24.74),(11.21,-24.56)]:
        g.box(CX+x,22.973,z,.833,.463,.905,'#adaea1')
        g.post(CX+x,z,23.199,24.034,.216,'#b6b4aa',10)
        g.box(CX+x,24.073,z,.744,.156,.798,'#dbd6c6')
    # Parapet-like return / service strips and a short row of fan tops, not a
    # floor plan or an inventory of equipment inside the building.
    from shapely.geometry import LineString
    from shapely import union_all
    axes=[LineString([(CX+x,z)for x,z in path]) for path in
          [[(-30.33,-24),(-15.66,-24),(-15.66,-46.45),(.21,-46.45)],
           [(-15.66,-37.07),(29.38,-37.07),(29.38,-21.94)]]]
    for w,y,h,c in [(.324,23.396,.709,'#afac9f'),(.356,23.472,.084,'#e4e0d4')]:
        g.poly(union_all([p.buffer(w,cap_style='square',join_style='mitre')for p in axes]),y,c,h)
    g.box(CX-6.62,23.951,-40.11,16.331,2.423,4.776,'#a7a9a0')
    g.box(CX-6.62,25.208,-40.11,16.648,.13,4.99,'#c0c1b6')
    for i in range(6):
        u=CX-13.38+i*2.681
        g.box(u,25.532,-40.24,2.445,.591,2.717,'#d0cfc0')
        g.post(u,-40.24,25.813,25.877,.911,'#686a64',16)
        g.post(u,-40.24,25.867,25.904,.211,'#adaea7',10)
        for k in range(4):
            a=k*pi/2+.361
            g.stroke(u+.219*cos(a),-40.24+.219*sin(a),u+.855*cos(a),-40.24+.855*sin(a),25.885,.166,'#90978e')

def build(site):
    if site.key!='xueyuan':return []
    removed=erase(site)
    for fn in (wings,arch,square,roofs):fn(site.static)
    data=read(DOCUMENT)
    site.notes.append(dict(section='PT101 | south entrance and roofs',retired=removed,
                      reference='evidence/observed-air.json',stairs=8,scrolls=2,returns=2,
                      tallBays=12,lowBays=12,fanSpokes=5))
    return [dict(id='PT101',code='refine-obs-air-'+v['key'],title=v['title'],target=v['target'],eye=v['eye'],
                 fov=v['fov'],aspect=v['aspect'],description=v['description'],url=data['sources'][v['source']]['url'],
                 sourceTitle=data['sources'][v['source']]['title'])for v in data['views']]

def catalog(byid,add,ref,pose):
    b=byid['PT101']
    for key,origin in read(DOCUMENT)['sources'].items():
        ident='XY.AIR.'+key.upper()
        ref(ident,origin['title'],origin['url'],origin['note'],origin['date'])
        b['sourceIds'].append(ident)
    b['sourceIds']=list(dict.fromkeys(b['sourceIds']))
    b['aliases']=list(dict.fromkeys([*b['aliases'],'航博','北航航博','北京航空航天博物馆','航空馆','学院路航博','航博南门']))
    b.update(top=25.91,geometryUpdated=True,
             facade='正中是铜色门楣和圆徽，拱窗两侧各有六扇通高窗。台阶两边的卷形石栏外侧各有一道折返坡道。',
             roof='南馆高，北侧展厅低。南馆屋顶有折线形矮墙和成排设备，北面屋顶有两列小型突出物。',
             review='对照校方门口全景和正面照片重排圆拱、竖窗、台阶和坡道。北侧展厅保留原有轮廓。',
             latestChange='补入卷形石栏、折返坡道、门楣底灯、圆徽和拱窗分格，调整南北屋面。',
             limits='依据外观照片与航片估计尺寸和高度。小字、圆徽图形与屋顶设备为示意，侧墙、后翼和室内未逐一核实。开放安排以馆方通知为准。')
    v=next(n for n in b['near'] if n[3]['code']=='refine-obs-air-front')
    b.update(view=v[1:3],siteLens=dict(fov=v[3]['fov'],aspect=v[3]['aspect']))
