from pathlib import Path
import json,sys,numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull
from pxr import Usd,UsdGeom
W=Path(__file__).resolve().parent;S=W.parent/'vision_knife_pickup_generalization_20261114_v33';R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(R/'rl'),str(R/'scripts')]
from plan_contact_seating import HandGeometry
from reach_kinematics import PALM_OFFSET
s=Usd.Stage.Open(str(S/'medium_original_handle_v01.usda'));m=HandGeometry(s);data=json.loads((W/'reports/pinch_screen_v02.json').read_text());c=json.loads((W/'scene_config.json').read_text());K=np.array(data['target_knife_pose']);hv=np.array(UsdGeom.Mesh(s.GetPrimAtPath(c['knife_path']+'/CollisionHandle')).GetPointsAttr().Get());hh=ConvexHull(hv);hv=hv[hh.vertices];bv=np.array(UsdGeom.Mesh(s.GetPrimAtPath(c['knife_path']+'/CollisionBlade')).GetPointsAttr().Get());bh=ConvexHull(bv);bv=bv[bh.vertices]
def gaps(H,q):
 out={};Ts=m.transforms(q)
 for name,(v,eq) in m.meshes.items():
  B=np.linalg.inv(K)@H@Ts[name];vk=v@B[:3,:3].T+B[:3,3];vw=vk@K[:3,:3].T+K[:3,3]
  def sat(ov,oe):return max(float((((ov-B[:3,3])@B[:3,:3])@eq[:,:3].T+eq[:,3]).min(0).max()),float((vk@oe[:,:3].T+oe[:,3]).min(0).max()))
  out[name]=dict(board=float(vw[:,2].min()),handle=sat(hv,hh.equations),blade=sat(bv,bh.equations))
 return out
candidates=[]
for row in data['rows']:
 if row['index']!=0:continue
 H=np.array(row['hand_target_world']);q=np.array(row['hand_joint_rad']);sweeps={}
 for j,part in enumerate(['middle','ring','pinky'],3):
  cases=[]
  for angle in np.linspace(.05,m.kin.limits['right_rh_'+part+'_mcp_pitch'][1]-.02,91):
   qq=q.copy();qq[j]=angle;g=gaps(H,qq);parts=[g['right_rh_'+part+'_'+x] for x in ['distal','proximal']];minimum={name:min(p[name] for p in parts) for name in ['board','handle','blade']};cases.append(dict(angle=angle,**minimum))
  feasible=[x for x in cases if min(x[k] for k in ['board','handle','blade'])>.003]
  if not feasible:break
  best=max(feasible,key=lambda x:min(x['board'],x['handle'],x['blade']));q[j]=best['angle'];sweeps[part]=best
 else:
  pre=q.copy();pre[1]=max(.015,pre[1]-.015);pre[2]-=.1;g=gaps(H,q);gp=gaps(H,pre)
  row.update(hand_joint_rad=q.tolist(),pre_hand_joint_rad=pre.tolist(),unused_finger_selection=sweeps,gaps=g,pre_gaps=gp)
  row['screen_pass']=min(v['board'] for v in gp.values())>.0005 and min(v['blade'] for v in gp.values())>.002 and min(v['handle'] for v in gp.values())>.0001
  candidates.append(row);print(row['index'],row['screen_pass'],sweeps,flush=True)
(W/'reports/final_grasp_screen_near_com.json').write_text(json.dumps(candidates,indent=2));good=[r for r in candidates if r['screen_pass']];assert good,'No screened geometry'
r=good[0];r['q']=r['arm_joint_rad'];r['hand_from_knife']=np.linalg.inv(np.array(r['hand_in_knife'])).tolist();r['reference_knife_world']=K.tolist();r['scope']='Reachable thumb/index contact candidate; controller and load-bearing retention are not yet validated';(W/'grasp_candidate_v03.json').write_text(json.dumps(r,indent=2))
