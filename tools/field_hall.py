"""The first hall by the north courtyard at Xueyuan Road.
Only exterior surfaces are treated. The projection in this scene has +x east.
"""
from collections import Counter
import numpy as np
from refine_xy import Face
from sitekit import ROOT, read

FILE='evidence/field-hall.json'
REPORT=read(ROOT/FILE)
CENTRE=-447.5
METAL='steel:#9da2a2'
SLATE='#27333b'
CHALK='#d1d1ca'
REVEAL='#aaaca7'
JOINT='#90938f'


def _in(a,b,x,X,y,Y,z,Z):
    return ((a[:,0]>x)&(b[:,0]<X)&(a[:,1]>y)&(b[:,1]<Y)&(a[:,2]>z)&(b[:,2]<Z))


def _retire(s):
    # Narrow tests keep unrelated geometry, especially the old porch
    # surround, upper glazing, plinth and stair side lights.
    n=Counter();moved=[]
    def take(m,t,a,b,c):
        if m==60:
            mask=_in(a,b,121.8,121.81,.39,7.95,-455.01,-439.99)
            n['glass']+=int(mask.sum())
            return mask
        if m==61:
            mask=_in(a,b,121.891,121.905,.48,3.75,-450.325,-444.676)
            n['portal']+=int(mask.sum())
            return mask
        glyph=_in(a,b,122.39,122.558,3.09,3.87,-440.06,-438.72)
        if glyph.any():moved.append(t[glyph].copy())
        front=_in(a,b,121.799,121.864,.36,7.977,-455.03,-439.97)
        doors=_in(a,b,121.881,122.1,.29,3.81,-450.43,-444.57)
        waist=_in(a,b,121.44,121.81,4.41,4.7,-476.07,-418.93)
        tall=_in(a,b,121.668,121.676,.69,20.93,-470.8,-424.2)&(b[:,1]-a[:,1]>.04)
        wings=(_in(a,b,91,119,.70,20.93,-418.713,-418.704)|
               _in(a,b,91,119,.70,20.93,-476.296,-476.287))
        out=front|doors|glyph|waist|tall|wings
        for k,v in zip(('grid','doors','moved','waist','frontBars','endBars'),
                       (front,doors,glyph,waist,tall,wings)):
            n[k]+=int(v.sum())
        return out
    s.edit({59,60,61},take,'G101 | replace flat subdivisions and move existing nameplate')
    assert n==dict(grid=36,doors=82,moved=82,waist=12,frontBars=252,endBars=420,glass=96,portal=2),n
    # Eight small metal attachment blocks were added after the archived
    # door leaves. They must not remain suspended in the new glazing.
    g=s.static
    keep=[]
    for p in g.parts['#89918f']:
        x,y,z=p.mean((0,1))
        if abs(x-121.996)<.001 and min(abs(y-.912),abs(y-3.097))<.001 and abs(z-CENTRE)<2.11:
            n['clips']+=1
        else:keep.append(p)
    assert n['clips']==8,n
    if keep:g.parts['#89918f']=keep
    else:del g.parts['#89918f']
    # Use the original two glyphs, without mirroring their horizontal order.
    g.begin('First hall | existing nameplate translated to north pier')
    t=np.concatenate(moved)
    sign=t[:,:,0].min(1)>122.54
    assert sign.sum()==70,sign.sum()
    t+=np.asarray([0,-.237,-16.206],dtype='f')
    for q,mat in ((t[sign],'#d6c6a2'),(t[~sign],'#39312c')):
        g.raw(q.reshape(-1,3),np.arange(len(q)*3).reshape(-1,3),mat)
    return dict(n)


def _portal(g):
    g.begin('First hall | dark double doors and recessed sidelight modules')
    f=Face(g,120,CENTRE,1,0)
    # The projecting 17.74 m stone portal, older soffit and ramp stay in situ.
    # Photo proportions are measured on the opening, between the two piers.
    f.box(0,4.177,1.778,15.012,7.662,.085,'#283a44')
    for i in range(12):
        u=(i-5.5)*1.25
        f.pane(u,7.041,1.863,1.195,1.776,
               ('pane:#467495','pane:#335b78','pane:#2b4e64')[i//3%3])
        if i not in range(4,8):
            f.pane(u,2.14,1.846,1.197,3.32,'pane:#28414c' if i in (2,3,9) else 'pane:#354f5b')
            f.pane(u,4.145,1.857,1.182,.55,'pane:#43636e')
    for u in np.linspace(-7.5,7.5,13):
        f.box(u,7.04,1.898,.041,1.802,.102,SLATE)
        if abs(u)>2.43:
            f.box(u,2.439,1.887,.049,4.085,.091,SLATE)
    # Glazing behind the canopy is in shade but continuous all the way up.
    for i in range(8):
        f.pane((i-3.5)*1.875,5.282,1.846,1.843,1.593,'pane:#253a43')
    for y in (.426,3.834,4.46,6.104,7.889):
        f.box(0,y,1.906,14.991,.078,.095,SLATE)
    for k in (-1,1):
        f.box(k*5.039,.469,1.942,4.854,.214,.097,METAL)
        for u in (3.123,4.372,5.621,6.87):
            f.pane(k*u,3.281,1.871,1.177,.314,'#7f9296')
        f.box(k*2.559,2.075,1.96,.139,3.474,.219,'#303a3c')
    # Two pairs of glazed leaves; the highlights are narrow bars and small
    # metal fittings. No room or interior circulation behind these doors.
    f.box(0,2.143,1.868,5.041,3.597,.072,'#1e272b')
    for i in range(4):
        u=(i-1.5)*1.244
        f.pane(u,1.823,1.923,1.151,2.691,'pane:#182c36')
        f.pane(u,3.472,1.929,1.145,.481,'pane:#293e49')
        f.box(u,.513,1.968,1.132,.087,.115,'#606a6b')
        f.box(u,3.196,1.975,1.209,.103,.117,'#455157')
        hook=u+(.467 if i%2==0 else -.467)
        f.bar((hook,1.131,2.208),(hook,2.246,2.208),.035,'#c0c3bb')
        for h in (1.208,2.167):
            f.box(hook,h,2.073,.079,.088,.299,METAL)
        f.box(u+(.222 if i%2 else -.222),1.735,1.937,.146,.213,.023,'#849598')
        f.box(u+(.222 if i%2 else -.222),1.731,1.963,.084,.025,.042,'#66777f')
    for i in range(5):
        f.box((i-2)*1.244,2.07,1.981,.077,3.46,.192,'#343d40')
    f.box(0,3.816,2.027,5.274,.182,.298,'#363e43')
    for q in (-1.858,-.617,.617,1.858):
        f.pane(q,4.18,1.952,1.194,.492,'pane:#244250')
    f.box(0,.359,2.05,5.282,.046,.524,'#626d72')
    # Segmented facing and two stacked bands on the canopy.
    for i in range(1,12):
        u=(i/12-.5)*17.724
        f.pane(u,8.759,2.479,.022,1.637,JOINT)
        if abs(u)<7.49:
            f.g.quad(f.p(u,7.907,1.91),f.p(u,7.907,2.452),
                     f.p(u+.019,7.907,2.452),f.p(u+.019,7.907,1.91),JOINT)
    for k in (-1,1):
        for y in np.linspace(.447,7.918,7):
            f.pane(k*8.184,y,2.427,1.338,.021,JOINT)
            for end in (7.495,8.881):
                f.g.quad(f.p(k*end,y-.013,1.84),f.p(k*end,y+.013,1.84),
                         f.p(k*end,y+.013,2.416),f.p(k*end,y-.013,2.416),JOINT)
    f.box(0,6.367,3.319,14.708,.096,3.102,'#979e9e')
    f.box(0,6.915,3.341,14.77,.117,3.187,'#d3d7d4')
    f.box(0,6.589,4.891,14.723,.047,.066,'#798184')
    f.box(0,6.221,4.908,14.69,.194,.121,'#aeb6b5')
    for i in range(1,10):
        u=14.7*(i/10-.5)
        f.pane(u,6.656,4.899,.023,.491,JOINT)
        f.pane(u,6.218,4.978,.027,.176,'#737e7d')
    # The horizontal course between the first two storeys stops at the
    # portal. The two ends step back with the recessed corner windows.
    for k in (-1,1):
        f.box(k*16.004,4.556,1.64,14.367,.231,.341,'#d2d0c9')
        f.box(k*16.008,4.695,1.701,14.334,.065,.266,'#acb5b5')
        f.box(k*23.118,4.554,.896,.239,.225,1.729,'#d4d2c9')
        f.box(k*25.866,4.556,.169,5.437,.198,.362,'#cdcac2')


def _windows(g):
    # Keep all forty-two east lights and the two seven-bay returns in their
    # original openings. The centre glass is broader than each side vent.
    g.begin('First hall | stone reveals, lower spandrels and narrow vents')
    wall=Face(g,120,CENTRE,1,0)
    for j in range(10):
        u=(j-4.5)*4.506
        for flank in (-1,1):
            wall.pane(u+flank*1.589,10.919,1.616,.019,21.037,'#aaa9a1')
        for k in range(5):
            if 3<=j<=6 and k<2:continue
            low=.712+k*4.165;high=low+3.544
            bottom=max(low,9.614) if 3<=j<=6 and k==2 else low
            _light(wall,u,bottom,high,1.286,1.656,True)
    for sign in (-1,1):
        f=Face(g,105,CENTRE+28.5*sign,0,sign)
        for j in range(7):
            u=(j-3)*4.08
            for k in range(5):
                low=.712+k*4.165
                _light(f,u,low,low+3.544,1.161,.275,False)
        # A slender strip of stone returns around the edge, behind each
        # projecting short-side cornice. Preserve the narrow corner windows.
        for v in (23.211,23.719,24.808,25.331,27.734,28.207):
            wall.pane(v*sign,10.911,.031,.023,20.736,'#a5a6a3')
        for y in (1.24,3.39,4.178,5.737,7.852,8.729,10.417,11.193,13.846,15.332,16.391,17.481,19.817):
            wall.pane(sign*25.814,y,.028,5.201,.026,'#a9aba3')


def _light(f,u,y,Y,w,d,deep):
    frame='#30383f'
    # The transom stops at the mullion of each vent. Leave the broad pane
    # in the centre uninterrupted, as on the full-size photograph.
    for k in (-1,1):
        m=u+k*w*.527
        f.pane(m,(y+Y)*.5,d+.041,.052,Y-y,frame)
        f.pane(u+k*w*.764,Y-.742,d+.051,.469*w,.055,frame)
        a=u+k*(w+.028);b=a+k*.074
        front=d+(.235 if deep else .18)
        f.g.quad(f.p(a,y,d-.005),f.p(a,Y,d-.005),
                 f.p(b,Y+.069,front),f.p(b,y-.054,front),REVEAL)
        f.pane(b+k*.059,(Y+y)/2,front,.118,Y-y+.115,'#d0d0c9')
    # Small daylight return at the head, over a projecting light sill.
    r=w+.1
    f.g.quad(f.p(u-r,Y+.07,front),f.p(u+r,Y+.07,front),
             f.p(u+r-.068,Y,d),f.p(u-r+.068,Y,d),'#989d9a')
    f.g.quad(f.p(u-r,y-.06,front),f.p(u+r,y-.06,front),
             f.p(u+r-.068,y+.012,d),f.p(u-r+.068,y+.012,d),'#b9bdb9')
    f.pane(u,y-.079,front+.018,2*r+.213,.079,'#bcc1bf')
    # Close the flanks of the outer stone band to prevent cut-out edges.
    for k in (-1,1):
        v=u+k*(r+.119)
        f.g.quad(f.p(v,y-.059,d-.092),f.p(v,Y+.056,d-.092),
                 f.p(v,Y+.056,front),f.p(v,y-.059,front),'#c7c7c2')
    f.g.quad(f.p(u-r-.12,Y+.058,front+.001),f.p(u+r+.12,Y+.058,front+.001),
             f.p(u+r+.12,Y+.058,d-.085),f.p(u-r-.12,Y+.058,d-.085),CHALK)
    f.g.quad(f.p(u-r-.12,y-.105,front+.019),f.p(u+r+.12,y-.105,front+.019),
             f.p(u+r+.12,y-.105,d-.085),f.p(u-r-.12,y-.105,d-.085),REVEAL)


def _cornice(g):
    g.begin('First hall | two-step parapet and end-wall dentils')
    f=Face(g,120,CENTRE,1,0)
    f.box(0,21.539,1.668,46.658,.278,.469,'#b3b5ae')
    f.box(0,21.754,1.749,46.799,.162,.849,'#d2d1ca')
    f.box(0,21.892,1.749,46.854,.119,.963,'#a1aaa6')
    f.box(0,21.993,1.881,46.936,.144,.797,'#d7d7d1')
    for u in np.linspace(-23.291,23.291,21):
        f.pane(u,21.746,2.187,.023,.128,JOINT)
        f.pane(u,21.998,2.293,.033,.116,JOINT)
    for k in (-1,1):
        # The short end has seven upper windows below a shallow frieze.
        end=Face(g,105,CENTRE+28.5*k,0,k)
        end.box(0,21.546,.849,31.612,.249,.619,'#a7aeab')
        end.box(0,21.801,1.143,32.963,.243,.292,'#cfd0c7')
        end.box(0,21.962,1.24,33.033,.109,.191,'#a4a99f')
        end.box(0,22.042,1.253,33.14,.108,.282,'#d3d2ca')
        end.box(0,21.18,.351,30.322,.14,.32,'#c1c8c4')
        for i,v in enumerate(np.linspace(-15.071,15.071,49)):
            end.box(v,21.365,.949,.256,.251,.286,'#bec1bc')
            end.box(v,21.556,1.176,.318,.179,.204,'#d1d0c8')
        for u in np.linspace(-15.001,15.001,17):
            end.pane(u,21.79,1.307,.024,.218,JOINT)
        # Return the stepped band over the narrower portion of the facade.
        f.box(25.677*k,21.544,1.483,5.737,.231,.468,'#a7aca6')


def _hedge(s):
    # In the earlier regular avenue, two square tree pits and their trees
    # intersected the view of the door. Move all their parts together to
    # the adjacent open lawn. The road and apron stay fixed.
    g=s.static;g.begin('First hall | clipped hedge along the opposite kerb')
    for x,z in ((132.929,-434.793),(145.166,-435.612)):
        ids=[i for i,r in enumerate(s.places['Way tree']) if abs(r[0]-x)<.002 and abs(r[2]+448.219)<.002]
        assert len(ids)==1,(x,ids)
        i=ids[0];_,h,old,rot,scale=s.places['Way tree'][i]
        s.places['Way tree'][i]=(x,h,z,rot,scale)
        for colour in ('#adaf9d','#70614e'):
            hits=0
            for t in g.parts[colour]:
                lo=t.min((0,1));hi=t.max((0,1))
                if abs((lo[0]+hi[0])*.5-x)<.002 and abs((lo[2]+hi[2])*.5-old)<.002:
                    t[:,:,2]+=z-old
                    hits+=1
            assert hits==1,(x,colour,hits)
    # Shallow two-colour hedge on the photograph. Short end stops are
    # estimated, keeping the junction and the main approach unobstructed.
    length=11.297
    g.box(130.201,.143,-445.778,1.798,.348,length,'#aaa69d')
    g.box(130.201,.313,-445.778,1.513,.089,length-.229,'#675844')
    # Model the trimmed top as one continuous low shrub with individual
    # cuts in the foliage. A second rust-toned band faces the courtyard.
    rng=np.random.default_rng(101)
    cuts=np.linspace(-451.297,-440.26,79)
    path=[]
    for z in cuts:
        dx=rng.uniform(-.027,.027)
        z0=z+rng.uniform(-.02,.02)
        path.append([(x+dx,y+rng.uniform(-.031,.031),z0)
                     for x,y in [(129.521,.331),(129.531,.751),(129.654,.834),
                        (129.962,.841),(130.17,.816),(130.429,.769),
                        (130.616,.724),(130.824,.704),(130.882,.601),
                        (130.888,.346)]])
    colours=(('#627b3b','#708536','#56732f','#778e41'),
             ('#829138','#98a03b','#788933','#8b9531'),
             ('#8b5b30','#8e6034','#846732','#85502d'),
             ('#7b4931','#925332','#65552a','#743e25'))
    for j,(a,b) in enumerate(zip(path,path[1:])):
        for i in range(len(a)-1):
            k=0 if i<3 else 1 if i<5 else 2 if i<7 else 3
            g.quad(a[i],a[i+1],b[i+1],b[i],colours[k][rng.integers(4)])
    for a in (path[0],path[-1]):
        v=[(130.183,.545,a[0][2]),*a]
        g.raw(v,[[0,i,i+1] for i in range(1,len(v)-1)],'#5f6a32')
    for x in (129.391,131.014):
        g.box(x,.344,-445.778,.142,.087,length+.024,'#d2d1c6')


def build(s):
    assert s.key=='xueyuan'
    n=_retire(s)
    g=s.static;_portal(g);_windows(g);_cornice(g);_hedge(s)
    s.notes.append(dict(section='First hall | court elevation',
                        notice='Original entrance and frame retained. North pier sign uses original glyphs.',
                        removed=n,evidence=FILE))
    out=[]
    for code,title,t,e,f,a,key,note in REPORT['views']:
        source=REPORT['sources'][key]
        out.append(dict(id='G101',code='refine-obs-fieldhall-'+code,title=title,
                        target=t,eye=e,fov=f,aspect=a,description=note,
                        url=source['url'],sourceTitle=source['title']))
    return out


def catalog(byid,add,ref,pose):
    b=byid['G101']
    b['facade']='从柏彦大厦一侧看一馆，长墙正面有十列高窗。白色门框中央是深色玻璃门，左边是带玻璃护栏的缓坡，右侧立柱上有馆牌。'
    b['roof']='檐口分层向外挑出，短面顶端可以看到成排的小托块。'
    b['limits']='门框、坡道与馆牌左右关系据正面照片核对。窗套进深、檐下托块数量和前场绿篱位置按画面比例估计。背面和西侧保留原模型。'
    b['aliases']=list(dict.fromkeys(b.get('aliases',[])+['一馆东门','第一馆东门']))

    # The former "view entrance" position looked through a tree crown.
    # Keep its code and put the viewpoint closer, just before that tree row.
    for r in b.get('near',[]):
        if len(r)>3 and r[3].get('code')=='xy3inst':
            r[1:3]=[[122.18,4.519,-447.5],[143.17,3.224,-447.549]]
            r[3].update(fov=44,aspect=1.41)
