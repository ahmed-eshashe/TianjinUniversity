# Matched control with no wrist movement; all safety guards retain their original numerical limits.
def test_release_orientation_recovery():
 global coordinated_finger_targets,grasp_hand,phase
 from pathlib import Path as ProbePath
 import sys
 root=ProbePath('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23');sys.path.insert(0,str(root))
 from contact_control import m,limits
 from measured_contact_projection import project
 from clearance_cache import ClearanceCache
 from wrist_tracking_target import MAX_TRANSLATION,MAX_TRANSLATION_RATE
 from orientation_target import MAX_ROTATION,MAX_RATE
 from applied_wrist_correction import reconstruct
 from release_orientation_target import target as recovery_target
 from contact_control import interpolated
 samples=[];passed=False;reason=None;checker=ClearanceCache();parts=['palm','thumb','index','middle','ring','pinky'];scene_before=json.dumps(c,sort_keys=True)
 try:
  qualification=json.loads((out/'wrist_probe_start.json').read_text());prior_probe=json.loads((out/'wrist_probe_result.json').read_text());assert prior_probe['passed'] and len(prior_probe['samples'])==260 and all(r['four_contact_support'] and r['knife_position_error_m']<.002 and r['knife_rotation_error_rad']<.02 for r in prior_probe['samples']),'Continuous supported release prerequisite failed'
  base=target[0,hids].numpy().astype(np.float64);old_base=base.copy();base_ff=np.array(qualification['feedforward_rad']);arm=target[0,right].numpy().astype(np.float64);fixedK=np.array(qualification['expected_knife_pose']);nominal=np.array(qualification['nominal_hand_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,nominal[2:4]+args.finger_extra_flex)
  bias=base-base_ff;assert np.all(bias[1:4]>=0) and np.all(bias[1:4]<=.1) and -.028<=bias[4]<=0,'Original preload bound exceeded'
  kin=m.hand.kin;H0=kin.transforms(arm)[kin.hand_path];contacts=[ct for ct in last['contacts'] if ct['part']=='ring' and ct['force_N']>0];assert contacts,'No loaded ring contact';normal=sum(ct['force_N']*np.array(ct['normal']) for ct in contacts);normal/=np.linalg.norm(normal);tc=np.array(qualification['translation_correction_m']);start_s=step*dt;phase='grip_balance';control_index=0;active_arm=arm.copy();previousH=H0.copy();force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;lost=tracking_lost=0;last_projection=None;actual_move=0.;pulse_started=False
  path=json.loads((out/'palm_live_route.json').read_text())['samples'];entry_rows=[json.loads(x) for x in (out/'palm_progress.jsonl').read_text().splitlines()];entry=entry_rows[-1];u=entry['path_s']/.5;k=min(int(u),len(path)-2);candidate=interpolated(path[k]['candidate'],path[k+1]['candidate'],u-k);initial=json.loads((out/'palm_measured_start.json').read_text());arm_bias=np.array(initial['target_q'])[right]-path[0]['audit']['arm_q'];rc=np.array(entry['rotation_correction_rad']);tc=np.array(entry['translation_correction_m']);original_deadline=entry_rows[next(i for i,r in enumerate(entry_rows) if r['state']=='motion')-1]['sim_s']+45.;arm_from=arm.copy();arm_to=arm.copy();transition_index=0;qualified=0
  (out/'orientation_recovery_contract.json').write_text(json.dumps(dict(fixed_hand_command_rad=base.tolist(),initial_arm_command_rad=arm.tolist(),original_knife_reference= fixedK.tolist(),original_segment_deadline_sim_s=original_deadline,alignment_s=3,recovery_s=3,orientation_gain_fraction=.25),indent=2))
  for _ in range(round(7./dt)):
   if step%control_stride==0:
    t=control_index/20.
    if not pulse_started and t>=3:
     assert len(samples)>=60 and all(r['four_contact_support'] and r['board_support_N']>=.65 and r['knife_position_error_m']<.002 and r['knife_rotation_error_rad']<.02 for r in samples[-60:]),'Pre-probe supported hold failed';pulse_started=True
    assert step*dt<original_deadline,'Original segment deadline reached'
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
    assert np.all(base>=limits[:,0]) and np.all(base<=caps),'Original hand command caps exceeded';assert base[4]<=last['q'][hids[4]]+1e-8,'Measured ring command ceiling violated'
    if control_index%4==0:last_projection=project(last,list(right)+list(hids));assert last_projection['passed'],'Measured diagnostic geometry rejected'
    measured=checker.check(last_projection['candidate'],base,float(c['board_world_bounds'][1][2]));K=matrix(last['knife_pose']);relative=np.linalg.inv(K)@H;command_candidate=dict(cutting_pose=K.tolist(),hand_rotation_in_knife=relative[:3,:3].tolist(),hand_root_in_knife_m=relative[:3,3].tolist(),joint_rad=base.tolist());command=checker.check(command_candidate,base,float(c['board_world_bounds'][1][2]));assert measured['passed'] and command['passed'],'Loaded diagnostic clearance rejected';coordinated_finger_targets={j:float(base[j]) for j in [1,2,3]};target[0,hids[0]]=float(base[0]);grasp_hand[4]=float(base[4]);grasp_hand[5]=float(base[5])
   tick(active_arm,True);vel=np.array(last['knife_velocity']);assert np.linalg.norm(vel[:3])<=.2 and np.linalg.norm(vel[3:])<=1.,'Existing continuation velocity limit exceeded';assert last['minimum_tool_height_m']<=.003,'Unexpected lift';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);board=board_sum/control_stride;support=bool(all(means[j]>.3 for j in [1,2,3,4]) and norms[1]@norms[2]<-.5);lost=0 if support else lost+1;K=matrix(last['knife_pose']);position=float(np.linalg.norm(K[:3,3]-fixedK[:3,3]));angle=float(Rotation.from_matrix(K[:3,:3].T@fixedK[:3,:3]).magnitude());tracking=position<.002 and angle<.02;tracking_lost=0 if tracking else tracking_lost+1;qualified=qualified+1 if support and position<.001 and angle<.005 and board>=.65 else 0;row=dict(rotation_correction_rad=rc.tolist(),translation_correction_m=tc.tolist(),qualified_hold_s=qualified/20.,sim_s=step*dt,elapsed_s=step*dt-start_s,control_index=control_index,probe_distance_m=actual_move,contact_normals=norms.tolist(),contacts=last['contacts'],knife_velocity=last['knife_velocity'],minimum_tool_height_m=last['minimum_tool_height_m'],command_rad=base.tolist(),arm_command_rad=active_arm.tolist(),loads_N=dict(zip(parts,means.tolist())),board_support_N=board,four_contact_support=support,knife_position_error_m=position,knife_rotation_error_rad=angle,knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],q=last['q'],target_q=last['target_q']);samples.append(row)
    with (out/'orientation_recovery_progress.jsonl').open('a') as record:record.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert lost<=4,'Four-finger support lost for >0.2s';assert tracking_lost<=4,'Knife tracking exceeded2mm/0.02rad for >0.2s';assert board>.05,'Board support lost';assert board<=4.,'Existing additional measured board cap exceeded';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Part-force cap exceeded';assert board>=.65,'Diagnostic board-support margin lost'
    if control_index%20==0:print('ORIENTATION_RECOVERY_PROGRESS',row['elapsed_s'],actual_move,means[4],board,flush=True)
    control_index+=1
    if control_index>=120:passed=qualified>=20;reason=None if passed else 'Original progression tracking gate not held for one second';break
 except Exception as e:reason=repr(e);(out/'orientation_recovery_exception.txt').write_text(traceback.format_exc())
 coordinated_finger_targets=None;assert json.dumps(c,sort_keys=True)==scene_before;(out/'orientation_recovery_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,scope='Orientation recovery diagnostic after supported wrist release. Three-second command-held correction-state alignment, then three-second quarter-gain orientation correction with fixed fingers, original tracking reference and segment deadline, correction caps/rates, force/support/command/velocity guards. No inward advancement, lift, training, or grip qualification.'),indent=2));print('ORIENTATION_RECOVERY_RESULT',passed,reason,flush=True)
test_release_orientation_recovery()
