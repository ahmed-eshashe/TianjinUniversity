import json,numpy as np
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from cooked_model import Model,R
from wrench_model import CAPS,STIFF
m=Model();p=json.loads((R/'contact_side_cage_candidates.json').read_text())[2];q=np.array(p['joint_rad']);r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);links=m.hand.transforms(q);last=json.loads((R.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on/result.json').read_text())['last'];kr=Rotation.from_quat(last['knife_pose'][3:]).as_matrix();kp=np.array(last['knife_pose'][:3]);bodies=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring','pinky']];contacts=[];vectors=[];torques=[]
for name in bodies:
 part=name.split('_')[2];d=p['geometry'][name]['handle'];gap=d['distance_m'];l=links[name];br=r@l[:3,:3];bp=t+r@l[:3,3]
 if part in ['thumb','index']:
  c=max((c for c in last['contacts'] if c['part']==part),key=lambda c:c['force_N']);b=kr.T@(np.array(c['point'])-kp);n=kr.T@np.array(c['normal']);a=b.copy()
 else:
  a=np.array(d['a_m']);b=np.array(d['b_m']);n=(a-b)/gap
 local=br.T@(a-bp);J=[]
 for j in range(6):
  qq=q.copy();qq[j]+=1e-5;ll=m.hand.transforms(qq)[name];J.append((t+r@(ll[:3,:3]@local+ll[:3,3])-a)/1e-5)
 J=np.array(J).T;u=np.cross(n,np.eye(3)[np.argmin(abs(n))]);u/=np.linalg.norm(u);v=np.cross(n,u)
 for theta in np.arange(8)*np.pi/4:
  f=-n+.6*(np.cos(theta)*u+np.sin(theta)*v);vectors.append(np.r_[f,np.cross(b-m.com,f)]);torques.append(J.T@f)
 contacts.append(dict(part=part,point=b.tolist(),normal=n.tolist()))
A=np.array(vectors).T;T=np.array(torques).T;G=np.kron(np.eye(5),np.ones((1,8)));g=kr.T@np.array([0,0,-m.mass*9.81]);sol=linprog(np.ones(40),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-G],b_ub=np.r_[CAPS,CAPS,[20]*5,-np.array([1,1,1,.7,.7])],bounds=(0,None),method='highs');result=dict(feasible=bool(sol.success),contacts=contacts,scope='Anchored cage quasistatic model using measured thumb/index normals; not native proof.')
if sol.success:result.update(hand_command=(q+T@sol.x/STIFF).tolist(),normal_forces=(G@sol.x).tolist(),joint_torque_Nm=(T@sol.x).tolist())
(R/'contact_side_cage_wrench.json').write_text(json.dumps(result,indent=2));print(result)
