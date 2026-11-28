from recruitment_screen import *
rows=[]
for name in ['checkpoint_wrist_07','checkpoint_wrist_09']:
 p=P/name;stop=json.loads((p/'stop_state.json').read_text());last=json.loads((p/'inward_result.json').read_text())['last'];K=mat(last['knife_pose']);poses=dict(zip(last['body_names'],last['body_poses']));geo=[]
 for body,shapes in m.shapes.items():
  T=np.linalg.inv(K)@mat(poses[body]);verts=[v@T[:3,:3].T+T[:3,3] for v in shapes];distance=min(convex_distance(v,h)['distance_m'] for v in verts for h in m.handle);overlap=max(overlap_radius(v,h) for v in verts for h in m.handle);geo.append(dict(body=body,gap_m=distance,overlap_radius_m=overlap))
 contacts=[]
 for part in ['thumb','index','middle','ring','pinky']:
  for label,state in [('before',last),('stop',stop)]:
   KK=mat(state['knife_pose']);cts=[dict(force_N=x['force_N'],local_point=(KK[:3,:3].T@(np.array(x['point'])-KK[:3,3])).tolist(),normal=x['normal']) for x in state['contacts'] if x['part']==part];contacts.append(dict(part=part,state=label,contacts=cts))
 report=dict(run=name,prestop_time_s=last['sim_s'],stop_time_s=stop['sim_s'],last_minimum_separation_m=last.get('minimum_contact_separation_m'),maximum_pre_stop_overlap_radius_m=max(x['overlap_radius_m'] for x in geo),geometry=geo,contacts=contacts,max_stop_joint_speed_rad_s=max(abs(x) for x in stop['qd']),knife_position_jump_m=(np.array(stop['knife_pose'])[:3]-last['knife_pose'][:3]).tolist());rows.append(report);print(name,'penetration',report['maximum_pre_stop_overlap_radius_m'],'separation',report['last_minimum_separation_m'],flush=True)
(P/'contact_spike_geometry_audit.json').write_text(json.dumps(dict(scope='Pre-stop actual body-pose geometry and native contact evidence; no physics changes',samples=rows),indent=2))
