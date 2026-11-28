# Isolated object-pose correction; no baseline function or physics changes.
def correct_knife_orientation():
 global phase,grasp_hand
 import sys
 from pathlib import Path as CorrectionPath
 root=CorrectionPath('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/knife-orientation-feedback-2026-11-22');sys.path.insert(0,str(root))
 from planner import plan as correction_plan
 from preload_geometry import PreloadGeometry
 samples=[];plans=[];passed=False;reason=None;scene_before=json.dumps(c,sort_keys=True);parts=['palm','thumb','index','middle','ring','pinky'];start_s=step*dt
 try:
  initial_probe=json.loads((out/'pre_lift_probe_result.json').read_text());assert initial_probe['passed'],'Initial supported pickup hold not qualified'
  assert all(x['four_contact_support'] and x['board_support_N']>.05 for x in initial_probe['samples'][-60:]),'Initial four-finger hold incomplete'
  startK=matrix(last['knife_pose']);(out/'orientation_start.json').write_text(json.dumps(last,indent=2));floor=float(json.loads((out/'live_pre_lift_ring_plan.json').read_text())['minimum_target_q'])-.008;ring_command=float(target[0,hids[4]]);ring_ceiling=float(r.data.joint_pos.torch[0,hids[4]]);phase='grip_balance';averages={'ring':.55};support=True;lost=0;stable=0;force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.
  for cycle in range(4):
   cp=correction_plan(last,list(right)+list(hids));plans.append(cp);(out/'orientation_plans.json').write_text(json.dumps(plans,indent=2));assert cp['passed'],'Live correction geometry/force check failed'
   preload_checks=[]
   for idx in [0,4,8]:
    cc=cp['samples'][idx]['candidate'];kk=np.array(cc['cutting_pose']);rr=np.eye(4);rr[:3,:3]=cc['hand_rotation_in_knife'];rr[:3,3]=cc['hand_root_in_knife_m'];virtual=dict(relative_tool=np.linalg.inv(rr).tolist(),knife_pose=np.r_[kk[:3,3],Rotation.from_matrix(kk[:3,:3]).as_quat()].tolist());check=PreloadGeometry().check(virtual,cc['joint_rad'],floor,float(c['board_world_bounds'][1][2]));preload_checks.append(check);assert check['passed'],'Correction ring preload clearance failed'
   (out/f'orientation_preload_{cycle}.json').write_text(json.dumps(preload_checks,indent=2));goalK=np.array(cp['goal_knife']);path=np.vstack([np.array(n['audit']['arm_q']) for n in cp['samples']]);arm_bias=target[0,right].numpy().copy()-path[0];(out/f'orientation_arm_bias_{cycle}.json').write_text(json.dumps(dict(bias_rad=arm_bias.tolist(),prior_command=target[0,right].tolist(),planned_start=path[0].tolist()),indent=2));virtual_s=0.;after_motion=0.;print('ORIENTATION_PLAN',cycle,cp['start_rotation_error_rad'],flush=True)
   for _ in range(round(8./dt)):
    qgoal=np.array([np.interp(virtual_s,np.linspace(0,2,9),path[:,j]) for j in range(7)])+arm_bias
    if step%control_stride==0:
     f=averages['ring']
     if f<.50:ring_command=max(floor,ring_command-.0002)
     elif f>4.:ring_command=min(ring_ceiling,ring_command+.001)
     elif f>.65:ring_command=min(ring_ceiling,ring_command+.0002)
     grasp_hand[4]=ring_command
    tick(qgoal,True)
    if support and averages['ring']>=.50:virtual_s=min(2.,virtual_s+dt)
    if virtual_s>=2.:after_motion+=dt
    vel=np.array(last['knife_velocity']);assert np.linalg.norm(vel[:3])<=.2 and np.linalg.norm(vel[3:])<=1.,'Existing continuation velocity limit exceeded';assert last['minimum_tool_height_m']<=.003,'Unexpected lift';currentK=matrix(last['knife_pose']);assert Rotation.from_matrix(currentK[:3,:3]@startK[:3,:3].T).magnitude()<=.261799,'Overall correction rotation bound exceeded'
    board_sum+=last['support_N']
    for ct in last['contacts']:
     if ct['part'] in parts:
      j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
    if step%control_stride==0:
     means=force_sum/control_stride;norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);board_mean=board_sum/control_stride;support=bool(all(means[j]>.3 for j in [1,2,3,4]) and norms[1]@norms[2]<-.5);lost=0 if support else lost+1;angle=float(Rotation.from_matrix(currentK[:3,:3].T@goalK[:3,:3]).magnitude());position=float(np.linalg.norm(currentK[:3,3]-goalK[:3,3]));stable=stable+1 if support and board_mean>.05 and angle<.02 and position<.002 else 0;averages=dict(zip(parts,means.tolist()));row=dict(cycle=cycle,elapsed_s=step*dt-start_s,virtual_s=virtual_s,loads_N=averages,board_support_N=board_mean,four_contact_support=support,knife_rotation_error_rad=angle,knife_position_error_m=position,qualified_hold_s=stable/20.,ring_target=ring_command,knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],q=last['q']);samples.append(row)
     with (out/'orientation_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
     force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert lost<=4,'Four-finger support lost for >0.2 s';assert board_mean>.05,'Board support lost';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Part-force bound exceeded'
     if step%(control_stride*10)==0:print('ORIENTATION_PROGRESS',cycle,row['elapsed_s'],virtual_s,angle,means[4],stable/20.,flush=True)
     if stable>=60:passed=True;break
    if after_motion>=3.:break
   if passed:break
   assert virtual_s>=2.,'Correction motion did not finish within its bounded duration'
  if not passed:reason='Knife pose and supported hold not qualified within four bounded corrections'
 except Exception as e:reason=repr(e);(out/'orientation_exception.txt').write_text(traceback.format_exc())
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'orientation_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,planned_cycles=len(plans),last=last,scope='Knife orientation correction only. Full repaired-path start and palm seating remain separate qualification gates.'),indent=2));print('ORIENTATION_RESULT',passed,reason,flush=True)
correct_knife_orientation()
