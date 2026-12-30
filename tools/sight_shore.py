"""Lakeside steps and park furnishings, registered against the existing pond."""
from math import cos,sin,atan2,tau
from sitekit import ROOT,read,Point,LineString
from sight_garden import tree,bush,bench
import numpy as np

FIRST,LAST=39,50
STAIRS=[(1.095,.677,.273),(.677,.259,.377),(.259,-.158,.481),(-.158,-.576,.585)]
def geometry(rim):
    # Normals bisect the turn. Adjacent blocks share all their endpoints.
    normals=[]
    for i in range(FIRST,LAST+1):
        a,b,c=rim[i-1:i+2]
        ab=(b-a)/np.linalg.norm(b-a)
        bc=(c-b)/np.linalg.norm(c-b)
        d=(ab+bc)/(1+ab@bc)
        normals.append([-d[1],d[0]])
    return rim[FIRST:LAST+1],np.array(normals)

def stepwork(site):
    from observed_lotus import REED,SHORE
    g=site.static
    rim=site.inst[10][:,[0,2]].astype('d')
    points,normals=geometry(rim)
    stair=LineString(points)
    for n in [REED,SHORE+'0',SHORE+'1',SHORE+'2','Tuft']:
        old=site.places[n]
        site.places[n]=[row for row in old if stair.distance(Point(row[0],row[2]))>(
                         1.55 if n==REED else .638)]
        site.counts[n]=len(site.places[n])
    # The outer path and both end landings meet the existing walk at its top,
    # leaving the centre of each arc as a four-step, open approach to the water.
    g.begin('Lü Yuan | four stone courses at the southeast landing')
    def pt(i,u,d,h):
        A=points[i]+normals[i]*d
        B=points[i+1]+normals[i+1]*d
        x,z=A+(B-A)*u
        return [x,h,z]
    colors=['#c7beb2','#c5bcaa','#d3c9bd','#cbbda5','#b2ae9f','#d3c4ac']
    def interval(i,a,b,d,e,y,v,c,lower=-1):
        A,B,C,D=pt(i,a,d,y),pt(i,b,d,y),pt(i,b,e,v),pt(i,a,e,v)
        g.quad(A,B,C,D,c)
        if lower>0:
            g.quad(A,pt(i,a,d,lower),pt(i,b,d,lower),B,'rockface:#aaa397')
    for i in range(LAST-FIRST):
        length=np.linalg.norm(points[i+1]-points[i])
        for j,(d,e,h)in enumerate(STAIRS):
            cnt=max(2,round(length/(.812+.18*((i+j)%2))))
            for n in range(cnt):
                u,v=n/cnt,(n+1)/cnt
                interval(i,u,v,d,e,h,h,'rockface:'+colors[(2*i+3*j+n)%6],.123 if not j else h-.108)
                a,b=pt(i,u,d,h+.003),pt(i,u,e,h+.003)
                g.beam(a,b,.012,.008,'#7e7a70')
            if i==0 or i==LAST-FIRST-1:
                u=0 if i==0 else 1
                g.quad(pt(i,u,d,h),pt(i,u,e,h),pt(i,u,e,.11),pt(i,u,d,.11),'rockface:#b4ab97')
        # Cast-pebble shoulder, level bench strip, paving band and eased rear join.
        for d,e,y,Y,col in ((-.576,-.824,.585,.603,'gravel:#b2a897'),(-.824,-1.773,.603,.604,'gravel:#9b8f7c'),
                    (-1.773,-2.06,.604,.606,'gravel:#dbd6c8'),(-2.06,-3.707,.606,.605,'walk:#c1bcab'),
                    (-3.707,-4.07,.605,.603,'gravel:#d9d4c2'),(-4.07,-4.459,.603,.539,'walk:#b7ab96')):
            interval(i,0,1,d,e,y,Y,col)
            for k in range(round(length/.87)):
                f=k/round(length/.87)
                if d==-2.06:g.beam(pt(i,f,d,y+.004),pt(i,f,e,Y+.004),.014,.007,'#8a8176')
        interval(i,0,1,-4.459,-4.81,.539,.202,'stone:#aa9a84')
        for u in ([0] if i==0 else [1] if i==LAST-FIRST-1 else []):
            side=1 if u else -1
            # A short landing spans the width of the walk with two low risers.
            def end(t,d,y):
                return pt(i,u+t*side/length,d,y)
            for j in range(3):
                v=j*.379;h=.584-.119*j
                for d,e in ((-.575,-2.03),(-2.03,-3.717),(-3.717,-4.439)):
                    g.quad(end(v,d,h),end(v+.379,d,h),end(v+.379,e,h),end(v,e,h),'stone:#c4bdac')
                    g.quad(end(v+.379,d,h),end(v+.379,d,h-.13),end(v+.379,e,h-.13),end(v+.379,e,h),'stone:#a79f8d')
                for d in (-.575,-4.439):
                    g.quad(end(v,d,h),end(v+.379,d,h),end(v+.379,d,.128),end(v,d,.128),'stone:#aea596')
    # On the inside of the curved walk the lamp sits over the pebble border.
    x,_,z=pt(4,.314,-1.014,.6)
    lamppost(g,x,.598,z)
    # Tall trees rooted in the coarse shoulder, two small guard rings at the trunk.
    for j,(ind,u)in enumerate([(1,.22),(7,.24),(9,.689)]):
        x,_,z=pt(ind,u,-1.304,.605)
        g.disk(x,z,.488,.611,'#81745c')
        g.arc(x,z,.478,.618,.074,'#998f79',n=26)
        tree(site,x,z,j*1.63,.898+.151*j,j%3,.495)
    for i in [5,8]:
        x,y,z=pt(i,.42,-1.34,.602)
        t=points[i+1]-points[i]
        bench(site,x,z,atan2(t[1],t[0]),.605,.864)
    # Position the tapered approach rail-free, like both summer panoramas.
    for i in (9,):
        x,y,z=pt(i,.692,-4.685,.324)
        for j in range(3):
            bush(site,x+.376*j,z+.432*j,.741+.102*j,j%2,.193)
    site.notes.append(dict(section='Lü Yuan | landing',shoreStations=[FIRST,LAST],
                       tiers=[q[2]for q in STAIRS],source='evidence/sight-shore.json'))

def lamppost(g,x,y,z):
    pale='#ddd8c9'
    g.box(x,y+.082,z,.334,.164,.334,'stone:#b5a995')
    for a,b,r,c in ((.101,.493,.104,pale),(.45,.491,.13,'#c2baa8'),(.479,.626,.084,pale),
                    (.605,2.784,.063,pale),(2.702,2.978,.074,'#5d6059'),
                    (2.924,3.024,.142,'#616058'),(3.01,3.356,.148,'#f3e8ce'),
                    (3.326,3.394,.229,'#a5a191'),(3.379,3.432,.359,'#e8e5dc')):
        g.post(x,z,y+a,y+b,r,c,16)
    for a in np.arange(6)*tau/6:
        g.pipe((x+.133*cos(a),y+2.97,z+.133*sin(a)),(x+.239*cos(a),y+3.389,z+.239*sin(a)),.013,'#585e55',5)
    g.orb(x,y+3.407,z,.363,.063,.363,pale,18,4)
    for level in [3.077,3.137,3.197,3.257]:
        g.post(x,z,y+level,y+level+.017,.156,'#c1b9ad',16)
    g.box(x-.073,y+1.905,z,.029,.185,.087,'#996354')

def east(site):
    g=site.static
    g.begin('Lü Yuan | trees and wood seats around the open water')
    # A broad, shaded loop. Do not realign the older library walkway.
    for j,(x,z,r) in enumerate([(13.35,-217.761,.985),(19.2,-215.22,1.061),(24.12,-213.35,1.234),
                (29.622,-211.031,1.01),(53.906,-226.27,1.237),(56.48,-232.495,.957),
                (55.69,-243.106,1.23),(49.89,-253.381,.918),(45.52,-257.76,1.032),
                (43.476,-268.767,1.286),(41.49,-279.27,1.107),(38.72,-289.544,.934),
                (31.659,-300.927,1.2),(25.484,-306.641,1.041),(2.573,-305.211,1.14),
                (-12.78,-281.49,1.25),(-3.851,-263.431,1.18),(4.28,-250.766,.993)]):
        tree(site,x,z,j*.8,r,j%3,.197)
    for j,(x,z,angle) in enumerate([(49.161,-217.02,2.28),(50.592,-218.65,2.287),
                                      (28.152,-210.189,-2.897),(22.26,-211.916,-2.82)]):
        if j<2:
            site.place('Reading seat',x,.581,z,angle,.926)
        else:
            # Beds outside the walk are lower than the kerb.
            g.box(x,.031,z,2.46,.37,1.194,'stone:#aab0a4')
            site.place('Reading seat',x,.204,z,angle,.926)
    for i in range(18):
        a=i*.481
        x=57.217+.302*sin(a)
        z=-244.86+a
        bush(site,x,z,.789+.163*sin(a),i%2)
    for j in range(3):
        x,z=3.597-j*4.861,-243.018-3.111*j
        tree(site,x,z,j-.3,.893+.176*j,j%3,.16)
    for x,z in [(53.745,-243.637),(37.596,-287.734),(-2.437,-260.18),(6.148,-242.558)]:
        lamppost(g,x,.226,z)

def build(site):
    stepwork(site)
    east(site)
    return views()

def catalog(byid,add,ref,pose):
    b=byid['XY-GREEN']
    b['aliases']+=['绿园亲水台阶','荷花池石阶','绿园环池步道']
    b['limits']+='东南岸弧形台阶、树荫和园灯参考夏秋两季全景，弧长、踏步数及高度按护岸估计。'

def views():
    doc=read(ROOT/'evidence/sight-shore.json')
    return [dict(id=v['id'], code='refine-obs-sightshore-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
