from pathlib import Path
import sys,json,hashlib
P=Path(__file__).resolve().parent;OLD=P.parent/'palm-seating-transition-2026-11-22';sys.path.insert(0,str(OLD))
for f,h in json.loads((OLD/'final_artifact_hashes.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from transition_checks import m,limits,check_pose,convex_distance,overlap_radius
from strict_contact_force import force_check_strict
from strict_board_wrench import solve as board_force
from polish_contacts import polish
failure=json.loads((OLD/'dense_route_v4.json').read_text())['samples'][-1];base=failure['candidate'];names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d

def refit(c):
 r=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);q0=np.array(c['joint_rad'])
 def fun(q):
  w=m.world(r,t,q);res=[1000*(signed(w[n])-.00005) for n in names];res.extend(1000*min(0,signed(vs)-.00002) for n,vs in w.items() if n not in names);return np.r_[res,.0001*(q-q0)]
 sol=least_squares(fun,q0,bounds=(limits[:,0]+1e-5,limits[:,1]-1e-5),diff_step=1e-4,max_nfev=65,ftol=1e-10,xtol=1e-10,gtol=1e-10);c=dict(c,joint_rad=sol.x.tolist());c,polishes=polish(c);return c

def validate(c,seed):
 a=check_pose(c,seed,check_force=False);h=b=None
 if a['passed']:
  K=np.array(c['cutting_pose']);H=m.hand.kin.transforms(a['arm_q'])[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;actual=dict(c,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist())
  try:h=force_check_strict(actual);b=board_force(m,actual)
  except ValueError as e:a['force_geometry_error']=str(e)
 return dict(candidate=c,audit=a,strict_force=h,strict_board_force=b,passed=bool(a['passed'] and h and h['feasible'] and b and b['feasible']))
if __name__=='__main__':
 rows=[]
 for axis,angle in [('y',x) for x in [.25,.5,1.,1.5,-.5,-1.]]+[('x',x) for x in [.5,-.5,1.,-1.]]+[('z',x) for x in [.5,-.5,1.,-1.]]:
  c=dict(base,hand_rotation_in_knife=(Rotation.from_euler(axis,angle,degrees=True).as_matrix()@np.array(base['hand_rotation_in_knife'])).tolist());c=refit(c);r=validate(c,failure['audit']['arm_q']);r.update(axis=axis,angle_deg=angle);rows.append(r);(P/'search_results.json').write_text(json.dumps(rows,indent=2));print(axis,angle,r['passed'],r['audit'].get('actual_palm_gap_m'),flush=True)
