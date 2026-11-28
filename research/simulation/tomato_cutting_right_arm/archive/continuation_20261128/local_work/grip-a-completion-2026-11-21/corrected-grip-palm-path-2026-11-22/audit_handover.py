from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'palm-seating-transition-2026-11-22'));from cooked_model import Model
m=Model();n=P/'native_palm_01';state=json.loads((n/'palm_measured_start.json').read_text());plan=json.loads((n/'palm_live_route.json').read_text())['samples'];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];actual=np.array(state['q'])[ids[:7]];prior=np.array(state['target_q'])[ids[:7]];first=np.array(plan[0]['audit']['arm_q']);Hprior=m.hand.kin.transforms(prior)[m.hand.kin.hand_path];Hfirst=m.hand.kin.transforms(first)[m.hand.kin.hand_path]
r=dict(scope='Read-only handover audit. Command/FK offsets are measured evidence; their causal role in ring-force loss is a hypothesis, not validated.',prior_arm_command_minus_actual_rad=(prior-actual).tolist(),first_arm_command_minus_prior_rad=(first-prior).tolist(),commanded_hand_translation_jump_m=float(np.linalg.norm(Hfirst[:3,3]-Hprior[:3,3])),commanded_hand_rotation_jump_rad=float(Rotation.from_matrix(Hfirst[:3,:3].T@Hprior[:3,:3]).magnitude()),first_arm_target_matches_measured_arm_max_error_rad=float(max(abs(first-actual))))
(P/'handover_audit.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
