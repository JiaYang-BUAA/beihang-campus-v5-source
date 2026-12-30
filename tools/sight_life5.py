"""Nos. 108 and 109. Preserve the roof frames, entrance volumes and rear walls."""
from math import pi, cos, sin
import numpy as np
from sitekit import ROOT, read
from refine_xy import Face
from walk_life import views
from sight_life import refs

FILE='evidence/sight-life5.json'
DATA=read(ROOT/FILE)
CENTERS=(-311.,-264.)
BAYS=((-16.5,-8.586),(-5.028,3.168),(6.768,15.))
H=55.26
PITCH=H/18.
WHITE='#dfdfda'
EDGE='#aaaca8'
GLASS=('pane:#425967','pane:#3f5561','pane:#556366','pane:#495b61')
FRAME='#e2e4de'
UNIT='North towers | window unit'


def _retire(s):
    counts=np.zeros((2,3),int)
    def old(m,v,a,b,c):
        take=np.zeros(len(v),bool)
        for i,x in enumerate(CENTERS):
            # Only the two exposed faces. Keep the original parapet on top
            # and exclude the lower entrance volumes below the east balconies.
            south=((a[:,0]>x-16.574)&(b[:,0]<x+15.108)&(a[:,2]>-488.971)&
                   (b[:,2]<-488.44)&(a[:,1]>.067)&(b[:,1]<55.146))
            counts[i,0]+=int(south.sum())
            take|=south
            for j,(z,w) in enumerate(((-495.,12.),(-520.5,11.)),1):
                p=x+15.
                east=((a[:,0]>p+.033)&(b[:,0]<p+.525)&(a[:,2]>z-w/2-.045)&
                      (b[:,2]<z+w/2+.082)&(a[:,1]>.066)&(b[:,1]<55.66)&
                      (~np.isin(np.rint((a[:,0]-p)*1000),(95,280,305,400))))
                counts[i,j]+=int(east.sum())
                take|=east
        return take
    prev=len(s.strip)
    s.edit({59,60},old,'Residential 108/109 | duplicate ribbons on south and east')
    n=sum(row['removed'] for row in s.strip[prev:])
    assert (counts==[3496,862,862]).all() and n==sum(counts.ravel()),counts
    return n


def _equipment(g):
    # A small outdoor unit, with two brackets and a dark round grille. One
    # shared mesh for the two towers. Placement is representative.
    f=Face(g,0,0,0,1)
    f.box(0,0,.183,.867,.549,.386,'#cacbc3')
    f.pane(-.328,.004,.379,.145,.46,'#bbbcb5')
    for j in range(12):
        a,b=j*pi/6,(j+1)*pi/6
        def p(t,r):return (.105+r*cos(t),r*sin(t),.382)
        g.raw([p(a,.212),p(b,.212),(.105,0.,.382)],[(0,1,2)],'#717976')
    for y in np.arange(-.15,.151,.075):
        f.pane(.105,y,.393,.425,.018,'#acb4b1')
    for u in (-.301,.301):
        f.beam((u,-.285,.427),(u,-.287,-.025),.051,.051,'#747b7a')
        f.beam((u,-.296,.367),(u,-.509,-.017),.041,.043,'#8a938f')


def _casement(f,u,y,d,w,h,k,p=2):
    f.pane(u,y,d+.009,w+.143,h+.126,'#b7bcb8')
    f.pane(u,y,d+.037,w+.094,h+.084,FRAME)
    f.pane(u,y,d+.049,w,h,GLASS[k%4])
    for offset in range(1,p):
        f.pane(u+(offset/p-.5)*w,y,d+.063,.046,h,FRAME)
    if p>=3:
        f.pane(u,y+h*.228,d+.075,w,.047,'#d0d4cf')
    f.blade(u,y-h/2-.048,d-.053,d+.156,w+.154,'#bfc1ba')
    f.pane(u,y-h/2-.08,d+.153,w+.154,.068,EDGE)


def _south(s,cx):
    f=Face(s.static,cx,-489.,0,1)
    f.box(-.75,.136,.071,31.505,.583,.203,'#999e9b')
    for j,(a,b) in enumerate(BAYS):
        span=b-a
        u=(a+b)*.5
        edge=56.391+(0.,.131,.475)[j]
        d=.896
        f.box(u,(edge-.095)*.5,d*.5-.008,span,edge+.095,d+.016,WHITE)
        f.box(u,edge+.014,d*.5,span+.093,.115,d+.107,'#c9ccc9')
        f.pane(u,edge-.943,d+.018,span,.187,'#b9bcb8')
        for k in range(18):
            y=k*PITCH
            f.pane(u,y+.116,d+.013,span,.079,EDGE)
            for sign in (-1,1):
                pos=u+sign*span*.239
                _casement(f,pos,y+1.933,d,1.361,1.405,k+j+sign)
                if (sign==-1 if j==0 else sign==1) and k and (k+2*j)%5!=1:
                    s.place(UNIT,*f.p(pos+.046,y+.83,d))
                if k in (4,11,15) and sign<0 and j==1:
                    f.pane(pos-.353,y+1.934,d+.067,.544,1.342,'#263539')
    # The two stripes sit behind the three white piers. The slight pinched
    # return is visible at both corners of each line of small framed windows.
    for j,(a,b) in enumerate(((-8.586,-5.028),(3.168,6.768))):
        w=b-a
        u=(a+b)*.5
        f.box(u,H/2+.093,.179,w,H+.244,.444,'#a9aca9')
        for k in range(18):
            y=PITCH*k
            _casement(f,u,y+1.81,.401,w-.366,1.963,k+j,4)
            f.pane(u,y+.237,.439,w-.027,.184,'#c1c3bf')
            if k and (k+j)%4!=0:
                s.place(UNIT,*f.p(u+(.861 if j else -.862),y+.461,.459))
        for x in (a+.085,b-.085):
            f.box(x,H/2+.195,.586,.131,H+.123,.341,'#d4d5d1')


def _east(s,cx):
    # A narrower return carrying the end casements is followed by the
    # projecting stack and a second, darker horizontal band.
    for j,(z,w) in enumerate(((-489.,12.),(-515.,11.))):
        f=Face(s.static,cx+15.,z,1,0)
        start=3.131 if j==0 else 1.201
        end=start+3.126
        if not j:
            f.box(1.136,27.951,.013,4.067,55.973,.156,WHITE)
            f.box(1.103,55.954,.043,4.251,.143,.247,'#c8cdca')
        for a,b in ((0.,start),(end,w)):
            f.pane((a+b)/2,29.143,.107,b-a,52.033,'#c2c5c1' if a else '#daddd9')
        f.box((start+end)/2,29.174,.529,end-start,52.413,1.108,'#d3d4ce')
        for k in range(1,18):
            y=PITCH*k
            f.pane(start*.5,y+.127,.125,start,.082,EDGE)
            f.pane((end+w)*.5,y+.131,.136,w-end,.091,'#9ca19f')
            _casement(f,(start+end)*.5,y+1.853,1.083,end-start-.269,1.75,k,4)
            f.pane((start+end)*.5,y+.311,1.096,end-start,.129,'#b0b6b3')
            _casement(f,(w+end)*.5,y+1.856,.143,w-end-.192,1.821,k+1,7 if not j else 6)
            for p,side in ((start,-1),(end,1)):
                flank=Face(s.static,cx+15.,z-p,0,-side)
                _casement(flank,-side*.624,y+1.851,.003,.72,1.746,k+1,2)
            if not j:
                _casement(f,1.961,y+1.943,.149,1.02,1.425,k+j)
                if k%4!=1:s.place(UNIT,*f.p(1.96,y+.836,.149),-pi/2)
        for a,b in ((start-.07,start+.049),(end-.044,end+.058)):
            f.box((a+b)/2,29.174,1.088,b-a,52.476,.147,'#e1e3dd')
        f.box((start+end)/2,55.511,.579,end-start+.212,.207,1.312,'#bec6c0')
        f.box((start+end)/2,3.08,.579,end-start+.212,.159,1.267,'#b5bbb7')
        # Preserve the existing door canopy below the long window band.
        for u in (1.102,w-1.103):
            _casement(f,u,1.84,.137,1.211,1.518,j,2)
        for a in (.147,w-.124):
            f.box(a,29.12,.107,.109,52.003,.252,FRAME)


def build(s):
    assert s.key=='xueyuan'
    n=_retire(s)
    s.kit(UNIT,_equipment)
    s.static.begin('Residential 108/109 | stepped white piers and corner balconies')
    for x in CENTERS:
        _south(s,x)
        _east(s,x)
    s.notes.append(dict(section='Residential 108/109 | south and east',source=FILE,
                        retired=n,outdoorUnits=len(s.places[UNIT])))
    return views(DATA,'sightlife5')


def catalog(byid,add,ref,pose):
    for j in (3,4):
        b=byid['西北生活区-0'+str(j)]
        refs(b,ref,'SIGHTLIFE5',DATA)
        b.update(top=60.033,geometryUpdated=True,
                 facade='南墙有三段白色凸墙和两道较深的窄窗带，窗下分布浅色室外机。东面转角的封闭阳台向外挑出，深色长窗沿楼层排列。',
                 latestChange='据新北区建设图集重排南侧长短窗、东端转角阳台、分缝及窗下设备。保留带圆孔和交叉撑的屋顶格架。')
        b['limits']+=DATA['limits']
