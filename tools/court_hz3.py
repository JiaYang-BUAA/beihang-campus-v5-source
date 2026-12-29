"""C9 from the north forecourt. The site sign says 医务中心.
Openings and landings are represented to the extent visible outdoors.
"""
from collections import Counter
from math import sin
import numpy as np
from sitekit import Geometry, ROOT, read, rect
from second_hz import _Face, _doors, _tilt
from observed_forum import _approach, _bank
from entry_hz import _medical

FILE='evidence/court-hz3.json'
SRC=read(ROOT/FILE)['sources']['gallery']
W,C,E=29.61,50.14,70.67
FRONT=-209.36
TW,TE=44.22,56.12
DECK,LOW=1.206,.27
SILVER='#bdc7ca'
STONE='#bcc5c9'
WHITE='#e1e4df'
ALLOY='steel:#b9c0bf'
DARK='#566774'
BLUE='#245386'

def _choose(m,v,lo,hi,mid):
    x,y,z=lo.T;X,Y,Z=hi.T
    front=(x>20.3)&(X<80.21)&(z>-185.7)&(Z<-183.61)&(Y<33)
    east=(x>70.65)&(X<79.55)&(z>-205.02)&(Z<-184.05)&(y>.169)&(Y<7.81)
    portal=(x>45.14)&(X<55.15)&(z>-185.38)&(Z<-184.14)&(y>1.16)&(Y<5.71)
    if m in (6,14,22):
        return portal
    if m==8:
        return east|portal|(front&(y>7.55)&(Y<7.85))
    if m in (17,18):
        return east
    if m==20:
        return (x>20.55)&(X<79.73)&(z>-207.62)&(Z<-183.78)&(Y<1.17)
    if m==70:
        # New glazing belt between two-storey front and high screen.
        fin=(z>-185.08)&(Z<-184.19)&(X-x<.215)&(y>9.60)&(Y<32.39)&((abs(y-9.63)<.002)|(abs(Y-32.37)<.002))
        oldrail=(z>-185.07)&(Z<-183.765)&(x>20.44)&(X<79.84)&(y>9.67)&(Y<30.39)&(Y-y<.15)&((abs(x-20.45)<.002)|(abs(X-79.83)<.002))
        oldcap=((x>20.35)&(X<79.93)&(y>9.32)&(Y<9.67)&((abs(x-20.36)<.002)|(abs(X-79.92)<.002)))
        return front&((Y<9.43)|fin|oldrail|oldcap)
    if m==72:
        return front&(y>9.62)&(Y<32.39)&((abs(y-9.63)<.002)|(abs(Y-32.37)<.002))


def _retire(s):
    expected={6:12,8:183,14:48,17:2,18:4,20:72,22:108,70:1128,72:516}
    start=len(s.strip)
    s.edit(set(expected),_choose,'Hangzhou | C9 north entry, podium, old glazing supports and front stair')
    counts={r['mat']:r['removed'] for r in s.strip[start:]}
    if counts!=expected:
        raise ValueError(('C9 entry changed',counts))
    # Select exact former door frames, tile bands and short placeholder
    # ramp. The flower boxes along the central stair were already renewed.
    g=s.static
    temp=Geometry(s.key)
    _medical(temp)
    removal=Counter((c,t.tobytes()) for c,rows in temp.parts.items()
                    for t in rows if t[:,:,0].min()>25.)
    prev=sum(len(t)for rows in temp.parts.values()for t in rows if t[:,:,0].min()>25.)
    side=Geometry(s.key)
    _approach(side)
    keep=0
    for c,rows in side.parts.items():
        for t in rows:
            x,y,z=t.min((0,1))
            X,Y,Z=t.max((0,1))
            if x>29.6 and X<34.01 and z>-219.83 and Z<-205.16:
                removal[(c,t.tobytes())]+=1
                keep+=len(t)
    if keep!=26:
        raise ValueError(('Unexpected C9 landing',keep))
    # Replace only the eastern bank of the central stair. Retain the
    # neighbouring flower boxes, moving stair and glass parapet.
    bank=Geometry(s.key)
    _bank(bank,1)
    for c,rows in bank.parts.items():
        col='lawn:#729044' if c=='#769343' else c
        for t in rows:
            removal[(col,t.tobytes())]+=1
            keep+=len(t)
    for c in {c for c,_ in removal}:
        rem=[]
        for t in g.parts[c]:
            k=c,t.tobytes()
            if removal[k]:
                removal[k]-=1
            else:
                rem.append(t)
        if rem:
            g.parts[c]=rem
        else:
            g.parts.pop(c,None)
    if sum(removal.values()):
        raise ValueError(('Unexpected C9 geometry',sum(removal.values())))
    if g.stats.pop('hz-C9')!=prev:
        raise ValueError('Unmatched C9 detail')
    g.stats['hz-forum-north-stairs']-=keep
    return {**{str(k):v for k,v in counts.items()},'previousC9':prev,'previousLanding':keep}


def _lower(g):
    """A separate narrow pair stands to the west of the main glass doors."""
    f=_Face(g,0,-186.065,-1)
    # Light, deep reveals either side of both openings, with a real setback
    # to the transoms, outside handles and blue bands on the doors.
    openings=[(41.616,1.626,2),(C,5.544,6)]
    for u,w,n in openings:
        f.pane(u,2.815,-.438,w+.208,3.211,'#344851')
        _doors(f,u,DECK,-.223,w,2.647,n)
        for side in (-1,1):
            a=u+side*(w/2+.046)
            f.box(a,2.796,-.096,.071,3.167,.27,SILVER)
            f.box(a,2.786,.086,.067,3.146,.163,'#d7dcda')
        f.box(u,3.895,-.124,w+.053,.11,.178,SILVER)
        f.pane(u,4.147,-.244,w-.007,.416,'#4b666f')
        for a in np.linspace(u-w/2,u+w/2,n+1):
            f.box(a,4.151,-.135,.05,.473,.139,'#acbdbd')
        f.box(u,1.25,-.055,w+.227,.091,.522,'#869395')
    # Glazing continues between the openings. Deep vertical lips are
    # visible along the reflected glass. Exclude any interior detail.
    groups=[(W,40.67,8),(42.557,47.234,3),(53.046,E,14)]
    for a,b,n in groups:
        step=(b-a)/n
        for j in range(n):
            x=a+(j+.5)*step
            f.pane(x,2.802,.033,step-.027,3.205,
                   ('#486a70','#4d7074','#5b797c','#3f6165')[j%4])
            f.box(x,1.257,.086,step-.057,.086,.186,'#a5b6bb')
            f.pane(x-.242*step,2.81,.047,step*.096,3.123,'#618185')
            if n==3:
                f.pane(x,2.293,.076,step-.064,.107,BLUE)
            if (n==14 and j in (8,9,11,12)) or (n==8 and j==4):
                for k in range(15):
                    f.pane(x,1.384+k*.193,.056,step-.107,.033,'#617c7f')
        for x in np.linspace(a,b,n+1):
            f.box(x,2.803,.128,.061,3.228,.158,'#a5b5b9')
    # Two-layer canopy. The deeper blue glass field above the ledge is
    # interrupted by five clearly visible outward tilted lights.
    n=29
    pitch=(E-W)/n
    for i in range(n):
        x=W+(i+.5)*pitch
        f.pane(x,6.395,-.092,pitch-.006,3.862,
               ('#52717b','#526571','#627e88','#587179')[i%4])
        f.pane(x,4.978,-.073,pitch-.055,.761,'#46645b')
        for y in (4.604,8.182):
            f.box(x,y,-.046,pitch-.011,.075,.111,'#9caeb5')
        if i in (6,10,13,16,22):
            f.box(x,6.819,-.032,pitch-.127,.062,.106,DARK)
            f.box(x,5.622,-.032,pitch-.127,.064,.106,DARK)
            _tilt(f,x,6.222,.021,pitch-.171,1.161,.525)
        elif i in (1,7,18,19,25):
            for y in (5.742,6.979):
                f.box(x,y,-.036,pitch-.054,.053,.096,DARK)
        g.flat(x,-187.654,pitch-.026,2.965,4.501,
               ('#c4c8be','#cfd1c7','#c8cbc0')[i%3])
        g.flat(x,-187.625,pitch-.013,2.969,4.347,'#9eabad')
    for i,x in enumerate(np.linspace(W,E,n+1)):
        f.box(x,6.388,.022,.064,3.834,.158,SILVER)
        g.box(x,4.324,-187.639,.045,.088,2.906,'#b5c0c0')
    g.box(C,4.421,-187.605,E-W+.034,.138,3.218,'#bacacb')
    g.box(C,4.42,-189.193,E-W+.048,.171,.103,'#cbd2d2')
    f.box(C,8.725,-.234,E-W+.048,.94,.662,'#e0e1dc')
    for u in np.linspace(W,E,15)[1:-1]:
        f.box(u,8.714,.102,.019,.883,.026,'#b8c3c5')
    g.box(C,9.111,-185.014,E-W-.013,.192,2.267,'#b5bdbd')
    # Chinese inscription and the lower English line. Do not guess the
    # remaining small text which the available frame does not resolve.
    f.text('医务中心',C,5.802,3.038,3.694,.786,ink='#e7e6da')
    f.text('MEDICAL CENTER',C,4.822,3.038,4.076,.372,ink='#e0dfd8')
    for y,w in ((4.727,4.139),(4.939,4.133),(5.561,3.638),(6.021,3.594)):
        f.box(C,y,2.94,w,.033,.115,DARK)
    for u in (C-1.367,C,C+1.367):
        f.box(u,5.321,2.887,.05,1.606,.081,ALLOY)
        g.beam(f.point(u,4.504,1.476),f.point(u,5.685,2.881),.038,.034,ALLOY)
        f.box(u,4.513,1.539,.203,.039,.43,'#93a0a4')
    return n


def _upper(g):
    """Restore the glazed setback below the white screen. The two end
    bays follow the retained solid cheeks; the roof datum stays unchanged."""
    g.begin('hz-C9-glass-setback-and-fins')
    f=_Face(g,0,-183.79,-1)
    a,b=20.57,79.71
    pitch=(b-a)/42
    # Continuous third glazed strip above the two storey entrance.
    for j in range(42):
        x=a+pitch*(j+.5)
        f.pane(x,11.38,.628,pitch-.012,4.348,('#54717c','#526776','#567787','#5c727b')[j%4])
        f.pane(x,9.547,.652,pitch-.045,.568,'#456368')
        f.pane(x-pitch*.389,11.691,.669,.089,3.684,'#728890')
        f.box(x,9.271,.729,pitch-.009,.094,.232,'#a1b0b3')
        f.box(x,13.462,.697,pitch-.036,.104,.175,'#71828b')
    for x in np.linspace(a,b,43):
        f.box(x,11.375,.712,.056,4.316,.153,'#a2b3b5')
    for x in (a+.039,b-.039):
        f.box(x,11.38,.393,.079,4.379,.775,'#879da1')
    f.box(C,13.647,.887,b-a+.197,.218,1.644,'#d2d9d9')
    # Visible changes of spacing and finish at the warm stone end and
    # the closely bunched outer bays. Preserve the source glazing behind.
    levels=(13.766,17.844,21.902,25.965,30.265,32.313)
    for j in range(42):
        x=a+pitch*(j+.5)
        warm=j<=5 or j>=39
        if warm:
            f.pane(x,23.041,.657,pitch-.023,18.551,'#ceb595')
        else:
            f.pane(x,23.041,.637,pitch-.031,18.562,'#5c7b8d')
        if j<6:
            f.pane(x,23.024,.672,.463,18.564,'#4b636e')
        for k,(y,Y) in enumerate(zip(levels,levels[1:])):
            if j in (8,11,14,17,20,23,26,29,32,35) and k in (1,2) and (j+k)%2:
                f.box(x,(y+Y)/2-.333,.67,.568,.043,.089,DARK)
                _tilt(f,x,(y+Y)/2-.814,.694,.531,.963,.704)
            if j<6 or j>=39:
                for h in np.arange(y+.639,Y-.061,.646):
                    f.pane(x,h,.683,pitch-.022,.019,'#ab9273')
    for j,x in enumerate(np.linspace(a,b,43)):
        width=.211 if j<7 else .792 if j<11 or j>37 else .586
        for k,(y,Y) in enumerate(zip(levels,levels[1:])):
            h=Y-y
            f.box(x,(y+Y)/2,.992,.134,h-.033,.854,'#9fadb0')
            f.box(x,(y+Y)/2,1.426,width,h-.095,.138,
                  ('#d5dfe3','#dee5e6','#d4dcde','#d9e4e6','#d3d9d8')[k])
            f.box(x-.5*width+.041,(y+Y)/2,1.314,.067,h-.12,.135,'#aebbc2')
    for y in levels[1:-1]:
        f.box(C,y,.929,b-a+.084,.087,1.079,'#b6c0c6')
    f.box(C,32.334,1.191,b-a+.112,.068,.692,'#b9c2c2')
    return 43


def _grille(f,u,y,w,h):
    """Cut visual depth into an exterior side screen. Blades slope outward."""
    f.pane(u,y,.019,w,h,'#303f49')
    for a in (u-w/2,u+w/2):
        f.box(a,y,.049,.055,h+.078,.101,SILVER)
    n=round(h/.118)
    for i in range(n):
        q=y-h/2+(i+.5)*h/n
        a,b=u-w/2+.028,u+w/2-.028
        f.g.quad(f.point(a,q+.041,.038),f.point(b,q+.041,.038),
                 f.point(b,q-.036,.122),f.point(a,q-.036,.122),'#a9b2b5')
        f.box(u,q-.037,.119,w-.052,.03,.023,'#d8d7d1')
    return n


def _cheek(g,x,z,Z,y,Y,w=.226,base=.146):
    """Retaining wall and coping with vertical joints clipped to the grade."""
    for d in (-1,1):
        u=x+d*w/2
        g.quad((u,base,z),(u,y,z),(u,Y,Z),(u,base,Z),STONE)
        for t in np.arange(z+1.37,Z-.061,1.37):
            h=y+(t-z)*(Y-y)/(Z-z)
            q=u+.008*d
            g.quad((q,base,t),(q,h-.032,t),(q,h-.026,t+.015),(q,base,t+.015),'#9da8b0')
        for t in np.arange(base+.689,Y-.014,.689):
            k=z if t<y else z+(Z-z)*(t-y)/(Y-y)
            q=u+.012*d
            g.quad((q,t,k),(q,t+.014,k),(q,t+.014,Z),(q,t,Z),'#919ca2')
    g.quad((x-w/2,y,z),(x+w/2,y,z),(x+w/2,Y,Z),(x-w/2,Y,Z),WHITE)
    for t,h in ((z,y),(Z,Y)):
        g.quad((x-w/2,base,t),(x-w/2,h,t),(x+w/2,h,t),(x+w/2,base,t),STONE)


def _banks(g):
    g.begin('hz-C9-pitched-gardens')
    for a,b,z,y in [(20.74,W,-221.161,.492),(E,79.54,FRONT+.021,1.435)]:
        Z=-186.119
        for u in (a+.172,b-.172):
            _cheek(g,u,z,Z,y,9.214,.344,.124)
        g.quad((a+.344,y-.046,z),(a+.344,9.165,Z),
               (b-.344,9.165,Z),(b-.344,y-.046,z),'lawn:#739448')
        g.box((a+b)/2,9.104,-185.177,b-a-.012,.192,2.027,'#b5bcb7')
        g.box((a+b)/2,4.631,-185.109,b-a-.021,9.029,2.033,STONE)
    g.box((20.74+W)/2,.307,-221.218,W-20.77,.372,.128,'#b4bcba')
    g.box((20.74+W)/2,.496,-221.197,W-20.72,.092,.138,WHITE)
    # The eastern lawn wraps round the far edge of the courtyard. Its
    # returning arm stops at the east end of the six street steps.
    z,Z=-215.943,FRONT-.009
    a,b=TE,79.54
    for x in (a+.157,b-.157):
        _cheek(g,x,z,Z,.478,1.436,.312)
    g.quad((a+.31,.439,z),(a+.31,1.385,Z),(b-.31,1.385,Z),
           (b-.31,.439,z),'lawn:#829743')
    g.box((a+b)/2,.325,z-.036,b-a-.052,.318,.092,'#bcc4c3')
    g.box((TE+E)/2,1.288,Z-.055,E-TE-.076,.289,.152,WHITE)
    # The inner gable has one tall narrow and one short wide opening.
    inner=_Face(g,E,0,-2)
    n1=_grille(inner,-191.316,2.886,1.297,2.562)
    n2=_grille(inner,-188.609,2.327,1.514,1.375)
    inner.pane(-186.904,2.243,.037,1.063,2.09,'#344750')
    inner.box(-186.903,3.326,.084,1.193,.048,.184,'#93a3a9')
    # A third grille faces the high landing alongside the central stair.
    east=_Face(g,20.74,0,-2)
    n3=_grille(east,-191.44,6.767,1.163,1.803)
    return [n1,n2,n3]


def _court(g):
    """Dark transverse strip crossing four lengthwise bands."""
    g.begin('hz-C9-entry-platform')
    ext=rect(W+.002,FRONT,E+.013,-185.97).union(rect(W+.002,-212.425,39.996,FRONT))
    g.poly(ext,DECK,'tile:#dadbd8',1.172)
    for x in np.arange(W+.747,E-.022,.747):
        g.poly(ext.intersection(rect(x-.007,-212.41,x+.007,-186.175)),DECK+.006,'#b6bbbd')
    for z in np.arange(-211.547,-186.214,.746):
        g.poly(ext.intersection(rect(W,z-.007,E,z+.007)),DECK+.008,'#b5bbbd')
    for x in (34.933,44.881,54.829,64.777):
        g.flat(x,-197.753,.219,22.912,DECK+.013,'#6c7172')
    g.flat(C,-197.648,40.953,.238,DECK+.02,'#65696e')
    # A thin recessed band follows the foot of the far gable.
    g.tile((69.73,-208.877,70.621,-186.313),DECK+.017,'#a8abaf')
    for z in np.arange(-208.701,-186.524,.553):
        g.flat(70.172,z,.87,.015,DECK+.026,'#8b959b')
    # Six risers reach the existing grade. Keep the top tread flush.
    pitch=.462
    for j in range(6):
        z=FRONT-(6-j)*pitch
        y=LOW+(DECK-LOW)*j/6
        Y=LOW+(DECK-LOW)*(j+1)/6
        g.quad((TW,y,z),(TE,y,z),(TE,Y,z),(TW,Y,z),'#868d90')
        g.tile((TW,z,TE,z+pitch),Y,'#d2d5d2')
        g.flat((TW+TE)/2,z+.042,TE-TW-.046,.034,Y+.009,'#959d9f')
        for x in np.linspace(TW,TE,11)[1:-1]:
            g.flat(x,z+pitch/2,.014,pitch-.032,Y+.006,'#b1b6b8')
        for u in (TW,TE):
            g.quad((u,.063,z),(u,Y,z),(u,Y,z+pitch),(u,.063,z+pitch),STONE)


def _riserwall(g,a,b,z,h,H):
    """Short return wall with an inclined stone cap."""
    for d in (-1,1):
        q=z+d*.111
        g.quad((a,.128,q),(b,.128,q),(b,H,q),(a,h,q),STONE)
        for x in np.arange(a+1.051,b-.061,1.051):
            t=h+(H-h)*(x-a)/(b-a)
            u=q+.009*d
            g.quad((x,.181,u),(x+.014,.181,u),(x+.014,t-.045,u),(x,t-.045,u),'#98a6ab')
        for yy in np.arange(.719,min(h,H)-.072,.498):
            u=q+.012*d
            g.quad((a,yy,u),(a,yy+.015,u),(b,yy+.015,u),(b,yy,u),'#98a1a5')
    g.quad((a,h,z-.111),(b,H,z-.111),(b,H,z+.111),(a,h,z+.111),WHITE)
    for x,y in ((a,h),(b,H)):
        g.quad((x,.123,z-.111),(x,.123,z+.111),
               (x,y,z+.111),(x,y,z-.111),STONE)


def _ramp(g):
    """Eastbound lower leg with a single continuous westbound return."""
    g.begin('hz-C9-switchback')
    x0,x1,x2,x3=29.84,31.72,37.93,39.786
    a,b,c=-216.861,-214.614,-212.409
    mid=(LOW+DECK)/2
    g.box((x2+x3)/2,.349,(a+c)/2,x3-x2,.778,c-a,'#b8c0c3')
    g.tile((x0,a,x1,b),LOW,'#b4bcbd')
    g.tile((x0,b,x1,c-.016),DECK,'#c6cbce')
    g.tile((x0,-219.81,x1,a),LOW,'#c6c4bd')
    for lo,hi,h,d in ((a,b,LOW,1),(b,c,DECK,-1)):
        g.quad((x1,h,lo),(x1,h,hi),(x2,mid,hi),(x2,mid,lo),'#b7c0c3')
        for j in range(1,9):
            x=x1+(x2-x1)*j/9
            y=h+(mid-h)*j/9
            g.flat(x,(lo+hi)/2,.014,hi-lo-.275,y+.011,'#a1aaad')
        z=lo+.177 if d==1 else hi-.178
        g.pipe((x1,h+.747,z),(x2,mid+.747,z),.027,ALLOY,7)
        g.pipe((x2,mid+.747,z),(x2+.599,mid+.747,z),.027,ALLOY,7)
        for k in range(5):
            x=x1+(x2-x1)*k/4
            y=h+(mid-h)*k/4
            g.pipe((x,y+.746,z),(x,y+.664,z-.093*d),.022,ALLOY,6)
    _riserwall(g,x1-.098,x3+.073,a,1.585,1.658)
    _riserwall(g,x0+.019,x2-.043,b,2.071,1.617)
    _riserwall(g,x1+.012,x3+.083,c,2.036,2.087)
    _cheek(g,x0-.057,-219.794,c-.027,.921,2.031,.215)
    _cheek(g,x1+.021,-219.795,a-.026,.963,1.584,.219)
    _cheek(g,x3+.076,a+.062,c-.024,1.648,2.087,.188)
    g.box(35.855,.316,-219.793,8.026,.362,.184,'#acb4b6')
    g.tile((31.858,-219.694,39.88,-216.99),.37,'lawn:#80924b')
    g.box(35.843,.492,-219.848,8.004,.068,.174,WHITE)
    g.box(39.474,1.338,a-.123,.486,.346,.042,'#938672')
    z=-219.787
    for x in (40.122,TW-.127):
        _cheek(g,x,z,FRONT-.015,.523,1.486,.246)
    g.quad((40.236,.453,z),(40.236,1.409,FRONT),
           (TW-.237,1.409,FRONT),(TW-.237,.453,z),'lawn:#738e44')
    g.box((40.01+TW)/2,.309,z-.078,TW-40.046,.408,.141,'#c4c9c7')
    g.box((40.01+TW)/2,1.316,FRONT-.066,TW-40.075,.299,.141,WHITE)
    # Narrow retaining trim above the lower landing on the grass side.
    g.box(39.969,.236,-218.232,.135,.197,2.947,'#9da29d')


def _ground(s):
    g=s.static
    g.begin('hz-C9-north-verge')
    g.box(C,.092,-218.004,TE-TW,.356,11.744,'#c2a694')
    for j in range(9):
        for k in range(10):
            w=(TE-TW)/10
            g.flat(TW+(k+.5)*w,-212.132-(j+.5)*1.302,w-.016,1.285,.278,
                   ('#bca796','#b8a293','#c4af9c','#bba898')[(j+2*k)%4])
    for x in (TW+.089,TE-.091):
        g.flat(x,-218.023,.126,11.694,.287,'#d0cdc5')
    g.quad((TW,.11,-224.21),(TW,LOW,-223.876),(TE,LOW,-223.876),
           (TE,.11,-224.21),'#c5c2b9')
    g.box(39.108,.079,-220.986,10.224,.381,2.373,'#ac967e')
    g.tile((34.026,-222.142,44.191,-219.837),.278,'#b9a595')
    for u in np.arange(34.21,44.09,.811):
        g.flat(u,-220.986,.011,2.294,.288,'#a29286')
    g.box(39.122,.082,-223.115,10.187,.367,1.948,'#bcb8b3')
    g.box(68.857,.06,-223.121,25.39,.349,1.963,'#c0bfb6')
    for u in np.arange(56.544,81.347,.792):
        g.flat(u,-223.12,.014,1.912,.246,'#a8aba9')
    g.flat(68.832,-224.056,25.322,.108,.254,'#d2d5ce')
    g.poly(rect(TE+.018,-222.176,81.56,-215.992),.197,'lawn:#839649',.307)
    g.poly(rect(79.527,-216.03,81.55,-202.726),.201,'lawn:#829851',.316)
    # The street lamp was centred on the old narrow walk. Put it on
    # the west verge before the new, wider entrance pavement meets the road.
    lamps=s.places['Street standard']
    idx=[i for i,(x,y,z,angle,k) in enumerate(lamps)
         if abs(x-46.)<.05 and abs(z+223.13)<.061]
    if len(idx)!=1:
        raise ValueError(('C9 entrance lamp',idx))
    i=idx[0]
    x,y,z,angle,k=lamps[i]
    lamps[i]=(43.203,.26,z,angle,k)
    for j,x in enumerate((35.83,40.804,57.82,63.418,69.052,73.711,79.377)):
        z=-223.208
        g.box(x,.195,z,1.025,.166,1.032,'#a6a9a7')
        g.flat(x,z,.963,.955,.289,'lawn:#79924c')
        g.border(x,z,1.093,1.087,.295,.081,'#d7dace')
        s.place('Way tree',x,.282,z,2.39*j,.641+.052*sin(j))
    for x,z in ((57.32,-216.787),(43.729,-218.93)):
        g.post(x,z,.143,.737,.056,'#adb8b8')
        g.post(x,z,.733,.802,.083,'#e4e7e0')
        g.post(x,z,.798,.832,.091,'#a2abab')
    # The east side of the original sandstone slab is continuous behind
    # the high landing, and does not belong to the lowered forecourt.
    g.box(25.148,.497,-203.979,8.703,1.172,2.725,'#a4acaf')



def build(s):
    if s.key!='hangzhou':
        return []
    cuts=_retire(s)
    g=s.static
    g.begin('hz-C9-awning-and-casements')
    bays=_lower(g)
    fins=_upper(g)
    grilles=_banks(g)
    _court(g)
    _ramp(g)
    _ground(s)
    s.notes.append(dict(section='Hangzhou | C9 medical centre on the north forecourt',
                        evidence=FILE,retired=cuts,awningLights=5,upperBays=bays,
                        screenProfiles=fins,grilles=grilles,entryRisers=6,
                        lampShift=[46.,43.203],note='按医务中心门头订正文字，恢复长挑檐、二层悬窗和退进的通长玻璃层。保留中央扶梯和花箱。'))
    rows=[
        ('教学五号楼北面的医务中心','wing',[46.11,6.669,-195.286],[11.826,18.266,-229.63],46,1.55,
         '从北广场向东看，医务中心夹在两道草坡之间。白色竖片下方是一整层内收的玻璃窗，挑檐沿着下层门窗展开。'),
        ('主门和西侧窄门','name',[47.29,4.297,-186.655],[44.409,4.39,-198.836],49,1.59,
         '门楣上写着“医务中心”。六扇主门西边隔着几格落地玻璃，还有一组较窄的双扇门。'),
        ('挑檐上方的五扇支窗','windows',[50.158,6.925,-185.821],[55.804,9.7,-207.9],46,1.61,
         '在挑檐上方的一排长窗中，几扇窗的下缘向外支起。再往上，浅色横带将这层窗同后面的玻璃带分开。'),
        ('东侧坡墙的高低百叶','east',[70.49,3.383,-189.765],[62.878,3.219,-195.496],47,1.46,
         '东侧坡面转向厅前台阶。靠墙的两处金属百叶一高一矮，较矮的一处紧挨着檐下的深色开口。'),
        ('沿矮墙转向前庭','ramp',[35.218,1.279,-214.73],[27.825,7.46,-221.912],48,1.51,
         '临街的坡道从草坡西端向东延伸，到达转身平台后折向西，接上有深色十字分格的前庭。')]
    return [dict(id='C9',title=t,code='refine-obs-courthz3-'+k,target=p,eye=e,
                 fov=f,aspect=a,url=SRC['url'],sourceTitle=SRC['title'],description=d)
            for t,k,p,e,f,a,d in rows]


def catalog(byid,add,ref,pose):
    b=byid['C9']
    b.update(geometryUpdated=True,
        facade='北侧医务中心有一道长挑檐，檐上是五扇向外支起的窗和浅色横带。裙房后面是一道退进的玻璃带，上方才是白色竖片。',
        review='东侧挡墙开有高低不同的两处百叶。入口西边有较窄的双扇门，靠大台阶的一侧是折返坡道。',
        work='对照门楣核正医务中心名称，补挑檐、窗扇、窄门、玻璃带和两侧百叶，重建前庭台阶、折返坡道与草坡转角。',
        latestChange='按北广场全景校正医务中心门牌和前场，补上悬窗、退进玻璃带和东侧百叶。',
        entryInfo='医务中心位于教学五号楼北侧。站在两片草坡之间，可以看到挑檐下的主门和西侧窄门。',
        limits='门牌小字有一行不能可靠辨读。门窗和百叶间距、楼层分段、坡道和台阶按图估计。保留原屋盖。室内功能、独立出入口和通行情况未核实。')
    b['sourceIds']=list(dict.fromkeys(['HZ.C9','HZ.M',*b['sourceIds']]))
    b['aliases']=list(dict.fromkeys(['医务中心','医疗中心','医务中心前庭','医疗中心前庭',*b.get('aliases',[])]))
