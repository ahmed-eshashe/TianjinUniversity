# Reuse the cooked contact Jacobians, then solve shared normal preload across probes.
exec((__import__('pathlib').Path(__file__).resolve().parent/'wrench_check.py').read_text().split('for factor in [')[0])
point=np.array([-.26,0,0]);cases=[('gravity',np.zeros(3),np.zeros(3)),('blade_up_1N',np.array([0,1.,0]),np.zeros(3)),('blade_down_1N',np.array([0,-1.,0]),np.zeros(3)),('blade_side_0p5N',np.array([0,0,.5]),np.zeros(3)),('blade_other_side_0p5N',np.array([0,0,-.5]),np.zeros(3))];nc=len(cases);nv=nc*48+6;eq=[];rhs=[];ub=[];bound=[]
for i,(name,f,torque) in enumerate(cases):
 E=np.zeros((6,nv));E[:,i*48:(i+1)*48]=A;eq.extend(E);rhs.extend(-np.r_[g+f,np.cross(point-m.com,f)+torque]);E=np.zeros((6,nv));E[:,i*48:(i+1)*48]=groups;E[:,-6:]=-np.eye(6);eq.extend(E);rhs.extend([0.]*6)
 for sign in [-1,1]:
  B=np.zeros((6,nv));B[:,i*48:(i+1)*48]=sign*T;ub.extend(B);bound.extend(caps)
c=np.r_[np.full(nc*48,.00001),np.ones(6)];bounds=[(0,None)]*(nc*48)+[(.7,12.)]*6
sol=linprog(c,A_eq=np.array(eq),b_eq=np.array(rhs),A_ub=np.array(ub),b_ub=np.array(bound),bounds=bounds,method='highs');out={'scope':'Shared normal forces across gravity and four blade-point probes; point-contact friction cone and actuator torque constraints. Does not prove fixed command realizes every force allocation.','feasible':bool(sol.success),'message':sol.message,'cases':[c[0] for c in cases]}
if sol.success:
 out['shared_normal_N']=sol.x[-6:].tolist();out['reference_torque_Nm']=(T@sol.x[:48]).tolist();out['hand_command']=(q+(T@sol.x[:48])/np.array([10,10,3,3,3,3])).tolist();out['case_joint_torques']=[(T@sol.x[i*48:(i+1)*48]).tolist() for i in range(nc)]
(R/'robust_wrench.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
