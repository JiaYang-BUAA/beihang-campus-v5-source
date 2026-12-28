"""Per-building camera destinations. Preserve the shared yard's own links."""
from pathlib import Path
from sitekit import ROOT, read
def apply(campus,byid,ref,pose):
    if campus not in ('xueyuan','shahe'):return
    data=read(ROOT/'evidence/observed-walkviews.json')
    for rid,code,title,target,eye,fov,aspect in data['angles']:
        if rid not in byid:continue
        row=byid[rid]
        idx=next(j for j,n in enumerate(row['near']) if len(n)>3 and n[3].get('code')==code)
        old=row['near'][idx]
        # Some aliases are references to the same three-dimensional scene.
        # Replace the entire row on this building only, not its shared array.
        row['near'][idx]=pose(title,target,eye,fov,aspect,code)
        row['aliases']=list(dict.fromkeys((row.get('aliases')or[])+[old[0],title]))
        if rid=='JK215':
            text='以 9 号实验楼上方为观察点，朝旁边的'+('8'if code=='lab8'else'10')+' 号实验楼看。切换“定位”可回到 9 号楼。'
        elif campus=='xueyuan':
            text='北区下沉院由北侧的 15 公寓和南侧的 13 公寓共用，镜头朝本楼一面。楼下暗段按庭院两侧的开口近似表示。'
        else:
            text='由北向南是四处下沉院。镜头取本楼邻近的院落或檐廊，暗段为示意，不能据此判断实际通行。'
        row.setdefault('fieldNotes',[]).append([title,text])
