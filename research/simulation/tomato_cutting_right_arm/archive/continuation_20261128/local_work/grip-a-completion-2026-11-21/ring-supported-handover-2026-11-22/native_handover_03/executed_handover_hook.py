# Isolated pre-lift path trial, preserving original actor tick/physics/stop guards.
def test_adapted_palm_path():
 global phase,grasp_hand
 import sys
 from pathlib import Path as PalmPath
 root=PalmPath('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/ring-supported-handover-2026-11-22');sys.path.insert(0,str(root.parent/'corrected-grip-palm-path-2026-11-22'))
 from palm_planner import coarse,densify,old,m as palm_model,interpolated,validate as validate_live
 sys.path.insert(0,str(root))
 from contact_target import fitted_target
 from preload_geometry import PreloadGeometry
 samples=[];passed=False;reason=None;path=[];scene_before=json.dumps(c,sort_keys=True);start_s=step*dt
 try:
  assert json.loads((out/'orientation_result.json').read_text())['passed'],'Orientation prerequisite did not pass'
  capture('corrected_start');(out/'palm_measured_start.json').write_text(json.dumps(last,indent=2));cp=coarse(last,list(right)+list(hids));(out/'palm_live_coarse.json').write_text(json.dumps(cp,indent=2));assert cp['complete'],'Adapted live prefix failed'
  dp=densify(cp['samples']);(out/'palm_live_dense.json').write_text(json.dumps(dp,indent=2));assert dp['complete'],'Dense live prefix failed';path=dp['samples'][:5];(out/'palm_live_route.json').write_text(json.dumps(dict(samples=path,native_validated=False),indent=2))
  preload_checks=[]
  for idx in [0,2,4]:
   cc=path[idx]['candidate'];kk=np.array(cc['cutting_pose']);rr=np.eye(4);rr[:3,:3]=cc['hand_rotation_in_knife'];rr[:3,3]=cc['hand_root_in_knife_m'];virtual=dict(relative_tool=np.linalg.inv(rr).tolist(),knife_pose=np.r_[kk[:3,3],Rotation.from_matrix(kk[:3,:3]).as_quat()].tolist());floor=float(cc['joint_rad'][4])-.028;check=PreloadGeometry().check(virtual,cc['joint_rad'],floor,float(c['board_world_bounds'][1][2]));preload_checks.append(dict(index=idx,check=check));(out/'palm_preload_checks.json').write_text(json.dumps(preload_checks,indent=2));assert check['passed'],'Ring preload geometry rejected'
  print('PALM_PREFLIGHT_PASSED',len(path),flush=True);phase='grip_balance';start_s=step*dt;arm_path=np.array([x['audit']['arm_q'] for x in path]);hand_path=np.array([x['candidate']['joint_rad'] for x in path]);times=np.arange(len(path))*.5;arm_bias=target[0,right].numpy().copy()-arm_path[0];pinky_bias=float(target[0,hids[5]])-hand_path[0,5];(out/'arm_command_bias.json').write_text(json.dumps(dict(bias_rad=arm_bias.tolist(),prior_command_rad=target[0,right].tolist(),planned_start_rad=arm_path[0].tolist()),indent=2));virtual_s=0.;ring_bias=float(target[0,hids[4]])-hand_path[0,4];yaw_bias=float(target[0,hids[0]])-hand_path[0,0];means0=np.array([sum(ct['force_N'] for ct in last['contacts'] if ct['part']==part) for part in ['palm','thumb','index','middle','ring','pinky']]);averages=dict(zip(['palm','thumb','index','middle','ring','pinky'],means0.tolist()));support=True;lost=0;tracking_lost=0;force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;parts=['palm','thumb','index','middle','ring','pinky'];checkpoints=[len(path)-1];checkpoint_index=0;checkpoint_hold=0;entry_ready=False;entry_hold=0;expectedK=matrix(last['knife_pose'])
  ring_feedforward=float(hand_path[0,4]);feedforward_lag=0.;qgoal=target[0,right].numpy().copy()
  for _ in range(round(45./dt)):
   hq=np.array([np.interp(virtual_s,times,hand_path[:,j]) for j in range(6)])
   if step%control_stride==0:
    f=averages['ring']
    if f<.50:ring_bias-=.0002
    elif f>4.:ring_bias+=.001
    elif f>.65:ring_bias+=.0002
    ring_bias=float(np.clip(ring_bias,-.028,0.));grasp_hand[5]=float(hq[5]+pinky_bias);target[0,hids[0]]=float(hq[0]+yaw_bias)
    segment=min(int(virtual_s/.5),len(path)-2);fraction=float(np.clip((virtual_s-times[segment])/.5,0,1));expected_candidate=interpolated(path[segment]['candidate'],path[segment+1]['candidate'],fraction);expectedK=np.array(expected_candidate['cutting_pose']);checked=fitted_target(expected_candidate,matrix(last['knife_pose']),np.array(last['q'])[right]);checked['sim_s']=step*dt;checked['path_s']=virtual_s
    with (out/'live_goal_checks.jsonl').open('a') as f:f.write(json.dumps(checked)+'\n')
    assert checked['passed'],'Live knife-relative target rejected by geometry/force checks'
    desired_ring=float(checked['candidate']['joint_rad'][4]);ring_feedforward+=float(np.clip(desired_ring-ring_feedforward,-.0001,.0001));feedforward_lag=desired_ring-ring_feedforward;grasp_hand[4]=float(ring_feedforward+ring_bias)
    qgoal=np.array(checked['audit']['arm_q'])+arm_bias
    if not samples:(out/'handover_command_check.json').write_text(json.dumps(dict(prior_arm_command=target[0,right].tolist(),first_arm_command=qgoal.tolist(),maximum_arm_jump_rad=float(max(abs(qgoal-target[0,right].numpy())))),indent=2))
   tick(qgoal,True);at_checkpoint=virtual_s>=times[checkpoints[checkpoint_index]]-1e-9
   ring_slope=abs(hand_path[min(segment+1,len(path)-1),4]-hand_path[segment,4])/.5
   advance_rate=min(1.,.002/max(ring_slope,1e-12))
   if entry_ready and support and averages['ring']>=.50 and abs(feedforward_lag)<.001 and not at_checkpoint:virtual_s=min(times[checkpoints[checkpoint_index]],virtual_s+dt*advance_rate)
   vel=np.array(last['knife_velocity']);assert np.linalg.norm(vel[:3])<=.2 and np.linalg.norm(vel[3:])<=1.,'Existing continuation velocity limit exceeded';assert last['minimum_tool_height_m']<=.003,'Unexpected lift before seating';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);board_mean=board_sum/control_stride;support=bool(all(means[j]>.3 for j in [1,2,3,4]) and norms[1]@norms[2]<-.5);lost=0 if support else lost+1;actualK=matrix(last['knife_pose']);pos=float(np.linalg.norm(actualK[:3,3]-expectedK[:3,3]));angle=float(Rotation.from_matrix(actualK[:3,:3].T@expectedK[:3,:3]).magnitude());tracking=bool(pos<.002 and angle<.02);tracking_lost=0 if tracking else tracking_lost+1;final=checkpoint_index==len(checkpoints)-1;checkpoint_hold=checkpoint_hold+1 if at_checkpoint and support and tracking and board_mean>.05  else 0;averages=dict(zip(parts,means.tolist()));entry_hold=entry_hold+1 if support and .50<=means[4]<=.65 and board_mean>.05 else 0;entry_ready=entry_ready or entry_hold>=20;row=dict(sim_s=step*dt,elapsed_s=step*dt-start_s,path_s=virtual_s,path_fraction=virtual_s/times[-1],checkpoint=checkpoints[checkpoint_index],checkpoint_hold_s=checkpoint_hold/20.,loads_N=averages,board_support_N=board_mean,four_contact_support=support,knife_position_error_m=pos,knife_rotation_error_rad=angle,ring_bias=ring_bias,knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],q=last['q']);row['ring_contact_target_rad']=desired_ring;row['ring_feedforward_rad']=ring_feedforward;row['ring_feedforward_lag_rad']=feedforward_lag;row['entry_ready']=entry_ready;row['entry_hold_s']=entry_hold/20.;row['advance_rate']=advance_rate;samples.append(row)
    with (out/'palm_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert lost<=4,'Four-finger support lost for >0.2 s';assert tracking_lost<=4,'Knife tracking exceeded 2 mm/0.02 rad for >0.2 s';assert board_mean>.05,'Board support lost';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Part-force bound exceeded'
    assert entry_ready or step*dt-start_s<8.,'Supported entry settling did not qualify within 8 s'
    if step%(control_stride*10)==0:print('PALM_PROGRESS',row['elapsed_s'],virtual_s,averages,pos,angle,flush=True)
    if checkpoint_hold>=60:
     capture(f'palm_checkpoint_{checkpoints[checkpoint_index]}')
     if final:passed=True;break
     checkpoint_index+=1;checkpoint_hold=0
  if not passed:reason='Initial inward movement and four-finger hold not completed within bounded trial'
 except Exception as e:reason=repr(e);(out/'palm_exception.txt').write_text(traceback.format_exc())
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'palm_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,planned_nodes=len(path),last=last,scope='First approximately 1 mm inward motion only, with loaded-command continuity and planned world wrist path and measured-knife ring contact targets. Not full palm seating. No lift, training or demonstrations.'),indent=2));print('PALM_RESULT',passed,reason,flush=True)
test_adapted_palm_path()
