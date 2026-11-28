from pathlib import Path
import sys,json,numpy as np
P=Path(__file__).resolve().parent;OLD=P.parent/'corrected-grip-palm-path-2026-11-22';sys.path.insert(0,str(OLD))
from palm_planner import matrix,interpolated,m,validate,refit

def fitted_target(expected_candidate,measuredK,seed):
 expectedK=np.array(expected_candidate['cutting_pose']);rel=np.eye(4);rel[:3,:3]=expected_candidate['hand_rotation_in_knife'];rel[:3,3]=expected_candidate['hand_root_in_knife_m'];H=expectedK@rel;K=np.array(measuredK).copy();grounding=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3])[:,2]);assert abs(grounding)<.0002;K[2,3]+=grounding;relative=np.linalg.inv(K)@H;candidate=dict(expected_candidate,cutting_pose=K.tolist(),hand_rotation_in_knife=relative[:3,:3].tolist(),hand_root_in_knife_m=relative[:3,3].tolist());candidate=refit(candidate);r=validate(candidate,seed);r['grounding_m']=float(grounding);return r
if __name__=='__main__':
 n=P/'native_handover_02';rows=json.loads((n/'palm_result.json').read_text())['samples'];route=json.loads((n/'palm_live_route.json').read_text())['samples'];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];checks=[]
 for j in [0,20,35,45,55]:
  s=rows[j];u=s['path_s']/.5;k=min(int(u),len(route)-2);c=interpolated(route[k]['candidate'],route[k+1]['candidate'],u-k);r=fitted_target(c,matrix(s['knife_pose']),np.array(s['q'])[ids[:7]]);r['source_sample']=j;checks.append(r);print(j,r['passed'],r['candidate']['joint_rad'][4]-c['joint_rad'][4],flush=True)
 (P/'contact_target_replay.json').write_text(json.dumps(dict(samples=checks,passed=all(x['passed'] for x in checks)),indent=2))
