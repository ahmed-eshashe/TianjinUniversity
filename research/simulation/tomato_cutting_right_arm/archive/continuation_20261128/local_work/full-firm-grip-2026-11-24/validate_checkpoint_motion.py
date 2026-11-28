"""Supplemental motion/guard audit; never promotes a checkpoint to end-to-end proof."""
from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;N=P/sys.argv[1];prior=json.loads((N/'checkpoint_hold_result.json').read_text());r=json.loads((N/'inward_result.json').read_text());rows=r['samples'];ref=np.array(r['knife_reference']);assert np.array_equal(ref,np.array(prior['knife_reference']));parts=['palm','thumb','index','middle','ring','pinky'];checks={};ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];traj=json.loads((N/'trajectory.json').read_text());cmd=np.array([x['target_q'] for x in traj])[:,ids];delta=np.abs(np.diff(cmd,axis=0));checks['original_command_slew']=bool(delta[:,:7].max()<=.040001 and delta[:,7:].max()<=.020001)
if rows:
 errors=[];lost=np.zeros(5,dtype=int);maxlost=[];track=0;trackhist=[]
 for x in rows:
  K=np.eye(4);K[:3,:3]=Rotation.from_quat(x['knife_pose'][3:]).as_matrix();K[:3,3]=x['knife_pose'][:3];e=float(np.linalg.norm(K[:3,3]-ref[:3,3]));a=float(Rotation.from_matrix(K[:3,:3].T@ref[:3,:3]).magnitude());errors.append((e,a));lost=np.where(np.array([x['loads_N'][p] for p in parts[1:]])>.3,0,lost+1);maxlost.append(int(lost.max()));track=0 if e<.002 and a<.02 else track+1;trackhist.append(track)
 checks.update(reference_matches=all(abs(e-x['knife_position_error_m'])<1e-12 and abs(a-x['knife_rotation_error_rad'])<1e-12 for (e,a),x in zip(errors,rows)),force_caps=all(np.all(np.array([x['loads_N'][p] for p in parts])<=np.array([4,8,4,4,4,4])) for x in rows),board_force=all(.65<=x['board_support_N']<=4 for x in rows),actual_clearance=all(x['board_gap_m']>0 and x['blade_gap_m']>.002 for x in rows),support_loss_stop_on_time=max(maxlost[:-1],default=0)<=4,tracking_stop_on_time=max(trackhist[:-1],default=0)<=4)
 if r['passed']:checks['supported_completion']=max(maxlost)<=4 and max(trackhist)<=4 and len(r['checkpoints'])==4
 h=json.loads((N/'inward_handover.json').read_text());checks['zero_handover_jump']=h['hand_jump_rad']<1e-6 and h['arm_jump_rad']==0;checks['held_handover_targets']=all(np.max(abs(np.array(x['target_q'])[ids[7:]]-h['initial_hand_command']))<1e-6 for x in rows if x['state']=='handover')
 if 'wrist_position_lag_m' in rows[0]:
  checks['motion_gates']=all(a['board_support_N']<3.0+1e-12 and a['wrist_position_lag_m']<.0002+1e-12 and all(a['loads_N'][p]>.35 for p in parts[1:]) and a['knife_position_error_m']<.001 and a['knife_rotation_error_rad']<.005 for a,b in zip(rows,rows[1:]) if b['path_mm']>a['path_mm']+1e-10)
else:errors=[];maxlost=[];trackhist=[]
pre=json.loads((N/'inward_preflight.json').read_text()) if (N/'inward_preflight.json').exists() else [];report=dict(native_stage_passed=r['passed'],reason=r['reason'],checks=checks,preflight_passed=bool(pre and all(x['passed'] for x in pre)),windows=len(rows),maximum_knife_drift_m=max((x[0] for x in errors),default=None),maximum_support_loss_windows=max(maxlost,default=0),maximum_tracking_loss_windows=max(trackhist,default=0),checkpoints=r['checkpoints'],last=row if False else (rows[-1] if rows else None),end_to_end_pickup_qualified=False,firm_grip_qualified=False,training_started=False)
if (N/'stop_state.json').exists():
 stop=json.loads((N/'stop_state.json').read_text());report['native_contact_stop']=stop;report['entire_run_force_limits_passed']=False;report['control_window_force_check_scope']='Control-window averages exclude terminal observe() exception; terminal contact stop is a failed force test.'
(P/('MOTION_VALIDATION_'+N.name+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='last'},indent=2))
