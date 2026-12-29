"""Shahe, exterior only. The sunken court seen behind the bronze reader.

The two wells retain their V4 plan, notch, orientation and deck elevation.
The height of the eastern lanterns is a transfer from the western photos.
No wall is assigned to the relief. See the independent negative test in FILE.
"""
from collections import Counter
from math import pi
from pathlib import Path
import json
import numpy as np
from refine_sh import _Face

FILE='evidence/field-sh3.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
WELLS=(
    # first centre x, roof, positive direction of the row, centre z of each row
    (41.37,1.963, 1,(171.91,178.701,181.189,187.98)),
    (145.50,1.49,-1,(173.39,179.471,181.959,188.04)))
LANTERN='Teaching courts | framed roof light'
GRANITE='pier:#c7c6bf'
MASONRY='greybrick:#817f7a'
RAIL='#39494a'


def _masks(lo,hi):
    west=((lo[:,0]>39.76)&(hi[:,0]<56.513)&(lo[:,2]>170.59)&(hi[:,2]<189.656)&
          (lo[:,1]>1.928)&(hi[:,1]<2.310))
    east=((lo[:,0]>130.321)&(hi[:,0]<146.999)&(lo[:,2]>172.03)&(hi[:,2]<189.511)&
          (lo[:,1]>1.435)&(hi[:,1]<1.893))
    # Retire the detached north facing and all its front mouldings. Keep the
    # roof, existing side recess, lower court, stairs and landing untouched.
    nx=(lo[:,0]>38.526)&(hi[:,0]<62.404)
    front=nx&(lo[:,2]>168.422)&(hi[:,2]<169.089)&(lo[:,1]>-3.384)&(hi[:,1]<2.046)
    # Original brick lines in front of the roof mass and the unused rim bar.
    lines=nx&(((lo[:,2]>169.26)&(hi[:,2]<169.283)&(lo[:,1]>.37)&(hi[:,1]<1.971))|
             ((lo[:,2]>169.127)&(hi[:,2]<169.453)&(lo[:,1]>1.878)&(hi[:,1]<2.053)&
              ((lo[:,0]<38.59)|(hi[:,0]>62.38))))
    side=((lo[:,0]>62.24)&(hi[:,0]<62.616)&(lo[:,2]>169.234)&(hi[:,2]<190.649)&
          (lo[:,1]>-3.423)&(hi[:,1]<2.113)&
          (((abs(lo[:,0]-62.303)<.0002)&(abs(hi[:,0]-62.303)<.0002))|
           ((lo[:,0]>62.245)&(hi[:,0]<62.611)&
            ((lo[:,1]>1.63)&(hi[:,1]<2.012)|
             (lo[:,2]>169.255)&(hi[:,2]<190.637)&(hi[:,2]-lo[:,2]<.277)))))
    # Only strokes and the paved plane behind the seated student. Retain
    # the granite lip underneath the stone band and the lawn at the front.
    path=((lo[:,0]>48.61)&(hi[:,0]<74.961)&(lo[:,2]>134.76)&(hi[:,2]<139.302)&
          (lo[:,1]>.033)&(hi[:,1]<.313))
    # Buried duplicate block and obsolete shelf: at glancing angles the
    # original 19 cm deep top showed through the brick as broken white lines.
    buried=((lo[:,0]>39.036)&(hi[:,0]<62.293)&(lo[:,2]>169.126)&(hi[:,2]<169.323)&
            (lo[:,1]>-3.551)&(hi[:,1]<.271)&
            ((hi[:,0]-lo[:,0]>23.245)|((hi[:,0]-lo[:,0]<.001)&(hi[:,2]-lo[:,2]>.18))))
    shelf=((lo[:,0]>38.86)&(hi[:,0]<62.11)&(lo[:,2]>169.315)&(hi[:,2]<170.635)&
           (lo[:,1]>1.958)&(hi[:,1]<2.02))
    return west,east,front,lines,side,path,buried,shelf


def _retire(s):
    counts=Counter()
    def select(mat,t,lo,hi,mid):
        parts=_masks(lo,hi)
        for name,mask in zip(('west','east','front','rim','side','path','buried','shelf'),parts):
            counts[name]+=int(mask.sum())
        return np.logical_or.reduce(parts)
    s.edit({53,54,58},select,'shahe-teaching-low-wells-and-reader-walk')
    assert counts==dict(west=1776,east=1776,front=110,rim=404,side=196,path=542,buried=12,shelf=12),counts
    return dict(counts)


def _lantern(g):
    # Four vertical lights rise above the masonry, visible from the reader.
    # Only the upper part of the sides can be measured in the photographs.
    g.box(0,.121,0,2.312,.129,2.224,'#777d75')
    g.box(0,.206,0,2.216,.113,2.113,'#566162')
    g.box(0,.631,0,2.019,.875,1.961,'#455453')
    for x in (-1.041,1.041):
        for z in (-1.012,1.012):
            g.box(x,.647,z,.092,.928,.09,RAIL)
    for k,side in enumerate(('north','south','east','west')):
        long=k<2
        w=2.013 if long else 1.951
        d=1.006 if long else 1.032
        f=_Face(g,0,0,side)
        f.pane(0,.642,d,w,.844,'skin:#b7d4d4' if long else 'skin:#abc6c8')
        for sign in (-1,1):
            f.pane(sign*(w*.5-.029),.643,d+.009,.042,.823,'#647b7c')
        # Dark glazing gasket. The lower upstand stays above the deck skin.
        f.block(0,.248,d+.009,w-.016,.072,.093,RAIL)
        f.block(0,1.045,d+.016,w-.013,.072,.094,'#34484a')
        f.pane(0,1.001,d+.015,w-.027,.019,'#879b9c')
    # The translucent upper cover is slightly crowned. Keep the narrow
    # centre strip visible in the older model, with a continuous perimeter.
    g.box(0,1.082,0,2.245,.067,2.188,'#414e4e')
    for sign in (-1,1):
        a,b=sign*.017,sign*1.081
        g.quad((a,1.16,-1.035),(b,1.12,-1.035),(b,1.12,1.035),
               (a,1.16,1.035),'skin:#98b5b6' if sign<0 else 'skin:#a0babc')
        for z in (-1.041,1.041):
            g.beam((a,1.151,z),(b,1.111,z),.054,.031,'#5d6e6c')
        g.box(sign*1.091,1.112,0,.064,.036,2.145,'#63726e')
    g.box(0,1.147,0,.049,.051,2.126,'#566968')


def _lights(s):
    key=s.kit(LANTERN,_lantern)
    for i,(start,y,sign,rows) in enumerate(WELLS):
        g=s.static
        g.begin(('J2 west' if not i else 'J4 east')+' | skylight curbs')
        u=start+6.825*sign
        for z in rows:
            g.box(u,y+.038,z,16.349,.103,2.321,'#858983')
            for edge in (-1,1):
                g.box(u,y+.089,z+1.117*edge,16.372,.089,.092,'#525d5c')
            for k in range(6):
                s.place(key,start+sign*2.73*k,y,z)
        # The short sides of the two central rows remain separated. The
        # original roof under each unit is uncut and the recess stays open.


def _north_wall(g):
    # Interleaved dark stretchers are visible in both rear photographs.
    # Use colour statistics only. The north face is a single, non-overlaid
    # mesh with ragged courses rather than a texture copied from the image.
    x,X,z,Z=38.6895,62.3425,168.724,169.38
    y,Y=-3.387,1.889
    for edge in (x,X):
        g.quad((edge,y,z),(edge,y,Z),(edge,Y,Z),(edge,Y,z),MASONRY)
    for height in (y,Y):
        g.quad((x,height,z),(X,height,z),(X,height,Z),(x,height,Z),MASONRY)
    g.quad((x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z),MASONRY)
    rng=np.random.default_rng(163826)
    # Match the existing shader's mortar repeat, including its stagger.
    for j in range(int(np.floor(y*9.91)),int(np.ceil(Y*9.91))):
        a,b=max(y,j/9.91),min(Y,(j+1)/9.91)
        shift=.5*(j%2)
        breaks=[x]+[(i-shift)/3.39 for i in range(130,214)
                     if x+.012<(i-shift)/3.39<X-.012]+[X]
        row=rng.choice(4,size=len(breaks)-1,p=(.716,.122,.061,.101))
        first=0
        for k,tone in enumerate(row):
            if k+1<len(row) and tone==row[k+1]:
                continue
            u,U=breaks[first],breaks[k+1]
            col=(MASONRY,'greybrick:#76736d','greybrick:#686763','greybrick:#8d8b86')[tone]
            g.quad((u,a,z),(u,b,z),(U,b,z),(U,a,z),col)
            first=k+1



def _well(g):
    g.begin('J0 | returns and weathering on low brick wall')
    # Previously a 212 mm open slot ran behind the entire north wall, from
    # z=169.078 to the roof mass at 169.29. Close it into the roof itself.
    # The stair ends at 168.706, immediately in front of the brick field.
    _north_wall(g)
    g.box(50.546,1.942,168.974,24.126,.489,1.105,GRANITE)
    g.box(50.537,1.681,168.664,23.139,.063,.138,'#625e55')
    for x in (38.812,62.302):
        g.box(x,-.841,168.936,.542,5.111,.973,GRANITE)
        for j in range(1,5):
            g.box(x,-3.378+1.023*j,168.444,.533,.014,.025,'#858880')
        # Dark stone plinth and shallow upper lip against the terrace.
        if x<40:
            g.box(x,.338,168.929,.569,.226,1.047,'#676a64')
        else:
            g.box(x,-3.254,168.933,.575,.282,1.015,'#706f67')
    for k in range(1,12):
        g.box(38.483+k*24.126/12,1.946,168.414,.014,.469,.018,'#93978f')
    # At the east return the wall steps back twice. Do not close the notch.
    for i,(z,Z) in enumerate(((169.29,177.375),(182.515,190.60))):
        g.box(62.339,-.742,(z+Z)/2,.162,5.319,Z-z+.043,MASONRY)
        start=z+.194 if not i else z-.034
        g.box(62.421,1.933,(start+Z)/2,.477,.477,Z-start+.061,GRANITE)
        for end in ((Z-.18,) if not i else (z+.179,Z-.179)):
            g.box(62.429,-.852,end,.412,5.121,.404,GRANITE)
        for k in (1,2,3):
            g.box(62.663,1.926,z+(Z-z)*k/4,.023,.466,.013,'#91928b')
    # Narrow shadow course below the coping, visible beyond the lower stair.
    g.box(62.414,1.657,173.452,.056,.079,7.276,'#68685f')
    g.box(62.415,1.661,186.553,.063,.081,7.285,'#68685f')
    # Close the top of the low ridge without changing the east walkway.
    g.box(62.337,1.682,169.325,.489,.143,.287,'#989890')


def _walk(s):
    g=s.static
    g.begin('Reader | pale flags and dressed curb')
    x,X,z,Z=48.91,74.53,134.844,138.843
    g.box(61.72,.093,136.915,25.62,.067,4.142,'#9b9c92')
    colors=('#c1bfb4','#c4c2b9','#c4c2b8','#c0bfb6','#c7c5bb','#c4c3b7')
    # Broad flags in the 2018 rear view, with aligned longitudinal joints.
    # Retain the old row axes and keep the lawn level with the original plinth.
    edges=[x]+[49.12+1.17*i for i in range(22)]+[X]
    for j in range(4):
        v=z+(Z-z)*j/4
        V=z+(Z-z)*(j+1)/4
        for i,(u,U) in enumerate(zip(edges,edges[1:])):
            g.box((u+U)/2,.123,(v+V)/2,U-u-.014,.026,V-v-.014,colors[(i*3+j*j+i//5)%6])
            if not j:
                g.box(u+.005,.132,z+.118,.018,.016,.216,'#646a60')
    # The low granite band carries aligned butt joints and a shallow bevel.
    # The previously modelled retaining cap on the court side stays behind it.
    g.box(61.65,.207,138.998,25.782,.193,.31,'#898982')
    for i,(u,U) in enumerate(zip(edges,edges[1:])):
        a=48.759 if not i else u+.0045
        b=74.541 if i==len(edges)-2 else U-.0045
        c='#b0b1a9' if i%4 else '#acafa9'
        g.quad((a,.131,138.832),(a,.29,138.832),(b,.29,138.832),(b,.131,138.832),c)
        g.quad((a,.29,138.832),(a,.305,138.848),(b,.305,138.848),(b,.29,138.832),'#c8c8bd')
        g.flat((a+b)/2,139.003,b-a,.31,.305,'pier:#bfc0b8')
    # A few uneven grass tufts at the base of the sculpture. Keep the tablet,
    # the book, the bench and the original figure clear. No seasonal flowers.
    rng=np.random.default_rng(70813)
    for i in range(178):
        u,v=rng.uniform(-3.26,3.26),rng.uniform(-1.87,3.26)
        if abs(u)<1.111 and abs(v)<.92:
            continue
        s.place('Tuft',68.658+u,.078,131.012+v,rng.random()*2*pi,rng.uniform(.105,.216))



def catalog(byid,add,ref,pose):
    byid['JK203']['limits']+='低采光台的乳色竖面见坐像背面照片，顶盖坡度与高度是估计值。'
    byid['JK205']['limits']+='北侧采光台按俯视图分排，单格高度与颜色参照二号楼北侧。'
    byid['SH-TEACH-COURT']['facade']+='临近石阶的低墙有浅色压顶和竖边，墙上方能看到成排的透光框。'


def build(s):
    if s.key!='shahe':
        return []
    counts=_retire(s)
    _lights(s)
    _well(s.static)
    _walk(s)
    s.notes.append(dict(section='Shahe | low lanterns and paving by the reader',
                        evidence=FILE,retired=counts,lanterns=48,wallId=None,
                        note='保留坐像、石阶和廊下通路。4 个假设机位能照到玻璃，但与实景窗间砖墙不符。'))
    views=[
        ('SH-STUDENT','从坐像旁望向低墙','view',[67.167,1.21,134.717],[72.004,1.302,125.012],25,1.48,'anniversary',
         '从《憧憬》所在的草坪看向教学区，浅色石沿的另一边是台阶。低墙上方露出一排浅青色透光框。'),
        ('SH-TEACH-COURT','低墙尽端的灰砖与压顶','trim',[59.841,.54,168.631],[64.121,-.251,157.173],37,1.38,'reader',
         '台阶旁的灰砖墙有浅色压顶，东边转向临空连廊。透光框的短边与正面在墙角处分开。'),
        ('JK203','西侧采光台的透光框','lantern',[54.897,2.563,172.351],[60.128,4.173,165.795],39,1.38,'anniversary',
         '乳色竖板嵌在深色框架中，能从石墙上方看到。盖顶分缝和边缘高度按地面照片及俯视影像估计。'),
        ('JK205','东侧采光台的四排框格','east',[135.945,2.325,180.652],[121.247,19.011,169.043],55,1.46,'east',
         '四号楼北侧的低采光台有四排框格，中间两排靠得近。排布参考俯视影像，框体的高度和颜色参照西侧采光台。'),
        ('SH-STUDENT','草坪与石板步道','flags',[69.681,.61,134.928],[64.10,3.911,128.91],49,1.39,'reader',
         '从坐像旁走向下沉庭院，草坪尽头是浅色铺路石和一道窄石沿。石板拼接方式参照坐像背面的照片。')
    ]
    return [dict(id=key,title=title,code='refine-obs-fieldsh3-'+code,
                 target=t,eye=e,fov=fov,aspect=aspect,url=SRC[src]['url'],
                 sourceTitle=SRC[src]['title'],description=desc)
            for key,title,code,t,e,fov,aspect,src,desc in views]
