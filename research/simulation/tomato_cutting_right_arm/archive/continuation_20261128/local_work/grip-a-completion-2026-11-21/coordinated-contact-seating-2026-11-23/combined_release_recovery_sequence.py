# Isolated diagnostic only; all safety guards retain their original numerical limits.
def test_wrist_unloading_response():
 global coordinated_finger_targets,grasp_hand,phase
 from pathlib import Path as ProbePath
 import sys
 root=ProbePath('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23');sys.path.insert(0,str(root))
 from contact_control import m,limits
 from measured_contact_projection import project
 from clearance_cache import ClearanceCache
 from wrist_tracking_target import MAX_TRANSLATION,MAX_TRANSLATION_RATE
 samples=[];passed=False;reason=None;checker=ClearanceCache();parts=['palm','thumb','index','middle','ring','pinky'];scene_before=json.dumps(c,sort_keys=True)
 try:
  qualification=json.loads((out/'wrist_probe_start.json').read_text());assert qualification['supported'],'Supported stall prerequisite failed'
  base=target[0,hids].numpy().astype(np.float64);old_base=base.copy();base_ff=np.array(qualification['feedforward_rad']);arm=target[0,right].numpy().astype(np.float64);fixedK=np.array(qualification['expected_knife_pose']);nominal=np.array(qualification['nominal_hand_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,nominal[2:4]+args.finger_extra_flex)
  # Strictly bounded closing preload gives fixed-command headroom below measured ceiling.
  qring=np.float32(base[4]-.0002)
  if base[4]-float(qring)>.0002:qring=np.nextafter(qring,np.float32(base[4]))
  base[4]=float(qring);assert 0<=old_base[4]-base[4]<=.0002,'Original ring step exceeded';bias=base-base_ff;assert np.all(bias[1:4]>=0) and np.all(bias[1:4]<=.1) and -.028<=bias[4]<=0,'Original preload bound exceeded'
  kin=m.hand.kin;H0=kin.transforms(arm)[kin.hand_path];contacts=[ct for ct in last['contacts'] if ct['part']=='ring' and ct['force_N']>0];assert contacts,'No loaded ring contact';normal=sum(ct['force_N']*np.array(ct['normal']) for ct in contacts);normal/=np.linalg.norm(normal);tc=np.array(qualification['translation_correction_m']);start_s=step*dt;phase='grip_balance';control_index=0;active_arm=arm.copy();previousH=H0.copy();force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;lost=tracking_lost=0;last_projection=None;actual_move=0.;pulse_started=False
  (out/'wrist_probe_contract_actual.json').write_text(json.dumps(dict(initial_hand_command_rad=old_base.tolist(),fixed_hand_command_rad=base.tolist(),initial_arm_command_rad=arm.tolist(),normal_world=normal.tolist(),translation_correction_m=tc.tolist(),maximum_probe_distance_m=1e-5,baseline_s=3,ramp_s=2,hold_s=3,return_s=2,recovery_s=3),indent=2))
  for _ in range(round(14./dt)):
   if step%control_stride==0:
    t=control_index/20.
    if not pulse_started and t>=3:
     assert len(samples)>=60 and all(r['four_contact_support'] and r['board_support_N']>=.65 and r['knife_position_error_m']<.002 and r['knife_rotation_error_rad']<.02 for r in samples[-60:]),'Pre-probe supported hold failed';pulse_started=True
    fraction=0. if t<3 else min(1.,(t-3)/2) if t<5 else 1. if t<8 else max(0.,1-(t-8)/2) if t<10 else 0.
    distance=1e-5*fraction;desired=H0.copy();desired[:3,3]+=distance*normal
    if distance==0:active_arm=arm.copy()
    else:
     solved,pe,re=kin.solve(desired[:3,3]+desired[:3,:3]@np.array([0,0,.065]),desired[:3,:3],arm);assert pe<.0002 and re<.002,'Original IK accuracy bound exceeded';active_arm=solved.astype(np.float32).astype(float)
    H=kin.transforms(active_arm)[kin.hand_path];delta=H[:3,3]-H0[:3,3];actual_move=float(delta@normal);rotation=float(Rotation.from_matrix(H[:3,:3]@H0[:3,:3].T).magnitude());assert np.linalg.norm(delta)<=1.01e-5 and np.linalg.norm(tc+delta)<=MAX_TRANSLATION,'Original cumulative wrist translation cap exceeded';assert np.linalg.norm(H[:3,3]-previousH[:3,3])<=MAX_TRANSLATION_RATE*.05,'Original wrist translation slew exceeded';assert rotation<1e-6,'Unintended wrist probe rotation';assert abs(active_arm[5])<=.9 and active_arm[1]<=1.9 and np.all(active_arm>=kin.lower) and np.all(active_arm<=kin.upper),'Original arm corridor violated';previousH=H.copy()
    assert np.all(base>=limits[:,0]) and np.all(base<=caps),'Original hand command caps exceeded';assert base[4]<=last['q'][hids[4]]+1e-8,'Measured ring command ceiling violated'
    if control_index%4==0:last_projection=project(last,list(right)+list(hids));assert last_projection['passed'],'Measured diagnostic geometry rejected'
    measured=checker.check(last_projection['candidate'],base,float(c['board_world_bounds'][1][2]));K=matrix(last['knife_pose']);relative=np.linalg.inv(K)@H;candidate=dict(cutting_pose=K.tolist(),hand_rotation_in_knife=relative[:3,:3].tolist(),hand_root_in_knife_m=relative[:3,3].tolist(),joint_rad=base.tolist());command=checker.check(candidate,base,float(c['board_world_bounds'][1][2]));assert measured['passed'] and command['passed'],'Loaded diagnostic clearance rejected';coordinated_finger_targets={j:float(base[j]) for j in [1,2,3]};target[0,hids[0]]=float(base[0]);grasp_hand[4]=float(base[4]);grasp_hand[5]=float(base[5])
   tick(active_arm,True);vel=np.array(last['knife_velocity']);assert np.linalg.norm(vel[:3])<=.2 and np.linalg.norm(vel[3:])<=1.,'Existing continuation velocity limit exceeded';assert last['minimum_tool_height_m']<=.003,'Unexpected lift';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);board=board_sum/control_stride;support=bool(all(means[j]>.3 for j in [1,2,3,4]) and norms[1]@norms[2]<-.5);lost=0 if support else lost+1;K=matrix(last['knife_pose']);position=float(np.linalg.norm(K[:3,3]-fixedK[:3,3]));angle=float(Rotation.from_matrix(K[:3,:3].T@fixedK[:3,:3]).magnitude());tracking=position<.002 and angle<.02;tracking_lost=0 if tracking else tracking_lost+1;row=dict(sim_s=step*dt,elapsed_s=step*dt-start_s,control_index=control_index,probe_distance_m=actual_move,contact_normals=norms.tolist(),contacts=last['contacts'],knife_velocity=last['knife_velocity'],minimum_tool_height_m=last['minimum_tool_height_m'],command_rad=base.tolist(),arm_command_rad=active_arm.tolist(),loads_N=dict(zip(parts,means.tolist())),board_support_N=board,four_contact_support=support,knife_position_error_m=position,knife_rotation_error_rad=angle,knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],q=last['q'],target_q=last['target_q']);samples.append(row)
    with (out/'wrist_probe_progress.jsonl').open('a') as record:record.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert lost<=4,'Four-finger support lost for >0.2s';assert tracking_lost<=4,'Knife tracking exceeded2mm/0.02rad for >0.2s';assert board>.05,'Board support lost';assert board<=4.,'Existing additional measured board cap exceeded';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Part-force cap exceeded';assert board>=.65,'Diagnostic board-support margin lost'
    if control_index%20==0:print('WRIST_PROBE_PROGRESS',row['elapsed_s'],actual_move,means[4],board,flush=True)
    control_index+=1
    if control_index>=260:passed=True;break
 except Exception as e:reason=repr(e);(out/'wrist_probe_exception.txt').write_text(traceback.format_exc())
 coordinated_finger_targets=None;assert json.dumps(c,sort_keys=True)==scene_before;(out/'wrist_probe_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,scope='Bounded wrist-response diagnostic only; fixed finger commands, ring closing preload at most0.0002rad, no path advancement or grip qualification. Original force, support, tracking, motion, physics and baseline unchanged. No training or demonstration collection.'),indent=2));print('WRIST_PROBE_RESULT',passed,reason,flush=True)
test_wrist_unloading_response()

if json.loads((out/'wrist_probe_result.json').read_text())['passed']:
 exec(compile(Path('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23/release_orientation_sequence.py').read_text(),'/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23/release_orientation_sequence.py','exec'),globals())
