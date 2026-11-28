# Isolated coordinated ring/little-finger experiment; original tick and guards retained.
def test_open_fingers():
 global phase,grasp_hand
 import sys
 from pathlib import Path as OpenPath
 root=OpenPath('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/drift-controlled-opening-2026-11-23');sys.path.insert(0,str(root))
 sys.path.insert(0,str(root.parent/'level-wrist-opening-2026-11-22'))
 from plan_level import plan
 from feedback_target import corrected_target,interpolated
 from preload_geometry import PreloadGeometry
 samples=[];passed=False;reason=None;scene_before=json.dumps(c,sort_keys=True);start_s=step*dt;initial=None
 try:
  assert json.loads((out/'orientation_result.json').read_text())['passed'],'Orientation prerequisite did not pass'
  initial=last;capture('open_start');(out/'open_measured_start.json').write_text(json.dumps(initial,indent=2))
  pp=plan(last,list(right)+list(hids));(out/'open_live_plan.json').write_text(json.dumps(pp,indent=2));assert pp['passed'],'Live opening path rejected'
  nodes=pp['samples'];preloads=[]
  for i,node in enumerate(nodes):
   cc=node['candidate'];kk=np.array(cc['cutting_pose']);rr=np.eye(4);rr[:3,:3]=cc['hand_rotation_in_knife'];rr[:3,3]=cc['hand_root_in_knife_m'];virtual=dict(relative_tool=np.linalg.inv(rr).tolist(),knife_pose=np.r_[kk[:3,3],Rotation.from_matrix(kk[:3,:3]).as_quat()].tolist());check=PreloadGeometry().check(virtual,cc['joint_rad'],float(cc['joint_rad'][4])-.028,float(c['board_world_bounds'][1][2]));preloads.append(dict(index=i,check=check));(out/'open_preload_checks.json').write_text(json.dumps(preloads,indent=2));assert check['passed'],'Preload sweep rejected'
  aq=np.array([x['audit']['arm_q'] for x in nodes]);hq=np.array([x['candidate']['joint_rad'] for x in nodes]);duration=max(2.,abs(hq[-1,4]-hq[0,4])/.002,abs(hq[-1,5]-hq[0,5])/.02);times=np.linspace(0,duration,len(nodes));arm_bias=target[0,right].numpy().copy()-aq[0];ring_bias=float(target[0,hids[4]])-hq[0,4];pinky_bias=float(target[0,hids[5]])-hq[0,5];yaw_bias=float(target[0,hids[0]])-hq[0,0];virtual_s=0.;phase='grip_balance';start_s=step*dt;parts=['palm','thumb','index','middle','ring','pinky'];averages=dict.fromkeys(parts,0.);averages['ring']=.55;board_average=float(last['support_N']);support=True;lost=0;tracking_lost=0;stable=0;entry_hold=0;entry_ready=False;force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;expectedK=matrix(last['knife_pose']);qgoal=target[0,right].numpy().copy();arm_from=qgoal.copy();arm_to=qgoal.copy();arm_transition_step=step;feedback_stride=4*control_stride;correction=np.zeros(3);warm_q=None;ring_ff=float(hq[0,4]);ring_desired=ring_ff;ff_lag=0.;pos=0.;feedback_checks=0
  (out/'open_handover.json').write_text(json.dumps(dict(arm_bias_rad=arm_bias.tolist(),max_initial_arm_jump_rad=float(max(abs(aq[0]+arm_bias-target[0,right].numpy()))),duration_s=duration),indent=2));print('OPEN_PREFLIGHT_PASSED',duration,flush=True)
  for _ in range(round(45./dt)):
   if step%feedback_stride==0:
    segment=min(int(virtual_s/duration*(len(nodes)-1)),len(nodes)-2);fraction=float(np.clip((virtual_s-times[segment])/(times[segment+1]-times[segment]),0,1));expected_candidate=interpolated(nodes[segment]['candidate'],nodes[segment+1]['candidate'],fraction);checked=corrected_target(expected_candidate,matrix(last['knife_pose']),expectedK,np.array(last['q'])[right],gain=0.,previous_correction=correction,warm_q=warm_q);checked['sim_s']=step*dt;checked['path_fraction']=virtual_s/duration
    with (out/'feedback_checks.jsonl').open('a') as f:f.write(json.dumps(checked)+'\n')
    assert checked['passed'],'Feedback target failed unchanged geometry/static support checks'
    correction=np.array(checked['correction_m']);warm_q=np.array(checked['candidate']['joint_rad']);ring_desired=float(warm_q[4]);arm_from=qgoal.copy();arm_to=np.array(checked['audit']['arm_q'])+arm_bias;arm_transition_step=step;feedback_checks+=1
   blend=float(np.clip((step-arm_transition_step)/feedback_stride,0,1));qgoal=arm_from+(arm_to-arm_from)*blend
   if step%control_stride==0:
    handgoal=np.array([np.interp(virtual_s,times,hq[:,j]) for j in range(6)]);f=averages['ring']
    if f<.50:ring_bias-=.0002
    elif f>4.:ring_bias+=.001
    elif f>.65:ring_bias+=.0002
    ring_bias=float(np.clip(ring_bias,-.028,0.));ring_ff+=float(np.clip(ring_desired-ring_ff,-.0001,.0001));ff_lag=ring_desired-ring_ff;grasp_hand[4]=float(ring_ff+ring_bias);grasp_hand[5]=float(handgoal[5]+pinky_bias);target[0,hids[0]]=float(handgoal[0]+yaw_bias)
   tick(qgoal,True)
   if entry_ready and support and averages['ring']>=.50 and board_average>=.30 and pos<.001 and abs(ff_lag)<.001:virtual_s=min(duration,virtual_s+dt)
   vel=np.array(last['knife_velocity']);assert np.linalg.norm(vel[:3])<=.2 and np.linalg.norm(vel[3:])<=1.,'Existing continuation velocity limit exceeded';assert last['minimum_tool_height_m']<=.003,'Unexpected lift before seating';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);board_mean=board_sum/control_stride;board_average=board_mean;support=bool(all(means[j]>.3 for j in [1,2,3,4]) and norms[1]@norms[2]<-.5);lost=0 if support else lost+1;actualK=matrix(last['knife_pose']);pos=float(np.linalg.norm(actualK[:3,3]-expectedK[:3,3]));angle=float(Rotation.from_matrix(actualK[:3,:3].T@expectedK[:3,:3]).magnitude());tracking=bool(pos<.002 and angle<.02);tracking_lost=0 if tracking else tracking_lost+1;stable=stable+1 if virtual_s>=duration and support and tracking and board_mean>.05 else 0;entry_hold=entry_hold+1 if support and .50<=means[4]<=.65 and board_mean>.05 else 0;entry_ready=entry_ready or entry_hold>=20;averages=dict(zip(parts,means.tolist()));row=dict(sim_s=step*dt,elapsed_s=step*dt-start_s,path_fraction=virtual_s/duration,loads_N=averages,board_support_N=board_mean,four_contact_support=support,knife_position_error_m=pos,knife_rotation_error_rad=angle,ring_bias=ring_bias,hold_s=stable/20.,entry_ready=entry_ready,hand_rad=np.array(last['q'])[hids].tolist(),knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],q=last['q']);row['wrist_height_change_m']=float(last['hand_pose'][2]-initial['hand_pose'][2]);row['board_advance_gate_N']=.30;row['correction_m']=correction.tolist();row['ring_contact_target_rad']=ring_desired;row['ring_feedforward_rad']=ring_ff;row['ring_feedforward_lag_rad']=ff_lag;row['feedback_checks']=feedback_checks;samples.append(row)
    with (out/'open_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert lost<=4,'Four-finger support lost for >0.2 s';assert tracking_lost<=4,'Knife tracking exceeded 2 mm/0.02 rad for >0.2 s';assert board_mean>.05,'Board support lost';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Part-force bound exceeded';assert entry_ready or step*dt-start_s<8.,'Supported entry settling did not qualify within 8 s'
    if step%(control_stride*10)==0:print('OPEN_PROGRESS',row['elapsed_s'],row['path_fraction'],means[4],angle,row['hold_s'],flush=True)
    if stable>=60:passed=True;capture('open_hold');break
  if not passed:reason='Opening path and supported hold not completed within bounded trial'
 except Exception as e:reason=repr(e);(out/'open_exception.txt').write_text(traceback.format_exc())
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'open_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,last=last,scope='Isolated measured-drift feedback on level-wrist opening; gain 0.0; measured-knife contact refit only, planar correction capped at 1 mm and 0.1 mm/s; 5 Hz validated wrist targets, original 20 Hz finger feedback; advance pauses above 1 mm knife error. Original stop limits unchanged. No lift, demonstrations, or training.'),indent=2));print('OPEN_RESULT',passed,reason,flush=True)
test_open_fingers()
