"""Independent readback of the Xueyuan outdoor residence passes.

Runs against the exported GLB and the generated public catalog. Heights are
model units, not a survey or assurance that any door or route is open.
"""
import json
import runpy
import sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon
from sitekit import ROOT,read
kit=runpy.run_path(str(ROOT/'tools/courts-audit.py'))
Scene,hits,path_check,distinct,block,near=(kit[k] for k in ('Scene','hits','path_check','distinct','block','near'))


def grade(t,pts,step=.078,minimum=.032):
    return path_check(t[t[:,:,1].max(axis=1)<.39],pts,step,minimum)


def glass(t,x,z,n=-1,d=-.321):
    for u in (-1.239,-.568,.594,1.173):
        depths=near(t,2,x+u,1.692,z-.87,z+.87)
        assert len(depths) and abs(max((depths-z)*n)-d)<.002,(x,u,depths,n,d)


def eleven(g,t):
    q=block(t,-152.,-35.137,-12.2,16.72)
    axes=[-84.156,-83.151,-82.256,-81.383,-80.362]
    clear=[]
    stats={}
    for x in axes:
        points=np.array([(x,z) for z in np.linspace(-35.017,16.313,677)])
        stats[str(x)]=grade(q,points,.048)
        under=points[(points[:,1]<-9.62)&(points[:,1]>-23.9)]
        deck=hits(q[q[:,:,1].max(1)<.41],under)
        ceil=q[q[:,:,1].min(1)>1.].copy()
        ceil[:,:,1]*=-1
        clearance=-hits(ceil,under)-deck
        assert np.all(np.isfinite(clearance)) and min(clearance)>2.889 and max(clearance)<3.119
        clear.extend(clearance)
        # Check the north and south faces along a longitudinal ray. This
        # also catches a vertical remnant that a downward ray could miss.
        for y in (.489,1.725,2.566):
            assert not len(near(q,2,x,y,-26.,-5.)),(x,y)
    for x in (-127.847,-33.754):
        glass(q,x,-16.393)
        for offset in (-1.241,0.,1.202):
            stats[str(x+offset)]=grade(q,[(x+offset,z)for z in np.linspace(-16.493,-30.12,227)])
    for z in (-30.433,13.283):
        stats[str(z)]=grade(q,[(x,z)for x in np.linspace(-142,-19,1267)],.047)
    a=hits(q,[(-120.,-6.2),(-81.,-16.),(-33.413,-6.12),(-83.2,-7.1),(-36.,-18.)])
    assert np.allclose(a[:3],20.318,atol=.002) and .18<min(a[3:]) and max(a[3:])<.31,a
    p=block(q,-51.21,-2.47,-17.9,-1.493,4.,19.31)
    z=near(p,2,-36.074,11.676,-2.67,-1.61)
    assert len(z) and min(z)<-2.15,z
    return dict(samples=sum(v['samples'] for v in stats.values()),headroomSamples=len(clear),
                clearanceMin=round(float(min(clear)),3),maxStep=max(r['maxStep'] for r in stats.values()),
                northDoorCount=2,roof=a[:3].round(3).tolist(),screenWindows=len(z))


def five(g,t):
    q=block(t,-16.451,-31.37,66.61,16.612)
    # Both sides of the sliding door. The southeast opening has two
    # stationary sidelights and a closed pair of leaves.
    for dx,expect in [(-1.384,.451),(-.439,.417),(.492,.417),(1.446,.451)]:
        h=near(q,2,18.534+dx,1.66,-16.69,-15.169)
        assert len(h) and abs(min(h)+16.-expect)<.003,h
    glass(q,57.327,0.,1)
    roof=hits(q,[(47.128,-20.164),(57.323,-20.155),(27.667,-7.481),(51.72,-8.91)])
    assert roof[0]<.284 and abs(roof[1]-23.606)<.003 and roof[2]>26.81 and abs(roof[3]-23.606)<.003,roof
    cuts=[]
    # 2 narrow end lights at all seven levels.
    for j in range(7):
        y=.061+(23.61-.06)*(j+.51)/7
        for z in (-12.874,-11.54):
            a=near(q,0,y,z,60.41,61.457)
            assert len(a) and abs(max(a)-60.79)<.003,a
            cuts.append(float(a[-1]))
    for i in range(1,7):
        y=.06+(23.61-.06)*(i+.537)/7
        for k in range(5):
            x=31.227+(k+.544)*5.7054
            a=near(q,2,x,y,-.657,1.389)
            assert len(a) and abs(max(a)+.424)<.003,(a,x,y)
            cuts.append(float(a[-1]))
    paths=[]
    for route in [
        [(18.534,-16.09),(18.534,-30.011),(-13.718,-30.011),(-13.718,13.141),(56.183,13.141)],
        [(57.327,.22),(57.327,3.72),(64.045,3.72),(64.045,-26.081),(63.47,-26.081),(63.47,-30.06)],
        [(64.012,3.721),(64.012,14.912),(64.012,16.387)],
        [(-7.558,-16.444),(-7.558,-20.633),(-13.577,-20.633)]]:
        pts=np.vstack([np.linspace(u,v,round(np.linalg.norm(np.subtract(u,v))*14)+1)
                       for u,v in zip(route,route[1:])])
        paths.append(grade(q,pts,.083))
    return dict(samples=sum(p['samples'] for p in paths),windows=len(cuts),doorChecks=8,
                maxStep=max(v['maxStep'] for v in paths),roof=roof.round(3).tolist())


def six_eight(g,t):
    south=block(t,-68.3,-75.,10.,-29.)
    lane=g.region((-13.34,-187.83,66.023,-29.311),-.42,24.51)
    north=block(lane,-13.,-186.,64.25,-152.)
    glass(south,-27.701,-49.,1)
    for x in (13.524,41.505):glass(north,x,-174.372,1)
    roof6=hits(south,[(-5.651,-43.366),(-11.64,-43.366),(-30.449,-56.26),(-62.132,-58.)])
    roof8=hits(north,[(4.689,-170.872),(26.842,-169.951),(54.976,-170.319),
                       (25.541,-179.184),(54.798,-164.823),(5.227,-164.043)])
    assert roof6[0]>20.21 and roof6[1]<.35 and roof6[2]>22.5 and roof6[3]>20.22,roof6
    assert min(roof8[[0,2,3,4]])>20.711 and max(roof8[[1,5]])<.32,roof8
    stats=[]
    for surf,points in [
        (south,[(-27.701,-48.957),(-27.701,-30.73),(7.07,-30.73)]),
        (south,[(-52.228,-31.97),(-52.228,-32.325),(-51.759,-33.663),(-50.464,-35.196),
                (-48.523,-36.124),(-46.807,-36.069),(-44.941,-35.236),
                (-43.923,-33.821),(-43.42,-32.324),(-43.42,-31.958)]),
        (north,[(13.524,-174.339),(13.524,-156.894),(-11.22,-156.088)]),
        (north,[(41.505,-174.339),(41.505,-156.894),(63.997,-156.894)]),
        (lane,[(-11.192,-155.988),(-7.075,-156.898),(7.07,-156.898),(7.07,-30.)]),
        (lane,[(6.313,-156.6),(6.313,-30.)]),(lane,[(7.877,-156.6),(7.877,-30.)])]:
        line=np.vstack([np.linspace(a,b,int(np.linalg.norm(np.subtract(a,b))*14)+2)
                        for a,b in zip(points,points[1:])])
        stats.append(grade(surf,line))
    return dict(samples=sum(p['samples'] for p in stats),doorChecks=12,
                maxStep=max(v['maxStep'] for v in stats),roof6=roof6.round(3).tolist(),
                roof8=roof8.round(3).tolist())


def north(g):
    region=g.region((.934,-442.26,64.32,-366.0),-.391,22.719)
    upper=block(region,1.25,-442.153,63.084,-412.014)
    low=block(region,2.566,-374.7,34.811,-366.08)
    ramp=block(upper,41.142,-416.599,42.873,-411.98)
    # Five longitudinal strips, including the transition onto both the
    # upper landing and the retained north-east pavement.
    samples=0
    worst=0
    for x in np.linspace(41.322,42.501,5):
        z=np.linspace(-416.544,-412.099,323)
        y=hits(ramp[ramp[:,:,1].max(1)<.616],[(x,t)for t in z])
        height=.52+np.clip((z+416.378)/4.195,0,1)*(.129-.52)
        assert np.isfinite(y).all() and max(abs(y-height))<.011,(x,y.min(),y.max())
        assert abs(y[0]-.52)<.002 and abs(y[-1]-.129)<.002
        worst=max(worst,float(max(abs(np.diff(y)))))
        samples+=len(z)
    assert worst<.011
    # The previous landing stopped short of the last seven screen blades.
    pads=hits(upper[upper[:,:,1].max(1)<.565],[(x,-418.166) for x in np.linspace(38.233,42.421,21)])
    assert np.allclose(pads,.52,atol=.002),pads
    for x in (41.204,42.642):
        end=near(upper,1,x,-412.109,.5,1.452)
        assert len(end)>=4 and end.max()>1.01 and end.min()<.801,end
    floor=upper[upper[:,:,1].max(1)<.564]
    stairs=path_check(floor,[(37.617,z)for z in np.linspace(-418.31,-411.3,304)],.205,.09)
    # The planter cap is higher than the footpath. The flight remains
    # continuous across the two door bays and left equipment bay.
    t=low[low[:,:,1].max(1)<.735]
    stair12=[]
    for x in (13.545,17.894,19.745,23.2):
        stair12.append(path_check(t,[(x,z) for z in np.linspace(-372.462,-366.227,287)],.148,.093))
    caps=hits(low[low[:,:,1].max(1)<1.231],[(x,-370.389)for x in (7.863,28.609)])
    assert min(caps)>.874 and max(caps)<1.227,caps
    for x in (5.729,9.235,26.765,30.271):
        arc=near(low,2,x,6.104,-372.923,-372.607)
        assert len(arc) and abs(arc.max()+372.746)<.002,(x,arc)
    for x,z in ((9.957,-431.448),(9.989,-421.382)):
        head=hits(upper,[(x,z)])[0]
        assert abs(head-3.215)<.002,head
    return dict(rampSamples=samples,landingSamples=len(pads),rampMaxStep=round(worst,5),
        entrySteps=sum(p['samples']for p in stair12)+stairs['samples'],planterTops=caps.round(3).tolist(),
        archChecks=4,westLights=2)


def run(paths=()):
    g=Scene('xueyuan')
    campus=read(ROOT/'src/assets/campuses.json')['campuses']['xueyuan']
    model=read(ROOT/'evidence/site-built-xueyuan.json')
    assert g.sha==campus['assets']['lite']['sha256']==model['model']['sha256']
    items={b['id']:b for b in campus['items']}
    new=[v for v in model['entries'] if v.get('code','').startswith('refine-obs-walklife')]
    indexed={v['code']:v for v in new}
    assert len(new)==len(indexed)>0
    # Portable against a fresh merge: derive the intended register from
    # the evidence supplied with the installed passes, not the old hash.
    expected={}
    for suffix in ('','2','3','4'):
        src=ROOT/'evidence'/('walk-life'+suffix+'.json')
        if not src.exists():continue
        evidence=read(src)
        for bid,slug,title,target,eye,fov,aspect,key,note in evidence['views']:
            code='refine-obs-walklife'+suffix+'-'+slug
            assert code not in expected
            expected[code]=(bid,title,target,eye,fov,aspect,note,evidence['sources'][key]['url'])
    assert set(expected)==set(indexed),sorted(set(expected)^set(indexed))
    for record in new:
        assert expected[record['code']]==tuple(record[k] for k in
              ('id','title','target','eye','fov','aspect','description','url'))
        b=items[record['id']]
        found=[a for a in b['near'] if len(a)>3 and (a[3] or {}).get('code')==record['code']]
        assert len(found)==1 and found[0][0]==record['title']
        assert np.allclose(found[0][1:3],[record['target'],record['eye']])
        assert found[0][3]['fov']==record['fov']
        assert [record['title'],record['description']] in b['fieldNotes']
        assert any(campus['sources'][k]['url']==record['url'] for k in b['sourceIds'])
        shell=Polygon(b['foot'][0]['shell'])
        assert shell.is_valid and shell.area>440 and abs(shell.area-b['area'])<.015
        assert np.allclose(shell.bounds,b['bounds'])
    t=g.region((-152.,-75,69,16.746),-.417,29.57)
    result={'sha256':g.sha,'views':len(new),'eleven':eleven(g,t)}
    result['staticFaces']=distinct(g.region((-151.371,-35.062,-12.262,16.46),-.32,22.01,[g.static]))
    if any(v['id']=='SS105' for v in new):
        result['five']=five(g,t)
        result['staticFaces']=distinct(g.region((-151.371,-35.062,66.1,16.46),-.32,27.06,[g.static]))
    if any(v['id']=='SS106' for v in new):
        result['sixEight']=six_eight(g,t)
        result['staticFaces']=distinct(g.region((-151.371,-187.93,66.1,16.46),-.32,27.06,[g.static]))
    if any(v['id']=='SS116' for v in new):
        result['north']=north(g)
        result['northStaticFaces']=distinct(g.region((1.242,-441.3,64.178,-366.001),-.35,21.32,[g.static]))
    for p in paths:
        rows=read(Path(p)/'poses.json')
        selected=[v for v in rows if v.get('code') in indexed]
        assert len(selected)==len(indexed),('incomplete browser set',p,len(selected),len(indexed))
        assert set(v['code'] for v in selected)==set(indexed)
        for v in selected:
            source=indexed[v['code']]
            assert np.allclose(v['actual'],[source['target'],source['eye']],atol=.001)
            assert v['fov']==source['fov'] and v['triangles']==model['model']['triangles']
            assert (Path(p)/v['file']).stat().st_size>6500,v['file']
    if paths:result['browserViews']=len(indexed)*len(paths)
    return result


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    print(json.dumps(run(sys.argv[1:]),indent=2,ensure_ascii=False))
