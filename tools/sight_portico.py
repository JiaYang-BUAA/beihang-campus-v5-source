"""Re-register the Office Building by facing the panorama in both directions.

To the south the camera sees the service hall on No. 8 and the ends of
both small houses. To the north it sees the gold lettering and pediment.
The U-shaped footprint still opens north. The entrance faces south.
"""
from math import sin,cos,pi
from shapely.geometry import box
from sitekit import ROOT,read
from refine_xy import Face
from sight_office import CREAM,BRASS,PALE,WALL,PANE,ASH
from sight_garden import tree

BLUE='#495b6c'
CUT='#b9b39f'
BAND='stone:#c9baa1'
WIDTH=82.
CAP=21.253
PORTAL=[143.,5.62,-88.393]
LEGACY='refine-xy-office-north'

def sash(g):
    # Main light with four full-height leaves and a short top fanlight.
    g.box(0,0,0,2.847,2.354,.11,CREAM)
    g.box(0,.003,.068,2.723,2.257,.041,PANE)
    for j in range(4):
        x=(j-1.5)*.673
        g.box(x,.791,.108,.611,.517,.039,'#536f7c')
        g.box(x,-.323,.113,.602,1.544,.052,('#3d576b','#344d61','#425d6b','#334b5c')[j])
    for j in range(5):
        g.box((j-2)*.671,0,.141,.063,2.268,.063,PALE)
    for y in (-1.125,.511,1.112):
        g.box(0,y,.162,2.725,.067,.081,PALE)
    g.box(0,1.222,.141,2.999,.146,.354,'#cdc6b2')
    g.box(0,1.116,.158,2.938,.045,.277,'#968e7f')
    g.box(0,-1.185,.132,2.946,.103,.307,CREAM)

def core(site):
    g=site.static;g.begin('L106 | five-storey central range')
    # The wing masses still fit the former polygon. Only the east return
    # has a clear four-storey photograph. Keep the west outline as modelled.
    g.box(143.,2.063,-99.,WIDTH,4.336,14.,ASH)
    g.box(143.,11.709,-99.,WIDTH,15.183,14.,WALL)
    g.box(143.,19.581,-99.,WIDTH+.281,.823,14.367,BAND)
    g.box(143.,20.049,-99.,WIDTH+.419,.105,14.467,CUT)
    g.box(143.,20.078,-99.,81.86,.122,13.856,'#8f9088')
    for i in (-1,1):
        g.box(143.,.332,-99.+i*7.027,81.995,.806,.068,'stone:#7d7266')
        g.box(143.,4.131,-99.+i*7.052,81.973,.157,.144,'#bca890')
    # Rear windows on the actual north side, without a false second sign.
    for j in range(21):
        x=143.+(j-10)*3.863
        for h in (2.324,6.163,10.038,13.947,17.799):
            site.place('East office light',x,h,-106.,-pi/2)
    site.kit('Office front transom',sash)
    g.box(143.,11.637,-91.41,15.272,15.47,1.269,'#515c69')
    g.box(143.,2.143,-91.347,16.33,4.535,1.428,BAND)
    for k in range(-8,9):
        x=143.+k*4.65
        depth=1.216 if abs(k)<=1 else .099
        for i in range(5):
            if abs(k)<=1 and i==0:continue
            y=(2.462,6.163,9.856,13.549,17.242)[i]
            if abs(k)<=1 and i==1:y=7.941
            elif abs(k)<=1:y+=.353
            if abs(k)<=1 and i in (1,2):
                # Compress the lower two window heights to allow for the
                # raised porch, keeping a strip of wall between the sills.
                y=7.891 if i==1 else 10.993
                site.place('Office front transom',x,y,-92.+depth,0,.926)
            else:site.place('Office front transom',x,y,-92.+depth)
            if i>=1:
                g.box(x,y-1.367,-91.918+depth,2.847,.404,.598,'stone:#c7bfaf')
                g.box(x,y-1.586,-91.938+depth,2.921,.094,.629,'#897e72')
                if abs(k)>1:
                    g.box(x,y-1.439,-91.593+depth,2.516,.034,.026,'#a9a393')
        if abs(k)>1:
            for i in (-1,1):
                g.box(x+1.684*i,2.118,-91.943,.021,3.79,.051,'#9c8e7f')
        if k not in (-1,1,0):
            g.box(x,19.617,-91.796,.032,.689,.039,'#a99981')
    for side in (-1,1):
        g.box(143+side*7.678,12.718,-90.882,.429,12.964,.639,'#45515c')
        g.box(143+side*2.325,12.713,-90.755,.384,12.976,.276,'#4c5561')
        for i in range(11):
            g.box(143.+side*(8.753+i*2.776),.512,-91.923,.022,.408,.044,'#9c8b77')
    # West wing. Count and height retained from the previous model.
    g.box(95,2.041,-111.5,14.,4.308,39.,ASH)
    g.box(95,11.686,-111.5,14.,15.091,39.,WALL)
    g.box(95,19.618,-111.5,14.152,.878,39.129,BAND)
    g.box(95,20.078,-111.5,14.36,.089,39.338,'#969588')
    for j in range(10):
        z=-128.561+3.761*j
        for y in (2.314,6.168,10.091,14.035,17.871):
            site.place('East office light',88.,y,z,pi)
            if z<-106.98:site.place('East office light',102.,y,z)
    for x in (89.914,93.351,96.715,100.047):
        for y in (2.314,6.168,10.091,14.035,17.871):
            site.place('East office light',x,y,-131.,-pi/2)
            site.place('East office light',x,y,-92.,pi/2)

def pediment(g):
    g.begin('L106 | low pediment, four pier portico and broad flight')
    f=Face(g,143.,-92.,0,1)
    f.box(0,19.766,1.041,16.379,1.307,1.355,BAND)
    f.box(0,19.153,1.242,16.492,.146,1.139,'#e3cfad')
    for j in range(-7,8):
        f.pane(j*1.034,19.766,1.739,.023,1.116,'#ab9a7f')
    for d in (1.765,.326):
        g.raw([f.p(-8.178,20.383,d),f.p(8.178,20.383,d),f.p(0,CAP,d)],[(0,1,2)],'#d4c2a1')
    for k in (-1.,1.):
        g.beam(f.p(k*8.326,20.38,1.014),f.p(0,CAP,1.014),1.682,.138,'#927f68')
        g.beam(f.p(k*8.178,20.261,1.838),f.p(0,CAP-.146,1.838),.083,.076,'#e2ceb3')
    f.box(0.,20.419,1.743,16.568,.093,.317,'#bda589')
    g.post(143.,-91.134,CAP-.122,24.81,.043,'#c2bdb3',9)
    g.orb(143.,24.835,-91.134,.077,.098,.077,'#bfb8ac',9,4)
    # Faces, glazing, pulls and three gold characters are still emitted by
    # final_xy._office, now with its outward normal facing the plaza.
    for u in (-7.266,-2.628,2.628,7.266):
        f.box(u,2.971,2.434,.736,4.683,.71,'stone:#d0c0a7')
        f.box(u,.789,2.432,.965,.296,.862,'#b4a792')
        f.box(u,5.155,2.431,.956,.303,.912,'#d6c8af')
        f.box(u,4.959,2.435,.799,.092,.805,'#b3a98f')
        for n in range(1,6):
            f.pane(u,1.193+n*.623,2.799,.68,.016,'#b5a38e')
    f.box(0.,5.873,2.136,16.743,1.012,2.546,'stone:#bbab95')
    f.box(0.,5.346,2.202,16.68,.193,2.577,'#d1bf9e')
    f.box(0.,6.646,2.08,17.114,.159,3.135,'#dfd4bb')
    f.box(0.,.241,1.898,17.149,.937,3.886,'tile:#c5b79c')
    for j in range(3):
        y=.693-j*.156
        a=4.065+.516*j
        w=17.463+.762*j
        f.box(0.,(y-.157)/2,a,w,y+.157,.521,'stone:#b6ab98')
        f.box(0.,y-.018,a+.229,w+.012,.051,.094,'#dfd1ba')
    f.box(0.,.061,5.642,19.712,.332,.615,'tile:#b9b29e')

def build(site):
    core(site)
    pediment(site.static)
    return views()

def catalog(byid,add,ref,pose):
    b=byid['L106']
    v=next(t for t in b['near'] if t[3]['code']=='xy3office')
    v[1:3]=[[143.,10.87,-91.17],[143.,5.95,-56.78]]
    ref('XY3.OFF','时光航迹 · 办公楼前广场','https://timecampus.asia/assets/L106%E5%85%AD%E5%8F%B7%E6%A5%BC_2009_001-BOjqBU7S.jpg',
        '门廊、四柱、三列挑窗和山花。前庭的花池与树木后来有调整。','2009 年档案')
    hall=byid['L108']
    ref('XY.8.HALL','北航 · 校园卡使用指引','https://cce.buaa.edu.cn/info/1020/1144.htm',
        '学院路校区的师生综合服务大厅位于八号楼（如心楼），用于核对办公楼全景反向可见的门牌。')
    hall['aliases']=list(dict.fromkeys([*hall['aliases'],'师生综合服务大厅','综合服务大厅','如心楼服务大厅']))
    hall['position']='校园南路北侧、九号楼以东，东小楼以南。综合服务大厅在八号楼内。'
    hall['sourceIds'].append('XY.8.HALL')
    b['sourceIds'].append('XY.8.HALL')
    b['aliases']=list(dict.fromkeys([a for a in b['aliases'] if a!='办公楼北门廊']+
        ['办公楼南门','行政办公楼正门','六号楼正门','办公楼前广场','办公楼门廊']))
    b.update(position='求是广场南面，正门朝向东、西小楼之间的前庭。东门隔路对着海棠园。',
        roof='两翼向北伸出，金字门廊和三角山花在南侧。',
        work='以东、西小楼和综合服务大厅核对主入口朝向，校正门廊、支柱、台阶、上部山花与两处原机位。',
        review='南面中段可见五排窗，东面可见四排。楼体转角和西翼高度保留估计。',
        latestChange='正门朝南。沿台阶下到东西小楼间的前庭，东边另有一处小门。',
        limits='东西小楼和综合服务大厅定向。北面开窗及西翼仍为近似，东翼按海棠园视角估计窗排。高度非实测。',
        view=[[143.,9.89,-91.1],[143.,5.51,-54.887]],siteLens=dict(fov=45,aspect=1.37),distance=36.48)

def views():
    doc=read(ROOT/'evidence/sight-portico.json')
    return [dict(id=v['id'], code='refine-obs-sightportico-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
