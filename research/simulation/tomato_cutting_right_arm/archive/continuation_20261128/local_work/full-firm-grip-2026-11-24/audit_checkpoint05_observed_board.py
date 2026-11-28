from fast_full_geometry import *
from observed_board_force_check import check
n=P/'checkpoint_inward_05';r=json.loads((n/'checkpoint_hold_result.json').read_text());s=r['last'];snapshot=dict(knife_pose=s['knife_pose'],contacts=r['samples'][-1]['board_contacts']);K=mat(s['knife_pose']);path=json.loads((n/'live_inward_plan.json').read_text());rows=[]
for i,node in enumerate(path['samples']):
 X=np.linalg.inv(K)@np.array(node['hand_world']);c=dict(cutting_pose=K.tolist(),joint_rad=node['contact_q'],hand_rotation_in_knife=X[:3,:3].tolist(),hand_root_in_knife_m=X[:3,3].tolist());f=check(c,snapshot)[0];rows.append(dict(index=i,force=f,passed=f['feasible']));print(i,f['feasible'],flush=True)
(P/'checkpoint05_observed_board_force_audit.json').write_text(json.dumps(dict(passed=all(r['passed'] for r in rows),samples=rows),indent=2))
