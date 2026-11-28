import json,numpy as np
from cooked_model import R,W
from search_initial_pose import m,extract,collisions
from scipy.spatial.transform import Rotation
run=R.parent/'ring-support-stability-2026-11-22/closer_ring_repeat_54';last=json.loads((run/'bridge_result.json').read_text())['last'];ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];seed=np.array(last['q'])[ids[:7]];rest=next(x for x in reversed(json.loads((run/'trajectory.json').read_text())) if x['phase']=='settle');r0=np.array(json.loads((R/'new_wrap_acquisition_route.json').read_text())['nodes'][0]['candidate']['hand_rotation_in_knife']);t0=np.array(json.loads((R/'new_wrap_acquisition_route.json').read_text())['nodes'][0]['candidate']['hand_root_in_knife_m']);q=np.array(json.loads((R/'new_wrap_acquisition_route.json').read_text())['nodes'][0]['candidate']['joint_rad']);rot=Rotation.from_quat(rest['knife_pose'][3:]).as_matrix();kv=np.concatenate(m.handle+m.blade);pivot=np.concatenate(m.handle).mean(0);rows=[]
for row in json.loads((R/'qualified_family_270.json').read_text())['cases']:
 if not row['endpoint_margin_and_gravity_passed']:continue
 endpoint=row['pose'];K=np.array(endpoint['knife_world']);pworld=K[:3,:3]@pivot+K[:3,3];kp=pworld-rot@pivot;kp[2]=-min((kv@rot.T)[:,2]);hr=rot@r0;hp=rot@t0+kp;best=None
 for s in [seed,endpoint['arm_q']]:
  a,pe,re=m.hand.kin.solve(hp+hr@np.array([0,0,.065]),hr,s);passed=bool(pe<.0002 and re<.002 and abs(a[5])<=.9 and a[1]<=1.9)
  if best is None or pe+.15*re<best['position_error_m']+.15*best['rotation_error_rad']:best=dict(arm_q=a.tolist(),position_error_m=pe,rotation_error_rad=re,arm_passed=passed)
  if passed:
   full,_=extract(m.stage,m.hand,a,q);hits=collisions([(n,v) for n,v,_ in full if '/right_rh_' in n or '/right_AR5_' in n]);best.update(environment_hits=hits,passed=not hits)
   if not hits:break
 rows.append(dict(endpoint_index=row['index'],**best));print(row['index'],best.get('passed',False),best['position_error_m'],best.get('environment_hits'),flush=True)
(R/'route_start_screen.json').write_text(json.dumps(rows,indent=2))
