from pathlib import Path
import json,sys,numpy as np
from scipy.spatial import ConvexHull
from pxr import Usd,UsdGeom
R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path.insert(0,str(R/'scripts'))
from reach_kinematics import ArmKinematics,PALM_OFFSET
W=Path(__file__).resolve().parent;c=json.loads((W/'scene_config.json').read_text());s=Usd.Stage.Open(c['scene']);k=ArmKinematics(s);xc=UsdGeom.XformCache();meshes={}
for rec in json.loads((R/'work/single_slice_20261106/wrist_collision_shapes.json').read_text()):
 p=s.GetPrimAtPath(rec['path']);body=rec['owner'];T=np.linalg.inv(np.array(xc.GetLocalToWorldTransform(s.GetPrimAtPath(body))).T)@np.array(xc.GetLocalToWorldTransform(p)).T;v=np.array(UsdGeom.Mesh(p).GetPointsAttr().Get());v=v@T[:3,:3].T+T[:3,3];h=ConvexHull(v);meshes[body]=(v[h.vertices],h.equations);print(body.rsplit('/',1)[-1],len(h.vertices))
keys=sorted(meshes,key=len)
def gap(q):
 ts=k.transforms(q);a,b=keys;A=ts[a];B=ts[b];T=np.linalg.inv(A)@B;av,ae=meshes[a];bv,be=meshes[b];bina=bv@T[:3,:3].T+T[:3,3];ainb=(av-T[:3,3])@T[:3,:3];return max(float((bina@ae[:,:3].T+ae[:,3]).min(0).max()),float((ainb@be[:,:3].T+be[:,3]).min(0).max()))
f=W.parent/'vision_knife_pickup_reachable_qualification_20261115_v47/datasets/reachable_independent01/reachable_test_wide_face180_00';target=np.array(json.loads((f/'visual_prediction.json').read_text())['base_hand_target_world']);target[2,3]+=.045;seed=json.loads((W/'reports/pinch_geometry02.json').read_text())['q'];neutral=json.loads((W/'reports/neutral_start.json').read_text())['arm_joint_rad'];oldq=np.array(json.loads((f/'visual_pregrasp.json').read_text())['q']);print('gap old',gap(oldq),'neutral',gap(neutral));results=[]
k.lower[5]=max(k.lower[5],-.9);k.upper[5]=min(k.upper[5],.9)
for name,qseed in [('old',seed),('neutral',neutral),('fromplanned',oldq)]:
 q,pe,re=k.solve(target[:3,3]+target[:3,:3]@PALM_OFFSET,target[:3,:3],qseed);g=gap(q);print(name,'error',pe,re,'gap',g,'q',q,flush=True);results.append(dict(seed=name,q=q.tolist(),position_m=pe,rotation_rad=re,gap_m=g))
for pitch in [.688,.80,.85,.90,.95,1.,1.025]:
 q=oldq.copy();q[5]=pitch;print('wrist',pitch,'gap',gap(q),flush=True)
(W/'reports/wrist_collision_audit.json').write_text(json.dumps(dict(original_pregrasp=oldq.tolist(),original_gap_m=gap(oldq),candidates=results),indent=2))
