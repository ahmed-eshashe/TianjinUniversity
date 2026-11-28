from pathlib import Path
source=Path(__file__).with_name('screen_cage_gravity_seating.py').read_text();exec(source[:source.index('for roll in range')])
a=json.loads((R/'side_cage_candidate.json').read_text());end=json.loads((R/'route_clear_candidate.json').read_text());hc=(m.handle[0].min(0)+m.handle[0].max(0))/2;ra=np.array(a['hand_rotation_in_knife']);rb=np.array(end['hand_rotation_in_knife']);desired=ra@(rb.T@(hc-end['hand_root_in_knife_m'])-ra.T@(hc-a['hand_root_in_knife_m']));directions=[desired,[-.9,0,.435],[-.7,0,.714]];rows=[]
for i,d in enumerate(directions):
 d=np.array(d);d/=np.linalg.norm(d);K=Rotation.align_vectors([[0,0,-1]],[d])[0].as_matrix();g=d*m.mass*9.81;sol=linprog(np.ones(40),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-G],b_ub=np.r_[upper,-lower,[20]*5,-np.array([.5,.5,.5,.5,.5])],bounds=(0,None),method='highs');row=dict(roll_deg=1000+i,gravity_direction_knife=d.tolist(),gravity_toward_palm=float(d@direction),feasible=bool(sol.success),knife_rotation=K.tolist())
 if sol.success:row.update(hand_command=(q+T@sol.x/STIFF).tolist(),normal_forces=(G@sol.x).tolist())
 rows.append(row);print(i,row,flush=True)
(R/'axial_gravity_screen.json').write_text(json.dumps(dict(scope='Model-only gravity orientation aligned with desired handle movement; unchanged gravitational acceleration.',rows=rows),indent=2))
