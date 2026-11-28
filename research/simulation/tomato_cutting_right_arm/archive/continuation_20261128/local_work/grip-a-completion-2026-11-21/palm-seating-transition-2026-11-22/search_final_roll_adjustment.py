"""Check small table-supported knife-roll changes at promising contact-preserving wrist detours."""
import json,numpy as np
from scipy.spatial.transform import Rotation
from transition_checks import m,R,check_pose
rows=json.loads((R/'wrist_detour_search.json').read_text());states=[x for x in rows if x.get('force',{}).get('feasible')];out=[];pivot=np.concatenate(m.handle).mean(0);kv=np.concatenate(m.handle+m.blade)
for state in states:
 base=state['candidate'];K0=np.array(base['cutting_pose']);pw=K0[:3,:3]@pivot+K0[:3,3]
 for angle in [-6,-4,-2,2,4,6]:
  K=K0.copy();K[:3,:3]=K0[:3,:3]@Rotation.from_euler('x',angle,degrees=True).as_matrix();K[:3,3]=pw-K[:3,:3]@pivot;K[2,3]=-min((kv@K[:3,:3].T)[:,2]);c=dict(base,cutting_pose=K.tolist());a=check_pose(c,state['full_audit']['arm_q']);row=dict(detour_kind=state['kind'],detour_value=state['value'],additional_roll_deg=angle,candidate=c,audit=a);out.append(row);print(state['kind'],state['value'],angle,a['passed'],a.get('minimum_environment_clearance_m'),a.get('force',{}).get('feasible'),flush=True);(R/'final_roll_adjustment_search.json').write_text(json.dumps(out,indent=2))
