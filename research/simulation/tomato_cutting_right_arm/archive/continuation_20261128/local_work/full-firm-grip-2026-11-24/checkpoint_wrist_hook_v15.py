# Isolated continuation from native recruitment10; never modifies baseline assets.
def test_supported_inward():
 global tick,phase,last_ik
 from pathlib import Path as CP
 import sys as cs
 root=CP('/home/omen/Documents/ChatGPT/shahod work/full-firm-grip-2026-11-24');cs.path.insert(0,str(root))
 from plan_counter_wrist_prefix_cached import plan
 from recruitment_screen import m as cm,convex_distance,caps as acquisition_caps
 from fast_full_geometry import GeometryCache
 full_check=GeometryCache().check
 from retention_pressure_force_check import check as force_check
 from project_live_contacts import project as measured_project
 from bounded_wrist_tracking_v4 import correct as correct_rotation
 original_tick=open_original_tick;tick=original_tick;parts=['palm','thumb','index','middle','ring','pinky'];prior=json.loads((out/'checkpoint_hold_result.json').read_text());assert prior['passed']
 Kref=np.array(prior['knife_reference']);scene_before=json.dumps(c,sort_keys=True);samples=[];passed=False;reason=None;checkpoints=[]
 force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;means=np.array([prior['samples'][-1]['loads_N'][p] for p in parts]);normals=np.zeros((6,3));board_vector=np.zeros(3);tracking_lost=0;lost=np.zeros(5,dtype=int);hold=0;path_mm=0.;checkpoint=1;state='handover';start=step*dt;segment_start=start;thumb_goal=float(prior['samples'][-1]['thumb_goal_N']);position=prior['samples'][-1]['knife_position_error_m'];angle=prior['samples'][-1]['knife_rotation_error_rad'];supported=True
 try:
  assert step%control_stride==0,'Handover must start on control boundary'
  prepared=plan(last,list(right)+list(hids));(out/'live_inward_plan.json').write_text(json.dumps(prepared,indent=2));assert prepared['passed'],'Inward geometric preflight rejected'
  nodes=prepared['samples'];initial_hand=target[0,hids].numpy().copy();initial_arm=target[0,right].numpy().copy();bias=np.array(prepared['command_bias']);bias0=bias.copy();arm_bias=initial_arm-np.array(nodes[0]['arm_q']);qgoal=initial_arm.copy();ff=np.array(nodes[0]['contact_q']);hand=initial_hand.copy();Kinitial=matrix(last['knife_pose']);Hinitial=matrix(last['hand_pose']);relative_initial=np.linalg.inv(Kinitial)@Hinitial;measured_target=ff.copy();projection=None;wrist_lag=0.;rotation_feedback=np.zeros(3);translation_feedback=np.zeros(3);rotation_audit=None;pressure_relief=0.;desired_H=np.array(nodes[0]['hand_world']);gap_initial=cm.audit(relative_initial[:3,:3],relative_initial[:3,3],np.array(last['q'])[hids])['right_rh_hand_base_link']['handle']['distance_m'];preflight=[]
  native_board=dict(knife_pose=last['knife_pose'],contacts=prior['samples'][-1]['board_contacts'])
  for i,n in enumerate(nodes):
   rel=np.linalg.inv(Kinitial)@np.array(n['hand_world']);candidate=dict(cutting_pose=Kinitial.tolist(),joint_rad=n['contact_q'],hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());allocation=force_check(candidate,native_board)[0];loaded=full_check(np.array(n['arm_q'])+arm_bias,np.array(n['hand_command']),Kinitial);ok=allocation['feasible'] and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002;preflight.append(dict(index=i,passed=bool(ok),force=allocation,loaded=loaded));(out/'inward_preflight.json').write_text(json.dumps(preflight,indent=2));assert ok,'Loaded or force preflight rejected'
  (out/'inward_preflight.json').write_text(json.dumps(preflight,indent=2));assert np.max(abs(ff+bias-initial_hand))<1e-6
  (out/'inward_handover.json').write_text(json.dumps(dict(initial_hand_command=initial_hand.tolist(),initial_arm_command=initial_arm.tolist(),hand_jump_rad=float(np.max(abs(ff+bias-initial_hand))),arm_jump_rad=0.,knife_reference=Kref.tolist()),indent=2));phase='supported_inward';capture('before_inward')
  for _ in range(round(6.*45./dt)):
   assert step*dt-segment_start<45.,'Original45s segment deadline reached'
   if step%control_stride==0 and state!='handover':
    if step%(4*control_stride)==0:
     projection=measured_project(last,list(right)+list(hids),seed=ff);assert projection['passed'] and all(x['closing_sign']==1 for x in projection['records']),'Measured contact projection or closing direction rejected';measured_target=np.array(projection['joint_rad']);measured_target[0]=ff[0]
     with (out/'inward_measured_projection.jsonl').open('a') as projection_file:projection_file.write(json.dumps(dict(sim_s=step*dt,projection=projection))+'\n')
    if means[1]>.05 and np.linalg.norm(normals[1])>.5:
     desired={2:.4,3:.4,4:(.45 if state=='motion' else .4),5:(.45 if state=='motion' else .4)};projected=sum(max(0.,-float(normals[1]@normals[j]))*min(float(means[j]),desired[j]+.05) for j in [2,3,4,5]);goal=float(np.clip(projected+float(normals[1]@(board_vector+np.array([0.,0.,-cm.mass*9.81]))),.6,2.));signed_displacement=float(normals[1]@(matrix(last['knife_pose'])[:3,3]-Kref[:3,3]));goal=float(np.clip(1.25+1500.*signed_displacement-.6*max(0.,board_mean-2.5),1.,2.));thumb_goal+=float(np.clip(goal-thumb_goal,-.025,.025))
    new_mm=path_mm
    if state=='motion' and supported and np.all(means[1:]>.35) and board_mean<3.0 and wrist_lag<.0002 and np.max(abs(measured_target[1:]-ff[1:]))<.001 and position<.001 and angle<.005:new_mm=min(float(checkpoint),path_mm+.005)
    def interpolate(mm,key):
     u=mm*10.;i=min(int(u),39);f=u-i;return (1-f)*np.array(nodes[i][key])+f*np.array(nodes[i+1][key])
    path_mm=new_mm;ff+=np.clip(measured_target-ff,-.0001,.0001);ff[0]+=float(np.clip(interpolate(path_mm,'contact_q')[0]-ff[0],-.0001,.0001));qgoal=interpolate(path_mm,'arm_q')+arm_bias;desired_H=interpolate(path_mm,'hand_world')
    if state=='motion':
     rotation_audit=correct_rotation(desired_H,Kref,matrix(last['knife_pose']),rotation_feedback,translation_feedback,pressure_relief,board_mean,supported=supported,actualH=matrix(last['hand_pose']));pressure_relief=rotation_audit['pressure_relief_m'];rotation_feedback=np.array(rotation_audit['rotation_correction_rad']);translation_feedback=np.array(rotation_audit['translation_correction_m']);desired_H=np.array(rotation_audit['hand_world']);solved,pe,re=cm.hand.kin.solve(desired_H[:3,3]+desired_H[:3,:3]@np.array([0,0,.065]),desired_H[:3,:3],interpolate(path_mm,'arm_q'));assert pe<.0003 and re<.003,'Original IK tolerance rejected';qgoal=solved+arm_bias;desired_H=np.array(rotation_audit['geometric_hand_world'])
    for j in [1,2,3,4,5]:
     low={1:thumb_goal,2:.4,3:.4,4:(.45 if state=='motion' else .4),5:(.45 if state=='motion' else .4)}[j];high={1:thumb_goal+.15,2:.5,3:.5,4:(.55 if state=='motion' else .5),5:(.55 if state=='motion' else .5)}[j]
     if state=='motion' and j in [2,3,4,5] and means[j]<.35:bias[j]+=.002
     elif state=='motion' and j in [2,3,4,5] and np.any(means[2:]<.35) and means[j]>.7:bias[j]-=.001
     elif means[j]<low:bias[j]+= .0005 if j in [2,3] else (.0004 if j in [4,5] else .0002)
     elif means[j]>high:bias[j]-=.0002
    # Gradually supply the thumb-yaw preload required by the unchanged static force allocation.
    yaw_u=path_mm*10.;yaw_i=min(int(yaw_u),39);yaw_f=yaw_u-yaw_i
    yaw_bias_nodes=[r['force']['command'][0]-nodes[i]['contact_q'][0] for i,r in enumerate(preflight)]
    yaw_bias_goal=(1-yaw_f)*yaw_bias_nodes[yaw_i]+yaw_f*yaw_bias_nodes[yaw_i+1]
    bias[0]+=float(np.clip(yaw_bias_goal-bias[0],-.0001,.0001))
    # Original index/middle positive-preload floor is zero; closing ceiling remains the prior conservative envelope.
    lower_bias=bias0-.01;lower_bias[1:4]=0.;bias=np.clip(bias,lower_bias,bias0+.01);bias=np.minimum(bias,acquisition_caps-ff);newhand=ff+bias
    assert np.all(newhand>=0) and np.all(newhand<=acquisition_caps+1e-9),'Original acquisition joint caps rejected'
    assert np.max(abs(newhand-hand))<=.020001 and np.max(abs(qgoal-last_ik))<=.040001,'Original command slew rejected'
    loaded=full_check(qgoal,newhand,matrix(last['knife_pose']));assert not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002,'Loaded command clearance rejected'
    hand=newhand;target[0,hids]=torch.tensor(hand,dtype=torch.float32);last_ik=qgoal.copy()
   assert abs(qgoal[5])<=.9 and qgoal[1]<=1.9 and np.all(qgoal>=kin.lower) and np.all(qgoal<=kin.upper),'Original arm corridor rejected'
   original_tick(qgoal,False);assert np.linalg.norm(matrix(last['knife_pose'])[:3,3]-Kref[:3,3])<.001,'Conservative probe ended at original1mm soft tracking envelope; originalhardguard unchanged';assert last['force_max_N']<=criteria['maximum_contact_load_N'],'Original maximum contact load exceeded';v=np.array(last['knife_velocity']);assert np.linalg.norm(v[:3])<=.2 and np.linalg.norm(v[3:])<=1.,'Original velocity bound exceeded';assert last['minimum_tool_height_m']<=.003,'Unexpected knife lift';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride:
    continue
   means=force_sum/control_stride;board_mean=board_sum/control_stride;normals=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);K=matrix(last['knife_pose']);H=matrix(last['hand_pose']);wrist_lag=float(np.linalg.norm(H[:3,3]-desired_H[:3,3]));position=float(np.linalg.norm(K[:3,3]-Kref[:3,3]));angle=float(Rotation.from_matrix(K[:3,:3].T@Kref[:3,:3]).magnitude());tracking_lost=0 if position<.002 and angle<.02 else tracking_lost+1;lost=np.where(means[1:]>.3,0,lost+1);opposition=float(normals[1]@normals[2]);supported=bool(np.all(means[1:]>.3) and opposition<-.5);rel=np.linalg.inv(K)@H;world=cm.world(rel[:3,:3],rel[:3,3],np.array(last['q'])[hids]);bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-c['board_world_bounds'][1][2]) for vs in world.values() for v in vs);bl=min(convex_distance(v,b)['distance_m'] for vs in world.values() for v in vs for b in cm.blade)
   cfp,cp,cn,csep,ccount,cstarts=[arr(z) for z in view.get_contact_data(dt=dt)];board_contacts=[]
   for surface in [c['board_path'],c['counter_path']]:
    ci=filters.index(surface)
    for cj in range(int(cstarts[kb,ci]),int(cstarts[kb,ci]+ccount[kb,ci])):board_contacts.append(dict(point=cp[cj].tolist(),normal=cn[cj].tolist(),force_N=float(cfp[cj,0]),separation_m=float(np.ravel(csep[cj])[0])))
   board_vector=sum((np.array(ct['normal'])*ct['force_N'] for ct in board_contacts),np.zeros(3));at_end=state=='motion' and path_mm>=checkpoint-1e-8;pressure_ready=bool(board_mean<2.3 and means[1]<1.8 and np.all(means[2:]<.6) and 1.2<thumb_goal<1.5 and 1.15<means[1]<1.65);hold=hold+1 if supported and position<.001 and angle<.005 and (state!='motion' or at_end) and (state!='feedback_hold' or pressure_ready) else 0
   row=dict(sim_s=step*dt,elapsed_s=step*dt-start,state=state,path_mm=path_mm,support_recovery_condition_now=bool(state=='motion' and np.any(means[2:]<.35)),joint_gravity_compensation_Nm=r.data.gravity_compensation_forces.torch[0].tolist(),bias_rad=bias.tolist(),feedforward_rad=ff.tolist(),rotation_feedback=rotation_audit,desired_hand_world=desired_H.tolist(),command_position_lag_m=float(np.linalg.norm(H[:3,3]-np.array(rotation_audit['hand_world'])[:3,3])) if rotation_audit else wrist_lag,wrist_position_lag_m=wrist_lag,checkpoint=checkpoint,hold_s=hold/20.,loads_N=dict(zip(parts,means.tolist())),board_support_N=board_mean,board_gap_m=bg,blade_gap_m=bl,knife_position_error_m=position,knife_rotation_error_rad=angle,thumb_goal_N=thumb_goal,thumb_index_normal_dot=opposition,five_finger_opposed_support=supported,q=last['q'],target_q=last['target_q'],knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],contacts=last['contacts'],board_contacts=board_contacts);samples.append(row)
   with (out/'inward_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
   force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert tracking_lost<=4,'Knife tracking exceeded2mm/0.02rad for>0.2s';assert max(lost)<=4,'Established finger support lost for>0.2s';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Original part force cap exceeded';assert .65<=board_mean<=4.,'Original board bounds rejected';assert bg>0 and bl>.002,'Actual clearance rejected'
   if step%(20*control_stride)==0:print('INWARD_PROGRESS',state,path_mm,means.tolist(),position,hold/20.,flush=True)
   if hold>=60:
    if state=='handover':state='feedback_hold';hold=0;segment_start=step*dt
    elif state=='feedback_hold':state='motion';hold=0;segment_start=step*dt
    else:
     gap=cm.audit(rel[:3,:3],rel[:3,3],np.array(last['q'])[hids])['right_rh_hand_base_link']['handle']['distance_m'];progress=gap_initial-gap;assert progress>=checkpoint*.001-.0005,'Actual palmward progress insufficient';checkpoints.append(dict(checkpoint=checkpoint,palm_gap_m=gap,actual_inward_m=progress));capture('inward_checkpoint_'+str(checkpoint));print('INWARD_CHECKPOINT',checkpoints[-1],flush=True)
     if checkpoint==4:passed=True;break
     checkpoint+=1;hold=0;segment_start=step*dt
 except Exception as e:reason=repr(e);(out/'inward_exception.txt').write_text(traceback.format_exc())
 finally:tick=original_tick
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'inward_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,checkpoints=checkpoints,last=last,knife_reference=Kref.tolist(),scope='Reconstructed-grip diagnostic4mm coordinated-wrist palm-gap reduction; no end-to-endpickup orfullpalm/lift qualification.'),indent=2));capture('inward_final');print('INWARD_RESULT',passed,reason,flush=True)
test_supported_inward()
