"""Read the exported Shahe sports groups and bell, their ground levels and their views.

These checks concern the deliverable mesh. Dimensions, access and counts
on site cannot be certified from the model or the public photographs.
"""
from pathlib import Path
import sys
import json
import runpy
import hashlib
from math import sin,cos,pi,atan2
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from sitekit import read,array
helpers=runpy.run_path(str(ROOT/'tools/field-audit.py'))
Scene,hits,path_check,distinct=[helpers[k]for k in ('Scene','hits','path_check','distinct')]


def axes(t,origin,angle):
    q=t.copy()
    q[:,:,[0,2]]=(q[:,:,[0,2]]-origin)@np.array([[cos(angle),-sin(angle)],[sin(angle),cos(angle)]])
    return q


def stand(g):
    origin=np.array([350.57,269.06])
    theta=atan2(14.24,60.92)
    unit=axes(g.region((331.,224.,377.,313.),-.24,7.65),origin,theta)
    top=1.911
    test=unit[unit[:,:,1].max(1)<5.034]
    checks={}
    # Each row is a repeated assembly of 21 independent chair shells,
    # posts and feet. Check the pitch and each foot against the real deck.
    seats=0
    for key,count in [('blue',18),('amber',18),('red',9)]:
        name='Shahe stand '+key
        positions=g.placements(name).astype(float)
        assert len(positions)==count
        coords=(positions[:,[0,2]]-origin)@np.array([[cos(theta),-sin(theta)],[sin(theta),cos(theta)]])
        meshes=[]
        for _,v,i in g.parts([g.names[name]]):meshes.append(v[i])
        tri=np.concatenate(meshes)
        distinct(tri)
        tops=hits(tri,[(.118,k*.521*.936)for k in range(-10,11)])
        assert np.allclose(tops,.369,atol=.002)
        probes=np.concatenate([coords+[.023,.521*.936*k]for k in range(-10,11)])
        floors=hits(test,probes)
        delta=floors-np.tile(positions[:,1],21)
        assert np.isfinite(delta).all()and abs(delta).max()<.002,(key,abs(delta).max())
        seats+=len(delta)
    checks['modelFeet']=seats
    assert seats==945
    # The bottom stairs start outside the front curb. The front railing
    # must stop at both sides of every landing and the ramps must reach it.
    trace=[]
    stairs=unit[unit[:,:,1].max(1)<2.005]
    for v in (-18.81,-6.297,6.215,18.728):
        z=v*.936
        for j in (-.41,0.,.41):
            p=np.linspace((10.258,z+j),(4.975,z+j),381)
            h=hits(stairs,p)
            assert h.min()>.113 and np.max(np.abs(np.diff(h)))<.172,(v,j,h.min(),np.max(np.abs(np.diff(h))))
            assert np.count_nonzero(np.diff(h)>.1)==11
            assert abs(h[-1]-top)<.002
            assert np.allclose(hits(unit,p),h,atol=.002),(v,j)
            trace.append(len(h))
        inner=np.linspace((4.864,z),(-4.213,z),357)
        levels=hits(unit,inner)
        assert np.sum(np.diff(levels)>.117)==16 and abs(levels[-1]-4.823)<.012,(z,levels[-1])
    checks['outerFlightSamples']=sum(trace)
    checks['aisles']=4
    checks['rowAisleSamples']=4*357
    checks['static']=distinct(g.region((339.,239.,367.,302.),-.181,8,[g.static]))
    return checks


def track(g):
    t=axes(g.region((298.,180.,482.,384.),-.5,11.),[412.65,282.4],np.deg2rad(12.77))
    s=t[t[:,:,1].max(1)<.392]
    result={}
    for i,z in enumerate((-32.586,32.373)):
        path=np.linspace((-70.037,z),(-46.579,z),589)
        result['entrance'+str(i+1)]=path_check(s,path,.062,.076)
        headroom=t[t[:,:,1].min(1)<3.28]
        for offset in (-.91,0.,.91):
            h=hits(headroom,path+[0.,offset])
            assert h.max()<.314,(i,path[h.argmax()],h.max())
        lintel=hits(t,[(-57.13,z)])[0]
        assert 3.48<lintel<3.64,lintel
    p=np.linspace((-71.6,-36.387),(-71.6,38.694),1201)
    result['back']=path_check(s,p,.035,.105)
    # At both ends check old jump-box positions, the new sector and the
    # original numerals and track. Include the actual instanced layers.
    allparts=[t]
    for name,originY in (('Athletics',.128),('Central turf',.169)):
        pos=g.placements(name)
        assert np.allclose(pos,[[412.65,originY,282.4]],atol=.001)
        for _,v,i in g.parts([g.names[name]]):allparts.append(v[i]+[0.,originY,0.])
    combined=np.concatenate(allparts)
    bands=hits(combined,[(x,z)for x in (0.,4.,11.,17.)for z in (-65.195,65.195)])
    assert np.allclose(bands,.119,atol=.002),bands
    assert np.allclose(hits(combined,[(-14.,60.),(-8.,59.)]),.145,atol=.002)
    assert np.allclose(hits(combined,[(-7.045,-58.729)]),.9835,atol=.003)
    result['sectorTests']=len(bands)+3
    pts=[(sgn*(36.5+1.22*(j+.5)),z)for sgn in (-1,1)for j in range(8)for z in np.arange(-40.,39.,.72)]
    levels=hits(combined,pts)
    assert levels.min()>.118 and levels.max()<.213,(levels.min(),levels.max())
    result['lanes']=len(levels)
    coords=np.array([[-57.13,z]for z in (-32.586,32.373)])
    for k in ('Way tree','Braced sapling','Cycle blue','Cycle gold','Twin bins'):
        u=g.placements(k)
        x,z=(u[:,[0,2]]-[412.65,282.4]).T
        theta=np.deg2rad(12.77)
        q=np.c_[cos(theta)*x+sin(theta)*z,-sin(theta)*x+cos(theta)*z]
        assert (np.linalg.norm(q[:,None,:]-coords,axis=2)>1.19).all(),k
    return result


def west(g):
    bounds=(-137.1,-335.41,-17.5,-265.2)
    t=g.region(bounds,-.127,11,[g.static])
    detail=distinct(t)
    assert 'west-volley' not in g.names
    R={}
    # All twelve basketball rims and four football goals are still present.
    for name,count in (('west-basket',6),('west-soccer',2)):
        tr=g.placements(name)
        assert len(tr)==count
        allparts=np.concatenate([v[ix]for _,v,ix in g.parts([g.names[name]])])
        detail+=distinct(allparts)
        if name=='west-basket':
            rims=hits(allparts,[(x,z)for x in (.231,-.231)for z in (12.32,-12.32)])
            assert np.allclose(rims,3.061,atol=.007),rims
            R['basketballRims']=len(tr)*2
        else:
            high=hits(allparts,[(0,z)for z in (18.35,-18.35)])
            assert np.allclose(high,2.12,atol=.002),high
            arcs=hits(allparts,[(side*(1.715+5.756*np.sin(a)),sign*(18.35-5.756*np.cos(a)))
                       for side in (-1,1)for sign in (-1,1)for a in np.linspace(.049,1.533,92)])
            assert np.allclose(arcs,.022,atol=.002),(arcs.min(),arcs.max())
            R['roundedArcSamples']=len(arcs)*count
            R['goals']=len(tr)*2
    R['checkedTriangles']=detail
    # The shared post replaces two isolated ones. Check the rectangular
    # padding and the position previously occupied by the duplicate poles.
    posts=hits(t,[(x,-303.875)for x in (-45.25,-28.25)])
    assert np.allclose(posts,4.321,atol=.003),posts
    near=hits(t[t[:,:,1].max(1)<2.28],[(x,z)for x in (-45.25,-28.25)for z in (-304.89,-302.86)])
    assert np.allclose(near,.225,atol=.002),near
    for _,v,i in g.parts([g.main],'V2 white mineral paint'):
        p=v[i];a,b=p.min(1),p.max(1)
        assert not ((a[:,0]>-135.26)&(b[:,0]<-65.37)&(a[:,2]>-293.27)&(b[:,2]<-274.51)&(b[:,1]<2.3)).any()
    # Open gates link both sides of each court to paved ground. Check the
    # headroom beneath each lintel and both edges of the walkable strip.
    roads=g.region((-141.,-337.,-17.4,-264.1),-.51,2.75)
    roads=roads[roads[:,:,1].min(1)<2.75]
    R['approaches']={}
    for code,start,stop in (
        ('east',(-21.813,-303.875),(-18.219,-303.875)),
        ('west',(-88.067,-319.59),(-96.17,-319.59)),
        ('between',(-54.625,-302.02),(-59.071,-302.02)),
        ('north',(-90.67,-297.957),(-90.67,-302.98)),
        ('northwest',(-99.676,-297.956),(-99.676,-304.13)),
        ('south',(-59.63,-273.758),(-59.63,-265.909)),
        ('southwest',(-99.676,-273.899),(-99.676,-266.34))):
        pts=np.linspace(start,stop,161)
        shift=np.array([0,.608]if start[1]==stop[1]else[.608,0])
        results=[]
        for side in (-1,0,1):
            path=pts+shift*side
            r=path_check(roads,path,.067,.055)
            assert r['max']<.315,(code,side,r)
            results.append(r)
        R['approaches'][code]=dict(samples=3*len(pts),maxStep=max(v['maxStep']for v in results))
    row=g.placements('Way tree')
    row=row[(row[:,0]>-134.)&(row[:,0]<-20.)&(row[:,2]>-271.5)&(row[:,2]<-267.)]
    assert len(row)==18
    beds=hits(t[t[:,:,1].max(1)<.227],row[:,[0,2]])
    assert np.allclose(beds,row[:,1],atol=.001),beds
    R['southTrees']=len(row)
    R['bikes']=0
    for kind in ('Cycle blue','Cycle gold'):
        p=g.placements(kind)
        b=p[(p[:,2]>-270.6)&(p[:,2]<-270.1)&(p[:,0]>-120.)&(p[:,0]<-72.)]
        R['bikes']+=len(b)
        assert np.min(np.linalg.norm(row[:,None,[0,2]]-b[None,:,[0,2]],axis=2))>.94
    assert R['bikes']==22
    return R


def bell(g):
    origin=np.array([-2.21,.904,242.42])
    region=(-7.39,238.61,3.01,246.066)
    cast=g.region(region,.898,7.075,[g.static],'Site | patina')-origin
    n=distinct(cast)
    assert np.allclose(cast.min((0,1))[:2],[-2.46,.001],atol=.002)
    assert np.allclose(cast.max((0,1))[:2],[2.415,6.134],atol=.002)
    # Two pierced channels, with one transverse rib between and a cap over
    # both. Ray-cast from the plaza and the opposite side of the landmark.
    openings=[(x,y)for x in np.linspace(-.132,.246,12)
             for y in (4.693,4.741,4.806,4.863,5.406,5.487,5.547)]
    assert np.all(np.isneginf(hits(cast,openings,2)))
    assert np.isfinite(hits(cast,[(0,5.153),(0,6.026),(.917,6.032)],2)).all()
    # Select only letters by their raised front surface. Their bottoms are
    # projected through the skin. Check every front triangle for obstruction,
    # including the two upper characters under the overhanging reverse curl.
    detail={}
    for sign in (1,-1):
        t=cast.copy();t[:,:,2]*=sign
        x,y,z=t.transpose(2,0,1)
        lift=z-(.98-.031*y-.125*(x-.137)**2)
        front=(abs(lift-.024)<.00008).all(1)
        use=t[front]
        points=use.mean(1)
        assert len(points)>80
        cols=((.529,'尚德务实'),(-.032,'求真拓新'))if sign>0 else ((-.154,'德才兼备'),(.428,'知行合一'))
        chars=0;marks=0
        for u,word in cols:
            for i,c in enumerate(word):
                row=3.039-.623*i if sign>0 else 2.695-.506*i
                ids=(abs(points[:,0]-u)<.25)&(abs(points[:,1]-row)<.249)
                samples=points[ids]
                assert len(samples)>0,c
                expected=.455 if sign>0 else .401
                assert abs(np.ptp(use[ids,:,0])-expected)<.002,c
                # A small interpolation allowance for edges shared by glyphs.
                depth=hits(t,samples[:,:2],2)
                assert np.isfinite(depth).all()
                assert abs(depth-samples[:,2]).max()<.0019,(c,np.max(abs(depth-samples[:,2])))
                marks+=len(samples);chars+=1
        assert marks==len(points)
        detail['south'if sign>0 else'north']=dict(letters=chars,exposedFaceSamples=marks)
    # Trace the original three stone steps on both sides, then the adjacent
    # low lights and the two points where the supports meet the plinth.
    apron=g.region(region,.23,.918)
    low=apron[apron[:,:,1].max(1)<.913]-origin
    steps=hits(low,[(0,side*z)for side in (-1,1)for z in (2.891,2.468,2.087)])
    assert np.allclose(steps,[-.308,-.152,.004]*2,atol=.002),steps
    assert np.allclose(hits(low,[(-1.814,0),(1.711,0)]),.004,atol=.0015)
    under=apron[apron[:,:,1].max(1)<.4243]-origin
    ledges=hits(under,[(2.81,3.133),(3.178,3.149),(-3.093,-3.131)])
    assert np.allclose(ledges,.4235-origin[1],atol=.002),ledges
    return dict(bronzeTriangles=n,transmissionSamples=len(openings),faces=detail,
                stoneLevels=6,feet=2,lowLights=len(ledges))


def frontage(g):
    t=g.region((-131.61,-309.178,-100.338,-307.261),.17,7.918)
    # Check all three rows directly in the mesh. A pane is behind its crossbar
    # and two adjacent lower lights are separated by one narrow mullion.
    windows=[]
    for row,y in enumerate((1.542,4.101,6.66)):
        for j,x in enumerate(np.linspace(-129.336,-102.714,9)):
            if not row and j==4:continue
            levels=hits(t,[(x+.353,y+.497),(x+.353,y+.251),(x+.353,y-.073),(x,y-.073)],axis=2)
            assert np.allclose(levels,[-308.4325,-308.3705,-308.4535,-308.3775],atol=.004),(x,y,levels)
            windows.append(levels.tolist())
    assert len(windows)==26
    approach=g.region((-117.76,-309.3,-114.293,-300),-.119,1.92)
    lower=approach[approach[:,:,1].min(1)<1.88]
    landing=path_check(lower,np.linspace((-116.025,-308.217),(-116.025,-300.271),240),.034,.168)
    return dict(southWindows=len(windows),samples=4*len(windows),landing=landing)


def bends(g):
    t=g.region((-158.4,-272.,-46.,-245.9),-.551,.315)
    tests={}
    # Radial traces along the centre of each former wedge, and a fan of arcs
    # across both joins on each bend. Keep the raised curb out of the traces.
    for tag,centre,direction in (('middle',(-115.6,-258.4),(-.408,5.067)),
                                ('east',(-57.8,-258.4),(.294,-5.083))):
        phi=atan2(direction[1],direction[0])
        # Cover the open wedge plus a short overlap on each existing strip.
        half={'middle':.117,'east':.094}[tag]
        nodes=[]
        angles=np.linspace(phi-half,phi+half,149)
        for radius in (1.,3.,4.84,5.58,6.92,7.861):
            pts=np.array(centre)+radius*np.c_[np.cos(angles),np.sin(angles)]
            y=hits(t,pts)
            if radius<5.:
                assert y.min()>.096 and y.max()<.126,(tag,radius,pts[y.argmin()],y.min(),y.max())
            else:
                assert y.min()>.059 and y.max()<.246,(tag,radius,pts[y.argmin()],y.min(),y.max())
            nodes.extend(y.tolist())
        curb=hits(t,[np.array(centre)+5.226*np.array([cos(phi),sin(phi)])])
        assert np.allclose(curb,.26,atol=.002)
        tests[tag]=dict(samples=len(nodes)+1,min=round(min(nodes),4),max=round(max(nodes),4))
    # The former southwest wedge is now open to the dining drive. Intersect
    # the emitted material directly, independently of the centreline builder.
    import shapely as sh
    rect=(-293.1,-329.,-124.,-119.)
    surface=g.region(rect,.1069,.1071,[g.static],'Site | road')
    flat=surface[np.all(abs(surface[:,:,1]-.107)<.0001,axis=1)]
    faces=sh.polygons(flat[:,:,[0,2]])
    road=sh.union_all(faces)
    assert road.geom_type=='Polygon' and not road.interiors
    assert 3140.<road.area<3160. and abs(sh.area(faces).sum()-road.area)<.0001
    # Include one station on each untouched straight beyond the cut.
    axis=[(-288.13,-120.64),(-279.194,-141.935),(-273.614,-152.382),
          (-266.194,-161.613),(-229.048,-199.902),(-218.573,-208.938),
          (-206.665,-215.98),(-153.882,-241.172),(-151.044,-243.058),
          (-148.844,-245.661),(-147.458,-248.774),(-146.995,-252.15),
          (-147.05,-263.5),(-147.364,-328.3)]
    traces=[]
    for a,b in [*zip(axis,axis[1:]),(axis[-2],(-124.62,-259.863))]:
        u=np.subtract(b,a)
        normal=np.array([-u[1],u[0]])/np.linalg.norm(u)
        line=np.linspace(a,b,1+int(np.ceil(np.linalg.norm(u)*10)))
        traces.extend(line+off*normal for off in (-4.55,-2.3,0.,2.3,4.55))
    # The western branch is narrower. Probe past the old grass gap through
    # the previous pole and across a section of retained road west of the cut.
    for dz in (-3.05,-1.5,0.,1.5,3.05):
        traces.append(np.linspace((-164.,-310.25+dz),(-147.278,-310.25+dz),335))
    pts=np.concatenate(traces)
    t=g.region(rect,-.2,.41)
    y=hits(t,pts)
    assert np.all((y>.101)&(y<.125)),(pts[y.argmin()],y.min(),pts[y.argmax()],y.max())
    # No hidden stripe or old high kerb may cross the new throat. Check the
    # hard edges of both fillets and the two outer sweeps separately.
    centre=np.array(axis[-2])
    theta=np.linspace(0,2*pi,125)
    centre_ring=centre+np.stack((np.cos(theta),np.sin(theta)),axis=1)*4.49
    assert np.allclose(hits(t,centre_ring),.107,atol=.0001)
    west=np.array([-147.278,-310.25])+np.stack((np.cos(theta),np.sin(theta)),axis=1)*3.0
    assert np.allclose(hits(t,west),.107,atol=.0001)
    lamp=g.placements('Street standard')[96]
    assert np.allclose(lamp[::2],[-153.96,-322.25],rtol=0,atol=.001)
    assert np.allclose(hits(t,[lamp[::2]]),.074,atol=.001)
    assert np.allclose(hits(t,[[-153.96,-310.]]),.107,atol=.001)
    kerbs=[(-268.908,-149.273),(-215.282,-204.357),(-144.378,-242.859),
           (-140.94,-268.724),(-140.423,-255.75),(-153.661,-314.91),(-153.602,-305.604)]
    assert np.allclose(hits(t,kerbs),.26,atol=.001)
    paths=[(-139.508,-269.95),(-139.198,-254.317),(-154.997,-316.239),(-154.931,-304.268)]
    assert np.allclose(hits(t,paths),.074,atol=.001)
    # Include every instanced trunk and the original north street light.
    trunks=[array(g.d,g.data,g.d['nodes'][i]['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION'])
            for i in (1,8,10,11,12,13)]
    trunks.extend(g.placements(key)for key in ('Way tree','Braced sapling','Street standard'))
    margin=sh.distance(sh.points(np.vstack(trunks)[:,[0,2]]),road).min()
    assert margin>.52,margin
    tests['sw']=dict(samples=len(pts)+len(centre_ring)+len(west),carriagewayArea=round(road.area,3),
                     clearance=round(float(margin),3),curbStations=len(kerbs),
                     min=round(float(y.min()),4),max=round(float(y.max()),4))
    return tests


def catalog(g):
    pack=read(ROOT/'evidence/site-built-shahe.json')
    campus=read(ROOT/'src/assets/campuses.json')['campuses']['shahe']
    assert g.sha==pack['model']['sha256']==campus['assets']['lite']['sha256']
    ids={b['id']:b for b in campus['items']}
    assert len(ids)==len(campus['items'])
    prefix='refine-obs-groundsh'
    add=[r for r in pack['entries']if r.get('code','').startswith(prefix)]
    counts={'':6,'2':8,'3':6,'4':8,'5':6}
    assert len(add)==len({r['code']for r in add})==sum(counts.values())
    for num,count in counts.items():
        rows=[r for r in add if r['code'].startswith(prefix+num+'-')]
        assert len(rows)==count
        proof=read(ROOT/'evidence'/('ground-sh'+num+'.json'))
        assert proof['campus']=='shahe'and set(proof['ids'])=={r['id']for r in rows}
        for r in proof['sources'].values():
            assert r.get('url','').startswith('https://'),r
        for row in rows:
            assert row['url']in {s['url']for s in proof['sources'].values()}
            b=ids[row['id']]
            a=[v for v in b['near']if len(v)>3 and (v[3]or{}).get('code')==row['code']]
            assert len(a)==1 and a[0][0]==row['title']
            assert np.array_equal(a[0][1:3],[row['target'],row['eye']])
            assert a[0][3]['fov']==row['fov']and a[0][3]['aspect']==row['aspect']
            assert any(k==row['title']and note for k,note in b['fieldNotes'])
            assert any(campus['sources'][key]['url']==row['url']for key in b['sourceIds'])
    # Canonical records exported from bbf5cd5, excluding only our new views.
    prior=sorted([[q['id'],v]for q in campus['items']for v in q.get('near')or[]
        if len(v)<4 or not (v[3]or{}).get('code','').startswith((prefix,'refine-obs-sightsh'))],key=lambda a:a[0])
    def digest(data):
        canonical=json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':'))
        return hashlib.sha256(canonical.encode('utf8')).hexdigest()
    assert len(prior)==335 and digest(prior)=='37cf511c6ba142caadf0f72e6972772f57de6e4d3fac6e0f76f860de16e71aab'
    assert digest(campus['landmarks'])=='96520603602269339ab2eca9c63536921b7857126c6cf5579bcf79a517766b61'
    assert campus['sportsPlan']==pack['fields']
    from collections import Counter
    plan=Counter(k[0]for k in pack['fields'])
    assert (plan['west-basket'],plan['west-soccer'],plan['west-volley'],plan['east-volley'])==(6,2,0,8)
    west=ids['SH-WEST-GAMES']
    assert len(west['foot'])==3 and west['bounds'][1]==-335 and '西区排球场'in west['aliases']
    assert '围挡'in west['limits']
    return dict(oldPoses=len(prior),landmarks=len(campus['landmarks']),newPoses=len(add),
                places=sorted({r['id']for r in add}),fieldCounts=dict(plan))


def run():
    if not __debug__:raise RuntimeError('Assertions are required.')
    g=Scene('shahe')
    report={'sha256':g.sha}
    for check in (catalog,stand,track,west,frontage,bends,bell):
        report[check.__name__]=check(g)
    return report


if __name__=='__main__':
    result=run()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    (ROOT/'qa').mkdir(exist_ok=True)
    (ROOT/'qa/ground-sh-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
