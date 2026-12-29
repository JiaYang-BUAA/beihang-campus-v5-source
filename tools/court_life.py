"""West forecourt of Heyi, Xueyuan Road. Positive u runs south along the facade."""
from collections import Counter

import numpy as np

from refine_xy import Face
from sitekit import ROOT, read

FILE = 'evidence/court-life.json'
DATA = read(ROOT / FILE)
MID = -1.385
TOWERS = (-18.72, 15.95)
BASE = .153
DECK = .697
METAL = 'steel:#abb5b6'
DARK = '#282d30'
FRAME = '#39414a'
SILL = '#9d9c95'
REVEAL = '#83817b'
WARM = 'lining:#d1c4ae'
BEIGE = 'lining:#c7c5bd'


def _retire(s):
    """Keep the original end and east walls, roof furniture and ground plane.

    Site dining's west face is static geometry. Retire whole arrays, including
    the underside of the old too-high bottom tread and the stock door pulls.
    The local guard excludes all roof pieces and the long setting-out line.
    """
    g = s.static
    count = Counter()
    # Restrict the edit to the finishes of the original west assembly.
    finishes = set('''#384651 pane:#40515d pane:#5c737b #9aa49f #bec1b8 #596165 #514f48
        lining:#83786a #706e65 pane:#5d696d lining:#d4d4cd #d9d5c9 pane:#697a80 #747c7a
        #7d8581 #5a5a58 #b8b4a9 pane:#516068 #9da6a7 #808a8b #c4c5bc #787c78 lining:#c7caca
        lining:#c8bca3 #d9cdb9 pane:#384756 #a69e90 pane:#47616f #a3b1b3 #8e8a7c #b7b2a6
        pane:#5e7075 pane:#525e64 #474e4e #444c50 #564e47 #554f46 #e2dac3 #837d73 #c2bdb2
        #b0a999 #abb6b5 #909997'''.split())
    for colour, pieces in list(g.parts.items()):
        if colour not in finishes:
            continue
        keep = []
        for t in pieces:
            if len(t)==0:
                keep.append(t)
                continue
            x, y, z = t[0, 0]
            if -225 < x < -213.94 and -145 < z < -40:
                lo, hi = t.min((0,1)), t.max((0,1))
                if (lo[0] > -225 and hi[0] < -213.94 and lo[2] > -145 and hi[2] < -40
                        and (lo[0] < -216.25 or hi[1] < 4)):
                    count[colour] += len(t)
                    continue
            keep.append(t)
        if keep:
            if len(keep) != len(pieces):
                g.parts[colour] = keep
        else:
            del g.parts[colour]
    assert sum(count.values()) == 14036, count
    assert count['pane:#384756'] == 384 and count['#e2dac3'] == 128
    assert count['#909997'] == 108 and count['#837d73'] == 24
    g.stats['Heyi | west entrance court and inset ground floor'] -= 13796
    g.stats['Heyi | paved slope to the west plaza'] -= 240
    return sum(count.values())


def _sheet(f, a, b, y, Y, d, colour):
    if b-a > .001 and Y-y > .001:
        f.pane((a+b)/2, (y+Y)/2, d, b-a, Y-y, colour)


def _recess(f, a, b, y, Y, back, front):
    f.fin(a, y, Y, back, front, REVEAL)
    f.fin(b, y, Y, back, front, '#787671')
    f.blade((a+b)/2, Y, back, front, b-a, '#595b5b')
    f.blade((a+b)/2, y, back, front+.026, b-a, SILL)
    f.pane((a+b)/2, y-.032, front+.026, b-a, .064, '#ada99f')


def _centre(f):
    # On the 2025 photograph, each two-window group has a narrow pier,
    # three upper lights per window and metal blades over the end lights.
    f.g.begin('Heyi | two pairs of three-light windows and recessed louvres')
    zone = (MID-13.765, MID+13.765)
    front, back = .235, .047
    w = 4.205
    windows = [MID+q for q in (-9.016,-4.016,4.016,9.016)]
    rows = [(4.729,7.135),(8.777,11.178),(12.829,15.206)]
    f.box(MID,16.302,-.401,27.269,1.504,.939,'#8e8376')
    f.box(MID,17.045,-.514,27.347,.127,1.486,'#b6afa0')
    base = 3.487
    for j,(y,Y) in enumerate(rows):
        _sheet(f,*zone,base,y,front,'lining:#978d81')
        last = zone[0]
        for i,u in enumerate(windows):
            a,b = u-w/2,u+w/2
            _sheet(f,last,a,y,Y,front,'lining:#978d81')
            _recess(f,a,b,y,Y,back-.004,front)
            _sheet(f,a,b,y,Y,back,DARK)
            mid = Y-.806
            for k in range(3):
                v = u+(k-1)*w/3
                f.pane(v,(mid+y)/2,back+.034,w/3-.088,mid-y-.089,
                       ('pane:#334355','pane:#34495b','pane:#405567')[(j+i+k)%3])
                if (i in (0,3) and k and j == 0) or (i==3 and k==2 and j==1):
                    f.pane(v,(mid+Y)/2,back+.037,w/3-.088,Y-mid-.081,'#282725')
                    for t in range(8):
                        h = mid+.084+t*.089
                        f.beam((v-w/6+.044,h,.154),(v+w/6-.044,h,.154),
                               .126,.034,'#b6aa96')
                else:
                    f.pane(v,(mid+Y)/2,back+.031,w/3-.079,Y-mid-.081,
                           ('pane:#405e7d','pane:#476684','pane:#506e8b')[(j+k)%3])
                for e in (-1,1):
                    f.pane(v+e*(w/6-.075),(y+mid)/2,.114,.042,mid-y-.082,FRAME)
            f.box(u,mid,.136,w-.071,.071,.088,FRAME)
            for k in (1,2):
                f.box(a+k*w/3,(y+Y)/2,.119,.074,Y-y,.086,FRAME)
            last = b
        _sheet(f,last,zone[1],y,Y,front,'lining:#978d81')
        base = Y
    _sheet(f,*zone,base,17.046,front,'lining:#978d81')
    for y in (4.359,7.561,8.183,11.607,12.178,15.572,16.166):
        f.pane(MID,y,.248,27.502,.024,'#736d65')
    for u in (MID-11.84,MID-6.51,MID-1.36,MID+1.36,MID+6.51,MID+11.84):
        f.pane(u,10.28,.246,.019,13.494,'#756e64')
    # The centre of the wall is a continuous pier. The old model's lettering
    # was on the lip of the awning. Place it against this wall, on a single axis.
    for j,c in enumerate('合一楼'):
        f.g.label(c,f.p(MID,14.372-1.162*j,.312),.945,'#dddcd5','west')


def _air_unit(f,u,b,d,width=1.074):
    f.box(u,b+.396,d,width,.788,.585,'#c0c1b7')
    v=u-.118
    f.pane(v,b+.394,d+.302,.684,.661,'#797c7b')
    for j in range(8):
        f.pane(v,b+.119+j*.081,d+.32,.649,.019,'#9b9f9b')
    f.pane(u+.369,b+.644,d+.321,.156,.051,'#526c78')
    for side in (-1,1):
        f.box(u+side*.367,b+.017,d,.072,.047,.65,'#797e7b')


def _tower(f,sign):
    # Deep open slots at the sides of each stair projection. Their horizontal
    # links are seen against the sky above the lower centre wall in the archive.
    u = TOWERS[int(sign>0)]
    f.g.begin('Heyi | open stair returns and seven pairs of small lights')
    f.box(u,10.773,3.863,7.14,14.53,.539,WARM)
    f.box(u,10.19,1.835,5.856,13.23,3.741,'#635d54')
    f.box(u,2.113,1.289,6.133,2.889,5.191,'#746f67')
    for side in (-1,1):
        a = u+side*3.305
        f.box(a,10.738,3.878,.557,14.627,1.007,WARM)
        f.box(a,10.487,-.061,.451,15.092,.552,'#5f5a52')
        for i,y in enumerate((3.664,7.842,11.874,15.882,17.949)):
            f.box(a,y,1.844,.449,.371 if i<4 else .255,3.641,'lining:#a09480')
        for i,y in enumerate((3.88,8.038,12.071)):
            v = u+side*3.365
            _air_unit(f,v,y,1.035,.917)
            f.box(v,y-.044,1.009,1.012,.116,1.093,'#85827c')
        f.bar((u+side*3.146,3.7,2.531),(u+side*3.146,16.116,2.531),.055,'#999b93')
        for h in (4.2,8.522,12.441,15.765):
            f.box(u+side*3.032,h,2.535,.283,.066,.127,'#737675')
    f.box(u,18.087,3.852,7.361,.153,1.231,'#e3d9c7')
    f.box(u,18.17,3.932,7.442,.054,1.214,'#c0b8a9')
    # Inset the paired openings rather than laying glass over a flush wall.
    y0 = 3.492
    for i,y in enumerate((4.934,6.149,8.91,10.103,12.887,14.072,16.929)):
        y1,y2=y-.36,y+.36
        _sheet(f,u-3.0265,u+3.0265,y0,y1,4.382,WARM)
        left = u-3.0265
        for side in (-1,1):
            v=u+side*1.933
            a,b=v-.594,v+.594
            _sheet(f,left,a,y1,y2,4.382,WARM)
            _recess(f,a,b,y1,y2,4.149,4.382)
            f.pane(v,y,4.154,1.185,.716,DARK)
            if i in (3,6):
                f.pane(v,y,4.187,1.101,.632,'#3b3d3d')
                for k in range(7):
                    f.pane(v,y-.271+k*.089,4.223,1.08,.029,'#888179')
            else:
                for k in (-1,1):
                    f.pane(v+k*.286,y,4.184,.514,.657,
                           'pane:#384856' if i%2 else 'pane:#455462')
                f.pane(v,y,4.201,.045,.702,FRAME)
            left = b
        _sheet(f,left,u+3.0265,y1,y2,4.382,WARM)
        y0 = y2
    _sheet(f,u-3.0265,u+3.0265,y0,18.034,4.382,WARM)
    for y in (3.871,7.851,11.859,15.869,17.616):
        f.pane(u,y,4.398,7.14,.024,'#a69c89')
    for k in (-1,1):
        f.box(u+k*3.132,2.001,4.083,.851,3.337,.608,'lining:#c7b69e')
        f.box(u+k*3.13,.606,4.058,.902,.674,.695,'#928678')
    _leaves(f,u,5.421,DECK,3.424,3.921,4)
    f.box(u,3.614,4.261,7.234,.284,.903,'#998c7c')
    f.box(u,3.724,4.317,7.301,.073,.953,'#c8bea9')


def _leaves(f,u,w,b,Y,d,n):
    """Glazed exterior and narrow transoms. Keep distinct handle pairs."""
    mid = min(Y-.409,b+2.213)
    f.box(u,(b+Y)/2,d-.038,w,Y-b,.11,'#20282d')
    for i in range(n):
        v = u+(i-(n-1)/2)*w/n
        f.pane(v,(mid+b)/2,d+.043,w/n-.087,mid-b-.106,
               'pane:#23343e' if i%3 else 'pane:#283c46')
        f.pane(v,(Y+mid)/2,d+.047,w/n-.079,Y-mid-.081,'pane:#394e58')
        f.pane(v,b+.138,d+.068,w/n-.117,.109,'#50585a')
        shift = 1 if i%2==0 else -1
        hand = v+shift*(w/n/2-.137)
        f.bar((hand,b+.749,d+.203),(hand,b+1.498,d+.203),.022,'#b9bfb8')
        for y in (b+.802,b+1.451):
            f.box(hand,y,d+.128,.052,.061,.183,METAL)
        f.pane(v,b+1.027,d+.064,w/n-.103,.05,'#829092')
    for v in np.linspace(u-w/2,u+w/2,n+1):
        f.box(v,(b+Y)/2,d+.073,.078,Y-b+.012,.107,'#363e41')
    for y in (b+.046,mid,Y-.04):
        f.box(u,y,d+.083,w+.046,.081,.124,'#484f52')
    f.box(u,b-.015,d+.145,w+.08,.042,.368,'#8f8e87')


def _curtain(f,sign):
    f.g.begin('Heyi | paired projected bays and recessed outer terraces')
    u = sign*34.5
    # Behind the large light surround are six broad window divisions. Only
    # the operable band of each lower row has the full twelve subdivisions.
    f.box(u,10.529,.628,18.99,13.803,1.392,BEIGE)
    f.box(u,17.427,.803,19.092,.127,1.824,'#bbb9ac')
    f.box(u,17.563,.802,19.143,.157,1.897,'#d9d8ce')
    for side in (-1,1):
        f.box(u+side*8.798,10.591,1.489,1.407,13.652,.369,BEIGE)
    for low,high in ((3.617,5.021),(8.514,8.82),(12.421,12.732),(15.644,17.43)):
        f.box(u,(low+high)/2,1.517,16.257,high-low,.287,BEIGE)
    for j,(low,high) in enumerate(((5.021,8.514),(8.82,12.421),(12.732,15.644))):
        _recess(f,u-8.089,u+8.089,low,high,1.336,1.662)
        f.pane(u,(low+high)/2,1.353,16.179,high-low,'#323737')
        h = high-low
        ys = [low,low+.227*h,low+.516*h,low+.817*h,high] if j<2 else [low,low+.319*h,high]
        for k,(y,Y) in enumerate(zip(ys,ys[1:])):
            n = 12 if (j<2 and k==1) or (j==2 and k==0) else 6
            for i in range(n):
                x = u+(i-(n-1)/2)*16.178/n
                glass = ('pane:#596b70','pane:#687980','pane:#61717a','pane:#586669')
                f.pane(x,(y+Y)/2,1.374,16.178/n-.056,Y-y-.049,glass[(i//2+k+j)%4])
            f.box(u,y,1.416,16.147,.047,.089,'#656863')
        for v in np.linspace(-8.063,8.063,7):
            f.box(u+v,(low+high)/2,1.427,.056,high-low,.098,'#555d5b')
        f.box(u,high-.029,1.429,16.153,.057,.081,'#555d5c')
    for y in (4.318,8.679,12.553,16.797):
        f.pane(u,y,1.687,18.949,.027,'#aaa99f')
    for v in (-8.575,-6.421,-3.196,0.,3.196,6.421,8.575):
        for low,high in ((3.727,4.911),(15.747,17.343)):
            f.pane(u+v,(low+high)/2,1.681,.022,high-low,'#aaa99f')
    for side in (-1,1):
        x = u+side*10.736
        f.box(x,10.514,.047,2.482,13.78,.144,'#504f4c')
        f.box(x,17.289,1.038,2.462,.228,2.239,BEIGE)
        for j,y in enumerate((3.66,7.895,12.147)):
            f.box(x,y+.053,1.042,2.457,.204,2.183,'#bcbab0')
            f.box(x,y-.112,1.024,2.265,.152,2.021,'#878779')
            f.pane(x+.15,y+1.45,.158,1.362,2.611,'pane:#283742')
            f.pane(x+.15,y+2.185,.179,1.359,.064,FRAME)
            f.pane(x+.15,y+1.358,.19,.063,2.367,FRAME)
            f.box(x,y+1.202,2.069,2.427,.065,.064,METAL)
            f.box(x,y+.251,2.059,2.396,.055,.047,'#828986')
            for v in np.linspace(x-1.145,x+1.145,14):
                f.box(v,y+.669,2.057,.026,1.038,.033,'#909792')
            for end in (-1,1):
                v=x+1.169*end
                f.box(v,y+1.202,1.063,.052,.062,2.048,METAL)
                for d in np.linspace(.223,1.921,9):
                    f.box(v,y+.679,d,.032,1.063,.028,'#949c9a')
            if j < 2 or side == sign:
                _air_unit(f,x-.328,y+.163,1.318)
        f.bar((x+.941,3.736,.39),(x+.941,17.239,.39),.051,'#bdbeb6')
        for y in (4.67,6.891,9.48,11.65,13.649,16.441):
            f.box(x+.941,y,.228,.087,.081,.329,'#999b93')
    # At each outside corner the three upright windows continue down to
    # ground level. The archive shows these separately from the high bay.
    v = sign*48.034
    f.box(v,10.539,-.082,5.089,13.703,.230,'#807970')
    f.box(v,1.931,-1.442,4.329,3.575,2.908,'#777369')
    for i in (-1,0,1):
        a = v+i*1.048
        f.pane(a,8.226,.063,.678,15.876,'#313637')
        levels=[.302,2.982,4.209,6.53,7.554,8.74,10.972,12.132,14.414,15.472,16.164]
        for j,(y,Y) in enumerate(zip(levels,levels[1:])):
            f.pane(a,(y+Y)/2,.094,.602,Y-y-.052,
                   ('pane:#4a5b62','pane:#66747c','pane:#5a6b73')[(i+j)%3])
        for side in (-1,1):
            f.fin(a+side*.34,.294,16.155,.031,.122,'#5b554d')
    f.box(v,16.247,.23,3.922,.121,.643,'#c8c3b4')


def _lobby(f):
    f.g.begin('Heyi | sheltered entrance and fixed windows under each wing')
    # Fixed glass set well behind the outside piers replaces repeated full
    # door sets under the overhang. Only the principal door and lights at
    # the two existing stair entrances retain pulls.
    for sign in (-1,1):
        for x in np.linspace(22.87,51.01,6):
            v = sign*x
            f.box(v,1.877,-1.419,.467,3.467,.509,'lining:#7a756a')
            f.box(v,.419,-1.421,.517,.584,.557,'#6a6862')
        for i in range(20):
            x = sign*(22.822+(i+.5)*1.473)
            f.pane(x,1.538,-2.916,1.415,2.464,'pane:#2c3940' if i%3 else 'pane:#293942')
            f.pane(x,3.057,-2.912,1.412,.482,'pane:#3b4a4f')
            f.box(x-.715,1.814,-2.862,.043,3.096,.093,'#3c484e')
        for y in (.274,2.818,3.351):
            f.box(sign*37.61,y,-2.874,29.627,.061,.117,FRAME)
    f.box(MID,2.005,-1.439,27.743,2.969,3.037,'#555354')
    for sign in (-1,1):
        v = MID+sign*9.646
        f.box(v,2.057,.203,8.49,2.912,.294,'lining:#686666')
        f.box(v,.966,.268,8.546,.587,.262,'#555656')
        for i in range(5):
            a=v+(i-2)*1.601
            f.pane(a,2.293,.368,1.541,2.013,'pane:#2e3f49' if i%3 else 'pane:#334853')
            f.pane(a,2.827,.393,1.54,.048,FRAME)
        for i in range(6):
            f.box(v+(i-2.5)*1.601,2.284,.416,.052,2.142,.092,FRAME)
        f.box(v,1.25,.461,8.136,.102,.369,'#8e8c87')
        f.box(MID+sign*5.194,2.086,.416,.356,2.873,.789,'#78736c')
        pos=MID+sign*5.544
        f.bar((pos,.831,.571),(pos,3.875,.571),.064,'#cbcfc6')
        f.bar((pos,.832,.551),(pos,.772,.869),.064,'#bfc2b9')
        for h in (1.356,2.319,3.276):
            f.box(pos,h,.476,.142,.043,.204,'#7f8381')
    _leaves(f,MID,10.092,DECK,3.445,.172,8)
    f.box(MID,3.488,.326,10.726,.122,.568,'#474545')
    f.box(MID,3.913,2.148,13.726,.138,4.567,'#414141')
    f.box(MID,3.963,4.429,13.791,.197,.141,'#55504a')
    f.box(MID,4.084,2.205,13.822,.069,4.647,'#666461')
    for h in np.linspace(.43,4.271,7):
        f.box(MID,3.815,h,13.537,.092,.082,'#3b3b3b')
    for i in range(7):
        x = MID+(i-3)*2.128
        f.beam((x,3.506,.164),(x,3.794,4.419),.133,.117,'#373b3c')
        f.beam((x,3.475,.131),(x,3.671,2.25),.116,.099,'#313234')
        f.box(x,3.598,.167,.135,.508,.359,'#3d4241')
        f.pane(x,3.945,4.516,.039,.143,'#332e2b')


def _ramprail(f,x,coords):
    """Stainless guard with a continuous fall. Heights start on the paving."""
    # One tube on the slope. Intermediate posts need no overlapping caps.
    vertices = [coords[0],coords[1],coords[-2],coords[-1]]
    for (d,y),(D,Y) in zip(vertices,vertices[1:]):
        for off,r in ((1.023,.034),(.632,.021),(.301,.018)):
            f.bar((x,y+off,d),(x,Y+off,D),r,METAL,8)
    for d,y in coords:
        f.bar((x,y-.053,d),(x,y+1.042,d),.032,METAL,8)
        f.box(x,y+.022,d,.137,.053,.14,'#778184')


def _forecourt(f):
    f.g.begin('Heyi | stone treads, sloping strip and steel guards')
    # Four risers between the original paved court and the door thresholds.
    # The old first tread hovered over the paving, separated from the landing.
    for j,u in enumerate((TOWERS[0],MID,TOWERS[1])):
        w = 23.684 if j==1 else 7.448
        start = -.157 if j==1 else 3.433
        edge = 5.634 if j==1 else 5.311
        tread = .432 if j==1 else .395
        f.box(u,.345,(start+edge)/2,w,.704,edge-start,'stone:#aaa69d')
        ramp = (u-9.398,u-7.503) if j==1 else None
        for a,b in ([(u-w/2,ramp[0]),(ramp[1],u+w/2)] if ramp else [(u-w/2,u+w/2)]):
            for k in range(3):
                y=DECK-.136*(k+1)
                d=edge+k*tread
                f.box((a+b)/2,(y+.019)/2,d+tread/2,b-a,y-.019,tread,'stone:#afa99e')
                f.pane((a+b)/2,y-.044,d+tread+.016,b-a,.065,'#85827c')
                f.box((a+b)/2,y+.001,d+tread-.038,b-a+.015,.026,.096,'#c1bdb3')
        if j==1:
            # The 2025 close view shows a sloping strip flanked by polished
            # tube rails. Width, gradient and termination here are estimates.
            a,b=ramp
            low=edge+5.525
            line=[(edge-.762,DECK),(edge,DECK)]
            line+= [(edge+(low-edge)*k/4,DECK-(DECK-BASE)*k/4) for k in range(1,5)]
            line.append((low+.741,BASE))
            f.g.quad(f.p(a,DECK,edge),f.p(b,DECK,edge),f.p(b,BASE+.002,low),f.p(a,BASE+.002,low),'stone:#a9a69f')
            for v,sg in ((a,1),(b,-1)):
                f.g.quad(f.p(v,DECK,edge),f.p(v,BASE+.002,low),
                         f.p(v,.06,low),f.p(v,.06,edge),'#868580')
                _ramprail(f,v+sg*.088,line)
                f.beam((v+sg*.053,DECK+.02,edge),(v+sg*.053,BASE+.022,low),.107,.099,SILL)
            for d,y in (line[0],line[-1]):
                f.bar((a+.09,y+1.022,d),(a+.09,y+.851,d-.195),.034,METAL,8)
                f.bar((b-.09,y+1.022,d),(b-.09,y+.851,d-.195),.034,METAL,8)
        for side in (-1,1):
            x=u+side*(w/2-.123)
            coords=[(edge-.872,DECK),(edge-.025,DECK),(edge+1.946*tread,DECK-.272),
                    (edge+3.072*tread,BASE),(edge+3.943*tread,BASE)]
            _ramprail(f,x,coords)
        for d in np.arange(start+.65,edge,.912):
            f.blade(u,DECK+.005,d,d+.015,w-.028,'#908e87')
    # A granite strip and small wooden planters divide the tiled walkway
    # from the perpendicular parking bays, with a generous central break.
    f.g.begin('Heyi | open west square and low timber planters')
    for u in (-44.899,-29.2,-21.536,19.171,31.891,42.818):
        _planter(f,u,12.487)
    for u in (-39.712,-27.492,24.83,36.517):
        f.blade(u,.169,2.788,12.117,.226,'#8e8b84')
    for d in (8.342,11.966):
        for u in (-31.466,31.466):
            f.blade(u,.167,d,d+.18,39.732,'#96918a')


def _planter(f,u,d):
    # The planters in the event series have close-set vertical staves and
    # two darker rails. Their number is not a planting inventory.
    f.box(u,.484,d,2.779,.631,.923,'#65472f')
    for sign in (-1,1):
        for j in range(19):
            f.box(u+(j-9)*.143,.498,d+sign*.468,.132,.547,.039,
                  ('#986747','#976644','#895739','#986038')[j%4])
        for y in (.301,.701):
            f.box(u,y,d+sign*.494,2.795,.068,.038,'#714a35')
            f.box(u+sign*1.394,y,d,.041,.068,.958,'#754d36')
        f.box(u+sign*1.111,.193,d,.194,.109,.881,'#5a4535')
    f.box(u,.823,d,2.852,.073,1.038,'#ac805a')
    f.box(u,.868,d,2.711,.049,.901,'#4b4238')
    random = np.random.default_rng(int((u+52.3)*100))
    for j in range(13):
        a = u+(j-6)*.195
        f.g.orb(*f.p(a,.896+random.uniform(0,.047),d+random.uniform(-.141,.141)),
                .327+random.uniform(0,.069),.201+random.uniform(0,.086),.292,
                ('#76863f','#697b36','#657b38','#5b712f')[j%4],6,3)


def build(s):
    assert s.key=='xueyuan'
    removed=_retire(s)
    f=Face(s.static,-217.,-92.5,-1,0)
    _centre(f)
    for sign in (-1,1):
        _tower(f,sign)
        _curtain(f,sign)
    _lobby(f)
    _forecourt(f)
    s.notes.append(dict(section='Heyi | west front and forecourt',retired=removed,source=FILE,
                        upperCasements=12,towerLights=28,planters=6))
    result=[]
    for code,title,target,eye,fov,aspect,source,note in DATA['views']:
        link=DATA['sources'][source]
        result.append(dict(id='ST102',code='refine-obs-courtlife-'+code,title=title,
                           target=target,eye=eye,fov=fov,aspect=aspect,description=note,
                           url=link['url'],sourceTitle=link['title']))
    return result


def catalog(byid,add,ref,pose):
    b=byid['ST102']
    b['facade']='从校园西路看合一楼，浅色楼梯塔之间每层各有两对深色窗，外侧是大块分格玻璃和带护栏的小平台。石阶和扶手朝向西侧广场。'
    b['limits']='西面窗列、台阶和护栏对照校方活动照片与旧照。楼名排法、门扇、平台进深、坡道走向和花箱位置按画面推定。东面及屋顶沿用原模型。'
    b['fieldNotes'] = [[t,DATA['revisedNotes'].get(t,txt)] for t,txt in b.get('fieldNotes',[])]
    b['aliases']=list(dict.fromkeys(b.get('aliases',[])+['合一楼西广场','合一楼西侧']))
