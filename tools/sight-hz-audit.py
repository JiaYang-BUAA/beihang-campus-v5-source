"""Read the produced GLB and catalog. No source images or older build required.

Run python -X utf8 tools/sight-hz-audit.py or call run(). Model units only.
These checks cannot establish on-site dimensions or the use of any route.
"""
from pathlib import Path
import runpy
import sys
import json
import numpy as np

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from sitekit import ROOT, read, array, Point, LineString, sh

old=runpy.run_path(str(ROOT/'tools/ground-hz-audit.py'))
Scene,hits,block,walk,distinct,near,camera_boxes=[old[k]for k in
    ('Scene','hits','block','walk','distinct','near','camera_boxes')]

PREFIX='refine-obs-sighthz'
GROUPS={'HZ-WET':['-front','-deck','-reeds','-north','-back','2-garden','2-stone','2-island','2-white','2-pier'],
        'HZ-W2':['2-loop'],'HZ-W3':['2-arrive'],
        'C3':['3-entry','3-court','3-pairs','3-glass','3-return'],
        'S4':['5-corner','5-bay','5-strip','5-rail'],'S3':['5-lane'],
        'HZ-PLAZA':['6-park','6-petals','6-outline','6-bend','6-inside',
                    '7-tree','7-seats','7-curve','7-court','7-wedge','7-axis'],
        'HZ-TRACK':['4-start','4-finish','4-lanes'],'HZ-STAND':['4-home','4-rows','4-box','4-side']}

# Earlier edition, before any sight-hz additions. Snapshot only the
# camera parameters; no installed copy is needed for a rebuild or audit.
OLD={
    'HZ-PLAZA':[([3,.62,333],[4,123,458],42)],
    'C3':[
        ([-35.9, 3.63, 49.53],[-35.9, 3.59, 35.5],48),
        ([-35.9, 4.77, 49.37],[-35.37, 3.55, 40.72],43),
    ],
    'HZ-WET':[
        ([-242, 1.35, -16],[-246, 3, -4],51),
        ([-242, 1.28, -16],[-254, 3.5, -4],43),
        ([-206, 1.0, 1.0],[-202, 115, 33],43),
    ],
    'HZ-W3':[
        ([-302.91, 1.65, -45.414],[-329.91, 3.73, -43.014],53),
    ],
    'HZ-W2':[
        ([-303.16, 1.65, 53.125],[-330.16, 3.73, 55.525],53),
    ],
    'HZ-STAND':[
        ([-296, 9, 355],[-230, 17, 345],43),
        ([-298, 7.1, 356],[-250, 13, 379],42),
        ([-298.18, 4.22, 357.0],[-216.18, 10.457, 354.4],48),
        ([-298.03, 2.41, 340.96],[-297.88, 3.594, 320.7],63),
        ([-295.46, 7.55, 352.62],[-250.64, 5.75, 327.1],42),
        ([-298.35, 10.83, 396.42],[-259.15, 27.624, 425.66],43),
        ([-307.75, 5.73, 357.4],[-336.84, 40.77, 437.12],49),
        ([-292.12, 3.11, 352.64],[-281.68, 2.88, 397.59],56),
    ],
    'HZ-TRACK':[
        ([-236, 2, 361],[-279.89, 5.12, 380],56),
        ([-215.6, 4.42, 406.53],[-227.0, 7.63, 387.8],43),
        ([-257.85, 1.1, 291.4],[-251.2, 8.4, 306.1],52),
    ],
    'S3':[
        ([-179.33, 7.61, 337.182],[-202.33, 4.227, 363.771],55),
        ([-109.529, 10.531, 342.229],[-55.33, 18.455, 292.241],47),
        ([-182.6, 15.222, 349.489],[-277.34, 17.311, 347.452],67),
        ([-182.23, 4.14, 324.78],[-209.6, 3.19, 340.03],47),
    ],
    'S4':[
        ([-145, 13, 294],[-72, 45, 212],44),
        ([-145.86, 11.71, 271.46],[-97.12, 28.06, 224.61],45),
        ([-104.77, 1.82, 276.47],[-95.63, 5.176, 285.4],54),
        ([-145.13, 13.61, 350.12],[-329.0, 177.6, 476.15],31),
        ([-233.0, 4.41, 288.25],[-292.8, 20.8, 306.9],49),
    ],
    'HZ-RIPPLES':[
        ([35.6, 3.3, -20.4],[52.7, 2.48, -18],69),
        ([35.6, 3.34, -20.4],[55.53, 4.1, -1.42],43),
        ([58.5, 1.22, -12.2],[55.75, 3.07, 5.11],50),
        ([-67.3, 2.55, -9.5],[-76.07, 4.93, -24.73],54),
        ([83, 1.7, 36.3],[99.11, 6.14, 37],46),
    ],
}


def _catalog(t,manifest,campus):
    byid={a['id']:a for a in campus['items']}
    expected={PREFIX+suffix:k for k,lst in GROUPS.items()for suffix in lst}
    evidence={}
    for i in ('','2','3','4','5','6','7'):
        q=read(ROOT/f'evidence/sight-hz{i}.json')
        assert q['module']==f'tools/sight_hz{i}.py'
        for row in q['comparisons']:
            code=row['code']
            assert code.startswith(PREFIX+i+'-') and code not in evidence,code
            src=q['sources'][row['source']]
            assert row['url']==src['url'] and row['sourceTitle']==src['title']
            if '720yun.com' in row['url']:
                assert '?s=' in row['url'] and not row['url'].endswith('15110397')
            assert all(row[k].strip()for k in ('title','sourceTitle','direction','compare','limits'))
            assert src['frames'] and all(len(frame['sha256'])==64 for frame in src['frames'])
            evidence[code]=row
    assert set(expected)==set(evidence)
    poses={}
    for row in manifest['entries']:
        code=row.get('code','')
        if not code.startswith(PREFIX):continue
        assert code not in poses and expected.get(code)==row['id'],code
        b=byid[row['id']]
        v=[a for a in b['near']if len(a)>3 and (a[3]or{}).get('code')==code]
        info=evidence[code]
        assert len(v)==1 and row['title']==info['title']==v[0][0],code
        assert np.allclose([row['target'],row['eye']],v[0][1:3])
        assert abs(v[0][3]['fov']-row['fov'])<.0001
        assert row['url']==info['url']
        assert row['url']in {campus['sources'][k]['url']for k in b['sourceIds']}
        assert [row['title'],info['compare']]in b['fieldNotes']
        poses[code]=(row['target'],row['eye'],row['fov'])
    assert set(expected)==set(poses)
    for key,views in OLD.items():
        for j,(target,eye,fov) in enumerate(views):
            q=[a for a in byid[key]['near']if np.allclose(a[1:3],[target,eye])]
            assert q and any(abs(((a[3]or{}).get('fov',43)if len(a)>3 else 43)-fov)<.002 for a in q),(key,j)
            poses[key+' '+str(j)]=(target,eye,fov)
    for name in campus['names']:
        for _,code,*_ in name.get('doors',[]):
            if code.startswith(PREFIX):assert expected[code]==name['id']
    return dict(newViews=len(expected),retainedViews=len(poses)-len(expected),nearFieldRays=camera_boxes(t,poses),
                comparisonLinks=len(evidence),publicUrls=len({r['url']for r in evidence.values()}))


def _sample(t,a,b,n,ceiling,step,low):
    p=np.linspace(a,b,n)
    x,z=p.min(0)
    X,Z=p.max(0)
    return walk(block(t,x-.02,z-.02,X+.02,Z+.02),p,ceiling,step,low)


def _local(t,x,z,X,Z,low=-1.,high=100.):
    return t[((t.min(1)>[x,low,z])&(t.max(1)<[X,high,Z])).all(1)]


def _water(g,t):
    local=block(t,-271.,-49.,-102.,53.,.44,3.96)
    deck={}
    for key,(x,z,r,ux,uz)in dict(east=(-154.38,-.733,4.807,1.,0.),north=(-191.69,-30.243,3.128,0.,-1.)).items():
        bed=block(local,x-r-.1,z-r-.1,x+r+.1,z+r+.1)
        ground=bed[bed[:,:,1].max(1)<.771]
        p=np.array([(x+ux*a+uz*b,z+uz*a-ux*b)for a in np.linspace(-r*.66,r*.66,17)for b in (-.86,.098,.857)])
        y=hits(ground,p)
        assert y.min()>.673 and y.max()<.759,(key,y.min(),y.max())
        end=(x+ux*(r+2.46),z+uz*(r+2.46))
        deck[key]=_sample(local,(x,z),end,201,.826,.067,.627)
        rim=hits(bed,[(x-ux*(r-.137),z-uz*(r-.137)),(x+ux*(r-.137),z+uz*(r-.137))])
        assert rim[0]>1.1 and rim[1]<.798,(key,rim)
    assert hits(local,[(-158.91,-17.17)])[0]<.783
    # The new dark band and two yellow borders must all meet pale paving.
    p=g.region((-247.,-43.,-109.,-31.),.644,.707,[g.static],'Site | walk')
    strip=p[np.max(abs(p[:,:,1]-.669),axis=1)<.0002]
    assert len(strip)>=60
    for x in (-229.,-184.,-157.,-119.):
        y=hits(strip,[(x,z)for z in np.linspace(-46.,-29.,321)])
        assert 27<=np.isfinite(y).sum()<=52,(x,np.isfinite(y).sum())
    # Verify the original white bridge crowns, the support slope and
    # continuous stone paths on each side of the three small arches.
    arches=[]
    for x,z,a,L in ((-242.,-16.,0.,9.71),(-213.,-33.45,np.pi/2,8.84),(-209.13,39.54,np.pi*.61,8.84)):
        d=np.array([np.cos(a),np.sin(a)])*(L/2+3.335)
        q=_sample(local,[x,z]-d,[x,z]+d,671,1.907,.099,.633)
        assert 1.84<q['max']<1.875
        arches.append(q)
    return dict(platforms=deck,bandTriangles=len(strip),whiteBridges=arches)


def _courtyard(g,t):
    local=block(t,-327.,-75.,-198.,75.,-.47,7.)
    result={}
    for name,z in (('west2',53.125),('west3',-45.414)):
        for d in (-.81,0.,.81):
            q=_sample(local,(-307.,z+d),(-266.1,z+d),763,.911,.042,.603)
        result[name]=q
    # Check what is actually left in both roadway layers, not merely the
    # number of removed triangles. Other streets must remain at both ends.
    for mesh,label in ((g.main,'Warm grey asphalt'),(g.static,'Site | road'),(g.main,'Road paint')):
        layer=np.concatenate([v[index]for _,v,index in g.parts([mesh],label)])
        area=block(layer,-299.,-79.,-250.,80.,.012,.177)
        if not len(area):
            assert label=='Warm grey asphalt',label
            continue
        y=hits(area,[(-280.814,z)for z in np.arange(-40.,49.,.859)])
        assert not np.isfinite(y).any(),label
        clipped=_local(area,-288.92,-40.1,-271.9,49.2,.019,.13)
        assert not len(clipped),label
    assert np.allclose(hits(local[local[:,:,1].max(1)<.114],
                            [(-279.267,-71.9),(-282.198,72.1)]),.1048,atol=.002)
    # The open path follows the west side of the long central grass island.
    from sight_hz import WALKS,_curve
    route=_curve(WALKS[0])
    p=np.array([route.interpolate(j).coords[0] for j in np.linspace(0,route.length,711)])
    result['westArc']=walk(block(local,-275.,-30.,-252.,29.),p,.77,.058,.625)
    assert hits(local,[(-261.77,2.43)])[0]>2.02
    assert hits(local,[(-265.33,2.36)])[0]<.591
    # Endpoints of the raised southern arc remain open, rail at water.
    shelf=block(local,-237.,40.,-214.,51.,.572,2.28)
    result['southDeck']=[_sample(shelf,(x,46.139),(x,50.77),209,.847,.061,.651)
        for x in (-233.38,-219.51)]
    rail=hits(shelf,[(-226.36,42.452)])
    assert rail[0]>1.708,rail
    result['fan']=_sample(local,(-210.647,-9.417),(-206.28,-9.417),181,.744,.036,.637)
    return result



def _service(g,t):
    a=block(t,-52.84,33.72,-20.24,54.43,.191,24.81)
    result={}
    # The front approach is a slope from the kerb, not the former five
    # risers. Check left and right of the door axis as well as the centre.
    for name,x in (('left',-37.419),('centre',-35.9),('right',-34.391)):
        result[name]=_sample(a,(x,41.596),(x,49.981),641,1.312,.035,.461)
        assert result[name]['max']>1.245
    # Mid-leaf sight lines pass through the former double infill; a
    # shallow backing at the rear of the reveal must still stop the view.
    for x in (-37.263,-34.536):
        q=near(a,2,x,2.277,48.028,51.832)
        assert len(q)>0 and q.min()>51.282,(x,q)
    # The in-swing would obstruct the opening. Four slightly angled open
    # leafs should intersect the camera plane, and all are in front of it.
    for y in (2.122,2.513):
        front=near(a,0,y,48.812,-39.,-32.8)
        for x in (-38.33,-36.136,-35.663,-33.465):
            assert np.min(abs(front-x))<.101,(y,front)
    assert near(a,2,-35.9,4.201,48.43,48.76).size
    labels=_local(a,-39.11,49.31,-32.63,49.364,4.73,6.14)
    assert len(labels)==1306,len(labels)
    text=[]
    for h in (5.843,5.329,4.937):
        n=int((abs(labels[:,:,1].mean(1)-h)<.211).sum())
        assert n>190,(h,n)
        text.append(n)
    # Exterior glass, paired projecting vents, principal and side stripes.
    assert near(a,2,-41.164,2.526,49.718,49.769).size
    assert near(a,0,2.532,45.047,-49.671,-49.59).size
    result['lettering']=text
    result['laneSides']=[float(h)for h in hits(a[a[:,:,1].max(1)<.59],[(-40.754,37.648),(-31.032,37.648)]).round(4)]
    assert np.allclose(result['laneSides'],.499,atol=.001)
    return result


def _stadium(g,t):
    p=block(t,-309.,261.,-193.,436.,-.171,14.35)
    pos=g.placements('Athletics')
    assert np.allclose(pos,[[-239.143,.075,349.159]],atol=.0001)
    fixed=p[p[:,:,1].max(1)<.153]
    allparts=[fixed]
    for _,v,i in g.parts([g.names['Athletics']]):
        raw=v[i]+pos[0]
        assert np.all(raw[:,:,1]<.1)
        allparts.append(raw)
    low=np.concatenate(allparts)
    r={}
    # Probe all eight lanes from the north extension, through the finish,
    # and all nine long white lines, both inside and outside.
    centre=-239.14284
    for side in (-1,1):
        for i in range(8):
            x=centre+side*(34.5+(i+.5)*1.22)
            start=285.68 if side<0 else 307.26
            sample=_sample(low,(x,start),(x,391.12),463,.103,.019,.063)
            r[('W'if side<0 else'E')+str(i+1)]=sample['samples']
    stripe=hits(low,[(centre+s*(34.5+j*1.22),354.384)for s in (-1,1) for j in range(9)])
    assert np.allclose(stripe,.083,atol=.0001),stripe
    # Glyph geometry is horizontal, close to the new red surface. Each
    # lane gets a figure at both ends. No arc touches the number outline.
    digits=fixed[(np.abs(fixed[:,:,1]-.088)<.0001).all(1)]
    digits=_local(digits,-283.472,287.91,-273.59,391.23,.08794,.08806)
    digits=digits[(abs(digits[:,:,2].mean(1)-288.597)<.592)|(abs(digits[:,:,2].mean(1)-390.6)<.592)]
    points=digits.mean(1)
    for j in range(8):
        x=centre-34.5-(j+.5)*1.22
        for z in (288.597,390.6):
            n=int(((abs(points[:,0]-x)<.434)&(abs(points[:,2]-z)<.611)).sum())
            assert n>4,(j,z,n)
    assert len(digits)==536,len(digits)
    red=hits(low[low[:,:,1].max(1)<.078],points[:,[0,2]])
    assert np.allclose(red,.075,atol=.0002)
    assert np.max(abs(hits(low,points[:,[0,2]])-.088))<.0001
    rows=[g.placements('HZ west stand '+k) for k in ('blue','cyan','white')]
    seats=np.concatenate(rows)
    assert len(np.unique(seats,axis=0))==len(seats)==1698
    assert [len(q)for q in rows]==[733,504,461]
    assert min(rows[0][:,1])>2.2 and max(rows[1][:,1])<1.85
    # Every seat shell projects onto a real flat tread at its base.
    check=block(p,-306.4,301.4,-292.5,412.66,.55,5.03)
    check=check[(np.ptp(check[:,:,1],axis=1)<.0001)&(np.ptp(check[:,:,2],axis=1)>13.)]
    h=hits(check,seats[:,[0,2]])
    assert np.allclose(h,seats[:,1],atol=.0011)
    assert near(p,0,4.852,356.342,-301.571,-301.481).size
    assert np.allclose(hits(p[p[:,:,1].max(1)<.32],[(-290.045,357.+(k+.5)*15.52)for k in range(-4,4)]),.184,atol=.001)
    return dict(laneSamples=sum(r.values()),linesVerified=len(stripe),numbers=16,numberFacets=len(digits),
                seatsChecked=len(seats),aisles=8,centralScreen=True)


def _pool(g,t):
    q=block(t,-192.,246.,-94.,440.,-.2,3.11)
    result={}
    for i,x in enumerate((-99.504,-98.386,-97.269)):
        result['lane'+str(i)]=_sample(q,(x,257.249),(x,438.619),1641,.173,.032,.089)
    # West and east edge markings sit directly on the new asphalt.
    floor=q[q[:,:,1].max(1)<.154]
    for z in (280.52,351.753,395.421):
        assert np.allclose(hits(floor,[(-100.108,z),(-96.668,z)]),.119,atol=.0002)
    assert np.allclose(hits(floor,[(-188.714286+7*j,252.3373)for j in range(12)]),.1137,atol=.0002)
    for x in (-104.706,-102.41,-101.33):
        result['gate'+str(x)]=_sample(q,(x,281.927),(x,285.816),201,2.07,.049,.156)
    # Confirm both stretches of low rail and the unblocked doorway.
    assert len(near(q,0,1.466,277.254,-103.71,-103.327))>=2
    assert len(near(q,0,1.466,289.345,-103.71,-103.327))>=2
    assert not len(near(q,0,1.466,284.133,-103.71,-103.327))
    from sight_hz5 import TREES
    probes=np.asarray(TREES)
    soil=hits(q[q[:,:,1].max(1)<.213],probes)
    assert np.allclose(soil,.143,atol=.001),soil
    trunk=g.d['nodes'][3]['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION']
    pts=array(g.d,g.data,trunk)[:,[0,2]]
    assert np.max(np.linalg.norm(pts[:,None,:]-probes[None,:,:],axis=-1).min(0))<.003
    result['wells']=len(soil)
    return result


def _lawns(g,t):
    from sight_hz6 import closed,EDGE_POINTS
    west=block(t,-97.,258.,-25.,409.,-.2,2.)
    profile=closed(EDGE_POINTS).exterior
    p=np.array([profile.interpolate(a).coords[0] for a in np.linspace(0,profile.length,413)])
    seat=hits(west[west[:,:,1].max(1)<.753],p)
    base=hits(west[west[:,:,1].max(1)<.382],p)
    assert np.allclose(seat,.744,atol=.004),seat.min()
    assert np.allclose(base,.372,atol=.001),base.min()
    east=block(t,42.,259.,97.96,414.8,.1,2.)
    def arc(r,a,b,n):
        th=np.linspace(a,b,n)
        return np.c_[75.8+r*np.cos(th),321.8+r*np.sin(th)]
    ring=arc(6.391,0,2*np.pi,211)
    q=east[east[:,:,1].max(1)<1.121]
    ringtop=hits(q,ring)
    assert np.allclose(ringtop,.754,atol=.012)
    assert np.allclose(hits(q[q[:,:,1].max(1)<.46],ring),.452,atol=.001)
    tiers=[]
    for i,r in enumerate((10.18,11.34,12.52)):
        z=hits(q,arc(r,np.pi-.63,np.pi+.716,193))
        assert np.allclose(z,.573+.165*i,atol=.007),(i,z.min(),z.max())
        tiers.append(round(float(np.median(z)),3))
    middle=block(t,-13.,317.,13.,349.,.12,.71)
    stripe=hits(middle,[(-4.,333.1),(0.,333.1),(4.,333.1),(8.,333.1)])
    assert np.allclose(stripe,.464,atol=.007)
    return dict(whiteEdgeSamples=len(seat),roundSeatSamples=len(ring),tierHeights=tiers,
                arcSamples=579,plantedWedgeBands=len(stripe))


def run():
    if not __debug__:raise RuntimeError('Run this audit with assertions enabled.')
    g=Scene('hangzhou')
    manifest=read(ROOT/'evidence/site-built-hangzhou.json')
    campus=read(ROOT/'src/assets/campuses.json')['campuses']['hangzhou']
    assert g.sha==manifest['model']['sha256']==campus['assets']['lite']['sha256']
    t=g.region((-379.,-95.,91.,482.),-.59,168.)
    # The last two boxes cover the spectator stand and the low running
    # surface respectively, outside the separate high throwing cage.
    total=0
    for x,z,X,Z,h in ((-290.,-45.9,-104.,52.86,12.),(-52.76,34.,-20.,54.3,25.),
                       (-188.252,257.31,-94.987,430.,1.606),(-95.,257.2,97.89,405.,1.202),
                       (-310.,288.,-285.,423.,16.),(-309.,260.,-193.,436.,.142)):
        a=g.region((x,z,X,Z),-.221,h,[g.static])
        total+=distinct(_local(a,x,z,X,Z,-.22,h))
    return dict(sha256=g.sha,catalog=_catalog(t,manifest,campus),staticFacesChecked=total,
                wetland=_water(g,t),westGarden=_courtyard(g,t),
                services=_service(g,t),athletics=_stadium(g,t),pool=_pool(g,t),lawns=_lawns(g,t))


if __name__=='__main__':
    result=run()
    (ROOT/'qa').mkdir(exist_ok=True)
    (ROOT/'qa/sight-hz-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('hangzhou',result['sha256'],result['catalog'])
