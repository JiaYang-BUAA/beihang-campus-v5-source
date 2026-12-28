"""Corrections to the visible western returns of Shahe labs 8–10.

The base model still owns walls, roofs, positions, plant instances, front
canopies and all registered camera stations. Only individual trim components
created earlier in this build are replaced. No site-wide spatial clipping.
"""
import json
from pathlib import Path

SOURCES = json.loads((Path(__file__).resolve().parents[1]/'evidence/observed-labs.json').read_text('utf-8-sig'))['sources']
DOOR_X = -424.069
SUPPORT_X = (-428.38,-426.435,-421.703,-418.939)


def catalog(byid,add,ref,pose):
    for key,code in (('repair','SW.8.SITE'),('notice','SW.8.WORKS')):
        src = SOURCES[key]
        ref(code,src['title'],src['url'],src['observation'])
    west = byid['JK214']
    west['sourceIds'] = list(dict.fromkeys([*west['sourceIds'],'SW.8.SITE','SW.8.WORKS']))
    west['facade'] = '北翼西端有两道深色大窗，旁边的浅色附楼开有成排短窗。西南厂房的高窗和下部开口间留有浅色实墙。东院灰砖端墙上能看到竖向楼梯窗。'
    west['limits'] = '东门朝向与西侧窗格据历史照片推定。2026 年 12 月另有装修改造中标公告，图中未推测后续改造结果。此楼与学生 10 公寓旁的八号楼是两栋建筑。'
    byid['JK215']['limits'] = '高跨约 16 米、东翼约 11 米，按斜照和阴影估计。西侧挑檐和宽门有照片可查，门板小窗、分缝与墙面色调为近似。'
    byid['JK216']['limits'] = '主体约 7 至 11 米。北端可见挑檐与窗，门前柱距、分扇和侧墙细部由照片估计。西侧、南端局部有树冠遮挡。'


def _before():
    """Recreate the exact old primitives only, not entire facades or buildings."""
    from sitekit import Geometry
    from site_southwest import Face,EDGE
    from site_dining import Face as Portal
    g = Geometry('shahe')
    g.begin('JK214 | north high wing')
    f = Face(g,-282.4,0,'w')
    f.glass(334.68,341.49,1.123,17.38,5,10,'#6b8690')
    for y in (4.8,9.2,13.59,17.89):
        f.line(334,342.24,y,.404)
    f = Face(g,-288.37,0,'w')
    f.bays(342.59,348.01,15.77,4,2)
    f.glass(348.46,351.65,.642,15.53,2,6,'#475563','#74524a')
    g.begin('JK214 | skylit hall with southern service doors')
    f = Face(g,-280.21,0,'w')
    f.glass(350.68,389.07,1.069,11.485,23,5,'#647b83','#adbabb')
    for y in (4.898,8.043,11.89):
        f.line(350.14,390.1,y,.247,EDGE,.36)
    g.begin('JK214 | eastern portal, stair light, sheltered glass')
    f = Portal(g,-196.43,342.065,'east')
    for j in (2,6):
        f.box(-4.768,7.681+j*1.087,.461,.864,1.012,.072,
              'pane:#556d7d' if j%3 else 'pane:#4f616b')
    g.begin('JK215 | split-height hall')
    Face(g,-379.14,0,'w').truck(370.46,4.96,4.059)
    g.begin('JK215 | threshold and divided rooflights')
    Face(g,-379.14,0,'w').box(370.464,4.423,.766,5.877,.113,1.58,'#ddd7c9')
    g.begin('JK216 | low plant roofs')
    f = Face(g,0,284.3,'n')
    f.glass(-428.435,-419.03,1.86,4.52,4,2)
    for x in (-428.38,-424.26,-420.4,-418.21):
        g.box(x,2.421,283.09,.342,4.75,.321,'#d2d0c5')
    g.begin('JK216 | staggered north profile')
    for z in (289.324,293.978):
        f = Face(g,-429.884,0,'w')
        f.box(z,4.482,.711,.151,8.168,.267,'#a3998c')
        f.box(z,8.639,.502,.281,.167,.778,'#c2b7a8')
    return g


def _remove(g):
    from collections import Counter
    old = _before()
    changes = {}
    for material,chunks in old.parts.items():
        # Byte equality includes position, vertex order, thickness and count.
        # Validate the entire selection before touching the shared scene.
        need = Counter(t.tobytes() for t in chunks)
        changed = []
        for t in g.parts[material]:
            if need and len(t)==12:
                k = t.tobytes()
                if k in need:
                    need[k] -= 1
                    if need[k]==0:
                        del need[k]
                    continue
            changed.append(t)
        assert not need, ('Southwest trim has changed', material, sum(need.values()))
        changes[material] = changed
    assert all(g.stats.get(name,0)>=n for name,n in old.stats.items())
    for name,n in old.stats.items():
        g.stats[name]-=n
    for material,remaining in changes.items():
        if remaining:
            g.parts[material]=remaining
        else:
            del g.parts[material]
    return sum(old.stats.values())


def _stair(g):
    from site_dining import Face
    g.begin('JK214 | stair panes in the eastern brick return')
    f = Face(g,-196.43,342.065,'east')
    for j,depth in [(2,.267),(6,.203)]:
        u = -4.768
        y = 7.681+1.087*j
        top,base = y+.478,y-.465
        for a in (-.398,.398):
            g.beam(f.point(u+a,top,.528),f.point(u+a,base,.528+depth),.045,.047,'#41525c')
            g.pipe(f.point(u+a,y-.276,.453),f.point(u+a,y-.28,.52+.81*depth),.012,'#848f90',5)
        for h,t in ((top,.528),(base,.528+depth)):
            f.box(u,h,t,.84,.046,.049,'#4a5961')
        g.quad(f.point(u-.39,base,.528+depth),f.point(u+.39,base,.528+depth),
               f.point(u+.39,top,.528),f.point(u-.39,top,.528),'pane:#6e838c')


def _eight(g):
    from site_southwest import Face
    import numpy as np
    g.begin('JK214 | west end, recessed band and short stair tower')
    f = Face(g,-282.40,0,'w')
    # The low storey disappears under the suspended white reveal in the
    # photograph. The two exposed bands use the same level as the north face.
    f.glass(334.91,341.74,.79,4.716,5,2,'#42545a','#909d9d',.073)
    for y in (5.81,11.832):
        f.glass(334.91,341.74,y,y+5.608,6,3,'#50626c','#98a6a6',.092)
        f.box(338.325,y+.411,.224,6.81,.768,.128,'#879499')
        f.line(334.90,341.76,y+.813,.107,'#d4d5c9',.312)
    for z in (334.42,342.045):
        f.box(z,11.677,.408,.718,13.32,.932,'#d6d8d2')
    for y,h in [(5.32,.641),(11.644,.44),(18.026,.879)]:
        f.box(338.21,y,.342,8.215,h,.777,'#cfd3cd')
    f.box(338.18,4.963,.905,8.092,.149,1.845,'#ccc3ac')
    f.box(338.21,4.85,1.767,7.97,.088,.129,'#85897e')
    f = Face(g,-288.37,0,'w')
    # Short dark punches rather than two large office windows. The stair
    # register has a separate dark-red return below the pale coping.
    for y in (2.267,6.164,10.112,14.015):
        for k,z in enumerate((343.41,344.65,345.91,347.15)):
            f.box(z,y,.045,.86,1.516,.092,'#848f91')
            f.box(z,y+.036,.125,.694,1.212,.098,'pane:#415668' if k%2 else 'pane:#506570')
            f.box(z,y+.33,.184,.737,.043,.043,'#687a80')
            f.box(z,y-.744,.161,.986,.116,.324,'#b9bfba')
        f.box(345.153,y-1.426,.062,5.631,.294,.149,'#d4d6d2')
    for z in (342.464,347.94):
        f.box(z,7.982,.105,.218,15.736,.259,'#c9ceca')
    f.glass(348.338,351.573,.602,15.573,3,8,'#3f505c','#695655',.092)
    for z in (348.228,351.687):
        f.box(z,8.026,.223,.193,15.277,.473,'#78453e')
    for y in (3.899,7.82,11.733,15.686):
        f.box(349.947,y,.206,3.548,.243,.414,'#7b534c')
    f.box(347.16,15.897,.256,9.734,.174,.474,'#d3d3ca')
    g.begin('JK214 | clerestories above the west hall bays')
    # Keep all nine existing structural piers. The new openings fit between
    # those ribs. The lower section is partly hidden in the oblique.
    f = Face(g,-280.21,0,'w')
    piers = np.linspace(350.62,389.34,9)
    for j,(a,b) in enumerate(zip(piers,piers[1:])):
        mid = (a+b)*.5
        lo,hi = a+.227,b-.227
        f.box(mid,5.889,.079,hi-lo,.684,.174,'greybrick:#969992')
        f.glass(lo+.034,hi-.034,1.247,5.37,4,2,'#65747b','#818b8c',.081)
        f.box(mid,1.083,.153,hi-lo,.173,.303,'#999c96')
        f.box(mid,5.473,.351,hi-lo,.222,.772,'#cec9ba')
        f.box(mid,5.37,.693,hi-lo,.15,.131,'#868984')
        f.box(mid,7.036,.082,hi-lo,1.521,.173,'#c5c8c3')
        # Four short apertures per group with a pale strip above.
        for i in range(4):
            z = lo+(hi-lo)*(i+.5)/4
            f.box(z,8.898,.065,.756,1.644,.136,'#757f81')
            f.box(z,8.914,.153,.581,1.366,.062,'pane:#4a626f' if (i+j)%2 else 'pane:#536d77')
            f.box(z,8.043,.175,.82,.114,.36,'#cdd1c7')
        f.glass(lo+.083,hi-.083,10.22,11.37,8,2,'#95a9ab','#b1bcb9',.052)
    for y,h in [(6.20,.124),(9.91,.145),(11.879,.32)]:
        f.box(370.044,y,.301,39.77,h,.638,'#c9cec7')
    _stair(g)



def _nine(g):
    from site_southwest import Face
    g.begin('JK215 | recessed west opening and one roof over the threshold')
    z = 370.46
    f = Face(g,-379.14,0,'w')
    # Preserve the drain, two stone returns and brown gable. The old two
    # canopies occupied the same volume. A single folded eave replaces both.
    f.box(z,2.285,.109,5.018,4.11,.141,'#493f3d')
    for j in range(7):
        y = .253+(j+.5)*.493
        if j==4:
            continue
        f.box(z,y,.206,4.836,.472,.069,'#95877b' if j<6 else '#7b7069')
    f.box(z,3.972,.204,4.848,.517,.071,'#564f4a')
    for i in range(3):
        u = z+(i-1)*1.61
        f.box(u,2.471,.206,1.59,.472,.069,'#928476')
        f.box(u,2.47,.244,.49,.414,.035,'#605b56')
        f.box(u,2.47,.269,.406,.333,.034,'pane:#424a4b')
    for side in (-1,1):
        u=z+2.493*side
        f.box(u,2.297,.234,.124,4.204,.389,'#625b52')
        f.box(u,2.357,.448,.146,3.911,.075,'#958379')
    f.box(z,4.406,.78,5.996,.207,1.739,'#c9bca6')
    f.box(z,4.42,1.637,6.019,.239,.082,'#e6decb')
    f.box(z,4.269,1.339,5.878,.119,.39,'#817368')
    for off in (-2.773,2.773):
        f.box(z+off,4.223,.872,.102,.193,1.148,'#76695f')
        g.beam((-379.536,3.926,z+off),(-380.452,4.183,z+off),.069,.085,'#7c7166')
    # The older apron is at .103 and the road at .152. Close the gap below
    # the step and seat the drain directly on the ground. Its iron face
    # begins at .168. Leave the original top grate and ribs exposed.
    f.box(z,.16525,1.122,5.146,.1765,2.116,'#bdb8ac')
    f.box(370.477,.1255,2.319,5.466,.091,.269,'#646865')
    f.box(370.92,.118,.027,18.458,.126,.154,'#93887e')
    for u in (367.654,373.269):
        f.box(u,.142,.248,.312,.118,.538,'#aa9b89')
    f.box(z,.258,.56,4.934,.025,.127,'#858483')


def _ten(g):
    from site_southwest import Face
    g.begin('JK216 | clear north opening, transom and supporting piers')
    f = Face(g,0,284.3,'n')
    # Keep the doorway at the original centre. The glazing beside it ends at
    # its jambs. The former continuous window passed right through the doors.
    for l,r,n in [(-428.438,-426.276,2),(-421.856,-419.039,2)]:
        f.glass(l,r,1.843,4.512,n,2,'#495d64','#98a6a5',.147)
        f.box((l+r)*.5,1.743,.21,r-l+.162,.125,.494,'#c3c3b7')
        f.box((l+r)*.5,3.136,.257,r-l,.088,.186,'#a4aba6')
    f.glass(DOOR_X-2.093,DOOR_X+2.093,3.357,4.51,4,1,'#485b65','#909e9f',.143)
    f.box(DOOR_X,3.302,.327,4.385,.11,.701,'#a49e90')
    # The central pair of supports leaves the original opening unobstructed.
    for x in SUPPORT_X:
        g.box(x,2.489,283.09,.319,4.612,.346,'#cac9bf')
        g.box(x,.492,283.09,.414,.465,.435,'#a3a196')
        g.box(x,4.654,283.09,.439,.173,.501,'#b7b6aa')
        g.box(x,4.569,283.09,.354,.046,.374,'#8c8e87')
    for x in (DOOR_X-2.153,DOOR_X+2.153):
        f.box(x,1.787,.398,.137,3.055,.685,'#c6c5b9')
    f.box(-423.3,4.937,1.289,11.249,.328,.113,'#dad9ce')
    f.box(-423.3,4.722,.874,11.12,.084,.83,'#9b968c')
    # The short engaged piers at the return previously ended above the
    # paving. Realign the upper part and seat the feet on the existing apron.
    side = Face(g,-429.884,0,'w')
    for z in (289.324,293.978):
        side.box(z,4.368,.387,.181,8.404,.281,'#a4998c')
        side.box(z,.428,.304,.325,.612,.651,'#bfb6a4')
        side.box(z,8.639,.291,.298,.167,.652,'#c9c1ae')
        for y in (3.456,5.849,8.253):
            side.box(z,y,.209,.238,.114,.451,'#8c847b')
    f.box(-424.806,6.235,.177,3.236,.105,.375,'#c8c4b7')


def build(s):
    if s.key!='shahe':
        return []
    g = s.static
    removed = _remove(g)
    _eight(g)
    _nine(g)
    _ten(g)
    s.notes.append(dict(section='Southwestern lab facades',evidence='evidence/observed-labs.json',
                        removedEarlierTrim=removed,oldDoorCentre=DOOR_X,
                        nearestSupportGap=round(SUPPORT_X[2]-SUPPORT_X[1]-.414,3),
                        note='重做西端分格和宽门挑檐，调整10号楼正门柱距。南面及树木遮挡处仍按邻近开间近似。'))
    rows = [
        ('JK214','西侧附楼和双层窗带','eight-west',[-284.79,8.62,343.77],
         [-309.45,8.72,335.0],49,1.35,'oblique',
         '从西面看，北翼两道高窗落在白色大框内。旁边较窄的附楼向外突出，成排短窗与深红色竖向窗带相邻。首层被树木遮挡，窗格按可见部分估计。'),
        ('JK214','低跨西墙的高窗','eight-hall',[-280.61,6.48,366.39],
         [-301.48,5.88,376.96],50,1.48,'oblique',
         '低跨西墙有连续的浅色立柱，柱间的窄高窗与下部宽开口由横向实带分开。斜照未拍全南端，重复开间为推定。'),
        ('JK214','东院楼梯窗的开启扇','eight-stair',[-195.88,12.06,346.99],
         [-184.21,9.62,339.59],51,1.17,'portal',
         '灰砖端墙上有两列楼梯窗，右列两扇向外翻出。保留历史照片的窗扇状态，未将曾经的题字作为现状标识。'),
        ('JK215','西面挑檐下的宽门','nine-eave',[-379.4,2.91,370.46],
         [-390.19,2.027,365.98],42,1.29,'oblique',
         '高跨西面的浅色挑檐下有一道暗带，门板较墙面内收。门板小窗的数量和支撑细节按斜照近似。'),
        ('JK216','北门与侧窗','ten-door',[-424.069,2.594,283.851],
         [-424.65,2.226,272.63],44,1.34,'oblique',
         '北端平顶下是浅色短挑檐。柱子分列在门两边，门上方与两侧有固定窗。树木挡住了部分入口，门柱间距和窗扇做法为示意。')
    ]
    return [dict(id=id,title=title,code='refine-obs-labs-'+code,target=t,eye=e,fov=fov,
                 aspect=lens,url=SOURCES[k]['url'],sourceTitle=SOURCES[k]['title'],description=note)
            for id,title,code,t,e,fov,lens,k,note in rows]
