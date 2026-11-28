from pathlib import Path
import json,hashlib,numpy as np
P=Path(__file__).resolve().parent;a=P/'native_restoring_03';b=P/'native_restoring_repeat_04';files=['executed_source.py','executed_handover_hook.py','executed_restoring_hook.py','executed_x_only_hook.py','executed_feedback_target.py','executed_probe_plan.py'];matches={f:hashlib.sha256((a/f).read_bytes()).hexdigest()==hashlib.sha256((b/f).read_bytes()).hexdigest() for f in files};sa=json.loads((a/'open_result.json').read_text())['samples'];sb=json.loads((b/'open_result.json').read_text())['samples'];result=dict(source_snapshots_match=matches,sample_counts=[len(sa),len(sb)],identical_sample_records=sa==sb,scope='Same-configuration fresh process/acquisition repeat, not randomized robustness')
if len(sa)==len(sb):
 result['maximum_absolute_difference']={k:float(np.max(np.abs(np.array([r[k] for r in sa])-np.array([r[k] for r in sb])))) for k in ['path_fraction','knife_position_error_m','knife_rotation_error_rad','hand_rad','knife_pose']}
(P/'repeat_consistency.json').write_text(json.dumps(result,indent=2)+'\n');assert all(matches.values());print(json.dumps(result,indent=2))
