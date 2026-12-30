"""Haitang forecourt. Locally registered to the two visible cafe awnings.

Keep the old alignment of the office road and the museum path. The scene
combines the later folded shades with a single open shade in the rear court.
"""
from math import cos,sin,pi,tau,atan2,hypot,sqrt
import numpy as np
import shapely as sh
from shapely.geometry import box,Point,LineString,Polygon
from sitekit import ROOT,read,smooth
from sight_cafe import X,Z,Z2,ID,LAND,GROUND,STEP,EDGE
from sight_garden import bush,tree,limestone
DARK='#4b4540'
COPPER='#95603b'
IRON='#494345'
TIMBER=['#a0805d','#a48868','#966d4c','#bc9473']
FLOOR=.214
RED=['#ab3454','#832e4c','#bd445e','#90223c']
WEST=213.06
EAST=246.34

def boardwalk(g,x,z,X,Z,top):
    g.box((x+X)/2,(top-.191)*.5,(z+Z)/2,X-x,top+.129,Z-z,'#725740')
    n=int((X-x)/.152+.5)
    for j in range(n):
        width=(X-x)/n
        u=x+width*(j+.5)
        g.box(u,top-.025,(z+Z)*.5,width-.012,.05,Z-z-.01,'stone:'+TIMBER[(j*7+(j//7))%4])
        for v in np.arange(z+1.03+.391*(j%4),Z-.107,2.471):
            g.box(u,top+.002,v,width-.016,.005,.02,DARK)

def paving(g):
    g.begin('Haitang | grey aisle and three wood platforms')
    lawn=box(213.43,-110.763,251.741,-77.39)
    g.poly(lawn,.097,'lawn:#849951',.279)
    g.poly(box(219.3,-78.017,251.19,-74.55),.069,'lawn:#71854b',.212)
    g.box(249.012,.217,Z,5.438,.857,9.355,'stone:#79736a')
    g.box(249.009,.649,Z,5.439,.024,9.391,'tile:#918983')
    # The three treads in the main approach, and the second small apron.
    for i in range(3):
        top=LAND-(2-i)*.155-.015
        u=245.18+i*.445
        g.box(u,.03+(top-.03)*.5,Z-.776,.448,top-.03,7.761,STEP)
        g.box(u-.209,top-.019,Z-.776,.078,.04,7.784,EDGE)
    g.box(250.674,.264,Z2,2.404,.782,3.837,'tile:#7a7c81')
    for i in range(3):
        u=248.598+i*.353
        top=LAND-.155*(2-i)-.018
        g.box(u,.072+(top-.072)*.5,Z2,.351,top-.072,3.853,STEP)
        g.box(u-.159,top-.015,Z2,.063,.043,3.876,EDGE)
    t=LineString(smooth([(231.915,Z),(233.632,-100.704),(236.342,-98.997),
            (240.367,-97.456),(244.296,-95.371),(246.317,-90.943),
            (246.128,-86.71),(247.115,-83.762),(248.96,Z2)],3))
    walk=t.buffer(.888,quad_segs=4)
    g.poly(walk,GROUND-.024,'tile:#b5b2a9',.272)
    for d in np.arange(3.42,t.length-1.02,.92):
        p,q=t.interpolate(d),t.interpolate(d+.217)
        a=atan2(q.y-p.y,q.x-p.x)
        dx,dz=.839*sin(a),.839*cos(a)
        g.stroke(p.x-dx,p.y+dz,p.x+dx,p.y-dz,GROUND-.018,.018,'#8e8a84')
    g.poly(box(245.341,-100.19,251.62,-84.73),.134,'tile:#c3beb1',.276)
    g.poly(box(245.975,-83.957,251.62,-78.734),.141,'tile:#b5b5ac',.275)
    g.poly(box(WEST,-105.729,216.23,-78.125),.137,'tile:#afada6',.276)
    g.poly(box(WEST,Z-1.523,245.1,Z+1.523),GROUND,'walk:#858387',.318)
    for i in range(8):
        u=214.927+i*4.294
        g.box(u,GROUND-.005,Z,.147,.029,3.021,'#b38375')
    # Joint lines, staggered like the rectangular bricks under the cafe door.
    for i in range(21):
        v=Z-1.52+i*.152
        g.stroke(215.04,v,244.955,v,GROUND+.004,.0085,'#646568')
    for k in range(52):
        u=228.881+k*.302
        for j in range(19):
            v=Z-1.518+j*.152
            a=u+.151*(j%2)
            g.stroke(a,v+.008,a,v+.149,GROUND+.0035,.009,'#656463')
    boardwalk(g,219.157,-108.457,244.972,-103.771,FLOOR)
    boardwalk(g,241.73,-88.625,245.18,-84.88,.195)
    boardwalk(g,240.06,-82.865,245.173,-78.912,.19)
    # Stepping stones into the vine arbour, and low timber box seats at west end.
    for j in range(12):
        v=-100.412+j*.732
        for i in (-1,1):g.box(224.326+.331*i,.112,v,.615,.061,.595,'stone:#c3bdad')
    for k in range(4):
        x=219.748+k*.361
        for j in range(6):
            z=-104.159-.649*j
            if k in (0,3):
                for y in (.093,.509):
                    g.box(x,FLOOR+y,z,.343,.079,.601,'#a3815e')
                for t0 in (-1,1):
                    g.box(x,FLOOR+.29,z+t0*.234,.323,.404,.062,'#8d6a46')
            if j%2==0:
                g.box(x,FLOOR+.615,z,.344,.097,.562,'#c8a078')
    for z in (-104.337,-106.046,-107.745):
        g.box(220.292,.485,z,.089,.615,.091,'#925f40')
    g.box(220.284,.858,-106.061,.64,.137,3.966,'#987353')
    return walk

def cafe_chair(g):
    for sign in (-1,1):
        g.pipe([sign*.277,0.,-.263],[sign*.185,.471,-.173],.017,IRON,6)
        g.pipe([sign*.267,0.,.242],[sign*.204,.785,.199],.019,IRON,6)
        g.pipe([sign*.25,.047,.223],[sign*.19,.413,-.115],.013,IRON,6)
        g.pipe([sign*.274,.029,-.242],[sign*.188,.402,.129],.012,IRON,6)
        g.pipe([sign*.196,.405,-.173],[sign*.256,.652,-.168],.019,IRON,6)
        g.beam([sign*.257,.651,-.182],[sign*.228,.656,.208],.052,.031,COPPER)
    g.box(0,.423,-.003,.441,.043,.453,'#574c44')
    g.box(0,.451,-.002,.389,.023,.398,'#89715b')
    def back(t,y):return [.252*sin(t),y,.25*cos(t)+.035+.095*(y-.56)]
    for j in range(12):
        a,b=-1.23+2.46*j/12,-1.23+2.46*(j+1)/12
        h0,h1=.867-.095*a*a,.867-.095*b*b
        g.quad(back(a,.551),back(a,h0),back(b,h1),back(b,.551),'#514844')
        g.pipe(back(a,h0),back(b,h1),.018,COPPER,6)
        g.pipe(back(a,.556),back(b,.556),.013,IRON,5)
    for t in (-1.23,-.48,.48,1.23):
        g.pipe([.237*sin(t),.413,.176*cos(t)+.044],back(t,.806-.067*t*t),.012,IRON,6)

def shade(g,folded):
    g.post(0.,0.,.687,2.456,.021,IRON)
    g.orb(0,2.491,0,.052,.066,.052,DARK,7,4)
    for j in range(32):
        def point(i,k):
            a=tau*i/32
            if folded:
                r=[.037,.098,.164,.129,.302,.343][k]*(1.+.178*cos(i*pi/2))
                y=[2.457,2.343,2.091,1.962,1.264,1.137+.093*cos(i*pi*.5)][k]
            else:
                r=[.017,.301,.362,.586,1.17,1.194][k]*(1.+.021*cos(i*pi*.5))
                y=[2.453,2.406,2.367,2.29,2.112,2.048-.028*cos(i*pi*.5)][k]
            return [r*cos(a),y,r*sin(a)]
        for k in range(5):
            g.quad(point(j,k),point(j+1,k),point(j+1,k+1),point(j,k+1),RED[(j+3)%4])
        if not folded and j%4==0:g.pipe([0,1.849,0],point(j,4),.014,IRON,5)
    if folded:g.post(0,0,1.923,1.991,.149,'#663048',12)

def table(g):
    g.post(0,0,0.,.043,.252,DARK,12)
    g.post(0,0,.023,.745,.037,IRON)
    g.post(0,0,.713,.773,.481,IRON,28)
    g.disk(0,0,.459,.778,'#62594e',24)
    for i in range(4):
        a=tau*i/4
        g.pipe([0.,.437,0.],[.309*cos(a),.705,.309*sin(a)],.014,DARK)
        g.pipe([.093*cos(a),.233,.093*sin(a)],[0.,.277,0.],.015,DARK)

def bamboo(g):
    rng=np.random.default_rng(6967)
    for j in range(12):
        a=tau*j/12+.42
        dx0,dz0=.617*cos(a),.714*sin(a)
        base=np.array([dx0*.652,-.117,dz0*.59])
        tip=np.array([dx0*1.163,rng.uniform(3.6,5.31),dz0*1.371])
        col=('#6b7636','#879449','#958646')[j%3]
        g.pipe(base,tip,.021+rng.uniform(0,.017),col,5)
        for h in range(8):
            joint=base+(tip-base)*(.265+h*.096)
            head=joint+[.653*dx0,.676,.707*dz0]
            g.pipe(joint,head,.011,col,4)
            for m in range(15):
                start=joint+(head-joint)*rng.uniform(.02,1.)
                angle=a+m*2.39996
                length=rng.uniform(.19,.51)
                width=length*.137
                end=start+np.array([cos(angle),rng.uniform(-.534,.654),sin(angle)])*length
                mid=start*.526+end*.474+[0.,.059,0.]
                d=np.array([-sin(angle),.23,cos(angle)])*width
                g.quad(start,mid+d,end,mid-d,('#48632c','#71842e','#84a339','#9cab43')[m%4])

def fruit(g):
    rng=np.random.default_rng(38439)
    bark=['#6b5541','#685547','#5e4733','#594330']
    n=14
    # The low fork and the two trunks follow the dated inset of the old crabapple.
    for j,sign in enumerate((-1,1)):
        prev=None
        for x,y,z,r in ((0.,-.21,0,.316),(.011,.164,.021,.227),(.032,.812,.066,.203),
                          (.148,1.375,.128,.156),(.392,1.88,.204,.125),(.541,2.56,.297,.11),
                          (.68,3.12,.303,.086)):
            curr=[]
            for k in range(n):
                t=tau*k/n
                R=r*(1+.147*sin(k*2.+j))
                curr.append((sign*(x+.088)+R*cos(t),y+.022*sin(t),z*sign+R*sin(t)))
            if prev:
                for k in range(n):g.quad(prev[k-1],prev[k],curr[k],curr[k-1],bark[(k+j)%4])
            prev=curr
        for k in range(9):
            a=(.36+1.08*k)*sign
            start=np.array([sign*.469,2.221,.253*sign])
            stem=start+[sign*.394+.62*cos(a),1.093+.074*k,.764*sin(a)]
            end=stem+[1.209*cos(a),rng.uniform(.31,1.276),1.24*sin(a)]
            g.pipe(start,stem,.071,bark[k%4],7)
            g.pipe(stem,end,.047,bark[k%4],6)
            for m in range(5):
                twig=end+rng.uniform(-.77,.77,3)
                g.pipe(end,twig,.011,bark[m%4],5)
                g.orb(*twig,.477,.638,.513,('#516f38','#718842','#718a45','#889553')[m%4],7,4)
                for t in range(4):
                    q=twig+.496*np.array([cos(a+t*1.879),.791*sin(k+t),sin(a+t*1.879)])
                    g.orb(*q,.178,.192,.171,('#9aa047','#667938','#75974e','#839046')[t],5,3)

def arbor(site):
    g=site.static
    g.begin('Haitang | vine arbour')
    for x in (223.152,227.03,230.865):
        for z in (-92.015,-88.591):
            g.box(x,1.36,z,.181,2.718,.179,'#83664d')
            g.box(x,.236,z,.314,.36,.316,'stone:#a49988')
            g.box(x,2.677,z,.298,.181,.297,'#8d7357')
            g.pipe([x,.186,z],[x+.304,1.621,z+.072],.077,'#594737')
            g.pipe([x+.304,1.621,z+.072],[x,2.824,z+.404],.062,'#6b5947')
    for z in (-92.015,-88.591):g.box(227.,2.786,z,8.643,.174,.113,'#815d41')
    for i in range(17):
        g.box(222.997+.504*i,2.922,-90.233,.102,.153,4.557,'#a9845e')
    # The ground photo does not resolve individual joints beneath the vine.
    for j in range(43):
        x=223.171+(j%11)*.773
        z=-92.079+(j//11)*1.17
        for m in (-1,1):
            bush(site,x+m*.235,z+.15*m,1.159+.289*cos(j),j%3,2.901+.071*cos(j*2))
        if j<11 or j>32:
            bush(site,x,z+.313,1.016,j%3,2.181+.177*sin(j))
            for m in (-1,1):
                u=x+.328*m
                v=z+.384*m
                bottom=1.978+.501*cos(j*1.68+m)
                g.pipe([u,bottom,v],[x,3.03,z],.015,'#637b34',5)
                for l in range(9):
                    t=(l+.61)/9
                    o=u*(1-t)+x*t
                    w=v*(1-t)+z*t
                    a=2.39996*l+j
                    h=bottom*(1-t)+3.03*t
                    g.quad([o,h,w],[o+.103*cos(a),h-.177,w+.136*sin(a)],
                           [o+.218*cos(a),h-.225,w+.168*sin(a)],
                           [o+.125*cos(a),h-.083,w+.153*sin(a)],'#739138')
    for u in (226.117,229.607):
        g.box(u,.528,-90.724,2.287,.093,.471,'#89663d')
        for q in (-.88,.88):g.box(u+q,.284,-90.71,.182,.444,.342,'#b5a891')

def garden_light(g):
    g.post(0.,0.,-.18,.207,.126,'#979c99',9)
    g.post(0.,0.,.19,2.886,.059,'#d1d5d1',10)
    g.post(0.,0.,2.629,2.843,.076,'#56616b',10)
    g.post(0.,0.,2.833,2.934,.115,'#6f787a',12)
    for i in range(14):
        def pt(k,y,r):
            return (cos(tau*k/14)*r,y,sin(tau*k/14)*r)
        g.quad(pt(i,2.925,.115),pt(i,3.218,.297),pt(i+1,3.218,.297),
               pt(i+1,2.925,.115),'#e2e3cc')
    g.post(0.,0.,3.204,3.276,.374,'#b9bdbb',18)
    g.orb(0.,3.277,0.,.369,.097,.369,'#dadbd8',18,4)

def inventory(site):
    for name,fn in [('Haitang chair',cafe_chair),('Haitang cafe table',table),('Haitang bamboo',bamboo),
                    ('Crabapple in front of cafe',fruit),('Haitang folded shade',lambda g:shade(g,True)),
                    ('Haitang open shade',lambda g:shade(g,False))]:
        site.kit(name,fn)
    for i,(x,z,y,p) in enumerate(((226.521,-106.111,FLOOR,.336),
                 (233.763,-105.747,FLOOR,.067),(242.51,-105.767,FLOOR,.706),
                 (243.523,-86.675,.195,.98),(242.534,-80.94,.19,.024))):
        site.place('Haitang cafe table',x,y,z)
        site.place('Haitang folded shade' if i!=4 else 'Haitang open shade',x,y,z,p)
        for j in range(4 if i!=2 else 3):
            a=p+tau*j/(4 if i!=2 else 3)
            r=.853+.074*cos(i*7+j)
            site.place('Haitang chair',x+r*cos(a),y,z+r*sin(a),a-pi/2+.109*cos(j+i))
    site.place('Crabapple in front of cafe',241.472,.085,-99.063,-.11,1.142)
    for j in range(24):
        site.place('Haitang bamboo',218.51+1.237*j,.077,-109.348-.17*cos(j),j*2.39996,.957+.137*sin(j))
    site.kit('Haitang lamp',garden_light)
    arbor(site)
    site.static.box(231.867,.067,-109.525,30.647,.163,1.879,'lawn:#80934a')
    for k,(x,z,r) in enumerate(((236.833,-100.584,.441),(237.67,-100.01,.337),
                            (238.544,-99.677,.332),(239.884,-99.271,.491),(225.72,-103.993,.284),
                            (238.216,-91.415,.738),(239.14,-90.88,.316))):
        limestone(site.static,x,-.041,z,r,.217+r*.195,r*.546,.299+k*.122,36+k)
    for i,(x,z,v)in enumerate([(221.064,-82.363,.663),(235.736,-91.738,.621),
                (238.236,-88.221,.63),(228.717,-81.035,.876),(222.316,-81.68,.745),
                (247.794,-75.694,.788),(236.95,-76.149,.718)]):
        tree(site,x,z,1.694*i,v,i%3,.087)
    for j in range(44):
        x=231.262+j*.283+1.074*cos(j*3.62)
        z=-89.335+3.13*sin(j*.253)+.963*cos(j*2.69)
        if x<240.416:bush(site,x,z,1.618+.476*cos(j*.997),j%3,.047)
    for x,z in [(237.646,-100.409),(220.392,-100.157),(242.561,-94.713)]:
        site.place('Haitang lamp',x,.093,z,0,.916)
    site.place('Twin bins',215.757,.14,-100.05,pi*.5)
    # Avoid keeping the placeholder tree line in the middle of the brick aisle.
    for idx,x,z in [(1391,217.438,-108.284),(1392,216.697,-94.526),
                    (1423,247.568,-109.12),(1424,238.371,-85.396),(1425,225.564,-84.013)]:
        for part in (3,4):
            assert 215<site.inst[part][idx,0]<247
            site.inst[part][idx,[0,2]]=[x,z]

def build(site):
    walk=paving(site.static)
    inventory(site)
    for shape in [box(213.,-103.884,251.46,-100.671),
                  box(219.5,-108.524,245.15,-103.2),box(244.154,-107.8,249.84,-97.27),
                  box(241.313,-89.277,251.348,-78.476),box(222.112,-93.441,231.92,-87.5),walk]:
        site.protect(shape,'Haitang | terrace, walk and arbor',.398)
    return views()

def catalog(byid,add,ref,pose):
    b=byid[ID]
    b['aliases']=list(dict.fromkeys([*b['aliases'],'海棠树','西府海棠','海棠园咖啡','艺文雅苑小径','海棠园木台']))

def views():
    doc=read(ROOT/'evidence/sight-tea.json')
    return [dict(id=v['id'], code='refine-obs-sighttea-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
