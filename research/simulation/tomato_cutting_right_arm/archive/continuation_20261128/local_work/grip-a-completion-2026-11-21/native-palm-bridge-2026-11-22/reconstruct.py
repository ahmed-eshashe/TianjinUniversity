from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;PREV=P.parent/'palm-force-clearance-2026-11-22';OLD=P.parent/'palm-seating-transition-2026-11-22';N=OLD/'native_pre_lift_start_01';sys.path.insert(0,str(PREV))
from search import m,validate,refit
for manifest in [PREV/'final_artifact_hashes.json',OLD/'final_artifact_hashes.json']:
 for f,h in json.loads(manifest.read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
state=json.loads((N/'pre_lift_probe_result.json').read_text())['last'];names=json.loads((N/'joint_names.json').read_text());ids=names['actor_indices'];q=np.array(state['q']);arm=q[ids[:7]];hand=q[ids[7:]]
def matrix(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
K=matrix(state['knife_pose']);H=matrix(state['hand_pose']);rel=np.linalg.inv(K)@H;fk=m.hand.kin.transforms(arm)[m.hand.kin.hand_path];candidate=dict(hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=hand.tolist(),cutting_pose=K.tolist());target=json.loads((PREV/'repaired_sampled_route.json').read_text())['samples'][0]['candidate'];audit=m.audit(rel[:3,:3],rel[:3,3],hand);out=dict(candidate=candidate,arm_q=arm.tolist(),native_support=state['loads'],native_board_support_N=state['support_N'],fk_position_error_m=float(np.linalg.norm(fk[:3,3]-H[:3,3])),fk_rotation_error_rad=float(Rotation.from_matrix(fk[:3,:3].T@H[:3,:3]).magnitude()),relative_tool_error=float(np.max(abs(np.linalg.inv(rel)-np.array(state['relative_tool'])))),cooked_audit=audit,knife_board_minimum_z=float((np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3])[:,2].min()),target_knife_translation_delta_m=(np.array(target['cutting_pose'])[:3,3]-K[:3,3]).tolist(),target_knife_rotation_delta_rad=float(Rotation.from_matrix(K[:3,:3].T@np.array(target['cutting_pose'])[:3,:3]).magnitude()),target_hand_joint_delta_rad=(np.array(target['joint_rad'])-hand).tolist())
(P/'measured_start.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k not in ['candidate','cooked_audit']},indent=2));print('contact gaps', {n:round(v['handle']['distance_m']*1000,4) for n,v in audit.items()});print('overlap',max(v['handle_overlap_radius_m'] for v in audit.values()))
