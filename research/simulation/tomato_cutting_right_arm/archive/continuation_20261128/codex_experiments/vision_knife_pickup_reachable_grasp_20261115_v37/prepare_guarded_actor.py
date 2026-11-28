from pathlib import Path
import ast
w=Path('.');s=(w/'actor_tripod_v05.py').read_text()
s=s.replace(' from reach_kinematics import ArmKinematics,PALM_OFFSET',' from reach_kinematics import ArmKinematics,PALM_OFFSET\n from plan_contact_seating import HandGeometry',1)
s=s.replace(' kin=ArmKinematics(sim.stage);contact_T=', ' hand_model=HandGeometry(sim.stage)\n kin=ArmKinematics(sim.stage);contact_T=',1)
s=s.replace(" contact_T=np.array(prediction['hand_target_world'])\n requested_contact_T", """ contact_T=np.array(prediction['hand_target_world'])
 pre_transforms=hand_model.transforms(pre_hand);pre_floor=min(float((v@(contact_T@pre_transforms[name])[:3,:3].T+(contact_T@pre_transforms[name])[:3,3])[:,2].min()) for name,(v,eq) in hand_model.meshes.items());board_z=float(c['board_world_bounds'][1][2]);board_clearance_correction=max(0.,board_z+.0015-pre_floor)
 if board_clearance_correction>.006:raise ValueError(('Required fingertip clearance adjustment too large',board_clearance_correction))
 contact_T[2,3]+=board_clearance_correction
 (out/'board_clearance_plan.json').write_text(json.dumps(dict(predicted_pre_finger_floor_m=pre_floor,board_z_m=board_z,raise_m=board_clearance_correction,minimum_planned_clearance_m=.0015,uses_object_truth=False),indent=2))
 requested_contact_T""",1)
s=s.replace('   tick(q,pressure)\n  last_ik=q.copy()', """   tick(q,pressure)
   if phase=='descend' and max(last['loads'][f] for f in ['thumb','index','middle'])>.05:
    last_ik=r.data.joint_pos.torch[0,right].numpy().copy();stopped=matrix(last['hand_pose'])
    (out/'guarded_descent.json').write_text(json.dumps(dict(stopped_on_contact=True,sim_s=step*dt,loads=last['loads'],planned=Tend.tolist(),selected=stopped.tolist()),indent=2));return stopped
  last_ik=q.copy()
  return Tend.copy()""",1)
s=s.replace("   if args.joint_space_approach:\n    arm_begin", """   if args.joint_space_approach:
    canonical_pre=np.array(row['hand_target_world']);canonical_pre[2,3]+=.045
    canonical_q,cpe,cre=kin.solve(canonical_pre[:3,3]+canonical_pre[:3,:3]@PALM_OFFSET,canonical_pre[:3,:3],row['q']);assert cpe<.0002 and cre<.002
    arm_begin""",1)
s=s.replace('tick(arm_begin*(1-b)+q*b)','tick(arm_begin*(1-b)+canonical_q*b)',1).replace('    last_ik=q.copy()\n   else:', '    last_ik=canonical_q.copy()\n   else:',1)
s=s.replace("  phase='descend';route(pre,contact_T,2.)", """  phase='above_board_reposition';route(canonical_pre,pre,3.)
  phase='descend';contact_T=route(pre,contact_T,4.)""",1)
ast.parse(s);assert 'canonical_q*b' in s and "contact_T=route(pre,contact_T,4.)" in s;(w/'actor_tripod_v06.py').write_text(s)
