# 三校区室外精修第六版

2026 年 12 月 30 日 · 基于第五版 `7f89a14`

![三个校区的同机位前后对照](sights-compare.jpg)

## 这一轮主要改了什么

| 校区 | 重点 | 新近景 | 新快捷入口 |
| --- | --- | ---: | ---: |
| 学院路 | 办公楼、校友之家、海棠园、绿园、唯实园和住宅区 | 119 | 44 |
| 沙河 | 航空航天博物馆露天展区、西区食堂和公寓 | 51 | 23 |
| 杭州 | 湿地园、教学一号楼、运动场和南广场 | 40 | 20 |

### 学院路

**办公楼正门在南面。** 对照[办公楼全景](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110289)和[校方建筑图](https://news.buaa.edu.cn/info/1010/51874.htm)，面对门廊时，左侧是西小楼，右侧是东小楼。转身能看见综合服务大厅的门牌。[北航校园卡指引](https://cce.buaa.edu.cn/info/1020/1144.htm)将其列在八号楼。楼体平面仍向北开口，带金字和山花的门廊已移至南侧。门前石地接到两座小楼之间的步道。两个旧分享标识 `xy3office`、`refine-xy-office-north` 仍可用，后者的按钮改叫「看正门」。

从[海棠咖啡全景](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110290)沿灰砖路回望，可数出办公楼东面四排窗。正门中段仍按五排窗处理。西翼保留原有高度估计。[艺文雅苑旧照](https://news.buaa.edu.cn/info/1002/18854.htm)与[总务部场地说明](https://zwb.buaa.edu.cn/info/1193/4622.htm)共同支持海棠园的位置。两处雨篷、窗格、竖格栅、木台和庭院按外观建模。八号楼本轮只补了服务大厅名称和所在楼栋的说明。

[校友之家全景](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110330)与[校方工程照片](https://zwb.buaa.edu.cn/info/1361/3983.htm)用于校正五组拱窗与西起第二跨的门廊。绿园重做了[石桥与叠水](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110298)，补入[野鸭岛和芦苇](https://news.buaa.edu.cn/info/1009/60241.htm)。唯实园的弧形木台和环座结合[屋顶俯拍](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110310)与园内视角定位。[快递站旧照](https://news.buaa.edu.cn/info/1010/39319.htm)用于重建棚顶、门面及取件柜。岛上水鸟、花园设施、活动陈设与商家标识均按可见资料示意。

### 沙河与杭州

沙河依据[露天展区照片](https://news.buaa.edu.cn/info/1002/64648.htm)和[西区食堂全景](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110382)等资料修正运八前窗、尾部及园路，补全北京一号、北京五号等展机和公寓入口。学生 10 公寓屋顶原有三块墙材表面与屋面完全重合，现逐面核对后保留屋面。

杭州结合[湿地园全景](https://www.720yun.com/vr/b9ejzgwnvv6?s=15110446)、[设计方实景与总图](https://www.henn.com/en/project/hangzhou-international-innovation-institute)及[中央组团照片](https://www.gooood.cn/hangzhou-international-innovation-institute-of-beihang-university-by-henn.htm)校正岸边弧台、白桥、园路和水岸。补充师生服务大厅入口、场地标线、西看台、南广场弧阶和树池。

## 怎么看对照

打开同目录下的「北航三校区导览-V5外景前后对照.html」。可按楼名检索，拖动分隔线切换第五版和第六版。点「核对依据」查看方向与估算范围，点「进入三维」回到该机位。可分享的页面不内嵌第三方照片。

同一机位指前后两版模型共用相机位置、目标和视场角。实景原图的时间、镜头和裁切可能不同，仅作并排参考。每条记录在 `evidence/sight-*.json` 中保留链接、观察部位和限制。室外模型不表示实时营业、道路开放或无障碍通行情况。

## 验证

执行 `python -X utf8 tools/rebuild.py --verify` 复核完整构建。[专项检查](../tools/sights-audit.py)覆盖所有旧链接、校正的两个机位、87 个新快捷入口及三校区的导出几何。检测重合面时按网格比较三个顶点的坐标，包含反向三角面。只排查完全相同的三角面，不据此保证任何设备和视距下均无闪烁。更多复现步骤见[建模说明](modeling.md)。
