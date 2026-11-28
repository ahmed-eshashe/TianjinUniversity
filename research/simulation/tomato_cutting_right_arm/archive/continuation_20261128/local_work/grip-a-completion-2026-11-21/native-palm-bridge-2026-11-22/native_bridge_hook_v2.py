# Isolated, pre-lift engineering probe. Existing actor tick and physics are unchanged.
def probe_native_bridge():
 global phase,grasp_hand
 import sys
 from pathlib import Path as BridgePath
 bridge_root=BridgePath('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/native-palm-bridge-2026-11-22')
 previous=bridge_root.parent/'palm-force-clearance-2026-11-22'
 sys.path.insert(0,str(previous))
 from search import m as offline_model,validate as validate_pose,refit as refit_contacts
 from bridge import interpolated
 rows=[];plan=[];passed=False;reason=None;scene_before=json.dumps(c,sort_keys=True)
 try:
  assert json.loads((out/'pre_lift_probe_result.json').read_text())['passed'],'Starting four-finger support not acquired'
  measured=dict(last);(out/'bridge_measured_start.json').write_text(json.dumps(measured,indent=2));K=matrix(measured['knife_pose']);H=matrix(measured['hand_pose']);rel=np.linalg.inv(K)@H;hand_start=np.array(measured['q'])[hids];arm_start=np.array(measured['q'])[right];qcommand=target[0,hids].numpy().copy();preload=qcommand-hand_start
  initial=dict(cutting_pose=K.tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=hand_start.tolist());K[2,3]-=min((np.concatenate(offline_model.handle+offline_model.blade)@K[:3,:3].T+K[:3,3])[:,2]);initial['cutting_pose']=K.tolist();projection=refit_contacts(initial);pv=validate_pose(projection,arm_start);assert pv['passed'],'Live contact projection failed'
  endpoint=json.loads((previous/'repaired_sampled_route.json').read_text())['samples'][0]['candidate'];plan=[pv];seed=pv['audit']['arm_q']
  for f in np.linspace(0,1,25)[1:]:
   candidate=interpolated(projection,endpoint,f);node=validate_pose(candidate,seed)
   if not node['passed']:candidate=refit_contacts(candidate);node=validate_pose(candidate,seed)
   plan.append(node);assert node['passed'],f'Live bridge geometry/force failure at {f}'
   seed=node['audit']['arm_q']
  from preload_geometry import PreloadGeometry
  floor=float(json.loads((out/'live_pre_lift_ring_plan.json').read_text())['minimum_target_q'])-.008
  preload_checks=[]
  for idx in [0,12,24]:
   cc=plan[idx]['candidate'];kk=np.array(cc['cutting_pose']);rr=np.eye(4);rr[:3,:3]=cc['hand_rotation_in_knife'];rr[:3,3]=cc['hand_root_in_knife_m'];virtual=dict(relative_tool=np.linalg.inv(rr).tolist(),knife_pose=np.r_[kk[:3,3],Rotation.from_matrix(kk[:3,:3]).as_quat()].tolist());check=PreloadGeometry().check(virtual,cc['joint_rad'],floor,float(c['board_world_bounds'][1][2]));preload_checks.append(check);assert check['passed'],'Ring preload geometry failed along connection'
  (out/'bridge_preload_checks.json').write_text(json.dumps(preload_checks,indent=2))
  (out/'live_bridge_plan.json').write_text(json.dumps(plan,indent=2));print('BRIDGE_PREFLIGHT_PASSED',len(plan),flush=True)
  # Include the unmodified acquired joint state; projection is approached over 0.5 s.
  times=np.r_[0.,.5+np.arange(25)*.25];arm_path=np.vstack([arm_start]+[np.array(n['audit']['arm_q']) for n in plan]);hand_path=np.vstack([hand_start]+[np.array(n['candidate']['joint_rad']) for n in plan]);duration=float(times[-1]);start_s=step*dt;phase='grip_balance';force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;parts=['palm','thumb','index','middle','ring','pinky'];lost=0;hold=0;virtual_s=0.;averages={'ring':.6};supported=True;ring_command=float(target[0,hids[4]])
  for _ in range(round(20./dt)):
   elapsed=step*dt-start_s;arm_goal=np.array([np.interp(virtual_s,times,arm_path[:,j]) for j in range(7)]);hand_goal=np.array([np.interp(virtual_s,times,hand_path[:,j]) for j in range(6)])
   if step%control_stride==0:
    f=averages['ring']
    if f<.50:ring_command=max(floor,ring_command-.0002)
    elif f>4.:ring_command=min(float(hand_start[4]),ring_command+.001)
    elif f>.65:ring_command=min(float(hand_start[4]),ring_command+.0002)
    grasp_hand[4]=ring_command;target[0,hids[0]]=float(hand_goal[0]+preload[0])
   tick(arm_goal,True)
   if supported and averages['ring']>=.50:virtual_s=min(duration,virtual_s+dt)
   velocity=np.array(last['knife_velocity']);assert np.linalg.norm(velocity[:3])<=.2 and np.linalg.norm(velocity[3:])<=1.,'Existing continuation velocity limit exceeded'
   assert last['minimum_tool_height_m']<=.003,'Unexpected lift in pre-lift bridge'
   board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);board_mean=board_sum/control_stride;support=bool(all(means[j]>.3 for j in [1,2,3,4]) and norms[1]@norms[2]<-.5);lost=0 if support else lost+1;hold=hold+1 if support and virtual_s>=duration else 0
    row=dict(sim_s=step*dt,elapsed_s=elapsed,loads_N=dict(zip(parts,means.tolist())),board_support_N=board_mean,four_contact_support=support,hold_s=hold/20.,knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],q=last['q']);row['virtual_path_s']=virtual_s;row['ring_target']=ring_command;rows.append(row);averages=dict(zip(parts,means.tolist()));supported=support
    with (out/'bridge_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.
    assert lost<=4,'Four-finger support lost for >0.2 s'
    assert board_mean>.05,'Board support lost'
    assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Offline part-force cap exceeded during bridge'
    if step%(control_stride*10)==0:print('BRIDGE_PROGRESS',elapsed,virtual_s,row['loads_N'],board_mean,flush=True)
    if hold>=60:break
  actualK=matrix(last['knife_pose']);actualH=matrix(last['hand_pose']);goalK=np.array(endpoint['cutting_pose']);goalrel=np.eye(4);goalrel[:3,:3]=endpoint['hand_rotation_in_knife'];goalrel[:3,3]=endpoint['hand_root_in_knife_m'];goalH=goalK@goalrel
  errors=dict(knife_position_m=float(np.linalg.norm(actualK[:3,3]-goalK[:3,3])),knife_rotation_rad=float(Rotation.from_matrix(actualK[:3,:3].T@goalK[:3,:3]).magnitude()),hand_position_m=float(np.linalg.norm(actualH[:3,3]-goalH[:3,3])),hand_rotation_rad=float(Rotation.from_matrix(actualH[:3,:3].T@goalH[:3,:3]).magnitude()),hand_joint_max_rad=float(np.max(abs(np.array(last['q'])[hids]-np.array(endpoint['joint_rad'])))))
  (out/'bridge_endpoint_errors.json').write_text(json.dumps(errors,indent=2));passed=bool(hold>=59 and errors['knife_position_m']<.002 and errors['knife_rotation_rad']<.02 and errors['hand_position_m']<.002 and errors['hand_rotation_rad']<.02 and errors['hand_joint_max_rad']<.01)
  if not passed:reason='Endpoint mismatch or insufficient supported endpoint hold'
 except Exception as e:reason=repr(e);(out/'bridge_exception.txt').write_text(traceback.format_exc())
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'native_bridge_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=rows,plan_nodes=len(plan),last=last,scope='Connection to repaired path start only; no palm seating, lift, training or demonstrations.'),indent=2));print('BRIDGE_RESULT',passed,reason,flush=True)
probe_native_bridge()
