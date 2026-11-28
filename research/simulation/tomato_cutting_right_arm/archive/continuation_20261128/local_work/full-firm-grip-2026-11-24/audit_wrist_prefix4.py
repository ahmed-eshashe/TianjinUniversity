from recruitment_screen import *
from audit_connection_margin import check
path=json.loads((P/'wrist_prefix4_preflight.json').read_text());s=json.loads((P/'native_recruitment_10/recruitment_result.json').read_text())['last'];K=mat(s['knife_pose']);rows=[]
for i,n in enumerate(path['samples']):
 rel=np.linalg.inv(K)@np.array(n['hand_world']);c=dict(cutting_pose=K.tolist(),joint_rad=n['contact_q'],hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());r=check(c);rows.append(dict(index=i,candidate=c,results=r));print(i,r[0]['feasible'],flush=True)
(P/'wrist_prefix4_force_audit.json').write_text(json.dumps(dict(passed=all(r['results'][0]['feasible'] for r in rows),samples=rows),indent=2))
