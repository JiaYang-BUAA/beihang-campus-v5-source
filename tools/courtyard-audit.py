"""Independent section and footprint checks on the serialized V5 scenes."""
import json,runpy
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, Point
from sitekit import ROOT, read, write
src=ROOT/'tools'
helpers=runpy.run_path(str(src/'arrival-detail-audit.py'))
unpack,local=helpers['unpack'],helpers['local']
floor=runpy.run_path(str(src/'walkability-check.py'))['projected_floor']

def surfaces(doc,buf,corner,other):
    return np.concatenate([tri for name,tri in local(doc,buf,[corner,other])])

def measured(x,y,tol=.003):
    assert np.all(np.isfinite(x)) and np.allclose(x,y,atol=tol,rtol=0),(x,y)

def top(f,x,z,ymin=-.12,ymax=8.9):
    x,z=np.broadcast_arrays(x,z)
    return floor(f,np.stack((x.ravel(),z.ravel()),axis=1),ymin,ymax)

def inclines(doc,buf,items):
    f=surfaces(doc,buf,[32.9,-.11,218],[37.6,2.38,277])
    result={}
    for id,z0,sign,width,final in [('JK202',280.095,-1,9.97,264.19),('JK203',215.715,1,10.35,231.69)]:
        start=z0+sign*width*1.365/2
        toe=z0+sign*15.06
        length=abs(toe-start)
        dist=np.linspace(.022,abs(final-start)-.012,253)
        zs=start+sign*dist
        expected=.686-(.686-.2035)*np.clip((dist-.273)/(length-.554),0,1)
        for x in (34.511,35.098,35.651):
            got=top(f,x,zs,-.16,.8);measured(got,expected)
        # Rotate the two vertical skirts into the XY plane and check
        # a grid of actual, non-edge points rather than bounding boxes.
        n=0
        for x in (34.145,36.075):
            wall=f[(abs(f[:,:,0]-x)<.0002).all(1)]
            assert len(wall)>0,id
            wall=wall[:,:,[2,0,1]]
            u=np.linspace(.024,length-.03,153)
            z=start+sign*u
            height=.686-(.686-.2035)*np.clip((u-.273)/(length-.554),0,1)
            for y in (-.04,.052,.13,height-.09):
                measured(top(wall,z,y,33.,37.),x)
                n+=len(u)
        result[id]=dict(along=3*len(zs),sideSamples=n,top=float(got[0]),foot=float(got[-1]),
                        lowestSide=-.04,maximumError=round(float(np.max(abs(got-expected))),6))
    return result

def forum(doc,buf):
    f=surfaces(doc,buf,[-17.,-.5,-221.],[17.,8.,-172.])
    xx,zz=np.meshgrid(np.linspace(-9.9,9.9,9),np.linspace(-188.1,-178.,7))
    low=top(f,xx,zz,-.5,6.26)
    # The preserved lower floor is not the upper deck.
    measured(low,1.19,.04)
    high=top(f,[-13.88,13.88,8.09,-8.4],[-183.9,-185.4,-193.73,-193.75],5.,6.26)
    measured(high,6.22,.03)
    pitch=(219.8-195.855-2.1)/36
    mid=(.27+6.22)/2
    heights=[]
    for toe in (-219.8,-219.8+pitch*18+2.1):
        heights.extend(toe+pitch*(np.arange(18)+.545))
    steps=np.linspace(.27,6.22,37)[1:]
    for x in (-6.27,7.54):measured(top(f,x,heights,-.01,6.256),steps,.015)
    landing=top(f,-5.72,-219.8+18*pitch+np.linspace(.08,2.,14),-.04,6.26)
    measured(landing,mid,.015)
    centre=top(f,-.56,heights,-.01,6.256)
    measured(centre,np.repeat(steps[2::3],3),.02)
    return dict(openingSamples=len(low),low=float(np.median(low)),upper=float(np.median(high)),
                rest=float(np.median(landing)),flights=[18,18],centralSteps=12)

def north_yard(doc,buf,item):
    f=surfaces(doc,buf,[-80,-.1,-460],[8.,9.,-424])
    footprints=[Polygon(r['shell']) for r in item['foot']]
    widths=[p.bounds[2]-p.bounds[0]for p in footprints]
    measured(widths,[27.4,15.87])
    measured(sum(p.area for p in footprints),item['area'],.02)
    p=np.linspace(-21.13,-17.65,17)
    gap=top(f,p,-428.55,-.2,2.49)
    jamb=top(f,[-22.38,-16.51],-428.55,-.2,2.49)
    measured(gap,.152,.01);measured(jamb,2.36,.02)
    # Sweep the paved gap through its change in elevation. The narrow
    # drainage cuts are outside this strip.
    track=top(f,-19.45,np.linspace(-451,-425.08,123),-.25,1.11)
    assert track.min()>.122 and track.max()<.168, (track.min(),track.max())
    cap=top(f,[-44.3,-7.5],[-448.5,-443.3],0.,8.6)
    measured(cap,[6.285,5.244],.012)
    return dict(widths=widths,gapSamples=len(gap),walkSamples=len(track),roofTops=cap.tolist())

def quads(doc,buf,items):
    f=surfaces(doc,buf,[-166.,-.4,-157.],[4.,32.,-75.])
    roofs={}
    for id in ['SS103','SS107','SS120','SS121']:
        shape=Polygon(items[id]['foot'][0]['shell'])
        assert shape.is_valid and shape.area>320 and len(shape.exterior.coords)>=(15 if id in ('SS103','SS107')else 5)
        a,b=shape.representative_point().coords[0]
        assert np.isfinite(top(f,a,b,2.,34.)[0]),id
        roofs[id]=[len(shape.exterior.coords)-1,round(shape.area,3)]
    az=np.arange(0,360,2)*np.pi/180+.0152
    ring=top(f,-83.18+9.095*np.cos(az),-94.67+9.095*np.sin(az),.14,.31)
    measured(ring,.241,.018)
    arms=top(f,[-83.18+11.9,-83.18-11.9,-83.18,-83.18],[-94.67,-94.67,-94.67+11.9,-94.67-11.9],.12,.32)
    measured(arms,.241,.018)
    return dict(footprints=roofs,ringSamples=len(az),arms=len(arms))

def check():
    result={'pass':False,'sites':{},'newViews':0,'shortcuts':0,
            'note':'基于导出模型的几何一致性检查。未测量实际高差、施工后的通行安排或入口用途。'}
    data=read(ROOT/'src/assets/campuses.json')['campuses']
    for c,site in data.items():
        d,b,hash=unpack(c)
        assert hash==site['assets']['lite']['sha256']
        catalog={r['id']:r for r in site['items']}
        added=[]
        doors={v[1] for n in site['names'] for v in n.get('doors',[])}
        for item in catalog.values():
            for view in item.get('near',[]):
                k=view[3].get('code','')if len(view)>3 else ''
                if k.startswith(('refine-obs-quads-','refine-obs-northyard-','refine-obs-forum-','refine-obs-ramps-')):
                    added.append(k)
                    assert np.linalg.norm(np.subtract(view[1],view[2]))>1
        assert len(added)==len(set(added))==dict(xueyuan=6,shahe=2,hangzhou=10)[c]
        result['newViews']+=len(added)
        result['shortcuts']+=len(doors.intersection(added))
        if c=='shahe':valid={'ramps':inclines(d,b,catalog)}
        elif c=='xueyuan':valid={'quads':quads(d,b,catalog)}
        else:valid={'northyard':north_yard(d,b,catalog['HZ-NG']),'forum':forum(d,b)}
        result['sites'][c]=dict(geometry=hash,added=added,verified=valid)
        print(c,json.dumps(valid,ensure_ascii=False)[:547],flush=True)
        del d,b
    assert result['newViews']==18 and result['shortcuts']==16
    result['pass']=True
    write(ROOT/'qa/observed/courtyards.json',result)
if __name__=='__main__':check()
