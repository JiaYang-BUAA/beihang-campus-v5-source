"""Shahe teaching precinct. Sun shades, the west arcade and north stair.

All measurements are fitted to the V4 campus grid. These are outside faces,
not information about the use, entrances or availability of rooms.
"""
from collections import Counter
from math import pi
from pathlib import Path
import json
import numpy as np
from refine_sh import _Face
from field_sh import _rail

FILE='evidence/field-sh2.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
BRICK='greybrick:#807972'
STONE='lining:#c5c6c2'
LEVEL=(4.79,8.69,12.59,16.49,20.39)
FACE=.224
KIND='Teaching shades | twin casement'
NARROW='Teaching arcade | narrow lights'


def _grid_mask(lo,hi):
    total=np.zeros(len(lo),bool)
    for x,X,z,sign in [(37.03,71.08,198.49,-1),(105.85,148.58,296.97,1)]:
        dmin,dmax=(lo[:,2]-z,hi[:,2]-z) if sign>0 else (z-hi[:,2],z-lo[:,2])
        face=((lo[:,0]>=x-.015)&(hi[:,0]<X+.012)&(lo[:,1]>.40)&(hi[:,1]<21.04)&
              (dmin>-.091)&(dmax<.963)&((np.abs(dmax)>.0025)|((abs(hi[:,0]-lo[:,0]-7.77)<.005)&(abs(hi[:,1]-lo[:,1]-.132)<.004))))
        # Horizontal hairlines extend the full width. The gallery covers the last 9 metres.
        mortar=((lo[:,0]>x-.001)&(hi[:,0]<x+43.05)&(hi[:,0]-lo[:,0]>42.69)&
                (abs(dmin-.01)<.0001)&(abs(dmax-.01)<.0001)&(hi[:,1]-lo[:,1]<.017))
        caps=((lo[:,0]>=x-.015)&(hi[:,0]<X+.012)&(lo[:,1]>21.1)&(hi[:,1]<21.67)&
              (abs(dmin-.025)<.0001)&(abs(dmax-.025)<.0001))
        total|=face|mortar|caps
    return total


def _gallery_mask(lo,hi):
    side=((lo[:,0]>71.17)&(hi[:,0]<71.255)&(lo[:,2]>155.93)&(hi[:,2]<198.49)&
             (lo[:,1]>4.962)&(hi[:,1]<20.03)&(hi[:,0]-lo[:,0]<.0003)&
             ((hi[:,0]<71.224)|(abs(hi[:,0]-71.242)<.0003))&
             ((hi[:,2]-lo[:,2]<1.1)|(abs(hi[:,2]-lo[:,2]-42.33)<.001)))
    side |= ((abs(lo[:,0]-71.231)<.0002)&(abs(hi[:,0]-71.231)<.0002)&
                (lo[:,2]>155.93)&(hi[:,2]<155.965)&(lo[:,1]>4.808)&(hi[:,1]<20.265))
    west=((lo[:,0]>80.05)&(hi[:,0]<80.076)&(lo[:,2]>129.90)&(hi[:,2]<167.69)&
             (lo[:,1]>.786)&(hi[:,1]<21.69)&(hi[:,0]-lo[:,0]<.0003))
    rails=((lo[:,2]>188.271)&(hi[:,2]<188.405)&(lo[:,0]>79.7)&(hi[:,0]<106.9)&
              (lo[:,1]>4.75)&(hi[:,1]<16.47))
    return side,west,rails


PROJECTIONS=((80.08,94.64,129.97),(106.93,121.79,130.46),(133.89,148.57,130.91))
RETURNS=(97.65,125.22)


def _north_mask(lo,hi):
    # Two intermediate piers have lower coping than the three main bays.
    # The V4 upright brick strokes run 20 cm above their roof.
    stack=np.zeros(len(lo),bool)
    for x in RETURNS:
        stack |= ((lo[:,0]>=x-.001)&(hi[:,0]<x+6.088)&(lo[:,2]>137.779)&
                  (hi[:,2]<137.87-.003)&(hi[:,2]-lo[:,2]<.0001))
    brick=np.zeros(len(lo),bool)
    bars=np.zeros(len(lo),bool)
    for x,X,z in PROJECTIONS:
        face=((lo[:,0]>x-.011)&(hi[:,0]<X+.011)&(hi[:,2]-lo[:,2]<.0001))
        d=z-lo[:,2]
        brick |= (face&((abs(d-.766)<.0002)|(abs(d-.357)<.0002)|
                        (abs(d-.5125)<.0002)|(abs(d-.511)<.0002)))
        bars |= (face&(abs(d-.096)<.0002)&(abs(hi[:,1]-lo[:,1]-2.84)<.0002)&
                 (abs(hi[:,0]-lo[:,0]-.056)<.0002))
    return stack,brick,bars


def _north(s):
    g=s.static
    g.begin('J3 | narrow window stacks between the projecting bays')
    for x in RETURNS:
        f=_Face(g,x+6.06,137.87,'north')
        for j,y in enumerate((.61,)+LEVEL[:-1]):
            apertures=[]
            for u in (1.32,3.,4.68):
                if j:
                    s.place(NARROW,x+6.06-u,y+.991,137.87,angle=pi)
                    apertures.append((u,.748,y+.991,2.146))
                else:
                    _opening(f,u,1.111,.763,3.078,False)
                    apertures.append((u,.763,1.111,3.078))
            _wall(f,0,6.06,y,LEVEL[j],apertures)
        _field(f,0,6.06,.17,.61,'greybrick:#756c64')
        _field(f,0,6.06,20.39,21.365)
        for u in (0,6.06):
            _return(f,u,u,.17,21.365,0,FACE,BRICK)
        f.block(3.03,21.373,.135,6.103,.148,.337,'#96968f')
    g.begin('J3 | paired windows below the north frames')
    for x,X,z in PROJECTIONS:
        f=_Face(g,X,z,'north')
        width=X-x
        w=width*.385
        for y in LEVEL[:-1]:
            for u in (width*.282,width*.718):
                # The daylight band in the photograph has a thin pane above
                # and below a taller opening. Preserve the existing six lights.
                for k in range(1,6):
                    v=u+(k/6-.5)*w
                    f.block(v,y+2.031,.115,.066,2.819,.105,'#516064')
                    f.pane(v,y+2.03,.18,.031,2.811,'#778689')
                for v in (y+.662,y+3.392):
                    f.block(u,v,.131,w-.093,.071,.123,'#536061')
                for k in (1,4):
                    v=u+((k+.5)/6-.5)*w
                    f.pane(v,y+1.165,.118,.204,.023,'#9da6a1')
        for u in (.202,width-.202):
            for y in LEVEL:
                f.pane(u,y,.989,.416,.02,'#969993')
            # Narrow stone joint where the top return meets the vertical face.
            f.pane(u,21.214,.949,.411,.019,'#93978f')
        for i in range(1,8):
            f.pane(i*width/8,21.396,.947,.018,.373,'#9e9e99')



def _retire(s):
    counts=Counter()
    s.static.begin('J3 | north brick spandrels')
    def old(mat,t,lo,hi,mid):
        screen=_grid_mask(lo,hi)
        side,west,rails=_gallery_mask(lo,hi)
        stack,brick,bars=_north_mask(lo,hi)
        if brick.any():
            # Sill and spandrel faces originally overlapped by 83 mm with
            # just 1.5 mm depth separation. Trim the concealed part flush.
            part=t[brick].copy()
            y=part[:,:,1]
            sill=abs(np.ptp(y,axis=1)-.234)<.0001
            y[sill]=np.maximum(y[sill],y[sill].min(axis=1,keepdims=True)+.083)
            s.static.raw(part.reshape(-1,3),np.arange(len(part)*3).reshape(-1,3),BRICK)
        for name,mask in (('screen',screen),('side',side),('west',west),('rails',rails),
                          ('stack',stack),('brick',brick),('bars',bars)):
            counts[name]+=int(mask.sum())
        return screen|side|west|rails|stack|brick|bars
    s.edit({53,54},old,'sh-teaching-screens-side-and-north-stair')
    assert counts==dict(screen=11870,side=2180,west=966,rails=828,stack=1280,brick=90,bars=336),counts
    return dict(counts)


def _field(f,a,b,y,Y,tone=BRICK,d=FACE):
    if b-a>.0001 and Y-y>.0001:
        f.pane((a+b)/2,(y+Y)/2,d,b-a,Y-y,tone)


def _return(f,u,U,y,Y,d,D,tone):
    f.g.quad(f.p(u,y,d),f.p(U,Y,d),f.p(U,Y,D),f.p(u,y,D),tone)


def _opening(f,u,y,w,h,double=True):
    # Keep the dark glazed plane at the back of an open, four-sided reveal.
    # The brick heads have an upright bond unlike the long horizontal wall.
    a,b=u-w*.5,u+w*.5
    Y=y+h
    _return(f,a,a,y,Y,.043,FACE,'greybrick:#655e57')
    _return(f,b,b,y,Y,.043,FACE,'greybrick:#6b655d')
    _return(f,a,b,y,y,.043,FACE,'#736b62')
    _return(f,a,b,Y,Y,.043,FACE,'#524e49')
    f.pane(u,(y+Y)/2,.044,w,h,'#233039')
    f.pane(u,(y+Y)/2,.056,w-.094,h-.086,'pane:#546976')
    if double:
        f.block(u-.019,(y+Y)/2,.089,.073,h-.05,.076,'#444e54')
        f.pane(u-.033,(y+Y)/2,.135,.024,h-.062,'#737d7a')
    line=y+h*.713
    f.block(u,line,.099,w-.044,.083,.088,'#38434b')
    f.pane(u,line+.024,.156,w-.049,.012,'#889290')
    for sign in (-1,1):
        f.block(u+sign*(w/2-.031),(y+Y)/2,.097,.05,h-.034,.069,'#38444a')
        if double:
            for height in (.241,h-.219):
                f.block(u+sign*(w/2-.065),y+height,.113,.041,.118,.031,'#6a7473')
    for v in (Y-.026,y+.026):
        f.block(u,v,.087,w-.089,.05,.063,'#3d494d')
    count=round(w/.112)
    for up,H in ((True,.259),(False,.175)):
        field=Y if up else y-H
        f.pane(u,field+H/2,FACE+.008,w,H,'#594f47')
        for k in range(count):
            v=a+(k+.5)*w/count
            f.pane(v,field+H/2,FACE+.017,w/count-.012,H-.013,
                   ('#817668','#7e766d','#776e64','#867a6f')[(k*3+k//3)%4])
    f.block(u,y-.003,.133,w+.018,.024,.203,'#686562')


def _wall(f,a,b,y,Y,bays):
    # bays are the centre, width, sill and height of non-overlapping apertures
    # for one row. Retain the V4 mass behind them and add no opaque window caps.
    cursor=a
    for u,w,v,h in sorted(bays):
        assert u-w*.5>=cursor-.0001 and v>=y and v+h<=Y+.0001
        _field(f,cursor,u-w*.5,y,Y)
        _field(f,u-w*.5,u+w*.5,y,v)
        _field(f,u-w*.5,u+w*.5,v+h,Y)
        cursor=u+w*.5
    assert cursor<=b+.0001
    _field(f,cursor,b,y,Y)


def _base(f,a,b):
    # J2: the old picture shows continuous glass with broader white supports.
    # The lower transoms and equivalent J5 bays follow the old model.
    stride=(b-a)/3
    for k in range(3):
        u=a+stride*(k+.5)
        f.pane(u,2.764,.047,stride,3.562,'pane:#495e67')
        for j in range(1,6):
            f.block(a+stride*(k+j/6),2.761,.118,.073,3.551,.138,'#647174')
        for y in (1.789,3.744):
            f.block(u,y,.107,stride-.35,.068,.071,'#596567')
        f.block(u,4.535,.295,stride-.339,.312,.491,'#716b65')
        f.block(u,.969,.286,stride-.345,.184,.435,'#a7a194')
        f.pane(u,4.375,.476,stride-.387,.044,'#453c39')
    for i in range(4):
        f.block(a+stride*i,2.671,.234,.433,4.212,.561,STONE)


def _fins(f,a,b,pitch):
    # Interlock the shading grid at its intersections. No shared front planes.
    for i in range(10):
        u=a+pitch*i
        f.block(u,12.59,.565,.142,15.742,.898,'#d0cfca')
        f.pane(u,12.59,1.028,.142,15.739,'#e1e1db')
        for v in LEVEL:
            f.pane(u,v+.021,1.038,.141,.016,'#a6a69f')
    for v in LEVEL:
        for k in range(9):
            u=a+pitch*(k+.5)
            for side in (-1,1):
                _return(f,u-(pitch-.142)/2,u+(pitch-.142)/2,v+.068*side,
                        v+.068*side,FACE,1.028,'#cccac4')
            f.pane(u,v,1.028,pitch-.142,.136,'#deded9')
            # Subtle recessed shadow directly beneath each blade.
            f.pane(u,v-.116,FACE+.015,pitch-.143,.093,'#665f58')


def _shades(s):
    g=s.static
    s.kit(KIND,lambda t:_opening(_Face(t,0,0,'south'),0,0,1.374,2.486))
    # J2: register nine cells between the outer edge and the west arcade.
    # The single unshaded stack at the far right was missing from the model.
    # J5: keep the other end wing and last unshaded stack from the existing map.
    for second in (True,False):
        if second:
            x,X,z,sign=37.03,71.053,198.49,-1
            a,pitch=-64.941,2.49
            narrow=(-69.956,-67.924,-66.073,-38.627)
            extra=()
        else:
            x,X,z,sign=105.85,148.58,296.97,1
            a,pitch=121.18,2.71
            narrow=(115.291,117.601,119.911,147.103)
            extra=(106.90,109.545,112.19)
        b=a+9*pitch
        left,right=sorted((x*sign,X*sign))
        f=_Face(g,0,z,'north' if second else 'south')
        g.begin(('J2 north' if second else 'J5 south')+' | recessed brick grid')
        for j,y in enumerate((.67,)+LEVEL[:-1]):
            bays=[]
            if j:
                for k in range(9):
                    u=a+pitch*(k+.5)
                    s.place(KIND,sign*u,y+.766,z,angle=pi if second else 0)
                    bays.append((u,1.374,y+.766,2.486))
            else:
                _base(f,a,b)
                bays.append(((a+b)/2,b-a,.911,3.541))
            for k,u in enumerate(narrow+extra):
                w=(.937 if k<3 else 1.132)
                h=2.223 if j else 2.805
                v=y+(.915 if j else .532)
                _opening(f,u,v,w,h,False)
                bays.append((u,w,v,h))
            _wall(f,left,right,y,LEVEL[j],bays)
        _field(f,left,right,20.39,21.245)
        _field(f,left,right,.17,.67,'greybrick:#736e67')
        for u in (left,right):
            _return(f,u,u,.17,21.245,0,FACE,BRICK)
        _fins(f,a,b,pitch)
        if not second:
            f.pane(113.41,10.773,.24,.055,20.717,'#5b5550')
            for v in LEVEL[:-1]:
                # Header course on the unshaded masonry continues behind the fins.
                f.pane((left+right)/2,v+.187,.232,right-left-.024,.188,'#71695f')
                for side in (-1,1):
                    f.pane((left+right)/2,v+.187+side*.098,.238,right-left-.027,.018,'#93897c')



def _arcade(s):
    g=s.static
    g.begin('J3 and J2 | brick arcade over the west court')
    s.kit(NARROW,lambda t:_opening(_Face(t,0,0,'south'),0,0,.748,2.146,False))
    f=_Face(g,71.26,0,'west')
    # Leave the original four structural slabs where they are. Their exposed
    # brick face is continuous over the heads and sills in the rear-view photo.
    for j,y in enumerate(LEVEL[:-1]):
        row=[]
        for k in range(20):
            z=157.165+2.106*k
            s.place(NARROW,71.26,y+.974,z,angle=pi/2)
            row.append((z,.748,y+.974,2.146))
        _wall(f,155.96,198.274,y,LEVEL[j+1],row)
    _field(f,155.96,198.274,4.26,4.79)
    _return(f,155.96,155.96,4.26,20.39,.011,FACE,BRICK)
    _return(f,198.274,198.274,4.26,20.39,.011,FACE,BRICK)
    _return(f,155.96,198.274,4.26,4.26,.011,FACE,'#a9a599')
    _return(f,155.96,198.274,20.39,20.39,-.073,FACE,'#aaa99e')
    f.block(177.125,4.239,.094,42.296,.083,.265,'#a6a499')
    # The narrow brick return by the open landings terminates short of the glass.
    front=_Face(g,0,155.96,'north')
    _field(front,-71.981,-71.037,4.746,20.39,BRICK,.045)
    _return(front,-71.037,-71.037,4.746,20.39,0,.045,BRICK)
    for y in LEVEL:
        front.block(-73.788,y-.178,.127,3.616,.396,.129,STONE)
        front.pane(-73.788,y-.369,.198,3.611,.028,'#a29e94')
    # On the left of the archive picture a contrasting stone return stands
    # in front of the brickwork. Its location follows the old wall joint.
    f=_Face(g,80.08,0,'west')
    _field(f,129.97,167.65,.17,21.292,BRICK,.058)
    for edge in (129.97,167.65):
        _return(f,edge,edge,.218 if edge>160 else .17,21.292,0,.058,BRICK)
    f.block(140.293,10.847,.54,.368,21.302,1.111,STONE)
    f.pane(140.293,10.778,1.102,.359,21.088,'lining:#a9aaa6')
    for k in range(13):
        g.box(79.549,1.892+k*1.54,140.097,1.102,.016,.018,'#989991')
    # Shadow joint and stone bands around the transparent corner. Existing
    # mobile sashes, door and rails in observed_term and entry_sh are retained.
    for x,z,w,side in [(75.92,151.195,9.49,'west'),(78.005,146.45,4.17,'north')]:
        f=_Face(g,x,z,side)
        f.block(0,4.528 if side=='north' else 4.519,.023,w-.075,.159,.196,'#c6c5bb')
        f.block(0,4.648 if side=='north' else 4.642,.054,w-.06,.063,.196,'#4d676b')
        for y in LEVEL[:-1]:
            f.pane(0,y+.184,.079,w-.101,.316,'pane:#355567')
            f.pane(0,y+3.483,.068,w-.106,.629,'pane:#416373')
        for k in range(1,(6 if side=='west' else 3)):
            u=k*w/(6 if side=='west' else 3)-w/2
            f.pane(u,12.587,.179,.039,15.57,'#849596')
    for z in (146.86,155.39):
        g.box(76.24,4.357,z,.652,.144,.655,'#c2c4bc')
    for z in (149.483,153.377):
        g.box(77.129,4.397,z,.362,.07,.363,'#a1a39b')
        g.box(77.129,4.352,z,.241,.052,.241,'#d0d0bc')


def _stair(g):
    # The rear guard crossed the stair at all three regular floors. As in
    # Boyuan only the landing and interrupted railing are rebuilt. The offset
    # is different here and the east pier limits the available width.
    g.begin('J3 | northern gallery and landing connections')
    for j,y in enumerate(LEVEL[:4]):
        x,X=96.25,97.927
        z,Z=187.31,188.19
        top=y+.131 if j==3 else y-.0065
        g.quad((x,y+.006,z),(x,top,Z),(X,top,Z),(X,y+.006,z),'#767f7e')
        g.quad((x,y-.164,z),(X,y-.164,z),(X,top-.17,Z),(x,top-.17,Z),'#495858')
        for edge,rail in ((x,96.302),(X,97.827)):
            g.quad((edge,y-.164,z),(edge,y+.006,z),(edge,top,Z),(edge,top-.17,Z),'#666e6c')
            g.box(rail,(y+top)/2+.464,187.726,.057,.984,.057,'#465358')
            for dy in (.466,.743,.995):
                g.beam((rail,y+dy,z-.093),(rail,top+dy,Z+.163),.052,.046,'#465358')
        if j<3:
            _rail(g,79.73,96.324,188.336,y)
            _rail(g,97.814,106.77,188.336,y)
    # Turn down the pale cladding at the exposed lower ends of the two tall
    # piers. The night view also shows the narrow edge strips of each slab.
    # Original southern face runs from x = 106.87 towards the west.
    for x in (88.91,97.85):
        g.box(x,1.935,192.807,.637,3.426,.039,STONE)
        for j in range(4):
            g.box(x,LEVEL[j]-2.034,192.806,.647,.029,.044,'#909287')
    for y in LEVEL[:4]:
        for x,X in ((79.714,88.561),(89.259,97.501),(98.199,106.786)):
            g.box((x+X)/2,y-.169,192.702,X-x,.118,.042,'#bbbcb3')
            g.box((x+X)/2,y-.682,192.766,X-x,.056,.047,'#9c9f98')


def catalog(byid,add,ref,pose):
    byid['JK203']['limits']+='二号楼北面九格遮阳框和两端竖窗按坐像背景校正，西端边距为照片估计。'
    byid['JK204']['limits']+='北面窗带的竖梃间距按旧模型和夜景估计。钢梯接台按北院连廊位置补齐，接台尺寸和栏杆分段没有实测资料。'
    byid['JK206']['limits']+='五号楼的九格立面依据近照，照片没有注明朝向，沿用现有南墙定位。'


def build(s):
    if s.key!='shahe':
        return []
    counts=_retire(s)
    _shades(s)
    _arcade(s)
    _stair(s.static)
    _north(s)
    s.notes.append(dict(section='Shahe | teaching screens, arcade and northern stair',
                        evidence=FILE,retired=counts,screenWindows=72,arcadeWindows=80,
                        landings=4,note='九格遮阳框与边窗保留周围主体，北院接台尺寸从模型反推。'))
    rows=[
        ('JK203','二号楼北面九格与西端竖窗','j2-west',[53.78,10.723,198.1],[57.41,5.48,167.51],43,1.48,'early',
         '九列浅色遮阳框止于西侧砖墙，墙边另有一列竖窗。相对位置按坐像背后的立面估计。'),
        ('JK206','五号楼外挑的白色遮阳格','j5-grid',[132.34,14.07,297.254],[119.102,8.116,312.34],41,1.42,'shade',
         '白色横板和竖片挑出灰砖墙，格内窄窗上方能看到竖排的砖。照片未标注朝向，沿用模型南墙。'),
        ('JK206','五号楼的窗洞与砖过梁','j5-light',[138.872,13.79,297.179],[135.922,12.661,301.014],52,1.35,'shade',
         '透过外层遮阳框可以看到内收的窗框、上亮子和窗台。竖砖排布和窗洞进深按近照估计。'),
        ('JK204','玻璃角厅与临空连廊','j3-west',[76.947,6.28,156.17],[67.531,2.155,140.071],51,1.36,'reader',
         '三号楼西侧的转角玻璃厅旁，浅色楼板在临空端外露。与二号楼相连的砖廊从下沉庭院上方经过。'),
        ('JK204','三号楼北侧的成对长窗','j3-north',[113.842,11.41,130.54],[122.783,10.758,108.636],46,1.48,'north',
         '三组凸出立面各有两列宽窗，中间由灰砖墩分开。凹进的两段墙各有三列小竖窗。'),
        ('JK204','北院折返梯的接台','j3-landing',[97.242,5.601,187.745],[99.694,7.65,184.294],56,1.36,'night',
         '钢梯藏在北院连廊背后。两根通柱和折返梯依据夜景，接台与栏杆位置按模型楼板估计。'),
        ('JK205','从四号楼西侧看北院','j4-court',[93.179,9.21,192.531],[93.454,7.12,209.48],54,1.42,'night',
         '中庭尽头的两根浅色通柱跨过四道楼板，横栏后面是折返钢梯。夜景拍摄方向按连廊和院墙推定。')
    ]
    return [dict(id=key,title=title,code='refine-obs-fieldsh2-'+code,
                 target=t,eye=e,fov=fov,aspect=aspect,url=SRC[src]['url'],
                 sourceTitle=SRC[src]['title'],description=desc)
            for key,title,code,t,e,fov,aspect,src,desc in rows]
