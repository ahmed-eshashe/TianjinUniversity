exec(open('plan_contact_cage.py').read().split('x0=np.r_')[0])
goal=json.loads((R/'contact_side_cage_candidates.json').read_text())[2];rf=np.array(goal['hand_rotation_in_knife']);tf=np.array(goal['hand_root_in_knife_m']);qf=np.array(goal['joint_rad']);omega=Rot.from_matrix(rf@r0.T).as_rotvec();x=np.r_[t0,np.zeros(3),q0];_,_,initial,_,_=state(x);allowed=np.minimum(initial,.00005)-.000005;lo=np.r_[np.minimum(t0,tf)-.02,[-.8]*3,limits[:,0]+.001];hi=np.r_[np.maximum(t0,tf)+.02,[.8]*3,limits[:,1]-.001];targets=['right_rh_'+f+'_distal' for f in ['middle','ring','pinky']];initialworld=m.world(r0,t0,q0);initialgaps=np.array([convex_distance(initialworld[n][0],hv)['distance_m'] for n in targets]);start=time.monotonic();rows=[];status='completed'
class Deadline(Exception):pass
for frac in np.linspace(0,1,21)[1:]:
 goalx=np.r_[(1-frac)*t0+frac*tf,frac*omega,(1-frac)*q0+frac*qf];best={'cost':float('inf'),'x':x.copy()};desired=initialgaps*(1-frac)+.00015*frac;desired[0]=.00015
 def fun(z):
  if time.monotonic()-start>180:raise Deadline()
  rr,w,g,b,e=state(z);ds=[convex_distance(w[n],hv) for n in targets];dist=np.array([d['distance_m'] for d in ds]);res=np.r_[e.ravel()*5000,(dist-desired)*1500,np.maximum(allowed-g,0)*7000,np.maximum(.002-b,0)*7000,(z[:3]-goalx[:3])*30,(z[3:6]-goalx[3:6])*.5,(z[6:]-goalx[6:])*.3];cost=float(res@res)
  if cost<best['cost']:best.update(cost=cost,x=z.copy())
  return res
 try:least_squares(fun,x,bounds=(lo,hi),max_nfev=70,diff_step=1e-4,ftol=1e-7,xtol=1e-8,gtol=1e-7)
 except Deadline:status='wall bound';break
 x=best['x'];rr,w,g,b,e=state(x);a=m.audit(rr,x[:3],x[6:]);row=dict(fraction=float(frac),hand_rotation_in_knife=rr.tolist(),hand_root_in_knife_m=x[:3].tolist(),joint_rad=x[6:].tolist(),max_anchor_error_m=float(np.linalg.norm(e,axis=1).max()),gap_violation_m=float(np.max(allowed-g)),blade_gap_bound_m=float(b.min()),target_translation_error_m=float(np.linalg.norm(x[:3]-goalx[:3])),geometry=a);rows.append(row);print(frac,'anchor',row['max_anchor_error_m'],'target',row['target_translation_error_m'],'gaps',[round(a[n]['handle']['distance_m']*1000,3) for n in targets],flush=True)
 if row['max_anchor_error_m']>.0002 or row['gap_violation_m']>.00005 or row['blade_gap_bound_m']<.0019:status='geometric gate exceeded';break
(R/'cage_transition_route.json').write_text(json.dumps(dict(status=status,rows=rows,baseline=base,goal=goal,scope='Offline thumb/index material-anchor continuation into a four-finger cage; not native proof.'),indent=2));print(status)
