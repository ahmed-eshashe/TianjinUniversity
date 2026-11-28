from pathlib import Path
import json,sys,hashlib,ast
import numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;N=P/sys.argv[1];B=P.parent/'grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23/native_release_orientation_27';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');bad=[]
for f,h in json.loads((P/'baseline_hashes.json').read_text()).items():
 if hashlib.sha256(Path(f).read_bytes()).hexdigest()!=h:bad.append(f)
for f,h in json.loads((B.parent/'native_release_orientation_27_hashes.json').read_text()).items():
 if hashlib.sha256(Path(f).read_bytes()).hexdigest()!=h:bad.append(f)
def funcs(s):return {x.name:ast.dump(x,include_attributes=False) for x in ast.walk(ast.parse(s)) if isinstance(x,ast.FunctionDef)}
s=(N/'executed_source.py').read_text().replace((N/'isolated_tick_injection.txt').read_text(),'');a=funcs(s);b=funcs((W/'actor_guarded_approach_v02.py').read_text());physics={f:json.loads((N/f).read_text())==json.loads((B/f).read_text()) for f in ['runtime_knife_materials.json','solver_order_audit.json']};args=json.loads((N/'launch_args.json').read_text());originalargs=json.loads((B/'launch_args.json').read_text());diff=[k for k in args if args[k]!=originalargs[k]];report=dict(preservation_mismatches=bad,baseline_actor_functions_unchanged=all(a.get(k)==v for k,v in b.items()),runtime_physics_matches=physics,launch_argument_changes=diff,training_started=False,firm_grip_qualified=False)
assert not bad and report['baseline_actor_functions_unchanged'] and all(physics.values()) and diff==['output']
if (N/'open_reach_result.json').exists():
 r=json.loads((N/'open_reach_result.json').read_text());checks=r['checks'];traj=json.loads((N/'trajectory.json').read_text());ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];controlled=[x for x in traj if x['phase'] in ['approach','preshape_settle','descend','open_at_handle']];commands=np.array([x['target_q'] for x in controlled])[:,ids[11:13]];actual=np.array([x['q'] for x in controlled])[:,ids[11:13]];end=r['last'];expected=np.array(json.loads((N/'reach_adjustment.json').read_text())['selected']);position=np.linalg.norm(np.array(end['hand_pose'][:3])-expected[:3,3]);angle=Rotation.from_matrix(Rotation.from_quat(end['hand_pose'][3:]).as_matrix().T@expected[:3,:3]).magnitude();report.update(reach_completed=r['reach_completed'],closure_executed=r['closure_executed'],recorded_windows=len(checks),ring_little_command_max_error_from_open_rad=float(np.max(abs(commands-.1))),ring_little_actual_max_error_from_open_rad=float(np.max(abs(actual-.1))),minimum_measured_finger_board_gap_m=min(x['minimum_board_gap_m'] for x in checks),final_hand_position_error_m=float(position),final_hand_rotation_error_rad=float(angle),scope='Native open approach and one-second hold only. Closure is blocked by offline board collision and was not executed; no gripping/lift qualification.')
 assert np.max(abs(commands-.1))<1e-6 and min(x['minimum_board_gap_m'] for x in checks)>0
else:report.update(reach_completed=False,reason=(N/'failure.txt').read_text())
(P/('VALIDATION_'+N.name+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
