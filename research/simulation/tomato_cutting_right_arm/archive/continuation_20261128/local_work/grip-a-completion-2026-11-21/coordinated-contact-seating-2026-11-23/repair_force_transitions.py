from friction_board_force_schedule import *
from palm_planner import validate,interpolated
from fast_extended_contact_target import fast_checked
from polish_contacts_extended import polish
from scipy.spatial.transform import Rotation
source=json.loads((P/'force_ready_route_audit.json').read_text());nodes=source['samples'];repairs={};attempts=[]
for idx,node in enumerate(nodes):
 if node['passed']:continue
 base=node['geometry']['candidate'];kind='hand' if node['original_index']>=80 else 'knife';trials=[]
 for angle in [.1,-.1,.25,-.25,.5,-.5,1.,-1.]:
  c=dict(base)
  if kind=='knife':
   K=np.array(c['cutting_pose']);K[:3,:3]=Rotation.from_euler('x',angle,degrees=True).as_matrix()@K[:3,:3];K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);c['cutting_pose']=K.tolist()
  else:
   c['hand_rotation_in_knife']=(Rotation.from_euler('x',angle,degrees=True).as_matrix()@np.array(c['hand_rotation_in_knife'])).tolist();c,_=polish(c)
  try:force=solve(c,[0,2.4,1.4,1.3,.55,0])
  except ValueError as e:force=dict(feasible=False,reason=str(e))
  r=dict(angle_deg=angle,force=force);trials.append(r)
  if force['feasible']:
   r['checked']=validate(c,node['geometry']['audit']['arm_q'])
   if r['checked']['passed']:repairs[idx]=r['checked'];break
 attempts.append(dict(source_index=idx,original_index=node['original_index'],fraction=node['fraction'],kind=kind,trials=trials,found=idx in repairs));print('REPAIR',idx,idx in repairs,flush=True)
(P/'force_transition_repairs.json').write_text(json.dumps(dict(attempts=attempts,scope='Offline intermediate poses only'),indent=2));rows=[]
for i,node in enumerate(nodes):
 if i==0:continue
 if i not in repairs and i-1 not in repairs:continue
 a=repairs.get(i-1,nodes[i-1]['geometry']);b=repairs.get(i,node['geometry']);seed=a['audit']['arm_q']
 for f in [.25,.5,.75,1.]:
  r=fast_checked(interpolated(a['candidate'],b['candidate'],f),seed);force=None
  if r['passed']:
   force=solve(r['candidate'],[0,2.4,1.4,1.3,.55,0]);seed=r['audit']['arm_q']
  row=dict(end_source_index=i,fraction=f,geometry=r,allocation=force,passed=bool(r['passed'] and force and force['feasible']));rows.append(row);print('BRIDGE',i,f,row['passed'],flush=True)
  (P/'force_transition_bridges_partial.json').write_text(json.dumps(dict(samples=rows),indent=2))
(P/'force_transition_bridges.json').write_text(json.dumps(dict(samples=rows,all_repairs_found=all(x['found'] for x in attempts),passed=all(x['found'] for x in attempts) and all(x['passed'] for x in rows),scope='Offline local repair transitions only; no native qualification'),indent=2))
