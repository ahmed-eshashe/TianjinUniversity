from pathlib import Path
source=Path(__file__).with_name('solve_side_cage_wrench.py').read_text();exec(source[:source.index('A=np.array(vectors)')])
A=np.array(vectors).T;T=np.array(torques).T;G=np.kron(np.eye(5),np.ones((1,8)));names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[n] for n in names]);upper=np.minimum(CAPS,STIFF*(limits[:,1]-q));lower=np.maximum(-CAPS,STIFF*(limits[:,0]-q));direction=np.array(json.loads((R/'contact_motion_preview.json').read_text())['palm_direction_knife']);rows=[]
for roll in range(0,360,30):
 K=kr@Rotation.from_euler('x',roll,degrees=True).as_matrix();g=K.T@np.array([0,0,-m.mass*9.81]);sol=linprog(np.ones(40),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-G],b_ub=np.r_[upper,-lower,[20]*5,-np.array([.5,.5,.5,.5,.5])],bounds=(0,None),method='highs');row=dict(roll_deg=roll,gravity_toward_palm=float(g@direction/(m.mass*9.81)),feasible=bool(sol.success),knife_rotation=K.tolist())
 if sol.success:row.update(hand_command=(q+T@sol.x/STIFF).tolist(),normal_forces=(G@sol.x).tolist())
 rows.append(row);print(roll,row['gravity_toward_palm'],row['feasible'],row.get('normal_forces'),flush=True)
(R/'cage_gravity_seating_screen.json').write_text(json.dumps(dict(scope='Quasistatic geometry/actuator screen; no native execution or success claim.',rows=rows),indent=2))
