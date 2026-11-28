pre=contact_T.copy();pre[2,3]+=.045
q,pe,re=kin.solve(pre[:3,3]+pre[:3,:3]@PALM_OFFSET,pre[:3,:3],row['q'])
if pe>.0002 or re>.002:raise ValueError(('Visual pregrasp unreachable',pe,re))
(out/'visual_pregrasp.json').write_text(json.dumps(dict(q=q.tolist(),position_error=pe,orientation_error=re),indent=2))
check_motion_plan(q,pre,contact_T)
if args.policy:
 phase='learned_policy'
 for _ in range(round(22./dt)):
  tick(last_ik,False)
  if hold>=3.:success=True;break
else:
 if args.neutral_start:
  phase='approach'
  if args.joint_space_approach:
   arm_begin=last_ik.copy();hand_begin=target[0,hids].clone();duration=round(4./dt)
   for k in range(duration):
    u=(k+1)/duration;b=u*u*u*(10-15*u+6*u*u);target[0,hids]=hand_begin*(1-b)+torch.tensor(pre_hand,dtype=torch.float32)*b;tick(arm_begin*(1-b)+q*b)
   last_ik=q.copy()
  else:route(start_T,pre,4.,hand_goal=pre_hand)
 phase='descend';route(pre,contact_T,2.)
 phase='close';close_start_s=step*dt
 for _ in range(round(args.close_seconds/dt)):
  tick(last_ik,True)
  if grip_ready_s>=.35 and thumb_close_start is not None and step*dt-thumb_close_start>=1.:break
 close_end_s=step*dt;release_start_q=r.data.joint_pos.torch[0,hids].clone()
 (out/'before_lift.json').write_text(json.dumps(last,indent=2));(out/'closure_sequence.json').write_text(json.dumps(dict(finger_contact_before_thumb=True,actual_close_seconds=close_end_s-close_start_s,close_timeout_s=args.close_seconds,readiness_dwell_s=.35,thumb_close_start_s=thumb_close_start,finger_contact_threshold_N=.2,finger_contact_dwell_s=.05,thumb_ramp_s=1.),indent=2));capture('grasp')
 if grip_ready_s<.2:raise ValueError(('Opposed handle support not sustained before lift',grip_ready_s))
 phase='grip_balance'
 for _ in range(round(args.balance_timeout/dt)):
  tick(last_ik,True)
  if balanced_ready_s>=.5:break
 (out/'balanced_before_lift.json').write_text(json.dumps(last,indent=2));capture('balanced_grasp')
 if balanced_ready_s<.5:raise ValueError(('Balanced thumb/index support not sustained before lift',balanced_ready_s))
 retention_command_floor=target[0,hids].clone()
 phase='add_support';support_start_s=step*dt;support_ready_s=0.
 for _ in range(round(8./dt)):
  tick(last_ik,True)
  ready=last['index_opposed'] and last['loads']['thumb']>2. and last['loads']['index']>2. and last['loads']['middle']>.3
  support_ready_s=support_ready_s+dt if ready else 0.
  if support_ready_s>=.35:break
 (out/'support_finger_before_lift.json').write_text(json.dumps(dict(dwell_s=support_ready_s,state=last,uses_contact_feedback_only=True),indent=2));capture('support_grasp')
 if support_ready_s<.35:raise ValueError(('Three-finger support not sustained before lift',support_ready_s))
 retention_command_floor=target[0,hids].clone()
 transfer_reference=np.array(last['relative_tool']);contact_points=np.array([x['point'] for x in last['contacts'] if x['part'] in ['thumb','index']]);T=matrix(last['knife_pose']);transfer_grip_local=(contact_points.mean(0)-T[:3,3])@T[:3,:3]
 (out/'retention_floor.json').write_text(json.dumps(dict(target_q=retention_command_floor.tolist(),retained_hand_indices=[1,2,3],physical_effort_limits_unchanged=True),indent=2))
 phase='lift';end=contact_T.copy();end[2,3]+=args.lift
 if args.lift_route:end=np.array(json.loads(args.lift_route.read_text())['end_hand_world'])
 route(contact_T,end,args.lift_seconds,not args.freeze_lift)
 phase='hold';hold=0.;reference=None
 for _ in range(round(args.hold_seconds/dt)):
  tick(last_ik,not args.freeze_lift)
  if hold>=3.:success=True;break
