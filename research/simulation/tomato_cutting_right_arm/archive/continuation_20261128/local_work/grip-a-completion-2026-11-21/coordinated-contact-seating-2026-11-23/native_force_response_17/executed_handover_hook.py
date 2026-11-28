# Isolated coordinated contact targets; original baseline file is read-only.
def test_coordinated_seating():
 global phase,grasp_hand,coordinated_finger_targets
 import sys
 from pathlib import Path as HybridPath
 root=HybridPath('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23');sys.path.insert(0,str(root))
 from contact_control import fitted_target,command_clearance,closing_signs,limits
 from recovery_gap_target import tracked_target
 from ring_loading_force_targets import solve as allocate_seating_force
 from measured_contact_projection import project as project_measured_contacts
 from clearance_cache import ClearanceCache
 clearance_checker=ClearanceCache();measured_clearance_checker=ClearanceCache();allocation_clearance_checker=ClearanceCache()
 from plateau_entry_planner import coarse,densify,interpolated,m as palm_model
 from preload_geometry import PreloadGeometry
 samples=[];passed=False;reason=None;scene_before=json.dumps(c,sort_keys=True);coordinated_finger_targets=None
 try:
  orientation=json.loads((out/'orientation_result.json').read_text());assert orientation['passed'],'Orientation prerequisite did not pass';initial=last;capture('palm_start');(out/'palm_measured_start.json').write_text(json.dumps(initial,indent=2))
  cp=coarse(last,list(right)+list(hids));(out/'palm_live_coarse.json').write_text(json.dumps(cp,indent=2));assert cp['complete'],'Coarse path rejected';dp=densify(cp['samples']);(out/'palm_live_dense.json').write_text(json.dumps(dp,indent=2));assert dp['complete'],'Dense path rejected';path=dp['samples'];(out/'palm_live_route.json').write_text(json.dumps(dict(samples=path),indent=2))
  checkpoints=[4,8,12,16];checkpoint_index=0;checkpoint_results=[];initial_rel=np.linalg.inv(matrix(initial['knife_pose']))@matrix(initial['hand_pose']);initial_gap=palm_model.audit(initial_rel[:3,:3],initial_rel[:3,3],np.array(initial['q'])[hids])['right_rh_hand_base_link']['handle']['distance_m'];hpath=np.array([x['candidate']['joint_rad'] for x in path]);apath=np.array([x['audit']['arm_q'] for x in path]);times=np.arange(len(path))*.5;bias=target[0,hids].numpy().copy()-hpath[0];preloads=[]
  for i,node in enumerate(path):
   cc=node['candidate'];kk=np.array(cc['cutting_pose']);rr=np.eye(4);rr[:3,:3]=cc['hand_rotation_in_knife'];rr[:3,3]=cc['hand_root_in_knife_m'];virtual=dict(relative_tool=np.linalg.inv(rr).tolist(),knife_pose=np.r_[kk[:3,3],Rotation.from_matrix(kk[:3,:3]).as_quat()].tolist());ring_check=PreloadGeometry().check(virtual,cc['joint_rad'],float(cc['joint_rad'][4])-.028,float(c['board_world_bounds'][1][2]));loaded=clearance_checker.check(cc,np.array(cc['joint_rad'])+bias,float(c['board_world_bounds'][1][2]));signs=closing_signs(cc);row=dict(index=i,ring=ring_check,loaded=loaded,signs=signs);preloads.append(row);assert ring_check['passed'] and loaded['passed'] and [x['closing_sign'] for x in signs]==[1,1,1,-1],'Loaded command or closing-direction preflight rejected'
  (out/'palm_preload_checks.json').write_text(json.dumps(preloads,indent=2));parts=['palm','thumb','index','middle','ring','pinky'];stable_loads=np.mean([[x['loads_N'][part] for part in parts] for x in orientation['samples'][-20:]],axis=0);bands={j:(max(.5,.8*stable_loads[j]),min([4,8,4,4,4,4][j]-.1,1.2*stable_loads[j])) for j in [1,2,3]};bands[4]=(.75,.85);minimum_finger_forces=.8*stable_loads[1:4];pressure_goal=np.array(stable_loads).copy();pressure_target=pressure_goal.copy();pressure_ready=0;ring_goal=.60;board_target_min=.75;pressure_initialized=False;pressure_all_supported=True;(out/'force_bands.json').write_text(json.dumps(bands,indent=2));ff=hpath[0].copy();desired=ff.copy();arm_bias=target[0,right].numpy().copy()-apath[0];qgoal=target[0,right].numpy().copy();qinitial=qgoal.copy();arm_from=qgoal.copy();arm_to=qgoal.copy();arm_transition=step;feedback_stride=4*control_stride;checked=path[0];contact_checked=checked;ring_applied=float(target[0,hids[4]]);ring_opening_blocked=False;phase='grip_balance';start_s=step*dt;rotation_correction=np.zeros(3);translation_correction=np.zeros(3);seg=0;state='baseline_hold';state_start=step*dt;virtual_s=0.;support=True;averages=dict(zip(parts,stable_loads));board_average=last['support_N'];lost=tracking_lost=0;hold=0;force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;expectedK=matrix(initial['knife_pose']);pos=0.;lag=0.;baseline_rows=[];handover_rows=[];entry_ready=False
  print('HYBRID_PREFLIGHT_PASSED',len(path),flush=True)
  segment_start_s=start_s
  for _ in range(round((6.+45.*(1+len(checkpoints)))/dt)):
   hq=np.array([np.interp(virtual_s,times,hpath[:,j]) for j in range(6)])
   if state in ('pressure_settle','motion') and step%feedback_stride==0:
    seg=min(int(virtual_s/.5),len(path)-2);fraction=float(np.clip((virtual_s-times[seg])/.5,0,1));candidate=interpolated(path[seg]['candidate'],path[seg+1]['candidate'],fraction);expectedK=np.array(candidate['cutting_pose']);checked=tracked_target(candidate,matrix(last['knife_pose']),matrix(last['hand_pose']),np.array(last['q'])[right],rotation_correction,translation_correction,advance=bool(support and averages['ring']>=max(.60,ring_goal-.05) and board_average>=.65 and lag<.001),translation_advance=state=='motion',translation_recovery=bool(state=='motion' and support and averages['ring']>=max(.60,ring_goal-.05) and board_average>=.30 and pos<.001 and angle<.005 and lag<.001));checked['sim_s']=step*dt;checked['path_s']=virtual_s
    with (out/'live_goal_checks.jsonl').open('a') as f:f.write(json.dumps(checked)+'\n')
    assert checked['passed'],'Measured contact target rejected';contact_checked=project_measured_contacts(last,list(right)+list(hids));assert contact_checked['passed'],'Measured wrist contact projection rejected';command_caps=limits[:,1].copy();command_caps[1]=.315;command_caps[2:4]=np.minimum(1.45,hq[2:4]+args.finger_extra_flex);allocation=allocate_seating_force(contact_checked['candidate'],pressure_target.tolist() if pressure_initialized else [0.,.6,.6,.6,.55,0.],minimum_finger_forces,board_min=board_target_min,command_caps=command_caps);assert allocation['feasible'],'Supported board-force allocation rejected'
    board_update=dict(sim_s=step*dt,measured_board_N=board_average,prior_target_N=board_target_min,attempted=False,accepted=False);base_pressure=np.array(allocation['part_normal_N']);forces_settled=bool(pressure_initialized and max(abs(pressure_goal[1:4]-base_pressure[1:4]))<.02 and all(.8*base_pressure[j]<=averages[parts[j]]<=1.2*base_pressure[j] for j in [1,2,3]))
    if support and averages['ring']>=max(.60,ring_goal-.05) and forces_settled and board_average<.75 and board_target_min<1.-1e-9:
     proposed=min(1.,board_target_min+.01);trial=allocate_seating_force(contact_checked['candidate'],base_pressure.tolist(),minimum_finger_forces,board_min=proposed,command_caps=command_caps);trial_loaded=allocation_clearance_checker.check(contact_checked['candidate'],np.array(contact_checked['candidate']['joint_rad'])+trial['preload_rad'],float(c['board_world_bounds'][1][2])) if trial['feasible'] else None;accepted=bool(trial['feasible'] and trial_loaded and trial_loaded['passed']);board_update.update(attempted=True,proposed_target_N=proposed,accepted=accepted,trial=trial,loaded=trial_loaded)
     if accepted:board_target_min=proposed;allocation=trial
    board_update['applied_target_N']=board_target_min
    with (out/'board_feedback_checks.jsonl').open('a') as board_file:board_file.write(json.dumps(board_update)+'\n')
    pressure_target=np.array(allocation['part_normal_N']);pressure_initialized=True;checked['seating_force_allocation']=allocation;rotation_correction=np.array(checked['rotation_correction_world_rad']);translation_correction=np.array(checked['translation_correction_world_m']);desired=np.array(contact_checked['candidate']['joint_rad']);assert [x['closing_sign'] for x in closing_signs(contact_checked['candidate'])]==[1,1,1,-1],'Contact closing direction changed';arm_from=qgoal.copy();arm_to=np.array(checked['audit']['arm_q'])+arm_bias;arm_transition=step
    with (out/'pressure_allocation_checks.jsonl').open('a') as pressure_file:pressure_file.write(json.dumps(dict(sim_s=step*dt,allocation=allocation))+'\n')
    with (out/'measured_contact_checks.jsonl').open('a') as contact_file:contact_file.write(json.dumps(dict(sim_s=step*dt,projection=contact_checked))+'\n')
   if state in ('pressure_settle','motion'):qgoal=arm_from+(arm_to-arm_from)*float(np.clip((step-arm_transition)/feedback_stride,0,1))
   if step%control_stride==0:
    # Ring target ramps within original safety cap; original command steps and preload bounds retained.
    f=averages['ring'];ring_goal=min(.80,ring_goal+.005) if state in ('pressure_settle','motion') else .60;pressure_pause=bool(state in ('pressure_settle','motion') and f<max(.60,ring_goal-.05))
    if f<max(.60,ring_goal-.05):bias[4]-=.0002
    elif f>4.:bias[4]+=.001
    elif f>ring_goal+.05:bias[4]+=.0002
    bias[4]=np.clip(bias[4],-.028,0.)
    if state in ('pressure_settle','motion') and not pressure_pause:
     pressure_goal[1:4]+=np.clip(pressure_target[1:4]-pressure_goal[1:4],-.005,.005)
     for j in [1,2,3]:bands[j]=(max(.5,.9*pressure_goal[j]),min([4,8,4,4,4,4][j]-.1,1.1*pressure_goal[j]))
    if state!='baseline_hold' and not pressure_pause:
     for j in [1,2,3]:
      low,high=bands[j];f=averages[parts[j]]
      if f<low:bias[j]+=.0002
      elif f>high:bias[j]-=.0002
      bias[j]=np.clip(bias[j],0.,.1)
    if not pressure_pause:ff[1:4]+=np.clip(desired[1:4]-ff[1:4],-.0001,.0001)
    ff[4]+=float(np.clip(desired[4]-ff[4],-.0001,.0001));lag=float(np.max(abs(desired[1:5]-ff[1:5])));ring_request=float(ff[4]+bias[4]);ring_opening_blocked=bool(state in ('pressure_settle','motion') and ring_request>ring_applied and averages['ring']<=ring_goal+.05)
    if ring_opening_blocked:
     held_bias=ring_applied-ff[4];assert -.028-1e-10<=held_bias<=1e-10,'Ring support command cannot be retained within unchanged preload bounds';bias[4]=float(np.clip(held_bias,-.028,0.));ring_request=float(ff[4]+bias[4])
    ring_measured_ceiling=float(last['q'][hids[4]]);ring_ceiling_active=False
    if state in ('pressure_settle','motion') and ring_request>ring_measured_ceiling:
     ring_ceiling_active=True;ring_request=ring_measured_ceiling;held_bias=ring_request-ff[4]
     assert -.028-1e-10<=held_bias<=1e-10,'Measured ring ceiling cannot be retained within unchanged preload bounds'
     assert ring_applied-ring_request<=.0003+1e-8,'Measured ring ceiling requires excess closing slew'
     bias[4]=float(np.clip(held_bias,-.028,0.))
    ring_applied=ring_request;grasp_hand[4]=ring_applied;grasp_hand[5]=float(hq[5]+bias[5]);target[0,hids[0]]=float(hq[0]+bias[0])
    if state!='baseline_hold':
     coordinated_finger_targets={}
     for j in [1,2,3]:
      grasp_hand[j]=float(hq[j]);cap=.315 if j==1 else min(1.45,grasp_hand[j]+args.finger_extra_flex);coordinated_finger_targets[j]=float(np.clip(ff[j]+bias[j],limits[j,0],min(limits[j,1],cap)))
     cmd=np.r_[float(target[0,hids[0]]),[coordinated_finger_targets[j] for j in [1,2,3]],grasp_hand[4],grasp_hand[5]];clearance=clearance_checker.check(checked['candidate'],cmd,float(c['board_world_bounds'][1][2]));assert clearance['passed'],'Loaded hand command clearance rejected';measured_clearance=measured_clearance_checker.check(contact_checked['candidate'],cmd,float(c['board_world_bounds'][1][2]));assert measured_clearance['passed'],'Measured wrist loaded command clearance rejected'
   tick(qgoal,True);at_endpoint=virtual_s>=times[checkpoints[checkpoint_index]]-1e-9
   if state=='motion' and support and averages['ring']>=max(.60,ring_goal-.05) and board_average>=.65 and pos<.001 and angle<.005 and lag<.001 and not at_endpoint:
    slope=float(np.max(np.abs(hpath[min(seg+1,len(path)-1),1:5]-hpath[seg,1:5]))/.5);virtual_s=min(times[checkpoints[checkpoint_index]],virtual_s+dt*min(1.,.002/max(slope,1e-12)))
   vel=np.array(last['knife_velocity']);assert np.linalg.norm(vel[:3])<=.2 and np.linalg.norm(vel[3:])<=1.,'Existing continuation velocity limit exceeded';assert last['minimum_tool_height_m']<=.003,'Unexpected lift before seating';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);board_average=board_sum/control_stride;support=bool(all(means[j]>.3 for j in [1,2,3,4]) and norms[1]@norms[2]<-.5);lost=0 if support else lost+1;actualK=matrix(last['knife_pose']);pos=float(np.linalg.norm(actualK[:3,3]-expectedK[:3,3]));angle=float(Rotation.from_matrix(actualK[:3,:3].T@expectedK[:3,:3]).magnitude());tracking=pos<.002 and angle<.02;tracking_lost=0 if tracking else tracking_lost+1;averages=dict(zip(parts,means.tolist()));hold=hold+1 if state=='motion' and at_endpoint and support and tracking and board_average>=.65 else 0;row=dict(sim_s=step*dt,elapsed_s=step*dt-start_s,state=state,path_s=virtual_s,path_fraction=virtual_s/times[-1],checkpoint_hold_s=hold/20.,loads_N=averages,board_support_N=board_average,four_contact_support=support,knife_position_error_m=pos,knife_rotation_error_rad=angle,rotation_correction_rad=rotation_correction.tolist(),translation_correction_m=translation_correction.tolist(),pressure_goal_N=pressure_goal.tolist(),pressure_target_N=pressure_target.tolist(),pressure_ready_s=pressure_ready/20.,pressure_transition_supported=pressure_all_supported,board_target_min_N=board_target_min,ring_force_goal_N=ring_goal,minimum_finger_forces_N=minimum_finger_forces.tolist(),ring_measured_ceiling_rad=ring_measured_ceiling,ring_ceiling_active=ring_ceiling_active,pressure_paused_for_ring=pressure_pause,ring_opening_blocked=ring_opening_blocked,ring_applied_command_rad=ring_applied,bias_rad=bias.tolist(),feedforward_rad=ff.tolist(),feedforward_lag_rad=lag,knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],q=last['q'],target_q=last['target_q']);samples.append(row)
    with (out/'palm_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    diagnostic_matrix=arr(view.get_contact_force_matrix(dt=dt));friction_forces,friction_points,friction_counts,friction_starts=[arr(v) for v in view.get_friction_data(dt=dt)];diagnostic_pairs=[]
    for body_i,filter_j in [(i,ki) for i in hands]+[(kb,filters.index(p)) for p in [c['board_path'],c['counter_path']]]:
     start_index=int(friction_starts[body_i,filter_j]);end_index=start_index+int(friction_counts[body_i,filter_j]);diagnostic_pairs.append(dict(body=bodies[body_i],other=filters[filter_j],contact_matrix_N=diagnostic_matrix[body_i,filter_j].tolist(),friction_N=friction_forces[start_index:end_index].tolist(),friction_points_m=friction_points[start_index:end_index].tolist()))
    with (out/'contact_vector_diagnostics.jsonl').open('a') as diagnostic_file:diagnostic_file.write(json.dumps(dict(sim_s=step*dt,pairs=diagnostic_pairs,contacts=last['contacts']))+'\n')

    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert lost<=4,'Four-finger support lost for >0.2 s';assert tracking_lost<=4,'Knife tracking exceeded 2 mm/0.02 rad for >0.2 s';assert board_average>.05,'Board support lost';assert board_average<=4.,'Additional measured board-force bound exceeded';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Part-force bound exceeded'
    if state=='baseline_hold':baseline_rows.append(row)
    if state=='hybrid_hold':handover_rows.append(row)
    if step%(control_stride*20)==0:print('HYBRID_PROGRESS',row['elapsed_s'],state,row['path_fraction'],pos,means[4],flush=True)
    if state=='baseline_hold' and step*dt-state_start>=3.:
     assert all(x['four_contact_support'] for x in baseline_rows),'Stationary baseline support incomplete';prior=target[0,hids].numpy().copy();bias=prior-ff;state='hybrid_hold';state_start=step*dt;(out/'hybrid_handover.json').write_text(json.dumps(dict(prior_command=prior.tolist(),initial_ff=ff.tolist(),initial_bias=bias.tolist(),initial_jump_rad=0.),indent=2))
    elif state=='hybrid_hold' and step*dt-state_start>=3.:
     assert all(x['four_contact_support'] for x in handover_rows) and pos<.001,'Stationary coordinated hold failed';state='pressure_settle';state_start=step*dt;segment_start_s=step*dt;entry_ready=True;capture('hybrid_hold')
    if state=='pressure_settle':
     pressure_all_supported=bool(pressure_all_supported and support)
     assert step*dt-state_start<45.,'Lower-pressure stationary hold did not qualify within 45s'
     ready=bool(support and tracking and board_average>=.65 and max(abs(pressure_goal[1:4]-pressure_target[1:4]))<.02 and all(max(.5,.8*pressure_goal[j])<=means[j]<=1.2*pressure_goal[j] for j in [1,2,3]) and means[4]>=max(.60,ring_goal-.05))
     pressure_ready=pressure_ready+1 if ready else 0
     if pressure_ready>=60:
      assert pressure_all_supported,'Pressure transition lost finger support; inward motion rejected'
      passed=True;capture('pressure_hold');print('PRESSURE_HOLD_QUALIFIED',averages,flush=True);break
    if state=='motion':assert step*dt-segment_start_s<45.,'Checkpoint did not qualify within existing 45s segment bound'
    if hold>=60:
     nominal=path[checkpoints[checkpoint_index]]['candidate'];planned_gap=palm_model.audit(np.array(nominal['hand_rotation_in_knife']),np.array(nominal['hand_root_in_knife_m']),np.array(nominal['joint_rad']))['right_rh_hand_base_link']['handle']['distance_m'];actual_rel=np.linalg.inv(matrix(last['knife_pose']))@matrix(last['hand_pose']);actual_gap=palm_model.audit(actual_rel[:3,:3],actual_rel[:3,3],np.array(last['q'])[hids])['right_rh_hand_base_link']['handle']['distance_m'];required=max(.0005,initial_gap-planned_gap-.0005);checkpoint_result=dict(node=checkpoints[checkpoint_index],actual_gap_m=float(actual_gap),actual_inward_m=float(initial_gap-actual_gap),planned_inward_m=float(initial_gap-planned_gap),required_inward_m=float(required),passed=bool(initial_gap-actual_gap>=required));checkpoint_results.append(checkpoint_result);(out/'checkpoint_results.json').write_text(json.dumps(checkpoint_results,indent=2));print('SEATING_CHECKPOINT',checkpoint_result,flush=True);assert checkpoint_result['passed'],'Actual inward progress insufficient; extension rejected';capture(f'palm_checkpoint_{checkpoints[checkpoint_index]}')
     if checkpoint_index==len(checkpoints)-1:passed=True;break
     checkpoint_index+=1;hold=0;segment_start_s=step*dt
  if not passed:reason='Supported prefix and endpoint hold not completed within bounded trial'
 except Exception as e:reason=repr(e);(out/'palm_exception.txt').write_text(traceback.format_exc())
 coordinated_finger_targets=None;assert json.dumps(c,sort_keys=True)==scene_before
 (out/'diagnostic_pressure_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,last=last,scope='Stationary pressure qualification only, using previously supported trial15 force targets, before a command-response diagnostic. No inward progression, palm or lift qualification.'),indent=2));print('HYBRID_RESULT',passed,reason,flush=True)
test_coordinated_seating()

# Isolated diagnostic; no path advancement, training, or physics changes.
def test_force_response():
 global coordinated_finger_targets,grasp_hand,phase
 import sys
 from pathlib import Path as DiagnosticPath
 root=DiagnosticPath('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23');sys.path.insert(0,str(root))
 from contact_control import limits
 from measured_contact_projection import project
 from clearance_cache import ClearanceCache
 samples=[];pulses=[];passed=False;reason=None;checker=ClearanceCache();parts=['palm','thumb','index','middle','ring','pinky'];scene_before=json.dumps(c,sort_keys=True)
 try:
  qualification=json.loads((out/'diagnostic_pressure_result.json').read_text());assert qualification['passed'],'Stationary pressure prerequisite failed'
  base=target[0,hids].numpy().copy();base_ff=np.array(qualification['samples'][-1]['feedforward_rad']);arm=target[0,right].numpy().copy();fixedK=matrix(json.loads((out/'palm_measured_start.json').read_text())['knife_pose']);nominal=np.array(json.loads((out/'palm_live_route.json').read_text())['samples'][0]['candidate']['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,nominal[2:4]+args.finger_extra_flex);plan=[(j,d) for j in [1,2,3,4] for d in [-.0002,.0002]];start_s=step*dt;phase='grip_balance';control_index=0;active_command=base.copy();previous_command=base.copy();pulse_command=base.copy();force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;lost=tracking_lost=0;last_projection=None
  for _ in range(round(45./dt)):
   if step%control_stride==0:
    relative_index=control_index-60;pulse_index=relative_index//66;within_cycle=relative_index%66
    if relative_index>=0 and pulse_index<len(plan) and within_cycle==0:
     assert len(samples)>=60 and all(row['four_contact_support'] and row['board_support_N']>=.65 and row['knife_position_error_m']<.002 and row['knife_rotation_error_rad']<.02 for row in samples[-60:]),'Pre-pulse three-second supported hold did not qualify'
     j,delta=plan[pulse_index];trial=base.copy();trial[j]+=delta;projection=project(last,list(right)+list(hids));assert projection['passed'],'Measured diagnostic contact projection failed';bias=trial-base_ff;bounds=bool(np.all(trial>=limits[:,0]) and np.all(trial<=caps) and np.all(bias[1:4]>=0) and np.all(bias[1:4]<=.1) and -.028<=bias[4]<=0 and trial[4]<=last['q'][hids[4]]+1e-8);loaded=checker.check(projection['candidate'],trial,float(c['board_world_bounds'][1][2])) if bounds else None;accepted=bool(bounds and loaded and loaded['passed']);pulse_command=trial if accepted else base.copy();pulses.append(dict(index=pulse_index,part=parts[j],delta_rad=delta,accepted=accepted,within_command_bounds=bounds,loaded=loaded,sim_s=step*dt));(out/'force_response_pulses.json').write_text(json.dumps(pulses,indent=2))
    active_command=pulse_command.copy() if relative_index>=0 and pulse_index<len(plan) and within_cycle<5 else base.copy();assert np.max(abs(active_command-previous_command))<=.0002+1e-8,'Diagnostic command step exceeds original step';assert np.all(active_command>=limits[:,0]) and np.all(active_command<=caps),'Diagnostic absolute command bound';assert active_command[4]<=last['q'][hids[4]]+1e-8,'Measured ring command ceiling violated';previous_command=active_command.copy()
    if control_index%4==0:
     last_projection=project(last,list(right)+list(hids));assert last_projection['passed'],'Measured diagnostic geometry rejected'
    loaded=checker.check(last_projection['candidate'],active_command,float(c['board_world_bounds'][1][2]));assert loaded['passed'],'Diagnostic loaded command clearance rejected';coordinated_finger_targets={j:float(active_command[j]) for j in [1,2,3]};target[0,hids[0]]=float(active_command[0]);grasp_hand[4]=float(active_command[4]);grasp_hand[5]=float(active_command[5])
   tick(arm,True);vel=np.array(last['knife_velocity']);assert np.linalg.norm(vel[:3])<=.2 and np.linalg.norm(vel[3:])<=1.,'Existing continuation velocity limit exceeded';assert last['minimum_tool_height_m']<=.003,'Unexpected lift';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);board=board_sum/control_stride;support=bool(all(means[j]>.3 for j in [1,2,3,4]) and norms[1]@norms[2]<-.5);lost=0 if support else lost+1;K=matrix(last['knife_pose']);position=float(np.linalg.norm(K[:3,3]-fixedK[:3,3]));angle=float(Rotation.from_matrix(K[:3,:3].T@fixedK[:3,:3]).magnitude());tracking=position<.002 and angle<.02;tracking_lost=0 if tracking else tracking_lost+1;row=dict(sim_s=step*dt,elapsed_s=step*dt-start_s,control_index=control_index,command_rad=active_command.tolist(),loads_N=dict(zip(parts,means.tolist())),board_support_N=board,four_contact_support=support,knife_position_error_m=position,knife_rotation_error_rad=angle,knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],q=last['q'],target_q=last['target_q']);samples.append(row)
    with (out/'force_response_progress.jsonl').open('a') as record:record.write(json.dumps(row)+'\n')
    diagnostic_matrix=arr(view.get_contact_force_matrix(dt=dt));friction_forces,friction_points,friction_counts,friction_starts=[arr(v) for v in view.get_friction_data(dt=dt)];pairs=[]
    for bi,fj in [(i,ki) for i in hands]+[(kb,filters.index(path)) for path in [c['board_path'],c['counter_path']]]:
     first=int(friction_starts[bi,fj]);end=first+int(friction_counts[bi,fj]);pairs.append(dict(body=bodies[bi],other=filters[fj],contact_matrix_N=diagnostic_matrix[bi,fj].tolist(),friction_N=friction_forces[first:end].tolist(),friction_points_m=friction_points[first:end].tolist()))
    normal_forces,contact_points,contact_normals,separations,contact_counts,contact_starts=[arr(v) for v in view.get_contact_data(dt=dt)];board_contacts=[]
    for surface in [c['board_path'],c['counter_path']]:
     fj=filters.index(surface);first=int(contact_starts[kb,fj]);end=first+int(contact_counts[kb,fj])
     for ci in range(first,end):board_contacts.append(dict(surface=surface,force_N=float(normal_forces[ci,0]),point_m=contact_points[ci].tolist(),normal=contact_normals[ci].tolist(),separation_m=float(np.asarray(separations[ci]).reshape(-1)[0])))
    with (out/'force_response_vectors.jsonl').open('a') as vector_record:vector_record.write(json.dumps(dict(sim_s=step*dt,pairs=pairs,contacts=last['contacts'],board_contacts=board_contacts,knife_pose=last['knife_pose']))+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert lost<=4,'Four-finger support lost for >0.2s';assert tracking_lost<=4,'Knife tracking exceeded2mm/0.02rad for >0.2s';assert board>.05,'Board support lost';assert board<=4.,'Existing additional measured board cap exceeded';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Part-force cap exceeded';assert board>=.65,'Diagnostic board-support margin lost'
    if control_index%20==0:print('FORCE_RESPONSE_PROGRESS',row['elapsed_s'],len(pulses),means[4],board,flush=True)
    control_index+=1
    if control_index>=60+66*len(plan):passed=True;break
 except Exception as e:reason=repr(e);(out/'force_response_exception.txt').write_text(traceback.format_exc())
 coordinated_finger_targets=None;assert json.dumps(c,sort_keys=True)==scene_before;(out/'force_response_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,pulses=pulses,scope='Stationary bounded command-response diagnostic only. No inward progression, firm-grip qualification, training or demonstration collection.'),indent=2));print('FORCE_RESPONSE_RESULT',passed,reason,flush=True)
test_force_response()
