"""Street fronts and ground contacts of the early Xueyuan teaching group.

The four front doors and No. 2's separate rear stair are preserved. A single
set of site surfaces joins the existing steps to the two carriageways.
"""
from pathlib import Path
from math import sin, cos, pi, atan2
import json
import numpy as np
from sitekit import rect
from refine_xy import Face
from court_trim import (kits, canopy, rainpipe, STONE, LIGHT, BASE, EDGE, FRAME, TEAK, GOLD)

REC=json.loads((Path(__file__).resolve().parents[1]/'evidence/court-halls.json').read_text('utf8'))
HALLS=((1,404.,-177.,-1),(2,277.,-177.,-1),(4,277.,-381.,1),(5,143.,-381.,1))

# Building, threshold centre, first unpaved edge of lower step, lane
# edge, level of paving where it meets the stair, half of path width.
PADS=((1,404.,-183.45,-190.176,.197,11.96),
      (2,277.,-183.45,-190.176,.197,11.96),
      (3,402.6,-372.461,-366.123,.204,11.96),
      (4,277.,-374.58,-366.123,.204,11.96),
      (5,143.,-374.58,-366.123,.182,10.648))


def approaches(s):
    """Called in site_landscape in place of the four old projecting pads."""
    g=s.static
    g.begin('Court halls | forecourts meet both carriageways')
    for i,x,z0,z1,y,w in PADS:
        n=1 if z1>z0 else -1
        d=abs(z1-z0)
        f=Face(g,x,z0,0,n)
        def level(v):
            return y-max(0,(v-d+1.876)/1.876)*(y-.108)
        def paving(a,b,lo,hi,off,colour):
            g.quad(f.p(a,level(lo)+off,lo), f.p(b,level(lo)+off,lo),
                   f.p(b,level(hi)+off,hi), f.p(a,level(hi)+off,hi),colour)
        joints=np.r_[np.linspace(0,d-1.876,round((d-1.876)/.897)+1),d-1.064,d-.427,d]
        for j,(a,b) in enumerate(zip(joints,joints[1:])):
            paving(-w,w,a,b,0,'walk:#c0bcae' if j%2 else 'walk:#c8c3b6')
            if j:paving(-w,w,a-.009,a+.009,.012,'#a49e93')
            for u in np.arange(-w+.376+.618*(j%2),w-.031,1.236):
                paving(u-.011,u+.011,a,b,.009,'#a39f96')
            for side in (-1,1):
                u=side*w
                g.quad(f.p(u,level(a),a),f.p(u,level(b),b),f.p(u,-.183,b),f.p(u,-.183,a),BASE)
                paving(u-side*.211,u,a,b,.017,'#a6a195')
        # Keep the light instance order stable for the rest of the campus.
        for side in (-1,1):
            if i!=5:
                s.place('Low path light',x+side*10.67,y,z0+n*2.251)
            else:
                g.box(x+side*11.963,.178,z0+n*.842,2.632,.437,1.778,BASE)
                g.box(x+side*11.966,.386,z0+n*.826,2.794,.097,1.892,LIGHT)
        if i!=5:
            # Retain the previous planting exclusion at both ends. This
            # preserves the road tree placements already surveyed in V5.
            a,b={1:(-191.13,-183.45),2:(-191.13,-183.45),
                 3:(-375.56,-365.89),4:(-375.05,-365.89)}[i]
            s.protect(rect(x-11,a,x+11,b),'teaching entrance',.06)
        else:s.protect(rect(x-w,z0,x+w,z1),'No. 5 | south approach',.11)


def cut(m,t,l,h,c):
    x,y,z=l.T
    X,Y,Z=h.T
    result=np.zeros(len(t),bool)
    if m==0:
        # Open entire kerb stones, rather than clipping triangles on the
        # boundary. The two avenues have different slab pitches/offsets.
        for cx,n in ((404,-1),(277,-1),(402.6,1),(277,1),(143,1)):
            start=-189.9 if n<0 else -366.4
            x0=.6 if n<0 else 1.4
            mid=x0+2*np.rint((c[:,0]-x0)/2.)
            ok=(abs(mid-cx)<10.99)&(abs(c[:,2]-start)<.17)&(y>.09)&(Y<.345)
            result|=ok
        return result
    for num,cx,cz,n in HALLS:
        v=(t[:,:,2]-cz)*n
        lo=v.min(1)
        hi=v.max(1)
        left=x-cx
        right=X-cx
        if m==61 and num!=5:continue
        wall=(lo>.238)&(hi<.306)&(y>13.232)&(Y<16.13)&(left>-39.03)&(right<39.03)
        if num!=5:
            top_light=(lo>.498)&(hi<.588)&(y>4.49)&(Y<7.43)&(left>-9.01)&(right<9.01)
            result|=wall|top_light
        if num==5:
            # Replace the three generic bronze doors by the deeply glazed
            # assemblies seen on No. 5. Restore the two recessed court bays.
            portal=(lo>.449)&(hi<.88)&(y>.603)&(Y<8.067)&(left>-9.01)&(right<9.01)
            rx=(abs(c[:,0]-156.5)<1.561)|(abs(c[:,0]-161.)<1.561)
            rear=rx&(lo>-18.312)&(hi<-18.238)&(y>.953)&(Y<4.61)
            oldplate=(left>2.681)&(right<3.24)&(lo>4.359)&(hi<4.486)&(y>3.501)&(Y<5.56)
            result|=portal|rear|oldplate
        if m!=59:continue
        # A plane of false teeth below a plain stone lintel and a second
        # dark screen of teeth at the roof. The brass doors are separate.
        dentils=(lo>1.05)&(hi<1.09)&(y>16.21)&(Y<16.55)&(left>-39.07)&(right<39.07)
        if num!=5:result|=dentils
        oldroof=(left>-12.42)&(right<12.42)&(lo>-.02)&(hi<5.53)&(y>7.38)&(Y<8.671)
        caps=(np.abs(t[:,:,1]-7.606)<.001).any(1)|(np.abs(t[:,:,1]-7.593)<.001).any(1)|(np.abs(t[:,:,1]-7.595)<.001).any(1)
        if num==1:
            mark=oldroof&~caps
        elif num in (2,4):
            mark=oldroof&(((lo>4.315)&(hi<5.39)&(y>8.16)&(Y<8.38))|((lo>4.321)&(hi<4.641)&(y>7.51)&(Y<7.94)))
        if num!=5:
            result|=mark
    return result


def _clean(s):
    expected={0:612,59:5774,60:780,61:6}
    start=len(s.strip)
    s.edit(expected,cut,'courts | obsolete attic screens, portico rows and complete kerbs')
    found={i:sum(q['removed'] for q in s.strip[start:] if q['mat']==i) for i in expected}
    assert found==expected,found


def _plain(f,span):
    # Plain stepped upper edge without the alternating end grain of No. 1.
    f.box(0,16.053,.404,span+.04,.286,.856,STONE)
    f.box(0,16.293,.588,span+.337,.237,1.214,LIGHT)
    f.box(0,16.562,.725,span+1.171,.314,1.334,PANELS)
    for u in np.linspace(-span*.5+.211,span*.5-.211,37):
        f.pane(u,16.561,1.411,.023,.313,'#aca494')
        f.pane(u,16.29,1.204,.025,.266,'#b9b09f')
    # The V4 projecting main slab and the wing ledges are left in place.
    f.box(0,7.763,4.652,23.011,.263,.315,LIGHT)
    f.box(0,8.238,5.024,23.702,.216,.239,'stone:#d4cbb7')
    for u in (-8.023,-2.674,2.674,8.023):
        f.pane(u,7.753,4.822,.031,.254,EDGE)
        f.pane(u,8.515,5.415,.027,.203,EDGE)
        f.pane(u,7.941,4.728,.018,.168,EDGE)
    for u in (-9.431,-5.348,0,5.348,9.431):
        f.g.disk(f.p(u,0,3.327)[0],f.p(u,0,3.327)[2],.128,7.378,'#716f68',9)


PANELS='stone:#d9d1c0'


def _transoms(f,num):
    # The 2025 and 2026 entrance photographs show a broad pale header,
    # not a single dark panel with a regular net across the full height.
    wood='#825936' if num==1 else '#564335'
    bronze='#bd9154' if num==1 else '#9b8359'
    for u in (-5.3486,0,5.3486):
        f.box(u,4.511,.561,4.611,.336,.248,LIGHT)
        f.box(u,4.703,.589,4.37,.089,.18,'stone:#c4b79f')
        f.box(u,5.927,.529,4.375,2.449,.128,wood)
        f.pane(u,5.926,.602,4.206,2.247,'pane:#344649')
        f.pane(u,6.641,.612,3.894,.467,'pane:#455956')
        for sign in (-1,1):
            f.box(u+sign*2.267,5.976,.573,.173,2.677,.176,STONE)
            f.box(u+sign*2.063,5.907,.637,.067,2.236,.079,wood)
            for a in (.849,1.804):
                for dx in (-.065,.065):
                    f.pane(u+sign*(a+dx),5.928,.654,.036,2.173,bronze)
            for j in (-1,1):
                a=u+sign*.85
                h=5.91+j*.708
                f.pane(a,h,.677,.146,.139,wood)
                f.pane(a,h,.686,.082,.074,'#b69867')
        for h in (4.938,5.136,5.243,6.532,6.653,6.929):
            f.pane(u,h,.666,4.079,.036,bronze)
        f.box(u,7.263,.531,4.58,.29,.189,STONE)
        f.box(u,4.271,.551,4.487,.072,.116,wood)
        f.box(u,3.713,.584,4.437,.089,.088,wood)
    # Readable title supplied by entry_xy. Two thin rings stand for the
    # small crest in the photo. No invented ring text.
    for radius in (.145,.107):
        for j in range(20):
            a,b=j*pi/10,(j+1)*pi/10
            f.bar((2.6743+radius*cos(a),5.171+radius*sin(a),4.522),
                  (2.6743+radius*cos(b),5.171+radius*sin(b),4.522),.009,'#b58c60',4)
    for u in (-9.619,9.619):
        for y in (1.814,3.867,4.889,6.473):
            f.pane(u,y,.403,1.83,.018,'#a89881')


def _reliefs(s,f,num):
    _transoms(f,num)
    pitch=78/18
    for k in range(-8,9):
        if abs(k)<3:continue
        u=k*pitch
        for j in range(2):
            y=4.536+j*4.053
            f.box(u,y,.265,2.955,.936,.073,'stone:#e7dfd0')
            f.pane(u,y+.439,.312,2.864,.026,STONE)
            s.place('Lecture halls | cloud',*f.p(u,y,.307),0 if f.nz==1 else pi,.942)
    for k in (-8.5,-6.5,-4.5,-2.5,2.5,4.5,6.5,8.5):
        u=k*pitch
        if abs(k)>2.56:
            f.box(u,6.783,.349,.613,12.577,.298,STONE)
            for y in np.arange(1.208,12.88,1.079):
                f.pane(u,y,.511,.594,.023,'#b4a894')
        else:
            f.box(u,10.844,.358,.616,4.586,.219,STONE)
        if num==1:
            f.box(u,14.691,.37,.277,3.045,.348,LIGHT)
    for sign in (-1,1):
        rainpipe(f,sign*26.026,-.131,16.41,.464)
    for i in range(36):
        u=(i-17.5)*pitch/2
        grille=num==4 and min(i,35-i) in (0,1,13,14)
        name='square lattice' if grille else 'short opening'
        s.place('Lecture halls | '+name,*f.p(u,14.644,.252),0 if f.nz>0 else pi,.936)
    if num==1:
        for j in range(254):
            u=(j-126.5)*.307
            f.beam((u,16.088,.318),(u,16.391,1.302),.128,.146,'#dfcb9f')
            f.box(u,16.409,1.341,.149,.162,.091,TEAK)
        for k in range(-17,18):
            s.place('Lecture halls | capital',*f.p(k*78/36,15.928,.388),pi,.746)
        canopy(s,f,24.59,7.507,4.495,5.817,.343)
        f.box(0,7.328,3.922,22.574,.148,.926,STONE)
    else:_plain(f,78.)
    # Recessed plaques at the side bays and unobtrusive footing along
    # both ends of the stairs. Metal details on the doors are retained.
    for sign in (-1,1):
        if sign==-1:
            f.box(sign*9.597,2.235,.515,.894,.501,.089,'#94764b')
            f.pane(sign*9.597,2.236,.566,.791,.412,'#b29563')
        xx,_,zz=f.p(sign*13.89,.16,5.681)
        f.g.box(xx,.189,zz,3.683,.442,1.946,BASE)
        f.g.box(xx,.433,zz,3.811,.092,2.111,STONE)
        for j in range(7):
            s.place('Lecture halls | boxwood',*f.p(sign*(12.54+.446*j),.394,5.624),.934*j,.403)


def _fifth(s,f):
    # Three dark double doors, sidelights, header and deep divided lights.
    # Front view: school opening-day images 70 and 71.
    piers=25.19*.235
    for j in (-1,0,1):
        u=j*piers
        f.box(u,4.289,.487,5.101,7.355,.161,'#25292a')
        f.pane(u,2.611,.581,4.926,3.61,'pane:#29383b')
        f.pane(u,4.551,.594,4.871,.661,'pane:#34444c')
        f.pane(u,6.364,.592,4.756,2.577,'pane:#344749')
        for x in np.linspace(-2.251,2.251,8):
            f.pane(u+x,6.367,.607,.068,2.532,'#242527')
        for y in np.linspace(5.276,7.518,6):
            f.pane(u,y,.616,4.732,.077,'#242527')
        for y in (.783,3.709,4.534,4.924,7.832):
            f.box(u,y,.621,4.96,.162 if y==4.924 else .097,.146,'#363431')
        for x in (-2.349,-1.27,-.047,.047,1.27,2.349):
            f.box(u+x,2.243,.652,.079,2.962,.142,'#383839')
        for sign in (-1,1):
            t=u+sign*.224
            for y in (1.608,2.202):
                f.box(t,y,.768,.093,.08,.162,'#999b95')
            f.bar((t,1.548,.847),(t,2.262,.847),.033,'#bac1be',7)
            f.pane(u+sign*1.808,1.869,.657,1.,.11,'#737d80')
            f.pane(u+sign*.665,3.368,.662,.42,.205,'#adb2ac')
        f.box(u,.691,.673,5.26,.069,.514,'#827f79')
    # A single dark tablet on the inner right pier.
    for side in (-1,1):
        f.box(side*8.878,7.806,4.542,.287,.392,.264,LIGHT)
    u=piers/2
    f.box(u,4.448,4.411,.558,2.073,.121,GOLD)
    f.pane(u,4.448,4.476,.502,2.016,'#423633')
    for radius in (.169,.128):
        for j in range(18):
            a=j*pi/9
            b=a+pi/9
            f.bar((u+radius*cos(a),5.216+radius*sin(a),4.493),
                  (u+radius*cos(b),5.216+radius*sin(b),4.493),.011,'#b0865c',4)
    for x in (piers*.5,piers*1.5,12.115):
        for sign in (-1,1):
            for y in (1.424,3.401,5.543,7.496):
                f.pane(sign*x,y,4.404,.826,.025,'#9e9586')
    for j,ch in enumerate('五号楼'):
        f.g.label(ch,f.p(u,4.782-j*.443,4.501),.286,'#d9bb95','south')
    for u in np.linspace(-12.062,12.062,14):
        f.box(u,8.247,4.693,.182,.441,.397,STONE)
        f.box(u,8.283,4.788,.478,.146,.456,LIGHT)
        for side in (-1,1):
            f.box(u+side*.248,8.368,4.821,.228,.175,.429,'#e3d7bc')
    for sign in (-1,1):
        for k in range(5):
            u=sign*(14.451+k*5.02)
            s.place('Lecture halls | path light',*f.p(u,-.136,7.453+k*.487),.01*sign)
    # The two secondary dark doors are visible along the court front, under
    # narrow projecting hoods. They have no route assignment.
    r=Face(f.g,143,-399,0,-1)
    for u in (-13.5,-18.):
        r.box(u,2.391,.326,3.233,4.377,.238,'#353438')
        r.pane(u,2.048,.459,3.009,3.682,'#41413e')
        r.pane(u,2.052,.472,.046,3.672,'#1e282b')
        for sign in (-1,1):
            r.box(u+sign*1.588,2.312,.441,.164,4.322,.581,BASE)
            r.box(u+sign*.125,1.562,.512,.052,.462,.121,'#8a8173')
        for y in np.linspace(3.967,4.454,8):
            r.pane(u,y,.492,2.873,.032,'#646363')
        r.box(u,4.599,1.016,3.803,.188,1.913,'#797a75')
        r.box(u,4.698,1.061,3.833,.067,1.937,STONE)
        r.box(u,4.485,1.735,.223,.037,.237,'#f1e2bd')
        r.box(u,.219,.545,3.421,.074,.928,BASE)
    for wall in (f,r):
        for j in range(3):
            for k in range(-7,8):
                if (j<2 and wall is f and abs(k)<3) or (j==0 and wall is r and k in (-3,-4)):continue
                x=k*4.5
                wall.box(x,1.364+j*4.29,.275,2.966,.712,.078,'#434445')
                wall.pane(x,1.364+j*4.29,.323,.029,.678,'#686a68')
                for sign in (-1,1):
                    wall.box(x+sign*1.519,2.72+j*4.29,.297,.057,3.606,.164,'#44403d')
                if wall is r and k==-7:
                    for l in range(23):
                        wall.pane(x-.714,1.836+.114*l+j*4.29,.326,1.393,.075,'#414242')
        for sign in (-1,1):
            rainpipe(wall,sign*33.713,-.144,17.546,.463)


def _wing(s,num,cx,cz,n):
    g=s.static
    height=13.15 if num!=5 else 18.2
    mid=78 if num!=5 else 72
    z=cz-n*9
    for sign in (-1,1):
        x=cx+sign*(mid*.5+8.)
        haslink=(sign==-1 and num==1) or (sign==1 and num in (2,4))
        for dx,dz in ((sign,0),(-sign,0),(0,1),(0,-1)):
            f=Face(g,x+dx*8,z+dz*19,dx,dz)
            screen=dx==-sign
            span=38. if dx else 16.
            count=8 if dx else 4
            for j in range(4 if num==5 else 3):
                y=2.656+j*(4.35 if num==5 else 4.045)
                for k in range(count):
                    u=(k+.5)*span/count-span*.5
                    if screen and abs(u)<10:continue
                    if dx==sign and haslink and abs(u)<3.32 and j<2:continue
                    w=2.38 if num==5 else 2.204
                    h=2.739 if num==5 else 2.478
                    f.box(u,y-h*.5-.059,.112,w+.284,.098,.363,BASE)
                    for q in (-1,1):
                        f.pane(u+q*(w*.5+.047),y,.109,.097,h+.143,'#a89681')
                        f.fin(u+q*(w*.5+.072),y-h*.5-.064,y+h*.5+.047,.005,.134,STONE)
                    if num==5:
                        f.box(u,y-h*.5+.195,.102,w+.054,.424,.044,'#424751')
                    elif j<2 and (not dx or screen):
                        f.box(u,y+2.039,.055,1.344,.541,.106,'stone:#ded5c2')
                        s.place('Lecture halls | cloud',*f.p(u,y+2.037,.121),atan2(-dx,dz),.803)
            if not screen:
                for q in (-1,1):
                    f.box(q*(span*.5-.431),height*.478,.114,.482,height*.919,.332,STONE)
                if dx:rainpipe(f,-14.229,-.121,height-.483,.313)
                f.box(0,.247,.089,span+.036,.766,.244,BASE)
                if num==1:
                    for a in np.arange(-span*.5+.159,span*.5,.342):
                        f.beam((a,height-.821,.074),(a,height-.542,.867),.114,.167,'#d8bd8c')
                        f.box(a,height-.542,.891,.127,.152,.097,TEAK)


def _hedgerows(s,cx,cz,n,num):
    g=s.static
    half=36 if num==5 else 39
    for sign in (-1,1):
        start=13.687 if num!=5 else 14.252
        for j,u in enumerate(np.arange(start,half-1.2,.519)):
            g.orb(cx+sign*u,.242+.03*sin(j*2.859),cz+n*1.214,
                  .467,.431,.539,('#42532a','#526537','#4e6036','#485f2d')[j%4],6,3)
        for u in (17.38,29.82):
            if num!=5:s.place('Lecture halls | path light',cx+sign*u,-.154,cz+n*8.231,.172*sign)
        x=cx+sign*(half+8.0)
        for j in range(14):
            g.orb(x-6.074+.927*j,.157,cz+n*10.935,.656,.356,.432,
                  ['#4d6431','#46602f','#566538'][j%3],6,3)


def build(s):
    assert s.key=='xueyuan'
    _clean(s)
    kits(s)
    for k,cx,cz,n in HALLS:
        s.static.begin('Court halls | classroom '+str(k))
        f=Face(s.static,cx,cz,0,n)
        if k==5:_fifth(s,f)
        else:_reliefs(s,f,k)
        _wing(s,k,cx,cz,n)
        _hedgerows(s,cx,cz,n,k)
    s.notes.append(dict(section='No. 1, 2, 4 and 5 | revised cornices and glazing',
         evidence='evidence/court-halls.json',removedKerbBlocks=51,forecourts=len(PADS)))
    return entries()


def catalog(byid,add,ref,pose):
    for src,rec in REC['sources'].items():
        ref('HALLS.COURT.'+src,rec['title'],rec['url'],rec['note'],rec['date'])
    for key,src,front in [
        ('L101',['reopening'],'北门上方有深色挑檐、浅色托架和密排椽头。顶层是成排短窗，门廊下保留木色门扇。'),
        ('L102',['reopening'],'北面是连续的顶层玻璃短窗、直线檐口和三组铜色门扇。南侧小门厅上方有三列楼梯窗。'),
        ('L104',['fourth','reopening'],'南面门廊的石檐为阶梯形，顶层中央六扇短窗两边各嵌一对红格窗。'),
        ('L105',['fifth','opening'],'顶层有 32 个短窗位，下方有 15 个大开间。六根前柱之间为三组深色玻璃门。院落一侧另有小挑篷。')]:
        b=byid[key]
        b['sourceIds']=['HALLS.COURT.'+k for k in src]+b['sourceIds']
        b['facade']=front
        b['limits']='参照修缮或竣工实景。窗格、柱距、遮挡的侧翼与前场坡度为估计，开放情况以现场为准。'
    byid['L105']['aliases']=list(dict.fromkeys(byid['L105'].get('aliases',[])+['五教','五号实验楼','五号楼南门']))


def entries():
    shots=[
    ('1','front','一号楼北立面',[404.,8.145,-177.48],[403.116,2.416,-203.655],54,1.386,
     '檐下有密排浅色椽底，深色横板上是连续托架。大窗之间可见浅色如意纹。'),
    ('1','under','一号楼檐下托架',[405.328,7.191,-181.464],[397.294,3.243,-187.39],46,1.207,
     '从廊前看椽头、斗拱和方柱顶端逐层挑出的托石。'),
    ('1','wall','一号楼外墙纹样',[421.437,5.317,-177.285],[417.047,3.594,-184.882],53,1.22,
     '两层宽窗之间留着浅色纹样，竖向壁柱上有横分缝。'),
    ('2','new','二号楼翻新后的北面',[277.037,8.136,-177.036],[276.963,3.699,-203.471],57,1.37,
     '二号楼翻新后的北面顶层是一整排短窗。北门上方用平直的石檐收边。'),
    ('2','cornice','二号楼门廊石檐',[277.332,7.194,-181.393],[269.213,3.625,-189.324],45,1.314,
     '门廊上方是分层外挑的浅色石檐，下方为三组门扇。'),
    ('4','pairs','四号楼南立面',[276.612,8.347,-381.76],[277.683,3.669,-354.711],55,1.406,
     '四号楼与二号楼门廊相近，顶层中央六扇玻璃短窗两边各有一对红格窗。'),
    ('4','lattice','四号楼窗间的红格',[285.41,14.617,-380.71],[278.789,11.417,-368.972],40,1.293,
     '红色窄格由横竖两层构件组成，在玻璃短窗之间向后退进。'),
    ('5','front','五号楼南门与前场',[143.,7.577,-381.21],[143.853,3.816,-347.611],49,1.392,
     '顶层短窗排在长檐下，中间的门廊正对铺石前场。'),
    ('5','entry','五号楼门廊近看',[143.449,4.066,-380.78],[143.621,2.513,-364.034],58,1.333,
     '三组深色玻璃门上方有密排分格亮窗，楼牌立在偏右的一根方柱上。'),
    ('5','sill','五号楼挑檐与玻璃分格',[145.463,6.67,-380.92],[152.486,2.514,-368.419],51,1.354,
     '檐下短托架分列在浅色方柱上方，门扇向里退进。')]
    out=[]
    for num,k,title,t,e,fov,ratio,text in shots:
        src='fourth' if num=='4' else 'opening' if num=='5' else 'reopening'
        out.append(dict(id='L10'+num,code='refine-obs-courthalls-'+k+num,title=title,target=t,eye=e,
               fov=fov,aspect=ratio,description=text,url=REC['sources'][src]['url'],sourceTitle=REC['sources'][src]['title']))
    return out
