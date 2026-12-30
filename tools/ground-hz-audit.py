"""Hangzhou lab approaches and Gate 2 and faculty garden. Verify exported geometry, not source counts.

Run python -X utf8 tools/ground-hz-audit.py or load this module and call run().
The checks are internal to the model. They do not establish real-world
measurements, pedestrian access, or the suitability of a route.
"""
from pathlib import Path
import json
import runpy
import sys
import numpy as np

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from sitekit import ROOT, read, array, sh, Point

previous=runpy.run_path(str(ROOT/'tools/walk-hz-audit.py'))
Scene,hits,block,walk,distinct,near,camera_boxes=[previous[k]for k in
    ('Scene','hits','block','walk','distinct','near','_camera_boxes')]

PREFIX='refine-obs-groundhz'
GROUPS={'L2':['-court','-bridge','-stairs','-seats','-terrace'],
        'HZ-S2':['2-piers','2-rails','2-south','2-crossing','2-hut'],
        'D1':['3-shore'],'L4':['3-reach','3-arch','3-turn','3-doors','3-steps'],
        'L1':['4-bend','4-windows','4-blue','4-shore'],'L3':['4-east'],
        'A5':['5-garden','5-seats','5-entry'],'A3':['5-turn']}

# Previous edition. Do not require the old scene or source images at runtime.
OLD={
    'L1':[
        ([197, 14, 360],[371, 139, 465],43),
        ([197, 15, 403],[193, 54, 538],39),
        ([178.37, 15.12, 421.511],[171.171, 31.642, 481.718],55),
    ],
    'L2':[
        ([150, 13, 374],[42, 37, 362],43),
        ([133.137, 11.33, 374.14],[98, 22.32, 377.14],58),
    ],
    'L3':[
        ([232.12, 9.451, 342.241],[187.709, 22.71, 380.215],53),
    ],
    'L4':[
        ([221.588, 16.71, 296.801],[200.687, 17.884, 263.405],48),
    ],
    'D1':[
        ([210.35, 9.44, 235.034],[190.62, 10.611, 251.52],49),
    ],
    'S-CANTEEN':[
        ([162, 6.31, 246.85],[188.7, 20.1, 272.1],50),
        ([188.13, 6.81, 233.8],[197.11, 9.14, 254.18],55),
        ([187.16, 7.069, 215.32],[202.0, 6.836, 213.0],49),
        ([187.01, 6.49, 228.64],[198.11, 6.84, 236.98],49),
        ([186.93, 7.57, 235.9],[196.94, 7.93, 244.81],46),
        ([183.61, 11.88, 227.8],[191.59, 16.86, 247.14],43),
    ],
    'HZ-DS-LINK':[
        ([204, 8, 198],[203, 19.5, 280],45),
        ([204, 3.24, 46.41],[202.69, 6.19, 23.89],49),
    ],
    'HZ-SG':[
        ([0, 8.8, 424],[0, 13, 482],61),
        ([0, 4.45, 428],[0, 3.54, 491.3],43),
        ([0, 5, 421],[44, 29, 465],43),
        ([0, 3.44, 426.23],[0, 2.54, 456.4],27),
        ([0, 5.13, 426.2],[0, 3.48, 471.27],38.88),
        ([0.0, 4.284, 425.98],[-0.77, 10.219, 469.36],52),
        ([20.317, 2.075, 422.626],[15.108, 2.644, 425.527],54),
        ([-21.126, 4.502, 422.311],[-14.71, 5.622, 412.762],52),
        ([24.57, 1.466, 442.034],[20.658, 1.675, 439.402],41),
        ([23.892, 2.466, 430.193],[12.448, 7.811, 442.536],48),
    ],
    'HZ-S2':[
        ([102.9, 1.65, 450.74],[105.30000000000001, 3.73, 477.74],53),
    ],
    'D10':[
        ([176.86, 7.348, -321.116],[195.15, 2.089, -338.34],60),
    ],
    'D12':[
        ([108.88, 5.92, -375.293],[101.72, 6.189, -371.66],48),
        ([175.661, 7.115, -366.146],[195.15, 2.153, -347.8],60),
    ],
    'A2':[
        ([210.42, 6.31, -320.61],[195.71, 3.22, -340.32],54),
        ([227.82, 25.88, -320.4],[236.45, 29.3, -363.38],66),
    ],
    'A3':[
        ([203.133, 4.474, -366.63],[193.88, 6.83, -353.04],59),
    ],
    'A5':[
        ([242.23, 3.399, -343.53],[223.201, 4.034, -342.97],48),
    ],
    'HZ-DN-LINK':[
        ([102, 12.5, -384],[102, 6.2, -338],55),
        ([139.39, 3.866, -342.461],[194.006, 1.868, -340.869],61),
    ],
}


def _catalog(t,manifest,campus):
    byid={b['id']:b for b in campus['items']}
    expected={PREFIX+suffix:id for id,group in GROUPS.items()for suffix in group}
    poses={}
    for row in manifest['entries']:
        code=row.get('code','')
        if not code.startswith(PREFIX):continue
        assert expected.get(code)==row['id'] and code not in poses,code
        b=byid[row['id']]
        q=[v for v in b['near'] if len(v)>3 and (v[3]or{}).get('code')==code]
        assert len(q)==1 and q[0][0]==row['title'],code
        assert np.allclose(q[0][1:3],[row['target'],row['eye']]),code
        assert abs(q[0][3]['fov']-row['fov'])<.0001,code
        assert any(title==row['title']and text for title,text in b['fieldNotes']),code
        assert row['url'] in {campus['sources'][k]['url']for k in b['sourceIds']},code
        poses[code]=(row['target'],row['eye'],row['fov'])
    assert set(poses)==set(expected),set(expected)-set(poses)
    for id,views in OLD.items():
        for j,(target,eye,fov) in enumerate(views):
            q=[a for a in byid[id]['near']if np.allclose(a[1:3],[target,eye])]
            assert q and any(abs(((a[3]or{}).get('fov',43) if len(a)>3 else 43)-fov)<.002 for a in q),(id,j)
            poses[f'{id} {j}']=(target,eye,fov)
    for name in campus['names']:
        for _,code,*_ in name.get('doors',[]):
            if code.startswith(PREFIX):assert expected[code]==name['id']
    rays=camera_boxes(t,poses)
    return dict(newViews=len(expected),retainedViews=len(poses)-len(expected),nearFieldRays=rays)


def _forecourt(t):
    face=block(t,107.9,345.,166.3,391.3)
    steps=hits(face[face[:,:,1].max(1)<1.22],[(133.991+i*.313,360.73)for i in range(6)])
    assert np.allclose(steps,.213+np.arange(1,7)*.151,atol=.001),steps
    aisle=walk(face,[(x,374.87)for x in np.linspace(108.,166.,641)],.371,.043,.145)
    upper=face[face[:,:,1].min(1)>1.2].copy()
    upper[:,:,1]*=-1
    head=-hits(upper,[(x,374.87)for x in np.linspace(134.,158.,119)])
    assert np.isfinite(head).all() and head.min()>4.19
    beds=hits(face[face[:,:,1].max(1)<.81],[(x,z)for x,z in
        ((112.15,365.83),(112.172,383.077),(116.,382.587))])
    assert np.allclose(beds,.72,atol=.001),beds
    return dict(aisle=aisle,risers=steps.round(3).tolist(),seatTops=beds.round(3).tolist(),
                minClearance=round(float(head.min()-aisle['max']),4))


def _southgate(t):
    q=block(t,94.8,414.61,111.,488.68,-.36,5.)
    lanes=[walk(q,[(x,z)for z in np.linspace(414.77,488.49,739)],1.644,.084,.144)
           for x in (99.85,105.95)]
    footways=[walk(q,[(x,z)for z in np.linspace(414.85,488.42,612)],1.794,.06,.256)
              for x in (96.421,109.282)]
    seat=hits(q,[(102.93,448.789),(100.,458.62),(105.63,458.62)])
    assert np.allclose(seat,[4.165,1.569,1.569],atol=.003),seat
    piles=[]
    for x in (97.708,108.092):
        z=near(q,2,x,.423,452.,469.)
        assert np.allclose(z,[453.5,454.538,466.909,467.947],atol=.002),z
        piles.append(z.round(3).tolist())
    rails=[]
    for x in (95.399,110.401):
        # Count independently separated supports at ankle level.
        z=near(q,2,x,1.869,442.01,469.681)
        assert len(z)==24,(x,z)
        rails.append(len(z)//2)
    return dict(lanes=lanes,walks=footways,abutmentRows=piles,flatDeckPostPairs=rails)


def _reach(g,t):
    q=block(t,113.,251.86,268.,297.18,-.19,2.)
    water=g.region((115,260,267,284),-.08,.16,[g.static],'gardenwater')
    a,b,c=water.transpose(1,0,2)
    surface=float(abs(np.cross(b-a,c-a)[:,1]).sum()*.5)
    assert 1300.<surface<1400.,surface
    transect=hits(water,[(x,272.377)for x in np.linspace(122.7,259.4,295)])
    assert np.allclose(transect,.021,atol=.001),transect.min()
    paths=[walk(q,[(x,z)for z in np.linspace(254.92,289.64,677)],.786,.051,.149)
           for x in (246.035,246.86,247.685)]
    points=[(246.86,z)for z in (265.234,272.235,279.236)]
    heights=hits(q,points)
    assert np.allclose(heights,[.213,.645,.213],atol=.004),heights
    planes=near(q,1,246.817,272.37,-.011,.76)
    assert len(planes)==3 and planes[0]<.025 and planes[1]-planes[0]>.39,planes
    entries=[walk(q,[(x,z)for z in np.linspace(288.472,296.652,133)],.285,.059,.172)
             for x in (178.30,208.666,213.085)]

    # Lower glass, visible ground lettering and two additional eastern
    # entrance aprons. Include the vegetation instances excluded by block().
    text=g.region((194,282.,243,292.45),.2249,.2251,[g.static])
    ink=text[(abs(text[:,:,1]-.225)<.00005).all(1)]
    m=ink.mean(1)
    for cx in (203.415,234.06):
        for base in (283.657,291.328):
            for k in range(4):
                x=cx+(1.5-k)*2.093
                assert ((abs(m[:,0]-x)<.63)&(abs(m[:,2]-base)<.617)).sum()>=10
    assert np.max(abs(hits(text,ink.mean(1)[:,[0,2]])-.225))<.0001
    rectangle=sh.box
    protected=[rectangle(239.386,292.513,241.341,296.5),rectangle(249.131,292.513,253.444,296.528)]
    distance=99.
    for key in ('Privet','Lab shore | low bed','Braced sapling'):
        node=g.names[key]
        attrs=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
        p=g.placements(key)
        scales=array(g.d,g.data,attrs['SCALE'])[:,0]if 'SCALE'in attrs else np.ones(len(p))
        for (x,y,z),scale in zip(p,scales):
            if 237.<x<256. and 291.5<z<298.:
                r=scale*{'Privet':.583,'Lab shore | low bed':.824,'Braced sapling':.887}[key]
                separation=min(b.distance(Point(x,z))for b in protected)-r
                assert separation>.001,(key,x,z,scale,separation)
                distance=min(float(separation),distance)
    east=[]
    for x in (239.749,240.363,240.994,250.33,251.21,252.098):
        points=[(x,z) for z in np.linspace(289.021,296.5,535)]
        f=q[q[:,:,1].max(1)<.625]
        h=hits(f,points)
        assert h.min()>.169 and abs(np.diff(h)).max()<.107,(x,h.min(),abs(np.diff(h)).max())
        if x<243:
            assert abs(h[-1]-.438)<.002,(x,h[-1])
        east.append(len(h))
    assert len(g.placements('Lab shore | willow'))==3
    return dict(waterArea=round(surface,2),waterSamples=len(transect),
                letteringFaces=len(ink),eastSteps=sum(east),plantingMargin=round(distance,4),
                channels=paths,deckHeights=heights.round(4).tolist(),entrances=entries)


def _southwalk(t):
    q=block(t,109.19,305.,268.,443.,-.23,4.)
    turn=walk(q,[(x,428.79)for x in np.linspace(110.67,251.55,1201)],1.781,.059,.188)
    east=walk(q,[(263.24,z)for z in np.linspace(306.09,412.71,989)],.279,.052,.188)
    west=walk(q,[(119.748,z)for z in np.linspace(306.21,409.733,758)],.301,.093,.178)
    connection=walk(q,[(x,340.669)for x in np.linspace(252.39,266.743,221)],.305,.06,.146)
    opened=[]
    for z in (393.26,395.22,397.18):
        # Section through three adjacent projecting lights in the west wall.
        layers=near(t,0,11.075,z,132.192,132.916)
        assert len(layers)>=2 and layers.min()<132.68,layers
        opened.append(round(float(layers.min()),4))
    return dict(bridgeRamp=turn,eastWalk=east,westWalk=west,
                eastLink=connection,westAwningGlass=opened)


def _faculty(g,t):
    # Three strips pass between the seats, from the original crossing
    # to the base of the preserved doorway. The low cap and wooden boards
    # should occupy different heights at the two ends of each seat.
    q=block(t,195.,-363.,243.1,-333.,-.15,2.)
    paths=[walk(q,[(x,z)for x in np.linspace(196.64,242.018,557)],.294,.066,.149)
           for z in (-344.203,-343.50,-342.79)]
    stone,wood=[],[]
    for a,b in (((210.24,-340.301),(212.411,-340.301)),
                ((216.01,-345.779),(216.01,-347.817)),
                ((221.74,-341.158),(221.74,-339.348))):
        stone.append(float(hits(q,[a])[0]))
        # The rays bracket the grooves, so at least one should hit timber.
        x,z=b
        wood.append(float(hits(q,[(x+dx,z+dx)for dx in (-.033,0,.033)]).max()))
    assert np.allclose(stone,.6305,atol=.015) and np.allclose(wood,.69,atol=.002),(stone,wood)
    lane=g.region((198.,-361.26,231.,-346.4),.131,.147,[g.static],'Site | road')
    road=walk(lane,[(x,-354.57)for x in np.linspace(198.146,218.155,219)],.158,.002,.14)
    # Keep the old entrance sill and upper glass. Both lie east of the walk.
    top=hits(q[q[:,:,1].max(1)<.36],[(242.112,-343.472)])
    assert np.isfinite(top).all() and top[0]>.228,top
    # Check both changed trunk/crown pairs and the two that must remain
    # in place. Measure from the actual projected asphalt and trunk mesh.
    def node_attrs(k):
        return g.d['nodes'][k]['extensions']['EXT_mesh_gpu_instancing']['attributes']
    def translations(k):
        return array(g.d,g.data,node_attrs(k)['TRANSLATION'])
    trunk=translations(3)
    crown=translations(4)
    scales=array(g.d,g.data,node_attrs(3)['SCALE'])
    vertices=np.concatenate([p for _,p,_ in g.parts([g.d['nodes'][3]])])
    radius=float(np.linalg.norm(vertices[:,[0,2]],axis=1).max())
    footprint=sh.union_all(sh.polygons(lane[:,:,[0,2]]))
    before=np.array([(198.4735,-347.692),(211.9347,-347.6057),(224.38,-350.88),(236.91,-349.72)])
    after=trunk[943:947][:,[0,2]]
    changed=np.flatnonzero(np.linalg.norm(before-after,axis=1)>.001)+943
    assert list(changed)==[943,945],changed
    assert np.allclose(trunk[[944,946],1],[3.5201974,2.9074922],atol=.0001)
    assert np.allclose(crown[[659,661],1],[7.5263,6.2518],atol=.0002)
    pairs=[]
    for j,p in enumerate(after):
        index=943+j
        r=float(scales[index,0])*radius
        d0=Point(before[j]).distance(footprint)
        d1=Point(p).distance(footprint)
        assert np.linalg.norm(crown[658+j,[0,2]]-p)<.001,(index,p)
        assert (d0<r)==(index in changed) and d1>r+.139,(index,d0,d1)
        pairs.append(dict(index=index,radius=round(r,4),before=round(d0,4),after=round(d1,4),
                          shift=round(float(np.linalg.norm(p-before[j])),4)))
    return dict(approaches=paths,stone=stone,timber=wood,drive=road,treeOffsets=pairs)


def run():
    if not __debug__:raise RuntimeError('This audit needs Python assertions enabled.')
    g=Scene('hangzhou')
    pack=read(ROOT/'evidence/site-built-hangzhou.json')
    campus=read(ROOT/'src/assets/campuses.json')['campuses']['hangzhou']
    assert g.sha==pack['model']['sha256']==campus['assets']['lite']['sha256']
    t=g.region((-36.,17.,385.,543.),-.41,148.)
    local=g.region((94.76,253.081,268.52,489.),-.291,26.1,[g.static])
    north=g.region((100.,-388.,258.,-295.),-.41,52.)
    area=g.region((198.01,-361.185,242.618,-335.76),-.22,4.85,[g.static])
    return dict(sha256=g.sha,catalog=_catalog(np.concatenate([t,north]),pack,campus),
                staticFacesChecked=distinct(local)+distinct(area),facultyGarden=_faculty(g,north),
                forecourt=_forecourt(t),southGate=_southgate(t),waterGarden=_reach(g,t),
                waterside=_southwalk(t))


if __name__=='__main__':
    result=run()
    (ROOT/'qa').mkdir(exist_ok=True)
    (ROOT/'qa/ground-hz-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('hangzhou',result['sha256'],result['catalog'])
