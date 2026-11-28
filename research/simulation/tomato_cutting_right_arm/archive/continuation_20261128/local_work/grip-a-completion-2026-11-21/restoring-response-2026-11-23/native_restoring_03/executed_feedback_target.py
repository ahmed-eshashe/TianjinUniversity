from pathlib import Path
import sys,json,numpy as np
P=Path(__file__).resolve().parent;PRIOR=P.parent/'level-wrist-opening-2026-11-22';sys.path.insert(0,str(P.parent/'corrected-grip-palm-path-2026-11-22'))
from palm_planner import matrix,interpolated,m,refit,validate

def corrected_target(c,measuredK,referenceK,seed,gain=.5,previous_correction=None,warm_q=None):
 K=np.array(measuredK).copy();expected=np.array(c['cutting_pose']);rel=np.eye(4);rel[:3,:3]=c['hand_rotation_in_knife'];rel[:3,3]=c['hand_root_in_knife_m'];H=expected@rel
 error=K[:3,3]-referenceK[:3,3];correction=np.array([gain*max(0.,error[0]),0.,0.]);length=np.linalg.norm(correction)
 if length>.0001:correction*=.0001/length
 if previous_correction is not None:
  delta=correction-np.array(previous_correction);distance=np.linalg.norm(delta)
  if distance>.00001:delta*=.00001/distance
  correction=np.array(previous_correction)+delta
 H[:3,3]+=correction
 grounding=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3])[:,2]);assert abs(grounding)<.0002;K[2,3]+=grounding;relative=np.linalg.inv(K)@H
 if warm_q is not None:
  warm_q=np.array(warm_q).copy();warm_q[5]=c['joint_rad'][5];c=dict(c,joint_rad=warm_q.tolist())
 fitted=refit(dict(c,cutting_pose=K.tolist(),hand_rotation_in_knife=relative[:3,:3].tolist(),hand_root_in_knife_m=relative[:3,3].tolist()));r=validate(fitted,seed);r.update(correction_m=correction.tolist(),grounding_m=float(grounding),gain=gain);return r
