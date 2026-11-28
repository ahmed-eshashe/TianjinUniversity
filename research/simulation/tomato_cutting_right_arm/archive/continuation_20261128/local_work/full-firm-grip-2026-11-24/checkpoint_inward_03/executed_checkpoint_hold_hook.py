# A reconstructed initial condition for diagnostics; never end-to-end pickup proof.
def qualify_reconstructed_grip():
 global phase,last_ik,open_original_tick
 source=json.loads(Path('/home/omen/Documents/ChatGPT/shahod work/full-firm-grip-2026-11-24/native_recruitment_10/recruitment_result.json').read_text());ref=np.array(source['knife_reference']);parts=['palm','thumb','index','middle','ring','pinky'];force=np.zeros(6);normals=np.zeros((6,3));board_force=0.;samples=[];hold=0;passed=False;reason=None;lost=np.zeros(5,dtype=int);latched=np.zeros(5,dtype=bool);tracking_lost=0;phase='reconstructed_grip_hold';open_original_tick=tick;last_ik=np.array(checkpoint_state['target_q'])[right];initial_body_error=None
 try:
  from fast_full_geometry import GeometryCache
  geometry=GeometryCache()
  for _ in range(round(45./dt)):
   tick(last_ik,False)
   if initial_body_error is None:
    old={name:pose for name,pose in zip(checkpoint_state['body_names'],checkpoint_state['body_poses'])};errors=[np.linalg.norm(np.array(pose[:3])-old[name][:3]) for name,pose in zip(last['body_names'],last['body_poses'])];initial_body_error=float(max(errors));rotation_errors=[float((Rotation.from_quat(pose[3:]).inv()*Rotation.from_quat(old[name][3:])).magnitude()) for name,pose in zip(last['body_names'],last['body_poses'])];assert max(rotation_errors)<.01,'Reconstructed body orientation mismatch';assert initial_body_error<.001,'Reconstructed body positions do not match recorded grip';(out/'reconstruction_pose_audit.json').write_text(json.dumps(dict(maximum_body_position_difference_m=initial_body_error,maximum_body_rotation_difference_rad=max(rotation_errors),joint_velocities_initialized_to_zero=True,source_joint_velocities_unavailable=True,knife_velocity_restored=True,physics_warm_start_not_restored=True,end_to_end_pickup_qualified=False),indent=2))
   v=np.array(last['knife_velocity']);assert np.linalg.norm(v[:3])<=.2 and np.linalg.norm(v[3:])<=1.,'Original continuation velocity limit';assert last['force_max_N']<=criteria['maximum_contact_load_N'];assert last['minimum_tool_height_m']<=.003,'Unexpected lift';board_force+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force[j]+=ct['force_N'];normals[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride:continue
   means=force/control_stride;board_mean=board_force/control_stride;nn=normals/np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-12);opposition=float(nn[1]@nn[2]);K=matrix(last['knife_pose']);pos=float(np.linalg.norm(K[:3,3]-ref[:3,3]));angle=float(Rotation.from_matrix(K[:3,:3].T@ref[:3,:3]).magnitude());latched|=means[1:]>.3;lost=np.where((means[1:]>.3)|~latched,0,lost+1);tracking_lost=0 if pos<.002 and angle<.02 else tracking_lost+1;supported=bool(np.all(means[1:]>.3) and opposition<-.5);hold=hold+1 if supported and pos<.001 and angle<.005 else 0;geo=geometry.check(np.array(last['q'])[right],np.array(last['q'])[hids],K);row=dict(sim_s=step*dt,elapsed_s=step*dt,loads_N=dict(zip(parts,means.tolist())),board_support_N=board_mean,knife_position_error_m=pos,knife_rotation_error_rad=angle,thumb_index_normal_dot=opposition,five_finger_opposed_support=supported,hold_s=hold/20.,thumb_goal_N=float(source['samples'][-1]['thumb_goal_N']),q=last['q'],target_q=last['target_q'],knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],board_gap_m=geo['board_gap_m'],blade_gap_m=geo['blade_gap_m']);samples.append(row)
   fp,points,normals_native,separations,count,starts=[arr(z) for z in view.get_contact_data(dt=dt)];native_hand=[];native_board=[]
   for body_index in hands:
    for cj in range(int(starts[body_index,ki]),int(starts[body_index,ki]+count[body_index,ki])):
     local=(points[cj]-K[:3,3])@K[:3,:3]
     if float(fp[cj,0])>.05 and np.max(heq[:,:3]@local+heq[:,3])<=.003:native_hand.append(dict(body=bodies[body_index],point=points[cj].tolist(),normal=normals_native[cj].tolist(),force_N=float(fp[cj,0])))
   for surface in [c['board_path'],c['counter_path']]:
    ci=filters.index(surface)
    for cj in range(int(starts[kb,ci]),int(starts[kb,ci]+count[kb,ci])):native_board.append(dict(surface=surface,point=points[cj].tolist(),normal=normals_native[cj].tolist(),force_N=float(fp[cj,0]),separation_m=float(np.ravel(separations[cj])[0])))
   row['native_hand_contacts']=native_hand;row['board_contacts']=native_board
   with (out/'checkpoint_hold_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
   force[:]=0;normals[:]=0;board_force=0.;assert np.all(means<=np.array([4,8,4,4,4,4])),'Original part force cap';assert .65<=board_mean<=4.,'Original board support bounds';assert max(lost)<=4,'Established support loss>0.2s';assert tracking_lost<=4,'Original2mm/.02rad tracking stop';assert not geo['self_intersections'] and not geo['knife_nonhand_intersections'] and geo['board_gap_m']>0 and geo['blade_gap_m']>.002,'Actual reconstructed clearance rejected'
   if step%(control_stride*20)==0:print('RECONSTRUCTED_HOLD',step*dt,means.tolist(),pos,hold/20.,flush=True)
   if hold>=60:passed=True;break
 except Exception as e:reason=repr(e);(out/'checkpoint_hold_exception.txt').write_text(traceback.format_exc())
 (out/'checkpoint_hold_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,last=last,samples=samples,knife_reference=ref.tolist(),end_to_end_pickup_qualified=False,firm_grip_qualified=False,scope='Native requalification of reconstructed recorded grip; zero initial joint velocity and cold contact solver. Diagnostic only.'),indent=2));capture('reconstructed_hold');print('RECONSTRUCTED_HOLD_RESULT',passed,reason,flush=True);assert passed,'Reconstructed grip failed qualification'
qualify_reconstructed_grip()
