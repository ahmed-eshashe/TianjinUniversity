"""Additional verification: no contact forces assigned to surfaces more than 0.1 mm apart."""
import numpy as np
from scipy.optimize import linprog
from transition_checks import m,limits
from wrench_model import build,CAPS,STIFF
def force_check_strict(c):
 b=build(m,c,threshold=.0001);A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));palm=b['audit']['right_rh_hand_base_link']['handle']['distance_m'];mins=np.array([.3 if palm<.0001 else 0.,.3,.3,.3,.3,0]);lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,P@G,-P@G],b_ub=np.r_[hi,-lo,[4,8,4,4,4,4],-mins],bounds=(0,None),method='highs');out=dict(feasible=bool(lp.success),palm_gap_m=palm,contacts=b['contacts'])
 if lp.success:out.update(part_normal_N=(P@G@lp.x).tolist(),joint_torque_Nm=(T@lp.x).tolist())
 return out
