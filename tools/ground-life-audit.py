"""Check the exported Xueyuan model, original cameras and ground records.

These tests verify geometry and the local coordinate registration only.
None of the measurements represent surveyed dimensions or public access.
"""
import json
import runpy
from pathlib import Path
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from sitekit import ROOT, read, array

kit=runpy.run_path(str(ROOT/'tools/courts-audit.py'))
Scene,hits,distinct,block,near,path_check=(kit[k] for k in
    ('Scene','hits','distinct','block','near','path_check'))


def mesh(g,kind):
    return np.concatenate([v[idx] for _,v,idx in g.parts([g.names[kind]])]).astype(float)


def check_entries(campus,model):
    items={b['id']:b for b in campus['items']}
    actual=[v for v in model['entries'] if v.get('code','').startswith('refine-obs-groundlife')]
    indexed={v['code']:v for v in actual}
    assert len(indexed)==len(actual)>0
    expected={}
    for data in sorted((ROOT/'evidence').glob('ground-life*.json')):
        actions=read(data)
        suffix=data.stem.removeprefix('ground-life')
        for bid,key,title,target,eye,fov,aspect,source,note in actions['views']:
            code='refine-obs-groundlife'+suffix+'-'+key
            assert code not in expected
            expected[code]=(bid,title,target,eye,fov,aspect,note,actions['sources'][source]['url'])
    assert expected.keys()==indexed.keys(),sorted(expected.keys()^indexed.keys())
    for code,r in indexed.items():
        assert expected[code]==tuple(r[k] for k in ('id','title','target','eye','fov','aspect','description','url'))
        b=items[r['id']]
        near=[p for p in b['near'] if len(p)>3 and (p[3] or {}).get('code')==code]
        assert len(near)==1 and near[0][:3]==[r['title'],r['target'],r['eye']]
        assert near[0][3]['fov']==r['fov'] and near[0][3]['aspect']==r['aspect']
        assert any(campus['sources'][k]['url']==r['url'] for k in b['sourceIds'])
        assert [r['title'],r['description']] in b['fieldNotes']
        shell=unary_union([Polygon(f['shell'],f.get('holes',[])) for f in b['foot']])
        assert shell.is_valid and np.allclose(shell.bounds,b['bounds'],atol=.001)
        assert abs(shell.area-b['area'])<.031,(r['id'],shell.area,b['area'])
    for bid,codes in {
        'XY-BASKET':('hoops','refine-obs-athletics-paint','refine-obs-athletics-gate'),
        'XY-SPORT':('track','refine-obs-athletics-north'),
        '运动场附属建筑-01':('refine-obs-athletics-tribune','refine-obs-athletics-steps')
    }.items():
        original=[p[3].get('code') for p in items[bid]['near'] if len(p)>3 and p[3]]
        assert all(original.count(c)==1 for c in codes),(bid,original)
    return len(indexed)


def basketball(g,model):
    record=read(ROOT/'evidence/ground-life.json')['mapping']
    t=g.region((9.03,48,66.5,217.38),-.136,5,[g.static])
    count=distinct(t)
    assert len(g.placements('basket'))==15
    points=[(x,z) for kind,x,z,w,h in model['fields'] if kind=='basket']
    assert np.allclose(points,[(x,z) for z in (76,106,137,168,199) for x in (16.6,32.55,48.5)])
    e=record['east']
    n=record['north']
    assert len(e)==10 and len(n)==2 and len(record['drinks'])==2
    seat=[(x,z) for _,x,z in [*e,*n]]
    assert np.allclose(hits(t,seat),.6575,atol=.003)
    arms=[(x-.19,z+.706) for _,x,z in e]
    assert np.allclose(hits(t,arms),.886,atol=.002)
    assert np.allclose(hits(t,[(x+.706,z+.19) for _,x,z in n]),.6575,atol=.004)
    assert np.allclose(hits(t,[(x,z) for _,x,z in record['drinks']]),2.0615,atol=.003)
    assert np.allclose(hits(t,[(x,z) for _,x,z in record['bin']]),1.2595,atol=.003)
    # Inspect both sides of the bench row with rays to full head height.
    inside=[(x,z) for x in (56.24,56.67,58.732,59.471) for z in np.linspace(69.1,144,341)]
    north=[(x,z) for z in (59.71,61.481) for x in np.linspace(38,47,81)]
    heights=hits(t,inside+north)
    assert np.allclose(heights,.196,atol=.002),(heights.min(),heights.max())
    path=path_check(t,[(63.884,z) for z in np.linspace(49,217,625)],.035,.05)
    gate=path_check(t[t[:,:,1].max(1)<.4],[(x,66.9) for x in np.linspace(59.891,65,161)],.012,.05)
    # Closed leaves stand above the slope. No rail is left on the old axis.
    assert near(t,0,1.30,66.03,59.75,59.954).size
    assert not near(t,0,1.30,66.03,56.90,57.095).size
    lamps=g.placements('Court lights')
    east=lamps[lamps[:,0]>50]
    assert len(east)==4 and np.allclose(east[:,0],60.74)
    assert np.allclose(hits(t,east[:,[0,2]]),.115,atol=.002)
    return dict(staticFaces=count,seats=len(seat),courtCount=15,drinks=2,openSamples=len(heights),
                easternWalk=path,serviceSlope=gate)


def stadium(g):
    t=g.region((-159.55,39.8,-58.47,225.95),-.19,32,[g.static])
    count=distinct(t)
    pos=g.placements('Track | inclined floodlights')
    assert np.allclose(pos[:,[0,2]],[[-155,59.34],[-155,201.51],[-58.93,59.34],[-58.93,201.51]])
    lamp=mesh(g,'Track | inclined floodlights')
    prototype=distinct(lamp)
    # Lens centres and empty intervals distinguish a 5 by 4 array from a
    # single large board. Transform is common to each of the four towers.
    face=block(lamp,-2.53,.436,2.53,1.33,24.991,28.326)
    lenses=hits(face,[(u*.929,y) for u in range(-2,3) for y in (25.33,26.153,26.977,27.802)],2)
    assert np.all((lenses>.89)&(lenses<1.21)),lenses
    gaps=hits(face,[(u*.929,y) for u in range(-2,3) for y in (25.752,26.552,27.396)],2)
    assert np.all(gaps<.536),gaps
    base=g.region((-159.55,39.8,-58.47,225.95),-.19,32,[g.main])
    for x,y,z in pos:
        assert not len(block(base,x-.32,z-3.991,x+.32,z+3.991,24.5,28.55))
    top=hits(t,[(-87.78,42.88),(-116.67,71.43),(-91.62,72.27),(-145.69,45.64)])
    assert np.allclose(top,[7.5005,1.347,.075,2.0615],atol=.005),top
    assert np.allclose(hits(t,[(-91.62,68.123)]),5.364,atol=.003)
    assert np.allclose(hits(t,[(-111.6,192.05),(-102.,187.4),(-119.7,193.05)]),[.077,.077,.097],atol=.003)
    old=mesh(g,'Athletics')
    for side in (-1,1):
        assert not len(old[(np.abs(old[:,:,0]).max(1)<18)&(np.abs(old[:,:,2]-side*68).max(1)<1.39)])
    east=[(-61.,z) for z in np.linspace(40,225.92,651)]
    west=[(x,z) for x in (-148.34,-147.7,-147.) for z in np.linspace(40,45.56,46)]
    assert np.allclose(hits(t,east),.059,atol=.001)
    assert np.allclose(hits(t,west),.057,atol=.002)
    return dict(staticFaces=count,towerFaces=prototype,lights=len(lenses)*len(pos),clockHeight=round(float(top[0]),3),
                routeSamples=len(east)+len(west))


def garden(g,campus):
    t=g.region((-449.5,299.8,-166.5,470.4),-.17,5.031,[g.static])
    count=distinct(t)
    # Radii cross the central part of the fan. Keeping a margin from the
    # inlaid treads avoids treating the 9 mm red nosing as another step.
    def radial(a,r):
        return np.array([-312.,414.])+r*np.array([np.sin(a),-np.cos(a)])
    wide=[radial(np.deg2rad(-28.),r) for r in np.linspace(10.3875,25.6125,8)]
    narrow=[radial(np.deg2rad(99.),r) for r in np.linspace(19.873,23.657,5)]
    assert np.allclose(hits(t,wide),.094+.16*np.arange(1,9),atol=.0091)
    assert np.allclose(hits(t,narrow),.094+.14*np.arange(1,6),atol=.0091)
    stairs=[(-312.,z) for z in np.linspace(367.9,385.85,364)]
    climb=path_check(t,stairs,.167,.08)
    assert abs(climb['max']-1.534)<.012 and abs(climb['min']-.094)<.003,climb
    y=hits(t,[radial(np.deg2rad(a),31.42) for a in np.linspace(-101.,-5.54,13)])
    assert np.allclose(y,4.826,atol=.01),y
    paths=read(ROOT/'evidence/ground-life3.json')['paths']
    checks={}
    from sitekit import smooth
    for k in ('ring','west','east','garden','eastturn','cross','far'):
        p=smooth(paths[k])
        q=np.concatenate([np.linspace(a,b,max(3,round(np.linalg.norm(a-b)*4))) for a,b in zip(p,p[1:])])
        checks[k]=path_check(t,q,.028,.074)
    checks['apron']=path_check(t,[(-310.96,z) for z in np.linspace(299.82,339.7,196)],.011,.066)
    b=next(k for k in campus['items'] if k['id']=='SS136')
    orig=Polygon(b['foot'][0]['shell'])
    assert orig.contains(Point(-436,360))
    blocked=block(t,-436.3,359.7,-435.7,360.3,.32,.35)
    assert not np.isfinite(hits(blocked,[(-436.,360.)]))[0]
    p=LineString(smooth(paths['west'])).buffer(1.822)
    assert not p.intersects(orig)
    return dict(staticFaces=count,wideTiers=len(wide),narrowTiers=len(narrow),stair=climb,
                routes=len(checks),samples=sum(q['samples'] for q in checks.values()),oldPathRemoved=True)


def elevations(g):
    from observed_village import Block
    t=g.region((-437.21,385.49,-278.,490.41),-.18,63.14)
    st=g.region((-437.21,385.49,-278.,490.41),-.18,63.14,[g.static])
    count=distinct(st)
    windows=0
    screens=0
    for n,kpairs in [(7,(1,5)),(8,(1,4)),(9,(1,4)),(10,(2,4))]:
        b=Block(n)
        u,d=b.local(t)
        local=np.stack([-u,t[:,:,1],d-b.t/2],axis=-1)
        # Select all material layers on the garden elevation, including
        # the old V4 glass if any part of its former grid survives.
        front=local[(np.abs(u).max(axis=1)<b.w/2+.08)&
                    (d.min(1)>b.t/2-.231)&(d.max(1)<b.t/2+1.473)]
        for start,end,cols,edge in [
            (-b.w/2+.338,-b.u-2.591,kpairs[0],-1),
            (-b.u+2.591,b.w/2-.338,kpairs[1],1)]:
            outer=start+1.064 if edge<0 else end-1.064
            lo=start+2.128 if edge<0 else start
            hi=end if edge<0 else end-2.128
            width=(hi-lo)/cols
            w=[]
            covers=[]
            for floor in range(b.k):
                y=.06+floor*(b.h-.06)/b.k
                covers.append([outer,y+.975])
                for i in range(cols):
                    centre=lo+(i+.5)*width
                    covers.append([centre,y+1.04])
                    for k in (-1,1):
                        x=centre+k*(width*.25+.3165)
                        # At the height of the projecting covers, the
                        # adjacent glass must still have an unobscured face.
                        w.extend([[x+dx,y+1.355] for dx in (-.497,0.,.497)])
            panel=hits(front,covers,axis=2)
            assert np.allclose(panel,1.081,atol=.002),(n,panel.min(),panel.max())
            glass=hits(front,w,axis=2)
            assert np.allclose(glass,.101,atol=.002),(n,glass.min(),glass.max())
            screens+=len(covers)
            windows+=len(w)//3
        assert not len(front[(np.abs(front[:,:,2]-.04).max(axis=1)<.0007)&
                             (np.ptp(front[:,:,1],axis=1)>2.14)])
    return dict(staticFaces=count,screenFronts=screens,clearWindows=windows,
                windowRays=windows*3,oldPaneOverlaps=0)


def run():
    g=Scene('xueyuan')
    model=read(ROOT/'evidence/site-built-xueyuan.json')
    campus=read(ROOT/'src/assets/campuses.json')['campuses']['xueyuan']
    assert g.sha==model['model']['sha256']==campus['assets']['lite']['sha256']
    return dict(sha256=g.sha,views=check_entries(campus,model),basketball=basketball(g,model),stadium=stadium(g),garden=garden(g,campus),
                residence=elevations(g))


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    print(json.dumps(run(),indent=2,ensure_ascii=False))
