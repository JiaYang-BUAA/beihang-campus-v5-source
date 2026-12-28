"""Courtyard returns, campus doorways and the IRC laboratory roof.

Photos and entrance-node evidence are kept separate in closing-xy.json.
All adjustments use the V5 Xueyuan frame and keep the main portico, Main M,
the teaching bridges and the existing sports-area circulation intact.
"""
from pathlib import Path
from math import sin,cos,pi
import json
import numpy as np
from shapely.geometry import box as rect
from refine_xy import Face,_glazed_entry

EVIDENCE=Path(__file__).resolve().parents[1]/'evidence'/'closing-xy.json'
ASH='#c6bfb0'
TRIM='#dacfbf'
DARK='#5e6666'


def _apron(s,f,half,length,tag,height=.178):
    """A short forecourt, plus a narrower approach to the local pavement."""
    for lo,hi,h in ((.048,3.657,half),(3.647,length,min(half-.105,2.09))):
        if hi<=lo:
            continue
        a,_,b=f.p(-h,0,lo)
        x,_,z=f.p(h,0,hi)
        p=rect(min(a,x),min(b,z),max(a,x),max(b,z))
        level=height if lo<1 else height-.007
        s.static.poly(p,level,'tile:#bbb9ae',.371)
        s.protect(p,tag,.418)
        for d in np.arange(lo+1.104,hi-.092,1.104):
            f.g.quad(f.p(-h,level+.006,d),f.p(h,level+.006,d),
                     f.p(h,level+.006,d+.025),f.p(-h,level+.006,d+.025),'#9d9d95')
        for u in np.arange(0,h-.044,1.327):
            for q in ((0,) if u==0 else (u,-u)):
                f.g.quad(f.p(q,level+.004,lo),f.p(q+.022,level+.004,lo),
                         f.p(q+.022,level+.004,hi),f.p(q,level+.004,hi),'#a5a49b')


def _portal(f,span=3.862):
    # Low relief only. Opening location is known, grille, frame depth and sill
    # height are scaled to the surrounding window bays and the retained bridge.
    f.box(0,2.051,.106,span+.829,3.887,.263,'#afa99b')
    f.box(0,1.975,.255,span+.168,3.288,.107,'#526166')
    _glazed_entry(f,span,.429,3.564,.324,4,'#768383','#324c57')
    for sign in (-1,1):
        u=sign*(span/2+.271)
        f.box(u,2.048,.43,.404,3.332,.497,TRIM)
        f.box(u,.677,.431,.455,.611,.552,'#9f988d')
        f.box(u,3.559,.438,.479,.206,.58,'#d6cdbd')
        for level in (1.646,2.347,3.048):
            f.pane(u,level,.692,.398,.019,'#aaa291')
    f.box(0,3.79,.471,span+1.032,.262,.74,'#c9bfae')
    f.box(0,3.965,.578,span+1.163,.119,.952,'#e3dacb')
    f.box(0,.287,.968,span+1.136,.299,1.586,'#aba69d')
    f.box(0,.221,1.964,span+1.252,.178,.437,'#bbb4aa')
    f.pane(0,.279,2.192,span+1.221,.027,'#848581')


def _frame(f,u,y,d,glass=False):
    # Reuse the exact centres of the original four storeys. Shallow muntins
    # retain the glazed panels behind them; no new layer of coplanar glazing.
    if glass:
        f.pane(u,y,d-.022,1.808,2.02,'#3d555f')
    for side in (-1,1):
        f.pane(u+side*.928,y,d+.008,.099,2.131,'#a69f92')
    f.pane(u,y+.999,d+.009,1.874,.081,'#c8c2b5')
    f.pane(u,y,d+.027,.061,1.966,'#637279')
    f.pane(u,y+.397,d+.049,1.789,.062,'#667476')
    f.pane(u,y-.987,d+.071,1.941,.113,'#e1d9ca')


def _wing(s,north):
    g=s.static
    name='JK102' if north else 'JK104'
    g.begin('xy-c-'+name)
    # The 2019 exam map and the independent west entrance nodes agree. The
    # final centres snap to the existing fourth/second ground-floor bay.
    sign=1 if north else -1
    outer,inner,end,door=(-343.2,-319.2,-313.214,-326.7) if north else (
        -216.,-240.,-248.019,-232.5)
    west=Face(g,274.8,door,-1,0)
    _portal(west)
    _apron(s,west,3.447,15.898,name+'-west',.184)
    # Outer door on the line of the overhead walkway. Keep both original
    # piers clear. South wall extends 1.2 m farther than the inventory box.
    passage=Face(g,337.8,-343.2 if north else -214.8,0,-sign)
    _portal(passage,3.247)
    _apron(s,passage,1.827,12.638,name+'-walkway',.172)

    # Satellite imagery and the university's plan both show an L return.
    # The main classroom block, its height and the glass behind it are kept.
    right=289.932
    x=(274.8+right)/2
    width=right-274.8
    depth=abs(end-inner)
    mid=(end+inner)/2-sign*.056
    g.box(x-.0225,8.772,mid,width+.045,17.52,depth+.148,'#d7cebb')
    g.box(x,17.579,mid,width+.108,.186,depth+.133,'#a2a69d')
    for y,h,t,col in ((.447,.574,.111,'#b9afa1'),(4.341,.166,.127,ASH),
                       (8.694,.147,.145,ASH),(13.07,.166,.134,ASH),
                       (17.308,.262,.251,TRIM),(17.522,.173,.422,'#d5cebd')):
        g.box(x,y,mid,width+t,h,depth+.118+t,col)
    g.box(x,17.909,end,width+.191,.612,.24,TRIM)
    for u in (274.853,right):
        g.box(u,17.907,mid,.227,.607,depth+.156,'#d4cbb8')
    inner_face=Face(g,x,end,0,sign)
    return_face=Face(g,right,mid,1,0)
    levels=(2.275,6.65,11.025,15.4)
    west_bays=[(-340.2 if north else -237.)+4.5*i for i in range(5)]
    extra=(-317.7,) if north else (-241.5,-245.76)
    for n,y in enumerate(levels):
        for z in west_bays:
            if n or abs(z-door)>.25:
                _frame(west,z-door,y,.132)
        for z in extra:
            _frame(west,z-door,y,.113,True)
        for u in (-5.526,-1.845,1.845,5.526):
            _frame(inner_face,u,y,.124,True)
        for u in ((0.,) if north else (-1.782,1.782)):
            _frame(return_face,u,y,.124,True)
    # The survey model omitted window frames on the long faces of both wings.
    for line,direction in ((inner,sign),(outer,-sign)):
        plane=Face(g,303,line,0,direction)
        for y in levels:
            for x in np.linspace(277.511,328.489,14):
                if (line==inner and
                    (x<right+.557 or (y==levels[0] and abs(x-303)<2.03))):
                    continue
                _frame(plane,(x-303)*direction,y,.147)
        for y in (.745,4.139,8.445,12.817,17.221):
            x0=right-.047 if line==inner else 274.775
            g.box((331.063+x0)/2,y,line+direction*.153,
                  331.063-x0,.121 if y<17 else .364,.164,'#c9bdab')
        # Distributed brackets beneath the original parapet are documented
        # for the historic group. Their pitch follows existing window centres.
        for x in np.linspace(275.661,330.343,29):
            if line==inner and x<right+.121:
                continue
            plane.box((x-303)*direction,16.931,.156,.301,.312,.308,TRIM)
    zmid=(end+outer)/2
    for level,h,t in ((.644,.774,.128),(4.326,.183,.165),(8.67,.194,.174),
                      (13.053,.191,.176),(17.168,.218,.29),(17.427,.229,.521)):
        g.box(274.677,level,zmid,t,h,abs(end-outer)+.091,ASH if h>.6 else TRIM)
    for z in np.linspace(min(end,outer)+.694,max(end,outer)-.731,15):
        west.box(z-door,16.893,.19,.287,.324,.326,TRIM)


def _old_wing_packs(mat,t,lo,hi,mid):
    # Four identical rooftop boxes straddled the two registered roof axes.
    keep_y=((abs(abs(t[:,:,1]-18.25)-.7)<.0015).all(1))
    xs=((abs(abs(t[:,:,0]-284.952)-2.)<.0015).all(1)|
        (abs(abs(t[:,:,0]-321.048)-2.)<.0015).all(1))
    zs=((abs(abs(t[:,:,2]+331.2)-1.5)<.0015).all(1)|
        (abs(abs(t[:,:,2]+228.)-1.5)<.0015).all(1))
    return keep_y&xs&zs


def _wing_roof(g,north):
    # The transverse western end is distinctly legible in all three dates.
    # Keep a narrow seam over the old parapet rather than cutting the shell.
    a,b,tip=(-343.2,-319.2,-313.214) if north else (-240.,-216.,-248.019)
    base,top=(a,tip) if north else (tip,b)
    g.flat(282.439,(base+top)/2,13.993,top-base-.892,17.942,'#92a99c')
    g.flat(310.199,(a+b)/2,40.891,b-a-1.687,17.649,'#90a89b')
    g.box(289.582,18.041,(base+top)/2,.417,.477,top-base-.195,TRIM)
    for x in np.arange(291.201,330.39,3.007):
        g.flat(x,(a+b)/2,.041,b-a-1.795,17.661,'#7f988e')
    for z in np.arange(base+1.298,top-.977,3.006):
        g.flat(282.441,z,13.957,.048,17.971,'#819b8e')
    if north:
        caps=[(292.87,-325.615,4.711,8.007),(326.03,-336.157,8.527,4.628)]
    else:
        caps=[(294.08,-235.531,8.147,4.658)]
    for x,z,l,d in caps:
        g.box(x,18.23,z,l,1.184,d,'#b8b7ab')
        g.box(x,18.931,z,l+.264,.275,d+.215,'#c1c0b4')
    # The short dark band is intentionally unlabelled: the aerial view
    # does not resolve the equipment type.
    if not north:
        g.box(305.471,17.948,-235.511,14.352,.613,3.77,'#686f69')
        for x in np.linspace(298.65,312.331,12):
            g.box(x,18.307,-235.511,.073,.129,3.736,'#9b9f97')


def _irc_obsolete(mat,t,lo,hi,mid):
    # Remove the two equal placeholder lids and only the narrow surface detail
    # OUTSIDE the measured wall planes. Leave the original enclosed body in situ.
    inside=((lo[:,0]>155.81)&(hi[:,0]<226.18)&
            (lo[:,2]>157.82)&(hi[:,2]<190.69)&(hi[:,1]<22.081))
    lids=(lo[:,1]>20.661)&(hi[:,1]>22.062)
    lids|=((abs(abs(t[:,:,1]-21.37)-.7)<.0016).all(1)&
           (abs(abs(t[:,:,2]-174.4)-14.71)<.0016).all(1))
    outer=((lo[:,0]>226.049)|(lo[:,2]>190.553)|(hi[:,2]<157.951))&(hi[:,1]<20.565)
    return inside&(lids|outer)


def _saw(g,x,z):
    # Three parallel lanterns with a steep glazed riser and shallow metal back.
    for i in range(3):
        z0=z+i*2.835
        xx,XX=x-3.782,x+3.782
        a=(xx,21.413,z0)
        b=(xx,22.893,z0+.477)
        c=(xx,21.413,z0+2.819)
        A=(XX,a[1],a[2])
        B=(XX,b[1],b[2])
        C=(XX,c[1],c[2])
        g.quad(a,b,B,A,'#729093')
        g.quad(b,c,C,B,'#dbdfd5')
        g.raw([a,b,c,A,B,C],[(0,1,2),(5,4,3)],'#bbbfb2')
        g.beam(b,B,.099,.103,'#ece8d9')
        for u in np.linspace(xx+.047,XX-.047,5):
            g.beam((u,a[1],a[2]),(u,b[1],b[2]),.066,.069,'#abb5ad')
            g.beam((u,b[1],b[2]),(u,c[1],c[2]),.045,.062,'#bcc4bc')


def _fans(g):
    # Four circular grilles on the east-side bank in the roof-C photograph.
    # Mechanical internals and service routes are not resolved in that view.
    x,z=228.868,163.002
    g.box(x,1.142,z,4.884,2.194,9.448,'#979c95')
    g.box(x,3.833,z,4.813,3.475,9.308,'#555f63')
    for i in range(5):
        zz=z+(i-2)*2.279
        for xx in (x-2.449,x+2.443):
            g.box(xx,3.823,zz,.094,3.616,.129,'#a9afa9')
    for yy in (2.394,4.931,5.414):
        g.box(x+2.427,yy,z,.107,.078,9.281,'#a5aaa4')
    g.box(x,5.636,z,4.992,.179,9.537,'#bec0b8')
    for i in range(4):
        zz=z+(i-1.5)*2.262
        g.disk(x+.413,zz,.907,5.752,'#495257',n=12)
        g.arc(x+.413,zz,.922,5.814,.084,'#939a98',n=12)
        for a in np.arange(0,2*pi,pi/3):
            g.beam((x+.413,5.763,zz),(x+.413+.815*cos(a),5.763,zz+.815*sin(a)),
                   .092,.058,'#656f70')
        g.disk(x+.413,zz,.193,5.819,'#959d9a',n=9)
        g.flat(x-1.388,zz,1.089,1.793,5.744,'#8c908c')


def _irc(s):
    s.edit({59},_irc_obsolete,'G110-opaque-east-and-roofs')
    g=s.static
    g.begin('xy-c-G110')
    # East hall: low double pitch, long pale ridge, metal end wall.
    for sign in (-1,1):
        z=174.23+sign*15.653
        def pt(x,v):
            return (x,22.059-v*1.037,174.23+(z-174.23)*v)
        g.quad(pt(191.034,0),pt(225.819,0),pt(225.819,1),
               pt(191.034,1),'#d8d8ce')
        for x in np.linspace(191.159,225.683,44):
            g.beam(pt(x,0),pt(x,1),.048,.059,'#c1c4bd')
        for x in (191.035,225.819):
            g.raw([pt(x,0),pt(x,1),(x,20.59,z),(x,20.59,174.23)],
                  [(0,1,2),(0,2,3)],'#b5b9b3')
        g.box(208.43,20.833,z,34.8,.407,.211,'#a8acac')
        g.beam(pt(225.84,0),pt(225.84,1),.246,.263,'#aab6b7')
    g.box(208.443,22.091,174.23,34.921,.117,.293,'#eeeeea')
    # Retain the original laboratory base and roof perimeter. On the western
    # flat half the raised sawtooth array is central, not along the eaves.
    g.flat(173.605,174.245,34.613,31.877,20.629,'#a4998b')
    for x in np.linspace(158.66,188.81,8):
        g.flat(x,174.259,.034,31.803,20.643,'#938a7d')
    g.box(175.99,21.037,173.833,7.755,.83,8.786,'#676f70')
    _saw(g,175.99,169.581)
    for x,z in ((157.744,159.897),(158.979,160.079),(158.291,161.316)):
        g.box(x,21.077,z,1.126,.939,1.121,'#aaa99e')
        g.disk(x,z,.422,21.562,'#666965',n=8)
    for z in (165.377,168.466,171.581):
        g.box(188.482,21.111,z,1.012,.984,2.654,'#96816a')
    east=Face(g,226.,174.25,1,0)
    east.box(0,10.602,.121,32.332,20.143,.194,'#778d9d')
    east.lines(0,31.978,.58,20.616,.236,8,.048,'#6a7e8a')
    for h in (5.351,10.551,15.738,20.341):
        east.pane(0,h,.251,32.262,.049,'#637a87')
    for u in (6.672,7.148):
        east.box(u,11.193,.44,.053,21.424,.072,'#666f73')
    for h in np.arange(.822,21.901,.462):
        east.box(6.91,h,.448,.49,.052,.058,'#747f81')
    east.box(15.49,10.632,.403,.189,20.928,.204,'#b1bfbe')
    _fans(g)
    # The lighter western part has punched openings. The east part in the
    # aerial has no continuous glass curtain wall.
    for side,z in ((1,190.5),(-1,158.)):
        long=Face(g,173.634,z,0,side)
        long.box(0,10.541,.076,35.157,19.833,.107,'#c8c6bc')
        for h in (2.333,6.442,10.55,14.662,18.773):
            for u in np.linspace(-15.305,15.305,9):
                long.pane(u,h,.152,1.917,2.166,'#455968')
                long.pane(u,h,.174,.071,2.106,'#898e88')
                long.pane(u,h+.393,.187,1.918,.059,'#999d95')
                long.pane(u,h-1.106,.196,2.116,.099,'#b0b5ab')
        wall=Face(g,208.588,z,0,side)
        wall.box(0,10.553,.088,34.737,19.854,.127,'#a1afb1')
        wall.lines(0,34.401,.721,20.334,.183,10,.048,'#8b9c9e')
        for y in (4.149,8.258,12.366,16.474):
            wall.pane(0,y,.201,34.559,.039,'#7f949c')
    # Entrance position follows OSM node 12674461585, transferred by the
    # fraction along the south edge (0.639), not the global GPS offset.
    front=Face(g,200.739,190.5,0,1)
    front.box(0,2.128,.324,5.393,3.984,.37,'#9fa7a7')
    _glazed_entry(front,4.727,.334,3.626,.566,4,'#7e888a','#324c5a')
    front.box(0,3.938,.675,5.498,.188,1.124,'#b2b6b2')
    front.box(0,.268,.996,5.593,.187,1.566,'#b8b6ac')
    _apron(s,front,3.094,5.497,'G110-south',.192)


def _sixteen(s):
    g=s.static
    g.begin('xy-c-G116')
    # OSM node 12674461577 falls within the existing 5.9 m lobby. Keep the
    # already modelled canopy, columns, jambs and door plane. Only fill gaps.
    front=Face(g,107.,345.,0,1)
    for u in (-2.837,-1.456,1.456,2.837):
        front.box(u,1.605,.397,.071,2.659,.083,'#697b7b')
    for y in (.355,2.427,2.835):
        front.box(0,y,.431,5.776,.092,.084,'#7d8582')
    for u in (-2.151,-.739,.739,2.151):
        front.pane(u,1.265,.493,1.333,.054,'#b1beb7')
    for u in (-1.456,1.456):
        for d in (-.121,.121):
            front.bar((u+d,1.041,.603),(u+d,1.942,.603),.024,'#c0bfaf')
            for y in (1.151,1.823):
                front.box(u+d,y,.491,.043,.048,.238,'#9a9f99')
    front.box(0,.216,2.239,6.98,.095,.467,'#b6b6aa')
    front.box(0,3.066,2.147,6.793,.104,.072,'#b5ad9d')
    _apron(s,front,3.625,9.416,'G116-south',.163)
    # Keep the existing roof opening clear. The southern rectangular mass and
    # the three lighter short bands at the western edge recur across dates.
    g.box(105.712,23.309,333.806,.507,.412,.678,'#757e7b')
    g.box(105.712,23.568,333.806,.708,.144,.81,'#c4c4b9')
    for z in (309.227,320.494,331.824):
        g.box(84.87,21.784,z,1.094,.565,5.498,'#b1af9e')
        g.box(84.87,22.083,z,1.223,.124,5.609,'#cbc9b8')
    for z in (316.944,318.289,319.634,320.979,322.324):
        g.box(113.218,21.883,z,.787,.782,.894,'#939e9a')
        g.box(113.22,22.318,z,.893,.086,1.01,'#c4c4b9')
    for x in (94.469,112.31):
        g.box(x,21.869,320.5,.407,.144,13.217,'#bbb9ad')
    for z in (314.196,326.81):
        g.box(103.389,21.86,z,17.475,.126,.442,'#c9c6b9')
    g.box(105.957,21.813,343.706,22.481,.658,1.188,'#9e9c93')
    g.box(105.957,22.168,343.706,22.614,.129,1.256,'#bab7ac')


def _approaches(s):
    g=s.static
    g.begin('xy-c-short-approaches')
    # Narrow paved continuations, fitted to the photographed hardstand only.
    # Do not infer vehicle access, parking bays or signs.
    for tag,b in (('G110-lane',(198.757,195.75,252.758,198.946)),
                  ('G116-turn',(81.988,352.016,109.229,355.189))):
        p=rect(*b)
        g.poly(p,.128,'walk:#a6a7a0',.348)
        s.protect(p,tag,.181)
        for x in np.arange(b[0]+2.68,b[2]-.12,2.68):
            g.flat(x,(b[1]+b[3])/2,.021,b[3]-b[1]-.027,.134,'#989993')


def _geometry(s):
    s.edit({0},_old_wing_packs,'JK102-104-roof-packs')
    for north in (True,False):
        _wing(s,north)
        _wing_roof(s.static,north)
    _irc(s)
    _sixteen(s)
    _approaches(s)


def build(s):
    if s.key!='xueyuan':
        return []
    data=json.loads(EVIDENCE.read_text(encoding='utf-8'))
    _geometry(s)
    return [dict(id=v['id'],title=v['title'],description=v['description'],
                 url=data['sources'][v['source']]['url'],
                 sourceTitle=data['sources'][v['source']]['title'],
                 eye=v['eye'],target=v['target'],fov=v['fov'],code=v['code'])
            for v in data['views']]
