from pathlib import Path
import json,sys,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;N=P/sys.argv[1];r=json.loads((N/'roll_load_result.json').read_text());rows=r['samples'];parts=['palm','thumb','index','middle','ring','pinky'];K=np.array(r['knife_reference']);ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];lost=np.zeros(5,dtype=int);maxlost=0;first_loss=None;errors=[]
for i,x in enumerate(rows):
 loads=np.array([x['loads_N'][p] for p in parts]);lost=np.where(loads[1:]>.3,0,lost+1);maxlost=max(maxlost,int(lost.max()))
 if lost.max()>4 and first_loss is None:first_loss=i
 pose=x['knife_pose'];pos=float(np.linalg.norm(np.array(pose[:3])-K[:3,3]));angle=float(Rotation.from_matrix(Rotation.from_quat(pose[3:]).as_matrix().T@K[:3,:3]).magnitude());errors.append(abs(pos-x['knife_position_error_m'])<1e-12 and abs(angle-x['knife_rotation_error_rad'])<1e-12)
loads=np.array([[x['loads_N'][p] for p in parts] for x in rows]);cmd=np.array([x['target_q'] for x in rows]);steps=np.abs(np.diff(cmd[:,ids],axis=0));caps=np.array([4,8,4,4,4,4]);checks=dict(reference_errors_match=all(errors),mean_force_caps=bool(np.all(loads<=caps)),board_bounds=all(.65<=x['board_support_N']<=4 for x in rows),actual_clearance=all(x['board_gap_m']>0 and x['blade_gap_m']>.002 for x in rows),hand_command_slew=bool(np.max(steps[:,7:],initial=0)<=.020001),arm_command_slew=bool(np.max(steps[:,:7],initial=0)<=.040001),goal_slew=bool(np.max(np.abs(np.diff(np.array([x['force_goal_N'] for x in rows]),axis=0)),initial=0)<=.025001),support_guard_stopped_at_first_violation=first_loss is None or first_loss==len(rows)-1)
qualified=False
if r['passed']:
 assert len(rows)>=60
 window=loads[-60:];target=np.array(rows[-1]['requested_roll_loads_N']);qualified=bool(np.all(window[:,1:]>.3) and np.all(abs(window[:,1:].mean(0)-target[1:])<.2*target[1:]+.05) and all(x['thumb_index_normal_dot']<-.5 and x['knife_position_error_m']<.001 and x['knife_rotation_error_rad']<.005 for x in rows[-60:]));assert qualified
report=dict(passed=r['passed'],reason=r['reason'],checks=checks,maximum_support_loss_windows=maxlost,maximum_knife_drift_m=max(x['knife_position_error_m'] for x in rows),maximum_board_load_N=max(x['board_support_N'] for x in rows),final_loads_N=rows[-1]['loads_N'],three_second_force_handover_qualified=qualified,terminal_actor_stop=(N/'stop_state.json').exists(),firm_grip_qualified=False,scope='Force handover only; no roll/palm/lift proof',training_started=False);(P/('ROLL_VALIDATION_'+N.name+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert all(errors) and checks['support_guard_stopped_at_first_violation'] and checks['hand_command_slew'] and checks['arm_command_slew'] and checks['goal_slew']
