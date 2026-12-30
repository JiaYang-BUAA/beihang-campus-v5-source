"""Verify the actual sixth exterior export, including legacy URLs and the office correction."""
import hashlib,json,runpy
from pathlib import Path
import numpy as np
from sitekit import ROOT,read
from sight_compat import original_view,original_link
from sight_bridge import local
from sight_faces import keys

BASE=runpy.run_path(str(ROOT/'tools/field-audit.py'))
Scene,hits,distinct=(BASE[n] for n in ('Scene','hits','distinct'))
PREFIX='refine-obs-sight'
# Preceding edition 7f89a14. Ordered digests of poses, shortcuts and landmarks.
PREVIOUS={
 'xueyuan':(479,'d68df5d90288d088343ff39049966e925fc8cde521ac167aa3667820418583f3',
    219,'d36b2117ffa32b3081b15517ca0a06f01f0a16488cf411560aa12b9273ae0e0f',
    '1495e03a15d53f5c12942518297b34fc8c103fe25de714472d4dbf5c153465d3'),
 'shahe':(369,'dfe2a686e99e9d2142c76e92818a79e9d6d560e20e642fac367f40e756c789dc',
    126,'caeabfab6bdca2888904d9e7d247c15bf52bd412b4d35ade6a644bab75e28fba',
    '96520603602269339ab2eca9c63536921b7857126c6cf5579bcf79a517766b61'),
 'hangzhou':(237,'4daa46003e4fc0f67dc38203164432ec11e5e4c3e05a55463d83e839f569be12',
    94,'3a40882d424b7f9e12768433c698fbea7f52a2a2f8b8b3864af57db662b7c154',
    'e0582cbc695ef3ea7cc00a4c102b67ef6aa941604f594913ce479b2a4dc72136')}
COUNTS={'xueyuan':(119,44),'shahe':(51,23),'hangzhou':(40,20)}

def digest(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def catalog(key,area,refs):
    from shahe_east import CODES
    east=CODES if key=='shahe' else {}
    additional={};shortcuts={}
    model=read(ROOT/'evidence'/('site-built-'+key+'.json'))
    assert model['model']['sha256']==area['assets']['lite']['sha256']
    entries=[v for v in model['entries'] if v.get('code','').startswith(PREFIX)]
    expected={v['code']:v for v in entries}
    seen={};prior=[];old=[];new={}
    for item in area['items']:
        bid=item['id']
        for p in item.get('near') or []:
            code=(p[3]or{}).get('code','')if len(p)>3 else ''
            if code==east.get(bid):
                assert bid not in additional and p[0].endswith('教学楼东门')
                additional[bid]=p[0]
                continue
            if not code.startswith(PREFIX):
                prior.append([bid,original_view(bid,p)])
                continue
            v=expected[code]
            assert bid==v['id'] and code not in seen
            assert p[:3]==[v['title'],v['target'],v['eye']]
            assert all(v[j]==p[3][j]for j in ('fov','aspect'))
            assert np.isfinite([p[1],p[2]]).all() and np.linalg.norm(np.subtract(*p[1:3]))>1
            assert v['url'] in {area['sources'][s]['url'] for s in item['sourceIds']}
            assert [v['title'],v['description']] in item['fieldNotes']
            ref=refs.pop(code)
            assert ref['title']==v['title'] and ref['url'].startswith('https://')
            assert all(ref[j].strip()for j in ('direction','compare','limits','sourceTitle'))
            seen[code]=(bid,p[0])
    for n in area['names']:
        for item in n.get('doors',[]):
            _,code,title=item
            if code==east.get(n['id']):
                assert n['id'] not in shortcuts and item[0]=='看东门'
                shortcuts[n['id']]=title
                continue
            if not code.startswith(PREFIX):
                old.append([n['key'],original_link(n['key'],item)])
                continue
            assert code not in new and seen[code]==(n['id'],title)
            new[code]=n['id']
    a,h,b,j,k=PREVIOUS[key]
    assert len(prior)==a and digest(prior)==h
    assert len(old)==b and digest(old)==j
    assert digest(area['landmarks'])==k
    assert seen.keys()==expected.keys() and len(entries)==len(seen)
    assert (len(seen),len(new))==COUNTS[key]
    assert set(new.values())=={i[0] for i in seen.values()}
    assert additional==shortcuts and additional.keys()==east.keys()
    return dict(sha256=model['model']['sha256'],previousViews=a,previousShortcuts=b,
                streetEntrances=additional,
                correctedPoses=2 if key=='xueyuan' else 0,newViews=len(seen),newShortcuts=len(new),
                places=sorted(set(new.values())),landmarks=len(area['landmarks']))

def duplicates(scene):
    # Compare positions even across submeshes of one object, irrespective
    # of index, normal, colour or winding. Shared meshes count only once.
    output={};checked=set()
    for node in scene.d['nodes']:
        if 'mesh'not in node or node['mesh']in checked:continue
        checked.add(node['mesh'])
        blocks=[keys(pos[ix])for _,pos,ix in scene.parts([node])]
        q=np.concatenate(blocks)
        assert len(np.unique(q))==len(q),node['name']
        output[node['mesh']]=len(q)
    return dict(meshes=len(checked),uniqueMeshFaces=sum(output.values()),exactDuplicates=0)

def campus(g,area):
    byid={u['id']:u for u in area['items']}
    assert '海棠咖啡'in byid['东部附属建筑-05']['aliases']
    assert byid['XY-ISLET']['name']=='野鸭岛' and '南区快递'in byid['XY-PARCEL-S']['aliases']
    assert '正门朝向东、西小楼'in byid['L106']['position']
    assert '综合服务大厅'in byid['L108']['aliases']
    t=g.region((84,-134,264,-55),-.5,25.,[g.static])
    roof=hits(t,[(143,-97.384),(192.14,-111.923),(255.44,-96.004)])
    assert np.allclose(roof,[20.139,16.327,8.18],atol=.016),roof
    p=t[t.max(1)[:,1]<.81]
    line=hits(p,[(143.,z)for z in np.linspace(-58.25,-89.335,622)])
    assert np.isfinite(line).all() and min(line)>.12 and max(abs(np.diff(line)))<.18
    front=hits(t,[(xi,5.92)for xi in (137.31,143.19,148.31)],axis=2)
    assert np.all(front>-88.6),front
    masses={'Haitang square lattice':16,'Blue and green parcel banks':8,
            'Lü Yuan mallard 0':1,'Lü Yuan mallard 1':1,'Garden roof wheel':37}
    for kind,n in masses.items():assert len(g.placements(kind))==n
    pads=sum(len(g.placements('Peltate pad '+str(j)))for j in range(3))
    assert pads>1400
    bridge=g.region((-13.,-276.,44.,-212.),-.54,12.,[g.static])
    count=distinct(bridge)
    h=hits(bridge,[local(t,0)[::2]for t in np.linspace(-7.341,7.341,999)])
    assert np.isfinite(h).all() and np.isclose(h[499],2.57,atol=.01) and max(abs(np.diff(h)))<.19
    assert np.sum(np.diff(h)>.069)==np.sum(np.diff(h)<-.069)>=16
    return dict(pads=pads,instances=masses,bridgeFaces=count,bridgeSamples=len(h),
                bridgeTop=float(h[499].round(4)),officeRoofHeights=roof[:2].round(3).tolist(),
                cafeRoof=float(roof[2].round(3)),southPathSamples=len(line),largestStep=float(max(abs(np.diff(line))).round(5)))

def run():
    if not __debug__:raise RuntimeError('Assertions are required')
    data=read(ROOT/'src/assets/campuses.json')['campuses']
    links={}
    for f in sorted((ROOT/'evidence').glob('sight-*.json')):
        for r in read(f)['comparisons']:
            assert r['code'] not in links
            links[r['code']]=r
    results={k:catalog(k,data[k],links)for k in PREVIOUS}
    assert not links
    for key,name in [('xueyuan','life'),('shahe','sh'),('hangzhou','hz')]:
        row=results[key]
        row['detail']=runpy.run_path(str(ROOT/'tools'/('sight-'+name+'-audit.py')))['run']()
        g=Scene(key)
        assert row['detail']['sha256']==row['sha256']==g.sha
        row['coverage']=duplicates(g)
        if key=='xueyuan':row['gardens']=campus(g,data[key])
        if key=='shahe':
            t=g.region((-456.,-156.,-356.,-105.),31.398,31.502,[g.main])
            heights=hits(t,[(-403,-149),(-448.3,-124.9),(-361.8,-127.12)])
            assert np.allclose(heights,[31.5,31.452,31.404],atol=.001),heights
            row['residenceRoof']=heights.round(3).tolist()
        del g
        print(key,row['newViews'],'views,',row['newShortcuts'],'shortcuts,',row['coverage'])
    return results

if __name__=='__main__':
    results=run()
    (ROOT/'qa').mkdir(exist_ok=True)
    (ROOT/'qa/sights-audit.json').write_bytes((json.dumps(results,ensure_ascii=False,
        indent=2,allow_nan=False)+'\n').encode('utf8'))
