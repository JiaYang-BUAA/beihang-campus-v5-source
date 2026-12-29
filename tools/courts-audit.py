"""Read the emitted V5 triangles, not just the parameters of the generators.

Elevations and checks concern this model only. They are not measurements of
the site or routing advice. No network or original photographs are required.
"""
import json
import re
import runpy
import sys
import numpy as np
from sitekit import ROOT, read, array

prev=runpy.run_path(str(ROOT/'tools/field-audit.py'))
Scene,hits,path_check,distinct=[prev[k]for k in ('Scene','hits','path_check','distinct')]
prefix=re.compile(r'^refine-obs-court(?:link|academic|halls|garden|life[23]?|sh[234]?|hz[234]?)-')


def block(t,x,z,X,Z,low=-.41,high=99):
    a,b=t.min(1),t.max(1)
    return t[((a<=[X,high,Z])&(b>=[x,low,z])).all(1)]


def line(a,b,n=201):
    return np.linspace(a,b,n)


def chain(p,n=201):
    return np.concatenate([line(a,b,n)for a,b in zip(p,p[1:])])


def walk(t,points,ceiling,step,low=.032):
    return path_check(t[t[:,:,1].max(1)<ceiling],points,step,low)


def near(t,axis,x,z,low,high):
    """Return every surface crossed by a finite ray, including the back."""
    q=np.array([x,z])
    u=t[:,:,[a for a in range(3)if a!=axis]]
    ok=(u.min(1)<=q+.00001).all(1)&(u.max(1)>=q-.00001).all(1)
    a,b,c=u[ok].transpose(1,0,2)
    if not len(a):return np.array([])
    def det(p,r):return p[:,0]*r[:,1]-p[:,1]*r[:,0]
    den=det(b-a,c-a)
    valid=abs(den)>1e-9
    den[~valid]=1
    f=det(q-a,c-a)/den
    g=det(b-a,q-a)/den
    v=t[ok,:,axis]
    value=v[:,0]*(1-f-g)+f*v[:,1]+g*v[:,2]
    use=valid&(f>=-1e-6)&(g>=-1e-6)&(f+g<=1.000001)&(value>=low)&(value<=high)
    return np.unique(value[use].round(5))


def xueyuan(g):
    stats={}
    t=g.region((76,-445,464,-146),-.49,33.)
    # The 1950s teaching cluster replaces V3 and V4 geometry in a very
    # confined area. Check for stuck decals and duplicate positional faces.
    site=g.region((85,-414,464,-146),-.196,21.4,[g.static])
    stats['distinctStaticTriangles']=distinct(site)
    big=site[np.ptp(site[:,:,0],axis=1)+np.ptp(site[:,:,2],axis=1)>139]
    # Inherited deep terrain triangles are exempt. A misordered circular
    # light argument once produced an enormous horizontal plate over a road.
    assert not len(big[(big[:,:,1].min(1)>.122)&(big[:,:,1].max(1)<.168)])
    west=block(t,342.51,-409.86,462.9,-371.204)
    roof=hits(west,[(x,z)for z in (-397.,-391.,-385.)for x in (347.9,354.38,379.8,427.58,451.9,458.2)])
    assert np.allclose(roof.reshape(3,6),[13.19,13.19,17.164,17.164,13.19,13.19],atol=.025),roof
    stats['thirdRoofLevels']=sorted(set(roof.round(3).tolist()))
    for x in (343.155,462.045):
        for z in (-394.627,-380.911):
            assert len(near(west,0,12.815,z,x-.041,x+.041))>0,(x,z)
    # No west windows, horizontal belts or eaves suspended in front of No.1.
    ghost=block(t,343.032,-187.71,343.356,-150.19,1.15,18.11)
    lo,hi=ghost.min(1),ghost.max(1)
    assert not (((lo[:,2]>-165.001)|(hi[:,2]<-170.985))&(lo[:,0]>343.02)&(hi[:,0]<343.39)).any()
    grille=g.placements('Lecture halls | square lattice')
    assert not np.any((abs(grille[:,2]+177.252)<.033)&(grille[:,0]<317))
    assert np.sum(abs(grille[:,2]+380.748)<.04)==8
    assert np.sum(abs(grille[:,2]+382.574)<.04)==8
    stats['pairedAtticGrilles']={'No2':0,'No3':8,'No4':8}
    # The two carriageways have no old piers in them. Also check the real
    # extension to the western face of No.1 beyond the old x=343.2 end.
    arches=g.placements('Court arcade | moulded arch')
    piers=g.placements('Court arcade | stepped pier')
    assert len(arches)==18
    paths={}
    for side,edge,end in [('north',-366.2,-356.2),('south',-201.1,-190.1)]:
        assert not np.any((piers[:,2]>edge-.517)&(piers[:,2]<end+.517))
        arc=block(t,334.6,edge-.103,341.,end+.105)
        for x in (335.76,337.782,339.841):
            y=hits(arc[arc[:,:,1].max(1)<1.18],line((x,edge+.08),(x,end-.08),141))
            assert np.isfinite(y).all() and y.min()>.08 and y.max()<.142,(x,edge,y.min(),y.max())
            for z in np.linspace(edge+.08,end-.08,13):
                assert not len(near(arc,1,x,z,.145,3.98)),(x,z)
        paths[side+'Arcade']=walk(t,line((337.8,edge-5),(337.8,end+5),611),.555,.09)
    cross=hits(t[t[:,:,1].max(1)<9.05],line((332.05,-167.911),(348.99,-167.911),261))
    assert np.isfinite(cross).all() and min(cross)>8.88 and max(cross)<9.22
    stats['arches']=len(arches)
    stats['piers']=len(piers)
    for i,(x,z,end)in enumerate(((404.,-190.269,-183.626),(277.,-190.269,-183.626),
                                  (402.6,-366.02,-372.32),(277.,-366.02,-374.425),
                                  (143.,-366.02,-374.425)),1):
        for dx in (-6.,.071,6.):
            k=f'hall{i}/{dx}'
            paths[k]=walk(t,line((x+dx,z),(x+dx,end),221),.493,.045,.081)
    paths['courtCrossing']=walk(t,line((81.448,-413.015),(204.232,-413.015),1448),.411,.051,.04)
    paths['courtSteps']=walk(t,line((158.625,-413.334),(158.625,-399.838),260),.437,.072)
    assert len(g.placements('Fifth court | sapling'))==len(g.placements('Fifth court | slatted seat'))==4
    cap=hits(t,[(166.137,z)for z in (-428.432,-424.246,-420.021)])
    assert min(cap)>1.25 and cap[1]>2.07 and cap[1]-max(cap[0],cap[2])>.43,cap
    stats['lightwell']=cap.round(3).tolist()
    # West canteen and the apartment paths. The deep stair windows on each
    # tower must stay behind their frames, including at the top storey.
    life=g.region((-233.9,-483,-2,3),-.49,27)
    west=g.region((-231,-145,-213.94,-40),-.125,18.3,[g.static])
    def facade(points):return hits(west*[-1,1,1],points,axis=0)-217.
    depth=facade([(h,u+side*1.747-92.5) for h in (4.934,6.149,8.91,10.103,12.887,14.072,16.929)
                  for u in (-18.72,15.95) for side in (-1,1)])
    assert np.all((depth>4.149)&(depth<4.227)),depth
    stats['recessedStairLights']=len(depth)
    paths['westRamp']=walk(west,line((-229.11,-102.34),(-217.559,-102.34),272),.85,.015,.149)
    for i,u in enumerate((-18.72,-1.385,15.95)):
        paths['west'+str(i)]=walk(west,line((-225.25,u-92.5),(-217-(.468 if i==1 else 4.055),u-92.5)),.85,.166,.149)
    north=block(life,-233.,-479.,-151.,-407.41)
    assert np.allclose(hits(north,[(1.75,-427.006+z)for z in (-.38,.41)],axis=0),-162.431,atol=.004)
    assert np.allclose(hits(north,[(1.408,-421.279),(1.408,-423.544),(1.408,-422.27)],axis=0),
                       [-162.523,-162.523,-162.361],atol=.004)
    for k,route in [
        ('one',[(-195.105,-21.19),(-195.105,-30.04)]),
        ('two',[(-133.323,-45.45),(-133.323,-30.)]),
        ('fourWest',[(-194.969,-175.99),(-194.969,-160.51),(-215.892,-160.51),(-215.892,-151.733),(-196.767,-151.733),(-196.767,-148.931)]),
        ('fourEast',[(-194.969,-175.99),(-194.969,-160.51),(-174.641,-160.51),(-174.641,-151.733),(-196.767,-151.733),(-196.767,-148.931)]),
        ('nine',[(-116.074,-171.99),(-116.074,-155.903),(-89.,-155.903)]),
        ('nineLane',[(-116.074,-171.99),(-116.074,-162.035),(-154.984,-162.035),(-154.984,-188.55)]),
        ('ten',[(-50.993,-171.971),(-50.993,-155.988),(-77.95,-155.988)]),
        ('tenEast',[(-50.993,-171.971),(-50.993,-155.988),(-11.197,-155.988),(-11.197,-188.529)]),
        ('northGate',[(-162.312,-427.006),(-153.485,-427.006),(-153.485,-414.93),(-153.485,-409.567)]),
        ('northCorner',[(-228.123,-419.174),(-228.123,-417.036),(-224.133,-417.036)]),
        ('northWalk',[(-192.57,-418.641),(-192.57,-409.94)])]:
        paths[k]=walk(life,chain(route,351),.465,.099,.031)
    stats['paths']=paths
    return stats


def shahe(g):
    stats={}
    stairs=g.region((-178,251,-144,300),-.2,25.)
    for x,z,y in [(-155.337,288.632,.659),(-155.337,290.211,.503),(-155.337,290.562,.347),
                  (-155.337,291.145,.183),(-162.159,287.755,.659),(-162.511,287.755,.503),
                  (-162.776,287.755,.347),(-163.301,287.755,.183)]:
        assert abs(near(stairs,1,x,z,.005,1.).max()-y)<.013
    for x,lo,hi in [(-155.461,287.231,287.435),(-158.44,287.49,287.654),(-152.444,289.645,289.796)]:
        assert lo<near(stairs,2,x,2.581,287.05,292.5).max()<hi
    for i in range(5):
        for j in range(4):
            p=near(stairs,0,2.771+5.024*j,256.92+5.623*i-1.777,-161.4,-160.05)
            assert abs(p.min()+160.512)<.008
    stats['secondLabWindowDepths']=20
    all5=g.region((-178.8,88.76,-82.9,250.187),-.2,39.)
    stats['westRoofs']=[]
    for x,z,lo,hi in ((-93.5,99.25,35.695,35.775),(-134.75,100.1,35.44,35.53),
                      (-104.348,93.49,32.702,32.832),(-157.772,193.127,13.43,13.55),
                      (-158.23,120.893,13.72,13.94),(-158.573,103.113,17.4,17.7),
                      (-158.833,148.14,17.1,17.5),(-161.363,233.517,20.8,22.55),
                      (-142.865,189.532,20.8,22.85),(-145.74,121.7,20.8,22.6)):
        v=near(all5,1,x,z,.01,38 if lo>30 else 28).max()
        assert lo<v<hi,(x,z,v)
        stats['westRoofs'].append([x,z,float(v)])
    for x,z,expected in ((-89.912,146.143,.355),(-89.029,146.143,.228),(-88.367,146.143,.163)):
        assert abs(near(all5,1,x,z,0,.9).max()-expected)<.011
    for y,z,expected in ((1.737,146.917,-90.763),(1.736,145.1,-90.443),(10.631,153.396,-90.446),
                         (12.371,96.161,-85.369),(12.638,105.966,-85.637),(12.638,105.46,-85.758),
                         (13.299,133.648,-136.695),(2.631,198.046,-171.362),(8.616,187.029,-174.169),
                         (6.01,237.119,-167.311),(9.139,103.033,-162.37),(5.173,147.67,-162.37)):
        assert np.min(abs(near(all5,0,y,z,expected-.478,expected+.453)-expected))<.017,(y,z,expected)
    t=g.region((-249.92,327.17,-173.14,389.6),-.32,24.)
    for j in range(5):
        for x,z in ((-200.424,337.576-.362*j),(-197.881+.362*j,343.096)):
            assert abs(near(t,1,x,z,.083,1.04).max()-(.994-.152*j))<.013
    # The old pier must no longer divide the recessed entrance.
    recess=near(t,2,-200.433,2.691,333.78,340.328).min()
    assert 338.79<recess<339.38
    stats['eighthLabRecessZ']=float(recess)
    for i in range(17):
        assert abs(near(t,1,-197.817,370.486-i*.365,.083,3.387).max()-(3.247-.1769*i))<.016
    for i in range(6):
        u=(-13.376+i*3.91-1.939) if i<5 else (-13.376+4*3.91+1.935)
        q=near(t,1,-191.49-u,371.617,.01,2.11)
        assert q.min()<.219 and q.max()>1.79
    for j in range(5):
        for k,level in enumerate((3.361,8.044,12.794)):
            u=-13.376+j*3.91+.794
            a=near(t,1,-191.49-u,371.494,level-.177,level+1.37)
            assert min(abs(a-(level+.1485)))<.005 and min(abs(a-(5.722+4.746*k-1.854)))<.005
    stats.update(eighthLabOuterTreads=17,eighthLabEntrySteps=5,eighthLabBracedColumns=6,eighthLabRailings=15)
    return stats


def hangzhou(g):
    stats={}
    dining=g.region((8,-282.8,96.03,-230.86),-.41,13.6)
    music=g.region((-81.4,-224.211,-29.59,-192.37),-.39,32.4)
    care=g.region((20.31,-224.21,81.38,-183.782),-.38,32.521)
    paths={}
    for k,t,route,count,ceiling,step in [
        ('westSteps',dining,[(12.58,-263.56),(17.915,-263.56)],201,1.63,.183),
        ('southSteps',dining,[(18.62,-234.25),(26.546,-234.25)],201,1.67,.16),
        ('terrace',dining,[(25.68,-234.122),(92.8,-234.122)],1001,1.6,.05),
        ('westPath',dining,[(11.717,-282.214),(11.717,-232.24)],611,.59,.07),
        ('musicSteps',music,[(-51.125,-223.57),(-51.125,-193.406)],801,1.32,.17),
        ('musicRamp',music,[(-30.76,-223.41),(-30.76,-216.758),(-38.436,-216.758),
                      (-38.436,-214.59),(-30.683,-214.59),(-30.683,-202.21)],201,1.404,.052),
        ('medicalSteps',care,[(51.144,-223.78),(51.144,-186.468)],1001,1.338,.171),
        ('medicalRamp',care,[(30.744,-222.76),(30.744,-215.73),(38.823,-215.73),
                      (38.823,-213.48),(30.776,-213.48),(30.776,-201.12)],201,1.414,.055)]:
        paths[k]=walk(t,chain(route,count),ceiling,step,.05)
    stats['paths']=paths
    f=care[(care[:,:,2].min(1)>-187.33)&(care[:,:,2].max(1)<-183.782)]*[1,1,-1]
    depth=hits(f,[(29.61+41.06*(i+.5)/29,6.058) for i in range(29)],axis=2)
    openWindows=np.flatnonzero(depth>186.3)+1
    assert np.array_equal(openWindows,[7,11,14,17,23])
    reveal=hits(f,[(50.,10.94),(50.,7.849)],axis=2)
    assert 1.4<reveal[1]-reveal[0]<1.75
    stats['topHungWindows']=openWindows.tolist()
    stats['upperRecess']=round(float(reveal[1]-reveal[0]),4)
    from observed_forum import TOE,LAND,LOW,HIGH
    stairs=g.region((-20.73,-224.,20.71,-171.08),-.39,37.85,[g.static])
    stats['northStaticTriangles']=distinct(stairs)
    stone=stairs[(stairs[:,:,1].max(1)<6.248)&(stairs[:,:,2].min(1)>-221)]
    rise=(HIGH-LOW)/36
    flight=(LAND-TOE-2.10)/2
    for x,n in [(-7.61,18),(.353,6),(8.184,18)]:
        q=[(x,b+(j+.493)*flight/n)for b in [TOE,TOE+flight+2.1]for j in range(n)]
        assert np.allclose(hits(stone,q),LOW+rise*(18/n)*np.arange(1,n*2+1),atol=.004)
        paths['northSteps/'+str(x)]=walk(stone,line((x,TOE+.002),(x,LAND-.007),1331),6.248,rise*(18/n)+.022)
    b=g.region((-11.21,-189.56,11.213,-176.901),-.19,6.301)
    floor=hits(b[b[:,:,1].max(1)<6.295],[(x,z)for x in np.linspace(-10.965,10.965,43)for z in np.linspace(-188.989,-177.68,24)])
    assert floor.max()<1.208 and floor.min()>1.18
    stats['centralCourtSamples']=len(floor)
    mark=stairs[(stairs[:,:,2].min(1)>-222.44)&(stairs[:,:,2].max(1)<-221.3)&(stairs[:,:,1].max(1)<1.79)]
    hole=hits(mark,[(1.111,1.148),(1.111,1.477),(1.111,.63),(2.008,1.39),(.95,.353)],axis=2)
    assert hole[0]==-np.inf and np.isfinite(hole[1:]).all()
    stats['openHeart']=True
    return stats


def paint(g,key):
    """Compare independent horizontal ray hits on paint and road materials."""
    from court_markings import bands
    paint=[]
    roads=[]
    # An independent survey of the actual exported layers. Do not assume
    # that a point on the nominal centreline is inside the pavement.
    for name,v,indices in g.parts():
        if name not in ('Warm grey asphalt','Site | road','V4 | asphalt finishes','Site | paint'):continue
        good=(v[:,1]>.07)&(v[:,1]<.167)
        t=v[indices[good[indices].all(1)]]
        if not len(t):continue
        # The two branch mouths are gently graded. Classify by slope,
        # not by the total change in height over the whole joined span.
        normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        flat=t[np.linalg.norm(normal[:,[0,2]],axis=1)<.05*abs(normal[:,1])]
        if name=='Site | paint':paint.append(flat)
        else:roads.append(flat)
    road=np.concatenate(roads).astype(float)
    colour=np.concatenate(paint).astype(float)
    stripeCount=0
    rows=list(bands(key))
    if key=='hangzhou':
        rows.append((96,-229.,8.,.65,0.,1.2,.102,6))
    checks=[]
    for x,z,w,h,dx,dz,level,n in rows:
        for k in range(n):
            u=k-(n-1)*.5
            xx=x+u*dx
            zz=z+u*dz
            checks.extend((xx+w*t,zz+h*v) for t in (-.49,0,.49) for v in (-.49,0,.49))
            stripeCount+=1
    def compare(points):
        asphalt=hits(road,points)
        finish=hits(colour,points)
        ok=np.isfinite(asphalt)&np.isfinite(finish)
        assert ok.all(),(key,'marking outside asphalt',np.asarray(points)[~ok][:5])
        delta=finish-asphalt
        assert np.min(delta)>.006 and np.max(delta)<.021,(key,float(delta.min()),float(delta.max()),
                                            points[delta.argmin()],points[delta.argmax()])
        return [len(points),round(float(delta.min()),5),round(float(delta.max()),5)]
    result=dict(rows=len(rows),stripes=stripeCount,samplesMinMax=compare(checks))
    if key=='shahe':
        attrs=g.d['nodes'][5]['extensions']['EXT_mesh_gpu_instancing']['attributes']
        t=array(g.d,g.data,attrs['TRANSLATION'])
        a=array(g.d,g.data,attrs['ROTATION'])
        scale=array(g.d,g.data,attrs['SCALE'])
        assert np.allclose(a,[0,2**-.5,0,2**-.5]) and np.allclose(scale,1.)
        local=next(g.parts([g.d['nodes'][5]]))[1]
        points=np.concatenate([local[:,[2,0]]*[1,-1]+[x,z]for x,y,z in t])
        grade=hits(road,points).reshape(len(t),-1)
        assert np.isfinite(grade).all() and np.max(abs(grade-(t[:,1,None]+local[:,1].min())))<.0022
        result['instancedCorners']=len(points)
        for j,(x0,x1,z) in enumerate([(195.,201.78,317.355),(211.99,216.1,29.102)]):
            levels=hits(road,line((x0,z),(x1,z),371))
            assert np.isfinite(levels).all() and min(levels)>.099 and max(abs(np.diff(levels)))<.012
    if key=='hangzhou':
        result['yellowDashes']=compare([(x,z+v)for x in (-98.6,96.) for z in np.arange(-223.,246.,9.)for v in (-1.81,0,1.81)])
    return result


def run(key):
    g=Scene(key)
    rec=read(ROOT/'evidence'/('site-built-'+key+'.json'))
    campus=read(ROOT/'src/assets/campuses.json')['campuses'][key]
    assert g.sha==rec['model']['sha256']==campus['assets']['lite']['sha256']
    new=[p for p in rec['entries']if prefix.match(p.get('code',''))]
    views={v['code']:v for v in new}
    assert len(views)==len(new)=={'xueyuan':45,'shahe':28,'hangzhou':20}[key]
    byid={b['id']:b for b in campus['items']}
    for code,pose in views.items():
        b=byid[pose['id']]
        a=[v for v in b['near'] if len(v)>3 and (v[3] or {}).get('code')==code]
        assert len(a)==1 and a[0][0]==pose['title']
        assert np.allclose(a[0][1:3],[pose['target'],pose['eye']]) and int(a[0][3]['fov'])==pose['fov']
        assert any(k==pose['title']and note for k,note in b['fieldNotes'])
        assert any(campus['sources'][q]['url']==pose['url'] for q in b['sourceIds'])
    links=[]
    for name in campus['names']:
        for title,code,*_ in name.get('doors',[]):
            if not prefix.match(code):continue
            assert views[code]['id']==name['id'] and title
            links.append(code)
    assert links
    check={'xueyuan':xueyuan,'shahe':shahe,'hangzhou':hangzhou}[key](g)
    check['paint']=paint(g,key)
    print(key,len(new),len(links),list(check),flush=True)
    return dict(sha256=g.sha,newViews=len(new),viewShortcuts=len(links),
        places=sorted({row['id'] for row in new}),checks=check)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions are required.')
    checks={k:run(k)for k in (sys.argv[1:] or ('xueyuan','shahe','hangzhou'))}
    if len(checks)==3:
        (ROOT/'qa').mkdir(exist_ok=True)
        (ROOT/'qa/courts-audit.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
