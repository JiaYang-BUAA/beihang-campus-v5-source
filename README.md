# 北航三校区导览 · V5

[打开三维校园](https://jiayang-buaa.github.io/beihang-campus-v5/) · [轻量平面图](https://jiayang-buaa.github.io/beihang-campus-v5/map.html) · [建模与复现](docs/modeling.md) · [资料和许可](NOTICE.md)

从学院路新主楼的 F 座西门，到沙河国实楼和杭州国际校园的大屋盖。这个非官方项目用 Three.js 在浏览器里展示三个校区，支持按楼名、简称和分座查找地点，在三维场景和平面图之间切换，也可以分享特定的近景机位。

[![学院路校区。左侧是新主楼，前方是老主楼和东门](docs/overview.jpg)](https://jiayang-buaa.github.io/beihang-campus-v5/)

| 校区 | 楼名与地标标签 | 近景链接 | 试一试 |
| --- | ---: | ---: | --- |
| 学院路 | 304 | 242 | [新主楼 F 座西门](https://jiayang-buaa.github.io/beihang-campus-v5/#xueyuan/JK112?view=refine-obs-halls-f) |
| 沙河 | 102 | 234 | [国实楼北门](https://jiayang-buaa.github.io/beihang-campus-v5/#shahe/JK201-E?view=refine-obs-guoshi-north-door) |
| 杭州 | 64 | 133 | [中央大屋盖天窗](https://jiayang-buaa.github.io/beihang-campus-v5/#hangzhou/ROOF?view=refine-obs-hz-well) |

## 本地运行

需要 Node.js 与 npm、Python 3.10 或更高版本。前端构建只用 Python 标准库和 esbuild，三维页面需要支持 WebGL 2 的浏览器。仓库自带三个校区的模型快照，不用安装建模依赖或字体。

~~~sh
git clone https://github.com/JiaYang-BUAA/beihang-campus-v5-source.git
cd beihang-campus-v5-source
npm ci --ignore-scripts
npm run build
npm run serve
~~~

打开 [本机导览](http://127.0.0.1:8000/)，点「楼名」搜索「新主F」，选中后点「看西门」。打开 [本机平面图](http://127.0.0.1:8000/map.html) 可以直接查楼。按 Ctrl+C 停止服务。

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

本仓库对应[线上发布版本 c50b1c7](https://github.com/JiaYang-BUAA/beihang-campus-v5/commit/c50b1c782acfa8896ac8080a7952bf3c5f182a2f)。在空白工作目录克隆后运行 `npm run verify`，可对照 [expected.json](expected.json) 检查 10 个网站文件。修改后应使用普通构建命令，避免用原版文件摘要来验收新内容。

如发现位置或外观有误，欢迎在 [Issues](https://github.com/JiaYang-BUAA/beihang-campus-v5-source/issues) 留下校区、楼名、视角链接和可公开的参考出处。请勿上传含个人隐私的照片。

## 许可

项目原创导览与建模代码采用 [MIT](LICENSE) 协议。第三方库、校园模型、资料及图片的权利范围见 [NOTICE.md](NOTICE.md)。地图资料含 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。建筑尺寸和外观包含估算，通行请以现场指引为准。
