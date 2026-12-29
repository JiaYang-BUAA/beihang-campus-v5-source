"""Exterior of Hangzhou's south sports complex, metres in the V5 survey frame.

The ten pairs of light and shaded strips are sampled on a common cross-section:
0 is the track-side sill, 1 the west eave, 2 the east eave, 3 the garden sill.
As the section moves south the exposed ribs rise from the west wall, sweep across
the roof, then turn down towards the garden. No interior layout is represented.
"""
from collections import Counter
from math import cos, exp, log, pi, sin
from types import SimpleNamespace
import numpy as np
from sitekit import Geometry, ROOT, read, rect
from site_dining import Face
import extra_hz
import observed_south

FILE = 'evidence/field-hz.json'
SOURCE = read(ROOT / FILE)['sources']
W, E = -183.43, -107.14
N, S = 268.62, 431.42
C = (W+E)*.5
FLOOR = 5.95
N_ROOF = N+.308*(21.36-FLOOR)
S_SILL = 424.56
H_SOUTH = 26.39
AL = '#c9cfd2'
METAL = '#9eaaae'
WHITE = '#e2e4e2'
SHADOW = '#354750'
FRAME = '#82969e'


def _retire(s):
    """Preserve the north pool aperture, stairs, east ground glazing details
    and the offset canopy while replacing the envelope and western plinth.
    """
    start=len(s.strip)
    def inside(m,t,l,h,c):
        x=c[:,0]
        zone=(l[:,0]>-187)&(h[:,0]<-103.9)&(l[:,2]>268.48)&(h[:,2]<431.72)
        if m in (34,36,40):
            return zone & (l[:,2]>423.5)
        if m==37:
            return zone & (l[:,2]>423.5)&(h[:,1]>4.1)
        if m==72:
            return zone & (l[:,1]>5.94)
        if m==71:
            return zone & (h[:,0]<-182.9)&(h[:,1]<5.92)
        if m==15:
            return zone & (h[:,1]<6.04)&((x<-182)|(l[:,2]>423.57))
        if m==16:
            return zone & ((h[:,0]<-181)|(l[:,0]>-108))
        roof=(l[:,1]>19.885)&(l[:,2]>273.12)&((h[:,2]>278.8)|(l[:,1]>20.81))
        low=(l[:,0]>-184.5)&(h[:,0]<-180)&(h[:,1]<6.02)
        mass=((abs(t[:,:,0]-W)<.005)|(abs(t[:,:,0]-E)<.005)).all(1)
        mass &= ((abs(t[:,:,2]-N)<.005)|(abs(t[:,:,2]-423.62)<.005)).all(1)
        mass &= (h[:,1]<6.01)
        tip=(l[:,0]>-108)&(h[:,0]<-106.20)&(l[:,2]>423.88)&(h[:,1]<6.02)
        return zone & (roof|low|mass|tip)
    s.edit({15,16,34,36,37,40,70,71,72},inside,'Hangzhou | replace old sports shell and track facade')

    # Regenerate the three small earlier details in isolation. Compare complete
    # vertex arrays; never trim a stair, canopy support or adjacent tree by a box.
    old,removed = Counter(),Counter()
    for callback in (observed_south._seams,extra_hz.side,extra_hz.canopy):
        g=Geometry(s.key)
        callback(SimpleNamespace(static=g,d=s.d,b=s.b,protect=lambda *_:None))
        for material,chunks in g.parts.items():
            for block in chunks:
                lo=block.min((0,1))
                hi=block.max((0,1))
                if callback is extra_hz.side and not (hi[0]<-178. or (lo[0]>-110. and lo[2]>423.55 and hi[1]>.62)):
                    continue
                if callback is extra_hz.canopy and hi[1]<7.735:
                    continue
                old[material,block.tobytes()]+=1
                removed[g.section]+=len(block)
    g=s.static
    for material in {m for m,k in old}:
        keep=[]
        for block in g.parts[material]:
            k=material,block.tobytes()
            if old[k]:
                old[k]-=1
            else:
                keep.append(block)
        if keep:
            g.parts[material]=keep
        else:
            g.parts.pop(material,None)
    if sum(old.values()):
        raise ValueError('Unexpected previous sports surface geometry')
    for key,n in removed.items():
        g.stats[key]-=n
    return {str(r['mat']):r['removed'] for r in s.strip[start:]},dict(removed)


def _logistic(t):
    return 1./(1.+exp((.399-t)/.066))


LOW, HIGH = _logistic(0.), _logistic(1.)


def _sweep(t):
    return (_logistic(t)-LOW)/(HIGH-LOW)


def _section(t):
    """Fit the smooth height run to the track panorama, with a low northern
    shoulder and a straighter southern rim. Both gable profiles stay planar.
    """
    h=21.36+(H_SOUTH-21.36)*(t*t*(3.-2.*t))
    curve=sin(pi*t)
    west=exp(-((t-.282)/.215)**2)*curve
    east=exp(-((t-.655)/.233)**2)*curve
    top_w=h+curve*(2.91*exp(-((t-.73)/.246)**2)-3.54*exp(-((t-.182)/.198)**2))
    top_e=h+curve*(1.67*exp(-((t-.625)/.249)**2)-2.53*exp(-((t-.25)/.225)**2))
    q=_sweep(t)
    if abs(q*10-round(q*10))<1.e-10:
        q=round(q*10)*.1
    return (t,q,west,east,top_w,top_e)


def _point(row,r):
    t,q,west,east,hw,he=row
    if abs(r-round(r))<1.e-10:
        r=float(round(r))
    f = min(1.,r,3.-r)
    z = (N+(S_SILL-N)*t)*(1.-f)+(N_ROOF+(S-N_ROOF)*t)*f
    w = W+5.12*west
    e = E-4.71*east
    # The ribs are strongest where the diagonal lands on a long wall.
    p=(r-q)*10
    fold = (1.-abs(p%2.-1.)) if .00001<p<19.99999 else 0.
    if 1.<=r<=2.:
        u=r-1.
        x=w+(e-w)*u
        y=hw+(he-hw)*u+sin(pi*t)*.88*sin(pi*u)
        y+=fold*(.53+.46*sin(pi*u))*sin(pi*t)
        return np.array((x,y,z))
    sign= -1 if r<1 else 1
    amp = west if sign<0 else east
    u = q if sign<0 else 1.-q
    # The exposed lower screen stays almost vertical. The upper return
    # progressively rolls inward from the moving junction.
    k=max(0.,(f-u)/max(1.-u,.000001))
    retreat=(w-W if sign<0 else E-e)*k**1.52
    x = (W if sign<0 else E)+sign*(.41*(1.-f)-retreat)
    y = FLOOR+((hw if sign<0 else he)-FLOOR)*f
    lip=min(1.,(1.-f)*8.)
    x+=sign*fold*(.18*sin(pi*t)+1.37*amp)*lip
    y+=fold*.53*sin(pi*t)*(1.-lip)
    return np.array((x,y,z))


def _stations():
    # Include every crossing of a rib and either eave. No eye-sized slivers
    # appear when a fold changes from a vertical surface to the roof.
    rows=list(np.linspace(0.,1.,75))
    rows.extend(np.linspace(.23,.61,34))
    for j in range(1,10):
        r=LOW+(HIGH-LOW)*j*.1
        q=.399+.066*log(r/(1.-r))
        rows=[t for t in rows if abs(t-q)>.00145]
        rows.append(q)
    out=[]
    for t in sorted(rows):
        if not out or t-out[-1]>.0013:
            out.append(float(t))
    return [_section(t) for t in out]


def _span(row,lo,hi,a,b):
    x=max(lo,min(hi,a))
    X=max(lo,min(hi,b))
    return _point(row,x),_point(row,X)


def _joint(g,a,b,face,heavy=False):
    # Flush, narrow joints are centred over an actual seam of the shell. The
    # north bevel and the high eave turn both follow their own grid lines.
    if np.linalg.norm(a-b)<.184:
        return
    shift=np.array([(-.036,0.,.036)[face],.034 if face==1 else 0.,0.])
    width=np.array([0.,0.,.036 if heavy else .014])
    g.quad(a+shift-width,b+shift-width,b+shift+width,a+shift+width,
           '#929b9f' if heavy else '#adb4b8' if face==1 else '#858e97')


def _skin(g):
    rows=_stations()
    g.begin('hz-halls-rolled-envelope')
    for j,(r0,r1) in enumerate(zip(rows,rows[1:])):
        t,q=r0[:2]
        Q=r1[1]
        # Extend one folded material continuously over all three connected
        # halls. The intersections with both eaves are real shared edges.
        for k in range(20):
            for face in range(3):
                low,high=face,face+1
                if q+k*.1>=high-1e-7 or Q+(k+1)*.1<=low+1e-7:
                    continue
                p,u=_span(r0,low,high,q+k*.1,q+(k+1)*.1)
                P,U=_span(r1,low,high,Q+k*.1,Q+(k+1)*.1)
                if face==1:
                    col='skin:#edf0ee' if k%2==0 else 'skin:#c4cfd6'
                else:
                    col='hall:#e4e6e8' if k%2==0 else 'hall:#959ea9'
                if t<.044 or t>.959:
                    col='#dee2e3' if face==1 else 'hall:#ccd1d5'
                g.quad(p,P,U,u,col)
                if j and (face!=1 or j%3==0) and rows[j][0]-rows[j-1][0]>.004:
                    _joint(g,p,u,face)
                if face!=1 and k%2==0 and 0.<t<.964:
                    # A brushed lower return on each rolled plate.
                    delta=np.array([-.039 if face==0 else .039,0.,0.])
                    h=np.array([0.,.044,0.])
                    if min(np.linalg.norm(u-p),np.linalg.norm(U-P))>.143:
                        g.quad(p+delta,P+delta,P+delta+h,p+delta+h,'#868d94')
        for face in (0,2):
            for k in range(10):
                lo=face+k*.1
                hi=lo+.1
                p,u=_span(r0,lo,hi,0.,q) if not face else _span(r0,lo,hi,q+2.,3.)
                P,U=_span(r1,lo,hi,0.,Q) if not face else _span(r1,lo,hi,Q+2.,3.)
                if max(np.linalg.norm(u-p),np.linalg.norm(U-P))<.0001:
                    continue
                holes=(k+face//2)%2
                if t<.045 or t>.958:
                    holes=False
                g.quad(p,P,U,u,'hall:#b1b7c0' if holes else 'hall:#c4cad1')
                if j and rows[j][0]-rows[j-1][0]>.004:
                    _joint(g,p,u,face)
                # Dark field on the perforated half of a cassette. Its fine
                # pattern uses the same filtered screen mesh as the site fences.
                if holes and min(t,1.-t)>.055:
                    h=min(np.linalg.norm(u-p),np.linalg.norm(U-P))
                    length=min(np.linalg.norm(p-P),np.linalg.norm(u-U))
                    if h>.62 and length>.28:
                        d=np.array([-.026 if face==0 else .026,0.,0.])
                        corners=[a*.87+b*.13+d for a,b in [(p,u),(P,U),(U,P),(u,p)]]
                        g.net.append((corners,length*1.63,h*1.18))
    return rows


def _west_base(g):
    g.begin('hz-halls-base')
    # Base volume set behind the long glazed face. An unlit backing marks
    # the visible service aperture, without depicting any interior corridor.
    g.box((-178.1+E)/2,2.986,(N+423.62)/2,E+178.1,5.924,423.62-N,'#687987')
    g.box(-106.889,3.01,(N+424.21)/2,.299,5.82,424.21-N,'#405866')
    g.box(C,5.918,(N+S_SILL)/2,E-W+.794,.06,S_SILL-N,'#9ca8af')
    g.box(-181.78,3.02,270.64,3.381,5.77,4.053,'#537181')
    for z0 in (268.709,269.987,271.274,272.555):
        g.box(-183.498,2.98,z0,.091,5.748,.079,'#aebabb')
    for h in (1.112,3.65,5.758):
        g.box(-183.494,h,270.641,.085,.074,4.045,'#9faeb5')
    g.box(-181.78,3.02,421.911,3.381,5.77,3.396,'#567680')
    for z0 in (420.537,421.913,423.29):
        g.box(-183.494,3.004,z0,.089,5.676,.069,'#bbc5c2')
    for h in (1.112,3.65,5.758):
        g.box(-183.494,h,421.912,.085,.074,3.366,'#a5afb3')
    f=Face(g,-182.04,0.,'west')
    def pane(a,b,y,Y,d,c):
        g.quad(f.point(a,y,d),f.point(b,y,d),f.point(b,Y,d),f.point(a,Y,d),c)
    for j,(a,b) in enumerate(((272.59,327.65),(331.43,420.34))):
        f.box((a+b)*.5,2.95,-1.991,b-a,5.981,3.907,'#436272')
        n=round((b-a)/1.486)
        for i in range(n):
            p=a+(b-a)*i/n
            u=a+(b-a)*(i+1)/n
            shade=('#658492','#668b98','#73979d','#628594','#41616f','#597788')[(i//3+j*2)%6]
            pane(p+.034,u-.034,.486,3.639,.032,'pane:'+shade)
            pane(p+.034,u-.034,3.679,5.816,.049,'pane:#668597')
            f.box(p,3.14,.137,.061,5.598,.158,'#b1bebe')
        for y,c in ((.414,FRAME),(3.653,METAL),(5.834,AL)):
            f.box((a+b)/2,y,.132,b-a,.084,.196,c)
    f.box(329.54,2.87,-3.841,3.971,5.689,.173,'#162832')
    for u in (328.71,330.45):
        f.box(u,.823,-2.14,.047,1.292,.051,'#84949a')
        f.box(u,1.46,-2.845,.052,.061,1.429,'#989f9e')
    for x in (327.54,331.56):
        f.box(x,2.702,-1.65,.232,5.04,3.89,AL)
    f.box(329.55,5.188,-1.754,4.21,.784,4.119,WHITE)
    f.box(329.55,4.751,.259,4.25,.206,.233,'#a5b3b6')
    f.box(329.55,.159,-.724,4.117,.136,6.58,'tile:#868d8e')
    for k,(a,b,leaves) in enumerate(((314.23,324.39,10),(335.42,339.891,4),(342.05,344.314,2),(357.016,364.92,8),(366.76,373.81,6))):
        centre=(a+b)/2
        f.door(centre,b-a,h=3.761,b=.247,d=.266,n=leaves,frame='#b8c5c5',shade='pane:#304756')
        f.box(centre,1.611,.476,b-a-.063,.105,.023,'#326b9f')
        f.box(centre,4.205,.279,b-a+.43,.241,.468,AL)
        f.box(centre,.215,.814,b-a+.793,.168,1.816,'tile:#b7b9b6')
        for j in range(leaves+1):
            f.box(a+(b-a)*j/leaves,2.136,.505,.065,3.69,.088,'hall:#d2dcdb')
            if j%2:
                for shift in (-.119,.119):
                    f.box(a+(b-a)*j/leaves+shift,1.54,.524,.036,.769,.046,WHITE)
        if k==0:
            f.box(centre,4.722,.131,b-a+.14,.761,.181,'#344553')
            f.box(centre,4.94,.231,b-a+.218,.068,.071,FRAME)
    for p0,p1 in ((277.371,285.25),(303.3,313.22),(346.04,354.88),(375.04,384.97),(396.03,403.58)):
        f.box((p0+p1)/2,1.888,.093,p1-p0,2.37,.089,'hall:#84a6aa')
        for tx in np.arange(p0+.194,p1-.08,1.47):
            f.box(tx,1.888,.178,.076,2.412,.059,AL)


def _portal(g):
    g.begin('hz-halls-south-reveal')
    # The southern frame is a straight high beam with a deep soffit. The
    # upper corner projects toward the canal beyond the recessed entrance.
    def edge(x,y):
        return (x,y,S_SILL+(S-S_SILL)*(y-FLOOR)/(H_SOUTH-FLOOR))
    def upper(x,y):
        return (x,y,424.075)
    x,X=W+3.449,E-3.449
    g.quad(edge(W,H_SOUTH),edge(E,H_SOUTH),edge(X,25.06),edge(x,25.06),WHITE)
    g.quad(edge(x,25.06),edge(X,25.06),upper(X,24.617),upper(x,24.617),'#b2bec4')
    for side,outer,inner in ((-1,W,x),(1,E,X)):
        p=(outer+side*.41,FLOOR,S_SILL)
        u=edge(outer,H_SOUTH)
        a=edge(inner,25.06)
        b=(inner,FLOOR,S_SILL)
        g.quad(p,u,a,b,WHITE)
        g.quad(b,a,upper(inner,24.62),(inner,2.651,424.071),'#adb9bf')
        g.box((outer+inner)/2,3.058,424.043,abs(outer-inner)+.061,5.887,1.031,AL)
        # Return joints stop short of the chamfered portal corners.
        for k in range(1,9):
            f=k/9
            A=np.asarray(p)*(1.-f)+np.asarray(u)*f
            B=np.asarray(b)*(1.-f)+np.asarray(a)*f
            A[2]+=.024
            B[2]+=.024
            g.beam(A,B,.039,.041,'#969fa7')
            g.beam(B,(inner,B[1],424.105),.039,.036,'#879596')
    for i in range(1,29):
        t=i/29
        a0=edge(W+t*(E-W),H_SOUTH)
        a1=edge(x+t*(X-x),25.06)
        a2=upper(x+t*(X-x),24.617)
        g.beam(a0,a1,.029,.03,'#98a2a4')
        g.beam(a1,a2,.033,.043,'#7b888b')
    g.box(C,13.143,423.823,X-x+.113,22.974,.165,SHADOW)
    for i in range(16):
        a=C+(i-8)*4.143
        b=C+(i-7)*4.143
        for j,(lo,hi) in enumerate(((7.13,11.33),(11.33,15.73),(15.73,20.11),(20.11,24.612))):
            shade=('#627886','#607582','#5c7483','#526976')[(i+2*j)%4]
            g.quad(upper(a+.035,lo),upper(b-.035,lo),upper(b-.035,hi),upper(a+.035,hi),'pane:'+shade)
            if j==0:
                g.box((a+b)/2,(lo+hi)/2,424.17,.063,hi-lo,.126,'#81919a')
        g.box(a,15.835,424.132,.108,17.53,.13,FRAME)
    for y in (11.33,15.73,20.11,24.588):
        g.box(C,y,424.146,66.41,.109,.171,FRAME)
    for side in (-1,1):
        g.box(C+side*34.034,13.602,424.009,1.78,22.04,.171,'#b9c3c3')


def _roof_details(g,rows):
    """Use the built triangles at each station, not a guessed average plane."""
    g.begin('hz-halls-roof-service')
    up=np.array([0.,1.,0.])
    def station(row):
        q=row[1]
        knots=[1.,*[q+k*.1 for k in range(1,20) if 1.00001<q+k*.1<1.99999],2.]
        pts=np.array([_point(row,k) for k in knots])
        def interp(u):
            return np.array([np.interp(u+1.,knots,col) for col in pts.T])
        return interp

    # A broken transverse joint crosses the five diagonal folds just north of
    # the centre. Its short segments bridge the folded facets at equal offsets.
    index=min(range(len(rows)),key=lambda k:abs(rows[k][0]-.395))
    row=rows[index]
    for k in range(20):
        P,U=_span(row,1.,2.,row[1]+k*.1,row[1]+(k+1)*.1)
        if np.linalg.norm(P-U)>.018:
            _joint(g,P,U,1,True)

    for num,frac in enumerate((.19,.39,.59,.79)):
        # Four long, low folded ridges. Their curving centre lines follow the
        # roof; the southern end bends up into a short square return.
        selected=[r for r in rows if .589+num*.013 < r[0] < .73+num*.014]
        last=None
        for i,row in enumerate(selected):
            surface=station(row)
            f=i/(len(selected)-1.)
            u=frac-.016*(1.-f)**2
            a=surface(u-.011)
            b=surface(u+.011)
            height=.123+.207*f
            U=a+height*up
            V=b+height*up
            if last:
                c,d,C0,D0=last
                g.quad(C0,U,V,D0,'#e4e8e5')
                g.quad(c,a,U,C0,'#7d8f97')
                g.quad(d,b,V,D0,'#a2acb2')
            if i==0 or i==len(selected)-1:
                g.quad(a,b,V,U,'#788a93')
                if i:
                    g.beam(U,V,.134,.09,'#c9d1d6')
            last=a,b,U,V

    # The two dark openings show along the depressed shoulder on the northern
    # half. Each has a kerb, sill and a recessed row of louvers.
    for frac in (.401,.613):
        row=min(rows,key=lambda r:abs(r[0]-.225))
        x,y,z=station(row)(frac)
        g.box(x,y+.197,z,1.483,.896,2.87,'#7c8f97')
        g.box(x,y+.664,z,1.632,.139,3.063,'#cdd6d8')
        g.flat(x,z,1.332,2.788,y+.744,'#384853')
        for zz in np.arange(z-1.262,z+1.339,.254):
            g.box(x,y+.783,zz,1.235,.051,.069,'#75858a')
        for xx in (x-.74,x+.74):
            g.box(xx,y+.799,z,.082,.125,3.036,'#d9e0df')


def _apron(s):
    """West side as seen from the track. The striped walk is separated from
    the red lanes by a narrow dark drive, planted strips and short crossings.
    """
    g=s.static
    g.begin('hz-halls-west-apron')
    x0,x1,x2=-194.36,-191.369,-188.263
    g.poly(rect(x2,268.194,-181.923,430.941),.145,'tile:#b9bdbb',.259)
    for x in (-187.743,-186.123,-184.50,-182.884):
        g.flat(x,349.41,.733,161.98,.167,'tile:#929a9f')
    for z in np.arange(269.44,429.812,2.628):
        g.flat(-185.118,z,6.045,.032,.177,'#858f93')
    # Keep the western road outside the line of the entrance soffit.
    g.poly(rect(x1,256.696,x2,426.414),.127,'road:#55585b',.232)
    s.protect(rect(x1,256.696,x2,268.342),'Pool walk parallel drive',.365)
    g.poly(rect(x0,426.419,x2,430.917),.142,'tile:#c3c4be',.233)
    g.poly(rect(x1,430.921,x2,436.521),.09,'tile:#b2b9b7',.19)
    for x in (x1+.094,x2-.109):
        g.flat(x,341.555,.083,169.691,.149,'#deae44')
    for a,b in ((318.147,325.53),(396.2,405.349)):
        for z in (a,b):
            g.flat((x1+x2)/2,z,x2-x1-.068,.091,.154,'#d5ac48')
        for x in (x1+.79,x2-.79):
            for z in np.arange(a+.74,b-.41,1.31):
                g.flat(x,z,.046,.358,.153,'#d4a847')
    for start,end in ((271.17,311.86),(320.16,344.78),(356.22,365.84),(377.77,413.69)):
        g.poly(rect(x0,start,x1-.014,end),.217,'lawn:#648a46',.292)
        g.box(x1-.076,.204,(start+end)/2,.107,.142,end-start,'#c5c7bc')
    for start,end in ((311.86,320.16),(365.84,377.77),(413.69,424.13)):
        g.poly(rect(x0,start,x1-.014,end),.115,'tile:#c0c1be',.214)
        for x in np.arange(x0+.217,x1-.1,.88):
            g.flat(x,(start+end)*.5,.338,end-start-.042,.128,'#93999a')
    # Light-well parapet and red/green planting at the north end of the strip.
    x,X,z,Z=-187.17,-182.22,275.14,301.76
    g.box((x+X)/2,.573,(z+Z)/2,X-x,.873,Z-z,'#bbc5c4')
    g.tile((x+.21,z+.189,X-.172,Z-.163),1.039,'#919d9f')
    for u in (x+.108,X-.119):
        g.box(u,1.077,(z+Z)/2,.235,.25,Z-z,WHITE)
    for v in (z+.096,Z-.111):
        g.box((x+X)/2,1.097,v,X-x,.269,.236,WHITE)
    g.box(-187.723,.363,288.44,1.069,.379,26.182,'#d2d6c8')
    g.flat(-187.719,288.441,.922,26.013,.566,'lawn:#80994c')
    for i,v in enumerate(np.arange(275.873,301.397,.862)):
        g.orb(-187.613,.719,v,.352,.224,.518,
              ('lawn:#874938','lawn:#9b4b40','lawn:#813e33')[i%3],6,3)
    # A low fenced bank of plant is visible west of the pool apron. Reuse the
    # existing rooftop grille geometry from the north-east corner.
    key='HZ northeast pool equipment'
    if key not in s.models:
        s.kit(key,observed_south._condenser)
    g.box(-185.324,.269,306.51,2.41,.248,5.372,'#c7cbcc')
    for v in (304.828,306.521,308.213):
        s.place(key,-185.324,.366,v,0.,.862)
    for x in (-186.463,-184.188):
        for z in np.linspace(303.878,309.147,7):
            g.box(x,1.177,z,.073,1.738,.071,'#d4d9da')
        for y in (.528,1.439,2.003):
            g.box(x,y,306.515,.081,.069,5.375,'#d4d9da')
    for z in (303.889,309.141):
        for y in (.529,1.438,2.004):
            g.box(-185.322,y,z,2.37,.068,.091,'#d8dddd')


def _flags(g):
    g.begin('hz-halls-track-flag-base')
    # In the panorama the central pole is taller. The poles are unflagged.
    x,z=-192.861,350.51
    g.box(x,.177,z,2.964,.328,11.431,'#804a3c')
    g.box(x,.405,z,2.657,.144,11.091,'#9b503e')
    g.box(x,.557,z,2.309,.187,10.755,'#995340')
    g.box(x,.661,z,2.364,.091,10.814,'#a7634e')
    for offset in (-3.322,0.,3.322):
        q=z+offset
        h=20.45 if not offset else 17.84
        g.post(x,q,.672,.888,.293,'steel:#9b9f9d',n=10)
        g.post(x,q,.857,1.881,.136,'steel:#9ca8a9',n=9)
        g.post(x,q,1.838,h,.087,'steel:#c3cecf',n=9)
        g.post(x,q,h-.067,h+.074,.129,'steel:#d1d7d4',n=9)
        g.orb(x,h+.163,q,.115,.127,.115,'steel:#d8dad1',8,4)
        g.pipe((x+.169,1.688,q),(x+.113,h-.081,q),.011,'#bbbdb7',5)


def build(s):
    if s.key!='hangzhou':
        return []
    cut,overlays=_retire(s)
    g=s.static
    rows=_skin(g)
    _west_base(g)
    _portal(g)
    _roof_details(g,rows)
    _apron(s)
    _flags(g)
    s.notes.append(dict(section='Hangzhou | south sports halls',evidence=FILE,
                        retired=cut,changedOverlay=overlays,stations=len(rows),
                        note='体育馆连续曲面、跑道侧玻璃立面和南端出挑檐口。'))
    views=[
        ('S3','跑道对面的五道折带','west',[-182.6,15.222,349.489],[-277.34,17.311,347.452],67,1.64,
         'pano','从跑道看，银灰色面板在北端叠起，到中段逐渐转向屋顶，南端檐口较高。'),
        ('S3','体育馆跑道侧入口','door',[-182.23,4.14,324.78],[-209.6,3.19,340.03],47,1.52,
         'pano','沿跑道望向首层，宽玻璃门旁留着一处深色开口。往游泳馆方向，矮墙前有一排低矮的绿植。'),
        ('S2','南端挑檐与玻璃雨篷','south',[-145.285,12.61,426.83],[-166.84,14.31,489.77],47,1.59,
         'air','临河一端的屋檐高挑，入口玻璃向内退，浅色雨篷从东半边伸向大台阶。'),
        ('S4','体育馆屋面的转折','roof',[-145.13,13.61,350.12],[-329.,177.6,476.15],31,1.63,
         'air','屋面折带越过三座场馆，北端压低，南端的四条短脊沿曲面伸展。')
    ]
    return [dict(id=bid,title=title,code='refine-obs-fieldhz-'+name,target=target,eye=eye,
                 fov=fov,aspect=aspect,url=SOURCE[source]['url'],sourceTitle=SOURCE[source]['title'],description=caption)
            for bid,title,name,target,eye,fov,aspect,source,caption in views]


def catalog(byid,add,ref,pose):
    data={
        'S2':(28.62,'篮球馆向南临河，平直的高檐向外挑出，宽台阶东侧有浅色玻璃雨篷。',
              '南端高檐近直，屋面上可见四条短脊。',
              '调整南端檐口、玻璃幕墙与退后门廊，补临水一端的屋面短脊。'),
        'S3':(28.56,'面向跑道的折带从北端升向屋面。沿玻璃墙看，可以看到宽门、深色开口、分开的门组和三根旗杆。',
              '银色折带跨过中段屋顶，从跑道侧转向花园一侧。',
              '重画折带转折和首层入口，补场边旗台、机组及条纹铺地。'),
        'S4':(22.34,'游泳馆北端的斜框包住后退玻璃。西侧檐口低，玻璃墙前方有浅色矮墙和花槽。',
              '北端屋面较平缓，折带从侧面转向屋顶，能看到两处暗色凸起。',
              '按运动场全景校正北段折面高度，补屋面凸起及跑道侧低墙。')
    }
    for key,(top,facade,roof,work) in data.items():
        b=byid[key]
        b.update(geometryUpdated=True,top=top,facade=facade,roof=roof,
                 review=facade,work=work,latestChange=work,
                 limits='外檐、折带深度及门窗分格按航拍和全景估计。屋面连成一体，各馆分界依据校园图，不能据此判断入口开放情况。')
        b['sourceIds']=list(dict.fromkeys(['HZ3.FIELD','HZ3.SW','HZ3.BANDS',*b['sourceIds']]))
