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
 note='解压后将两个网页放在同一个文件夹中。打开「'+name+'」看三维全景，或打开 map.html 快速查楼。\\n\\n三维导览默认收起左上角面板，点击左上角菜单可查找地标。再点当前校区回来，点右侧「全景」看整个校园。搜「新北」「西区公寓」「篮球场」可查看院落与运动区。点楼名搜「新主F」可直接看西门，国实楼 A、B 座可选择共用的南门和北门。J0-001 至 J0-004 定位到教学楼下沉广场。杭州 D11、D12 的入口近景位于二层平台。搜「八号实验楼」「实验楼9」「实验十」可查看沙河最南侧实验楼。搜「校史馆」可看逸夫科学馆天井和弧形天窗，搜「咏曼剧场」可看沙河综合馆外阶。搜「北航附中」可查看校门和主楼东侧，搜「附中篮球场」可看东院三片球场。搜「绿园」可看荷花和白石桥，搜「南湖」能看到沙河校训树，搜「印象园」可看杭州的临水台阶。在沙河馆室外展区的详情里点「换展品」，可以查看北京一号和北京五号。手机上可左右滑动近景按钮，角度较多时可以直接点「选近景」。点「复制位置」可分享当前建筑和近景的网页版链接。校门、台阶和下沉空间的暗段按公开资料估计。是否可以通行请以现场为准。\n\n点右侧「楼名」，输入新主A、国实DS、J3 等关键词定位。选中楼群后可切换分座。双击楼体可放大，点「全景」回到整个校园。\n\n在学院路或沙河点「TD 线 · 体能锻炼走廊」，可在底部选择入口、十关和出口。「TD 线」按钮回到全线。平面图可搜索 TD 线，点「看十关」进入三维。平面图也能看道路、水岸和桥，选中楼名后可从入口按钮进入三维近景。\\n\\n请用支持 WebGL 2 的近期浏览器打开。三校区的地图和模型可离线使用，外部资料链接需联网。\\n\\n本项目为非官方导览，位置为模型示意，入口和通行情况以现场指引为准。'
 note=note.replace('\\n','\n')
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
