"""Offline only: test a palm-directed continuation of the new five-contact pose."""
from recruitment_screen import *
from scipy.optimize import least_squares
q=np.array(json.loads((P/'recruitment_preflight.json').read_text())['contact_hand_q']);q[4:]=q0[4:]
R=rel[:3,:3];t0=rel[:3,3];audit=m.audit(R,t0,q);palm=audit['right_rh_hand_base_link']['handle'];direction=np.array(palm['b_m'])-palm['a_m'];direction/=np.linalg.norm(direction);rows=[]
for travel in np.linspace(0,.045,46):
 t=t0+travel*direction;previous=q.copy()
 def residual(z):
  w=m.world(R,t,z);g=[]
  for digit in ['thumb','index','middle','ring','pinky']:
   vs=w['right_rh_'+digit+'_distal'];d=min(convex_distance(v,h)['distance_m'] for v in vs for h in m.handle);ov=max(overlap_radius(v,h) for v in vs for h in m.handle);g.append((d-2*ov-.00005)*1000)
  return np.r_[g,.001*(z-previous)]
 lower=np.array([0.,0.,0.,0.,0.,0.]);upper=caps.copy();fit=least_squares(residual,np.clip(q,lower+1e-6,upper-1e-6),bounds=(lower+1e-6,upper-1e-6),max_nfev=50,diff_step=1e-4);q=fit.x;w=m.world(R,t,q);a=m.audit(R,t,q);bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for vs in w.values() for v in vs);bl=min(v['blade_gap_m'] for v in a.values());res=residual(q)[:5];passed=bool(max(abs(res))<.1 and bg>0 and bl>.002)
 row=dict(travel_m=float(travel),contact_error_mm=res.tolist(),joint_rad=q.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist(),cutting_pose=K.tolist(),board_gap_m=bg,blade_gap_m=bl,palm_gap_m=a['right_rh_hand_base_link']['handle']['distance_m'],geometric_contacts_fit=passed,native_qualified=False);rows.append(row);(P/'inward_feasibility.json').write_text(json.dumps(rows,indent=2));print(travel,passed,res.tolist(),bg,row['palm_gap_m'],flush=True)
 if not passed:break
