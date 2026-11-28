from pathlib import Path
ns={'__file__':str(Path('finalize_grasp_candidate.py').resolve())};exec(Path('finalize_grasp_candidate.py').read_text().split('candidates=[]')[0],ns)
json=ns['json'];np=ns['np'];m=ns['m'];gaps=ns['gaps'];K=ns['K'];W=Path(__file__).resolve().parent
from reach_kinematics import PALM_OFFSET
g=json.loads((W/'grasp_candidate_v04.json').read_text());H0=np.array(g['hand_target_world']);q=np.array(g['hand_joint_rad']);pre=np.array(g['pre_hand_joint_rad']);normal=np.array(g['current_anchors'][1]['normal_knife']);rows=[]
for shift in [.001,.0015,.002,.0025]:
 H=H0.copy();H[:3,3]-=K[:3,:3]@normal*shift;gp=gaps(H,pre);path=[]
 for angle in np.linspace(pre[2],q[2]+.1,31):
  qq=pre.copy();qq[2]=angle;path.append(gaps(H,qq)['right_rh_index_distal'])
 errors=[];seed=np.array(g['q'])
 for dz in [.045,0.,.012,.08]:
  HH=H.copy();HH[2,3]+=dz;seed,pe,re=m.kin.solve(HH[:3,3]+HH[:3,:3]@PALM_OFFSET,HH[:3,:3],seed);errors.append(dict(dz=dz,pe=pe,re=re))
 passed=min(x['board'] for x in gp.values())>.0005 and min(x['blade'] for x in gp.values())>.002 and min(x['handle'] for x in gp.values())>.0005 and min(x['handle'] for x in path)<-.0015 and all(x['pe']<.0003 and x['re']<.003 for x in errors)
 rows.append(dict(shift_m=shift,pass_screen=passed,pre_gaps=gp,minimum_index_path_handle_gap_m=min(x['handle'] for x in path),route_errors=errors,hand_target_world=H.tolist()))
print([(x['shift_m'],x['pass_screen'],x['minimum_index_path_handle_gap_m']) for x in rows]);(W/'reports/contact_entry_screen.json').write_text(json.dumps(rows,indent=2));chosen=next(x for x in rows if x['pass_screen']);H=np.array(chosen['hand_target_world']);A=np.linalg.inv(K)@H;g.update(hand_target_world=H.tolist(),hand_in_knife=A.tolist(),hand_from_knife=np.linalg.inv(A).tolist(),contact_entry_shift_m=chosen['shift_m'],pre_gaps=chosen['pre_gaps']);seed,pe,re=m.kin.solve(H[:3,3]+H[:3,:3]@PALM_OFFSET,H[:3,:3],g['q']);g['q']=seed.tolist();g['arm_joint_rad']=seed.tolist();(W/'grasp_candidate_v05.json').write_text(json.dumps(g,indent=2));o=json.loads((W/'pinch_override_v04.json').read_text());o['grasp']=str(W/'grasp_candidate_v05.json');(W/'pinch_override_v05.json').write_text(json.dumps(o,indent=2))
