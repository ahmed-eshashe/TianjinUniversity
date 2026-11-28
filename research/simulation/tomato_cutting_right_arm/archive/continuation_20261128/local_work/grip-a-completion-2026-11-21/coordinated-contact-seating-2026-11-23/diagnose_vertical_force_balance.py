from contact_control import *
source=(P/'observed_board_force_targets.py').read_text();needle=' return out\n';assert source.count(needle)==1
source=source.replace(needle," if lp.success:out.update(world_hand_force_N=(K[:3,:3]@(A[:3,:nhand]@lp.x[:nhand])).tolist(),world_board_force_N=(K[:3,:3]@(Bboard[:3]@lp.x[nhand:nw])).tolist(),world_gravity_N=(K[:3,:3]@g).tolist())\n"+needle)
ns={};exec(compile(source,'<offline_force_diagnostic>','exec'),ns)
run=P/'native_motion_force_window_entry_21';inp=json.loads((run/'board_model_inputs.jsonl').read_text().splitlines()[-1]);lp=ns['solve'](inp['candidate'],inp['desired_part_normal_N'],inp['minimum_finger_forces_N'],.75,inp['command_caps'],inp['state'],inp['board_contacts']);vectors=[json.loads(x) for x in (run/'contact_vector_diagnostics.jsonl').read_text().splitlines()][-60:];sums=[]
for row in vectors:
 hn=np.zeros(3);hf=np.zeros(3);bn=np.zeros(3);bf=np.zeros(3)
 for pair in row['pairs']:
  normal=np.array(pair['contact_matrix_N']);friction=np.sum(np.asarray(pair['friction_N']).reshape(-1,3),axis=0) if pair['friction_N'] else np.zeros(3)
  if pair['body'].endswith('/MountedKnife'):bn+=normal;bf+=friction
  else:hn+=normal;hf+=friction
 sums.append(np.r_[hn,hf,bn,bf])
mean=np.mean(sums,axis=0);hn,hf,bn,bf=np.split(mean,4);g=np.array(lp['world_gravity_N']);residuals={str(sign):(-hn+sign*hf+bn-sign*bf+g).tolist() for sign in [-1,1]};report=dict(source_run=run.name,windows=len(vectors),native_hand_normal_on_hand_N=hn.tolist(),native_hand_friction_reported_N=hf.tolist(),native_board_normal_on_knife_N=bn.tolist(),native_board_friction_reported_N=bf.tolist(),gravity_N=g.tolist(),two_friction_sign_balance_residuals_N=residuals,model_hand_force_on_knife_N=lp['world_hand_force_N'],model_board_force_on_knife_N=lp['world_board_force_N'],scope='Read-only steady-window force accounting. Both friction sign conventions shown; model feasibility alone does not establish realized tangential forces.');(P/'native21_vertical_force_balance.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
