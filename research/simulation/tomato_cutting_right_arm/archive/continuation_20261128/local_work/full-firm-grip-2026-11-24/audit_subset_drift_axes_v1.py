import json,numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
p=Path(__file__).resolve().parent;output=[]
for name in ['checkpoint_subset_entry_01','checkpoint_subset_entry_02']:
 rows=[json.loads(x) for x in (p/name/'subset_entry_progress.jsonl').read_text().splitlines()];plan=json.loads((p/name/'live_subset_entry_plan.json').read_text());K0=np.array(plan['samples'][0]['candidate']['cutting_pose']);r=rows[-1];Ra=Rotation.from_quat(r['knife_pose'][3:]).as_matrix();Re=np.array(r['expected_knife_world'])[:3,:3];actual=Rotation.from_matrix(Ra@K0[:3,:3].T).as_rotvec();expected=Rotation.from_matrix(Re@K0[:3,:3].T).as_rotvec();axis=expected/np.linalg.norm(expected);parallel=float(actual@axis);cross=actual-parallel*axis;translation=np.array(r['knife_pose'][:3])-np.array(r['expected_knife_world'])[:3,3];output.append(dict(run=name,actual_rotation_world_deg=np.rad2deg(actual).tolist(),expected_rotation_world_deg=np.rad2deg(expected).tolist(),rotation_along_authored_axis_deg=float(np.rad2deg(parallel)),unintended_rotation_deg=float(np.rad2deg(np.linalg.norm(cross))),translation_error_world_mm=(translation*1000).tolist(),scope='Measured pose decomposition; not causal attribution'))
(p/'subset_drift_axes_v1_audit.json').write_text(json.dumps(output,indent=2));print(json.dumps(output,indent=2))
