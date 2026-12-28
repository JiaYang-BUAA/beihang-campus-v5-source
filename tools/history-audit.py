"""Audit the centreline, roof position and material apertures using exported GLBs.

The image coordinates are recorded from the property office's 2022 front
photograph. Raw photographs are deliberately not part of the source archive.
"""
from collections import Counter
from pathlib import Path
from math import sqrt,dist
from sitekit import ROOT,read,write,glb_parts,array
import shapely as sh
import numpy as np

def inspect(name):
    doc,blob,hash0=glb_parts((ROOT/'src/assets/models'/('xueyuan-'+name+'.glb.gz')).read_bytes())
    def meshes(label,region,y=(0,25)):
        found=[]
        for node in doc['nodes']:
            if 'mesh' not in node or node.get('extensions',{}).get('EXT_mesh_gpu_instancing'):continue
            for p in doc['meshes'][node['mesh']]['primitives']:
                if doc['materials'][p['material']]['name']!=label:continue
                v=array(doc,blob,p['attributes']['POSITION'])
                f=array(doc,blob,p['indices']).reshape(-1,3)
                x,z,X,Z=region
                use=(v[:,0]>x)&(v[:,0]<X)&(v[:,1]>y[0])&(v[:,1]<y[1])&(v[:,2]>z)&(v[:,2]<Z)
                idx=f[use[f].all(1)]
                if len(idx):found.append(v[idx].astype('d'))
        assert found,label
        return np.concatenate(found)
    survey=name=='lite'
    panes=meshes('V4 | glass finishes' if survey else'Site | pane',
                 (222.,-24.9218,258.4,-24.9202) if survey else(222.08,-25.275,258.47,-25.273))
    assert len(panes)==88,(name,len(panes))
    samples=np.c_[panes.min(1)[:,:2],panes.max(1)[:,:2]].round(4)
    windows,multiplicity=np.unique(samples,axis=0,return_counts=True)
    assert len(windows)==44 and np.all(multiplicity==2)
    x0,x1=(225.,258.) if survey else(222.20,258.14)
    indexes={}
    for x,y,X,Y in windows:
        u,v=(x+X)/2,(y+Y)/2
        col=round(12*(u-x0)/(x1-x0)+.5)
        floor=round((v-2.05)/(4.091 if survey else 3.776))+1
        assert (floor,col)not in indexes
        indexes[floor,col]=(float(u),float(v))
    assert [sum(f==k for f,c in indexes) for k in range(1,6)]==[2,6,12,12,12]
    src=read(ROOT/'evidence/observed-history.json')['facadeAnalysis']
    scale=(src['imageRight']-src['imageLeft'])/(x1-x0)
    residuals=[]
    for row in src['samples']:
        x,y=indexes[row['floor'],row['column']]
        u=src['imageLeft']+(x-x0)*scale
        v=src['platform']-(y-.421)*scale
        res=round(dist((u,v),row['center']),3)
        residuals.append({'row':row['floor'],'column':row['column'],'xy':row['center'],'projection':[round(u,3),round(v,3)],'deltaPx':res})
    delta=np.array([row['deltaPx']for row in residuals])
    out=dict(geometry=hash0,bays=44,matched=len(delta),rms=round(sqrt(float(np.mean(delta**2))),3),
             median=round(float(np.median(delta)),3),maximum=round(float(delta.max()),3),points=residuals)
    if survey:return out
    # A ray directly behind the centre of each bay must hit the recessed pane.
    # Exclude frames, which are purposely separate from the outer aluminium skin.
    skin=meshes('Site | shaw',(215,-67,259,-24.74))
    front=skin[np.all(np.abs(skin[:,:,2]+25)<.0002,axis=1)]
    solid=sh.union_all(sh.polygons(front[:,:,:2]))
    assert not np.any(sh.intersects_xy(solid,*np.array(list(indexes.values())).T))
    assert sh.contains_xy(solid,240.23,7.637) and not sh.intersects_xy(solid,240.23,4.618)
    out['openings']=len(indexes)
    glass=meshes('Site | skylight',(225.,-60.,255.,-30.),(17,26)).reshape(-1,3)
    low,high=glass.min(0),glass.max(0)
    assert len(glass)==96 and np.ptp(glass[:,1])>1.831
    assert np.allclose((low+high)[::2]/2,[238.34,-42.07],atol=.002)
    out['barrel']={'lower':low.round(3).tolist(),'upper':high.round(3).tolist()}
    coords=[]
    for n in doc['nodes']:
        if 'mesh'not in n or not n.get('extensions'):continue
        if doc['materials'][doc['meshes'][n['mesh']]['primitives'][0]['material']]['name'].startswith('Street standard |'):
            tr=n['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION']
            coords.extend(array(doc,blob,tr)[:,[0,2]].astype('d').tolist())
    b=next(b for b in read(ROOT/'src/assets/campuses.json')['campuses']['xueyuan']['items']if b['id']=='G109')
    shape=sh.Polygon(b['foot'][0]['shell'])
    assert shape.is_valid and len(coords)>100
    assert not sh.contains_xy(shape,*np.array(coords).T).any()
    assert min(dist(t,(258.993,-64.2))for t in coords)<.001
    out['streetLightsOnFootprint']=0
    out['names']=sorted({a for a in b['aliases'] if a in ['艺术馆','校史馆','逸夫楼','北航校史馆']})
    assert len(out['names'])==4
    out['views']=[v[3]['code'] for v in b['near']]
    assert len(out['views'])==10
    return out

if __name__=='__main__':
    a,b=inspect('lite'),inspect('site')
    assert a['matched']==b['matched']==41 and b['rms']<a['rms'] and b['maximum']<4.5,(a['rms'],b['rms'],b['maximum'])
    record=dict(original=a,updated=b,reference='evidence/observed-history.json',widthPx=930,
                scope='单张正面实景照用于校正与复查。对齐南立面两端及台阶平台线，按等比正面投影比较方窗中心。该误差不代表现场尺寸或背面精度。',passed=True)
    write(ROOT/'qa/observed/history.json',record)
    print(a['matched'],'front window centres, RMS',a['rms'],'->',b['rms'],'px, 44 open bays and roof geometry verified')
