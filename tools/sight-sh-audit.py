"""Read the delivered outdoor park and west residences back from the Shahe GLB.

These tests cover model support, public display geometry and camera/link
identity. They do not establish actual site measurements or current access.
"""
from pathlib import Path
from collections import Counter
import runpy
import hashlib
import json
import sys
import numpy as np
import shapely as sh

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from sitekit import read
from observed_park import SITES,rotation
checks=runpy.run_path(str(ROOT/'tools/field-audit.py'))
Scene,hits,path_check,distinct=[checks[k]for k in ('Scene','hits','path_check','distinct')]


def catalog(g):
    pack=read(ROOT/'evidence/site-built-shahe.json')
    area=read(ROOT/'src/assets/campuses.json')['campuses']['shahe']
    assert g.sha==pack['model']['sha256']==area['assets']['lite']['sha256']
    ids={b['id']:b for b in area['items']}
    assert len(ids)==len(area['items'])
    prefix='refine-obs-sightsh'
    rows=[r for r in pack['entries']if r.get('code','').startswith(prefix)]
    assert len(rows)==len({r['code']for r in rows})==51
    images=set()
    for number,expected in zip(('',2,3,4,5,6,7,8),(7,6,5,8,8,6,6,5)):
        doc=read(ROOT/'evidence'/('sight-sh'+str(number)+'.json'))
        batch=[r for r in rows if r['code'].startswith(prefix+str(number)+'-')]
        assert len(batch)==expected and set(doc['ids'])=={r['id']for r in batch}
        links={c['code']:c for c in doc['comparisons']}
        assert len(doc['comparisons'])==len(links)==len(batch)
        for row in batch:
            code=row['code'];q=links[code]
            assert q['title']==row['title'] and q['sourcePage']==row['url']
            assert all(q.get(k,'').strip()for k in ('sourceTitle','direction','compare','limits'))
            assert q['url'].startswith('https://')
            evidence=[p for p in doc['sources'].values()
                      if p.get('image')==q['url']and p['url']==row['url']]
            assert len(evidence)==1 and len(evidence[0]['sha256'])==64
            if '720yun.com' in q['url']:
                assert q['menu']==evidence[0]['menu'] and q['menu'].startswith('沙河校区')
                assert '?s=151103' in q['url']
            images.add(q['url'])
            b=ids[row['id']]
            near=[v for v in b['near']if len(v)>3 and (v[3]or{}).get('code')==code]
            assert len(near)==1 and near[0][0]==row['title']
            assert np.array_equal(near[0][1:3],[row['target'],row['eye']])
            assert near[0][3]['fov']==row['fov']and near[0][3]['aspect']==row['aspect']
            assert any(k==row['title']and note for k,note in b['fieldNotes'])
            assert any(area['sources'][k]['url']==row['url']for k in b['sourceIds'])
    assert len(images)==16
    # The previous release's 369 complete pose records and landmark order.
    previous=sorted([[q['id'],v]for q in area['items']for v in q.get('near')or[]
        if len(v)<4 or not(v[3]or{}).get('code','').startswith(prefix)],key=lambda a:a[0])
    def fingerprint(o):
        raw=json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'))
        return hashlib.sha256(raw.encode('utf8')).hexdigest()
    assert len(previous)==369 and fingerprint(previous)=='722ad8ad033fd79fd9c97b8629b8546c97761251e960a34a10883f125c4b947e'
    assert fingerprint(area['landmarks'])=='96520603602269339ab2eca9c63536921b7857126c6cf5579bcf79a517766b61'
    retired=Counter()
    for v in pack['removed']:retired[v['tag']]+=v['removed']
    assert retired['Shahe | museum exterior 01']==6158
    assert retired['Shahe | museum exterior 02']==3748
    assert retired['Shahe | isolated eastern slab']==12
    assert retired['Shahe | missing east park lane curb joints']==24
    assert retired['Shahe | north courtyard ochre surrounds']==720
    assert retired['Shahe | apartment 8 former end slits']==240
    return dict(previousViews=len(previous),landmarks=len(area['landmarks']),
                originalParkViews=sum(k.startswith('SH-AIR')for k,_ in previous),
                newViews=len(rows),publicImages=len(images)-3,panoramas=3,objects=sorted({r['id']for r in rows}))


def paths(g):
    # Ray tests include old terrain, the original curbs and the new surfaces.
    t=g.region((360.,22.,456.,135.),-.65,.63)
    low=t[t[:,:,1].max(1)<.359]
    def route(points,n,limit,minimum):
        line=sh.LineString(points)
        xy=sh.get_coordinates(line.interpolate(np.linspace(0,line.length,n)))
        return path_check(low,xy,limit,minimum)
    result={}
    route_axis=np.array([(420.06,26.),(420.61,36.201),(422.71,40.499),(422.89,65.56),
                         (423.22,90.415),(423.582,126.712),(423.585,129.22)])
    result['road']=[]
    for d in (-1.37,0.,1.37):
        a=route(route_axis+[d,0],1741,.052,.088)
        assert a['max']<.181,a
        result['road'].append(a)
    result['north']=route([(395.22,53.241),(395.467,49.62),(395.79,46.33),(397.73,44.65),
                          (400.781,43.41),(402.378,41.27),(402.914,37.39)],603,.041,.071)
    result['east']=route([(408.98,94.998),(411.02,96.383),(414.068,96.796),(421.781,96.795)],511,.034,.121)
    result['south']=route([(418.72,97.915),(418.72,118.),(418.758,122.64),(419.496,124.908),
                          (421.387,126.38),(423.583,128.02)],737,.039,.124)
    result['west']=route([(378.189,57.873),(380.171,58.36),(383.192,58.71),(385.99,57.76)],347,.031,.115)
    phases=np.arange(768)*2*np.pi/768
    levels=[]
    for radius in (17.511,17.62,18.347,19.146,19.288,19.34):
        pts=np.c_[397.02+radius*np.cos(phases),69.192+radius*np.sin(phases)]
        y=hits(low,pts)
        assert min(y)>.139 and max(y)<.225 and max(abs(np.diff(y)))<.008
        levels.append(float(y.mean()))
    assert max(np.diff(levels))<-.001
    result['ring']=dict(samples=len(phases)*len(levels),meanHeights=np.round(levels,4).tolist())
    # Parked bus. Bodywork is above the cast wheels, so restrict the
    # contact check to the bottom of the rolling silhouette.
    wheels=g.region((423.,49.,426.,61.),.124,.38,[g.static])
    asphalt=g.region((423.,49.,426.,61.),.101,.17,[g.static],'Site | road')
    centers=0
    for x in (424.497-1.251,424.497+1.251):
        for z in (55.36-3.241,55.36+3.03):
            bed=hits(asphalt,[(x,z)])[0]
            vertices=wheels.reshape(-1,3)
            band=vertices[(abs(vertices[:,0]-x)<.069)&(abs(vertices[:,2]-z)<.041)]
            assert len(band)>0 and abs(float(band[:,1].min())-bed)<.002
            centers+=1
    result['coachContacts']=centers
    return result


def _local(t,k):
    x,z,a,s=SITES[k-1]
    y={1:.229,2:.229,4:.091,5:.091,6:.153,7:.155}[k]
    return (t-[x,y,z])@rotation(a).T/s


def _region(t,x,y,z,X,Y,Z):
    return t[(t.min(1)>[x,y,z]).all(1)&(t.max(1)<[X,Y,Z]).all(1)]


def _front(t,x,y,z):
    near=_region(t,x-.51,1.412,-1.455,x+3.691,5.081,1.455)
    points=[(v,w)for v in y for w in z]
    depth=hits(near,points,axis=0).reshape(len(y),len(z))
    assert np.isfinite(depth).all()and np.min(np.diff(depth,axis=0))>.029,depth
    return np.round(depth,4).tolist()


def museum(g):
    t=g.region((227.91,40.,431.,112.),.081,14.,[g.static])
    report={'staticTriangles':distinct(t)}
    # The former spherical windows ended symmetrically. The new fronts lean
    # forward at the top, visible in both public low-angle photographs.
    a,b=(_local(t,k)for k in (1,2))
    report['whiteFront']=_front(a,14.2,[3.363,3.616,3.917],[-.249,0,.249])
    report['silverFront']=_front(b,14.93,[3.183,3.407,3.745],[-.234,0,.234])
    rear=_region(a,-17.6,4.427,-.8,-15.232,6.923,.8).copy()
    rear[:,:,0]*=-1
    y=hits(rear,[(5.581,z)for z in (-.28,-.13,0,.13,.28)],axis=0)
    assert np.allclose(y,17.261,atol=.003),y
    report['tailFace']=len(y)
    # All three green hems meet the turf and undulate in plan and height.
    count=0
    for x,z,w,d in ((11.015,0.,.887,.731),(-2.624,-1.476,1.764,.971),(-2.624,1.476,1.764,.971)):
        v=_region(a,x-w,-.05,z-d,x+w,1.445,z+d).reshape(-1,3)
        foot=np.unique(v[v[:,1]<.005],axis=0)
        assert len(foot)==48 and np.max(abs(foot[:,1]+.01))<.01,(x,z,len(foot))
        assert np.ptp(v[(v[:,1]>.046)&(v[:,1]<.106),1])>.019
        count+=len(foot)
    report['canvasContacts']=count
    wheels=[]
    for x,z,top in [(11.683,s*.284,.1065)for s in (-1,1)]+[
            (-3.047+i*.481,sign*4.879+j*.264,.084)for sign in (-1,1)for i in (-1,1)for j in (-1,1)]:
        v=b.reshape(-1,3)
        part=v[(abs(v[:,0]-x)<.029)&(abs(v[:,2]-z)<.19)&(v[:,1]>.07)&(v[:,1]<.145)]
        assert len(part)>0,(x,z)
        gap=float(part[:,1].min()-top)
        assert abs(gap)<.006,(x,z,gap)
        wheels.append(gap)
    report['tyreContacts']=len(wheels)
    # A set of paired panes in the blue exhibit and the three circular
    # windows of the dark green one, checked in their original local frames.
    blue=_local(t,4)
    face=_region(blue,4.034,1.612,-1.04,6.13,3.717,1.04)
    vis=hits(face,[(h,w)for h in (2.225,2.414,2.673,2.973)for w in (-.207,.207)],axis=0)
    assert min(vis)>5.59 and max(vis)<6.,vis
    report['blueGlazing']=len(vis)
    green=_local(t,5)
    flanks=_region(green,-1.54,1.862,-1.62,1.32,2.986,1.62)
    ports=[(-.791,2.344),(.12,2.435),(.864,2.488)]
    for sign in (-1,1):
        p=flanks.copy();p[:,:,2]*=sign
        depth=hits(p,ports,2)
        assert np.all((depth>1.175)&(depth<1.359)),depth
    report['greenPortholes']=2*len(ports)
    # Ensure the two lighter display patches span their original round bases.
    for k,x in ((6,3.969),(7,1.71)):
        local=_local(t,k)
        turf=_region(local,-7.845,-.081,-7.847,7.845,.08,7.847)
        a=np.arange(90)*np.pi/45
        levels=hits(turf,[(5.348*np.cos(t),5.348*np.sin(t))for t in a])
        assert np.isfinite(levels).all()and min(levels)>-.014 and max(levels)<.027,(k,min(levels),max(levels))
        if k==6:
            front=_region(local,3.532,1.245,-.923,6.024,2.968,.923)
            profile=hits(front,[(h,.031)for h in (1.654,1.872,2.106)],0)
            assert min(profile)>5.527 and max(profile)<5.919 and np.argmax(profile)==1,profile
        else:
            assert np.max(local[(abs(local[:,:,2]).max(1)<8.17)&(abs(local[:,:,0]).max(1)<6.04),:,1])>4.581
    report['pavingCircleSamples']=180
    return report


def placements(g):
    lawn=g.region((225.,39.,432.,133.),-.47,.357)
    lawn=lawn[lawn[:,:,1].max(1)<.337]
    results={}
    for name,count in [('Museum placard',14),('Museum ground spot',41),('Museum low broadleaf clusters',11)]:
        pos=g.placements(name)
        assert len(pos)==count
        model=np.concatenate([v[ix]for _,v,ix in g.parts([g.names[name]])])
        distinct(model)
        # Use the lowest vertices for the pedestal positions. A small
        # embedment beneath the grass is intentional.
        ground=hits(lawn,pos[:,[0,2]])
        gap=pos[:,1]+model[:,:,1].min()-ground
        assert np.isfinite(gap).all()and gap.max()<.0025 and gap.min()>-.051,(name,gap)
        results[name]=dict(count=count,maxGap=round(float(gap.max()),4))
        if name=='Museum placard':
            assert np.allclose(pos[13],[268.673,.074,54.834],atol=.002)
            assert np.allclose(pos[3],[266.996,.074,75.977],atol=.002)
            assert abs(ground[3]-.081)<.002
        if name=='Museum low broadleaf clusters':
            assert np.allclose(ground[:6],.081,atol=.003)
            assert np.allclose(ground[6:],.228,atol=.003)
    return results


def west(g):
    # Grade rays include both the source mesh and the previous site cuts.
    # The surface comparison is made against the delivered GLB.
    t=g.region((-391.,-319.,-304.,-207.),-.75,.81)
    low=t[t[:,:,1].max(1)<.411]
    result={}
    spans=[
        ('diningWalk',(-334.53,-270.21),(-310.15,-270.21),.027,.149),
        ('walkNorth',(-334.53,-271.36),(-310.15,-271.36),.027,.149),
        ('walkSouth',(-334.53,-269.05),(-310.15,-269.05),.027,.149),
        ('directory',(-373.75,-232.866),(-362.61,-232.866),.026,.179),
        ('northWay',(-374.01,-239.52),(-342.77,-239.52),.041,.074),
        ('southWay',(-374.01,-221.413),(-342.77,-221.413),.041,.074),
        ('stairs',(-374.101,-229.047),(-362.94,-229.047),.037,.171),
        ('entrance',(-374.622,-223.84),(-374.622,-215.222),.063,.17),
        ('crossing',(-372.14,-246.),(-372.14,-216.),.027,.177),
        ('seatWalk',(-344.247,-305.),(-344.247,-251.),.026,.076),
        ('street',(-343.081,-305.),(-343.081,-251.),.026,.076)]
    for name,a,b,step,minimum in spans:
        result[name]=path_check(low,np.linspace(a,b,443),step,minimum)
    areas=[(-336.,-297.,-308.,-244.,.11,18),
           (-391.,-251.,-343.,-213.,.183,32.1),
           (-356.41,-317.2,-341.97,-249.63,.088,33.3)]
    wall,court,road=[g.region(v[:4],v[4],v[5],[g.static]) for v in areas]
    result['staticTrianglesByArea']=list(map(distinct,(wall,court,road)))
    # Outermost fin tips protrude further than the intermediate glass.
    facade=_region(wall,-312.31,9.192,-285.374,-311.201,15.86,-245.905)
    facade[:,:,0]*=-1.
    centres=np.linspace(-285.125,-246.216,20)
    v=hits(facade,[(11.761,z)for z in centres],0)
    glass=hits(facade,[(11.761,z+.514)for z in centres[:-1]],0)
    assert np.allclose(v,312.005,atol=.004)and np.allclose(glass,311.378,atol=.004),(v,glass)
    result['westDiningFins']=len(v)
    # Check the open throat of court 4: the directory is separate from
    # the glass guard, and there is no panel across the previous stair.
    slab=_region(court,-374.133,.191,-234.413,-373.751,2.23,-231.221)
    board=hits(slab,[(h,-232.68)for h in (.528,1.164,1.88)],0)
    assert np.all((board>-373.86)&(board<-373.73)),board
    # Check the 2.66 m centre strip between the existing handrails,
    # including faces whose vertices lie on the far side of the opening.
    lo,hi=court.min(1),court.max(1)
    crossing=np.all(hi>[-374.226,.397,-230.43],1)&np.all(lo<[-373.17,2.731,-227.77],1)
    assert not crossing.any(),court[crossing][:2]
    result['directoryAndStair']=True
    # Aperture, canopy and paired piers on apartment 9.
    front=_region(court,-378.,.04,-215.843,-371.,32.37,-213.285)
    front[:,:,2]*=-1
    north=hits(front,[(-374.286,1.918),(-374.296,3.003),(-372.82,5.016),
                      (-376.62,5.016),(-374.481,5.024)],2)
    assert abs(north[0]-214.173)<.093 and abs(north[1]-215.388)<.048,north
    assert np.min(north[2:4])>214.59 and north[4]<213.848,north
    result['northVestibule']=north.round(3).tolist()
    # The former blank gable is occupied by a continuous glazed corner
    # and two distinct rows of projecting window grilles, at all ten levels.
    ret=_region(road,-350.379,.063,-266.112,-349.143,32.267,-250.477)
    bars=hits(ret,[(.795+3.196*j,-z)for z in (258.114,263.409)for j in range(10)],0)
    strip=hits(ret,[(1.611+3.181*j,-253.832)for j in range(10)],0)
    assert np.all((bars>-349.59)&(bars<-349.39)),bars
    assert np.all((strip>-350.04)&(strip<-349.84)),strip
    result['eastReturnPanels']=len(bars)+len(strip)
    # Ray samples over the timber seat, both sloping cheeks.
    seat=_region(road,-345.937,.07,-276.63,-344.326,1.583,-262.301)
    levels=hits(seat,[(-345.072,z)for z in np.linspace(-274.496,-264.627,107)])
    edge=hits(seat,[(-345.522,z)for z in (-276.103,-275.728,-270.292,-263.826,-262.931)])
    assert np.allclose(levels,.564,atol=.003),levels
    assert edge[0]<edge[1]<edge[2]>edge[3]>edge[4] and max(edge)<1.19,edge
    result['seatSamples']=len(levels)+len(edge)
    for kind,n in [('West campus | spreading shrub',39),('West campus | lime hedge',620)]:
        pos=g.placements(kind)
        assert len(pos)==n,(kind,len(pos))
        distinct(np.concatenate([v[ix]for _,v,ix in g.parts([g.names[kind]])]))
        gap=pos[:,1]-hits(low,pos[:,[0,2]])
        assert np.abs(gap).max()<.013,(kind,gap.min(),gap.max())
        result[kind]=dict(instances=n,maxBaseOffset=round(float(abs(gap).max()),4))
    return result


def run():
    if not __debug__:raise RuntimeError('Assertions are required.')
    g=Scene('shahe')
    result={'sha256':g.sha}
    for fn in (catalog,paths,museum,placements,west):
        result[fn.__name__]=fn(g)
    return result


if __name__=='__main__':
    results=run()
    raw=json.dumps(results,ensure_ascii=False,indent=2)+'\n'
    print(raw)
    (ROOT/'qa').mkdir(exist_ok=True)
    (ROOT/'qa/sight-sh-audit.json').write_text(raw,encoding='utf8')
