# V5 室外精修第三版

本版沿用第二版的底模和全部 762 个近景链接。两个连廊现在可以直接按名称查找。部分尚未拍清的楼栋背面沿用历史资料。模型用于辨认建筑外观，具体门位、通行条件和高差以现场为准。

![三校区上版及本版对照](courts-compare.jpg)

## 学院路

- 一、二、四号楼的窗格、竖牌、门上横枋和挑檐分别对照[北航一、二号楼修缮实拍](https://www.thepaper.cn/newsDetail_forward_34327133)和[四号楼竣工图文](https://zwb.buaa.edu.cn/info/1538/5263.htm)。二号楼采用修缮后的连续短窗。四号楼保留红色方格。
- 三号楼按[总务部实景](https://zwb.buaa.edu.cn/info/1298/3244.htm)调整。中段四层、两翼三层，各自收顶，旧屋面不再悬空。档案里的楼牌能读清楼号，小印章只留轮廓。
- 横廊按各自两端的教学楼墙面定位。沿主南、主北的两条架空廊补足柱脚和拱券，桥墩避开车道。一号楼西翼外的旧窗片同时移除。[定位记录](../evidence/court-link.json)
- 五号楼与第一馆之间补采光顶、低屋面、花境与折面木坐凳。参照[总务部竣工照](https://zwb.buaa.edu.cn/info/1289/3243.htm)、[落成时照片](https://www.thepaper.cn/newsDetail_forward_9685220)及两期屋顶影像。采光顶只做可见外壳。[庭院记录](../evidence/court-garden.json)
- [南区食堂](../evidence/court-life.json)、[2、4、9 公寓](../evidence/court-life2.json)和[北区食堂及 1、10 公寓](../evidence/court-life3.json)分别核对门位、短翼、窗带和院内步道。经遮挡的窗数、楼前植物和门棚细节以同组实景估计。

## 沙河

[2 号实验楼](../evidence/court-sh.json)调整侧厅和转角踏步。[5 至 7 号楼](../evidence/court-sh2.json)的横窗、车架、端墙与檐高分别处理。[8 号实验楼](../evidence/court-sh3.json)北侧门洞移开原来挡路的柱子，台阶转入侧面，外梯保留原有 17 级。可在[校方招生全景](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110358)切到实验楼一带比对。

[西端退台与窗带](../evidence/court-sh4.json)参考既有校园的斜俯背景、卫星图与西侧花园全景。项目合成图中的拟建部分未用作实景依据。西端高度为估计，1、9、10 号楼缺少可靠的新背面资料，沿用上版。

## 杭州

[北区食堂](../evidence/court-hz.json)细化折面、方孔和露台。[音乐厅](../evidence/court-hz2.json)与[医务中心](../evidence/court-hz3.json)增加坡道和门窗细部。门楣使用能清楚辨认的名称，仍可搜索旧称“医疗中心”。[北广场](../evidence/court-hz4.json)补宽阶、下沉空间边缘、玻璃门架和三角撑。红心字牌在[两个全景机位](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110397)中出现，无法确认长期陈设。

## 核验

按[构建说明](modeling.md)生成完整场景后，运行 `python -X utf8 tools/courts-audit.py` 可回读本版 GLB。报告写入 `qa/courts-audit.json`。核验项目包括门廊、柱脚、楼顶、坡道、庭院、玻璃分格和[路面标线](../evidence/court-markings.json)。检查关注模型内部的一致性，不能据此确认测量精度。

本版对照页使用两轮三维模型渲染。完整构建后，若已安装 Playwright 和 Chrome，可在项目根目录运行 `node tools/compare.mjs "上一版离线三维网页的路径"`，使用本人信任且支持检查模式的本地网页。93 个机位分别以 1440 × 900 同角度渲染，生成的对照页与本版离线三维页放在同一文件夹。模型数据、图片与第三方材料的权利范围见 [NOTICE](../NOTICE.md)。
