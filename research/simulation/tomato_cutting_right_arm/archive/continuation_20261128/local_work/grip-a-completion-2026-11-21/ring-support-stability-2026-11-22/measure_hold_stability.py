import json,numpy as np
from scipy.spatial.transform import Rotation
from pathlib import Path
R=Path(__file__).resolve().parent
rows=[]
def mat(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
for name,duration in [('closer_ring_preload_53',6),('closer_ring_repeat_54',12)]:
 run=R/name;d=json.loads((run/'bridge_result.json').read_text());samples=d['samples'][-duration*20:];gp=np.array(json.loads((run/'transfer_reference.json').read_text())['fixed_grip_point_in_knife']);rels=[np.linalg.inv(mat(s['hand_pose']))@mat(s['knife_pose']) for s in samples];ref=rels[0];slip=max(float(np.linalg.norm(T[:3,:3]@gp+T[:3,3]-ref[:3,:3]@gp-ref[:3,3])) for T in rels);angle=max(float(np.degrees(Rotation.from_matrix(T[:3,:3]@ref[:3,:3].T).magnitude())) for T in rels);rows.append(dict(run=name,qualified_hold_s=duration,scope='20 Hz sampled drift within final qualified hold, relative to its first recorded pose. Separate from unchanged initial-lift retention guard.',maximum_grip_point_drift_m=slip,maximum_relative_rotation_deg=angle))
(R/'qualified_hold_stability.json').write_text(json.dumps(rows,indent=2));print(rows)
