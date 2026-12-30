"""Verified links from a name or sub-building to an existing close-up.

A shortcut selects a view, never a routable door. No nearest-wing assumption.
Only an explicit list is used for blocks that share a footprint. Suppress a
shortcut when the photo or diagram does not establish the side of the door.
"""
DEFAULT={'L101':'看北门','L102':'看北门','L103':'看南门','L104':'看南门',
         'JK101':'看东门','JK103':'看西门','JK202':'看西门','JK203':'看西门',
         'JK204':'看角厅','JK205':'看西廊','JK206':'看东廊','C3':'看大厅','C4':'看北门',
         'C5':'看前庭','C7':'看入口','C9':'看前庭'}
SINGLE={
 'L106':('看正门','refine-xy-office-north'),
 'L108':('看门楣','refine-obs-extxy-ruxin-sign'),
 'PT102':('看三拱','refine-obs-extxy-music'),
 'PT108':('看南门','refine-obs-extxy-clinic-entry'),
 'L208':('看南面','refine-obs-extsh2-flag'),
 'SH-AXIS':('看喷泉','refine-obs-waterfront-south'),
 'HZ-STAND':('看膜篷','refine-obs-exthz2-arch'),
 'HZ-N-COURTS':('看球场','refine-obs-exthz3-north'),
 'G101':('看门厅','xy3inst'),'G103':('看门廊','refine-obs-north-west'),
 'JK109':('看南门','refine-obs-cottages-wood'),'JK110':('看南面','refine-obs-cottages-entry'),
 'G110':('看南门','refine-xy-irc-south'),
 'G112':('看东北门','refine-obs-annex-corner'),'G114':('看南门','refine-obs-annex-weimin'),
 'G116':('看南门','refine-xy-hall16-south'),'PT104':('下层入口','refine-xy-pool-front'),
 'PT107':('看北门','refine-siyuan-entrance'),'ST101':('看东门','refine-north-climb'),
 'ST102':('看入口','refine-heyi-door'),'SS112':('看南门','refine-xy-ss112-south'),
 'SS116':('看南门','refine-xy-ss116-south'),'KJ101':('旋转门','refine-obs-north-foyer'),
 'XY-BASKET':('看北门','refine-obs-athletics-gate'),'XY-SPORT':('看北侧','refine-obs-athletics-north'),
 'SS208':('看过厅','refine-obs-west-hall-eight'),
 'SH-TEACH-COURT':('看台阶','refine-obs-court-stairs'),
 'JK211':('看南廊','refine-sh-lab5'),'JK214':('看门廊','refine-sh-east-portal'),
 'JK215':('看西门','refine-obs-labs-nine-eave'),'JK216':('看北门','refine-obs-labs-ten-door'),
 'JK218':('看入口','refine-sh-research-front'),'SS210':('看南门','refine-sh-10-tip'),
 'ST202':('看西门','refine-sh-dining-west'),'SS201':('看西门','refine-dorm1'),
 'SS202':('看东门','refine-dorm2'),'SS204':('看入口','sh3dorm4'),
 'C2':('看大厅','refine-hz-library'),'R1':('看入口','hz3research'),
 'L5':('看东门','refine-hz-lab5'),'A5':('看西门','refine-hz-teacher-centre'),
 'D1':('二层西口','refine-hz-d1-west'),'D11':('二层东口','refine-obs-dorm-d11-east'),
 'D12':('二层西口','refine-obs-dorm-d12-west'),'D13':('看平台','refine-hz-d13')
}
GROUPS={
 'ROOF':[('南区大台阶','refine-obs-walkhz2-front'),('看花箱','refine-obs-walkhz2-flowers'),('看踏步','refine-obs-walkhz2-risers'),('看铺地','refine-obs-walkhz2-bands')],
 'HZ-SG':[('看南门','refine-obs-walkhz-entry'),('看门房','refine-obs-walkhz-windows'),('看桥栏','refine-obs-walkhz-gold')],
 'SS204':[('看高窗','refine-obs-walksh3-four'),('看门前','refine-obs-walksh3-glass'),('看树池','refine-obs-walksh4-avenue')],
 'SS203':[('看门廊','refine-obs-walksh3-three'),('看立柱','refine-obs-walksh3-pier'),('看路口','refine-obs-walksh4-cross'),('看座椅','refine-obs-walksh4-seat')],
 'SS202':[('看四格窗','refine-obs-walksh2-two'),('看楼牌','refine-obs-walksh2-sign'),('看行道','refine-obs-walksh2-avenue')],
 'SS201':[('看北翼','refine-obs-walksh2-one'),('看街道','refine-obs-walksh2-street'),('看展板','refine-obs-walksh2-screen')],
 'PT202':[('看门牌','refine-obs-walksh-door'),('看台阶','refine-obs-walksh-front'),('看前场','refine-obs-walksh-square')],
 'SS116':[('看扶栏','refine-obs-walklife4-rail'),('看草坪','refine-obs-walklife4-lawn')],
 'SS112':[('看花箱','refine-obs-walklife4-garden'),('看护格','refine-obs-walklife4-guards')],
 'SS108':[('看西侧','refine-obs-walklife3-eight-west'),('看东侧','refine-obs-walklife3-eight-east'),('看折坡','refine-obs-walklife3-eight-ridge')],
 'SS106':[('看南门','refine-obs-walklife3-six'),('看弯道','refine-obs-walklife3-six-loop'),('看短翼','refine-obs-walklife3-six-return')],
 'SS105':[('看北侧','refine-obs-walklife2-north'),('看转角','refine-obs-walklife2-turn'),('看深窗','refine-obs-walklife2-recess')],
 'SS111':[('看穿廊','refine-obs-walklife-passage'),('看东翼','refine-obs-walklife-east'),('看窗格','refine-obs-walklife-silver')],
 'KJ104':[('看南面','refine-obs-walkpark-front'),('看挑篷','refine-obs-walkpark-eave'),('看顶带','refine-obs-walkpark-letters'),('看屋面','refine-obs-walkpark-tops')],
 'KJ103':[('看门廊','refine-obs-walkvision-entry'),('看转门','refine-obs-walkvision-turn'),('看东面','refine-obs-walkvision-screen')],
 'G111':[('看东侧','refine-obs-walkinst-east'),('看南墙','refine-obs-walkinst-taper')],
 'G105':[('看北侧','refine-obs-walkinst-north'),('看屋脊','refine-obs-walkinst-eaves'),('看南段','refine-obs-walkinst-gap')],
 'G104':[('看西侧','refine-obs-walkinst-west'),('看步道','refine-obs-walkinst-court'),('看屋面','refine-obs-walkinst-roof')],
 'XY-E-ARCH':[('看东门','refine-obs-walkarts-entry'),('看台阶','refine-obs-walkarts-flight'),('看转角','refine-obs-walkarts-bricks')],
 'L107':[('看百叶','refine-obs-walkarts-slats'),('看西侧','refine-obs-walkarts-west'),('看东北角','refine-obs-walkarts-corner')],
 'XY-ARCADE34':[('看拱券','refine-obs-courtlink-arc'),('看横廊','refine-obs-courtlink-end'),('看跨路段','refine-obs-courtlink-cross')],
 'XY-ARCADE12':[('看廊下','refine-obs-courtlink-walk'),('看横廊','refine-obs-courtlink-south'),('看跨路段','refine-obs-courtlink-span')],
 'L101':[('看挑檐','refine-obs-courthalls-under1'),('看纹样','refine-obs-courthalls-wall1')],
 'L103':[('看楼牌','refine-obs-courtacademic-sign'),('看檐下','refine-obs-courtacademic-eaves'),('看东翼','refine-obs-courtacademic-wing')],
 'L104':[('看红格窗','refine-obs-courthalls-lattice4'),('看南面','refine-obs-courthalls-pairs4')],
 'L105':[('看南门','refine-obs-courthalls-entry5'),('看庭院','refine-obs-courtgarden-benches'),('看北面','refine-obs-courtgarden-canopies')],
 '北部附属建筑-13':[('看采光顶','refine-obs-courtgarden-roof'),('看庭院','refine-obs-courtgarden-court')],
 'ST101':[('看转角','refine-obs-courtlife3-corner'),('看西侧','refine-obs-courtlife3-west')],
 'ST102':[('看楼梯塔','refine-obs-courtlife-stair'),('看石阶','refine-obs-courtlife-apron')],
 'SS101':[('看北侧','refine-obs-courtlife3-one-north'),('看阳台','refine-obs-courtlife3-one-bays')],
 'SS102':[('看南侧','refine-obs-courtlife2-two'),('看挑顶','refine-obs-courtlife2-two-roof')],
 'SS104':[('看庭院','refine-obs-courtlife2-four'),('看折坡顶','refine-obs-courtlife2-four-hip')],
 'SS109':[('看转角','refine-obs-courtlife2-nine'),('看小路','refine-obs-courtlife2-nine-lane')],
 'SS110':[('看西翼','refine-obs-courtlife3-ten-west'),('看横路','refine-obs-courtlife3-ten-path')],
 'JK208':[('看转角','refine-obs-courtsh-west-turn'),('看侧阶','refine-obs-courtsh-landing'),('看窗间板','refine-obs-courtsh-bays')],
 'JK209':[('看西端','refine-obs-courtsh4-three'),('看连廊','refine-obs-courtsh4-gap')],
 'JK210':[('看低翼','refine-obs-courtsh4-four'),('看台阶','refine-obs-courtsh4-door')],
 'JK211':[('看东端','refine-obs-courtsh2-five-door'),('看车架','refine-obs-courtsh2-racks')],
 'JK212':[('看窗带','refine-obs-courtsh2-six'),('看西面','refine-obs-courtsh4-garden')],
 'JK213':[('看北面','refine-obs-courtsh2-seven-north'),('看端墙','refine-obs-courtsh2-seven-east')],
 'JK214':[('看台阶','refine-obs-courtsh3-approach'),('看西院','refine-obs-courtsh3-return'),('看南翼','refine-obs-courtsh3-stair')],
 'N-CANTEEN':[('看方孔','refine-obs-courthz-corner'),('看露台','refine-obs-courthz-landing'),('看西阶','refine-obs-courthz-west')],
 'C8':[('看正面','refine-obs-courthz2-court'),('看坡道','refine-obs-courthz2-turn'),('看门楣','refine-obs-courthz2-name')],
 'C9':[('看门牌','refine-obs-courthz3-name'),('看坡道','refine-obs-courthz3-ramp'),('看窗扇','refine-obs-courthz3-windows')],
 'JK101':[('看广场','refine-obs-fieldmain-front'),('看屋顶','refine-obs-fieldmain-roof')],
 'JK103':[('看小径','refine-obs-fieldmain-veranda')],
 'XY-EAST':[('看校名石','refine-obs-fieldgate-full'),('看门房','refine-obs-fieldgate-north')],
 'XY-JING-N':[('看木台','refine-obs-fieldaxis-tree')],
 'XY-JING-S':[('看廊架','refine-obs-fieldaxis-canopy')],
 'XY-PLANE':[('看底座','refine-obs-fieldaxis-plane')],
 'XY-BJ2':[('看折面','refine-obs-fieldaxis-beijing2'),('看支架','refine-obs-fieldaxis-braces')],
 'XY-AXIS-PLATE':[('看铜牌','refine-obs-fieldaxis-bronze')],
 'PT103':[('看北门','refine-obs-fieldvenue-front')],
 'PT104':[('看北面','refine-obs-fieldvenue2-north'),('看连桥','refine-obs-fieldvenue2-bridge')],
 'S-CANTEEN':[('看东墙','refine-obs-fieldhz3-blades')],
 'S2':[('看雨篷','refine-obs-fieldhz-south')],
 'S3':[('跑道侧','refine-obs-fieldhz-west'),('看入口','refine-obs-fieldhz-door')],
 'S4':[('看屋面','refine-obs-fieldhz-roof')],
 'HZ-TRACK':[('投掷区','refine-obs-fieldhz2-net'),('跳远区','refine-obs-fieldhz2-jump')],
 'SH-STUDENT':[('看低墙','refine-obs-fieldsh3-view')],
 'SH-TEACH-COURT':[('看压顶','refine-obs-fieldsh3-trim')],
 'JK204':[('看北侧','refine-obs-fieldsh2-j3-north')],
 'JK205':[('看北院','refine-obs-fieldsh2-j4-court')],
 'JK206':[('看窗洞','refine-obs-fieldsh2-j5-light')],
 'C2':[('看门后', 'refine-obs-studyhall-glass'), ('看挑檐', 'refine-obs-studyhall-canopy'),('看草坡','refine-obs-walkhz4-wing'),('看窗带','refine-obs-walkhz4-windows'),('看转角','refine-obs-walkhz4-turn')],
 'C3':[('看门头', 'refine-obs-studyhall-names')],
 'C4':[('看窄窗', 'refine-obs-studyhall-lights')],
 'SS131':[('看屋顶', 'refine-obs-village-east-cap')],
 'SS133':[('看楼名', 'refine-obs-village-three-wall')],
 'SS134':[('看端墙', 'refine-obs-village-four-wall')],
 'SS135':[('看竖井', 'refine-obs-village-five-core')],
 'SS136':[('看屋顶', 'refine-obs-village-west-cap')],
 'SS137':[('看支撑', 'refine-obs-village-seven-eaves')],
 'SS138':[('看竖窗', 'refine-obs-village-eight-core')],
 'SS139':[('看天窗', 'refine-obs-village-nine-eye')],
 'SH-W1':[('看路口', 'refine-obs-crossings-west')],
 'SH-E2':[('看路口', 'refine-obs-crossings-east'), ('看转角', 'refine-obs-crossings-canteen')],
 'SS103':[('看折翼', 'refine-obs-quads-west-wing'), ('看南侧', 'refine-obs-quads-south-bays')],
 'SS107':[('看转角', 'refine-obs-quads-east-wing')],
 'SS120':[('看楼前', 'refine-obs-quads-west-court')],
 'SS121':[('看小路', 'refine-obs-quads-south-walk'), ('看绿岛', 'refine-obs-quads-inner-walk')],
 'JK202':[('看坡道', 'refine-obs-ramps-one'),('看门扇','refine-obs-fieldsh-j1-door')],
 'JK203':[('看坡道', 'refine-obs-ramps-two'),('看博苑','refine-obs-fieldsh-terrace')],
 'HZ-CN-N':[('看大台阶', 'refine-obs-forum-north'), ('看平台', 'refine-obs-forum-well'), ('看扶梯', 'refine-obs-forum-bank'),
            ('看字牌','refine-obs-courthz4-mark'),('看门架','refine-obs-courthz4-portal')],
 'HZ-CN-S':[('看连廊', 'refine-obs-forum-north-court'), ('看转梯', 'refine-obs-forum-landing')],
 'HZ-CS-N':[('看中厅', 'refine-obs-forum-south-court')],
 'HZ-NG':[('看小院', 'refine-obs-northyard-court'), ('看雨篷', 'refine-obs-northyard-east')],
 'SS113':[('看平台', 'terrace'), ('看柱廊', 'arcade'), ('看门洞','refine-obs-extxy2-court13')],
 'SS115':[('看平台', 'terrace'), ('看柱廊', 'arcade'), ('东侧门','refine-obs-extxy2-east15')],
 'SS205':[('第一院', 'first'), ('看连廊', 'arcade')],
 'SS206':[('第一院', 'first'), ('看连廊', 'arcade')],
 'SS207':[('第二院', 'second'), ('看连廊', 'arcade')],
 'SS208':[('第三院', 'third'), ('看连廊', 'arcade')],
 'SS209':[('第四院', 'fourth'), ('看连廊', 'arcade')],
 'PT101':[('看南门','refine-obs-air-front'),('看坡道','refine-obs-air-stairs'),('看门楣','refine-obs-air-name')],
 'JK105':[('看南门','refine-obs-library-lobby'),('看坡道','refine-obs-library-arc')],
 'JK106':[('东侧门廊','refine-obs-library-east')],
 'JK107':[('看步道','refine-obs-library-west')],
 'JK108':[('看连廊','refine-obs-library-link'),('看内院','refine-obs-library-court')],
 'SH-SG':[('看草坪','refine-obs-gates-garden'),('看门墙','refine-obs-gates-screens')],
 'SH-N1':[('看街角','refine-obs-gates-north')], 'SH-E1':[('看东门','refine-obs-gates-east')],
 'SH-N2':[('看路口','refine-obs-gates-north2')], 'SH-S2':[('看路口','refine-obs-gates-south2')],
 'D3':[('看西角','refine-obs-residences-d3-turn')], 'D5':[('看连廊','refine-obs-residences-d5-west')],
 'D7':[('看雨篷','refine-obs-residences-d7-return'),('看北侧','refine-obs-residences-d7-garden')],
 'G109':[('看门廊','refine-xy-shaw-recess'),('看天井','refine-obs-history-relief'),('仰看天窗','refine-obs-history-vault')],
 'PT111':[('看北门','refine-obs-middle-gate'),('主楼东侧','refine-obs-middle-main')],
 'SH-WEST':[('第一院','first'),('第二院','second'),('第三院','third'),('第四院','refine-obs-west-pair','第四院全景'),('东梯','refine-obs-west-descent','第四院东梯'),('东廊','refine-obs-west-east-walk','地下东廊')],
 'XY-NORTH':[('东侧大台阶','refine-obs-newnorth-east'),('西侧楼梯','refine-obs-newnorth-gallery')],
 'L102':[('看南门','refine-obs-halls-south-doors'),('看北面','refine-obs-courthalls-new2'),('看石檐','refine-obs-courthalls-cornice2')],
 'JK102':[('西端入口','refine-xy-north-wing-west'),('廊下入口','refine-xy-north-wing-link'),('看东端','refine-obs-fieldmain-pavilion-n')],
 'JK104':[('西端入口','refine-xy-south-wing-west'),('廊下入口','refine-xy-south-wing-link'),('看东端','refine-obs-fieldmain-pavilion-s')],
 'PT106':[('看南门','refine-nine-door'),('看西门','refine-nine-west'),('看东端','refine-nine-east')],
 'JK217':[('看西门','libdoor'),('看南门','refine-sh-library-south')],
 'C1':[('南侧门廊','refine-hz-conference'),('行政大厅','refine-hz-administration'),('看雨篷','refine-obs-studyhall-admin'),('看馆名','refine-obs-walkhz3-letters'),('看百叶','refine-obs-walkhz3-wall'),('看坡道','refine-obs-walkhz3-turn')],
 'C5':[('看东门','c5east')],
 'ST201':[('南门雨棚','refine-obs-extsh2-canopy'),('看连桥','refine-obs-extsh2-link')],
 'R1':[('东南角','refine-obs-exthz-r1-front'),('红色入口','refine-obs-exthz-r1-middle'),
       ('北端入口','refine-obs-exthz-r1-outer')],
 'R2':[('东北角','refine-obs-exthz-r2-front'),('中段入口','refine-obs-exthz-r2-middle'),
       ('东南角','refine-obs-exthz-r2-outer'),('看院口','refine-obs-exthz-r2-court')],
 'R3':[('西北角','refine-obs-exthz-r3-front'),('黄色入口','refine-obs-exthz-r3-middle'),
       ('西南角','refine-obs-exthz-r3-outer')]
}
# Extra views stay after the original door links and never attach to a wing.
GROUNDS={
 'XY-PAVILION':[('看全亭','refine-obs-groundpav-mound'),
                 ('看匾额','refine-obs-groundpav-name'),
                 ('看屋脊','refine-obs-groundpav-roof'),
                 ('看花格','refine-obs-groundpav-seat'),
                 ('看卵石沟','refine-obs-groundpav-hollow'),
                 ('看红径','refine-obs-groundpav-path')],
 'PT104':[('看广场','refine-obs-groundvenue-arrival'),
           ('看石球','refine-obs-groundvenue-pool'),
           ('看车架','refine-obs-groundvenue-rack')],
 'PT103':[('看树池','refine-obs-groundvenue-kerb'),
           ('看停车带','refine-obs-groundvenue-parking')],
 'XY-VOLLEY-ART':[('看正面','refine-obs-groundvolley-bronze'),
                   ('看排球','refine-obs-groundvolley-gold'),
                   ('看题名','refine-obs-groundvolley-name')],
 'XY-FENG':[('看铜像','refine-obs-groundfeng-front'),
             ('看领带','refine-obs-groundfeng-suit'),
             ('看铺地','refine-obs-groundfeng-bricks')],
 'XY-POD':[('看舱体','refine-obs-groundpod-front'),
            ('看舷窗','refine-obs-groundpod-window'),
            ('看舱顶','refine-obs-groundpod-top'),
            ('看赠牌','refine-obs-groundpod-plaque')],
 'JK112':[('看草坪','refine-obs-groundpod-garden'),
           ('看采光井','refine-obs-groundpod-strips')],
 'XY-BELL':[('看石径','refine-obs-groundpod-hedge')],
 'XY-FLIGHT-ART':[('看雕塑','refine-obs-groundcourtart-garden'),
                   ('看庭院','refine-obs-groundcourtart-setting')],
 'XY-BASKET':[('看场边','refine-obs-groundlife-row'),
               ('看东门','refine-obs-groundlife-link'),
               ('看球场','refine-obs-groundlife-basket-over')],
 'XY-SPORT':[('看方钟','refine-obs-groundlife2-time'),
              ('看灯塔','refine-obs-groundlife2-light'),
              ('看弯道','refine-obs-groundlife2-north')],
 'XY-DY-GARDEN':[('看全貌','refine-obs-groundlife3-tiers'),
                  ('看花架','refine-obs-groundlife3-pergola'),
                  ('看花坛','refine-obs-groundlife3-oval'),
                  ('看台阶','refine-obs-groundlife3-arc')],
 'SS137':[('看窗组','refine-obs-groundlife4-seven')],
 'SS138':[('看窗组','refine-obs-groundlife4-eight')],
 'SS139':[('看窗组','refine-obs-groundlife4-nine')],
 'SS140':[('看窗组','refine-obs-groundlife4-ten'),
           ('看庭院','refine-obs-groundlife4-arc')],
 'SPORT-STAND':[('看座席','refine-obs-groundsh-along'),
                 ('看席间台阶','refine-obs-groundsh-steps'),
                 ('看外阶','refine-obs-groundsh-entry'),
                 ('看树带','refine-obs-groundsh2-trees')],
 'SH-SPORT':[('北侧入口','refine-obs-groundsh2-opening'),
              ('看南弯道','refine-obs-groundsh2-south'),
              ('看健身区','refine-obs-groundsh2-court')],
 'SH-WEST-GAMES':[('看篮球场','refine-obs-groundsh3-six'),
                   ('看双向篮架','refine-obs-groundsh3-double'),
                   ('看篮圈','refine-obs-groundsh3-rim'),
                   ('看球门','refine-obs-groundsh4-pair'),
                   ('看自行车','refine-obs-groundsh4-row'),
                   ('看西区','refine-obs-groundsh4-fields')],
 'NORTH-03':[('看横窗','refine-obs-groundsh4-windows')],
 'SH-BELL':[('看校训','refine-obs-groundsh5-north'),
             ('看南面','refine-obs-groundsh5-south'),
             ('看回钩','refine-obs-groundsh5-hook'),
             ('看教学楼','refine-obs-groundsh5-school')],
 'L2':[('看前庭','refine-obs-groundhz-court'),
        ('看连廊','refine-obs-groundhz-bridge'),
        ('看条纹铺地','refine-obs-groundhz-seats')],
 'HZ-S2':[('看桥栏','refine-obs-groundhz2-rails'),
           ('看桥墩','refine-obs-groundhz2-piers'),
           ('看小亭','refine-obs-groundhz2-hut')],
 'L4':[('看水道','refine-obs-groundhz3-reach'),
        ('看小桥','refine-obs-groundhz3-arch'),
        ('看台阶','refine-obs-groundhz3-steps')],
 'D1':[('看岸边','refine-obs-groundhz3-shore')],
 'L1':[('看蓝道','refine-obs-groundhz4-blue'),
        ('看外开窗','refine-obs-groundhz4-windows'),
        ('看转角','refine-obs-groundhz4-bend')],
 'L3':[('看桥下','refine-obs-groundhz4-east')],
 'A5':[('看前庭','refine-obs-groundhz5-garden'),
        ('看坐凳','refine-obs-groundhz5-seats'),
        ('看门前','refine-obs-groundhz5-entry')],
 'A3':[('看弯道','refine-obs-groundhz5-turn')]
}

SIGHTS={
 'JK204':[('看东门','refine-obs-sightsh-east-j3')],
 'JK205':[('看东门','refine-obs-sightsh-east-j4')],
 'JK206':[('看东门','refine-obs-sightsh-east-j5')],
 'XY-GREEN':[('石拱桥','refine-obs-sightbridge-lake'),('看叠水','refine-obs-sightspring-falls'),('看荷塘','refine-obs-sightislet-summer'),('看石阶','refine-obs-sightshore-curve')],
 'XY-ISLET':[('野鸭岛','refine-obs-sightislet-reed'),('看水鸟','refine-obs-sightislet-pair')],
 'XY-WEISHI':[('看木台','refine-obs-sightweishi-steps'),('红色环座','refine-obs-sightweishi-seat'),('看双圆','refine-obs-sighthill-two'),('看坡顶','refine-obs-sighthill-letter'),('楼顶视角','refine-obs-sightfan-grove')],
 'XY-PARCEL-S':[('看正面','refine-obs-sightdepot-front'),('看取件区','refine-obs-sightdepot-corner')],
 '东部附属建筑-05':[('咖啡入口','refine-obs-sightcafe-main'),('两处雨篷','refine-obs-sightcafe-pair'),('海棠园','refine-obs-sighttea-fork'),('看木台','refine-obs-sighttea-shade')],
 'L106':[('看东门','refine-obs-sightoffice-door'),('看南面','refine-obs-sightportico-front'),('看前庭','refine-obs-sightsquare-garden')],
 'XY-N-114':[('看立面','refine-obs-sightlife-bands'),('看东端','refine-obs-sightlife-lane')],
 'XY-N-WY':[('看门廊','refine-obs-sightlife2-porch'),('看坡道','refine-obs-sightlife2-ramp')],
 'SS131':[('看东面','refine-obs-sightlife3-east')],
 'SS132':[('看短翼','refine-obs-sightlife4-short')],
 'SS133':[('看遮阳板','refine-obs-sightlife4-shades'),('看转角','refine-obs-sightlife3-corner')],
 'SS134':[('看庭院','refine-obs-sightlife3-court')],
 'SS135':[('看西面','refine-obs-sightlife3-west'),('看树岛','refine-obs-sightlife4-island')],
 'SS136':[('看墙脚','refine-obs-sightlife3-plinth')],
 '西北生活区-04':[('看两楼','refine-obs-sightlife5-pair'),('看拱门','refine-obs-sightlife6-arch')],
 '西北生活区-03':[('玻璃转角','refine-obs-sightlife5-west')],
 '西北生活区-01':[('看北面','refine-obs-sightlife6-north'),('看坐凳','refine-obs-sightlife6-gate')],
 '西北生活区-09':[('看开口','refine-obs-sightlife6-open')],
 '西北生活区-13':[('看车位','refine-obs-sightlife7-pad')],
 '西北生活区-19':[('看拱棚','refine-obs-sightlife7-screen')],
 '西北生活区-21':[('看坡棚','refine-obs-sightlife7-flat')],
 'G103':[('五座拱窗','refine-obs-sightlife8-facade'),('看金字','refine-obs-sightlife8-porch'),('看花格','refine-obs-sightlife8-lattice')],
 'SH-AIR01':[('看机头','refine-obs-sightsh-glass'),('看机尾','refine-obs-sightsh-tail'),('看环路','refine-obs-sightsh-ring'),('沿路看','refine-obs-sightsh2-lane')],
 'SH-AIR02':[('看座舱','refine-obs-sightsh3-glass'),('看车轮','refine-obs-sightsh3-pair')],
 'SH-AIR06':[('北京一号','refine-obs-sightsh4-one'),('看舷窗','refine-obs-sightsh4-windows')],
 'SH-AIR07':[('看机翼','refine-obs-sightsh4-wings'),('北京五号','refine-obs-sightsh4-five')],
 'SH-AIR04':[('看窗框','refine-obs-sightsh5-frame'),('看展牌','refine-obs-sightsh5-label')],
 'SH-AIR05':[('看涂装','refine-obs-sightsh5-star'),('看圆窗','refine-obs-sightsh5-three')],
 'ST202':[('看西门','refine-obs-sightsh6-walk'),('看窗肋','refine-obs-sightsh6-ribs')],
 'SH-WEST':[('看东广场','refine-obs-sightsh7-garden'),('看指引牌','refine-obs-sightsh7-directory')],
 'SS209':[('看北门','refine-obs-sightsh7-nine'),('看门廊','refine-obs-sightsh7-door')],
 'SS208':[('看转角','refine-obs-sightsh8-corner'),('看木座','refine-obs-sightsh8-seat'),('广场一侧','refine-obs-sightsh7-pass')],
 'HZ-WET':[('看湿地','refine-obs-sighthz-front'),('看圆台','refine-obs-sighthz-deck'),('看白桥','refine-obs-sighthz2-white'),('西岸花园','refine-obs-sighthz2-garden')],
 'HZ-W3':[('看桥头','refine-obs-sighthz2-arrive')],
 'HZ-W2':[('看回环','refine-obs-sighthz2-loop')],
 'C3':[('看入口','refine-obs-sighthz3-entry'),('看玻璃','refine-obs-sighthz3-pairs'),('看侧面','refine-obs-sighthz3-return')],
 'HZ-TRACK':[('看起点','refine-obs-sighthz4-start'),('南弯道','refine-obs-sighthz4-finish')],
 'HZ-STAND':[('看座席','refine-obs-sighthz4-rows'),('看全貌','refine-obs-sighthz4-home')],
 'S4':[('看转角','refine-obs-sighthz5-corner'),('看树池','refine-obs-sighthz5-strip')],
 'S3':[('看侧巷','refine-obs-sighthz5-lane')],
 'HZ-PLAZA':[('看西庭','refine-obs-sighthz6-bend'),('看东庭','refine-obs-sighthz7-court'),('看弧阶','refine-obs-sighthz7-seats'),('看中轴','refine-obs-sighthz7-axis')],
}

def options(n):
 bid=n['id'];block=n.get('short','')
 if bid=='JK112':
  base='refine-obs-halls-';out=[]
  if block in ('','A座'):out.append(('看北门','entrance'))
  if block in ('','A座','H座'):out.append(('A/H门',base+'ah'))
  if block in ('','G座','H座'):out.append(('G/H门',base+'gh'))
  for a in 'BCDEFG':
   if block in ('',a+'座'):
    out.append(('看平台' if a=='D' else '看东门' if a in 'BC' else '看西门',base+a.lower()))
  return out if block else out+GROUNDS.get(bid,[])
 if bid=='JK201-E' and block in ('','A座','B座'):
  return [('看南门','refine-sh-main-ab','一期共用南门'),('看北门','refine-obs-guoshi-north-door','一期共用北门')]
 if bid=='JK201-W':
  if block=='C座':return [('看东侧','refine-sh-main-c')]
  if block=='D座':return [('看转角','refine-obs-guoshi-c-south')]
  if block=='E座':return [('看连廊','refine-obs-guoshi-e-passage')]
  if block in ('DS座','FS座'):return [('看楼间','refine-obs-guoshi-low-wings')]
 if bid=='NORTH-COMPLEX' and block=='北部院落':
  return [('看庭院','sh3northyard')]
 if bid=='NORTH-COMPLEX' and block=='学生11公寓':
  return [('看南门','refine-sh-11-south'),('看东端','refine-sh-11-east')]
 if bid=='PT201' and block=='综合体育馆':
  return [('看北侧外阶','refine-obs-arena-stair'),('看西侧坡道','refine-obs-arena-porch'),('看转角','sh3gym'),('看东窗','refine-obs-arena-windows')]
 if bid=='PT201' and block=='训练馆':
  return [('看两座屋顶','refine-obs-arena-roofs')]
 if block:return []
 out=[]
 if bid in SINGLE:out.append(SINGLE[bid])
 if bid in DEFAULT:out.append((DEFAULT[bid],'entrance'))
 return out+GROUPS.get(bid,[])+GROUNDS.get(bid,[])+SIGHTS.get(bid,[])

TIPS={
 'XY-VOLLEY-ART':'仅定位到游泳馆广场，雕塑点位和朝向待现场核对。',
 'XY-FLIGHT-ART':'推定在新主楼下层花园，具体位置和现状待核。',
 'XY-DY-GARDEN':'花架与广场之间有台阶，实际通行请看现场指引。',
 'SH-WEST-GAMES':'图中保留施工围挡，场地开放情况以学校通知为准。',
 'G104':'入口方向按西墙地图点推定，门面和层高为示意。',
 'G105':'北面入口参考地图点。南侧小屋仍与主楼分开。',
 'G111':'入口在东侧，南墙按公开轮廓推定，开放情况请看现场。',
 'SS111':'穿廊连接南北两侧。模型仅展示外部空间，开放情况请看现场。',
 'XY-BJ2':'雕塑在主楼前北侧，图上位置由总平图推定，与旧地图点相差约 20 米。',
 'G107':'这里是第七馆的档案外观。校图已标为规划区，请勿据此寻找现用入口。',
 **{k:'下沉庭院和柱廊按实景与模型展示，通行按现场指引。'for k in ('SS113','SS115','SS205','SS206','SS207','SS208','SS209')},
 'PT101':'学院路馆的南门朝向校园南路，石阶两侧能看到卷形石栏和坡道。参观安排以馆方通知为准。',
 'JK106':'东配楼北段的门廊朝着晨读园。南段门位仅有地图点位，实际通行请看现场标识。',
 'SH-S2':'南2门在沙航中路南端。这里与南门是两个不同的路口，通行以现场标识为准。',
 'SH-N2':'北2门在沙航中路北端。与北门分开标注，通行以现场标识为准。',
 'G109':'校史馆在逸夫科学馆内，五层设有艺术馆。天井仅展示可见局部，参观请按现场指引。',
 'JK110':'南侧有门位记录，门面与台阶按邻楼估算。',
 'G108':'这里按旧照展示第八馆。校图已标为规划区域，请勿据此寻找现用入口。',
 'G102':'屋面和东侧小院参照俯视影像。门窗与屋高为估计。',
 'XY-NORTH':'东西两侧有大台阶，四个转角处设折梯。图中只展示室外可见部分。',
 'SH-WEST':'第四院在 8、9 公寓之间。具体通行情况请看现场指引。',
 'SH-TEACH-COURT':'J0-001 至 J0-004 都定位到下沉广场，具体教室请看现场门牌。',
 'SH-RES-12-17':'大爱广场旧址在公寓施工围挡内。图中标示的是工程用地。',
 'D11':'东侧入口位于二层连廊，正对 12 号楼。',
 'D12':'西侧入口位于二层连廊，正对 11 号楼。',
 'JK214':'这里是南区 8 号实验楼。学生 10 公寓旁的八号楼是另一栋建筑。',
 'XY-BASKET':'篮球城北侧有入口，东侧金属门按闭门展示。'
}
def attach(b,labels):
 count=0
 for n in labels:
  item=b[n['id']]
  if n['id'] in TIPS:n['hint']=TIPS[n['id']]
  if n['id']=='PT201' and n.get('short')=='综合体育馆':n['hint']='咏曼剧场在北侧综合馆一层。近景展示馆外台阶和坡道，入场门请看活动通知。'
  if n['id']=='JK201-E' and n.get('short')in ('A座','B座'):n['hint']='A、B 座共用一期南北门，南门朝向天空之镜。'
  if n['id']=='JK112' and n.get('short')=='D座':n['hint']='D 座平台入口接二层步桥，与楼下道路有高差。'
  views={v[3].get('code'):v[0] for v in item.get('near') or [] if len(v)>3 and v[3]}
  entries=[]
  for row in options(n):
   label,code,*custom=row
   if code not in views:continue
   entries.append([label,code,custom[0] if custom else views[code]])
  if entries:
   assert len(entries)==len(set(t[1] for t in entries))
   n['doors']=entries
   count+=1
 return count
