from pathlib import Path
import json,sys,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;N=P/sys.argv[1];r=json.loads((N/'inward_result.json').read_text());rows=r['samples'];assert rows,'No native inward samples';ref=np.array(r['knife_reference']);prior=json.loads((N/'recruitment_result.json').read_text());assert np.array_equal(ref,np.array(prior['knife_reference']));h=json.loads((N/'inward_handover.json').read_text());ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];caps=np.array([4,8,4,4,4,4]);parts=['palm','thumb','index','middle','ring','pinky'];errors=[]
for row in rows:
 K=np.eye(4);K[:3,:3]=Rotation.from_quat(row['knife_pose'][3:]).as_matrix();K[:3,3]=row['knife_pose'][:3];errors.append((np.linalg.norm(K[:3,3]-ref[:3,3]),Rotation.from_matrix(K[:3,:3].T@ref[:3,:3]).magnitude()))
checks=dict(fixed_reference_errors_match=all(abs(e[0]-x['knife_position_error_m'])<1e-12 and abs(e[1]-x['knife_rotation_error_rad'])<1e-12 for e,x in zip(errors,rows)),force_caps=all(np.all(np.array([x['loads_N'][p] for p in parts])<=caps) for x in rows),board_force=all(.65<=x['board_support_N']<=4 for x in rows),actual_clearance=all(x['board_gap_m']>0 and x['blade_gap_m']>.002 for x in rows),zero_handover_jump=h['hand_jump_rad']<1e-6 and h['arm_jump_rad']==0,loaded_and_force_preflight=all(x['passed'] for x in json.loads((N/'inward_preflight.json').read_text())))
for x in rows:
 if x['state']=='handover':assert np.max(abs(np.array(x['target_q'])[ids[7:]]-h['initial_hand_command']))<1e-6
trajectory=json.loads((N/'trajectory.json').read_text());cmd=np.array([x['target_q'] for x in trajectory])[:,ids];delta=np.abs(np.diff(cmd,axis=0));checks['original_command_slew']=bool(delta[:,:7].max()<=.040001 and delta[:,7:].max()<=.020001)
for fn in ['native_recruitment_10_hashes.json']:
 for name,digest in json.loads((P/fn).read_text()).items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,name
report=dict(native_stage_passed=r['passed'],reason=r['reason'],checks=checks,checkpoints=r['checkpoints'],max_knife_drift_m=max(e[0] for e in errors),max_knife_rotation_rad=max(e[1] for e in errors),minimum_actual_board_clearance_m=min(x['board_gap_m'] for x in rows),final_loads_N=rows[-1]['loads_N'],firm_grip_qualified=False,training_started=False)
(P/('VALIDATION_'+N.name+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert all(checks.values())
