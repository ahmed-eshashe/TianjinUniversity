from recruitment_screen import *
from subset_entry_force_check_v1 import check
from fast_full_geometry import GeometryCache
route=json.loads((P/'lowercurl_full_path_dense_preflight_v1.json').read_text());opened=np.array(json.loads((P/'native_recruitment_13/live_closure_plan.json').read_text())['initial_hand_q']);g=GeometryCache();parts=['palm','thumb','index','middle','ring','pinky'];rows=[]
for required in [('thumb','index','pinky'),('thumb','index','ring','pinky'),('thumb','index','middle','pinky')]:
 for i in list(range(0,251,10))+[258]:
  n=route['samples'][i];c=dict(n['candidate']);q=np.array(c['joint_rad'])
  for j in [3,4,5]:
   if parts[j] not in required:q[j]=opened[j]
  c['joint_rad']=q.tolist();force=check(c,None,required)[0];ok=force['feasible'];a=None
  if ok:
   command=np.array(force['command']);a=g.check(np.array(c['arm_q']),command,np.array(c['cutting_pose']));bounds=caps.copy();bounds[2:4]=np.minimum(1.45,q[2:4]+.1);ok=bool(force['opposition']<-.5 and np.all(command>=0) and np.all(command<=bounds) and command[4]-q[4]<=.028+1e-10 and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002 and all(ct['part'] in required or ct['part']=='palm' for ct in force['contacts']))
  rows.append(dict(required_parts=required,index=i,beta=n['beta'],passed=ok,force=force,geometry=a,candidate=c));print('SUBSET_PALM',required,i,n['beta'],ok,flush=True)
  if not ok:break
(P/'subset_palm_route_v1_audit.json').write_text(json.dumps(dict(samples=rows,scope='Sparse offline acquisition-order screening only. Existing nominal seating limits and force/clearance caps retained. Requires fresh open-hand acquisition; no release of acquired contacts; no native qualification.'),indent=2))
