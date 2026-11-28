def tick(qgoal,pressure=False):
 global step,last,hold,reference,initial_height,max_force_seen,max_mimic_error,grip_ready_s,last_command,policy_hidden,policy_initial,policy_previous_action,thumb_close_start,finger_touch_s,balanced_ready_s,index_touch_start
 update_command=step%control_stride==0
 if not update_command:target[:]=last_command
 target[:,right]=torch.tensor(qgoal,dtype=torch.float32)
 if update_command and pressure and not args.compliant and step%4==0 and last is not None:
  for index,part in [(1,'thumb'),(2,'index'),(3,'middle'),(4,'ring'),(5,'pinky')]:
   lowpass[part]=.75*lowpass[part]+.25*last['loads'][part];rate=np.clip(((args.thumb_force if part=='thumb' else args.goal_force)-lowpass[part])*.02,-.08,.08);target[0,hids[index]]+=float(rate*4*dt)
   target[0,hids[index]]=float(np.clip(target[0,hids[index]],.015 if part=='thumb' else .6,min(.315,grasp_hand[index]+.12) if part=='thumb' else min(1.45,grasp_hand[index]+.15)))
 if pressure and args.compliant and phase=='close':
  finger_touch_s=finger_touch_s+dt if last is not None and max(last['loads'][f] for f in fingers)>.2 else 0.
  if thumb_close_start is None and finger_touch_s>=.05:thumb_close_start=step*dt
 if pressure and last is not None and last['loads']['index']>.3 and index_touch_start is None:index_touch_start=step*dt
 if update_command and pressure and args.compliant:
  actual=r.data.joint_pos.torch[0]
  for index,part in [(1,'thumb'),(2,'index'),(3,'middle'),(4,'ring'),(5,'pinky')]:
   if close_end_s is not None and (part in ['ring','pinky'] or (part=='middle' and phase not in ['add_support','lift','hold'])):
    blend=min(1.,max(0.,(step*dt-close_end_s)/2.));target[0,hids[index]]=float(release_start_q[index]-.15*blend);continue
   stiffness=10. if part=='thumb' else 3.;base_effort=args.thumb_effort if part=='thumb' else args.finger_effort;hold_effort={'thumb':.60,'index':.27,'middle':.015,'ring':0.,'pinky':.005}[part];blend=min(1.,max(0.,step*dt-close_end_s)) if close_end_s is not None else 0.;eff=(base_effort+(hold_effort-base_effort)*blend)*min(1.,max(0.,(step*dt-close_start_s)/.5))
   if part=='middle' and phase in ['add_support','lift','hold']:eff=.10*min(1.,max(0.,(step*dt-support_start_s)/.5))
   if part=='index' and close_end_s is not None:
    ramp=0. if index_touch_start is None else min(1.,max(0.,step*dt-index_touch_start))
    eff=min(eff,.10+(.27-.10)*ramp)
   if part=='thumb':
    if thumb_close_start is None:
     target[0,hids[index]]=float(pre_hand[index]);continue
    eff*=min(1.,max(0.,(step*dt-thumb_close_start)/1.))
   target[0,hids[index]]=min(float(actual[hids[index]])+eff/stiffness,float(.315 if part=='thumb' else min(1.45,grasp_hand[index]+args.finger_extra_flex)))
 if pressure and phase in ['add_support','load_transfer','lift','hold'] and 'retention_command_floor' in globals() and update_command:
  # Hold the balanced pinch position instead of tracking fingers opening under load.
  for j in ([1,2,3] if phase in ['lift','hold'] else [1,2]):target[0,hids[j]]=max(float(target[0,hids[j]]),float(retention_command_floor[j]))
 if args.policy and phase=='learned_policy' and update_command:
  rgb,depth=current_images();im=image_tensor(rgb,depth,'cuda')[None]
  if args.vision_ablation=='blank':im[:]=0.
  if policy_initial is None:policy_initial=im.clone()
  with torch.no_grad():
   pred,_,policy_hidden=student(im[:,None],policy_initial,r.data.joint_pos.torch[:,controlled].to('cuda')[:,None],r.data.joint_vel.torch[:,controlled].to('cuda')[:,None],last_command[:,controlled].to('cuda')[:,None],policy_previous_action,policy_hidden)
   action=pred[:,0]*student.action_scale;policy_previous_action=action[:,None];target[:,controlled]=last_command[:,controlled]+action.cpu()
   limits=r.data.soft_joint_pos_limits.torch[:,controlled];target[:,controlled]=torch.maximum(limits[:,:,0],torch.minimum(limits[:,:,1],target[:,controlled]))
 if not update_command:target[:]=last_command
 else:
  bounds=torch.tensor([.04]*7+[.02]*6);difference=target[:,controlled]-last_command[:,controlled];target[:,controlled]=last_command[:,controlled]+torch.maximum(-bounds,torch.minimum(bounds,difference));assert torch.isfinite(target).all()
  if args.policy and phase=='learned_policy':policy_previous_action=(target[:,controlled]-last_command[:,controlled]).to('cuda')[:,None]
  if args.record_demo and step*dt>=.5-1e-8:save_demo_observation()
 last_command=target.clone()
 effort=torch.zeros_like(target);effort[:,arms]=r.data.gravity_compensation_forces.torch[:,arms];r.set_joint_position_target_index(target=target);r.set_joint_velocity_target_index(target=torch.zeros_like(target));r.set_joint_effort_target_index(target=effort);r.write_data_to_sim();knife.write_data_to_sim();sim.step(render=False);r.update(dt);knife.update(dt);step+=1
 last=observe()
 if phase in ['load_transfer','lift','hold'] and 'transfer_reference' in globals():
  rel=np.array(last['relative_tool']);translation=float(np.linalg.norm(rel[:3,:3]@transfer_grip_local+rel[:3,3]-transfer_reference[:3,:3]@transfer_grip_local-transfer_reference[:3,3]));rotation=float(Rotation.from_matrix(rel[:3,:3]@transfer_reference[:3,:3].T).magnitude());last.update(transfer_grip_center_slip_m=translation,transfer_rotation_rad=rotation)
  if translation>.01 or rotation>.261799:
   (out/'retention_stop.json').write_text(json.dumps(last,indent=2));raise ValueError(('Retention stop during lift',translation,rotation))
 for part in lowpass:lowpass[part]+=min(1.,dt/.04)*(last['loads'][part]-lowpass[part])
 last['filtered_loads']=dict(lowpass)
 last['target_q']=target[0].tolist();max_force_seen=max(max_force_seen,last['force_max_N'])
 qactual=np.array(last['q']);errors=[abs(qactual[r.joint_names.index('right_rh_thumb_ip')]-1.86*qactual[hids[1]])]+[abs(qactual[r.joint_names.index('right_rh_'+f+'_dip')]-.89*qactual[hids[2+i]]) for i,f in enumerate(fingers)];max_mimic_error=max(max_mimic_error,max(errors))
 grip_ready_s=grip_ready_s+dt if last['opposed'] and last['loads']['thumb']>.3 and max(last['loads'][f] for f in fingers)>.3 else 0.
 balanced_ready_s=balanced_ready_s+dt if last['index_opposed'] and last['loads']['thumb']>2. and last['loads']['index']>2. and sum(last['loads'][f] for f in ['middle','ring','pinky'])<.8 else 0.
 if phase=='settle':initial_height=last['handle_height_m']
 ready=last['opposed'] and last['handle_height_m']>=initial_height+.05 and last['minimum_tool_height_m']>.003 and last['support_N']<.05
 if ready:
  rel=np.array(last['relative_tool'])
  if reference is None:reference=rel.copy()
  slip=float(np.linalg.norm(rel[:3,3]-reference[:3,3]));turn=float(Rotation.from_matrix(rel[:3,:3]@reference[:3,:3].T).magnitude());ready=slip<=.01 and turn<=.261799;last.update(slip_m=slip,rotation_drift_rad=turn)
 if ready:hold+=dt
 else:hold=0.;reference=None
 last['hold_s']=hold
 if step%24==0:records.append(last)
 if step%240==0:(out/'progress.json').write_text(json.dumps({k:last[k] for k in ['phase','sim_s','loads','support_N','handle_height_m','minimum_tool_height_m','opposed','hold_s']}))
 if last['handle_height_m']<-.04:raise ValueError('Knife dropped off support')
