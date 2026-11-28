from pathlib import Path
import json
import numpy as np
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from cooked_model import Model,R
m=Model();p=json.loads((R/'cooked_candidate.json').read_text());r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);q=np.array(p['joint_rad']);K=np.array(p['cutting_pose']);a=m.audit(r,t,q);parts=['hand_base_link','thumb_distal','index_distal','middle_distal','ring_distal','pinky_distal'];contacts=[];ws=[];ts=[];links=m.hand.transforms(q)
for i,part in enumerate(parts):
 n='right_rh_'+part;d=a[n]['handle'];aa=np.array(d['a_m']);b=np.array(d['b_m']);normal=aa-b;assert np.linalg.norm(normal)>1e-7;normal/=np.linalg.norm(normal);l=links[n];local=(r@l[:3,:3]).T@(aa-t-r@l[:3,3]);J=[]
 for j in range(6):
  qq=q.copy();qq[j]+=1e-5;ll=m.hand.transforms(qq)[n];v=t+r@(ll[:3,:3]@local+ll[:3,3]);J.append((v-aa)/1e-5)
 J=np.array(J).T;u=np.cross(normal,np.eye(3)[np.argmin(abs(normal))]);u/=np.linalg.norm(u);v=np.cross(normal,u)
 for theta in np.arange(8)*np.pi/4:
  f=-normal+.6*(np.cos(theta)*u+np.sin(theta)*v);ws.append(np.r_[f,np.cross(b-m.com,f)]);ts.append(J.T@f)
 contacts.append({'part':part,'body':n,'point':b.tolist(),'normal_toward_hand':normal.tolist(),'gap_m':d['distance_m']})
A=np.array(ws).T;T=np.array(ts).T;groups=np.kron(np.eye(6),np.ones((1,8)));caps=np.array([1.,1.,.3,.3,.3,.3]);g=K[:3,:3].T@np.array([0,0,-m.mass*9.81]);rows=[]
for factor in [1.,1.25,2.]:
 sol=linprog(np.ones(48),A_eq=A,b_eq=np.r_[-factor*g,[0,0,0]],A_ub=np.r_[T,-T,groups,-groups],b_ub=np.r_[caps,caps,[10]*6,[-.5]*6],bounds=(0,None),method='highs');row={'gravity_factor':factor,'feasible':bool(sol.success)}
 if sol.success:row.update(normal_forces_N=(groups@sol.x).tolist(),joint_torque_Nm=(T@sol.x).tolist(),command_targets=(q+(T@sol.x)/np.array([10,10,3,3,3,3])).tolist(),wrench_residual=(A@sol.x-np.r_[-factor*g,[0,0,0]]).tolist())
 rows.append(row)
report={'scope':'Quasistatic point-contact friction cone estimate on exported cooked shapes. Not native stability proof; excludes hand self-weight and torsional friction.','mass_kg':m.mass,'com_local_m':m.com.tolist(),'contacts':contacts,'rows':rows};(R/'cooked_wrench_check.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
