"""The two tall ends and four inflected front walls of Dayuncun's north row."""

import numpy as np
from observed_village import Block
from ground_life4 import _shelf
from sitekit import ROOT, read, Geometry
from walk_life import replace_detail, views
from sight_life import refs

FILE='evidence/sight-life3.json'
DATA=read(ROOT/FILE)
GLASS=('pane:#456d72','pane:#4c7377','pane:#375f6b','pane:#406670')
FRAME='#dce1db'
SIDE='#8f9b9a'
STONE='#b9bcb4'
SCREEN_COUNTS=((4,3),(2,2),(2,2),(2,2),(2,2),(3,4))


def _retire(s):
    counts=[0]*6
    def cut(m,v,a,b,c):
        mask=np.zeros(len(v),dtype=bool)
        for i in range(1,7):
            B=Block(i)
            ids=np.flatnonzero((abs(a[:,0]-B.x)<36.)&(abs(a[:,2]-B.z)<36.)&
                               (a[:,1]>.1)&(b[:,1]<B.h+.101))
            u,d=B.local(v[ids])
            # The return wings have a second set of (hidden) windows facing
            # back at the main block. Preserve those until the joint is closed.
            depth=np.rint((d.min(1)-8.)*1000)
            select=((d.min(1)>8.03)&(d.max(1)<9.08)&(np.abs(u).max(1)<B.w/2+.35)&
                    (np.ptp(u,1)<3)&np.isin(depth,(40,80,82,90,118,119,150,950,1060)))
            mask[ids[select]]=True
            counts[i-1]+=int(select.sum())
        return mask
    prev=len(s.strip)
    s.edit({59},cut,'Dayuncun | north row, former panes intersecting the projecting screens')
    n=sum(row['removed'] for row in s.strip[prev:])
    assert counts==[5338,3250,1736,1666,2770,5194] and n==sum(counts),counts
    old=Geometry(s.key)
    for i in range(1,7):
        B=Block(i)
        f=B.front(old)
        old.begin('xy-r-SS'+str(130+i))
        for u in np.arange(-B.w*.5+3,B.w*.5-1.5,6.41):
            if 2<=i<=5 and abs(u)<8:continue
            for y in np.linspace(2.18,B.h-1.72,B.k):
                f.pane(u,y-.514,8.961,.854,.623,'#a99f80')
                for dy in (-.159,.116):
                    f.pane(u,y-.514+dy,8.979,.82,.074,'#ddd7bc')
    return n+replace_detail(s.static,old,756+360+216+162+270+756)


def _light(f,u,y,d,w,side,i):
    # Asymmetric vents seen in close photos. The small opening finishes
    # directly above a shallow sill and never falls behind a projecting box.
    h=1.583
    f.pane(u,y,d+.078,w+.168,h+.175,'#b2b8b3')
    f.pane(u,y,d+.096,w+.121,h+.126,FRAME)
    f.pane(u,y,d+.116,w,h,GLASS[i%4])
    f.pane(u+w*.111*side,y,d+.145,.055,h,FRAME)
    f.pane(u+w*.306*side,y+.376,d+.144,w*.384,.046,'#c2ceca')
    if i%11==1:
        f.pane(u+w*.313*side,y-.214,d+.132,w*.321,1.071,'#29484d')
        f.fin(u+w*.133*side,y-.723,y+.321,d+.143,d+.261,'#a7b0aa')
        f.pane(u+w*.133*side,y-.214,d+.264,.039,1.062,FRAME)
    f.blade(u,y-.864,d+.018,d+.222,w+.21,SIDE)
    f.pane(u,y-.896,d+.219,w+.21,.067,STONE)


def _pairs(f,left,right,count,rows,pitch,depth,phase=0,start=0):
    span=(right-left)/count
    assert 4.86<span<8.86,span
    width=min(1.673,(span-2.103)*.5-.124)
    shift=(span+1.27)*.25
    assert shift-width/2-.1>.649 and shift+width/2+.1<span/2
    for j in range(count):
        u=left+(j+.5)*span
        for row in range(start,rows):
            y=.06+row*pitch
            for side in (-1,1):
                _light(f,u+side*shift,y+1.886,depth,width,side,phase+row*19+j*13+side)
            _shelf(f,u,y+.691,depth,False)
    return count*(rows-start)


def _main(g,b):
    f=b.front(g)
    pitch=(b.h-.06)/b.k
    f.box(0,.09,7.958,b.w-.043,.474,.328,'#727a7c')
    f.pane(0,.353,8.126,b.w-.061,.047,'#aab2ae')
    n=0
    for side in (-1,1):
        a=-b.w*.5+.309
        e=b.w*.5-.309
        if b.n in (1,6):
            if side<0:e=b.u-2.573
            else:a=b.u+2.573
        else:
            if side<0:e=-7.386
            else:a=7.386
        count=SCREEN_COUNTS[b.n-1][int(side>0)]
        n+=_pairs(f,a,e,count,b.k,pitch,8.,phase=side*7+b.n)
    if b.n in (1,6):
        f.box(b.u,.092,8.447,4.836,.507,1.153,'#abb0a8')
    elif b.n in (2,5):
        # From the shorter wing's roof up, one more pair fits beside the
        # tall central pier. The remaining sliver is a solid return.
        a,e=(-6.18,.114) if b.n==2 else (-.114,6.18)
        n+=_pairs(f,a,e,1,b.k,pitch,8.,phase=b.n,start=9)
    return n


def build(s):
    assert s.key=='xueyuan'
    n=_retire(s)
    s.static.begin('Dayuncun | six residential facades above the north court')
    screens=[_main(s.static,Block(i)) for i in range(1,7)]
    s.notes.append(dict(section='Dayuncun | paired casements, sills and cream screens',
                        source=FILE,retired=n,screenCounts=screens))
    return views(DATA,'sightlife3')


def catalog(byid,add,ref,pose):
    for i in range(1,7):
        b=byid['SS'+str(130+i)]
        refs(b,ref,'SIGHTLIFE3',DATA,['terrace','campus','detail','drill'])
        b['facade']+='朝庭院的主墙上有青灰色分格窗。两窗之间是米黄色竖向成列的设备挡板，下缘有短挑板，侧边有横条。'
        b['limits']+=DATA['limits']
        b['latestChange']='调整朝庭院的窗宽、短挑台和侧条，给竖向窗带和短翼交接处留出实墙。'
        b['geometryUpdated']=True
