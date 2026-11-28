import json,numpy as np
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from cooked_model import Model,R
from wrench_model import build,CAPS,STIFF
m=Model();families=json.loads((R/'alternative_grasp_families.json').read_text());ref=json.loads((R.parent/'supported-palm-approach-2026-11-22/grounded_palm_target_screen.json').read_text());K=np.array(next(x['knife_world'] for x in ref['cases'] if x['roll_from_actual_rest_deg']==60));names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[n] for n in names]);out=[]
for row in families:
 if not row['geometry_passed']:continue
 c=row['candidate'];b=build(m,dict(c,cutting_pose=K.tolist()));A,T,G,P,q=[b[k] for k in ['A','T','G','P','q']];hi=np.minimum(CAPS,STIFF*(lim[:,1]-q));lo=np.maximum(-CAPS,STIFF*(lim[:,0]-q));cases=[]
 for roll in range(0,360,15):
  rot=K[:3,:3]@Rotation.from_euler('x',roll-60,degrees=True).as_matrix();g=rot.T@np.array([0,0,-m.mass*9.81]);sol=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,P@G,-P@G],b_ub=np.r_[hi,-lo,[4,8,4,4,4,4],[-.3,-.3,-.3,-.3,-.3,0]],bounds=(0,None),method='highs');cases.append(dict(roll_deg=roll,feasible=bool(sol.success)))
 out.append(dict(family_deg=row['hand_roll_about_handle_deg'],cases=cases));print(row['hand_roll_about_handle_deg'],'gravity feasible rolls',[x['roll_deg'] for x in cases if x['feasible']],flush=True)
(R/'family_force_screen.json').write_text(json.dumps(out,indent=2))
