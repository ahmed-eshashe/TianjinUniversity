"""Small wrist-pose alternatives at the last unsupported seating interval."""
import json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from transition_checks import m,R,limits,force_check,check_pose,convex_distance,overlap_radius
nodes=json.loads((R/'force_aware_seating_route.json').read_text())['nodes'];failed=nodes[-1];base=failed['candidate'];r0=np.array(base['hand_rotation_in_knife']);t0=np.array(base['hand_root_in_knife_m']);q0=np.array(nodes[-2]['candidate']['joint_rad']);names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];rows=[];specs=[('x',s) for s in [-.002,-.001,-.0005,.0005,.001,.002]]+[('rz',a) for a in [-1.,-.5,.5,1.]]+[('ry',a) for a in [-1.,-.5,.5,1.]]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
for kind,value in specs:
 r=r0.copy();t=t0.copy()
 if kind=='x':t[0]+=value
 else:r=Rotation.from_euler(kind[-1],value,degrees=True).as_matrix()@r
 def fun(q):
  w=m.world(r,t,q);res=[1000*(signed(w[n])-.00005) for n in names];res.extend(1000*min(0,signed(vs)-.00002) for n,vs in w.items() if n not in names);return np.r_[res,.0001*(q-q0)]
 sol=least_squares(fun,q0,bounds=(limits[:,0]+1e-5,limits[:,1]-1e-5),diff_step=1e-4,max_nfev=80,ftol=1e-9,xtol=1e-9,gtol=1e-9);q=sol.x;a=m.audit(r,t,q);palm=a['right_rh_hand_base_link']['handle']['distance_m'];geo=bool(all(.00001<a[n]['handle']['distance_m']<.0001 for n in names) and max(x['handle_overlap_radius_m'] for x in a.values())<1e-6 and min(x['blade_gap_m'] for x in a.values())>.002);c=dict(base,hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist());row=dict(kind=kind,value=value,palm_gap_m=palm,geometry_passed=geo,candidate=c)
 if geo:
  row['force']=force_check(c)
  if row['force']['feasible']:row['full_audit']=check_pose(c,failed['audit']['arm_q'])
 rows.append(row);print(kind,value,'palm',palm,'geometry',geo,'force',row.get('force',{}).get('feasible'),'full',row.get('full_audit',{}).get('passed'),flush=True);(R/'wrist_detour_search.json').write_text(json.dumps(rows,indent=2))
