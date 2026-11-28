from recruitment_screen import *
from retention_pressure_force_check import check
prior=json.loads((P/'checkpoint_wrist_03/checkpoint_hold_result.json').read_text());K=mat(prior['last']['knife_pose']);board=dict(knife_pose=prior['last']['knife_pose'],contacts=prior['samples'][-1]['board_contacts']);plan=json.loads((P/'counter_wrist_prefix4_preflight.json').read_text());rows=[]
for i,n in enumerate(plan['samples']):
 X=np.linalg.inv(K)@np.array(n['hand_world']);c=dict(cutting_pose=K.tolist(),joint_rad=n['contact_q'],hand_rotation_in_knife=X[:3,:3].tolist(),hand_root_in_knife_m=X[:3,3].tolist())
 for goal in [1.25,1.5,1.75,2.]:
  force=check(c,board,thumb_min=goal-.05,thumb_max=goal+.15)[0];rows.append(dict(index=i,thumb_goal_N=goal,passed=force['feasible'],force=force))
report=dict(passed=all(r['passed'] for r in rows),samples=rows,scope='Offline static feasibility only, motion retention not proven');(P/'counter_retention_pressure_audit.json').write_text(json.dumps(report,indent=2));print(report['passed'],len(rows),[(r['index'],r['thumb_goal_N']) for r in rows if not r['passed']])
