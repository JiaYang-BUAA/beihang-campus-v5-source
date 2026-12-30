"""Independent export checks for the Xueyuan residential exterior studies.

All dimensions here refer to final-model coordinates. Nothing in these tests
certifies real-world distances, access, parking availability or equipment.
"""
import json
import runpy
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from sitekit import ROOT,read

qa=runpy.run_path(str(ROOT/'tools/courts-audit.py'))
Scene,hits,distinct,near,block,path_check=(qa[k] for k in
    ('Scene','hits','distinct','near','block','path_check'))


def _views(campus,records):
    entries=[p for p in records['entries'] if p.get('code','').startswith('refine-obs-sightlife')]
    bycode={q['code']:q for q in entries}
    buildings={q['id']:q for q in campus['items']}
    checked=set()
    for src in sorted((ROOT/'evidence').glob('sight-life*.json')):
        data=read(src)
        suffix=src.stem.removeprefix('sight-life')
        compare={v['code']:v for v in data['comparisons']}
        assert len(compare)==len(data['views'])==len(data['comparisons'])
        for bid,key,title,target,eye,fov,aspect,ref,note in data['views']:
            code='refine-obs-sightlife'+suffix+'-'+key
            assert code not in checked
            checked.add(code)
            item=buildings[bid]
            source=data['sources'][ref]
            comp=compare[code]
            entry=bycode[code]
            assert all(comp[q].strip() for q in ('direction','compare','limits','sourceTitle','title'))
            assert comp['title']==title and comp['sourceTitle']==source['title']
            assert comp['url']==source.get('photo',source['url']) and comp['url'].startswith('https://')
            if '720yun.com/' in comp['url']:assert comp['menu']==source['menu']
            assert [entry[q] for q in ('id','title','target','eye','fov','aspect','description','url')]==[
                bid,title,target,eye,fov,aspect,note,source['url']]
            views=[p for p in item['near'] if len(p)>3 and (p[3] or {}).get('code')==code]
            assert len(views)==1 and views[0][:3]==[title,target,eye]
            assert views[0][3]['fov']==fov and views[0][3]['aspect']==aspect
            assert any(campus['sources'][s]['url']==source['url'] for s in item['sourceIds'])
            assert [title,note] in item['fieldNotes']
            shape=unary_union([Polygon(q['shell'],q.get('holes',[])) for q in item['foot']])
            assert shape.is_valid and abs(shape.area-item['area'])<.035,(bid,shape.area,item['area'])
            assert np.allclose(shape.bounds,item['bounds'],atol=.001)
    assert set(bycode)==checked and len(checked)==len(entries)==42
    for bid,key in [('SS133','refine-obs-village-three-wall'),('SS134','refine-obs-village-four-wall'),
                    ('西北生活区-04','xy3towers'),('SS132','refine-xy-dy-wing'),
                    ('G103','xy3alumni'),('G103','refine-obs-north-west'),('G103','refine-obs-north-summer')]:
        old=[a[3].get('code') for a in buildings[bid]['near'] if len(a)>3 and a[3]]
        assert old.count(key)==1,(bid,key)
    return len(entries)


def _north(g):
    region=(-231.61,-405.98,-146.1,-368.11)
    count=distinct(g.region(region,-.19,48.,[g.static]))
    t=g.region(region,-.19,48.)
    caps=hits(t,[(x,-386.281) for x in (-210.84,-172.26)])
    assert np.allclose(caps,47.7285,atol=.004),caps
    towers=[(-213.83+8.77*i,-372.478) for i in range(7)]
    towers.extend([(-229.304,z) for z in (-395.95,-387.5)])
    assert np.allclose(hits(t,towers),40.7,atol=.003)
    # Local north-facing rays hit the glass or the vertical joint. An
    # unremoved strip of the earlier equal-pitch grid would push them out.
    face=block(t,-207.32,-383.571,-175.777,-382.73,.3,40.11).copy()
    face[:,:,2]*=-1
    rays=[(-191.55-u+.18,.06+(j+.592)*40.64/13) for j in range(13)
          for u in (-12.488,-7.261,4.854,9.167,13.362,-4.167,-1.156)]
    win=hits(face,rays,axis=2)
    assert np.allclose(win,383.086,atol=.011),(win.min(),win.max())
    low=t[t[:,:,1].max(1)<.387]
    west=path_check(low,[(x,-400.069) for x in np.linspace(-217.,-165.,328)],.032,.186)
    south=path_check(low,[(-149.129,z) for z in np.linspace(-405.38,-368.196,335)],.022,.029)
    door=path_check(low,[(-172.013,z) for z in np.linspace(-400.42,-390.11,103)],.062,.18)
    assert near(t,2,-171.641,1.434,-390.11,-389.973).size
    return dict(staticFaces=count,roofHeights=caps.round(4).tolist(),projectingBays=len(towers),
                glassRays=len(win),road=west,connection=south,approach=door)


def _property(g):
    region=(-15.286,-475.531,59.26,-440.901)
    count=distinct(g.region(region,-.21,12.,[g.static]))
    t=g.region(region,-.21,12.)
    high=hits(t,[(14.,-471.6),(27.4,-473.76),(37.,-461.777)])
    assert np.allclose(high,[9.73,4.357,4.357],atol=.003),high
    west=block(t,-.75,-475.045,.14,-460.062,.36,9.607).copy()
    west[:,:,0]*=-1
    bare=hits(west,[(y,z) for y in np.linspace(.619,9.386,13)
                    for z in np.linspace(-474.827,-460.158,21)],0)
    assert np.isfinite(bare).all() and bare.min()>-.002 and bare.max()<.061,(bare.min(),bare.max())
    a=near(t,2,5.134,1.245,-460.726,-459.65)
    assert abs(max(a)+460.441)<.004,a
    post=near(t,2,27.585,1.671,-462.8,-459.7)
    glass=near(t,2,24.2,1.868,-462.68,-461.84)
    assert abs(max(post)+460)<.006 and abs(max(glass)+462.44)<.11,(post,glass)
    lower=t[t[:,:,1].max(1)<.69]
    slope=path_check(lower,[(x,-458.91) for x in np.linspace(7.724,15.719,333)],.015,.161)
    assert abs(slope['max']-.608)<.006 and abs(slope['min']-.188)<.005
    steps=path_check(lower,[(5.278,z) for z in np.linspace(-460.191,-455.833,158)],.151,.167)
    walk=path_check(lower,[(x,-448.33) for x in np.linspace(-10.692,60.,495)],.021,.162)
    lights=hits(t,[(x,-443.079) for x in (-1.341,14.849,31.227,47.74)])
    assert np.allclose(lights,3.846,atol=.003),lights
    return dict(staticFaces=count,blankWallSamples=len(bare),roofHeights=high.round(3).tolist(),
                lamps=len(lights),slope=slope,stairs=steps,walk=walk)


def _village(g):
    from observed_village import Block
    region=(-462.,322.,-163.,385.)
    count=distinct(g.region(region,-.23,61.1,[g.static]))
    t=g.region(region,-.23,61.1)
    screens=glass=returns=0
    for n in range(1,7):
        B=Block(n)
        q=block(t,B.x-34.,B.z-21.,B.x+34.,B.z+39.,-.19,B.h+.031)
        u,d=B.local(q)
        def check(v,w,a,b,cols,rows,first,pitch):
            p=np.stack([v,q[:,:,1],w],axis=-1)
            p=p[(w.min(1)>-.151)&(w.max(1)<1.352)&(v.min(1)>a-2.71)&(v.max(1)<b+2.71)]
            panels=[]
            panes=[]
            width=(b-a)/cols
            for k in range(first,rows):
                y=.06+k*pitch
                for j in range(cols):
                    mid=a+(j+.5)*width
                    panels.append((mid,y+1.107))
                    for side in (-1,1):
                        x=mid+side*(width*.25+.3175)
                        panes.extend([(x+off,y+1.431) for off in (-.413,0,.413)])
            cover=hits(p,panels,axis=2)
            windows=hits(p,panes,axis=2)
            assert np.allclose(cover,1.081,atol=.002),(n,cover.min(),cover.max())
            assert np.all((windows>.114)&(windows<.135)),(n,a,windows.min(),windows.max())
            return len(panels),len(panes)
        for side in (-1,1):
            a,b=-B.w*.5+.309,B.w*.5-.309
            if side<0:b=B.u-2.573 if n in (1,6) else -7.386
            else:a=B.u+2.573 if n in (1,6) else 7.386
            cols={1:(4,3),6:(3,4)}.get(n,(2,2))[int(side>0)]
            m,l=check(u,d-8.,a,b,cols,B.k,0,(B.h-.06)/B.k)
            screens+=m
            glass+=l
            if n in (2,3,4,5):
                a,b=sorted((-side*8.648,-side*30.773))
                m,l=check(-side*d,side*u-7.,a,b,3,9,0,28.94/9)
                screens+=m
                glass+=l
                # Sideways rays across the former gap must now meet the
                # same wall plane as the transverse wing's perimeter.
                p=np.stack([d,q[:,:,1],side*u],axis=-1)
                for y in (2.76,14.406,27.44):
                    xx=near(p,2,8.269,y,6.999,7.002)
                    assert len(xx)==1,(n,side,xx)
                    returns+=1
        if n in (2,5):
            a,b=(-6.18,.114) if n==2 else (-.114,6.18)
            m,l=check(u,d-8.,a,b,1,B.k,9,(B.h-.06)/B.k)
            screens+=m
            glass+=l
    assert (screens,glass,returns)==(672,4032,24)
    paths=t[t[:,:,1].max(1)<.183]
    east=path_check(paths,[(-273.398,z)for z in np.linspace(356.,378.,191)],.031,.073)
    west=path_check(paths,[(-352.397,z)for z in np.linspace(352.,372.444,187)],.031,.073)
    return dict(staticFaces=count,screenFronts=screens,clearWindows=glass//3,windowRays=glass,
                closedReturnRays=returns,eastWalk=east,westWalk=west)


def _towers(g):
    area=(-328.08,-526.42,-247.158,-487.337)
    count=distinct(g.region(area,-.193,61.,[g.static]))
    t=g.region(area,-.193,61.)
    units=g.placements('North towers | window unit')
    assert len(units)>100 and np.all(units[:,1]>3.)
    for x in (-311.,-264.):
        south=block(t,x-16.648,-489.066,x+15.02,-487.338,.5,55.)
        rays=[(x+u+.201,k*3.07+1.931) for k in range(18)
              for u in (-14.435,-10.652,-2.889,1.029,8.916,12.851)]
        p=hits(south,rays,2)
        assert np.allclose(p,-488.055,atol=.003),(p.min(),p.max())
        center=hits(south,[(x+u,k*3.07+1.891) for k in range(18) for u in (-6.661,5.162)],2)
        assert np.allclose(center,-488.55,atol=.003),center
        east=block(t,x+14.935,-500.966,x+16.426,-489.056,3.5,55.43)
        # Read all material layers. The old glass was a separate primitive
        # exactly 316 mm beyond the wall and covered the new mullions.
        assert not len(east[(np.abs(east[:,:,0]-x-15.316).max(1)<.0008)&(np.ptp(east[:,:,2],axis=1)>6)])
        stack=hits(east,[(y*3.07+1.612,-493.192) for y in range(1,18)],0)
        assert np.allclose(stack,x+16.132,atol=.002),stack
    return dict(staticFaces=count,units=len(units),recessRays=len(center)*2,
                eastStackRays=len(stack)*2,oldGlassOverlays=0)


def _shelters(g):
    boxes=[(-474.,-474.4,4.13,25.622,14),(-391.5,-522.08,74.49,7.136,26),
           (-346.617,-489.68,6.08,19.5,17),(-255.74,-482.55,14.93,5.61,18),
           (-505.742,-381.15,5.821,13.51,6),(-347.67,-326.838,10.671,4.31,10),
           (-419.65,-256.5,6.17,14.842,18),(-470.2,-230.17,15.746,5.62,18)]
    vehicles=np.concatenate([g.placements(name)for name in
                 ('Charcoal scooter','Pearl scooter','Cycle blue','Cycle gold')])
    checks=faces=0
    covered=[]
    area=(-509.,-527.,-247.45,-219.)
    geom=g.region(area,-.17,4.59,[g.static])
    for j,(x,z,w,d,expected) in enumerate(boxes):
        t=block(geom,x-w/2,z-d/2,x+w/2,z+d/2,-.175,4.59)
        faces+=distinct(t)
        bikes=vehicles[(abs(vehicles[:,0]-x)<w/2)&(abs(vehicles[:,2]-z)<d/2)]
        assert len(bikes)==expected,(j,len(bikes),expected)
        ground=hits(t[t[:,:,1].max(1)<.29],bikes[:,[0,2]])
        assert np.isfinite(ground).all() and np.allclose(ground,bikes[:,1],atol=.015),(j,ground)
        checks+=len(bikes)
        roof=hits(t,[(x+.147,z+.091)])[0]
        if j in (4,5):assert roof<2.,(j,roof)
        else:
            assert 2.69<roof<3.86,(j,roof)
            covered.append(round(float(roof),3))
    free=geom[geom[:,:,1].max(1)<2.067]
    aisle=path_check(free,[(x,-522.08)for x in np.linspace(-428.,-345.6,741)],.057,.115)
    gap=path_check(free,[(x,-488.271)for x in np.linspace(-346.6,-343.444,128)],.011,.131)
    apron=path_check(free,[(-421.218,z)for z in np.linspace(-251.313,-244.11,129)],.039,.129)
    assert len(near(geom,2,-420.184,1.743,-249.44,-249.245))
    assert not len(near(geom,2,-421.218,1.743,-249.44,-249.245))
    assert len(near(geom,0,1.491,-380.872,-507.802,-507.452))
    return dict(staticFaces=faces,vehicles=checks,covered=covered,open=2,northAisle=aisle,
                sideGap=gap,splitGate=apron)


def _alumni(g):
    region=(305.75,-509.178,351.883,-502.603)
    count=distinct(g.region(region,-.183,20.1,[g.static]))
    t=g.region(region,-.183,20.1)
    # Read the rendered front in world space. The middle of the five arches
    # used to be directly over the door. The frontal photo places it one bay
    # farther east, with a triple grille underneath.
    centers=[324.42+5.784*k for k in range(5)]
    bosses=hits(t,[(x,16.546) for x in centers],axis=2)
    assert np.allclose(bosses,-507.033,atol=.003),bosses
    brick=hits(t,[(x,11.169) for x in centers],axis=2)
    assert np.all((brick>-507.348)&(brick<-507.332)),brick
    small=[(x+k*.794,6.514) for x in centers+ [308.529,312.529,316.529] if abs(x-330.204)>.01 for k in (-1,0,1)]
    glass=[(x,y-.591) for x,y in small]
    ribs=hits(t,small,2)
    clear=hits(t,glass,2)
    assert np.all(ribs>clear+.021) and np.all(ribs<clear+.078),(ribs,clear)
    c=centers[1]
    portal=hits(t,[(c-.464,2.15),(c+.464,2.15),(c-1.622,2.673),(c+1.622,2.673)],axis=2)
    assert np.allclose(portal,[-505.831,-505.831,-505.536,-505.536],atol=.003),portal
    plaque=t[np.all(abs(t[:,:,2]+505.319)<.0004,axis=1)]
    points=plaque[:,:,0].reshape(-1)
    groups=np.split(np.sort(points),np.flatnonzero(np.diff(np.sort(points))>.231)+1)
    assert len(groups)==4 and all(len(p)>40 for p in groups),list(map(len,groups))
    assert abs((points.min()+points.max())/2-c)<.048
    assert not len(near(t,2,centers[2],6.923,-506.31,-504.914))
    grade=t[t[:,:,1].max(1)<.614]
    stair=path_check(grade,[(c,z)for z in np.linspace(-505.752,-503.075,122)],.121,.149)
    assert abs(stair['max']-.51)<.003 and abs(stair['min']-.178)<.003
    incline=path_check(grade,[(x,-506.132)for x in np.linspace(c+3.13,c+7.823,161)],.017,.154)
    assert abs(incline['max']-.505)<.003 and abs(incline['min']-.178)<.003
    # Preserve the raised west fountain and the sunshades on the terrace.
    west=g.region((281.995,-531.,319.062,-507.927),-.19,19.853,[g.static])
    crown=hits(west,[(294.31,-519.5),(309.65,-527.1),(315.693,-516.65)])
    assert np.allclose(crown,[3.22,11.568,11.568],atol=.006),crown
    return dict(staticFaces=count,courtyardRoofY=crown.round(4).tolist(),lunettes=len(bosses),
                fretLights=len(ribs),porticoUnderWesternBay=2,goldGlyphs=len(groups),
                plaqueCentre=round(float(c),3),stair=stair,incline=incline)


def run():
    if not __debug__:raise RuntimeError('Assertions are required')
    g=Scene('xueyuan')
    model=read(ROOT/'evidence/site-built-xueyuan.json')
    campus=read(ROOT/'src/assets/campuses.json')['campuses']['xueyuan']
    assert g.sha==model['model']['sha256']==campus['assets']['lite']['sha256']
    return dict(sha256=g.sha,views=_views(campus,model),residence114=_north(g),propertyOffice=_property(g),
                dayuncun=_village(g),pair=_towers(g),charging=_shelters(g),alumni=_alumni(g))


if __name__=='__main__':
    print(json.dumps(run(),indent=2,ensure_ascii=False))
