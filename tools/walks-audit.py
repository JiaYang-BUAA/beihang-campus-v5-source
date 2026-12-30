"""Read-back tests for V5 street scenes and all retained close-up links.

Uses the shipped geometry, not the counts returned by a modelling function.
Dimensions refer to this model only. No asserted route or door availability.
"""
from collections import Counter
import hashlib
from sight_compat import original_view
import json
import runpy
import sys

import numpy as np
from sitekit import ROOT,read,array

base=runpy.run_path(str(ROOT/'tools/field-audit.py'))
Scene,hits,path_check,distinct=(base[k]for k in ('Scene','hits','path_check','distinct'))
# SHA-256 of the complete ordered (building ID, near record) pairs in the
# preceding public snapshot. Removing a link or changing a lens fails here.
PRIOR={
    'xueyuan':(357,59,37,'c37b561a3519e657541d4c688462a79af6e40fbeeae71482daadf51fb4a5ce40'),
    'shahe':(307,28,16,'2f9560c64bcc833a7adefc863398f69854da40228ed3ed39cec6f1cd0319b499'),
    'hangzhou':(191,21,13,'28fe9480dac6d863212bf93c25f33f6ae8ca9477ed36d4700f31211dca6fb499')}
PREFIX='refine-obs-walk'


def catalog(k,c):
    old,n,links,sha=PRIOR[k]
    model=read(ROOT/'evidence'/('site-built-'+k+'.json'))
    assert model['model']['sha256']==c['assets']['lite']['sha256']
    new={}
    for v in model['entries']:
        code=v.get('code','')
        if code.startswith(PREFIX):
            assert code not in new and v['url'].startswith('https://')
            new[code]=v
    prior=[]
    live={}
    for b in c['items']:
        for view in b.get('near',[]):
            code=(view[3]or{}).get('code','') if len(view)>3 else ''
            # Verify the earlier two sets against their original digests.
            # The newer ground views are checked in grounds-audit.py.
            if code.startswith(('refine-obs-ground','refine-obs-sight')):continue
            if not code.startswith(PREFIX):
                prior.append([b['id'],original_view(b['id'],view)])
                continue
            m=new[code]
            assert m['id']==b['id'] and list(view[:3])==[m['title'],m['target'],m['eye']]
            assert all(m[q]==view[3][q]for q in ('fov','aspect'))
            assert m['url'] in {c['sources'][i]['url']for i in b['sourceIds']}
            assert code not in live
            live[code]=(b['id'],view[0])
    assert set(live)==set(new) and len(new)==n
    raw=json.dumps(prior,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
    assert len(prior)==old and hashlib.sha256(raw).hexdigest()==sha
    chosen=set()
    for place in c['names']:
        for label,code,title in place.get('doors',[]):
            if code.startswith(PREFIX):
                assert live[code]==(place['id'],title)
                assert code not in chosen
                chosen.add(code)
    assert len(chosen)==links
    assert set(live[x][0]for x in chosen)==set(x[0]for x in live.values())
    return dict(sha256=model['model']['sha256'],previousViews=old,previousSha256=sha,
                newViews=n,shortcuts=len(chosen),buildings=sorted({i for i,_ in live.values()}))


def samples(t,a,b,count,high,step,lower=.005):
    strip=t[t[:,:,1].max(1)<high]
    return path_check(strip,np.linspace(a,b,count),step,lower)


def facade(t,plane,axis,limits):
    # All vertices of each element must be within the frontal slab.
    a,b,c,d=limits
    q=t[:,:,[u for u in range(3)if u!=axis]]
    return t[(np.abs(t[:,:,axis]-plane)<.001).all(1)&
             (q[:,:,0].min(1)>a)&(q[:,:,0].max(1)<c)&
             (q[:,:,1].min(1)>b)&(q[:,:,1].max(1)<d)]


def lettering(t,plane,limits,sign):
    # Project each glyph triangle centroid towards the exterior to check
    # that later geometry has not hidden the sign behind another panel.
    q=facade(t,plane,2,limits)
    assert len(q)>38,(plane,len(q))
    front=t[(t[:,:,0].min(1)<limits[2])&(t[:,:,0].max(1)>limits[0])&
            (t[:,:,1].min(1)<limits[3])&(t[:,:,1].max(1)>limits[1])&
            (np.abs(t[:,:,2]-plane).min(1)<2.92)]
    pts=q.mean(1)[:,:2]
    test=front.copy()
    test[:,:,2]*=sign
    seen=hits(test,pts,axis=2)
    assert np.allclose(seen,sign*plane,atol=.001,rtol=0),(plane,len(q),np.nanmax(seen-sign*plane))
    return len(q)


def xueyuan():
    g=Scene('xueyuan')
    t7=g.region((79,-356.2,151,-304),-.56,23)
    hall=g.region((151.4,-356.2,204,-304),-.56,20)
    screens=g.placements('No.7 | paired bays and screen')
    assert screens.shape==(15,3)
    assert len(np.unique(screens[:,0]))==5 and len(np.unique(screens[:,1]))==3
    assert np.allclose(screens[:,2],-343.84)
    # From the north curb to the canopy. The tree bases along the street
    # are checked again in verge-audit.py against their original meshes.
    heights=hits(t7,[(x,-338.81)for x in (93.1,107.1,125.8)])
    assert heights[0]<.52 and np.allclose(heights[1:],21.768,atol=.002),heights
    paths={}
    for j,dz in enumerate((-1.19,0,1.19)):
        paths['seven'+str(j)]=samples(t7,(81.49,-339.87+dz),(97.53,-339.87+dz),541,.631,.16)
        paths['hall'+str(j)]=samples(hall,(202.721,-330.93+dz),(190.14,-330.93+dz),775,1.78,.19)
    # Detect missing risers or an unintended extra tread between landings.
    x=190+3.627+(np.arange(7)+.187)*.391
    top=hits(hall[hall[:,:,1].max(1)<1.69],[(v,-330.93)for v in x])
    assert np.allclose(top,1.465-(1.465-.171)*np.arange(7)/7,atol=.003),top
    checks={'screenPairs':len(screens),'hallTreads':top.round(3).tolist()}
    for name,bounds,a,b,w,offset,count in [
        ('fourth',(349,-481,387,-418),(351.379,-450.703),(358.208,-450.703),4,1,163),
        ('fifth',(334,-146,360,-78),(345.45,-141.22),(345.45,-134.78),5,0,123),
        ('eleventh',(27,441,69,472),(67.479,455.68),(59.78,455.68),11,1,94)]:
        t=g.region(bounds,-.45,20.)
        assert len(g.placements('Hall %d | window'%w))==count
        for j,du in enumerate((-.879,0,.879)):
            delta=np.zeros(2);delta[offset]=du
            paths[name+str(j)]=samples(t,np.array(a)+delta,np.array(b)+delta,427,.666,.14)
        if w==4:
            trees=g.placements('Way tree')
            assert not np.any((trees[:,0]>353)&(trees[:,0]<358)&(abs(trees[:,2]+450.703)<2.731))
            roof=hits(t,[(375.88,-456.66),(382.1,-475.53),(382.1,-426.155)])
            assert roof[0]<.51 and roof[1]>16.8 and roof[2]>16.8,roof
        if w==5:
            roof=hits(t,[(345.5,z)for z in (-119.5,-100.51,-85.13)])
            assert roof[0]>17.3 and 0<roof[1]<.23 and 8.1<roof[2]<8.49,roof
        if w==11:
            roof=hits(t,[(33.41,466.338),(57.24,466.338)])
            assert roof[0]>15.31 and roof[1]<.71,roof
        checks[name]=dict(windowInstances=count,roof=roof.round(3).tolist())
    hotel=g.region((420.5,239,539.5,346),-.62,95)
    for i,x in enumerate((448.54,452.337,456.217)):
        paths['hotel'+str(i)]=samples(hotel,(x,280.298),(x,294.12),593,.63,.119)
    paths['drive']=samples(hotel,(425,281.31),(539.398,281.31),1127,.648,.128)
    cars=np.vstack([g.placements('Vision | car %d'%i)for i in range(5)])
    assert len(cars)==56 and np.allclose(hits(hotel[hotel[:,:,1].max(1)<.17],cars[:,[0,2]]),cars[:,1],atol=.003)
    assert np.allclose(hits(hotel,[(x,311.15)for x in (441.984,448.11)]),90.894,atol=.006)
    checks.update(parkedCars=len(cars),
                  hotelLetters=lettering(hotel,290.253,(445.41,5.31,459.41,7.552),-1))
    tech=g.region((267,415.3,445,545.73),-.76,104)
    for i,x in enumerate((308.5,403.5)):
        paths['plaza'+str(i)]=samples(tech,(x,545.432),(x,506.98),1261,.544,.117)
        pp=hits(tech,[(x,510.242),(x,512.582)])
        assert 12.1<pp[0]<12.483 and pp[1]<.298,pp
    paths['middle']=samples(tech,(355.21,522.984),(351.21,532.968),672,.36,.081)
    checks['towerLetters']=[lettering(tech,503.741,(x-25.5,95.61,x+25.5,99.493),1)for x in (308.5,403.5)]
    regions=[(80,-355.93,151,-306),(152,-355,203,-304),(345,-484,388,-420),
             (333,-138,359,-79),(27,442,66,470),(426,244,539,345),(269,415,437,546)]
    checks['staticChecks']=[int(distinct(g.region(a,-.66,132,[g.static])))for a in regions]
    checks['paths']=paths
    checks['samples']=sum(r['samples']for r in paths.values())
    return checks


def run():
    if not __debug__:raise RuntimeError('Assertions required')
    data=read(ROOT/'src/assets/campuses.json')['campuses']
    report={k:catalog(k,data[k])for k in PRIOR}
    report['xueyuan']['street']=xueyuan()
    for k,name in [('xueyuan','life'),('shahe','sh'),('hangzhou','hz')]:
        check=runpy.run_path(str(ROOT/'tools'/('walk-'+name+'-audit.py')))['run']()
        assert check['sha256']==report[k]['sha256']
        report[k][name]=check
        print(k,report[k]['newViews'],'views,',report[k]['shortcuts'],'links,',report[k]['sha256'],flush=True)
    return report


if __name__=='__main__':
    report=run()
    (ROOT/'qa').mkdir(exist_ok=True)
    (ROOT/'qa/walks-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
