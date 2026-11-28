import json,numpy as np
from scipy.optimize import linprog
from cooked_model import Model,R
from wrench_model import build,CAPS,STIFF,PARTS
m=Model();d=json.loads((R/'qualified_endpoints.json').read_text());c=d['candidate'];K=d['cases'][0]['pose']['knife_world'];b=build(m,dict(c,cutting_pose=K));A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[n] for n in names]);hi=np.minimum(CAPS,STIFF*(lim[:,1]-q));lo=np.maximum(-CAPS,STIFF*(lim[:,0]-q));results=[]
# Diagnostic relaxations are mathematical explanations only, never accepted settings.
for label,torque,mins in [('original',True,[.3]*5+[0]),('no_torque_bounds_diagnostic_only',False,[.3]*5+[0])]+[(f'omit_{p}_minimum_diagnostic_only',True,[0 if i==j else .3 for i in range(5)]+[0]) for j,p in enumerate(PARTS[:5])]:
 U=np.r_[T,-T,P@G,-P@G] if torque else np.r_[P@G,-P@G];v=np.r_[hi,-lo,[4,8,4,4,4,4],-np.array(mins)] if torque else np.r_[[4,8,4,4,4,4],-np.array(mins)];s=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=U,b_ub=v,bounds=(0,None),method='highs');results.append(dict(case=label,feasible=bool(s.success)))
print(results);(R/'force_rejection_diagnosis.json').write_text(json.dumps(dict(scope='Diagnostic LP only; no relaxed condition is eligible for acceptance.',contacts=b['contacts'],results=results),indent=2))
