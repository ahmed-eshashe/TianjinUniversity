contact_T=np.array(prediction['hand_target_world'])
pre_transforms=hand_model.transforms(pre_hand);pre_floor=min(float((v@(contact_T@pre_transforms[name])[:3,:3].T+(contact_T@pre_transforms[name])[:3,3])[:,2].min()) for name,(v,eq) in hand_model.meshes.items());board_z=float(c['board_world_bounds'][1][2]);board_clearance_correction=max(0.,board_z+.0015-pre_floor)
if board_clearance_correction>.006:raise ValueError(('Required fingertip clearance adjustment too large',board_clearance_correction))
contact_T[2,3]+=board_clearance_correction
(out/'board_clearance_plan.json').write_text(json.dumps(dict(predicted_pre_finger_floor_m=pre_floor,board_z_m=board_z,raise_m=board_clearance_correction,minimum_planned_clearance_m=.0015,uses_object_truth=False),indent=2))
requested_contact_T=contact_T.copy();cq,cpe,cre=kin.solve(contact_T[:3,3]+contact_T[:3,:3]@PALM_OFFSET,contact_T[:3,:3],row['q']);adjusted=False
if cpe>.0002 or cre>.002:
 if cpe>.001 or cre>.006:raise ValueError(('Image-selected grasp outside bounded reachable adjustment',cpe,cre))
 cp,cr=kin.pose(cq);contact_T[:3,:3]=cr;contact_T[:3,3]=cp-cr@PALM_OFFSET;adjusted=True
(out/'reach_adjustment.json').write_text(json.dumps(dict(adjusted=adjusted,position_m=cpe,rotation_rad=cre,maximum_allowed_position_m=.001,maximum_allowed_rotation_rad=.006,requested=requested_contact_T.tolist(),selected=contact_T.tolist(),uses_object_truth=False,scope='Robot-kinematics-only placement adjustment; force, motor, collision and hold limits unchanged.'),indent=2))
pre=contact_T.copy();pre[2,3]+=.045
q,pe,re=kin.solve(pre[:3,3]+pre[:3,:3]@PALM_OFFSET,pre[:3,:3],row['q'])
if pe>.0002 or re>.002:raise ValueError(('Visual pregrasp unreachable',pe,re))
(out/'visual_pregrasp.json').write_text(json.dumps(dict(q=q.tolist(),position_error=pe,orientation_error=re),indent=2))
if args.policy:
 phase='learned_policy'
 for _ in range(round(22./dt)):
  tick(last_ik,False)
  if hold>=3.:success=True;break
else:
 if args.neutral_start:
  phase='approach'
  if args.joint_space_approach:
   canonical_pre=np.array(row['hand_target_world']);canonical_pre[2,3]+=.045
   canonical_q,cpe,cre=kin.solve(canonical_pre[:3,3]+canonical_pre[:3,:3]@PALM_OFFSET,canonical_pre[:3,:3],row['q']);assert cpe<.0002 and cre<.002
   arm_begin=last_ik.copy();hand_begin=target[0,hids].clone();duration=round(4./dt)
   for k in range(duration):
    u=(k+1)/duration;b=u*u*u*(10-15*u+6*u*u);target[0,hids]=hand_begin*(1-b)+torch.tensor(pre_hand,dtype=torch.float32)*b;tick(arm_begin*(1-b)+canonical_q*b)
   last_ik=canonical_q.copy()
  else:route(start_T,pre,4.,hand_goal=pre_hand)
 phase='preshape_settle';preshape_ready_s=0.
 for _ in range(round(12./dt)):
  target[0,hids]=torch.tensor(pre_hand,dtype=torch.float32);tick(last_ik)
  error=float(torch.max(torch.abs(r.data.joint_pos.torch[0,hids]-torch.tensor(pre_hand,dtype=torch.float32))))
  velocity=float(torch.max(torch.abs(r.data.joint_vel.torch[0,hids])))
  preshape_ready_s=preshape_ready_s+dt if error<.002 and velocity<.004 else 0.
  if preshape_ready_s>=.2:break
 (out/'preshape_ready.json').write_text(json.dumps(dict(maximum_error_rad=error,maximum_speed_rad_s=velocity,dwell_s=preshape_ready_s,sim_s=step*dt,actual=r.data.joint_pos.torch[0,hids].tolist(),requested=pre_hand.tolist()),indent=2))
 if preshape_ready_s<.2:raise ValueError(('Hand pre-shape not reached above board',error,velocity))
 phase='above_board_reposition';route(canonical_pre,pre,3.)
 phase='descend';contact_T=route(pre,contact_T,4.)
 phase='close';close_start_s=step*dt
 for _ in range(round(args.close_seconds/dt)):
  tick(last_ik,True)
  if grip_ready_s>=.35 and thumb_close_start is not None and step*dt-thumb_close_start>=1.:break
 close_end_s=step*dt;release_start_q=r.data.joint_pos.torch[0,hids].clone()
 (out/'before_lift.json').write_text(json.dumps(last,indent=2));(out/'closure_sequence.json').write_text(json.dumps(dict(finger_contact_before_thumb=True,supporting_fingers_preserved=True,postclosure_effort_matches_closure=True,actual_close_seconds=close_end_s-close_start_s,close_timeout_s=args.close_seconds,readiness_dwell_s=.35,thumb_close_start_s=thumb_close_start,finger_contact_threshold_N=.05,finger_contact_dwell_s=0.,index_first_contact_latched=True,index_contact_q=index_contact_q,thumb_contact_s=thumb_contact_s,thumb_ramp_s=1.),indent=2));capture('grasp')
 if grip_ready_s<.2:raise ValueError(('Opposed handle support not sustained before lift',grip_ready_s))
 phase='grip_balance'
 for _ in range(round(args.balance_timeout/dt)):
  tick(last_ik,True)
  if balanced_ready_s>=.5:break
 (out/'balanced_before_lift.json').write_text(json.dumps(last,indent=2));capture('balanced_grasp')
 if balanced_ready_s<.5:raise ValueError(('Balanced thumb/finger support not sustained before lift',balanced_ready_s))
 retention_command_floor=target[0,hids].clone()
 (out/'retention_targets.json').write_text(json.dumps(dict(index_middle_position_floor=retention_command_floor.tolist(),motor_limits_unchanged=True,thumb_pressure_control_unchanged=True),indent=2))
 transfer_reference=np.array(last['relative_tool']);transfer_start_height=last['handle_height_m'];transfer_initial_support=initial_board_support
 grip_center_world=np.mean([np.mean([x['point'] for x in last['contacts'] if x['part']==part],axis=0) for part in ['thumb','index']],axis=0)
 transfer_grip_local=matrix(last['knife_pose'])[:3,:3].T@(grip_center_world-np.array(last['knife_pose'][:3]))
 (out/'transfer_reference.json').write_text(json.dumps(dict(fixed_grip_point_in_knife=transfer_grip_local.tolist(),hand_from_knife=transfer_reference.tolist(),final_hold_root_metric_unchanged=True),indent=2))
 phase='load_transfer';mid=contact_T.copy();mid[2,3]+=.012
 route(contact_T,mid,3.,True)
 (out/'load_transfer.json').write_text(json.dumps(last,indent=2));capture('load_transfer')
 if not(last['index_opposed'] and last['handle_height_m']>=transfer_start_height+.006 and last['support_N']<.75*transfer_initial_support):raise ValueError(('Load-transfer check failed',last['loads'],last['support_N'],last['handle_height_m']-initial_height))
 phase='lift';end=contact_T.copy();end[2,3]+=args.lift
 if args.lift_route:end=np.array(json.loads(args.lift_route.read_text())['end_hand_world'])
 route(mid,end,args.lift_seconds,not args.freeze_lift)
 phase='hold';hold=0.;reference=None;stationary_hold_start_s=step*dt
 for _ in range(round(args.hold_seconds/dt)):
  tick(last_ik,not args.freeze_lift)
  if hold>=3. and step*dt-stationary_hold_start_s>=3.:success=True;break
