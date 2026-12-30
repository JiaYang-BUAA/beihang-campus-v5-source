# 许可与资料来源

本项目为个人制作的非官方导览，与学校官方发布渠道独立。图中建筑、道路、入口及展品由公开资料近似重建。现场开放情况、位置与尺寸可能有变化。

## 代码

Copyright (c) 2026 JiaYang-BUAA。项目原创的 JavaScript、HTML、CSS、Python 及构建脚本采用 [MIT License](LICENSE)。使用或分发这些代码时，请保留版权与许可声明。下面列出的第三方组件、数据、模型和图像分别处理。

- Three.js r180 及随附的 OrbitControls、GLTFLoader、BufferGeometryUtils。Copyright © 2010–2025 three.js authors，见 [Three.js MIT 声明](src/assets/vendor/THREE-LICENSE.txt)。
- fzstd 0.1.1。Copyright (c) 2020 Arjun Barrett。项目使用[解码器的适配版本](src/assets/vendor/fzstd.js)，保留 [fzstd MIT 声明](src/assets/vendor/FZSTD-LICENSE.txt)。
- 随附的 [Noto CJK 声明](src/assets/vendor/SHAHE-TEXT-LICENSE.txt)保留上游字体和打包信息。完整重建用到的系统字体请另行依法取得。构建工具及 Python 依赖各自适用对应的上游许可。

## 模型、地图和图像

`evidence/`、`snapshot/`、`src/assets/models/` 中的底模、几何、地图、雕塑、标注和资料，以及文档截图不在本项目的 MIT 代码授权范围内。归属原权利人的权利仍由其保留。仓库中的资料随工程提供，便于复现与核对。若要另行使用或分发这些内容，请分别核对适用的许可及授权。

- 三维导览及平面图参考 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，OSM 数据按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。使用相关数据时须保留署名并遵循许可中关于数据库及衍生数据库的规定。
- 轮廓、场地和相邻关系参考 Esri World Imagery、Wayback 历史影像及对应影像供应方（含 Vantor）。校图来自北京航空航天大学的[学院路校区](https://www.buaa.edu.cn/xygk/xydt1/xylxq.htm)、[沙河校区](https://www.buaa.edu.cn/xygk/xydt1/shxq.htm)与[杭州国际校园](https://www.buaa.edu.cn/xygk/xydt1/hzgjxy.htm)。
- 建筑细节参考北航总务部、校方新闻、校园全景、公开照片和设计单位资料。示例包括[沙河主楼](https://zwb.buaa.edu.cn/info/1252/3987.htm)、[HENN](https://www.henn.com/en/project/hangzhou-international-innovation-institute)和 [sbp](https://www.sbp.de/en/project/hangzhou-international-innovation-institute/)。摄影资料包含 Wikimedia Commons 上 [HoweyYuan 的沙河主楼](https://commons.wikimedia.org/wiki/File:Main_building_of_Beihang_University_Shahe_Campus.jpg)及 [BoyuZhang1998 的一号教学楼](https://commons.wikimedia.org/wiki/File:No.1_Teach_Bldg_BUAA_Shahe.jpg)等。照片许可见各原始页面。
- 第六版核对照片和资料见[实景核对记录](docs/sights.md)及 `evidence/sight-*.json`。北航及相关机构的全景、档案照片、设计方图片和 Esri 影像各由原权利人享有权利。源码中的前后对照图仅取自导览渲染。体验包仅保存模型截图和可点击的公开资料链接。请勿将单独用于本机比对的实景缓存并入发布材料。
- 第五版新增的场地和公共艺术品说明见[实景核对记录](docs/grounds.md)及 `evidence/ground-*.json`。其中包括[北航党委宣传部的雕塑介绍](https://xcb.buaa.edu.cn/info/1032/1293.htm)、[校园图集](https://www.sohu.com/a/549932669_121124011)、[校园全景](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110397)和 [HoweyYuan 在 Wikimedia Commons 发布的沙河校区照片](https://commons.wikimedia.org/wiki/File:Campus_view_of_Beihang_University_Shahe_Campus.jpg)。原作品、雕塑、吉祥物造型、题字及摄影的权利归各自权利人，MIT 代码许可不含这些权利。文档使用本项目渲染画面。
- 第四版道路、门廊和屋面参考[北航校园全景](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110279)、[校园图文](https://www.thepaper.cn/newsDetail_forward_7564307)、[杭州国际校园试运行资料](https://h3i.buaa.edu.cn/info/1253/1512.htm)及公开的物业、酒店、大厦外景。各图的链接、可见部位与推定范围见[第四版记录](docs/walks.md)及 `evidence/walk-*.json`。文档对照图由模型渲染，未嵌入外部实拍。
- [基础资料](evidence/base.json)中的 SZ 和 SKY 分别对应[神舟雕塑](https://m.thepaper.cn/newsDetail_forward_12729663)及[刘大顺创作的《仰望星空》主题浮雕](https://m.thepaper.cn/newsDetail_forward_2522543)的几何示意。作品、校名、标识、照片及其他第三方材料的权利均未通过 MIT 转授。

各楼的来源、观察范围与推断限制可以在三维页面的「来源」中查看。原始卫星图、外部实拍照片、系统字体、影片与配乐均未随本仓库分发。

- 第三版的新增外景与标线记录见[第三版说明](docs/courts.md)和 `evidence/court-*.json`。对照图来自本项目两个版本的三维模型。同机位对照不包含原始实拍和卫星图。招生全景、校方发布图片及建筑标识均保留原权利。
