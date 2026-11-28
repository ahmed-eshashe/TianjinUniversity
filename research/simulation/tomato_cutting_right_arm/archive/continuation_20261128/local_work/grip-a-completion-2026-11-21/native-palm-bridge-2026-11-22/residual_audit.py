from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;OLD=P.parent/'palm-seating-transition-2026-11-22';sys.path.insert(0,str(OLD));from cooked_model import Model
m=Model();d=json.loads((P/'native_bridge_02/native_bridge_result.json').read_text());state=d['last'];target=json.loads((P.parent/'palm-force-clearance-2026-11-22/repaired_sampled_route.json').read_text())['samples'][0]['candidate'];names=json.loads((P/'native_bridge_02/joint_names.json').read_text());q=np.array(state['q'])[names['actor_indices'][7:]]
def matrix(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
K=matrix(state['knife_pose']);H=matrix(state['hand_pose']);G=np.array(target['cutting_pose']);rel=np.linalg.inv(K)@H;a=m.audit(rel[:3,:3],rel[:3,3],q);rows=d['samples'];streak=longest=count=0
for row in rows:
 if not row['four_contact_support']:streak+=1;count+=1;longest=max(longest,streak)
 else:streak=0
hold=rows[-60:];out=dict(native_passed=d['passed'],cause='Knife rotation endpoint error exceeds unchanged 0.02 rad connection tolerance; endpoint hold passed.',knife_error_rotation_vector_goal_axes_deg=Rotation.from_matrix(G[:3,:3].T@K[:3,:3]).as_rotvec().tolist(),final_palm_gap_m=a['right_rh_hand_base_link']['handle']['distance_m'],final_contact_gaps_m={k:a['right_rh_'+k+'_distal']['handle']['distance_m'] for k in ['thumb','index','middle','ring']},hold_s=rows[-1]['hold_s'],support_dip_windows=count,longest_support_dip_s=longest/20,control_windows=len(rows),minimum_ring_N=min(x['loads_N']['ring'] for x in rows),hold_minimum_load_N={k:min(x['loads_N'][k] for x in hold) for k in ['thumb','index','middle','ring']},hold_minimum_board_N=min(x['board_support_N'] for x in hold),entire_probe_minimum_board_N=min(x['board_support_N'] for x in rows),elapsed_s=rows[-1]['elapsed_s'],virtual_path_s=rows[-1]['virtual_path_s'],native_actual_candidate=dict(cutting_pose=K.tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=q.tolist()))
out['knife_error_rotation_vector_goal_axes_deg']=(np.array(out['knife_error_rotation_vector_goal_axes_deg'])*180/np.pi).tolist();(P/'residual_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='native_actual_candidate'},indent=2))
