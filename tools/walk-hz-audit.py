"""Validate Hangzhou south entrance and the two southern wings in the output GLB.

Run with: python -X utf8 tools/walk-hz-audit.py
An integration driver can call run() instead. Nothing here needs a previous
build, browser profile, source photograph or access to the live panorama.
Heights are in model metres. Clearances concern this exterior model only.
"""
import json
from pathlib import Path
import runpy
import sys
import numpy as np

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from sitekit import ROOT,read

prev=runpy.run_path(str(ROOT/'tools/courts-audit.py'))
Scene,hits,distinct,walk,block,chain,near=[prev[k]for k in
    ('Scene','hits','distinct','walk','block','chain','near')]
PREFIX='refine-obs-walkhz'
GROUPS={'HZ-SG':('-entry','-windows','-west','-gold','-bank'),
        'ROOF':('2-front','2-risers','2-flowers','2-landing','2-bands','2-glass'),
        'C1':('3-court','3-letters','3-wall','3-out','3-turn'),
        'C2':('4-wing','4-wall','4-windows','4-turn','4-east')}

# Retained targets, eyes and vertical fields of view before the walk pass.
OLD={
    'HZ-SG':[
        ([0, 8.8, 424],[0, 13, 482],61),
        ([0, 4.45, 428],[0, 3.54, 491.3],43),
        ([0, 5, 421],[44, 29, 465],43),
        ([0, 3.44, 426.23],[0, 2.54, 456.4],27),
        ([0, 5.13, 426.2],[0, 3.48, 471.27],38.88),
    ],
    'ROOF':[
        ([0, 19.4, 178],[0, 14, 343],52),
        ([28, 14, 1],[-178, 3.93, 6.16],50),
        ([0, 20, 0],[0, 485, 15.11],52),
        ([42, 15.2, 64],[35, 4.1, -33.4],69),
        ([0, 36.4, 111],[26, 113, 170],53),
        ([-38, 27, 0],[-31, 5, 23],56),
        ([-4.2, 27.29, 0],[-3.675, 29.02, 2.735],49),
        ([4.2, 30.96, 66.46],[4.66, 33.54, 63.19],44),
        ([-54.56, 39.61, 151.12],[-44.06, 35.47, 142.81],50),
        ([1.67, 11.52, -36.84],[96.28, 3.59, -37.67],50.4),
    ],
    'C1':[
        ([-49.14, 4.02, 186.28],[-49.64, 3.7, 200.4],46),
        ([-19.05, 9.26, 156.6],[-8.16, 8.07, 155.47],51),
        ([-18.75, 9.86, 156.67],[-12.24, 7.75, 162.06],59),
    ],
    'C2':[
        ([19.51, 9.23, 156.6],[8.46, 8.18, 157.26],50),
        ([23.49, 7.95, 156.6],[14.37, 7.86, 157.49],44),
        ([19.08, 9.39, 156.38],[12.2, 7.64, 150.34],51),
    ],
}


def _camera_boxes(t,poses):
    """Five rays in the first 45 cm of each affected outdoor camera.
    This is a near-camera collision check on the main and site meshes.
    Separate render checks cover movable instances such as trees.
    """
    lo,hi=t.min(1),t.max(1)
    checked=0
    for name,(target,eye,fov) in poses.items():
        eye=np.asarray(eye,float)
        target=np.asarray(target,float)
        v=target-eye
        length=np.linalg.norm(v)
        assert length>1. and np.isfinite([target,eye]).all(),name
        v/=length
        up=np.array([0.,1.,0.])
        if abs(v@up)>.995:up=np.array([0.,0.,1.])
        side=np.cross(v,up)
        side/=np.linalg.norm(side)
        up=np.cross(side,v)
        tlocal=t[((lo<=eye+.65)&(hi>=eye-.65)).all(1)]
        checked+=5
        if not len(tlocal):continue
        a,b,c=tlocal.transpose(1,0,2)
        e1,e2=b-a,c-a
        delta=eye-a
        r=np.cross(delta,e1)
        for sx,sy in ((0,0),(-1,-1),(-1,1),(1,-1),(1,1)):
            direct=v+np.tan(np.deg2rad(fov/2))*(sx*.58*side+sy*.4*up)
            h=np.cross(direct,e2)
            det=(h*e1).sum(1)
            ok=abs(det)>1.e-10
            det[~ok]=1
            u=(delta*h).sum(1)/det
            w=(r*direct).sum(1)/det
            d=(e2*r).sum(1)/det
            bad=ok&(u>=0)&(w>=0)&(u+w<=1)&(d>.00001)&(d<.45)
            assert not bad.any(),('camera near field',name,sx,sy,d[bad][:3])
    return checked


def _catalog(g,manifest,campus):
    byid={b['id']:b for b in campus['items']}
    expected={PREFIX+code:id for id,group in GROUPS.items()for code in group}
    poses={}
    for row in manifest['entries']:
        code=row.get('code','')
        if not code.startswith(PREFIX):continue
        assert expected.get(code)==row['id'] and code not in poses,code
        b=byid[row['id']]
        nearlist=b.get('near',[])
        q=[v for v in nearlist if len(v)>3 and (v[3]or{}).get('code')==code]
        assert len(q)==1 and q[0][0]==row['title'],code
        assert np.allclose(q[0][1:3],[row['target'],row['eye']]),code
        assert abs(q[0][3]['fov']-row['fov'])<1.e-5
        assert any(title==row['title']and text for title,text in b['fieldNotes'])
        urls={campus['sources'][k]['url']for k in b['sourceIds']}
        assert row['url']in urls
        poses[code]=(row['target'],row['eye'],row['fov'])
    assert set(poses)==set(expected),set(expected)-set(poses)
    for uid,views in OLD.items():
        for j,(target,eye,fov) in enumerate(views):
            q=[a for a in byid[uid]['near']if np.allclose(a[1:3],[target,eye])]
            assert q and any(abs(((a[3]or{}).get('fov',43) if len(a)>3 else 43)-fov)<.002 for a in q),(uid,j)
            poses[f'{uid} {j}']=(target,eye,fov)
    for name in campus['names']:
        for _,code,*_ in name.get('doors',[]):
            if code.startswith(PREFIX):
                assert expected[code]==name['id']
    t=g.region((-86.,145.,89.,494.),-.19,49.)
    n=_camera_boxes(t,poses)
    return dict(newViews=len(expected),retainedViews=len(poses)-len(expected),nearFieldRays=n)


def _entrance(g):
    t=g.region((-32.8,413.86,32.8,483.1),-.13,15,[g.static])
    n=distinct(t)
    allground=g.region((-32.8,413.86,32.8,483.1),-.16,1.10)
    bridge=0
    for x in (-16.068,-12.134,8.725,16.247,21.329,23.155):
        stats=walk(allground,[(x,z)for z in np.linspace(429.093,482.834,377)],.827,.052,.75)
        bridge+=stats['samples']
    apron=0
    for x in (-8.014,-.052,6.202):
        stats=walk(allground,[(x,z)for z in np.linspace(451.123,483.086,233)],.81,.049,.75)
        apron+=stats['samples']
    for side in (-1,1):
        x=26.77*side
        h=hits(t[t[:,:,1].max(1)<.749],[(x,431.63)])
        v=hits(t[t[:,:,1].max(1)<.525],[(x,431.63)])
        assert h[0]>.691 and abs(v[0]-.504)<.001
        # Look from the bridge towards siding, two windows, a door and eave.
        q=t[(t[:,:,0]*side).min(1)>19.46]
        q=q[(q[:,:,2].min(1)>418.01)&(q[:,:,2].max(1)<427.5)]
        q[:,:,0]*=-side
        depth=hits(q,[(2.02,418.938),(2.06,419.659),(2.028,421.155),
                      (2.04,422.294),(2.974,422.324)],axis=0)
        assert np.isfinite(depth).all()and depth[-1]-depth[3]>.61 and depth[0]-depth[1]>.087
        # Six overlapping slat rows with an actual gap in the centre.
        z0=429+2.48*3
        r=t[(np.abs(t[:,:,0]).min(1)>24.54)&(np.abs(t[:,:,0]).max(1)<24.64)&
            (t[:,:,1].min(1)>1.15)&(t[:,:,1].max(1)<1.81)&(t[:,:,0].mean(1)*side>0)]
        a=hits(r,[(1.221+.104*i,z0+.244)for i in range(6)],axis=0)
        b=hits(r,[(1.221+.104*i,z0+2.231)for i in range(6)],axis=0)
        empty=hits(r,[(1.429,z0+1.1)],axis=0)
        assert np.all(np.isfinite(a)|np.isfinite(b))and not np.isfinite(empty).any()
    lamps=g.placements('Street standard')
    assert not np.any((abs(lamps[:,0])<24.35)&(lamps[:,2]>416)&(lamps[:,2]<482.96))
    return dict(staticFaces=n,bridgeSamples=bridge,apronSamples=apron,slatRows=6,clearOfStreetLamps=True)


def _stair(g):
    n=distinct(g.region((-20.,175.96,20.,247.31),-.195,38.08,[g.static]))
    t=g.region((-18.852,199.717,18.852,222.563),-.38,6.364)
    toe,head,rest=222.396,199.754,1.811
    flight=(toe-head-rest)/2
    rise=(6.22-.27)/36.
    step=t[t[:,:,1].max(1)<6.264]
    paths=[]
    for x,num in ((-8.325,18),(.412,6),(7.739,18)):
        points=[(x,b-(j+.446)*flight/num)for b in (toe,toe-flight-rest)for j in range(num)]
        ys=hits(step,points)
        assert np.allclose(ys,.27+rise*18/num*np.arange(1,2*num+1),atol=.018),(x,ys)
        paths.append(walk(step,[(x,z)for z in np.linspace(toe-.03,head+.01,1201)],
                          6.264,18/num*rise+.025,.248))
    for x in (-17.35,17.35):
        paths.append(walk(step,[(x,z)for z in np.linspace(toe-.019,head+.028,1201)],
                          6.264,.17,.245))
    l=g.region((-35.,222.288,35.,247.891),-.21,.655)
    apron=[]
    for x in (-30.987,-16.,-6.591,-.041,5.315,11.866,19.65,30.891):
        apron.append(walk(l,[(x,z)for z in np.linspace(222.519,247.495,644)],.604,.061,.093))
    return dict(staticFaces=n,stepsAndSides=paths,approachSamples=sum(r['samples']for r in apron),
                maxApproachStep=max(r['maxStep']for r in apron))


def _conference(g):
    n=distinct(g.region((-80.5,185.62,-19.91,247.47),-.18,13,[g.static]))
    t=g.region((-67,185.55,-35.51,247.478),-.171,1.498)
    a=chain([(-49.177,247.6),(-49.177,208.365),(-49.177,205.131),(-49.177,186.221)],248)
    b=chain([(-53.65,210.87),(-55.91,210.87),(-55.91,208.514),(-64.127,208.514),
             (-64.127,206.385),(-55.913,206.385),(-55.913,202.018)],248)
    main=walk(t,a,1.288,.195,.095)
    ramp=walk(t,b,1.288,.056,.23)
    # Probe individual door leaves and the exposed wall vents.
    shell=g.region((-61.71,185.6,-36.91,201.5),.96,8.41,[g.static])
    p=[(-49.14+(j-2.5)*.922,2.733)for j in range(6)]
    face=hits(shell,p,axis=2)
    assert np.allclose(face,185.933,atol=.005),face
    vents=[(-61.19,193.275,3.054),(-61.19,198.751,2.326),(-37.09,198.916,2.295)]
    for x,z,y in vents:
        assert len(near(shell,0,y,z,x-.18,x+.18)),(x,y,z)
    return dict(staticFaces=n,streetAndSteps=main,westReturn=ramp,leaves=6,wallGrilles=len(vents))


def _library(g):
    t=g.region((19.98,182.38,80.011,247.47),-.18,37,[g.static])
    n=distinct(t)
    s=g.region((19.,181.04,81.,247.5),-.178,14.181)
    low=s[s[:,:,1].max(1)<10.12]
    runs=0
    for x in (20.08,24.04,36.66,48.119,57.631,62.21,71.91,78.569):
        z=(202.16+(206.875-202.16)*(x-19.95)/(57.81-19.95))if x<57.81 else 197.258
        p=[(x,q)for q in np.linspace(z+.21,222.449,551)]
        h=hits(low,p)
        assert np.isfinite(h).all()and h.min()>.215 and abs(np.diff(h)).max()<.102,(x,h.min())
        assert abs(h.max()-(6.14 if x<57.81 else 9.835))<.026,(x,h.max())
        runs+=len(h)
    west=hits(low,[(32.441,196.481),(48.431,201.962)])
    east=hits(low,[(62.261,195.914),(76.128,195.77)])
    assert np.allclose(west,6.22,atol=.026)and np.allclose(east,9.916,atol=.008)
    for z,y in ((192.044,8.201),(189.79,8.254)):
        assert len(near(s,0,y,z,19.69,19.91)),(y,z)
    # The facing screen has moved above both rows of windows.
    cap=block(t,20.355,195.12,79.925,195.456,9.36,33.22)
    q=cap[(cap[:,:,2].max(1)>195.217)&(np.ptp(cap[:,:,1],axis=1)>16)]
    assert len(q)>200 and 13.55<q[:,:,1].min()<13.84 and q[:,:,1].max()>33.
    return dict(staticFaces=n,gradeSamples=runs,westTerraceY=6.22,eastTerraceY=9.916,
                screenStartY=round(float(q[:,:,1].min()),3),westGrilles=2)


def _connections(g):
    bank=g.region((-20.12,199.91,20.131,222.354),-.126,8.191)
    cheeks=[]
    for x in (-19.96,19.958):
        cheeks.append(walk(bank,[(x,z)for z in np.linspace(200.128,222.192,257)],8.,.31,.263))
    area=g.region((-81.41,245.473,80.58,247.626),-.14,.77)
    samples=0
    for x in (-80.11,-62.32,-51.12,-39.87,-35.466,-31.586,35.911,40.65,53.452,75.608):
        q=walk(area,[(x,z)for z in np.linspace(246.64,247.489,128)],.336,.037,.094)
        samples+=q['samples']
    return dict(curbs=samples,cheeks=cheeks)


def run():
    if not __debug__:
        raise RuntimeError('This audit needs Python assertions enabled.')
    g=Scene('hangzhou')
    manifest=read(ROOT/'evidence/site-built-hangzhou.json')
    campus=read(ROOT/'src/assets/campuses.json')['campuses']['hangzhou']
    assert g.sha==manifest['model']['sha256']==campus['assets']['lite']['sha256']
    return dict(sha256=g.sha,catalog=_catalog(g,manifest,campus),southGate=_entrance(g),
                centralStair=_stair(g),conference=_conference(g),library=_library(g),
                connections=_connections(g))


if __name__=='__main__':
    result=run()
    (ROOT/'qa').mkdir(exist_ok=True)
    (ROOT/'qa/walk-hz-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('hangzhou',result['sha256'],result['catalog'])
