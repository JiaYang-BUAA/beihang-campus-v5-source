# 建模与复现

## 两条构建路径

| 目的 | 输入 | 命令 | 输出 |
| --- | --- | --- | --- |
| 修改前端、尝试导览 | 当前网页源码和已打包的场景快照 | `npm run build` | `dist/` |
| 修改模型、资料或入口 | 三个底模、标注、建模脚本、字体 | `python -X utf8 tools/rebuild.py` | `site-rebuild/` 和离线 ZIP |

两条路径都从 [rebuild.py](../tools/rebuild.py) 进入。前端路径使用 [snapshot](../snapshot) 的模型和楼栋信息。完整重建不读取这份快照。修改了模型后，请预览 `site-rebuild/` 里的结果。前端快照包含道路与东门修订。此前的造型依据见[第六版实景核对](sights.md)和[第五版记录](grounds.md)。

## 完整重建

参考环境为 Windows x64、Python 3.14.2、Node.js 24.18.0、esbuild 0.28.2。Python 包版本在 [requirements.txt](../requirements.txt)，Node.js 依赖在 [package-lock.json](../package-lock.json)。完整路径需要 Node.js 的 Zstandard 支持、可用的中文字体和一份独立工作目录。

在源码根目录打开 PowerShell。示例使用虚拟环境，不需要更改全局 Python 包。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm ci --ignore-scripts
.\.venv\Scripts\python.exe -X utf8 tools/rebuild.py --verify
.\.venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1 --directory site-rebuild
~~~

打开 [本机网站](http://127.0.0.1:8000/)。离线文件在项目根目录的「北航三校区导览-V5离线包.zip」，解压到同一目录后打开其中的三维页面或平面图。

**字体**　原版标牌取自 Noto Sans SC Bold，部分题字取自华文行楷。脚本默认从 Windows 字体目录读取，仓库不含字体文件。其他路径可通过环境变量指定，例如在运行脚本前设置 `$env:CAMPUS_FONT` 和 `$env:CAMPUS_MOTTO_FONT`，值为你有权使用且覆盖所需汉字的字体文件绝对路径。字体变化会影响轮廓和三角面，可能需要调整几何检查。只调试网页时，运行前端构建即可。

**核对室外精修版**　`--verify` 适用于未修改的源码。脚本按 [expected.json](../expected.json) 核对参考字体、15 个生成文件、10 个网站文件和离线包内的 3 个条目。这些摘要来自本地室外精修版，`parentRelease` 记录上轮快照版本号。系统、压缩库或字体版本变化都可能影响摘要。自行修改后去掉 `--verify`，几何、可达性和无损解码检查仍会运行。不要禁用 Python 断言。

## 以沙河 8 号实验楼为例

1. [资料记录](../evidence/site-sw-height.json)对照校图、俯视影像和斜向照片，估算各翼楼的相对高度。位置和高度均有误差。
2. [门廊对位](../tools/portal_register.py)用正面的 10 个读图点拟合相机，再用后排窗带的位置比较布局方案。原始照片的公开地址和误差保留在[对位记录](../evidence/site-eight-alignment.json)。像素偏差只能说明这个视角的吻合程度。
3. [楼体](../tools/site_southwest.py)、[灰砖门廊](../tools/site_east_portico.py)和[实验楼细节](../tools/observed_labs.py)按局部坐标生成几何。更多地标可以沿 [site_build.py](../tools/site_build.py) 中的校区列表查找。
4. 重新构建后打开 [本机的门廊机位](http://127.0.0.1:8000/#shahe/JK214?view=refine-sh-east-portal)，从同一视角检查门廊与后排窗格的前后关系。

## 模型与文件

- **底模**　学院路和沙河从 [evidence/td-base](../evidence/td-base) 开始，杭州从 [hangzhou-lite.glb.gz](../src/assets/models/hangzhou-lite.glb.gz) 开始。这里沿用项目之前的 V4 精校几何。解开 gzip 后是 glTF 二进制文件。仓库从这些底模重建 V5，未包含早期 Blender 工程。
- **标注**　[evidence](../evidence) 保留校区资料、图像来源链接、楼栋标注和参数记录。名称按楼体、分座与入口整理。模型空间使用局部米制坐标，Y 轴向上。
- **检查**　脚本回读导出的三角面，抽查楼梯、庭院、道路、植栽及门窗。记录写入 `qa/`。结果说明模型几何与指定参考的关系，无法证明地下通道当前开放。
- **发布文件**　[三维打包](../tools/pack_geometry.py) 对顶点和索引分块编码，再用 [Zstandard](../tools/pack-zstd.mjs) 压缩并[解码复核](../tools/check-lossless.mjs)。[平面图](../tools/plan_surfaces.py) 从几何提取轮廓，访问平面图无需下载三维场景。只将网站输出目录用于静态托管，保留署名和许可证。

资料及权利说明见 [NOTICE.md](../NOTICE.md)。


## 室外精修第三版

[第三版说明](courts.md)对应 `court_*.py`、`evidence/court-*.json` 与 [courts-audit.py](../tools/courts-audit.py)。重建时先更新各校区的建筑、廊桥与道路，再把标线贴合到修正后的路面。模型层检查会独立读取三角面、实例变换和动态生成的机位索引。


## 室外精修第四版

[第四版说明](walks.md)按校区列出实景和推断范围。建模入口仍在 [site_build.py](../tools/site_build.py)。每个新模块的 `build` 负责几何和近景，`catalog` 负责地标说明、轮廓或来源。[快捷入口](../tools/entrance_index.py)引用近景的稳定编号。

[walks-audit.py](../tools/walks-audit.py)会读取模型文件，核对地面、踏步、题字、树木、窗格实例和机位。三校所有旧近景的楼号、标题和相机参数与第三版清单做顺序摘要比对。报告位于 `qa/walks-audit.json`。如要单独复现，先在同一工作区完成整套重建。

[打包程序](../tools/pack_geometry.py)按校区调整大数组的分块行数。学院路使用 6,144 行，沙河使用 12,288 行，杭州使用 49,152 行。压缩不降低精度，解包后对 GLB 做整文件校验。


## 室外精修第五版

[第五版记录](grounds.md)列出实拍来源、推定点位和近景链接。建模顺序和导航入口分别见 [site_build.py](../tools/site_build.py) 与 [entrance_index.py](../tools/entrance_index.py)。地标、建筑与球场的机位共用同一套目录。与分座无直接关系的机位仅挂在楼栋本身。

[grounds-audit.py](../tools/grounds-audit.py) 按原顺序核对上版的 963 个近景、362 个快捷入口和 57 个重点地标，再从导出的 GLB 读取顶点、面和实例，检查各区的石阶、雕塑支承、窗组、过水桥和路面。执行完整构建后可查看 `qa/grounds-audit.json`。尺寸检查仅用于发现模型内部矛盾。

压缩器现在也比较向量的 16 位分组和折叠差值的 32 位排列。大数组按校区分块，学院路和沙河每块 12,288 行，杭州每块 49,152 行，末块可少于这个数。小数组保持整块。选择压缩方式不改动几何。构建时核对原生与纯 JavaScript 两条解码路径，还原的 GLB 必须与压缩前逐字节相同。


## 室外精修第六版

本轮建模模块为 `tools/sight_*.py`。按 [核对记录](sights.md) 可定位 210 个新增机位的现场依据。使用 [sights-audit.py](../tools/sights-audit.py) 验证实际模型、地点、机位、楼名入口和旧链接。对六号楼的两个旧链接先检查新的南向门廊坐标，再用 [sight_compat.py](../tools/sight_compat.py) 的对应表核对历史摘要。其余 1,083 个历史机位不经过变换。

完整重建结束后，可用已安装的 Playwright 和 Chrome 生成新旧两版的独立对照页。执行 `node tools/compare.mjs "第五版离线导览的路径.html"` 时将参数换成可信的旧文件。旧文件须支持 inspect 机位回放。程序禁用网络并校验两个模型的相机，对照结果写入 `qa/compare-poses.json`。源码不包含私人路径、上一版网页和实拍副本。


## 道路与东门修订

- [公寓支路](../tools/shahe_lanes.py)沿原图中的道路轴线布置。原先北段与门前铺地共用普通着色面，后来增建的南段使用沥青，旧版道具检查漏掉了铺装上的灯杆。修订后南北段共用路面材质，道路穿过 3、4 公寓之间的广场，花箱、庭院灯和自行车留在两侧。
- [西区道路](../tools/shahe_west_road.py)保留三条路原有的方向和路幅，用相切圆弧衔接食堂旁的斜路、北侧横路与球场外的南北路。两处丁字路口的路缘沿外侧转弯，标线在交叉口收住。转弯半径和铺地尺寸依据模型估计。
- [路灯检查与修整](../tools/lamp_clearance.py)区分底模中分散在不同材质里的灯杆、灯头和后来添加的整灯实例。三校区共清理 33 组与路侧新灯重复的车道旧灯。另将学院路两盏、沙河两盏路灯和公寓前两盏庭院灯调至路外。
- [三、四、五号教学楼东门](../tools/shahe_east.py)保留原本面向博苑或连廊的门。临路侧另有入口由校内反馈确认，东面玻璃带的位置沿用[沙河底模](../evidence/td-base)中的立面。每栋采用各自的窗间距和人行道进深，门宽、四扇玻璃门、檐口与四级踏步均为近似。门扇与把手沿用相邻教学楼已有的建模构件，开放情况以现场为准。

完整重建会运行 [street-audit.py](../tools/street-audit.py)，从成品模型核对灯杆与灯头配对、灯座与路面的相交关系、三栋教学楼的东门玻璃和踏步，并在东区公寓道路的纵横剖面采样。西侧路口的曲线、路缘和标线检查见 [ground-sh-audit.py](../tools/ground-sh-audit.py)。这两项检查用于发现模型穿插与断面错误，不表示实际通行条件。
