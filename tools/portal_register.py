"""Independent sight-line check against the 640×427 BUAA training-centre
photograph. Positions in the local scene, y vertical. The only parameters
fitted are a camera, not the building. Annotated image locations are approximate.
This constrains relative positions; no survey coordinates are implied.
"""
from pathlib import Path
import numpy as np
import json
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[1]
def project(b,world):
 x,y,z,Y,Z,fov=b;cam=np.array([x,y,z]);aim=np.array([-195.7,Y,Z])
 f=aim-cam;f=f/np.linalg.norm(f)
 r=np.cross(f,[0,1,0]);r=r/np.linalg.norm(r);u=np.cross(r,f)
 v=np.asarray(world)-cam
 assert (v@f>0).all()
 return np.c_[(v@r)/(v@f),-(v@u)/(v@f)]*((427/2)/np.tan(np.radians(fov)*.5))+[320,213.5]
# Front only: two corners, ends of the lintel, reveal and stair window.
portal=[
 [-195.70,18.914,350.135],[-195.7,18.914,334.0],
 [-195.7,5.316,348.547],[-195.7,5.316,335.582],
 [-195.7,17.49,348.505],[-195.7,17.49,335.629],
 [-195.871,16.975,348.35],[-195.88,16.975,346.30],
 [-195.88,7.12,348.35],[-195.88,7.12,346.30]]
seen=np.array([[257,174],[464,83],[270,348],[465,324],[269,185],[434,115],[274,199],[295,190],[274,318],[294,311]],float)
def predict(label,p,world,photo):
 xy=project(p,world)
 return dict(label=label,world=world,photo=photo.tolist(),projected=xy.round(2).tolist(),pointRmsPx=round(float(np.mean(np.sum((xy-photo)**2,axis=1))**.5),3))
def main():
 first=[-178.,2.015,329,13.528,344.08,54.]
 bounds=([-194.6,1.37,299,3.7,334,25],[-156,2.2,366,19,355,99])
 best=least_squares(lambda v:(project(v,portal)-seen).ravel(),first,bounds=bounds,loss='soft_l1',f_scale=4.27)
 q=best.x
 # The main test uses the upper and lower right corners of the bay group,
 # both left out of the camera fit. Candidate points belong to different
 # building faces. They are not 2D-optimised by the camera solver.
 test=np.array([[125,239],[110,405.0]])
 initial=predict('原先假设的东向连接体窗带',q,[[-207.013,16.3,356.27],[-207.013,3.19,356.27]],test)
 rear=predict('东南翼北立面窗带右端',q,[[-195.707,18.64,371.69],[-195.707,3.351,371.69]],test)
 out=dict(photo='https://image.thepaper.cn/www/image/11/254/370.jpg',reprint='https://imagepphcloud.thepaper.cn/pph/image/69/212/217.jpg',resolution=[640,427],
          lens=dict(eye=q[:3].round(4).tolist(),target=[-195.7,*q[3:5].round(4).tolist()],fov=round(float(q[5]),2)),
          front=predict('灰砖端墙与楼梯窗',q,portal,seen),checks=[initial,rear],
          reason='仅由门廊正面10个读图点拟合相机，再看未参与拟合的后排白框格窗右端。综合全景的路边视角、净空及校图，灰砖墙放在北翼东端，格窗位于东南翼北面。',
          limits='控制点人工读图，建筑轮廓与高度来自模型。两个候选的像素差用于排查遮挡，不能换算成实测位置精度。两个转载的门廊照片构图相同，只作为一帧。')
 assert rear['pointRmsPx']<initial['pointRmsPx']
 (root/'evidence/site-eight-alignment.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
 print(out['lens'],out['front']['pointRmsPx'],out['checks'])
if __name__=='__main__':main()
