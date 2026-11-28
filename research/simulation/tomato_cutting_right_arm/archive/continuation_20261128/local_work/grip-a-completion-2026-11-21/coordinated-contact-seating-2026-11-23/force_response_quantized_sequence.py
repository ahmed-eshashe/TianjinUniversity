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
  base=target[0,hids].numpy().astype(np.float64);base_ff=np.array(qualification['samples'][-1]['feedforward_rad']);arm=target[0,right].numpy().copy();fixedK=matrix(json.loads((out/'palm_measured_start.json').read_text())['knife_pose']);nominal=np.array(json.loads((out/'palm_live_route.json').read_text())['samples'][0]['candidate']['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,nominal[2:4]+args.finger_extra_flex);plan=[(j,d) for j in [1,2,3,4] for d in [-.0002,.0002]];start_s=step*dt;phase='grip_balance';control_index=0;active_command=base.copy();previous_command=base.copy();pulse_command=base.copy();force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;lost=tracking_lost=0;last_projection=None
  for _ in range(round(45./dt)):
   if step%control_stride==0:
    relative_index=control_index-60;pulse_index=relative_index//66;within_cycle=relative_index%66
    if relative_index>=0 and pulse_index<len(plan) and within_cycle==0:
     assert len(samples)>=60 and all(row['four_contact_support'] and row['board_support_N']>=.65 and row['knife_position_error_m']<.002 and row['knife_rotation_error_rad']<.02 for row in samples[-60:]),'Pre-pulse three-second supported hold did not qualify'
     j,delta=plan[pulse_index];trial=base.copy();quantized=np.float32(base[j]+delta);quantized=np.nextafter(quantized,np.float32(base[j])) if abs(float(quantized)-base[j])>abs(delta) else quantized;trial[j]=float(quantized);projection=project(last,list(right)+list(hids));assert projection['passed'],'Measured diagnostic contact projection failed';bias=trial-base_ff;bounds=bool(np.all(trial>=limits[:,0]) and np.all(trial<=caps) and np.all(bias[1:4]>=0) and np.all(bias[1:4]<=.1) and -.028<=bias[4]<=0 and trial[4]<=last['q'][hids[4]]+1e-8);loaded=checker.check(projection['candidate'],trial,float(c['board_world_bounds'][1][2])) if bounds else None;accepted=bool(bounds and loaded and loaded['passed']);pulse_command=trial if accepted else base.copy();pulses.append(dict(index=pulse_index,part=parts[j],delta_rad=delta,represented_delta_rad=float(trial[j]-base[j]),accepted=accepted,within_command_bounds=bounds,loaded=loaded,sim_s=step*dt));(out/'force_response_pulses.json').write_text(json.dumps(pulses,indent=2))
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
