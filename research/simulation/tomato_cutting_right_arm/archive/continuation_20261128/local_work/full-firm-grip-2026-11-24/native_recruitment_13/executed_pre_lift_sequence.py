contact_T=np.array(prediction['hand_target_world'])
requested_contact_T=contact_T.copy();cq,cpe,cre=kin.solve(contact_T[:3,3]+contact_T[:3,:3]@PALM_OFFSET,contact_T[:3,:3],row['q']);adjusted=False
if cpe>.0002 or cre>.002:
 if cpe>.001 or cre>.006:raise ValueError(('Image-selected grasp outside bounded reachable adjustment',cpe,cre))
 cp,cr=kin.pose(cq);contact_T[:3,:3]=cr;contact_T[:3,3]=cp-cr@PALM_OFFSET;adjusted=True
(out/'reach_adjustment.json').write_text(json.dumps(dict(adjusted=adjusted,position_m=cpe,rotation_rad=cre,maximum_allowed_position_m=.001,maximum_allowed_rotation_rad=.006,requested=requested_contact_T.tolist(),selected=contact_T.tolist(),uses_object_truth=False,scope='Robot-kinematics-only placement adjustment; force, motor, collision and hold limits unchanged.'),indent=2))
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
 phase='preshape_settle';preshape_ready_s=0.
 for _ in range(round(12./dt)):
  target[0,hids]=torch.tensor(pre_hand,dtype=torch.float32);tick(last_ik)
  error=float(torch.max(torch.abs(r.data.joint_pos.torch[0,hids]-torch.tensor(pre_hand,dtype=torch.float32))))
  velocity=float(torch.max(torch.abs(r.data.joint_vel.torch[0,hids])))
  preshape_ready_s=preshape_ready_s+dt if error<.002 and velocity<.004 else 0.
  if preshape_ready_s>=.2:break
 (out/'preshape_ready.json').write_text(json.dumps(dict(maximum_error_rad=error,maximum_speed_rad_s=velocity,dwell_s=preshape_ready_s,sim_s=step*dt,actual=r.data.joint_pos.torch[0,hids].tolist(),requested=pre_hand.tolist()),indent=2))
 if preshape_ready_s<.2:raise ValueError(('Hand pre-shape not reached above board',error,velocity))
 phase='descend';route(pre,contact_T,2.)
