from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'palm-seating-transition-2026-11-22'))
from cooked_model import Model
m=Model();n=P/'native_handover_03';ids=json.loads((n/'joint_names.json').read_text())['actor_indices'][7:]
def mat(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
def gap(s):
 rel=np.linalg.inv(mat(s['knife_pose']))@mat(s['hand_pose']);return m.audit(rel[:3,:3],rel[:3,3],np.array(s['q'])[ids])['right_rh_hand_base_link']['handle']['distance_m']
start=json.loads((n/'palm_measured_start.json').read_text());g0=gap(start);rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];selected=rows[::20]+([rows[-1]] if (len(rows)-1)%20 else []);result=[]
for x in selected:
 result.append(dict(elapsed_s=x['elapsed_s'],path_fraction=x['path_fraction'],palm_gap_m=gap(x),actual_inward_m=g0-gap(x),ring_load_N=x['loads_N']['ring'],ring_bias_rad=x['ring_bias'],knife_rotation_error_rad=x['knife_rotation_error_rad']))
(P/'seating_measurements.json').write_text(json.dumps(dict(initial_gap_m=g0,samples=result),indent=2));print(result[-1])
