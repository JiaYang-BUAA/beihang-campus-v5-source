"""Shahe park, west lawn, public presentation of two static exhibits."""
import json
from pathlib import Path
from math import pi,cos,sin
import numpy as np
import observed_park as park
from sight_sh import photos,unplace,trace,oval,cap
from sight_sh4 import star,_windshield

FILE='evidence/sight-sh5.json'
SRC=json.loads((Path(__file__).resolve().parents[1]/FILE).read_text('utf-8-sig'))['sources']
BLUE='#367995'
FRAME='#408399'
GREEN='#566858'


def _teal(g):
    park.teal(g)
    for col in ('#88a29c','pane:#51717e','pane:#668f9d'):
        del g.parts[col]
    for col in ('skin:#318094','skin:#357490','#318094'):
        g.parts[col]=[a[a[:,:,0].min(1)<4.211]for a in g.parts[col]if a[:,:,0].min()<4.211]
    # In the ground-level front view the panes are polygons with a large
    # single upper light and pairs of smaller panes, not a radial dome.
    a=np.arange(24)*pi/12
    rear=np.c_[np.full_like(a,4.216),2.663+.765*np.sin(a),.741*np.cos(a)]
    middle=np.c_[4.957+.018*np.sin(a),2.661+.773*np.sin(a),.721*np.cos(a)]
    end=np.c_[5.477+.039*np.sin(a),2.617+.692*np.sin(a),.603*np.cos(a)]
    for j in range(24):
        g.quad(rear[j-1],rear[j],middle[j],middle[j-1],'skin:#317e95')
        g.quad(middle[j-1],middle[j],end[j],end[j-1],'skin:#499baf')
    # Use exactly the same polygon boundary at the front and the return.
    side=[(5.623,3.196,0),(5.655,3.157,.273),(5.746,3.043,.388),
          (5.776,2.844,.486),(5.815,2.651,.506),(5.878,2.455,.457),
          (5.827,2.269,.39),(5.746,2.129,.242),(5.672,2.073,0)]
    row=[*side,*[(x,y,-z)for x,y,z in side[-2:0:-1]]]
    # Interpolate the profile as a closed polyline and zip to the last ring.
    lengths=np.arange(17)/16
    ring=np.asarray(row+[row[0]])
    idx=np.arange(49)/48
    taper=np.column_stack([np.interp(idx,lengths,q)for q in ring.T])
    tip=end[np.mod(6-np.arange(25),24)]
    outer=np.column_stack([np.interp(idx,np.arange(25)/24,q)for q in tip.T])
    for j in range(48):
        g.quad(outer[j],outer[j+1],taper[j+1],taper[j],BLUE if j in (0,1,46,47)else 'skin:#519fb0')
    trace(g,[*row,row[0]],.035,FRAME,7)
    center=[(5.844,2.799,0),(5.907,2.548,0),(5.877,2.308,0)]
    g.raw([*row[0:3],row[3],*center[:1],row[-3],row[-2],row[-1]],
          [(0,j,j+1)for j in range(1,7)],'pane:#b3b39c')
    for sig in (1,-1):
        def kth(j):return row[(sig*j)%16]
        trace(g,[kth(3),center[0]],.031,FRAME,7)
        trace(g,[kth(5),center[1]],.026,FRAME,7)
        trace(g,[kth(6),center[2]],.029,FRAME,7)
        g.raw([kth(3),kth(4),kth(5),center[1],center[0]],[[0,1,4],[1,2,3],[1,3,4]],'pane:#8facaa')
        g.quad(kth(5),kth(6),center[2],center[1],'pane:#b9bdad')
        g.raw([kth(6),kth(7),kth(8),center[2]],[[0,1,3],[1,2,3]],'pane:#aeb9ad')
    trace(g,[*center,row[8]],.032,FRAME,7)
    for sign in (-1,1):
        z=2.858*sign
        oval(g,3.674,2.462,z,.452,.452,.028,'#104b60')
        oval(g,3.694,2.462,z,.375,.375,.032,'#347488')
        oval(g,3.693,2.462,z,.424,.424,.014,'#102b3b')
        cap(g,4.211,2.461,z,.066,.066,'#811e1b',14)
        # Short silver braces curve around the visible wheel edge.
        for edge in (-1,1):
            path=[(1.192,.448,z+edge*.164),(1.17,.837,z+edge*.196),
                  (1.158,1.111,z+edge*.149),(1.164,1.176,z+.021*edge)]
            trace(g,path,.032,'#a6aeac',7)
    # The broad dark area under the glazing follows the museum photo.
    g.orb(3.083,1.737,0,.931,.198,.507,'skin:#1c3941',22,7)


def _heli(g):
    park.heli(g)
    for col in ('#ad4530','#b04328','#edbf4a','#808c8a','#253a47',
                'skin:#556650','pane:#365368','pane:#2f4242','#27352e','#536255'):
        del g.parts[col]
    g.parts['#556650']=[t for t in g.parts['#556650']if t[:,:,0].max()<-.98]
    # The reused back stays used to stop short of the rounded lower body.
    for block in g.parts['#778378']:
        if block[:,:,0].max()>=0 or block[:,:,1].max()<1.:continue
        upper=block[:,:,1]>.98
        block[:,:,0][upper]+=.395
        block[:,:,1][upper]+=.353
        block[:,:,2][upper]*=.526
    p=[(-8.05,3.297,.144,.224),(-6.961,3.236,.301,.363),(-4.017,2.99,.462,.5),
       (-2.216,2.695,.672,.867),(-1.628,2.364,.972,1.25),(-.95,2.217,1.17,1.376),
       (1.25,2.258,1.253,1.412),(2.39,2.252,1.19,1.389),(3.571,2.156,1.037,1.052),
       (4.315,2.023,.667,.702),(4.491,2.051,.19,.223)]
    park.shell(g,[(-1.023,3.054,.557,.324),(.136,3.381,.923,.529),
                  (1.377,3.51,.881,.673),(2.232,3.486,.851,.552),
                  (3.032,3.199,.694,.397)],'#516353',26)
    _windshield(g,[(.967,3.143,1.052),(1.52,3.113,1.147),(2.324,3.061,1.171),
                   (2.984,3.109,.928),(3.436,3.192,.548),(3.555,3.217,.218),(3.565,3.205,0)],
                  [(1.252,4.188,.768),(1.666,4.228,.84),(2.267,4.233,.831),
                   (2.632,4.178,.745),(2.987,4.142,.436),(3.102,4.104,.217),(3.121,4.095,0)],
                  '#495c52',('pane:#466268','pane:#567474','pane:#5b7274','pane:#526878','pane:#385067'))
    for sign in (-1,1):
        def side(x,y,d=.03):return park.side(p,x,y,sign,d)
        trace(g,[(1.181,3.582,.977*sign),(1.711,3.536,1.042*sign),
                 (2.317,3.506,1.053*sign),(2.819,3.434,.873*sign)],.03,'#445047',7)
        trace(g,[side(-1.832,1.564),side(-1.612,2.264),side(-1.429,2.802),side(-1.226,3.019),
                 side(-.938,3.051),side(.029,3.011),side(.996,2.953)],.022,GREEN,6)
        for x,y in ((-.791,2.344),(.12,2.435),(.864,2.488)):
            for r,off,c in ((.178,.013,'#6f7f74'),(.151,.037,'pane:#656f6e'),(.056,.047,'#343d3b')):
                a=np.arange(20)*pi/10
                pts=[side(x+r*cos(t),y+r*sin(t),off)for t in a]
                g.raw([side(x,y,off),*pts],[(0,j+1,(j+1)%20+1)for j in range(20)],c)
            trace(g,[side(x-.125,y+.26),side(x+.113,y+.27)],.016,'#34433d',6)
        for a,b in zip(np.linspace(-3.891,-2.219,14),np.linspace(-3.891,-2.219,14)[1:]):
            def y(x):return 2.964-.109*(x+3.891)
            for h,d,c in ((.122,.018,'#d4a443'),(.092,.026,'#b74130')):
                g.quad(side(a,y(a)-h,d),side(b,y(b)-h,d),side(b,y(b)+h,d),side(a,y(a)+h,d),c)
        star(g,p,-3.047,2.873,sign,.31,-.091)
        for x in (3.226,3.539,3.827):
            y=np.interp(x,[3.225,3.54,3.83],[3.202,3.052,2.831])
            g.quad(*(side(x+u,y+v-.61*u,.029)for u,v in
                   [(-.114,-.048),(.113,-.048),(.112,.048),(-.114,.048)]),'#263833')
        # Round painted nose with two repeated dark fields and narrow bars.
        g.orb(4.377,2.313,.158*sign,.125,.308,.125,'#293737',16,7)
        for i in (-1,1):
            g.pipe((4.477,2.081,(.158+i*.028)*sign),
                   (4.472,2.536,(.158+i*.028)*sign),.012,'#536057',6)
        trace(g,[side(3.257,1.528),side(3.976,1.723),side(4.306,2.059)],.016,'#2c403f')


def _boards(s):
    # The creased white side pieces are visible from both directions.
    # Use abstract rules for text; never guess exhibit names from a blurred card.
    card=s.models['Museum placard']
    for side in (-1,1):
        x=.418*side
        panel=[(x,.074,.236),(x,.966,.23),(x,1.448,-.279),(x,.983,-.306)]
        card.quad(*panel,'#d7dfde')
        card.quad((x,.085,.243),(x,.091,.146),(x,.943,-.289),(x,.978,.208),'#dee5e2')
        card.beam((x,.075,.197),(x,.967,.245),.023,.058,'#b5c4c4')
        card.beam((.064*side,.109,.288),(.388*side,.25,.288),.011,.012,'#809197')
    card.box(0,.726,.291,.851,.502,.02,'#f1f2eb')
    card.box(0,.723,.164,.852,.487,.018,'#dce1df')
    card.pipe((-.254,.801,.297),(-.254,.801,.311),.092,'#93a0a3',24)
    card.pipe((-.254,.801,.309),(-.254,.801,.313),.083,'#e4e8e6',24)
    card.beam((-.309,.789,.316),(-.208,.831,.316),.008,.015,'#7b8d96')
    card.beam((-.282,.786,.316),(-.263,.856,.316),.011,.013,'#7b8d96')
    card.box(-.254,.656,.308,.139,.011,.014,'#8c9c9d')
    # Put the card on grass beside the curved branch. Its sloping face is
    # toward the photographer on the east, with no invented lettering.
    idx=3
    x,y,z,a,k=s.places['Museum placard'][idx]
    assert abs(x-265.023)<.001
    s.places['Museum placard'][idx]=(266.996,.074,75.977,-1.397,1.)
    for i,(x,y,z,a,k)in enumerate(s.places['Museum placard']):
        if i not in (0,idx):s.places['Museum placard'][i]=(x,y-.007,z,a,k)
    # Shift the remaining stand clear of the path beside the round platform.
    s.places['Museum placard'][13]=(268.673,.074,54.834,-.173,1.)
    # The base of the inherited low lamps was 13.5 mm above their origins.
    # Set those origins against the exported apron levels, including the
    # one light on the graded edge of the second lawn.
    for i,(x,y,z,a,k) in enumerate(s.places['Museum ground spot']):
        if abs(x-340.854)<.001 and abs(z-88.065)<.001:y=.208
        elif abs(y-.221)<.001:y=.205
        elif y>.071:y-=.014
        s.places['Museum ground spot'][i]=(x,y,z,a,k)


def catalog(byid,add,ref,pose):
    b=byid['SH-AIR04']
    b['facade']='机头以蓝色宽框分成一块较大的上窗和成对排列的下窗。深蓝色桨叶有黄尖，红色圆头旁有一圈浅色边。'
    b['latestChange']='用实拍可见的多边形窗格替换原来的球形分格，把展牌移到路边草地上。'
    b['limits']+=' 中间的玻璃反光和牌上的线条作外观示意，图片未拍清的文字没有转写。'
    b=byid['SH-AIR05']
    b['facade']='深绿外壳上方是一组带斜框的玻璃窗。下方顺次有三扇小圆窗，向尾部收窄的地方能看到红黄色星形标记。'
    b['limits']+=' 两侧小窗按画面可见部分近似延续，模糊的尾部数字从略。'
    b['latestChange']='重画深色斜窗、三枚圆窗和红黄色涂装，保留原来的长叶片与展品位置。'


def build(s):
    if s.key!='shahe':return []
    n=unplace(s,4,park.teal,.091)+unplace(s,5,park.heli,.091)
    park.exhibit(s,4,_teal,.091);park.exhibit(s,5,_heli,.091)
    _boards(s)
    s.notes.append(dict(section='Shahe | west exhibits and white outdoor signs',evidence=FILE,retired=n,
        note='蓝绿色展机前端按实景分窗。直升机只重画外壳上的可见图案和窗面。展牌以抽象线条代替正文。'))
    a=lambda p:park.orient(4,p,.091)
    b=lambda p:park.orient(5,p,.091)
    return photos(5,SRC,[
       (4,'蓝色窗框和成对的下窗','frame',a([5.702,2.638,.043]),a([9.039,2.264,.76]),36,'blue',
        '上面一块玻璃比较宽，下面几块成对排列。分隔左右两边的是一道蓝色竖框。'),
       (4,'从草坪看蓝绿色展机','front',a([2.879,2.146,-.582]),a([15.617,1.567,-.66]),46,'blue',
        '机头两侧的深蓝色桨叶带有黄色短尖。前端红色圆头和下方浅色弧框来自同一张实拍。'),
       (4,'步道旁的折面展牌','label',[266.981,.951,75.972],[270.31,1.625,77.442],42,'blue',
        '浅色展牌放在弯路旁边，顶部向后倾斜，下方有白色折面和蓝色三角。小字只用线条示意。'),
       (4,'两块方垫和蓝色外缘','square',a([1.611,1.194,-2.847]),a([6.934,.735,-4.135]),40,'blue',
        '能看见黑轮下面的方形垫板，向上看是蓝绿色外缘和浅色框线。轮面姿态沿用原展位。'),
       (5,'从草地望向高窗','face',b([3.007,2.625,.096]),b([13.625,1.191,.454]),42,'heli',
        '从地面看过去，玻璃窗高出圆弧形机头。深色长叶片向外下垂，草地上零星分布着小地灯。'),
       (5,'三枚小圆窗','three',b([.018,2.297,1.206]),b([1.187,2.661,6.176]),42,'visit',
        '从侧面可以辨认三扇小圆窗，边缘较亮。靠近上方的斜框窗，窗面颜色随反光变化。'),
       (5,'直升机侧面的星形标记','star',b([-3.114,2.832,.45]),b([-3.882,3.029,5.3]),37,'visit',
        '深绿色外壳逐渐变窄，侧面有细长的红条和浅黄色描边的星形。尾部小字和编号没有按猜测填写。'),
       (5,'两架展机间的弯路','curve',[263.588,1.707,76.744],[275.371,8.058,84.659],52,'heli',
        '从白色展牌外侧看，浅色步道从两片草坪之间转过，蓝绿色展机与深绿直升机分列两边。')])
