from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation,Slerp
P=Path(__file__).resolve().parent;BRIDGE=P.parent/'native-palm-bridge-2026-11-22';PREV=P.parent/'palm-force-clearance-2026-11-22';sys.path.insert(0,str(PREV))
from search import m,refit,validate

def matrix(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t

def plan(state,actor_indices,max_angle_deg=1.):
 K=matrix(state['knife_pose']);H=matrix(state['hand_pose']);rel=np.linalg.inv(K)@H;q=np.array(state['q']);arm=q[actor_indices[:7]];hand=q[actor_indices[7:]];goal=np.array(json.loads((PREV/'repaired_sampled_route.json').read_text())['samples'][0]['candidate']['cutting_pose']);angle=Rotation.from_matrix(K[:3,:3].T@goal[:3,:3]).magnitude();fraction=min(1.,np.deg2rad(max_angle_deg)/max(angle,1e-12));end=K.copy();end[:3,:3]=Slerp([0,1],Rotation.from_matrix([K[:3,:3],goal[:3,:3]]))(fraction).as_matrix();end[:3,3]=(1-fraction)*K[:3,3]+fraction*goal[:3,3];end[2,3]=-min((np.concatenate(m.handle+m.blade)@end[:3,:3].T)[:,2]);base=dict(hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=hand.tolist(),cutting_pose=K.tolist());base=refit(base);rows=[];seed=arm
 for f in np.linspace(0,1,9):
  k=(1-f)*K+f*end;k[:3,:3]=Slerp([0,1],Rotation.from_matrix([K[:3,:3],end[:3,:3]]))(f).as_matrix();k[2,3]=-min((np.concatenate(m.handle+m.blade)@k[:3,:3].T)[:,2]);c=dict(base,cutting_pose=k.tolist());r=validate(c,seed);r['fraction']=float(f);rows.append(r)
  if not r['passed']:break
  seed=r['audit']['arm_q']
 return dict(passed=len(rows)==9 and all(r['passed'] for r in rows),samples=rows,start_rotation_error_rad=float(angle),commanded_angle_deg=float(np.rad2deg(angle*fraction)),projection_joint_delta_rad=(np.array(base['joint_rad'])-hand).tolist(),goal_knife=goal.tolist(),scope='Bounded rigid-grip orientation correction with contact projection for offline checking. Native joints remain force-controlled.')
if __name__=='__main__':
 state=json.loads((BRIDGE/'native_bridge_02/native_bridge_result.json').read_text())['last'];ids=json.loads((BRIDGE/'native_bridge_02/joint_names.json').read_text())['actor_indices'];d=plan(state,ids);(P/'offline_correction_plan.json').write_text(json.dumps(d,indent=2));print('passed',d['passed'],'samples',len(d['samples']));print(json.dumps(d['samples'][-1]['audit'],indent=2))
