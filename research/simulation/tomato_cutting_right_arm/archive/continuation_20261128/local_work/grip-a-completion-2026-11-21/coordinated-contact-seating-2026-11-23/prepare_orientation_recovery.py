from pathlib import Path
import ast
p=Path(__file__).resolve().parent
s=(p/'wrist_fixed_control_sequence.py').read_text()
s=s.replace('test_wrist_unloading_response','test_release_orientation_recovery')
s=s.replace('from wrist_tracking_target import MAX_TRANSLATION,MAX_TRANSLATION_RATE','from wrist_tracking_target import MAX_TRANSLATION,MAX_TRANSLATION_RATE\n from orientation_target import MAX_ROTATION,MAX_RATE\n from applied_wrist_correction import reconstruct\n from release_orientation_target import target as recovery_target\n from contact_control import interpolated')
s=s.replace("qualification=json.loads((out/'wrist_probe_start.json').read_text());assert qualification['supported'],'Supported stall prerequisite failed'", "qualification=json.loads((out/'wrist_probe_start.json').read_text());prior_probe=json.loads((out/'wrist_probe_result.json').read_text());assert prior_probe['passed'] and len(prior_probe['samples'])==260 and all(r['four_contact_support'] and r['knife_position_error_m']<.002 and r['knife_rotation_error_rad']<.02 for r in prior_probe['samples']),'Continuous supported release prerequisite failed'")
a=s.index('  # Strictly bounded closing');b=s.index('  kin=m.hand.kin;',a)
s=s[:a]+"  bias=base-base_ff;assert np.all(bias[1:4]>=0) and np.all(bias[1:4]<=.1) and -.028<=bias[4]<=0,'Original preload bound exceeded'\n"+s[b:]
needle="  (out/'wrist_probe_contract_actual.json').write_text"
idx=s.index(needle)
s=s[:idx]+"  path=json.loads((out/'palm_live_route.json').read_text())['samples'];entry_rows=[json.loads(x) for x in (out/'palm_progress.jsonl').read_text().splitlines()];entry=entry_rows[-1];u=entry['path_s']/.5;k=min(int(u),len(path)-2);candidate=interpolated(path[k]['candidate'],path[k+1]['candidate'],u-k);initial=json.loads((out/'palm_measured_start.json').read_text());arm_bias=np.array(initial['target_q'])[right]-path[0]['audit']['arm_q'];rc=np.array(entry['rotation_correction_rad']);tc=np.array(entry['translation_correction_m']);original_deadline=entry_rows[next(i for i,r in enumerate(entry_rows) if r['state']=='motion')-1]['sim_s']+45.;arm_from=arm.copy();arm_to=arm.copy();transition_index=0;qualified=0\n"+s[idx:]
a=s.index("  (out/'wrist_probe_contract_actual.json').write_text");b=s.index('  for _ in range',a)
s=s[:a]+"  (out/'orientation_recovery_contract.json').write_text(json.dumps(dict(fixed_hand_command_rad=base.tolist(),initial_arm_command_rad=arm.tolist(),original_knife_reference= fixedK.tolist(),original_segment_deadline_sim_s=original_deadline,alignment_s=3,recovery_s=3,orientation_gain_fraction=.25),indent=2))\n"+s[b:]
s=s.replace('round(14./dt)','round(7./dt)')
a=s.index('    fraction=0.');b=s.index('    assert np.all(base>=',a)
s=s[:a]+'''    assert step*dt<original_deadline,'Original segment deadline reached'
    if t<3:
     rec=reconstruct(candidate,matrix(last['knife_pose']),arm,arm_bias);assert rec['within_existing_caps'];dr=(Rotation.from_rotvec(rec['rotation_correction_rad'])*Rotation.from_rotvec(rc).inv()).as_rotvec();length=np.linalg.norm(dr)
     if length>MAX_RATE*.05:dr*=MAX_RATE*.05/length
     rc=(Rotation.from_rotvec(dr)*Rotation.from_rotvec(rc)).as_rotvec();dv=np.array(rec['translation_correction_m'])-tc;length=np.linalg.norm(dv)
     if length>MAX_TRANSLATION_RATE*.05:dv*=MAX_TRANSLATION_RATE*.05/length
     tc+=dv;active_arm=arm.copy()
    else:
     assert samples[-1]['loads_N']['ring']<=1.2,'Original high-ring wrist-motion gate blocked recovery'
     if control_index%4==0:
      if control_index==60:
       rec=reconstruct(candidate,matrix(last['knife_pose']),arm,arm_bias);assert np.linalg.norm(np.array(rec['rotation_correction_rad'])-rc)<1e-7 and np.linalg.norm(np.array(rec['translation_correction_m'])-tc)<1e-7,'Held correction alignment incomplete'
      checked=recovery_target(candidate,matrix(last['knife_pose']),matrix(last['hand_pose']),active_arm-arm_bias,rc,tc);assert checked['passed'],'Orientation recovery target rejected';rc=np.array(checked['rotation_correction_world_rad']);tc=np.array(checked['translation_correction_world_m']);arm_from=active_arm.copy();arm_to=np.array(checked['audit']['arm_q'])+arm_bias;transition_index=control_index
     fraction=min(1.,(control_index-transition_index+1)/4.);active_arm=(arm_from+fraction*(arm_to-arm_from)).astype(np.float32).astype(float)
    H=kin.transforms(active_arm)[kin.hand_path];actual_move=float((H[:3,3]-H0[:3,3])@normal);represented=reconstruct(candidate,matrix(last['knife_pose']),active_arm,arm_bias);assert represented['within_existing_caps'],'Original cumulative wrist correction cap exceeded';assert np.linalg.norm(rc)<=MAX_ROTATION and np.linalg.norm(tc)<=MAX_TRANSLATION,'Original correction state cap exceeded';assert np.linalg.norm(H[:3,3]-previousH[:3,3])<=MAX_TRANSLATION_RATE*.05,'Original wrist translation slew exceeded';assert Rotation.from_matrix(H[:3,:3]@previousH[:3,:3].T).magnitude()<=MAX_RATE*.05,'Original wrist rotation slew exceeded';assert abs(active_arm[5])<=.9 and active_arm[1]<=1.9 and np.all(active_arm>=kin.lower) and np.all(active_arm<=kin.upper),'Original arm corridor violated';previousH=H.copy()
'''+s[b:]
s=s.replace("row=dict(sim_s=step*dt,", "qualified=qualified+1 if support and position<.001 and angle<.005 and board>=.65 else 0;row=dict(rotation_correction_rad=rc.tolist(),translation_correction_m=tc.tolist(),qualified_hold_s=qualified/20.,sim_s=step*dt,")
s=s.replace("'wrist_probe_progress.jsonl'","'orientation_recovery_progress.jsonl'").replace('WRIST_PROBE_PROGRESS','ORIENTATION_RECOVERY_PROGRESS')
s=s.replace('if control_index>=260:passed=True;break',"if control_index>=120:passed=qualified>=20;reason=None if passed else 'Original progression tracking gate not held for one second';break")
s=s.replace("'wrist_probe_exception.txt'","'orientation_recovery_exception.txt'").replace("'wrist_probe_result.json').write_text","'orientation_recovery_result.json').write_text").replace('WRIST_PROBE_RESULT','ORIENTATION_RECOVERY_RESULT')
s=s.replace("scope='Matched fixed-wrist control only; no wrist pulse, fixed finger commands, ring closing preload at most0.0002rad, no path advancement or grip qualification. Original force, support, tracking, motion, physics and baseline unchanged. No training or demonstration collection.'", "scope='Orientation recovery diagnostic after supported wrist release. Three-second command-held correction-state alignment, then three-second quarter-gain orientation correction with fixed fingers, original tracking reference and segment deadline, correction caps/rates, force/support/command/velocity guards. No inward advancement, lift, training, or grip qualification.'")
s=s.replace('candidate=dict(cutting_pose=K.tolist(),hand_rotation_in_knife=relative','command_candidate=dict(cutting_pose=K.tolist(),hand_rotation_in_knife=relative').replace('command=checker.check(candidate,base','command=checker.check(command_candidate,base')
ast.parse(s);(p/'release_orientation_sequence.py').write_text(s)
