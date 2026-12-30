"""Generate independent latest-only offline pages and verify archive contents."""
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
import sys,subprocess,hashlib,os,json,shutil
root=Path(__file__).resolve().parents[1]
name='北航三校区导览-V5楼名导航版.html'
archive='北航三校区导览-V5离线包.zip'
def digest(b):return hashlib.sha256(b).hexdigest()
def pack():
 subprocess.run([sys.executable,'-X','utf8','tools/build-site.py','offline-next'],cwd=root,check=True)
 out=root/'offline-next'
 files=[name,'map.html']
 note=f"""北航三校区导览 · V5 室外精修第五版
2026 年 12 月 30 日

解压后将两个网页放在一起。打开「{name}」看三维校园，打开 map.html 快速查楼。支持 WebGL 2 的近期浏览器可以离线查看。外部资料需联网。

左上角打开地标和搜索。点地标名称聚焦，点右侧箭头看详情。手机上可左右滑动近景或点「选近景」。

学院路 · 搜「粤港亭」看彩梁和卵石沟，搜「神舟返回舱」看舷窗和赠牌，搜「大运村广场」看花架。
沙河 · 搜「世纪之声」对照铜钟两侧题字，搜「西区球场」看篮球架和球门。
杭州 · 搜「L4」看白桥与水道，搜「教师发展中心」看前庭坐凳与弯道。

《永恒的搏击》和“飞翔宝宝”雕塑只有区域线索。图中位置为推定，现状待核。

点右侧「楼名」可搜分座。双击聚焦，「全景」回到全校。在学院路和沙河还可以沿 TD 线逐关查看。
「复制位置」使用网页链接，线上版本不同可能只显示楼栋。要分享本次全部近景，可将离线包发给对方。

这是非官方外景导览。建筑尺寸和细节依据公开图像估计，出入口与通行情况请以现场为准。
"""
 with ZipFile(out/archive,'w',compression=ZIP_DEFLATED,compresslevel=3)as z:
  for p in files:z.write(out/p,p)
  z.writestr('先读我.txt',note.encode('utf-8-sig'))
 with ZipFile(out/archive)as z:
  assert z.testzip() is None
  assert all(z.read(p)==(out/p).read_bytes() for p in files)
 for p in files+[archive]:
  os.replace(out/p,root/p)
 result={p:dict(sha256=digest((root/p).read_bytes()),bytes=(root/p).stat().st_size)for p in files+[archive]}
 (root/'qa/offline-files.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
 print(result)
if __name__=='__main__':pack()
