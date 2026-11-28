"""Offline replay only: bounded correction-state alignment under held commands."""
from contact_control import *
from scipy.spatial.transform import Rotation
from applied_wrist_correction import reconstruct
from orientation_target import MAX_ROTATION,MAX_RATE
from wrist_tracking_target import MAX_TRANSLATION,MAX_TRANSLATION_RATE
from recovery_gap_target import tracked_target
run=P/'native_wrist_release_probe_24';ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];path=json.loads((run/'palm_live_route.json').read_text())['samples'];initial=json.loads((run/'palm_measured_start.json').read_text());arm_bias=np.array(initial['target_q'])[ids[:7]]-path[0]['audit']['arm_q'];entry=json.loads((run/'palm_progress.jsonl').read_text().splitlines()[-1]);rows=[json.loads(x) for x in (run/'wrist_probe_progress.jsonl').read_text().splitlines()];u=entry['path_s']/.5;k=min(int(u),len(path)-2);candidate=interpolated(path[k]['candidate'],path[k+1]['candidate'],u-k);rc=np.array(entry['rotation_correction_rad']);tc=np.array(entry['translation_correction_m']);checks=[]
for i,row in enumerate(rows):
 rec=reconstruct(candidate,matrix(row['knife_pose']),row['arm_command_rad'],arm_bias);assert rec['within_existing_caps'];desired_rc=np.array(rec['rotation_correction_rad']);desired_tc=np.array(rec['translation_correction_m']);dr=(Rotation.from_rotvec(desired_rc)*Rotation.from_rotvec(rc).inv()).as_rotvec();length=np.linalg.norm(dr)
 if length>MAX_RATE*.05:dr*=MAX_RATE*.05/length
 rc=(Rotation.from_rotvec(dr)*Rotation.from_rotvec(rc)).as_rotvec();delta=desired_tc-tc;length=np.linalg.norm(delta)
 if length>MAX_TRANSLATION_RATE*.05:delta*=MAX_TRANSLATION_RATE*.05/length
 tc+=delta;assert np.linalg.norm(rc)<=MAX_ROTATION and np.linalg.norm(tc)<=MAX_TRANSLATION
 item=dict(index=i,rotation_increment_rad=float(np.linalg.norm(dr)),translation_increment_m=float(np.linalg.norm(delta)),rotation_state_error_rad=float(np.linalg.norm((Rotation.from_rotvec(desired_rc)*Rotation.from_rotvec(rc).inv()).as_rotvec())),translation_state_error_m=float(np.linalg.norm(desired_tc-tc)))
 if i in [59,159,199,259]:
  checked=tracked_target(candidate,matrix(row['knife_pose']),matrix(row['hand_pose']),rec['ik_seed'],rc,tc,advance=False,translation_advance=False,translation_recovery=False);item.update(target_passed=checked['passed'],maximum_command_difference_rad=float(np.max(abs(np.array(checked['audit']['arm_q'])+arm_bias-np.array(row['arm_command_rad'])))))
 checks.append(item)
report=dict(samples=checks,passed=all(x.get('target_passed',True) and x.get('maximum_command_difference_rad',0)<1e-6 for x in checks),scope='Offline correction-state alignment under recorded held commands. No commands applied; no native integration, new reference, timer change, or grip qualification.');(P/'held_wrist_rebase_audit.json').write_text(json.dumps(report,indent=2));print('passed',report['passed']);print([x for x in checks if 'target_passed' in x])
