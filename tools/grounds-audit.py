"""Regression tests for the fifth outdoor refinement.

Read the final campus catalogue and glTF accessors. Check the complete
ordered fourth-edition camera records and navigation shortcuts in addition
to local sampling. A clear ray is a property of the model only.
"""
import hashlib
import json
import runpy
from math import cos,pi,sin
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry import LineString,Point

from sitekit import ROOT,read,array
from sight_compat import original_view,original_link
from ground_pavilion import CX,CZ,HALF,DECK,centre
from ground_pod import BYPASS
from ground_terrace import ROWS,centres

COMMON=runpy.run_path(str(ROOT/'tools/field-audit.py'))
Scene,hits,path_check,distinct=(COMMON[k]for k in ('Scene','hits','path_check','distinct'))
PREFIX='refine-obs-ground'
# bbf5cd5. Counts and ordered SHA-256 digests of views, shortcuts, landmarks.
PREVIOUS={
    "xueyuan": [
        416,
        "7c0c779afb8702dfdb54b5f78d17dd73d350c291df0f39d61bb672f21c449df5",
        178,
        "a9b43f93aeca4e729b91f8a576e97f71ca080d7a9589e33ab37a9f8be3b83313",
        "1495e03a15d53f5c12942518297b34fc8c103fe25de714472d4dbf5c153465d3"
    ],
    "shahe": [
        335,
        "9d08daf72e89c1e0549f3a049f03424bde338546d93dd4e5052b2c2388de2e91",
        108,
        "e36cb1bdcc11e6b5595942fd1ac3667b18b67bea0f0615d98a3695c825db2946",
        "96520603602269339ab2eca9c63536921b7857126c6cf5579bcf79a517766b61"
    ],
    "hangzhou": [
        212,
        "5a5ef2b0a2d5295ee0dfae28100f304497845a2c9bf774b86e46086d2cecd264",
        76,
        "b5eee6277af6830e30188f24477da89859d7d3e5a8d816f1950df1b7aba814b6",
        "e0582cbc695ef3ea7cc00a4c102b67ef6aa941604f594913ce479b2a4dc72136"
    ]
}
CURRENT={'xueyuan':(63,41),'shahe':(34,18),'hangzhou':(25,18)}


def digest(value):
    raw=json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
    return hashlib.sha256(raw).hexdigest()


def catalogue(key,c):
    n,sha,m,links,marks=PREVIOUS[key]
    manifest=read(ROOT/'evidence'/('site-built-'+key+'.json'))
    assert manifest['model']['sha256']==c['assets']['lite']['sha256']
    entries=[q for q in manifest['entries'] if q.get('code','').startswith(PREFIX)]
    expected={r['code']:r for r in entries}
    assert len(entries)==len(expected)==CURRENT[key][0]
    assert marks==digest(c['landmarks'])
    prior=[];observed={};out=[]
    for b in c['items']:
        for p in b.get('near')or[]:
            code=(p[3]or{}).get('code','')if len(p)>3 else ''
            if code.startswith('refine-obs-sight'):continue
            if not code.startswith(PREFIX):
                prior.append([b['id'],original_view(b['id'],p)])
                continue
            row=expected[code]
            assert code not in observed and row['id']==b['id']
            assert p[:3]==[row['title'],row['target'],row['eye']]
            assert p[3]['fov']==row['fov'] and p[3]['aspect']==row['aspect']
            assert row['url'].startswith('https://') and row['url'] in {c['sources'][x]['url']for x in b['sourceIds']}
            assert [row['title'],row['description']] in b['fieldNotes']
            assert np.linalg.norm(np.subtract(p[2],p[1]))>.15
            observed[code]=(b['id'],p[0])
    assert len(prior)==n and digest(prior)==sha
    assert observed.keys()==expected.keys()
    chosen={}
    for name in c['names']:
        for link in name.get('doors',[]):
            _,code,title=link
            if code.startswith('refine-obs-sight'):continue
            if code.startswith(PREFIX):
                assert code not in chosen and observed[code]==(name['id'],title)
                chosen[code]=name['id']
            else:out.append([name['key'],original_link(name['key'],link)])
    assert len(out)==m and digest(out)==links
    assert len(chosen)==CURRENT[key][1] and set(chosen.values())=={p[0] for p in observed.values()}
    if key=='xueyuan':
        items={b['id']:b for b in c['items']};names={n['key']:n for n in c['names']}
        assert {'粤港亭','晨读园六角亭'}<=set(items['XY-PAVILION']['aliases'])
        for bid in ('XY-VOLLEY-ART','XY-FLIGHT-ART'):
            assert '位置推定'in names[bid]['title'] and names[bid]['hint']
        assert '重檐' not in c['sources']['XY.XP']['observation']
    return dict(sha256=manifest['model']['sha256'],previousViews=n,previousViewsHash=sha,
                previousShortcuts=m,previousShortcutsHash=links,landmarks=len(c['landmarks']),
                landmarksHash=marks,newViews=len(observed),shortcuts=len(chosen),places=sorted(set(chosen.values())))


def group(scene,name):
    mesh=scene.names[name]
    triangles=np.concatenate([v[f]for m,v,f in scene.parts([mesh])])
    distinct(triangles)
    return mesh,triangles


def garden(g):
    t=g.region((228,-330,253,-296),.045,9.12,[g.static])
    faces=distinct(t)
    low=t[t[:,:,1].max(1)<2.385]
    a=[]
    for theta in (-HALF,pi-HALF):
        for offset in (0.,.69,-.69):
            q=[(x+offset*cos(theta),z-offset*sin(theta))for x,z in
               (centre(theta,r)for r in np.linspace(1.8,6.23,740))]
            result=path_check(low,q,.181)
            y=hits(low,q)
            assert np.count_nonzero(np.diff(y)<-.1)==10 and np.all(np.diff(y)<.021)
            a.append(result)
    q=[(CX+x,CZ+z)for x in np.arange(-.93,.989,.123)for z in np.arange(-.93,.989,.123)]
    assert abs(hits(low,q)-(DECK+.023)).max()<.006
    assert abs(t[:,:,1].max()-8.622)<.002
    for k in ('rafters','fret','roof','cobble'):
        name='Yuegang '+k
        _,mesh=group(g,name)
        places=g.placements(name)
        if k=='cobble':
            stones=len(places)
            assert stones>900
        else:assert len(places)==6
        if k=='roof':
            assert np.max(abs(places-[CX,6.191,CZ]))<.001
            assert np.ptp(mesh[:,:,1])>1.85
    red=path_check(low,np.linspace([233.5,-309.385],[248.27,-311.556],402),.04)
    assert abs(red['min']-.348)<.002
    portrait=g.region((218.6,-264,226,-256),.382,3.325,[g.static])
    assert 3.181<portrait[:,:,1].max()<3.186
    return dict(unchangedPath=red,deckRays=len(q),stairSections=a,staticFaces=faces+distinct(portrait),
                pavilionTop=8.622,cobbles=stones,portraitTop=round(float(portrait[:,:,1].max()),4))


def sculpture(g):
    # The connected bronze casting is separate from the fingers and ball.
    t=g.region((88.55,54.95,90.33,56.79),.235,4.003,[g.static],'patina')
    v,ix=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    f=ix.reshape(-1,3)
    matrix=coo_matrix((np.ones(f.size),(f.ravel(),np.roll(f,-1,axis=1).ravel())))
    n,labels=connected_components(matrix,directed=False)
    main=np.bincount(labels).argmax()
    pieces=f[labels[f[:,0]]==main]
    edges=np.sort(np.stack([pieces.ravel(),np.roll(pieces,1,axis=1).ravel()],axis=1),axis=1)
    assert np.all(np.unique(edges,axis=0,return_counts=True)[1]==2)
    assert 1.6e4<len(pieces)<2.1e4 and n==17
    assert np.min(v[labels==main,1])<.835 and abs(np.max(v[:,1])-.835-3)<.0002
    ball=g.region((89.39,55.704,89.892,56.16),3.43,3.872,[g.static],'glint')
    p=ball.reshape(-1,3)
    assert abs(np.ptp(p,axis=0)-.246).max()<.002
    assert np.min(np.linalg.norm(v[labels==main]-p.mean(0),axis=1))<.127
    podium=g.region((88.9,55.262,90.26,56.445),.228,.841,[g.static],'stone')
    assert abs(podium[:,:,1].max()-.835)<.001
    return dict(exhibitHeight=3.,base=.6,closedSurfaceFaces=len(pieces),ballFaces=distinct(ball))

def plaza(g):
    plaza=g.region((88,28.61,235,56.207),.103,3.39,[g.static])
    t=g.region((87.6,15,236,149),.047,2.002)
    result={}
    for label,start,end,n,limit in [
       ('asphalt',(90,25.811),(234,25.811),2221,.002),
       ('poolApproach',(109.45,29.7),(109.45,56.6),706,.052),
       ('bridgeApproach',(133.241,19.41),(133.241,72.36),1442,.038),
       ('eastApproach',(137.665,19.41),(137.665,70.29),1442,.038)]:
        result[label]=path_check(t,np.linspace(start,end,n),limit)
    assert abs(result['asphalt']['max']-.104)<.001
    # Measure the wheel bottoms and the support surfaces in the emitted file.
    centres=[];contacts=[];ground=t[t[:,:,1].max(1)<.262]
    for k in range(6):
        name='Gym | sedan %d'%k
        node,car=group(g,name)
        wheel=car.reshape(-1,3)
        wheel=np.unique(wheel[wheel[:,1]<wheel[:,1].min()+.0001],axis=0)
        attrs=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
        transform=[array(g.d,g.data,attrs[k])for k in ('TRANSLATION','ROTATION','SCALE')]
        for pos,rotation,scale in zip(*transform):
            c=1.-2.*rotation[1]**2;s=2*rotation[1]*rotation[3]
            xx=(wheel*scale)@np.array([[c,0,-s],[0,1,0],[s,0,c]])+pos
            contacts.extend(xx);centres.append(pos)
            assert not (131<pos[0]<139 or (105.5<pos[0]<114 and pos[2]<56))
    pts=np.array(contacts)
    delta=pts[:,1]-hits(ground,pts[:,[0,2]])
    assert len(centres)==54
    assert np.isfinite(delta).all() and abs(delta).max()<.021,abs(delta).max()
    return dict(staticFaces=distinct(plaza),paths=result,parked=len(centres),
                wheelContacts=len(pts),maxSeparation=round(float(abs(delta).max()),5))


def conference(g):
    t=g.region((360.9,115.1,414,151.),5.124,9.11)
    stat=g.region((361.13,115.48,414.12,150.63),5.169,8.35,[g.static])
    # The earlier GLB carried the three aggregate paths straight through
    # ten hedge rows. Check three traces at every intersection.
    ray=[]
    for side in (0,1):
        for z in ROWS:
            for x in np.linspace(z-.862,z+.862,69):
                ray.extend((u+d,x)for u in centres(side,x)for d in (-.154,0,.154))
    h=hits(t,ray)
    assert np.isfinite(h).all() and abs(h-5.258).max()<.002,(np.min(h),np.max(h))
    # Directly probe the detour as well as the front cobbles and side path.
    paths={}
    for key,points in [('pebbles',[(395.08,119.18),(401.572,119.18)]),
                       ('slabs',[(401.585,119.03),(401.585,122.404)]),('behind',BYPASS)]:
        line=LineString(points)
        q=[line.interpolate(r,normalized=True).coords[0]for r in np.linspace(0,1,503)]
        paths[key]=path_check(t,q,.035,5.24)
        assert paths[key]['max']<5.31
    assert LineString(BYPASS).distance(Point(399.44,121.18))>1.57
    pod=g.region((397.938,119.166,401.045,122.897),5.29,8.37,[g.static])
    assert abs(pod[:,:,1].max()-7.918)<.0015
    # Two round holes and the aperture above the flag have real recesses.
    pod=pod.copy()
    pod[:,:,2]*=-1
    import ground_pod
    pts=[(ground_pod.X-float(ground_pod.PROFILE(y))*sin(a),ground_pod.GRADE+y)
         for a,y,w,z in ground_pod.PORTS]
    delta=hits(pod,pts,2)-hits(pod,[(x,y+.222 if not i else y+.059)for i,(x,y)in enumerate(pts)],2)
    assert (delta[1:]<-.032).all(),delta
    art=g.region((433.55,113.49,435.61,115.69),.41,3.2,[g.static])
    assert abs(art[:,:,1].max()-2.324)<.002
    return dict(terraceFaces=distinct(stat),clearCrossings=15,hedgeSamples=len(ray),paths=paths,
                exhibitTop=7.918,smallHoleDeltas=delta[1:].round(4).tolist(),gardenArtworkFaces=distinct(art))


def sightlines(g,area):
    test=runpy.run_path(str(ROOT/'tools/walk-hz-audit.py'))['_camera_boxes']
    byid={b['id']:b for b in area['items']}
    groups=[(('XY-FENG','XY-PAVILION'),(200,-353,274,-240)),
            (('XY-POD','XY-BELL','XY-FLIGHT-ART','JK112'),(350,98,447,169)),
            (('PT104','PT103','XY-VOLLEY-ART'),(71,5,252,154))]
    checks=0
    for group,bounds in groups:
        t=g.region(bounds,-.06,51.)
        poses={v[3]['code']:(v[1],v[2],v[3]['fov'])for k in group
               for v in byid[k]['near']if len(v)>3 and (v[3]or{}).get('code','').startswith(PREFIX)}
        checks+=test(t,poses)
    assert checks==41*5
    return checks


def run():
    if not __debug__:raise RuntimeError('Run without -O')
    data=read(ROOT/'src/assets/campuses.json')['campuses']
    checks={key:catalogue(key,c)for key,c in data.items()}
    for k,name in [('xueyuan','life'),('shahe','sh'),('hangzhou','hz')]:
        result=runpy.run_path(str(ROOT/'tools'/('ground-'+name+'-audit.py')))['run']()
        assert result['sha256']==checks[k]['sha256']
        checks[k]['detail']=result
        print(k,checks[k]['newViews'],'views,',checks[k]['shortcuts'],'shortcuts',flush=True)
    g=Scene('xueyuan')
    checks['xueyuan'].update(garden=garden(g),volleyball=sculpture(g),venues=plaza(g),
                             terrace=conference(g),localCameraRays=sightlines(g,data['xueyuan']))
    return checks


if __name__=='__main__':
    result=run()
    (ROOT/'qa').mkdir(exist_ok=True)
    (ROOT/'qa/grounds-audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,
                                                       allow_nan=False)+'\n','utf8')
    print('Outdoor catalogue, exported geometry and campus audit groups passed.')
