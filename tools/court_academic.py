"""No. 3 lecture building, Xueyuan Road. See evidence/court-academic.json.

Keep the existing articulated bronze doors, stone treads and local axis.
Replace the V3 storey shells together: the centre and the two wings have
different floor counts. Each roof is supported on its own wall.
"""
from pathlib import Path
from math import pi, atan2, sin, cos
import json
import numpy as np
from refine_xy import Face
from sitekit import rect
from court_trim import (kits, canopy, course, rainpipe, STONE, BASE, LIGHT, EDGE,
                        FRAME, GLASS, TEAK, RAFTER, GOLD)

REC=json.loads((Path(__file__).resolve().parents[1]/'evidence/court-academic.json').read_text('utf8'))
CX,CZ=402.6,-390.6
S=-382.6
WALL='stone:#ded6c6'
PANELS='stone:#e6dece'
LINE='#b5aa98'
DARK='#332e2b'
PITCH=4.38


def _remove(s):
    expected={2:10,9:3466,25:72,27:4164,28:9360,29:288,30:7272}
    def test(m,t,l,h,c):
        x,y,z=l.T
        X,Y,Z=h.T
        mark=(x>342.49)&(X<462.71)&(z>-409.9)&(Z<-371.19)&(y>-.1)&(Y<17.39)
        if m==9:
            # Keep exactly three solid steps plus the 0.93 m platform.
            mark&=~((x>387.5)&(X<417.7)&(z>-383.84)&(Z<-372.25)&(Y<.941)&(np.abs(t[:,:,1]-.65)>.001).all(1))
        return mark
    start=len(s.strip)
    s.edit(expected,test,'courts | three distinct classroom roofs, walls and doors')
    found={i:sum(q['removed'] for q in s.strip[start:] if q['mat']==i) for i in expected}
    assert found==expected,found


def _window(g):
    f=Face(g,0,0,0,1)
    f.box(0,0,.066,3.019,2.589,.155,FRAME)
    # Warm returns project in front of the glazing. Transoms are close to
    # the upper quarter of the opening, not full-height regular stripes.
    f.pane(0,0,.159,2.841,2.432,GLASS)
    f.pane(-.707,.946,.171,1.327,.488,'pane:#526775')
    f.pane(.711,.945,.171,1.332,.488,'pane:#5d737f')
    f.pane(-.458,-.272,.175,.809,1.664,'pane:#3c5260')
    for i in (-1,0,1):
        u=i*.896
        f.pane(u,-.25,.201,.062,1.867,'#302c29')
    f.pane(0,.942,.2,.066,.562,FRAME)
    for y in (.647,-1.078):
        f.box(0,y,.178,2.889,.078,.081,FRAME)
    for sign in (-1,1):
        f.box(sign*1.521,0,.14,.101,2.744,.335,STONE)
        f.box(sign*1.45,0,.219,.046,2.513,.088,EDGE)
    f.box(0,-1.327,.174,3.201,.106,.528,BASE)
    f.box(0,1.333,.121,3.167,.119,.329,STONE)


def _attic(g,red):
    f=Face(g,0,0,0,1)
    f.box(0,0,.067,1.577,1.983,.172,TEAK)
    f.pane(0,0,.171,1.448,1.831,'#432d29' if red else 'pane:#405869')
    if red:
        # Pierced squares on a dark recessed backing, not a red rectangle.
        for j in range(-3,4):
            f.box(j*.228,0,.201,.049,1.832,.083,'#934936')
        for j in range(-4,5):
            f.pane(0,j*.216,.251,1.434,.052,'#ad624d')
    else:
        f.pane(0,.681,.182,1.399,.421,'pane:#5a6c76')
        f.box(0,.467,.217,1.491,.071,.085,FRAME)
        f.pane(.003,-.233,.219,.06,1.369,FRAME)
        f.pane(.012,.692,.225,.041,.364,FRAME)
    for sign in (-1,1):
        f.box(sign*.822,0,.119,.085,2.01,.251,LIGHT)
    f.box(0,-1.021,.142,1.75,.119,.389,STONE)


def _row(s,f,points,y,scale=1,cloud=True):
    yaw=atan2(-f.nx,f.nz)
    for u in points:
        s.place('Lecture halls | bronze windows',*f.p(u,y,0),yaw,scale)
        if cloud:
            d=y+1.951
            f.box(u,d,.036,2.917*scale,.961,.073,PANELS)
            for pt in (-.467,.469):
                f.pane(u,d+pt,.085,2.884*scale,.021,LINE)
            s.place('Lecture halls | cloud',*f.p(u,d,.087),yaw,.94*scale)


def _ribs(f,at,top,width=.375):
    for a in at:
        f.box(a,(top+.428)*.5,.094,width,top-.428,.305,STONE)
        for y in np.arange(1.061,top-.188,1.056):
            f.pane(a,y,.258,width-.013,.022,LINE)
        f.box(a,top-.04,.137,width+.172,.168,.359,LIGHT)


def _roof(g,x,z,w,d,y):
    g.box(x,y-.033,z,w+.027,.192,d+.028,'stone:#bdb7a6')
    g.box(x,y+.053,z,w-.17,.098,d-.161,'#a4a190')
    for sign in (-1,1):
        g.box(x,y+.102,z+sign*(d*.5-.025),w+.148,.141,.238,STONE)
        g.box(x+sign*(w*.5-.029),y+.1,z,.231,.149,d-.197,STONE)


def _main(s):
    g=s.static
    g.begin('Court halls | three-storey wings below fourth storey')
    g.box(CX,8.458,CZ,87.576,17.219,15.992,WALL)
    _roof(g,CX,CZ,87.58,16.01,17.062)
    for n in (-1,1):
        f=Face(g,CX,CZ+n*8.,0,n)
        f.box(0,.294,.071,87.371,.804,.216,BASE)
        f.box(0,.717,.124,87.407,.099,.261,STONE)
        _ribs(f,[(k+.5)*PITCH for k in (-10,-8,-6,-4,3,5,7,9)],13.064,.451)
        for side in (-1,1):
            rainpipe(f,side*25.865,-.11,16.507,.362)
        for y in (.843,4.183,4.448,4.966,8.229,8.463,8.972,12.389):
            if y<8.48 and n>0:
                for sign in (-1,1):
                    f.pane(sign*28.306,y,.014,30.647,.02,LINE)
            else:
                f.pane(0,y,.014,87.548,.02,LINE)
        for j,y in enumerate((2.487,6.454,10.46)):
            points=[PITCH*k for k in range(-9,10) if n<0 or j==2 or abs(k)>3]
            _row(s,f,points,y,1.,j<2)
        # Paired lattice inserts surround the central six panes. At the
        # last bays of the return the archival side view shows dark grilles.
        for k in range(-20,20):
            u=PITCH*.5*(k+.5)
            grille=(n==1 and abs(k+.5) in (3.5,4.5,17.5,18.5))
            s.place('Lecture halls | '+('square lattice' if grille else 'short opening'),
                    *f.p(u,14.645,.026),0 if n>0 else pi)
        for k in (-16,-10,-6,6,10,16):
            f.box(k*PITCH*.5,14.718,.253,.154,3.24,.316,STONE)
        f.box(0,12.922,.146,87.659,.377,.565,STONE)
        f.box(0,13.161,.217,87.722,.152,.712,LIGHT)
        f.pane(0,13.312,.066,87.331,.062,BASE)
        course(f,87.577,17.121,1.121,.092)
    for sign in (-1,1):
        f=Face(g,CX+sign*43.785,CZ,sign,0)
        for k in range(7):
            s.place('Lecture halls | square lattice' if k in (0,6) else 'Lecture halls | short opening',
                    *f.p((k-3)*2.16,14.631,.014),-sign*pi/2,.964)
        course(f,15.948,17.117,1.124,.092)
        # The two lower roofs now *touch* their supporting walls.
        x=CX+sign*51.6
        g.box(x,6.46,CZ,15.69,13.268,37.226,WALL)
        _roof(g,x,CZ,15.74,37.244,13.088)
        for nx,nz in ((sign,0),(-sign,0),(0,-1),(0,1)):
            outer=nx==sign
            inner=nx==-sign
            f=Face(g,x+nx*7.846,CZ+nz*18.614,nx,nz)
            width=37.228 if nx else 15.692
            if inner:points=[-15.877,-10.809,10.809,15.877]
            elif outer:points=[-16.08,-11.73,-7.01,-2.347,2.347,7.01,11.73,16.08]
            else:points=[-5.283,-1.773,1.773,5.283]
            if inner:
                spans=[(-13.317,10.591),(13.317,10.591)]
            else:spans=[(0.,width-.014)]
            for centre,span in spans:
                f.box(centre,.298,.065,span,.799,.218,BASE)
                f.box(centre,.694,.133,span+.036,.109,.267,STONE)
                for y in (1.088,4.069,4.678,8.18,8.616,12.032):
                    f.pane(centre,y,.015,span,.022,LINE)
                a,b=centre-span/2+.372,centre+span/2-.372
                _ribs(f,[a,b],12.426,.445)
                face=Face(g,*np.asarray(f.p(centre,0,0))[[0,2]],nx,nz)
                course(face,span,13.068,.753,.059)
            for j,y in enumerate((2.487,6.452,10.423)):
                bays=points
                if outer and sign<0 and j<2:
                    # Leave a blank reveal where the bridge meets the wing.
                    bays=[q for q in points if abs(q)<1.5 or abs(q)>4.6]
                _row(s,f,bays,y,.884 if nx else .816,j<2)
            if nx:
                rainpipe(f,-17.317,-.105,12.578,.402)
                rainpipe(f,17.317,-.105,12.578,.402)
            if outer and sign<0:
                f.box(.592,6.798,.107,4.269,3.527,.226,STONE)
                for side in (-1,1):
                    f.box(.592+side*2.757,2.398,.062,.705,4.627,.196,LIGHT)

def _tablet(f,u):
    # The brass characters are readable on the facilities team's close-up.
    # Show two fine rings, not a fabricated transcription of the tiny seal.
    f.box(u,4.184,7.589,.566,2.119,.071,'#a87754')
    f.pane(u,4.184,7.627,.504,2.038,'#413634')
    for i,ch in enumerate('三号楼'):
        f.g.label(ch,f.p(u,4.527-i*.473,7.647),.315,'#d3a477','south')
    for rad in (.157,.121):
        for k in range(18):
            def at(i):
                a=i*2*pi/18
                return (u+cos(a)*rad,4.931+sin(a)*rad,7.643)
            f.bar(at(k),at(k+1),.0096,'#ba8e66',4)


def _portico(s):
    g=s.static
    g.begin('Court halls | portico and plinth of No. 3')
    f=Face(g,CX,S,0,1)
    f.box(0,4.438,.027,26.513,7.249,.17,STONE)
    for u in (-10.5,-3.5,3.5,10.5):
        f.box(u,4.514,7.012,.951,7.164,1.,STONE)
        f.box(u,7.768,7.01,1.096,.292,1.153,LIGHT)
        f.box(u,4.437,.416,1.027,7.107,.76,WALL)
        # Beams return from the front piers to the recessed door plane.
        f.box(u,7.741,3.644,.793,.612,6.254,STONE)
        for side in (-1,1):
            for j in range(4):
                length=.353+j*.275
                f.box(u,7.08+.095*j,3.603+side*(2.999-length*.5),
                      .653,.097,length,STONE)
    for c in (-7,0,7):
        f.box(c,5.317,.084,5.188,3.447,.095,DARK)
        f.pane(c,5.554,.133,4.644,2.844,'pane:#30454a')
        f.box(c,3.982,.202,5.187,.339,.284,PANELS)
        f.box(c,7.156,.149,5.421,.229,.233,STONE)
        for side in (-1,1):
            f.box(c+side*2.486,5.603,.16,.194,2.963,.223,TEAK)
            f.box(c+side*2.806,4.464,.147,.491,7.127,.293,STONE)
            for k in range(2):
                f.pane(c+side*(1.946+.121*k),5.609,.157,.044,2.407,FRAME)
        for y in (4.531,6.632):
            f.pane(c,y,.162,4.306,.038,'#776449')
        f.pane(c,5.603,.174,.047,2.833,FRAME)
        # Three ceiling lights lie in the recessed soffit.
        xx,_,zz=f.p(c,0,4.411)
        g.disk(xx,zz,.147,7.986,'#5e574c',10)
        g.disk(xx,zz,.113,7.969,'#f3e4c7',10)
    for sign in (-1,1):
        s.place('Lecture halls | screen',*f.p(sign*11.039,3.801,.167),0,1.475)
        f.box(sign*12.412,4.516,.219,.242,7.097,.579,BASE)
        f.box(sign*13.498,6.987,.16,.481,12.295,.326,STONE)
        # The flank bays sit just outside the shadow of the roof.
        for j,y in enumerate((2.458,6.521)):
            f.box(sign*14.963,y,.103,1.887,2.582,.206,FRAME)
            f.pane(sign*14.963,y,.217,1.748,2.43,GLASS)
            f.pane(sign*14.963,y+.697,.229,1.748,.076,FRAME)
            f.pane(sign*14.963,y,.242,.064,2.43,FRAME)
            f.box(sign*14.963,y-1.327,.159,2.005,.106,.494,BASE)
        # Replace the two unlettered placeholder plaques with one actual
        # plaque on the inner right pier and stone faces on the outer pair.
        f.box(sign*10.496,4.268,7.551,.942,2.981,.064,WALL)
        for k in range(3):
            f.pane(sign*10.496,3.93+k*.994,7.591,.922,.02,LINE)
    _tablet(f,3.5)
    f.box(0,7.736,7.089,26.842,.517,1.117,STONE)
    f.box(0,8.049,7.268,27.128,.167,1.133,LIGHT)
    canopy(s,f,28.086,8.139,7.766,9.023,.418)
    # Broad low wing plinths flank the central stair.
    for sign in (-1,1):
        f.box(sign*13.338,.522,9.27,3.809,.872,1.769,BASE)
        f.box(sign*13.338,.967,9.286,3.967,.105,1.912,STONE)
        f.box(sign*13.41,.624,10.201,3.793,.462,.062,'stone:#aba090')


def _conifer(g):
    # A discontinuous crown bent at the tips rather than stacked cones.
    # Reuse the same mesh at four orientations. Keep the apron visible.
    rng=np.random.default_rng(304)
    g.post(0,0,-.16,6.68,.149,'#584937',9)
    g.post(0,0,6.63,14.464,.088,'#665345',6)
    leaves=['#3e5637','#395437','#4a653e','#496343','#4e6a42','#60794b','#6b8151','#506641']
    for j in range(22):
        y=1.812+.567*j
        reach=(1.041-.03*(j-3))*(.54+.46*min(1.,(22-j)/7.5))*1.764
        g.orb(0,y+.328,0,reach*.611,.67,reach*.598,'carved:#385336',7,4)
        for k in range(7):
            angle=(k+j*.393)*2*pi/7+rng.uniform(-.148,.15)
            r=reach*rng.uniform(.781,1.29)
            a,b=cos(angle),sin(angle)
            end=y+rng.uniform(-.08,.245)
            g.pipe((0,y+.113,0),(.913*r*a,end,.913*r*b),.022,'#584c39',4)
            for n in range(8):
                u= .31+n*.085
                turn=angle+(-1 if n%2 else 1)*rng.uniform(.354,1.126)
                width=r*(.24-.011*n)
                length=r*(.462-.018*n)
                h=y+(end-y)*u+.102
                X,Z=u*r*a,u*r*b
                dx,dz=cos(turn),sin(turn)
                tip=(X+dx*length,h+rng.uniform(.148,.371),Z+dz*length)
                verts=[(X-.193*a,h-.119,Z-.19*b),tip,
                       (X+dx*length*.44+dz*width,h-.055,Z+dz*length*.44-dx*width),
                       (X+dx*length*.44-dz*width,h-.012,Z+dz*length*.44+dx*width),
                       (X+dx*length*.41,h+.278,Z+dz*length*.41)]
                g.raw(verts,[(0,4,2),(0,3,4)],leaves[int(rng.integers(5))])
                g.raw(verts,[(4,1,2),(1,4,3)],leaves[int(rng.integers(2,8))])
                g.raw(verts,[(0,2,1),(0,1,3)],leaves[int(rng.integers(3))])


def _approach(s):
    g=s.static
    g.begin('Court halls | clipped shrubs, conifers and inverted U lights')
    s.kit('Lecture halls | slender cedar',_conifer)
    # The old axial path already reaches the middle of the stair. Extend
    # the narrow sides only and retain both existing path-light locations.
    for sign in (-1,1):
        x=CX+sign*13.482
        g.poly(rect(x-2.365,-372.456,x+2.365,-368.172),.165,'walk:#bdb6a8',.346)
        for z in (-371.938,-370.995,-370.052,-369.109):
            g.flat(x,z,4.623,.022,.178,'#958f82')
        g.box(CX+sign*15.791,.026,-370.158,.163,.344,4.284,BASE)
        for j,u in enumerate((21.2,33.325)):
            # Position estimated from the two visible side lawns. Keep the
            # first pair clear of the facade and the central sight line.
            s.place('Lecture halls | slender cedar',CX+sign*u,-.127,-376.73+j*.716,.634+j*sign,.888+j*.056)
        for j,(u,z,r) in enumerate(((18.965,-376.778,1.23),(22.694,-375.737,1.062),
                 (23.733,-376.182,.778),(32.314,-379.791,.839),(34.531,-379.813,.926),
                 (39.265,-375.726,1.076),(40.471,-375.373,.913))):
            s.place('Lecture halls | boxwood',CX+sign*u,-.144,z,1.746*j*sign,r)
        for j,u in enumerate((17.681,26.893,37.741)):
            s.place('Lecture halls | path light',CX+sign*u,-.139,-372.74-.372*j,.982*sign)
        # A low clipped hedge along the foot of the façade.
        for j in range(52):
            u=15.53+.534*j
            g.orb(CX+sign*u,.196+.026*sin(j*1.045),-381.497+.028*cos(j*2.47),
                  .536,.401,.469,['#40562f','#4a6335','#445f34','#496231'][j%4],6,3)


def build(s):
    assert s.key=='xueyuan'
    _remove(s)
    kits(s)
    s.kit('Lecture halls | bronze windows',_window)
    s.kit('Lecture halls | short opening',lambda g:_attic(g,False))
    s.kit('Lecture halls | square lattice',lambda g:_attic(g,True))
    _main(s)
    _portico(s)
    _approach(s)
    s.notes.append(dict(section='No. 3 lecture hall | 4 + 3 storeys',evidence='evidence/court-academic.json',
              centreY=17.062,wingY=13.088,savedLandingFaces=48,originalDoorLeaves=12))
    return entries()


def catalog(byid,add,ref,pose):
    b=byid['L103']
    for k,src in REC['sources'].items():
        ref('HALL3.'+k,src['title'],src['url'],src['note'],src['date'])
        b['sourceIds'].append('HALL3.'+k)
    b['bounds']=[343.158,-409.214,462.042,-371.992]
    b['top']=17.235
    b['facade']='三组木色门扇上方有亮窗，廊柱立着三号楼竖牌。檐下有层叠托架，顶层短窗间嵌有红色方格。'
    b['roof']='工字平面，中部四层，两翼各三层。西侧与四号楼相接，纵廊通往主北。'
    b['limits']='中部高度据总务部资料。柱距、檐口起翘、翼楼窗数及绿化位置根据竣工照和全景估读，背面细节为近似。'
    b['foot']=[dict(shell=[[343.158,-409.214],[358.84,-409.214],[358.84,-398.596],
                           [446.36,-398.596],[446.36,-409.214],[462.042,-409.214],
                           [462.042,-371.992],[446.36,-371.992],[446.36,-382.604],
                           [358.84,-382.604],[358.84,-371.992],[343.158,-371.992]])]


def entries():
    shots=[
    ('facade','三号楼南立面',[402.6,7.929,-382.451],[402.906,3.193,-352.527],51,1.361,
     '三组门上各有一扇分格亮窗。成对的红色格窗分列在顶层六扇短窗两边。'),
    ('sign','三号楼竖牌与门窗',[406.273,4.341,-375.136],[404.356,2.464,-369.71],48,1.11,
     '从南门外看，楼牌挂在靠中间的右柱。金属色窄边围着深色底板，三个字竖排。'),
    ('eaves','三号楼挑檐与托架',[402.951,7.967,-375.414],[411.376,3.929,-368.743],46,1.331,
     '门廊两端的檐口微微上扬。深色端头和浅色椽底交替延伸至转角。'),
    ('crown','三号楼顶层格窗',[412.516,14.609,-382.754],[407.629,12.113,-369.947],39,1.37,
     '顶层的红格窗比下面的大窗窄，窗下有两道水平石线。'),
    ('wing','三号楼东翼转角',[447.854,9.28,-379.691],[471.841,15.533,-349.466],49,1.39,
     '东翼有三层窗，屋面低于中部一层。侧翼和中间的檐口分别收边。'),
    ('lawn','三教门前草坪',[386.033,3.23,-377.978],[372.178,1.472,-371.463],60,1.249,
     '草坡边能看到倒 U 形矮灯、球状灌木和较高的树。株数与间距按照片估读。'),
    ('west','三号楼西翼与连廊',[347.431,10.537,-388.847],[331.237,20.79,-361.712],44,1.312,
     '西翼下方接三、四号楼横廊，抬高的中部在它后面。')]
    return [dict(id='L103',code='refine-obs-courtacademic-'+k,title=title,target=t,eye=e,fov=fov,aspect=ratio,
                 description=text,url=REC['sources']['work']['url'],sourceTitle=REC['sources']['work']['title'])
            for k,title,t,e,fov,ratio,text in shots]
