from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;D=P.parent/'wrist-delayed-closure-2026-11-24';N=D/'native_delayed_closure_02';B=P.parent/'grip-a-completion-2026-11-21';sys.path.insert(0,str(B/'palm-seating-transition-2026-11-22'))
from cooked_model import Model,W,convex_distance,overlap_radius
m=Model();ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];state=json.loads((N/'delayed_closure_result.json').read_text())['last'];q0=np.array(state['q'])[ids[7:]];cmd0=np.array(state['target_q'])[ids[7:]];arm0=np.array(state['q'])[ids[:7]];board=json.loads((W/'scene_config.json').read_text())['board_world_bounds'][1][2];grasp=np.array(json.loads((N/'selected_execution_configuration.json').read_text())['hand_configuration']['hand_joint_rad']);caps=np.array([1.57,.315,min(1.45,grasp[2]+.1),min(1.45,grasp[3]+.1),1.45,1.57])
def mat(p):
 a=np.eye(4);a[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();a[:3,3]=p[:3];return a
K=mat(state['knife_pose']);H=mat(state['hand_pose']);rel=np.linalg.inv(K)@H

def digit_gap(R,t,q,digit):
 world=m.world(R,t,q);out=[]
 for n,vs in world.items():
  if 'right_rh_'+digit+'_' not in n:continue
  distance=min(convex_distance(v,h)['distance_m'] for v in vs for h in m.handle);ov=max(overlap_radius(v,h) for v in vs for h in m.handle);out.append((distance-2*ov,n))
 return min(out)
if __name__=='__main__':
 records=[]
 for j,digit in [(1,'thumb'),(2,'index'),(3,'middle')]:
  entries=[]
  for angle in np.linspace(q0[j],caps[j],41):
   q=q0.copy();q[j]=angle;gap,name=digit_gap(rel[:3,:3],rel[:3,3],q,digit);world=m.world(rel[:3,:3],rel[:3,3],q);shapes=[v for n,vs in world.items() if 'right_rh_'+digit+'_' in n for v in vs];bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for v in shapes);bl=min(convex_distance(v,h)['distance_m'] for v in shapes for h in m.blade);entries.append(dict(angle_rad=float(angle),gap_m=gap,link=name,board_gap_m=bg,blade_gap_m=bl))
  records.append(dict(digit=digit,cap_rad=float(caps[j]),samples=entries));print(digit,'closest',min(entries,key=lambda x:abs(x['gap_m'])),flush=True)
 (P/'recruitment_screen.json').write_text(json.dumps(records,indent=2));a=m.audit(rel[:3,:3],rel[:3,3],q0);print('palm gap',a['right_rh_hand_base_link']['handle']['distance_m'])
