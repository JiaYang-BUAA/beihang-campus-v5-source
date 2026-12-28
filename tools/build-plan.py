from pathlib import Path
import sys
if '--web' in sys.argv:
 def plan_data():
  return get('snapshot/plan.json')
else:
 from plan_surfaces import plan_data
r=Path(__file__).resolve().parents[1];d=r/'build'
def get(file):return (r/file).read_text('utf8')
s=get('src/index.html')
head=s.split('<script type="importmap">')[0].replace('北航三校区 · V5 楼名导览','北航三校区 · V5 轻量平面图')
header=s[s.index('<header'):s.index('<div class="site-views">')].replace('href="#xueyuan"','href="./"').replace('3D CAMPUS EXPLORER','V5 · 轻量平面图')
nav=s[s.index('<!-- navigation-ui -->'):s.index('<!-- /navigation-ui -->')]
controls=s[s.index('<button id="names"'):s.index('<button id="top"')]
script=get('src/navigation.js').replace('export function','function')
app=get('src/app.js')
norm=app[app.index('  function norm('):app.index('  function refreshResults')]
html=head+"""<style>
#plan-canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:none;cursor:grab}#plan-canvas:active{cursor:grabbing}
#viewer #name-bar{left:14px;width:min(375px,calc(100% - 80px))}#viewer #name-matches{left:0;width:100%}
#viewer .view-tools #zoom-in,#viewer .view-tools #zoom-out{display:block;height:43px}
#scale{position:absolute;bottom:12px;left:14px;font-size:10px;border-bottom:2px solid #265447;white-space:nowrap}
#north{position:absolute;top:84px;left:16px;color:#155b4a;text-align:center;font-size:12px;pointer-events:none}
#name-card:not([hidden])~#scale{display:none}
@media(max-width:650px){#scale{bottom:55px}}
</style></head><body><div class="app">"""+header+"""<a id="to3d" class="quick-map" href="./">三维导览 ↗</a></header>
<main id="viewer"><canvas id="plan-canvas" aria-label="楼栋、道路与水岸示意图，可拖动、双指缩放"></canvas>"""+nav+"""
<div id="north">↑<br>北</div><div id="scale"></div>
<div class="view-tools">"""+controls+"""<button id="zoom-in" aria-label="放大">＋</button><button id="zoom-out" aria-label="缩小">−</button></div>
</main><footer><span>北航三校区 · V5</span><span>道路与水岸为模型示意 · 通行请以现场为准</span></footer></div>
<script type="application/json" id="plan-data">"""+plan_data().replace('<',r'\u003c')+"""</script><script>
"""+script+'\n'+norm+'\n'+get('tools/plan.js')+'\n</script></body></html>'
(d/'map.html').write_text(html,encoding='utf8')
