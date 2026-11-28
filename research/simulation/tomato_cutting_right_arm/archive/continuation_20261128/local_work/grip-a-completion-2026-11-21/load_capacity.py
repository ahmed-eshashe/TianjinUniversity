exec((__import__('pathlib').Path(__file__).resolve().parent/'wrench_check.py').read_text().split('for factor in [')[0])
point=np.array([-.26,0,0]);rows=[]
for label,direction in [('blade_up',[0,1,0]),('blade_down',[0,-1,0]),('side_plus',[0,0,1]),('side_minus',[0,0,-1])]:
 for scale in [0.,.25,.5,1.,2.]:
  f=np.array(direction)*scale;sol=linprog(np.ones(48),A_eq=A,b_eq=-np.r_[g+f,np.cross(point-m.com,f)],A_ub=np.r_[T,-T,groups,-groups],b_ub=np.r_[caps,caps,[20]*6,[-.3]*6],bounds=(0,None),method='highs');row={'direction':label,'N':scale,'feasible':bool(sol.success)}
  if sol.success:row.update(normal_N=(groups@sol.x).tolist(),joint_torque_Nm=(T@sol.x).tolist())
  rows.append(row)
(R/'load_capacity.json').write_text(json.dumps(rows,indent=2));print([(x['direction'],x['N'],x['feasible']) for x in rows])
