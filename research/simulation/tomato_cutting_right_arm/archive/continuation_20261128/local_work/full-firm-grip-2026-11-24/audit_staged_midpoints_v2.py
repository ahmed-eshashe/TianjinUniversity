"""Read-only interpolation check; no native authorization."""
from recruitment_screen import *
from scipy.spatial.transform import Slerp
from audit_connection_margin import check
path=json.loads((P/'staged_palm_preflight_v2.json').read_text());assert path['complete'];rows=[]
for i,(aa,bb) in enumerate(zip(path['samples'][:-1],path['samples'][1:])):
 a=aa['candidate'];b=bb['candidate'];arm=(np.array(a['arm_q'])+b['arm_q'])/2;q=(np.array(a['joint_rad'])+b['joint_rad'])/2;Ka=np.array(a['cutting_pose']);Kb=np.array(b['cutting_pose']);K=Ka.copy();K[:3,:3]=Slerp([0,1],Rotation.from_matrix([Ka[:3,:3],Kb[:3,:3]]))(.5).as_matrix();K[:3,3]=(Ka[:3,3]+Kb[:3,3])/2;H=m.hand.kin.transforms(arm)[m.hand.kin.hand_path];X=np.linalg.inv(K)@H;c=dict(arm_q=arm.tolist(),joint_rad=q.tolist(),hand_rotation_in_knife=X[:3,:3].tolist(),hand_root_in_knife_m=X[:3,3].tolist(),cutting_pose=K.tolist());f=check(c)[0];gaps={d:digit_gap(X[:3,:3],X[:3,3],q,d)[0] for d in ['thumb','index','middle','ring','pinky']};rows.append(dict(index=i,force=f,gaps_m=gaps,passed=bool(f['feasible'] and min(gaps.values())>-1e-6 and max(gaps.values())<.0001)));print(i,rows[-1]['passed'],gaps,flush=True)
(P/'staged_midpoint_audit_v2.json').write_text(json.dumps(dict(executable=False,passed=all(r['passed'] for r in rows),samples=rows),indent=2))
