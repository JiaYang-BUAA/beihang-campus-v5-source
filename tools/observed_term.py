"""The west research group at topping-out and the teaching block's corner.

Only the exposed sides in the dated photograph are re-panelled. The older
west side, construction fence, hoist, scaffold and daylight well stay put.
No access point or through route is inferred from the framing.
"""
from pathlib import Path
import json

DOC=json.loads((Path(__file__).resolve().parents[1]/'evidence/observed-term.json').read_text('utf-8-sig'))
PHOTO=DOC['sources']['R57-CAP']
CORNER=DOC['sources']['ART.JUG']
EAST6,EAST7=-407.8,-375.5
SOUTH6,SOUTH7=22.5,-50.15
BAY6,BAY7=(60.15-.84)/7,(34.25-.84)/4


def _old(mat,verts,lo,hi,mid):
    # Complete V4 boxes, including end caps. Material numbers here refer
    # to the packed V5 input. Exclude the adjacent south and north faces.
    east6=((lo[:,0]>EAST6-.13)&(hi[:,0]<EAST6+.26)&
           (lo[:,2]>-37.66)&(hi[:,2]<22.51)&(hi[:,1]<31.25))
    east7=((lo[:,0]>EAST7-.13)&(hi[:,0]<EAST7+.26)&
           (lo[:,2]>-84.41)&(hi[:,2]<-50.14)&(hi[:,1]<35.5))
    return (east6|east7)&(lo[:,1]>10.)


def _fin(f,u,y,grey=False):
    # Pale cladding comes in pairs with a recessed joint. The darker
    # courses on the lower right and left bays are discontinuous.
    col='#aaa99f' if grey else '#d5d3cb'
    f.block(u,y+2.02,.073,1.294,4.123,.323,col)
    f.block(u,y-.089,.123,1.405,.136,.302,'#92887e')
    f.pane(u,y+2.019,.249,.048,4.047,'#878985')
    if grey:
        for j in range(1,5):
            f.pane(u,y-.047+j*.822,.255,1.294,.037,'#807c72')


def _east(g,n):
    from refine_sh import _Face
    seven=n==7
    total,rows,bay=(4,6,BAY7) if seven else (7,5,BAY6)
    # u starts at the southeast corner, increasing toward campus north.
    f=_Face(g,EAST7 if seven else EAST6,SOUTH7 if seven else SOUTH6,'east')
    g.begin('Research %02d | east cladding at topping-out'%n)
    for k in range(total+1):
        u=.42+k*bay
        # Cover only the outer face of the structural column. Leave
        # enough room for the existing charcoal return on building 07.
        f.block(u,9.823+rows*2.125,-.084,.637,4.25*rows,.257,'#b4aa98')
    for r in range(rows):
        y=10.+4.25*r
        for k in range(total):
            if seven and not k:
                # Southern bay: one broad run of white infill, then a
                # clear opening. The darker base only reaches part way.
                for i in range(4):
                    u=1.306+1.086*i
                    f.block(u,y+2.029,.049,1.065,4.155,.331,'#cfccc5')
                    if not r:
                        f.block(u,y+.783,.246,1.064,1.694,.091,'#aba89e')
                        f.pane(u,y+.798,.308,1.057,.028,'#8b8884')
                f.block(2.935,y-.112,.133,4.452,.173,.331,'#817a72')
                continue
            if not seven and (k,r) in ((1,0),(6,2)):
                # Above the 05 frame and in the fifth storey's north bay.
                continue
            for j in (1,2):
                if seven and k==3 and j==1 and r<2:
                    continue  # second_sh owns this partially glazed return
                u=.42+(k+j/3)*bay
                _fin(f,u,y,grey=seven and not r and k==1)
    if seven:
        # Paired subframe edges show through the two unfilled upper
        # storeys. The V4 outer scaffold sits farther forward, at d=.68.
        for k in range(1,4):
            for j in (1,2):
                u=.42+(k+j/3)*bay
                for sign in (-1,1):
                    f.block(u+sign*.575,39.588,.039,.108,8.458,.201,'#676966')
                for y in (35.637,37.514,39.584,41.647,43.642):
                    f.block(u,y,.136,1.117,.087,.099,'#73726c')
        # A low, pale parapet on the two visible elevations. No guessed
        # partition behind the roof edge, no speculative finished glazing.
        for x,z,w,depth,h in ((EAST7-.163,-67.275,.367,34.253,45.003),
                              (-406.003,SOUTH7-.176,60.328,.388,44.989)):
            g.box(x,h-.546,z,w,1.091,depth,'#bab6ac')
            g.box(x,h,z,w+.043,.062,depth+.038,'#cbc6bb')
    else:
        # The rectangular projecting outline is open in the photograph.
        # Leave the frame hollow and do not assign a door or a canopy roof.
        u=.42+3.5*bay
        for d in (-1,1):
            f.block(u+d*bay/2,4.792,1.686,.239,.263,3.751,'#8c867e')
        f.block(u,4.783,3.499,bay+.264,.311,.204,'#9a9487')


def _link(g):
    # The narrow mark on the October campus map coincides with an exposed
    # rust-coloured deck in the April photograph. Use only the existing
    # 05/06 registration strip. There is no equivalent evidence of height
    # for the much wider 06/07 mark farther north.
    g.begin('Research 05-06 | exposed low frame')
    x,z=-396.30,6.21
    w=23.11
    for u in (-402.05,-396.30,-390.55):
        for edge in (5.012,7.408):
            g.box(u,4.963,edge,.489,9.699,.46,'#616466')
            g.box(u,.252,edge,.65,.192,.649,'#67686a')
        for h in (4.616,9.602):
            g.box(u,h,z,.293,.418,2.473,'#655949')
    for h in (4.754,9.726):
        for edge in (4.824,7.596):
            g.box(x,h,edge,w,.433,.236,'#725347')
            g.box(x,h-.196,edge,w+.007,.064,.293,'#886551')
    g.box(x,9.949,z,w-.01,.172,2.916,'#936a53')
    for j in range(1,8):
        g.flat(EAST6+j*23/8,z,.034,2.821,10.052,'#795849')
    # Only an edge beam is legible at the lower level, not a second
    # walkable surface. Leave the older at-grade reference strip intact.


def _exposed(g):
    from refine_sh import _Face
    g.begin('Research 05 | inner edge rails')
    # On the exposed north side of 05 the pale upper rails have a red
    # toe strip. Keep the two old horizontal rails inside the column line.
    f=_Face(g,-341.,4.7,'north')
    bay=(43.8-.84)/5
    for y in (5.,10.,14.25,18.5,22.75,27.,31.25,35.5):
        for k in range(5):
            u=.42+(k+.5)*bay
            for j in range(5):
                f.block(u+(j-2)*1.685,y+.551,-.105,.054,1.124,.092,'#adaca5')
            f.block(u,y+1.101,-.079,bay-.555,.062,.093,'#bbb9ac')
            f.block(u,y+.15,-.073,bay-.562,.122,.101,'#93594b')
    g.begin('Research 05-07 | partial rooftop cover')
    # Slender pale covers are visible over the open roof frames. Stay
    # on those V4 supports, without relocating them from perspective.
    for x,z,w,d in ((-362.90,21.45,32.8,7.3),(-424.95,-7.575,7.3,49.15),
                    (-405.85,-67.275,49.7,7.3)):
        g.box(x,46.411,z,w+.386,.116,d+.401,'#d8d4c7')


def _corner(g):
    """Resolve the low opening lights in the existing curtain wall bays."""
    from refine_sh import _Face
    g.begin('Teaching 03 | opening lights above corner lobby')
    west=_Face(g,75.92,146.45,'west')
    north=_Face(g,80.09,146.45,'north')
    # The extant glass sits at .044, the bars at .048 to .142. The dark
    # reveal screens only the sash opening. No extra transparent sheet.
    def light(f,bay,pitch,y,opened):
        u=pitch*(bay+.5)
        w=pitch-.162
        base,head=y+.475,y+1.083
        f.pane(u,(head+base)/2,.077,pitch-.095,head-base+.019,'#24353a')
        for side in (-1,1):
            f.block(u+side*(w/2+.017),y+.775,.12,.046,.635,.058,'#495f64')
        d=.459 if opened else .148
        b=base+.102 if opened else base+.014
        a=(u-w/2,head,.148)
        c=(u+w/2,head,.148)
        e=(u+w/2,b,d)
        h=(u-w/2,b,d)
        g.quad(f.p(*a),f.p(*h),f.p(*e),f.p(*c),'skin:#49707b' if opened else 'skin:#354e59')
        for left,right in ((a,c),(h,e)):
            f.beam(left,right,.061,.049,'#647979')
        for left,right in ((h,a),(e,c)):
            f.beam(left,right,.046,.049,'#647979')
        if opened:
            for side in (-1,1):
                x=u+side*(w/2-.031)
                f.beam((x,base+.052,.142),(x,b+.085,d-.051),.021,.026,'#9d9f96')
    for y in (4.79,8.69):
        for bay in (1,4):
            light(west,bay,9.49/6,y,True)
    for bay in (0,1):
        light(north,bay,4.17/3,4.79,False)


def catalog(byid,add,ref,pose):
    award=DOC['sources']['R57-AWARD']
    ref('R57-AWARD',award['title'],award['url'],award['note'],award['date'])
    facts={
        'L205':'东面灰色梁柱之间能看到蓝色施工设施。朝北的楼板边上有浅色护栏，靠六号楼一端能看到低处的钢框架。',
        'L206':'从院内朝西看，浅色竖板分层排列，北端中部有一跨还露着梁柱。下方伸出一圈长方形钢框。',
        'L207':'东面靠南的一跨有成片浅色板，北侧能见到一段深灰色竖框。上方两层还露着框架。'}
    for key,name in zip(('L205','L206','L207'),'五六七'):
        b=byid[key]
        b['sourceIds']=list(dict.fromkeys(['R57-CAP','SH-26',*b['sourceIds'],'R57-AWARD']))
        b['top']=max(b.get('top') or 0.,46.469)
        b['aliases']=list(dict.fromkeys([*b.get('aliases',[]),f'西区{name}号楼',f'西区{key[-1]}号楼',f'西区{name}号科研楼']))
        b['facade']=facts[key]
        b['limits']='外观取自 2026 年 4 月 13 日的封顶照片。12 月的临建拆除通知和物业中标公告未说明楼宇已开放。入口、通行时间和最新外墙进度待核实。'
        if key!='L207':
            b['limits']+='五、六号楼之间只表现照片中可见的施工构架，未标为通道。'
        if key=='L205':
            b['limits']+='西门通行以现场为准。'
    byid['L207']['roof']='东西向屋面，浅灰矮墙后面能看到低矮的条形顶盖和支架。'
    corner=byid['JK204']
    corner['facade']+='西端玻璃角厅架在浅色方柱上，朝下沉院的一面有成对的小窗。'


def build(s):
    if s.key!='shahe':
        return []
    s.edit({16,17},_old,'sh-06-07-east-cladding')
    g=s.static
    _east(g,7)
    _east(g,6)
    _link(g)
    _exposed(g)
    _corner(g)
    s.notes.append(dict(section='Shahe | topping-out recheck',evidence='evidence/observed-term.json',
                        photoDate=PHOTO['date'],entrances=[],routes=[],stage='frame-capped',
                        note='五至七号楼保留封顶时的外观。五六号楼间只补低层构架，六七号楼间不推测高度。'))
    views=[
        ('L207','七号楼东面宽板和外架','seven',[-375.22,22.43,-67.28],[-317.27,27.36,-54.713],50,1.12,
         '从东面看，左边一跨装着浅色宽板，右下方能看到深灰色竖框。浅色矮墙下还有两层敞开的梁柱。这里记录的是 2026 年 4 月的施工状态。'),
        ('L206','六号楼朝院落的长立面','six',[-407.57,20.48,-12.32],[-354.26,21.307,-14.854],50,1.35,
         '六号楼朝东的一面有五层成排的浅色竖板。照片右侧有一跨在中间一层留空，底层上方还能看到向院内伸出的矩形钢框。'),
        ('L205','五号楼与六号楼之间的构架','frame',[-395.382,5.028,5.72],[-383.281,12.965,-14.096],48,1.33,
         '从采光院上方向西南看，五、六号楼之间有一段锈褐色构架。板下有梁柱，沿楼板外缘能看到护栏。构架高度是按相邻楼板估计的，未确认可供通行。')
    ]
    result=[dict(id=key,title=title,code='refine-obs-term-'+name,target=t,eye=e,
                 fov=fov,aspect=aspect,description=note,sourceTitle=PHOTO['title'],url=PHOTO['url'])
            for key,title,name,t,e,fov,aspect,note in views]
    result.append(dict(id='JK204',title='玻璃角厅的外推小窗',code='refine-obs-term-corner',
                       target=[75.81,6.937,150.233],eye=[66.128,5.205,140.837],fov=44,aspect=1.22,
                       description='从《憧憬》坐像一侧看三号教学楼，玻璃角厅伸到廊柱上方。西面的小窗从下沿向外推开，旁边是临空走廊。开扇位置和角度按早期照片估计。',
                       sourceTitle=CORNER['title'],url=CORNER['url']))
    return result
