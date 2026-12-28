"""Read back the finished triangles and the 23 additional exterior views.

The wall fit is a model-to-source reprojection check, not a field measurement.
The floor tests sample the rendered surface without implying current access.
"""
import runpy
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from sitekit import ROOT, read, write, array, glb_parts

def unpack(c):
    return glb_parts((ROOT/f'src/assets/models/{c}-site.glb.gz').read_bytes())

def local(d,b,box):
    L,H=np.asarray(box)
    for n in d['nodes']:
        if 'mesh'not in n or 'EXT_mesh_gpu_instancing'in n.get('extensions',{}):continue
        assert not any(t in n for t in ('matrix','translation','scale','rotation'))
        for p in d['meshes'][n['mesh']]['primitives']:
            mat=d['materials'][p['material']]['name']
            v=array(d,b,p['attributes']['POSITION'])
            if (v.max(0)<L).any()or(v.min(0)>H).any():continue
            ix=array(d,b,p['indices']).reshape(-1,3)
            keep=np.ones(len(ix),bool)
            for k in range(3):
                keep&=~(v[:,k]<L[k])[ix].all(1)&~(v[:,k]>H[k])[ix].all(1)
            if keep.any():yield mat,v[ix[keep]].astype(float)

def images(eyes,record):
    for cam,principal,label in zip(record['cameras'],[[725.,425.],[960.,540.]],['panorama','commons']):
        origin=cam[:3]
        M=(eyes-origin)@Rotation.from_euler('xyz',cam[3:6],degrees=True).as_matrix().T
        u=(M[:,:2]*[-cam[6],cam[6]]/M[:,2:])+principal
        m=np.array(record[label],float)
        ok=np.isfinite(m).all(1)&np.array([t in ('window-top','window-bottom')for t in record['keys']])
        yield label,u[ok],m[ok]

def portal(d,b):
    region=list(local(d,b,[[264.8,-.04,-13.11],[333.9,24.0,-5.005]]))
    glass=np.concatenate([t for name,t in region if name=='Site | pane'])
    # Recover all long and short panes. A single curtain plane would fail
    # both the count and the required set-back relative to the wing piers.
    P=np.round(glass,4)
    P=P[(np.abs(P[:,:,2]+12.300)<.0004).all(1)]
    assert len(P)==48,len(P)
    boundaries=[]
    for h in [15.,1.5]:
        v=P[abs(np.ptp(P[:,:,1],axis=1)-h)<.07]
        assert len(v)==24
        l,h0,r,h1=(v[:,:,0].min(1),v[:,:,1].min(1),v[:,:,0].max(1),v[:,:,1].max(1))
        hits=np.unique(np.round(np.c_[(l+r)/2-299.4,h0,h1],4),axis=0)
        assert len(hits)==12
        boundaries.append(hits)
    assert np.allclose(boundaries[0][:,0],boundaries[1][:,0],atol=.001)
    raw=read(ROOT/'evidence/observed-air.json')['cameraFit']
    desired=np.array(raw['locations'],float)
    for i,t in enumerate(raw['keys']):
        if t not in ('window-top','window-bottom'):continue
        vi=np.argmin(np.abs(boundaries[0][:,0]-desired[i,0]))
        u,y,Y=boundaries[0][vi]
        assert abs(u-desired[i,0])<.1
        desired[i]=[u,Y if t=='window-top' else y,-.300]
    errors={}
    for label,proj,ref in images(desired,raw):
        err=np.linalg.norm(proj-ref,axis=1)
        # The 2016 picture crops the two outer ends. There are exactly
        # 11 measured endpoints in that frame and all 24 in the panorama.
        assert len(err)=={'panorama':24,'commons':11}[label] and np.max(err)<10.,(label,len(err),err)
        errors[label]={'samples':len(err),'rmsPx':round(np.mean(err**2)**.5,3),'maxPx':round(max(err),3)}
    ground=np.concatenate([t for _,t in region])
    projected=runpy.run_path(str(ROOT/'tools/walkability-check.py'))['projected_floor']
    # Compare the estimated elevations with finished top faces, including
    # the junction with the plaza, both hairpin turns and the door landing.
    def heights(u,dist):
        x,z=np.broadcast_arrays(np.asarray(u)+299.4,np.asarray(dist)-12.)
        return projected(ground,np.c_[x.ravel(),z.ravel()],-.15,3.09)
    flight=heights(1.571,[1.54,*(2.650+i*.381+.873 for i in range(8)),6.611])
    assert np.allclose(flight,[1.662,*(1.662-i*.179 for i in range(8)),.23],atol=.003),flight
    scores={}
    for side in [-1,1]:
        us=np.linspace(10.093,22.621,203)
        a=heights(us*side,2.108);b0=heights(us*side,4.622)
        c=heights(23.551*side,np.linspace(2.21,4.58,47))
        entry=heights(np.linspace(0,10.081,90)*side,2.172)
        assert np.allclose(c,.946,atol=.003)and np.allclose(entry,1.662,atol=.003)
        merged=np.r_[b0,c[::-1],a[::-1],entry[::-1]]
        assert abs(merged[0]-.23)<.003 and abs(merged[-1]-1.662)<.003
        assert np.min(np.diff(merged))>-.001 and np.max(np.abs(np.diff(merged)))<.005
        scores['west'if side<0 else'east']={'samples':len(merged),'low':round(float(min(merged)),4),'high':round(float(max(merged)),4)}
    return dict(longAndShortWindowPairs=12,reprojection=errors,risers=8,surfaceY=flight.round(4).tolist(),ramps=scores)

def compare():
    data=read(ROOT/'src/assets/campuses.json')['campuses']
    plan=read(ROOT/'evidence/plan.json')
    found=Counter();shortcutCount=0;models={}
    for c,v in data.items():
        catalog={b['id']:b for b in v['items']}
        labels={n['key']:n for n in v['names']}
        assert plan[c]['names']==v['names']
        for row in v['items']:
            for name,t,e,*a in row.get('near') or []:
                code=a[0].get('code','') if a and a[0] else ''
                group=next((g for g in ['air','library','residences','gates']if code.startswith('refine-obs-'+g+'-')),None)
                if not group:continue
                assert any(r[0]==name for r in row['fieldNotes'])
                assert row['id']in labels and np.linalg.norm(np.subtract(t,e))>1.
                found[group]+=1
                shortcutCount+=int(any(k[1]==code for k in labels[row['id']].get('doors',[])))
        if c=='shahe':
            for k,x in [('SH-S2',206.55),('SH-N2',208.25)]:
                b=catalog[k]
                assert abs(b['target'][0]-x)<.001
                assert b['bounds'][0]<x<b['bounds'][2]
                assert abs(labels[k]['at'][0]-x)<.04,(k,labels[k])
            assert all('北沙沟'not in str(catalog[i])for i in ['SH-N1','SH-S2','SH-E1','SH-E2','SH-W1'])
        models[c]=v['assets']['lite']['sha256']
    assert found==dict(air=5,library=6,gates=6,residences=6)and shortcutCount==19,(found,shortcutCount)
    d,b,geometry=unpack('xueyuan')
    assert geometry==models['xueyuan']
    report={'models':models,'newViews':found,'directChoices':shortcutCount,'museum':portal(d,b),
            'scope':'航博南立面用拟合过的两张照片复查窗洞。台阶和坡道仅核对导出的三角面，不代表现场通行条件。','pass':True}
    write(ROOT/'qa/observed/approaches.json',report)
    print('Checked',sum(found.values()),'views,',shortcutCount,'direct choices,',report['museum']['reprojection'],flush=True)
if __name__=='__main__':compare()
