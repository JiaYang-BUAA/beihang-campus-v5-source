"""Street entrances of teaching buildings 3, 4 and 5 at Shahe.

The east doors were reported by a campus user. Their locations along the
facades and dimensions are interpretations of the three recessed window
bays in the inherited model, not points measured at the site. No official
signage or current opening status can be inferred from this reconstruction.
"""
import numpy as np
from entry_sh import _Front, _doors

# Facade x, slot limits along z, depth of door in the recess, top tread run.
# The sidewalk at building 3 is narrower than at 4 and 5.
EAST = {
    3:(149.67,142.96,155.27,.549,.701),
    4:(148.57,209.76,221.40,.428,1.073),
    5:(148.58,274.54,285.79,.451,1.027)
}
CODES={f'JK20{n+1}':f'refine-obs-sightsh-east-j{n}' for n in EAST}


class _East(_Front):
    def p(self,u,y,d):
        return self.x+d,y,self.z-u


def _open(s,wall,centre,n):
    # Take out the four centre panes and the projecting centre mullion.
    # Split the full-length plinth, sill, trim and ledge into two returns.
    count=np.zeros(6,dtype=int)
    def remove(mat,t,l,h,c):
        keep=(l[:,0]>wall-.87)&(h[:,0]<wall+.31)&(l[:,2]>centre-6.17)&(h[:,2]<centre+6.17)
        if not keep.any():return
        u=t[keep]-[wall,0,centre]
        z=np.abs(u[:,:,2]).max(1)
        if mat==54:
            take=(z<3.02)&(abs(u[:,:,0]+.772)<.001).all(1)&(u[:,:,1].max(1)<4.35)
            count[0]+=take.sum()
        else:
            y=u[:,:,1]
            take=(z<.083)&(np.abs(abs(u[:,:,0]+.165)-.148)<.001).all(1)&(abs(abs(y-10.525)-9.865)<.001).all(1)
            count[1]+=take.sum()
            for j,(a,b,dx,w) in enumerate(((.158,.618,-.282,.58),(.627,.748,-.54,.32),
                                             (.744,.826,-.1865,.0465),
                                             (.5885,.7555,-.447,.3935)),2):
                cut=(abs(abs(y-(a+b)*.5)-(b-a)*.5)<.001).all(1)&(z>5.4)
                cut&=(abs(abs(u[:,:,0]-dx)-w)<.001).all(1)
                count[j]+=cut.sum()
                take|=cut
        keep[keep]=take
        return keep
    s.edit({53,54},remove,'Teaching J%d | east slot, lower glass and sill'%n)
    assert count.tolist()==[8,12,12,12,12,12],(n,count)
    return count.tolist()


def build(s):
    if s.key!='shahe':return
    g=s.static
    for n,(x,a,b,recess,run) in EAST.items():
        z=(a+b)*.5
        removed=_open(s,x,z,n)
        g.begin('Teaching J%d | recessed east entrance'%n)
        f=_East(g,x-recess,z)
        half=(b-a-.348)*.25
        for front,depth,bottom,top,inset,col in (
              (.298,1.16,.158,.618,0.,'#9e9586'),(-.22,.64,.627,.748,.145,'#696563'),
              (-.14,.093,.744,.826,.130,'#5b5d5a'),(-.0535,.787,.5885,.7555,.125,'#928f87')):
            end=(b-a)*.5-inset
            for sign in (-1,1):
                f.box(sign*(end+half)*.5,(bottom+top)*.5,recess+front-depth*.5,
                      end-half,top-bottom,depth,col)
        # Retain the window grid above the new head, including its original cap.
        f.box(0.,(20.39+4.205)*.5,recess-.165,.161,20.39-4.205,.296,'#677378')
        floor=.655
        clear=2*half-.296
        _doors(f,clear,side=(clear-3.94)/2,height=3.986,base=floor)
        # Shallow stone reveal in the plane of the existing brick returns.
        # No canopy support or steps in the adjacent traffic lane.
        out=.93 if n==3 else 1.31
        for sign in (-1,1):
            u=half*sign
            f.box(u,2.171,.236,.296,3.762,1.048,'#bcb9af')
            f.box(u,2.242,.783,.321,3.49,.083,'#d8d3c6')
            f.box(u, .461,.498,.362,.788,.739,'#95958f')
            f.box(sign*(half-.157),2.294,.411,.036,3.284,.626,'#5c625e')
            for h in (1.46,2.214,2.968,3.722):
                f.box(u,h,.828,.316,.012,.008,'#918e85')
        f.box(0.,4.147,.251,2*half+.511,.358,1.194,'#b8b5ad')
        f.box(0.,4.05,out/2,2*half+.786,.196,out+.206,'#a4a39d')
        f.box(0.,4.124,out/2,2*half+.826,.085,out+.286,'#d4d2c5')
        f.box(0.,3.948,out+.104,2*half+.782,.043,.047,'#4f5555')
        f.box(0.,3.928,out*.529,2*half-.321,.051,out-.245,'#777975')
        for u in (-1.76,0.,1.76):
            f.box(u,3.893,out*.527,.395,.025,.093,'#eae5d6')
        # The four stone risers rise from the original sidewalk. Recess
        # the first landing so the glazed door is visible under the lintel.
        pitch=.265 if n==3 else .302
        width=2*half+.04
        grade=.077
        for k in range(4):
            h=floor-(floor-grade)*k/4
            back=-.186 if not k else run+(k-1)*pitch
            lip=run+k*pitch
            t=lip-back
            f.box(0,(grade+h)/2-.033,(lip+back)/2,width,.016+h-grade,t,'#9c988e')
            f.box(0,h-.022,(lip+back+.012)/2,width+.036,.044,t+.012,'#c4c1b5')
            f.box(0,h-.006,lip-.041,width-.058,.016,.025,'#887f6e')
        # Tubular rails terminate at the cheek of the lowest tread.
        for sign in (-1,1):
            u=sign*(half-.079)
            toe=run+pitch*2.76
            anchor=(u,floor+.863,run-.108)
            turn=(u,grade+.937,toe)
            f.line((u,floor+.863,.264),anchor,.028,'#676f70')
            f.line(anchor,turn,.028,'#676f70')
            f.line((u,floor,.311),(u,floor+.858,.311),.022,'#6c7676')
            f.line((u,grade+.115,toe),turn,.023,'#6c7676')
        s.notes.append(dict(section='East entrance J%d'%n,cut=removed,
                            centre=[round(x-recess,3),floor,round(z,3)],outerStep=round(x-recess+run+3*pitch+.012,3),
                            basis='Campus feedback on the street side; dimensions estimated from the slot.'))


def catalog(byid,pose):
    for n,(x,a,b,recess,run) in EAST.items():
        bid='JK20'+str(n+1)
        item=byid[bid]
        name='三四五'[n-3]
        heading=name+'号教学楼东门'
        z=round((a+b)/2,3)
        centre=round(x-recess,3)
        tag=CODES[bid]
        eye=[round(centre+11.78,3),2.41,round(z+(-3.93 if n==4 else 4.63),3)]
        item['near'].append(pose(heading,[centre,2.29,z],eye,36,1.43,tag))
        item['aliases']=list(dict.fromkeys(item.get('aliases',[])+[heading,name+'教东门',
                    '教学'+str(n)+'号楼东门',str(n)+'号教学楼东门','教'+str(n)+'东门','J'+str(n)+'东门']))
        item['fieldNotes'].append([heading,'从教学区东侧道路望向楼内，玻璃门位于两片砖墙之间。门位按临街窗带估计。'])
        item['facade']+=' 临路东面有入口，门前台阶接人行道。'
        item['limits']+=' 东门依据校内反馈补入，具体开间、门扇和踏步为推定，通行请以现场为准。'
