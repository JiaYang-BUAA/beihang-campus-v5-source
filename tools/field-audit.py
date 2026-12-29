"""Read back the outdoor meshes, labels and sight lines from the built edition.

Heights are in model metres. These checks catch geometry regressions but do
not certify site dimensions, the present condition of a door or a safe route.
"""
import json
import runpy
import sys
import numpy as np
from sitekit import ROOT,read

_common=runpy.run_path(str(ROOT/'tools/exterior-audit.py'))
Scene=_common['Geometry']
hits=_common['hits']
path_check=_common['path_check']


def local(t,x,y,z,X,Y,Z):
    return t[(t.min(1)>[x,y,z]).all(1)&(t.max(1)<[X,Y,Z]).all(1)]


def distinct(t):
    # Look for exact triangles even when the vertices are stored with
    # different indices, in another material, or in the opposite winding.
    t=np.ascontiguousarray(t,dtype='<f4')
    v=t.view('V12').reshape(-1,3)
    keys=np.ascontiguousarray(np.sort(v,axis=1)).view('V36').ravel()
    n=len(keys)-len(np.unique(keys))
    assert n==0,('coincident faces',n)
    a,b,c=t.transpose(1,0,2).astype(float)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    assert area.min()>1.e-9,('degenerate',area.min())
    return len(t)


def xueyuan(g):
    axis=g.region((274,-350,539,-208),-.14,79,[g.static])
    n=distinct(axis)
    # Two open courts, an extended three-level return at either end, two
    # inset wings and the taller section carrying the original characters.
    roof=hits(axis,[(359,-346.01),(359,-212.48),(357.1,-311.1),
                    (357.1,-244.1),(358.7,-280.44),(335.9,-307.1),(336.3,-251.8)])
    assert np.allclose(roof[:5],[13.307,13.307,21.625,21.625,25.625],atol=.021),roof
    assert np.isfinite(roof[5:]).all() and max(roof[5:])<.38,roof
    bj=local(axis,384.99,.361,-327.41,391.36,5.07,-321.186)
    assert abs(bj[:,:,1].max()-4.905)<.025
    rim=hits(bj,[(388.19+2.87*np.cos(a),-324.30+2.87*np.sin(a))for a in np.arange(36)*np.pi/18])
    assert np.allclose(rim,.936,atol=.006),rim
    assert len(g.placements('Main Building garden standard'))==2
    assert len(g.placements('Courtyard cedar'))==6
    assert len(g.placements('Low white pavement rail'))==20
    # Both the return below the original lettering and the isolated
    # crossing at the eastern extent of the old yellow box must be supported.
    t=g.region((535.84,-300,541.76,-259),-.1,.249)
    crossing=path_check(t,[(x,-279.31)for x in np.linspace(535.87,541.73,193)],.04,.08)
    # Opaque door leaves are set back from the two wall planes. Sample below
    # the transom and to the side of the handle to catch leftover glass.
    t=g.region((501.1,-308.7,514.63,-250.4),.8,3.55)
    doors=[]
    for side in (-1,1):
        for direction,ds in [(1,[4.342]),(-1,[1.899]if side<0 else[1.931,5.42])]:
            tri=t.copy()
            tri[:,:,0]*=direction
            edge=514 if direction==1 else -502
            y=hits(tri,[(2.27,-279.6+side*(13+d))for d in ds],axis=0)
            assert np.allclose(edge-y,.085,atol=.003),(side,direction,edge-y)
            doors.extend(y)
    a=g.region((89.,-477.,125.,-417.),.5,24.)
    n+=distinct(g.region((89.,-477.,125.,-417.),.5,24.,[g.static]))
    assert not len(local(a,122.39,3.09,-440.06,122.558,3.87,-438.72))
    plaque=local(a,122.39,2.849,-456.193,122.558,3.637,-455.002)
    assert len(plaque)==82,len(plaque)
    n+=distinct(g.region((45.,25.,198.,160.),-.14,79,[g.static]))
    t=g.region((131.9,55.1,137.66,147.8),-.05,5.1)
    points=[(x,z)for x in (132.41,137.284,132.7,136.85)for z in np.linspace(55.211,147.653,187)]
    ground=hits(t[t[:,:,1].max(1)<.601],points)
    assert np.isfinite(ground).all() and ground.min()>.062 and ground.max()<.39
    # A clear path under the bridge, not just a continuous ground plane.
    upper=t[t[:,:,1].min(1)>1.4].copy()
    upper[:,:,1]*=-1
    clearance=-hits(upper,points)-ground
    assert np.isfinite(clearance).any() and clearance.min()>3.18,clearance.min()
    assert not len(t[(t[:,:,1].min(1)<1.4)&(t[:,:,1].max(1)>2.6)&
                     (t[:,:,0].min(1)<134.9)&(t[:,:,0].max(1)>131.91)&
                     (t[:,:,2].max(1)>62.)&(t[:,:,2].min(1)<70.211)])
    return dict(staticFacesChecked=n,identicalFaces=0,gateDoors=len(doors),crossing=crossing,
                beijing2Rim=len(rim),hallPlaqueFaces=len(plaque),roofHeights=roof[:5].round(3).tolist(),
                bridgeSamples=len(ground),minClearance=round(float(clearance.min()),4))


def shahe(g):
    t=g.region((78.52,181.09,107.586,264.09),.124,21.8)
    lo=t.min(1);hi=t.max(1)
    sampled=0;gaps=0
    for xs,z,Z,rail in [([95.5,96.328],234.4,235.19,235.336),
                        ([96.562,97.409],187.31,188.19,188.336)]:
        for j,y in enumerate((4.79,8.69,12.59,16.49)):
            pts=[(x,v)for x in xs for v in np.linspace(z+.038,Z-.044,9)]
            slab=t[(lo[:,1]>y-.05)&(hi[:,1]<y+.142)]
            height=hits(slab,pts)
            target=[y+.006+((.131 if j==3 else -.0065)-.006)*(v-z)/(Z-z)for _,v in pts]
            # At the roof, the horizontal edge cap covers the last few
            # centimetres of the ramp. Test the ramp itself separately.
            if j==3:
                ramp=slab[np.ptp(slab[:,:,1],axis=1)>.115]
                assert np.allclose(hits(ramp,pts),target,atol=.001)
                assert (height>=np.asarray(target)-.001).all() and max(height)<=y+.132
            else:
                assert np.allclose(height,target,atol=.001),height
            sampled+=len(height)
            if j<3:
                block=(lo[:,0]<xs[0])&(hi[:,0]>xs[0])&(lo[:,2]>rail-.065)&(hi[:,2]<rail+.067)
                block&=(lo[:,1]>y+.12)&(hi[:,1]<y+1.11)
                assert not block.any(),('railing at landing',z,y)
                gaps+=1
    panes=g.region((78.7,234.,106.51,262.),4.81,21.86,[g.static],'Site | pane')
    # Four levels of 22 + three levels of 22, two triangles per upper pane.
    w=np.ptp(panes,axis=1)
    c=panes.mean(1)
    take=(w[:,0]<.001)&(abs(w[:,1]-2.682)<.001)&(w[:,2]>1.13)&(w[:,2]<1.201)
    x=c[take,0]
    assert len(x)==308,len(x)
    assert (abs(x-78.971)<.001).sum()==176 and (abs(x-106.149)<.001).sum()==132
    lamps=g.placements('Teaching courts | framed roof light')
    assert len(lamps)==48
    for k in (lamps[lamps[:,0]<90],lamps[lamps[:,0]>90]):
        places,counts=np.unique(k[:,2],return_counts=True)
        assert len(places)==4 and min(counts)==max(counts)==6
        assert np.allclose(np.diff(np.unique(k[:,0])),2.73,atol=.001)
    edge=g.region((38.6,168.86,62.42,169.4),1.421,2.233,[g.static])
    seam=hits(edge,[(x,z) for x in (40.45,45.486,49.583,53.91,58.39,61.471)
                    for z in (169.092,169.175,169.272)])
    assert np.allclose(seam,2.1865,atol=.001),seam
    return dict(stairLandingSamples=sampled,unblockedHandrails=gaps,closedCopingSamples=len(seam),
                offsetGalleryPanes=len(x)//2,skylights=len(lamps))


def hangzhou(g):
    # Silhouette sampled inside both eaves. Check for missing strips or jumps
    # where the five folds turn from the track side onto the roof.
    hall=g.region((-184.,272.,-106.,429.),11.,32.,[g.static])
    p=[(x,z)for x in (-177.331,-162.842,-145.326,-124.681,-111.436)
       for z in np.linspace(275.51,425.10,261)]
    y=hits(hall,p).reshape(5,-1)
    assert np.isfinite(y).all() and y.min()>14. and y.max()<30.,(y.min(),y.max())
    from field_hz3 import CORNER_PATTERN
    east=187.142853
    t=g.region((183.11,209.7,188.09,246.77),4.27,11.462)
    t=t[(t[:,:,0].max(1)<188.1)&(t[:,:,0].min(1)>183.)]
    slots=[(5.898,222.313),(8.081,222.314),(10.342,222.313)]
    d=east-hits(t,slots+[(5.441,228.043),(7.51,237.44),(9.51,237.44)],axis=0)
    assert np.allclose(d,[.303,.303,.303,2.78,.609,.609],atol=.018),d
    holes=[]
    for ix,iy,size in CORNER_PATTERN:
        a=(.056+.099*size if size>1 else .108)*.5
        holes.append((10.961-.121*iy-a,214.037-.145*ix-a))
    d=east-hits(t,holes,axis=0)
    assert len(d)==27 and min(d)>.09 and max(d)<.181,d
    track=g.region((-270.,278.,-198.,433.),-.11,11.2,[g.static])
    y2=hits(track,[(-256.185,287.92),(-246.045,405.814),(-264.57,294.025)])
    assert np.allclose(y2,[.9905,.9905,.122],atol=.01),y2
    cage=local(track,-221.,.01,399.,-207.,10.56,415.)
    poles=cage[(np.ptp(cage[:,:,1],axis=1)>8)&(np.ptp(cage[:,:,0],axis=1)<.16)&
               (np.ptp(cage[:,:,2],axis=1)<.16)&(cage[:,:,1].max(1)>=8.85)]
    assert len(poles)>=160,len(poles)
    return dict(sportsRoofSamples=y.size,minRoof=round(float(y.min()),3),maxRoof=round(float(y.max()),3),
                canteenSlots=len(slots),squareOpenings=len(d),landingMats=2,sandPit=1,tallPostFaces=len(poles))


def run(key):
    g=Scene(key)
    record=read(ROOT/'evidence'/('site-built-'+key+'.json'))
    data=read(ROOT/'src/assets/campuses.json')['campuses'][key]
    assert g.sha==record['model']['sha256']==data['assets']['lite']['sha256']
    refs=data['sources']
    views={}
    for item in data['items']:
        for v in item.get('near',[]):
            code=(v[3]or{}).get('code','')if len(v)>3 else ''
            if not code.startswith('refine-obs-field'):continue
            assert code not in views and all(k in refs for k in item['sourceIds'])
            assert np.isfinite([v[1],v[2]]).all() and np.linalg.norm(np.subtract(v[1],v[2]))>1
            assert any(n[0]==v[0] and n[1] for n in item['fieldNotes'])
            views[code]=item['id']
    assert views
    links=0
    for b in data['names']:
        for name,code,*_ in b.get('doors',[]):
            if code.startswith('refine-obs-field'):
                assert views[code]==b['id']
                links+=1
    assert links
    checks={'xueyuan':xueyuan,'shahe':shahe,'hangzhou':hangzhou}[key](g)
    print(key,len(views),links,checks,flush=True)
    return dict(sha256=g.sha,newViews=len(views),viewShortcuts=links,
                placeIds=sorted(set(views.values())),checks=checks)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Requires assertions.')
    checks={k:run(k)for k in (sys.argv[1:] or ('xueyuan','shahe','hangzhou'))}
    if len(checks)==3:
        (ROOT/'qa').mkdir(exist_ok=True)
        (ROOT/'qa/field-audit.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
