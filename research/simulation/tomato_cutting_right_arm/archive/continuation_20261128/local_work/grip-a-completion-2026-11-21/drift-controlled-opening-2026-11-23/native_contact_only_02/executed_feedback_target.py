from pathlib import Path
import sys,json,numpy as np
P=Path(__file__).resolve().parent;PRIOR=P.parent/'level-wrist-opening-2026-11-22';sys.path.insert(0,str(P.parent/'corrected-grip-palm-path-2026-11-22'))
from palm_planner import matrix,interpolated,m,refit,validate

def corrected_target(c,measuredK,referenceK,seed,gain=.5,previous_correction=None,warm_q=None):
 K=np.array(measuredK).copy();expected=np.array(c['cutting_pose']);rel=np.eye(4);rel[:3,:3]=c['hand_rotation_in_knife'];rel[:3,3]=c['hand_root_in_knife_m'];H=expected@rel
 error=K[:3,3]-referenceK[:3,3];correction=-gain*error;correction[2]=0.;length=np.linalg.norm(correction)
 if length>.001:correction*=.001/length
 if previous_correction is not None:
  delta=correction-np.array(previous_correction);distance=np.linalg.norm(delta)
  if distance>.00002:delta*=.00002/distance
  correction=np.array(previous_correction)+delta
 H[:3,3]+=correction
 grounding=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3])[:,2]);assert abs(grounding)<.0002;K[2,3]+=grounding;relative=np.linalg.inv(K)@H
 if warm_q is not None:
  warm_q=np.array(warm_q).copy();warm_q[5]=c['joint_rad'][5];c=dict(c,joint_rad=warm_q.tolist())
 fitted=refit(dict(c,cutting_pose=K.tolist(),hand_rotation_in_knife=relative[:3,:3].tolist(),hand_root_in_knife_m=relative[:3,3].tolist()));r=validate(fitted,seed);r.update(correction_m=correction.tolist(),grounding_m=float(grounding),gain=gain);return r
if __name__=='__main__':
 n=PRIOR/'native_level_01';rows=json.loads((n/'open_result.json').read_text())['samples'];route=json.loads((n/'open_live_plan.json').read_text())['samples'];start=json.loads((n/'open_measured_start.json').read_text());ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];checks=[]
 for gain in [.25,.5]:
  for j in [0,60,120,180]:
   s=rows[j];u=s['path_fraction']*(len(route)-1);k=min(int(u),len(route)-2);c=interpolated(route[k]['candidate'],route[k+1]['candidate'],u-k);r=corrected_target(c,matrix(s['knife_pose']),matrix(start['knife_pose']),np.array(s['q'])[ids[:7]],gain);r.update(source_sample=j,source_time=s['elapsed_s'],source_fraction=s['path_fraction']);checks.append(r);(P/'feedback_replay.json').write_text(json.dumps(checks,indent=2));print(gain,j,r['passed'],np.rad2deg(r['candidate']['joint_rad'][4]),flush=True)
