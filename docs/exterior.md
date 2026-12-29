# 三校区室外模型 · 2026 年 12 月 29 日

本地版本保留三个校区的开场镜头、470 个楼名与地标标签、609 条已有近景链接。27 个地点的详情页新增 79 条近景链接，对应 77 个新增机位。学院路的两组临院视角既可从公寓详情打开，也可从新北宿舍下沉庭院打开。

## 校图、影像与实景

使用[学院路校图](https://www.buaa.edu.cn/xygk/xydt1/xylxq.htm)、[沙河校图](https://www.buaa.edu.cn/xygk/xydt1/shxq.htm)和[杭州校图](https://www.buaa.edu.cn/xygk/xydt1/hzgjxy.htm)核对楼名和相邻关系。竖直影像提供屋面与道路的平面参照，地面全景和照片补立面细节。下列记录包含原图出处、可见特征和推定范围。

| 地点 | 模型变化 | 对照资料与本地记录 |
| --- | --- | --- |
| 学院路新主楼 | 用两期影像分别对齐屋顶外轮廓。A、G 各两井，B、C、E、F 各一井，低层裙房六井。保留 D 座退台。补 H 段分带和东立面百叶、灯、路及车架。 | [历史影像](https://livingatlas.arcgis.com/wayback/#active=56102&mapCenter=116.34564%2C39.97898%2C18) · [总务部照片](https://zwb.buaa.edu.cn/info/1167/2245.htm) · [屋面记录](../evidence/roof-xueyuan.json) · [东立面记录](../evidence/frontage-xueyuan.json) |
| 晨兴音乐厅、如心楼、校医院 | 三道拱门上方改为三大六小两层拱窗。细化弧形幕墙、圆柱、金字门楣、通长窗带和玻璃雨棚。 | [校方合影](https://transportation.buaa.edu.cn/info/1015/2469.htm) · [如心楼](https://riae.buaa.edu.cn/info/1032/3139.htm) · [三栋记录](../evidence/exterior-xy.json) |
| 新北公寓 | 去除 12 公寓边缘悬空的窗片和腰线。13 公寓打通架空门洞，顶面补方格梁。15 公寓保留连续窗列，修正院侧与临街侧的差异。补东侧铺地与通路。 | [总务部建设图集](https://zwb.buaa.edu.cn/info/1308/3500.htm) · [生活区全景](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110279) · [公寓记录](../evidence/exterior-xy2.json) |
| 沙河 8、9、10 号实验楼 | 8 号楼校对两列采光带。9 号楼高跨按两排各四组、东翼按三排各两组重新对齐，修正天窗伸出屋面的情况。10 号楼修正分段平顶与折坡交界。 | [总务部航拍](https://zwb.buaa.edu.cn/info/1398/4253.htm) · [读图点与影像出处](../evidence/lab-roofs-shahe.json) |
| 国实楼、天空之镜 | 调整一期南门上方幕墙、侧窗和玻璃采光顶。南池按 200 个喷头对位，新增喷泉和北端跌水定格。静水、池底仍可查看。 | [校方水景图集](https://m.thepaper.cn/newsDetail_forward_4264557) · [HoweyYuan 正面照](https://commons.wikimedia.org/wiki/File:Main_building_of_Beihang_University_Shahe_Campus.jpg) · [记录](../evidence/mirror-shahe.json) |
| 沙河西区一至四号楼、八号楼和东区食堂 | 补竖向双层窗组、宽凹廊、裙房与连桥。八号楼为校区服务中心，单独处理立面、旗杆和铜牌。食堂细化南雨棚及通向门诊部的连桥。 | [北航总务部](https://zwb.buaa.edu.cn/info/1190/3952.htm) · [一至四号楼](../evidence/exterior-sh.json) · [生活区](../evidence/exterior-sh2.json) |
| 杭州科研一至三号楼 | 按九处门前实景区分穿孔板、竖肋、板墙和门扇相对位置。移除科研二号楼院口的误接墙体，重建三处院口的石阶和高台。 | [杭州校区全景](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110397) · [科研楼记录](../evidence/exterior-hz.json) |
| 杭州中央广场 | 修正科教美育中心的银色折边、教学四号楼的南面窗带和屋盖倒影。重接中庭路与环路的四处转角。 | [sbp](https://www.sbp.de/en/project/hangzhou-international-innovation-institute/) · [HENN](https://www.henn.com/en/project/hangzhou-international-innovation-institute) · [幕墙与道路](../evidence/central-hangzhou.json) |
| 杭州运动场 | 西看台增加八个桅杆和弧形膜篷，调整跑道缓冲带与沿河步道。北区按 12 篮球、3 网球、6 排球和 2 足球场校正场坪、网柱与围网。 | [校方场馆照片](https://h3i.buaa.edu.cn/info/1253/1509.htm) · [西看台](../evidence/exterior-hz2.json) · [北区场地](../evidence/exterior-hz3.json) |

**精度范围**　各处照片拍摄时间不同。能看清的外轮廓、开口和窗列按图定位。新主楼钢梯的完整朝向和井深、遮挡面、局部高差、门扇数量与绿化属近似表达。喷泉的排列和水高按图估计，展示的是一个静止瞬间。未根据招标公告推断后续改造结果，未增加室内房间或导航路线。通行情况以现场为准。

## 获取模型

在源码根目录运行 `node tools/export-glb.mjs` 从快照恢复 GLB。若已修改模型并完成[完整重建](modeling.md)，用 `node tools/export-glb.mjs build` 导出刚生成的几何。两个命令都写入 `build/glb/`。导出脚本按字节摘要核查模型包和解码结果。

| 文件 | 三角面数，含实例 | 实例数 | 浏览器模型包字节数 |
| --- | ---: | ---: | ---: |
| xueyuan.glb | 5,450,031 | 12,292 | 5,835,477 |
| shahe.glb | 5,854,370 | 8,207 | 5,755,274 |
| hangzhou.glb | 2,346,387 | 6,665 | 3,161,537 |

GLB 以米为单位，Y 轴向上，三个校区分别使用独立局部坐标。树木和路灯等使用 `EXT_mesh_gpu_instancing`。检查工具需支持这一扩展。GLB 内含网格、顶点颜色、材质和嵌入图像。导览的水面和玻璃反射、树冠着色、喷泉开关、楼名及相机逻辑由网页提供。另见[资料和许可](../NOTICE.md)。

## 再现对照与验证

- 完整重建包含[外景检查](../tools/exterior-audit.py)。它会从 GLB 读取三角面和实例，检验井口是否透空、采光带是否越界、喷头与喷泉是否对应、外墙分格与道路接点是否连续。导出时仅在同一材质内剔除顶点编号和绕序都一致的重复面。[场地检查](../tools/site-audit.py)会独立核查生成的面索引。
- 本地导入测试使用 Blender 5.2.2 LTS。在三个空场景中分别导入，检查边界和实例位置，容差为 0.002 米。三角面数、网格对象数、材质分配与嵌入贴图数量均与 GLB 相符。容差只用于检查文件转换。
- 同机位对照是可选产物，日常浏览不会加载。先完成完整重建，另备一份带 `inspect` 接口的上一版离线三维网页。对照工具使用本机 Chrome 和 Playwright，本次使用 Playwright 1.63.0。将其装在本地工具环境或将其所在的模块目录加入当前进程的 `NODE_PATH` 后，运行 `node tools/compare.mjs "上一版网页路径.html"`。两版分别在离线浏览器中加载，固定画布为 1440 × 900，使用相同视场角、观察点与目标点。运行结果保存到项目根目录的对照网页和 `qa/compare-poses.json`。外部资料需要联网。
- 将对照网页和本次三维网页放在同一目录，可从各张对照图直达对应的三维场景。图中两边均为模型渲染。原始实拍、卫星图及字体文件不随源码分发。
