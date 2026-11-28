from plan_wrist_prefix4 import *
from observed_board_force_check import check
n=P/'checkpoint_inward_05';source=json.loads((n/'checkpoint_hold_result.json').read_text());assert source['passed'];s=source['last'];path=plan(s,ids);(P/'wrist_prefix4_checkpoint05_preflight.json').write_text(json.dumps(path,indent=2));assert path['passed'];K=mat(s['knife_pose']);snapshot=dict(knife_pose=s['knife_pose'],contacts=source['samples'][-1]['board_contacts']);rows=[]
for i,node in enumerate(path['samples']):
 X=np.linalg.inv(K)@np.array(node['hand_world']);c=dict(cutting_pose=K.tolist(),joint_rad=node['contact_q'],hand_rotation_in_knife=X[:3,:3].tolist(),hand_root_in_knife_m=X[:3,3].tolist());f=check(c,snapshot)[0];rows.append(dict(index=i,force=f,passed=f['feasible']));print('FORCE',i,f['feasible'],flush=True)
r=dict(passed=all(x['passed'] for x in rows),samples=rows);(P/'wrist_prefix4_checkpoint05_force_audit.json').write_text(json.dumps(r,indent=2));assert r['passed']
