# 北航三校区导览 · V5 室外精修第六版 · 道路与东门修订

[在线导览](https://jiayang-buaa.github.io/beihang-campus-v5/) · [沙河平面图](https://jiayang-buaa.github.io/beihang-campus-v5/map.html#shahe) · [上版实景核对](docs/sights.md) · [建模与复现](docs/modeling.md) · [资料和许可](NOTICE.md)

沙河东区公寓前的车道已贯通，西区食堂和球场旁的两处路口也接上了。搜「三教东门」「四教东门」或「五教东门」，选中教学楼后点「看东门」。东侧有门来自校内反馈，具体开间、门扇和踏步按已有立面估计。原有 1,295 个近景地址保留，新增 3 个东门近景。

![公寓支路、西区路口、四号教学楼东门同机位对照](docs/shahe-roads.jpg)

| 校区 | 楼名与地标标签 | 近景链接 | 本地运行后试一试 |
| --- | ---: | ---: | --- |
| 学院路 | 315 | 598 | [办公楼南侧前庭](http://127.0.0.1:8000/#xueyuan/L106?view=refine-obs-sightportico-front) |
| 沙河 | 102 | 423 | [三教东门](http://127.0.0.1:8000/#shahe/JK204?view=refine-obs-sightsh-east-j3) · [四教东门](http://127.0.0.1:8000/#shahe/JK205?view=refine-obs-sightsh-east-j4) · [五教东门](http://127.0.0.1:8000/#shahe/JK206?view=refine-obs-sightsh-east-j5) |
| 杭州 | 64 | 277 | [从西河看湿地园](http://127.0.0.1:8000/#hangzhou/HZ-WET?view=refine-obs-sighthz2-garden) |

两处雕塑只确认到区域。《永恒的搏击》在校方介绍中位于游泳馆广场，“飞翔宝宝”见于新主楼图集。图中具体位置、朝向和现状待核实。

## 本地运行

需要 Node.js 与 npm、Python 3.10 或更高版本。前端构建只用 Python 标准库和 esbuild，三维页面需要支持 WebGL 2 的浏览器。仓库自带三个校区的模型快照，不用安装建模依赖或字体。

解压本次源码，进入包含 `package.json` 的目录。

~~~sh
npm ci --ignore-scripts
npm run build
npm run serve
~~~

打开 [本机导览](http://127.0.0.1:8000/)，点「楼名」搜索「新主F」，选中后点「看西门」。打开 [本机平面图](http://127.0.0.1:8000/map.html) 可以直接查楼。按 Ctrl+C 停止服务。

若只需要三个独立的 GLB，在项目根目录运行 `node tools/export-glb.mjs`。脚本从 `snapshot/` 解码到 `build/glb/`，逐个校验文件摘要。它只需要 Node.js，模型的特殊材质和实例要求见[室外精修说明](docs/exterior.md)。

如果系统用 `python3` 启动 Python，在安装 npm 依赖后分别执行 `python3 -X utf8 tools/rebuild.py --web` 和 `python3 -m http.server 8000 --bind 127.0.0.1 --directory dist`。

## 如何修改

| 需要改的内容 | 从这里开始 |
| --- | --- |
| 页面、视角和交互 | [页面模板](src/index.html)、[样式](src/style.css)、[三维查看器](src/app.js) |
| 楼名与分座、入口机位 | [楼名生成](tools/names.py)、[入口索引](tools/entrance_index.py)、[交互逻辑](src/navigation.js) |
| 建筑细节、场地与 TD 线 | [建模顺序](tools/site_build.py)、[几何工具](tools/sitekit.py)、[体能锻炼走廊](tools/td_build.py) |
| 平面图 | [地面轮廓提取](tools/plan_surfaces.py)、[平面图交互](tools/plan.js) |
| 模型传输 | [顶点重排](tools/vertex_order.py)、[分块编码](tools/pack_geometry.py)、[压缩](tools/pack-zstd.mjs)、[解码](src/unpack.js) |

改网页后重跑 `npm run build`，产物在 `dist/`。改建模脚本或资料后，按[完整重建说明](docs/modeling.md)生成 `site-rebuild/` 和离线包。部署时只发布所选输出目录的内容。自建镜像要同步修改 [locationLink()](src/app.js) 里的分享地址。

## 版本与复核

本次在第六版 `603ec4e` 基础上修正三校区的路灯与沙河的路口和东门。项目基于[原发布版 c50b1c7](https://github.com/JiaYang-BUAA/beihang-campus-v5/commit/c50b1c782acfa8896ac8080a7952bf3c5f182a2f)和[开源工程 ec45e0a](https://github.com/JiaYang-BUAA/beihang-campus-v5-source/commit/ec45e0a9068daa0add0db3c6d9c31627c7cfe1f2)。[公共导览](https://jiayang-buaa.github.io/beihang-campus-v5/)由独立仓库发布，近景和模型可能不同。在刚解压的本地版本中运行 `npm run verify`，可对照 [expected.json](expected.json) 检查 10 个网站文件。自行改动后请使用普通构建命令。

如发现位置或外观有误，欢迎在 [Issues](https://github.com/JiaYang-BUAA/beihang-campus-v5-source/issues) 留下校区、楼名、视角链接和可公开的参考出处。请勿上传含个人隐私的照片。

## 许可

项目原创导览与建模代码采用 [MIT](LICENSE) 协议。第三方库、校园模型、资料及图片的权利范围见 [NOTICE.md](NOTICE.md)。地图资料含 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。建筑尺寸和外观包含估算，通行请以现场指引为准。
