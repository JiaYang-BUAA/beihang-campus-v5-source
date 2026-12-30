"""Resolve old square lamp proxies and move complete instances to the verge.

The early lamp proxies are two boxes in otherwise unrelated meshes. Their
replacement standards already exist on the sidewalks. Only remove pairs
whose full corner coordinates still match the known boxes over asphalt.
"""
import numpy as np

# shaft and head material, shaft height and half width, horizontal station,
# lamp head offset / height / half sizes and individual affected stations.
LEGACY = {
    'xueyuan': (4, 15, 6.4, .07, .45, 6.4, (.6,.075,.25),
                [(69.6,-348.+57.6*i) for i in range(16)]),
    'shahe': (12, 3, 6., .065, 0., 6.1, (.375,.1,.175),
              [(x,45.05) for x in (-41.65,29.75,181.05)]),
    'hangzhou': (7, 6, 7.6, .06, .65, 7.55, (.8,.075,.2),
                 [(96.,z) for z in np.linspace(-216.3503,229.2028,14)]),
}


def retire(s):
    post,light,h,r,dx,y,head,stations=LEGACY[s.key]
    counts=np.zeros((2,len(stations)),dtype=int)
    def select(mat,t,lo,hi,mid):
        k=int(mat==light)
        selected=np.zeros(len(t),dtype=bool)
        subset=np.flatnonzero((hi[:,1]<=max(h,y+head[1])+.002)&
                             (lo[:,1]>=(-.002 if not k else y-head[1]-.002)))
        if not len(subset):return
        for j,(x,z) in enumerate(stations):
            center=(x+dx,y,z) if k else (x,h*.5,z)
            size=head if k else (r,h*.5,r)
            ids=subset[(abs(mid[subset,0]-center[0])<size[0]+.002)&
                       (abs(mid[subset,2]-z)<size[2]+.002)]
            if not len(ids):continue
            match=np.max(abs(abs(t[ids]-center)-size),axis=(1,2))<.001
            selected[ids[match]]=True
            counts[k,j]+=int(match.sum())
        return selected
    s.edit({post,light},select,'Road clearance | obsolete square lamp and head in traffic lane')
    if not (counts==12).all():raise ValueError((s.key,'legacy pole geometry',counts))
    if s.key=='xueyuan':
        # An earlier hall replacement removed its own pole while leaving
        # the head inside the building. Restore one-to-one pole/head pairs.
        tag='Inside lecture hall | detached legacy lamp head'
        def orphan(mat,t,lo,hi,mid):
            return np.max(abs(abs(t-[265.65,6.4,-175.2])-head),axis=(1,2))<.001
        s.edit({light},orphan,tag)
        assert sum(i['removed'] for i in s.strip if i['tag']==tag)==12
    return len(stations)


def build(s):
    retired=retire(s)
    moves=[]
    def relocate(node,idx,before,after):
        row=s.inst[node][idx] if isinstance(node,int) else s.places[node][idx]
        if not np.allclose([row[0],row[2]],before,atol=.002,rtol=0):
            raise ValueError(('fixture moved before clearance',node,idx,row))
        if isinstance(node,int):
            s.inst[node][idx,[0,2]]=after
        else:
            s.places[node][idx]=(after[0],row[1],after[1],*row[3:])
            # Keep the original layout inventory in sync with the moved post.
            for i,(x,z) in enumerate(s.lamps):
                if abs(x-before[0])+abs(z-before[1])<.005:
                    s.lamps[i]=after
                    old=next(v for v in s.notes if 'standardLampPositions' in v)
                    old['standardLampPositions'][i]=[round(q,2) for q in after]
                    break
        moves.append(dict(node=node,index=idx,previous=before,position=after))
    if s.key=='xueyuan':
        for i,z in ((5,82.8),(6,192.)):
            relocate(2,i,(256.8,z),(253.21,z))
    elif s.key=='shahe':
        # A later north-south path cut through this east-west roadside row.
        relocate('Street standard',176,(338.387,-216.62),(343.128,-216.62))
        # One sapling has a separately instanced crown. Keep its pair together.
        for node,i in ((8,82),(9,326)):
            relocate(node,i,(340.,-149.1),(342.25,-154.57))
    s.notes.append(dict(section='Street lamp clearance',removedProxyPairs=retired,relocations=moves))
