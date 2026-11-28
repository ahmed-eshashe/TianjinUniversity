import json,numpy as np
from scipy.spatial.transform import Rotation
from pathlib import Path
R=Path(__file__).resolve().parent
p=json.loads((R/'pickup_ring_recruitment_47/pickup_result.json').read_text())['last'];ref=json.loads((R/'pickup_ring_preload_48/transfer_reference.json').read_text());initial=np.array(ref['hand_from_knife']);gp=np.array(ref['fixed_grip_point_in_knife']);g=json.loads((R.parent/'palm-first-transfer-2026-11-21/near_supported_elevated_candidates.json').read_text())[3]['candidate']
def compare(c):
 t=np.eye(4);t[:3,:3]=c['hand_rotation_in_knife'];t[:3,3]=c['hand_root_in_knife_m'];rel=np.linalg.inv(t);return dict(rotation_from_initial_lift_deg=float(np.degrees(Rotation.from_matrix(rel[:3,:3]@initial[:3,:3].T).magnitude())),grip_point_displacement_from_initial_lift_m=float(np.linalg.norm(rel[:3,:3]@gp+rel[:3,3]-initial[:3,:3]@gp-initial[:3,3])),tool_root_translation_from_initial_lift_m=float(np.linalg.norm(rel[:3,3]-initial[:3,3])))
d=dict(scope='Offline comparison against native run 48 exact fixed initial-lift reference and grip point; same original retention metrics.',grip_point_displacement_limit_m=.01,rotation_limit_deg=float(np.degrees(.261799)),target=compare(g),refined_nodes=[dict(node=n['node'],**compare(n['candidate'])) for n in json.loads((R/'thumb_shift_ring_pivot_refined.json').read_text())['nodes']]);(R/'connection_retention_audit.json').write_text(json.dumps(d,indent=2));print(d['target']);print(d['refined_nodes'][-1])
