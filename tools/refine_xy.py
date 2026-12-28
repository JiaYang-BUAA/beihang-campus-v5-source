"""Xueyuan Road exterior corrections identified in 2026-12 image checks.

All dimensions in metres in the V5 world frame. Source links, interpretations
and current limitations are collected in evidence/refine-xy.json.
"""
from math import cos, sin, radians, hypot, pi
from pathlib import Path
import json
import numpy as np
import td_signs

EVIDENCE = Path(__file__).resolve().parents[1]/'evidence'/'refine-xy.json'


class Face:
    """u is right on the photograph and d points out of the wall."""
    def __init__(self, g, x, z, nx, nz):
        self.g, self.x, self.z = g, x, z
        r = hypot(nx, nz)
        self.nx, self.nz = nx/r, nz/r

    def p(self, u, y, d):
        return (self.x+u*self.nz+d*self.nx, y, self.z-u*self.nx+d*self.nz)

    def box(self, u, y, d, w, h, t, color):
        if self.nx == 0:
            self.g.box(*self.p(u,y,d), w,h,t,color)
        elif self.nz == 0:
            self.g.box(*self.p(u,y,d), t,h,w,color)
        else:
            self.g.beam(self.p(u-w/2,y,d), self.p(u+w/2,y,d), t,h,color)

    def pane(self, u, y, d, w, h, color):
        a, b, low, high = u-w/2, u+w/2, y-h/2, y+h/2
        self.g.quad(self.p(a,low,d), self.p(b,low,d),
                    self.p(b,high,d), self.p(a,high,d), color)

    def blade(self, u, y, a, b, w, color):
        p, q = u-w/2, u+w/2
        self.g.quad(self.p(p,y,a),self.p(p,y,b),self.p(q,y,b),self.p(q,y,a),color)

    def fin(self, u, y0, y1, d0, d1, color):
        self.g.quad(self.p(u,y0,d0),self.p(u,y1,d0),
                    self.p(u,y1,d1),self.p(u,y0,d1),color)

    def bar(self, a, b, r, color, sides=6):
        self.g.pipe(self.p(*a),self.p(*b),r,color,sides)

    def beam(self, a, b, w, h, color):
        self.g.beam(self.p(*a),self.p(*b),w,h,color)

    def lines(self, u, width, bottom, top, d, n, t, color):
        for v in np.linspace(u-width/2, u+width/2, n+1):
            self.pane(v, (top+bottom)/2, d, t, top-bottom, color)


def _glazed_entry(f, span, y0, y1, d, bays, metal, glass):
    f.box(0,(y0+y1)/2,d,span,y1-y0,.135,glass)
    for u in np.linspace(-span/2,span/2,bays+1):
        f.box(u,(y0+y1)/2,d+.098,.078,y1-y0+.066,.131,metal)
    for y in (y0+.071, y0+2.67, y1):
        f.box(0,y,d+.091,span+.125,.1,.147,metal)
    f.pane(0,y0+1.024,d+.168,span,.061,'#99aba9')
    for u in np.linspace(-span/2,span/2,bays+1)[1::2]:
        for sign in (-1,1):
            v = u+sign*.133
            f.box(v,y0+1.326,d+.214,.047,.793,.048,'#c6c4b3')
            for y in (y0+.994,y0+1.675):
                f.box(v,y,d+.164,.052,.05,.124,'#949b90')


def _shade_run(f, span, count):
    # Open ladder-like rails seen above the two green-glass facades.
    for d in (-1.103,1.128):
        f.box(0,25.579,d,span+.154,.148,.134,'#879799')
    for i,u in enumerate(np.linspace(-span/2,span/2,count+1)):
        f.box(u,25.589,.012,.086,.122,2.265,'#b5c0ba')
        if i%3==0 or i==count:
            f.box(u,25.044,-.994,.109,1.071,.127,'#8b9794')
            f.beam((u,24.5,-.939),(u,25.529,.867),.067,.091,'#9aa5a1')


def _green_wall(f, span, count, east):
    # V4 has six rows. Retain their datum, adding the continuous dark spandrel
    # and the set-back louvred openings, with no assumptions about interior rooms.
    h = (24.6-.06)/6
    f.pane(0,12.344,.166,span,24.39,'#879690')
    for j in range(6):
        y = .06+(j+.54)*h
        f.pane(0,y,.191,span,2.793,'#3a6560' if j%2 else '#38635d')
        f.pane(0,y+.79,.207,span,.055,'#98a8a2')
        f.pane(0,y+.103,.211,span,.042,'#4e6b66')
        f.lines(0,span,y-1.394,y+1.394,.224,count,.047,'#86a29a')
        if j:
            panel = y-2.05
            f.pane(0,panel,.205,span,1.256,'#667675')
            f.box(0,panel-.572,.296,span,.099,.312,'#b6bfba')
            f.box(0,panel+.524,.258,span,.083,.243,'#aebbb5')
            f.lines(0,span,panel-.483,panel+.464,.234,max(1,count//2),.036,'#879291')
            if east:
                for i in range(2,count-1,4):
                    u = (i/count-.5)*span
                    f.pane(u,panel,.246,1.618,.874,'#374846')
                    for k in range(4):
                        f.pane(u,panel-.284+k*.179,.261,1.539,.048,'#868f8a')
    f.box(0,24.348,.26,span,.563,.343,'#bac4c1')
    f.box(0,24.003,.266,span,.103,.411,'#617571')
    if not east:
        f.box(0,20.545,.68,span+.2,.248,1.486,'#556664')
        f.box(0,20.935,1.242,span+.27,.629,.261,'#83918e')
        f.lines(0,span,20.653,21.234,1.386,count//2,.054,'#a6b2ad')
    _shade_run(f,span,count//2)


def _twelve(s):
    g = s.static
    g.begin('xy-r-G112')
    # NE corner of the retained footprint, (243,254) -> (238,248).
    f = Face(g,240.5,251,6,-5)
    length = hypot(6,5)
    dark, trim = '#274e4a','#939fa0'
    # The two straight returns meet the chamfer without a duplicated stone pier.
    faces = [(f,length),(Face(g,243,258.21,1,0),8.42),(Face(g,234.33,248,0,-1),7.34)]
    for p,span in faces:
        p.pane(0,12.329,.162,span+.11,24.399,dark)
        p.pane(0,3.786,.185,span+.095,7.13,'#243f40')
        p.lines(0,span,.48,7.102,.203,5,.064,'#52655f')
        for y in (2.282,4.783,6.711):
            p.pane(0,y,.219,span+.119,.083,'#5a6b66')
        for j in range(4):
            y = 9.491+j*4.02
            p.pane(0,y,.194,span+.133,3.769,'#386e63' if j<3 else '#45776e')
            p.lines(0,span,y-1.848,y+1.835,.212,5,.053,'#2a544d')
            p.pane(0,y-.832,.241,span+.119,.122,'#293f3f')
            p.pane(0,y-.728,.258,span+.141,.039,'#acb4b0')
            p.box(0,y-1.898,.21,span+.181,.173,.252,'#4f605e')
        p.box(0,23.975,.208,span+.197,1.011,.264,'#bac5c4')
        p.box(0,23.394,.258,span+.186,.118,.289,'#536565')
        p.box(0,24.541,.173,span+.183,.098,.342,'#566565')
        p.bar((-span*.5,25.156,-.082),(span*.5,25.156,-.082),.035,'#697879')
        for u in (-span*.48,0,span*.48):
            p.box(u,24.861,-.082,.061,.628,.061,'#7b888a')
    # The canopy wraps both returns. Outer and inner outlines share the same cuts.
    edge = [(-10.12,-4.85),(-9.884,-1.406),(-5.227,4.076),
            (5.227,4.076),(9.884,-1.406),(10.12,-5.244)]
    inner = [(-10.12,-5.16),(-8.201,-3.449),(-3.883,-.13),
             (3.883,-.13),(8.201,-5.327),(10.12,-7.595)]
    for i in range(5):
        a,b,c,d = edge[i],edge[i+1],inner[i+1],inner[i]
        def pt(q,y):
            return f.p(q[0],y,q[1])
        g.quad(pt(a,6.491),pt(b,6.491),pt(c,6.491),pt(d,6.491),'#9aa3a1')
        g.quad(pt(a,5.985),pt(d,5.985),pt(c,5.985),pt(b,5.985),'#737f7e')
        g.quad(pt(a,5.985),pt(b,5.985),pt(b,6.491),pt(a,6.491),'#bdc4c3')
    for k in range(-4,5):
        f.pane(k*1.129,6.238,4.088,.024,.481,'#7d8a8c')
    for sign in (-1,1):
        for u in (1.07,3.073):
            f.bar((sign*u,9.516,.249),(sign*(u+.591),6.48,3.711),.041,'#b6c2c0')
        for k,(u,z) in enumerate(((5.722,3.245),(7.24,1.502),(8.821,-.381))):
            p = faces[1 if sign<0 else 2][0]
            # Adjacent risers are supported from the straight return.
            v = (3.375-1.44*k)*(1 if sign<0 else -1)
            g.pipe(p.p(v,9.527,.266),f.p(sign*u,6.474,z),.042,'#aab9b8',6)
    for p,span in faces:
        p.box(0,9.558,.179,span+.129,.306,.319,trim)
    _glazed_entry(f,5.831,.912,4.066,.291,4,'#c0b9a3','#273b3b')
    for side in (-1,1):
        f.box(side*3.089,2.431,.401,.218,3.177,.384,'#b3b2a1')
        f.box(side*3.911,.817,2.344,.692,1.108,3.378,'#b4b3aa')
    f.box(0,.548,1.352,7.866,.726,2.393,'#a2a498')
    for k in range(4):
        y=.917-k*.166
        f.box(0,(y+.135)/2,2.739+k*.405,7.122,y-.135,.436,'#a8a99f')
        f.box(0,y-.012,2.903+k*.405,7.14,.052,.125,'#c9c7ba')
    _green_wall(Face(g,187.827,248,0,-1),85.667,52,False)

    g.begin('xy-r-G113')
    _green_wall(Face(g,243,291.625,1,0),45.526,34,True)
    # The vertical silver screen separates the entrance and long east elevation.
    p = Face(g,243,265.578,1,0)
    p.box(0,13.271,.52,6.571,26.41,1.14,'#b5bebf')
    for u in (-2.987, -.873, -.228, 1.347, 2.985):
        p.box(u,13.287,1.193,.215,26.458,.414,'#c8cecc')
    p.pane(.563,13.317,1.119,1.137,26.402,'#576567')
    for y in np.linspace(1.74,25.826,12):
        p.pane(0,y,1.143,6.59,.041,'#79868b')
    p.box(0,26.461,.414,6.75,.107,1.613,'#c7d0cd')
    p = Face(g,243,319.192,1,0)
    p.box(0,12.58,.253,9.652,25.042,.456,'#cbd0cc')
    for j in range(6):
        y = 2.187+j*4.064
        p.pane(0,y,.501,6.383,1.837,'#3c5159')
        p.lines(0,6.429,y-.926,y+.913,.524,5,.076,'#9eacac')
    p.box(0,25.063,.21,9.806,.197,.669,'#d5d7cf')


def _retire_weimin(mat, verts, low, high, mid):
    """Only the old plain slab, typographic sign and suspended block.

    Matching the complete set of box corners leaves the adjacent granite returns
    and all eight rows behind the new fins available to the other layers.
    """
    def is_box(a,b):
        at_corner = (abs(verts-a)<.0011)|(abs(verts-b)<.0011)
        return at_corner.all(axis=(1,2))
    old_glass = is_box((182,.05,349.53),(206,15.95,350.87))
    old_slab = is_box((181,14.45,348.5),(207,15.15,354.5))
    text = ((low[:,0]>190)&(high[:,0]<198)&(low[:,1]>14.1)&(high[:,1]<17.6)&
            (abs(low[:,2]-350.96)<.0011)&(abs(high[:,2]-350.96)<.0011))
    return old_glass|old_slab|text


def _weimin_wall(f, span, n, center):
    pitch = span/n
    step = (31.8-.06)/8
    f.pane(0,15.971,.178,span,31.628,'#d3d4d0')
    for k in range(8):
        if center and k<3:
            continue
        y=.06+(k+.54)*step
        top=k>=3
        hw=1.207 if top else 1.364
        aperture = pitch*(.612 if top else .541)
        # Dark, recessed transverse windows are separated by solid cladding.
        f.pane(0,y-1.65,.192,span,.039,'#aeb5b3')
        for j in range(n):
            u = (j-(n-1)/2)*pitch
            f.pane(u,y,.213,aperture+.158,2*hw+.136,'#828e94')
            f.pane(u,y,.235,aperture,2*hw,'#324757' if (j+k)%3 else '#405361')
            f.pane(u,y-.331,.252,.068,2*hw-.667,'#192d38')
            f.pane(u,y+hw-.66,.261,aperture,.073,'#1b303e')
            f.pane(u+.277*aperture,y+hw-.329,.254,.056,.652,'#1c303c')
            f.pane(u,y-hw+.047,.278,aperture,.087,'#637478')
            for sign in (-1,1):
                f.fin(u+sign*(aperture/2+.052),y-hw,y+hw,.23,.452,'#aeb8bb')
            f.blade(u,y-hw,.212,.471,aperture+.15,'#c6cdca')
        for u in np.linspace(-span/2+.74,span/2-.74,n):
            f.pane(u,y,.203,.021,step-.067,'#aeb6b5')
        v=.093+(k+1)*step
        # The lower spandrels have a second perforated screen. The upper rows
        # have solid overhangs, not projecting balconies.
        if k<2 and not center:
            f.box(0,v-.125,.653,span,.283,1.062,'#bdc2bd')
            f.pane(0,v+.257,1.137,span,.521,'#acb1a9')
            for sy in (-.123,0,.123):
                f.pane(0,v+.258+sy,1.156,span,.039,'#848e89')
            for u in np.linspace(-span/2,span/2,n*2+1):
                f.box(u,v+.253,1.131,.052,.518,.091,'#d4d6cd')
        else:
            f.box(0,v-.175,.706,span+.048,.699,1.223,'#d3d5d0')
            f.box(0,v-.548,.891,span+.056,.072,.853,'#9ea6a6')
            f.pane(0,v+.113,1.327,span,.062,'#e0e0d6')
            f.lines(0,span,v-.47,v+.134,1.336,n*2,.031,'#9fa6a6')


def _weimin(s):
    s.edit({59},_retire_weimin,'G114-photo-canopy')
    g = s.static
    g.begin('xy-r-G114')
    for side in (-1,1):
        f = Face(g,194+side*29.496,347,0,1)
        _weimin_wall(f,38.989,12,False)
        u=side*18.555
        f.box(u,16.181,.307,1.795,32.282,.73,'#d6d7d4')
        for k in range(8):
            f.box(u,2.468+3.953*k,.814,.709,.184,1.166,'#adb3b4')
        # Return of the three-metre-deep central projection.
        p = Face(g,194+side*10,348.5,side,0)
        p.pane(0,16.019,.18,3.001,31.711,'#d9dbd7')
        for k in range(3,8):
            p.box(0,(k+1)*3.968-.074,.682,3.026,.691,1.253,'#cdd2ce')
    f=Face(g,194,350,0,1)
    _weimin_wall(f,20,6,True)
    # Reflected daylight, vertical reveals and steel brackets are distinct in
    # the frontal archival photo and in the university's southeast oblique photo.
    f.box(0,5.965,.285,19.711,11.76,.141,'#263942')
    for side in (-1,1):
        f.box(side*9.717,6.166,.87,.572,12.042,1.565,'#d0d2cd')
        f.box(side*9.397,6.061,.973,.104,11.928,1.317,'#aeb6b4')
    for u in np.linspace(-9.218,9.218,9):
        f.box(u,5.993,.552,.127,11.7,.396,'#949d98')
        f.box(u,10.364,.738,.256,2.817,.773,'#d5d7d2')
    for y in (3.673,5.446,6.528,10.277,11.445):
        f.pane(0,y,.389,18.44,.097,'#122832')
    f.box(0,8.074,.727,18.44,2.182,.684,'#d5d4ce')
    f.lines(0,18.376,7.003,9.144,1.085,16,.023,'#989e9b')
    # Three individual raised letters sit above the glass canopy.
    for u,ch in zip((-5.056,0,5.056),'为民楼'):
        td_signs.text(g,ch,f.p(u,8.119,1.105),1.592,'#777456','south')
    _glazed_entry(f,11.846,.443,3.81,.536,6,'#8d9190','#273238')
    for u in (-7.619,7.619):
        f.box(u,2.899,.538,.171,5.347,.456,'#8f9590')
    f.box(0,5.269,2.516,20.233,.404,4.721,'#b9bfbe')
    f.box(0,5.346,4.891,20.37,.461,.112,'#d8d9d3')
    for u in (-8.792,-5.314,-2.068,2.068,5.314,8.792):
        f.bar((u,7.058,1.08),(u,5.471,4.583),.061,'#a3afb1')
    for u in np.linspace(-8.952,8.952,10):
        f.box(u,5.051,2.578,.021,.056,4.276,'#879394')
        for d in (1.428,3.65):
            f.box(u,5.033,d,.156,.051,.155,'#e9e5d4')
    f.box(0,.315,1.894,18.746,.248,2.591,'#a9aaa3')
    f.box(0,.245,3.519,18.986,.183,.731,'#b9b8af')
    # The top eyebrow, two light open rails and a low rooftop block can be
    # cross-checked against the overhead image. Roof equipment is left untyped.
    f.box(0,32.296,1.441,19.83,.421,3.591,'#c3c8c7')
    for side in (-1,1):
        x=194+side*14.15
        for y in (32.611,33.481):
            g.box(x,y,346.584,10.43,.211,.222,'#cdcfcb')
        for u in (-5.092,0,5.092):
            g.box(x+u,32.692,346.584,.217,1.718,.234,'#bfc5c2')
    g.box(194,32.753,331.415,29.112,2.021,7.337,'#b9bfba')
    g.box(194,33.843,331.415,29.514,.221,7.657,'#d0d2ca')
    for j in range(6):
        x=178.201-j*1.592
        g.box(x,32.213,337.503,1.131,.813,5.018,'#a7b3b0')
        g.box(x,32.701,337.503,1.188,.166,5.078,'#ced3c9')



def _court(s):
    # The roof panorama shows only the upper courtyard elevations. The west
    # street facade of G115 remains unaltered. Keep V4's staggered rooflights.
    g=s.static
    g.begin('xy-r-G115-interior')
    f=Face(g,157,308.31,1,0)
    f.pane(0,17.239,.191,30.971,13.113,'#d1d4ce')
    for j in range(3):
        y=14.043+j*3.419
        for k in range(11):
            u=(k-5)*2.528
            f.pane(u,y,.211,2.08,1.194,'#2d4149')
            f.pane(u,y+.092,.226,.069,1.071,'#616f73')
            f.pane(u,y-.6,.242,2.113,.072,'#a6b2af')
    f.box(0,23.879,.215,31.164,.304,.526,'#d8d8cd')
    g.begin('xy-r-G114-interior')
    f=Face(g,193.506,325,0,-1)
    f.pane(0,21.287,.192,72.985,20.898,'#d1d3cf')
    for j in range(5):
        y=13.651+j*3.805
        for i in range(17):
            u=(i-8)*4.102
            f.pane(u,y,.218,2.389,1.841,'#465865')
            f.pane(u,y+.162,.249,.069,1.667,'#88989b')
            f.pane(u,y+.594,.259,2.399,.052,'#839295')
            # Model the visible equipment as grouped banks only.
            if i in (0,1,2,8,9,14,15,16) or j==4:
                continue
            f.box(u+.367,y-.912,.533,1.113,.744,.591,'#c4c6c1')
            f.pane(u+.29,y-.93,.843,.721,.521,'#78817c')
            for k in (-1,0,1):
                f.pane(u+.29,y-.93+k*.132,.855,.723,.038,'#acb1a9')
    for u in (-24.573,-3.718,16.828,29.37):
        f.box(u,21.257,.417,.583,20.907,.664,'#b1b9b5')
    f.box(0,31.626,.342,73.193,.337,.638,'#d8dace')
    # The dark roof strip and raised rectangular light boxes on the north wing.
    g.begin('xy-r-G112-roof')
    f=Face(g,192.048,255,0,-1)
    f.blade(0,24.622,-6.582,6.573,78.163,'#878581')
    for u in (-27.803,-8.53,10.774):
        f.box(u,24.748,-.756,3.021,.225,2.074,'#bfc5bd')
        f.box(u,24.891,-.756,2.738,.098,1.794,'#c9d3cf')


# The axis, dimensions and row counts below are the existing V4 housing.py
# transforms, not a new estimate of storeys or a new property boundary.
_DAY = (
    (-188,365,48,16,27,18), (-239,347,45,16,17,15),
    (-281,337,37,16,11,9), (-341.5,336.4,42,16,-7,9),
    (-395,346,42,16,-15,15), (-438,360,46,16,-25,18),
    (-414,411,43,16,47,13), (-381,438.9,37,15.6,37,15),
    (-347,459,36,15.6,27,17), (-305,478,41,16,17,19)
)


def _dayun(s):
    g=s.static
    for num,(x,z,w,t,deg,rows) in enumerate(_DAY,1):
        g.begin('xy-r-SS'+str(130+num))
        angle=radians(deg)
        co,si=cos(angle), sin(angle)
        height=rows*3.22+.02 if num<=6 else rows*3.25+.7
        floor=(height-.06)/rows
        for side in (-1,1):
            f=Face(g,x,z,-si*side,co*side)
            # The cream projecting boxes and ledges already exist. Their dark
            # reveals and light louvres are seen on the ground-level close-up.
            for a in np.arange(-w*.5+3,w*.5-1.5,6.41):
                if 2<=num<=5 and side==1 and abs(a)<8:
                    continue
                if num>=7 and side<0 and abs(a-.347*w)<2.93:
                    continue
                for y in np.linspace(2.18,height-1.72,rows):
                    f.pane(a*side,y-.514,t*.5+.961,.854,.623,'#a99f80')
                    for ry in (-.159,.116):
                        f.pane(a*side,y-.514+ry,t*.5+.979,.82,.074,'#ddd7bc')
            if num>=7 and side<0:
                # Looking south over the north arc, the stair strip aligns with
                # the tall support beneath each curved crown.
                u=-.347*w
                f.box(u,height/2+.13,t/2+.514,5.414,height-.203,1.102,'#d6d8d6')
                for sign in (-1,1):
                    f.box(u+sign*1.851,height/2+.21,t/2+1.11,
                          1.773,height-.377,.608,'#e1e0d9')
                f.pane(u,height*.502,t/2+1.086,1.767,height-.447,'#a5aba6')
                for k in range(rows):
                    y=(k+.548)*floor
                    f.pane(u,y,t/2+1.109,1.352,1.747,'#425d67')
                    f.pane(u,y,t/2+1.13,.071,1.765,'#cdd3ce')
                    f.pane(u,y+.481,t/2+1.14,1.359,.06,'#d4d5ce')
                    f.pane(u,y-1.211,t/2+1.101,1.756,.069,'#838c8d')
                f.box(u,height+.099,t/2+1.062,5.68,.34,.827,'#bfc7c4')
            # A narrow sill at the base of each end stair window, above the
            # existing plinth. The two central end slots and joints are retained.
            end=Face(g,x,z,side*co,side*si)
            for k in range(rows):
                y=(k+.525)*height/rows
                for u in (-.692,.692):
                    end.pane(u,y-.744,w/2+.219,.769,.106,'#959d98')

        if 2<=num<=5:
            # Deep side windows and covers on the four low cross-wings.
            # No new building number is inferred from the repeated wing shape.
            front=Face(g,x,z,-si,co)
            for side in (-1,1):
                flank=Face(g,x,z,co*side,si*side)
                for row in range(9):
                    y=1.91+3.22*row
                    for v in (12.1,18.8,25.62):
                        u=-side*v
                        flank.pane(u,y-.39,8.054,.929,.747,'#999a8e')
                        for h in (-.207,0,.207):
                            flank.pane(u,y-.39+h,8.076,.898,.071,'#d4caae')
                        flank.blade(u,y-.981,6.972,8.113,1.298,'#aaa997')
                # Two vertical rows of small dark stair windows have a shallow
                # outer border and a projecting sill. V4 already contains glass.
                for row in range(9):
                    y=1.91+3.22*row
                    u=.83+side*.99
                    front.box(u,y-.812,31.618,.951,.09,.307,'#b6bdb9')
                    front.pane(u,y-.102,31.653,.036,1.161,'#8c9c98')
            front.box(0,29.326,31.201,14.41,.176,1.082,'#c9cfcb')
            front.pane(0,29.15,31.578,13.069,.147,'#929d9e')

    # Only the low crescent and the west face of the existing east wing are
    # touched. No extrapolation into the courtyard or the ground-level gardens.
    g.begin('xy-r-DY-crescent')
    arc=((-213,460),(-224,457),(-233,449),(-238,436),(-240,420),
         (-238,406),(-230,393),(-224,390))
    for i,((x,z),(X,Z)) in enumerate(zip(arc,arc[1:])):
        span=hypot(X-x,Z-z)
        f=Face(g,(x+X)/2,(z+Z)/2,Z-z,x-X)
        for y,h,d,t in ((.724,.341,.27,.683),(4.022,.542,.367,.921),
                        (7.751,.513,.433,1.019),(11.332,.468,.537,1.32)):
            f.box(0,y,d,span+.416,h,t,'#ccc5b0')
        for j in range(3):
            y=2.226+3.752*j
            f.pane(0,y,.182,span,2.765,'#365458')
            f.pane(0,y+.891,.223,span,.072,'#98a5a1')
            f.lines(0,span,y-1.376,y+1.356,.241,max(3,round(span/1.369)),.059,'#6f8787')
        n=max(1,round(span/6.17))
        for u in np.linspace(-span/2,span/2,n+1)[1:]:
            f.box(u,5.854,.498,.468,10.743,.692,'#c5c0af')
            f.box(u,10.882,.522,.863,.374,.907,'#b8b5a9')
        for y in (11.769,12.32):
            f.box(0,y,.203,span+.199,.086,.122,'#acaaa0')
        for u in np.linspace(-span/2,span/2,n*2+1)[1:]:
            f.box(u,11.956,.205,.071,.795,.08,'#999b94')
    # Narrow green stair bands and punched windows on the taller east slab
    # are visible above the crescent in the university courtyard panorama.
    f=Face(g,-178.5,417.5,-1,0)
    f.pane(0,31.421,.164,46.992,39.97,'#c6c6ba')
    for sign in (-1,1):
        u=sign*20.158
        f.pane(u,31.445,.184,4.659,39.793,'#5a8070')
        for k in range(13):
            f.pane(u,12.352+k*3.08,.214,4.675,.504,'#aab99c')
    for k in range(13):
        y=13.034+k*3.08
        for v in np.linspace(-15.579,15.579,12):
            f.pane(v,y,.193,1.469,1.498,'#547278')
            f.pane(v,y+.21,.209,1.501,.07,'#b9c0b9')
    f.box(0,51.471,.324,47.081,.463,.818,'#c9cbc1')


def _tech_fins(mat, vertices, lo, hi, mid):
    """Retire only the two front ranks of generic projecting fins and rails."""
    out = np.zeros(len(mid),dtype=bool)
    for z,ht in ((433,73.9),(480,99.0)):
        in_run = (((lo[:,0]>=282.81)&(hi[:,0]<=334.14))|
                  ((lo[:,0]>=377.81)&(hi[:,0]<=429.14)))
        # Include the end faces of the original .31 × .55 sections.
        top_or_bottom = (abs(hi[:,1]-(ht+.07))<.0015)|(abs(lo[:,1]+.07)<.0015)
        old_fin = ((np.minimum(abs(vertices[:,:,2]-(z-.605)),abs(vertices[:,:,2]-(z-.055)))<.0015).all(axis=1)&
                   (np.minimum(abs(vertices[:,:,1]+.07),abs(vertices[:,:,1]-ht-.07))<.0015).all(axis=1)&top_or_bottom)
        old_rail = (np.minimum(abs(vertices[:,:,2]-(z-.62)),abs(vertices[:,:,2]-(z-.04)))<.0015).all(axis=1)
        old_height = np.zeros(len(mid),dtype=bool)
        for y in (18.8,48.6,ht-12.8,ht-1.1):
            old_height |= (abs(abs(vertices[:,:,1]-y)-.33)<.0015).all(axis=1)
        out |= in_run&(old_fin|(old_rail&old_height))
    return out


def _tech_park(s):
    g=s.static
    s.edit({59},_tech_fins,'KJ104-north-fins')
    g.begin('xy-r-KJ104')
    for x in (308.5,403.5):
        side = 1 if x<356 else -1
        for z,ht,n,rows in ((433,73.9,28,18),(480,99,24,24)):
            f=Face(g,x,z,0,-1)
            pitch=51/n
            f.pane(0,ht/2,.174,51,ht-.128,'#354d5d')
            for j in range(rows):
                y=(j+.5)*ht/rows
                f.pane(0,y,.201,50.978,ht/rows-.777,
                       ('#455e6a','#4b6270','#435d70','#485f6c')[j%4])
                f.pane(0,y+.703,.217,50.989,.045,'#688392')
                if j and j%2==0:
                    f.box(0,y-ht/rows*.5,.263,51.016,.147,.263,'#839396')
            for k in range(n+1):
                u=(k-n*.5)*pitch
                f.pane(u,ht*.5,.231,.079,ht-.133,'#233f4d')
                # Each outer tower has a tall dark inset, four bays in from the edge.
                if z==433 and 13.7<side*u<20.787:
                    bottom=16.549
                    f.box(u,ht-3.622,.491,.196,7.265,.648,'#a4b0b1')
                    f.box(u,(bottom+37.894)/2,.491,.187,37.894-bottom,.628,'#9eabaa')
                    continue
                bottom=0.191 if k%2==0 else 16.188
                f.box(u,(ht+bottom)/2,.469,.166 if z==480 else .208,
                      ht-bottom+.104,.594,'#a4b1b5' if k%2 else '#b3bdbe')
            if z==480:
                # Facing south from the campus, the eastern tower is on the left.
                word='BEIHANG UNIVERSITY' if x>356 else 'NATIONAL SCIENCE PARK'
                f.box(0,96.231,.796,50.882,5.331,.123,'#536675')
                f.lines(0,50.798,93.612,98.891,.879,24,.139,'#88949c')
                td_signs.text(g,word,f.p(0,96.319,.905),26.862 if x>356 else 31.045,
                              '#eeecdc','north')
            else:
                u=side*17.94
                f.pane(u,52.091,.264,7.469,28.265,'#243e4c')
                for k in range(1,10):
                    f.pane(u,37.975+k*2.819,.284,7.392,.069,'#546b74')
                for v in (-3.776,3.776):
                    f.box(u+v,52.082,.419,.26,28.476,.471,'#6a7f87')
                for h in (37.918,66.277):
                    f.box(u,h,.451,7.818,.185,.547,'#b2bcba')
                f.box(0,16.114,.415,51.167,.457,.883,'#a9b7b7')
                for k in range(15):
                    v=(k-7)*2*pitch
                    f.box(v,8.023,.768,.328,15.863,.525,'#9faeaf')
    # Recessed glazed bridge between the shorter front towers.
    f=Face(g,356,439,0,-1)
    f.pane(0,8.236,.18,43.831,16.024,'#364f54')
    for i in (-1,1):
        f.box(i*15.501,7.438,.469,.487,14.493,.951,'#b2b6b1')
    for y in (5.166,11.32,14.267):
        f.box(0,y,.396,43.935,.415,1.019,'#9ba8a8')
    f.lines(0,43.647,5.473,11.085,.273,18,.11,'#748381')


def _vision(s):
    # Vision Hotel. The north and west faces can be identified together from
    # the new main building roof. Keep the V4 model height unchanged.
    g=s.static
    g.begin('xy-r-KJ103')
    for north in (True,False):
        f=Face(g,475.5,298,0,-1) if north else Face(g,437,315,-1,0)
        L=77.01 if north else 34.01
        a,b=(-32.722,37.58) if north else (-16.57,16.183)
        n=16 if north else 6
        pitch=(b-a)/n
        c=(a+b)/2
        f.pane(0,43.654,.632,L,86.965,'#364f5d')
        # Clear and opaque horizontal bands turn the corner.
        f.box(c,47.23,.662,b-a,65.178,.149,'#d5d7d0')
        f.box(0,83.498,.608,L+.052,7.699,.263,'#37566b')
        for y in (80.911,84.136,86.474):
            f.pane(0,y,.771,L,.117,'#274557')
        f.lines(0,L,79.724,87.321,.793,82 if north else 38,.109,'#273d4c')
        if north:
            f.pane(-35.65,47.113,.757,5.778,65.648,'#304c5c')
            f.lines(-35.649,5.577,14.47,79.843,.791,7,.085,'#637881')
        for top,count,low,high in ((False,8,14.913,44.792),(True,7,50.228,79.724)):
            for i in range(count):
                h=(high-low)/count
                y=low+(i+.5)*h
                for k in range(n):
                    u=a+pitch*(k+.5)
                    width=pitch*(.708 if north else .813)
                    f.pane(u,y,.756,width+.129,h*.697,'#7e8e8e')
                    f.pane(u,y,.779,width,h*.65,'#405e71' if (i+k)%3 else '#4d6979')
                    f.pane(u,y+h*.247,.804,width,.083,'#233e4c')
                    f.pane(u+width*.326,y,.815,.095,h*.644,'#1e3947')
                    f.fin(u-width/2,y-h*.328,y+h*.328,.772,.973,'#a3b0ad')
                    f.blade(u,y-h*.331,.775,.968,width+.087,'#c3c8bf')
                f.pane(c,y-h*.487,.759,b-a,.026,'#b4b8b1')
        start=a+pitch*12 if north else a
        if north:
            for k in range(12):
                u=a+(k+.5)*pitch
                f.pane(u,47.485,.788,pitch*.716,4.71,'#537386')
                f.pane(u,48.316,.808,pitch*.716,.096,'#2d4455')
        middle=(start+L/2)/2
        size=L/2-start
        f.box(middle,47.408,1.028,size+.118,5.258,.952,'#3d6375')
        for y in (44.81,50.053):
            f.box(middle,y,1.021,size+.141,.468,1.148,'#727c7c')
        f.lines(middle,size,45.052,49.848,1.517,22 if north else 38,.103,'#213e4e')
        f.pane(middle,47.713,1.53,size,.083,'#203847')
        f.pane(0,7.435,.778,L,14.498,'#263f4a')
        f.lines(0,L,.241,14.469,.818,63 if north else 28,.091,'#657779')
        f.box(0,14.657,.889,L+.192,.371,.831,'#b3bcb6')
        if not north:
            f.box(-16.659,47.435,.58,1.687,65.185,.439,'#59788b')
    # Narrow projecting north-west awning with its two diagonal ties.
    f=Face(g,452.337,298,0,-1)
    f.pane(0,7.244,.848,27.638,14.198,'#253e45')
    for u in (-13.549,-7.015,0,6.969,13.427):
        f.box(u,7.397,1.089,.467,14.438,1.002,'#68787b')
    f.box(0,4.953,3.111,15.652,.394,5.917,'#838c89')
    f.box(0,4.776,6.049,15.739,.261,.148,'#bbc3ba')
    for u in (-5.932,0,5.932):
        f.bar((u,7.386,.982),(u,5.109,5.754),.074,'#949e9a')
    # Corner mullion closes the glazed belt between the two new elevations.
    g.box(436.417,47.439,297.379,1.324,5.37,1.374,'#55778a')
    g.box(436.595,47.192,297.573,.891,65.211,.962,'#78929a')


def build(s):
    if s.key!='xueyuan':
        return []
    check=json.loads(EVIDENCE.read_text(encoding='utf-8'))
    _twelve(s)
    _weimin(s)
    _court(s)
    _dayun(s)
    # PT101 keeps the legacy viewpoint. observed_air replaces its complete south front.
    _tech_park(s)
    _vision(s)
    return [dict(id=v['id'], title=v['title'], description=v['description'],
                 url=check['sources'][v['source']]['url'], eye=v['eye'],
                 target=v['target'], fov=v['fov'], code=v['code'])
            for v in check['views']]
