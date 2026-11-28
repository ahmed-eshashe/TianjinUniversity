from friction_board_force_schedule import *
from polish_contacts_extended import polish
from strict_contact_force import force_check_strict
from strict_board_wrench import solve as old_board_force
from palm_planner import validate
from scipy.spatial.transform import Rotation
source=json.loads((P/'plateau_v3_geometry_audit.json').read_text());force=json.loads((P/'plateau_v3_force_route_audit.json').read_text())['samples'];rows=[]
for node in source['samples']:
 if node['passed']:continue
 i=node['source_sample'];base=force[i]['candidate'];trials=[];found=False
 for kind in ['hand','knife']:
  if found:break
  for axis,angle in [(a,d) for d in [.1,-.1,.25,-.25,.5,-.5,1.,-1.] for a in ['x','y','z']]:
   c=dict(base)
   if kind=='hand':c['hand_rotation_in_knife']=(Rotation.from_euler(axis,angle,degrees=True).as_matrix()@np.array(c['hand_rotation_in_knife'])).tolist();c,_=polish(c)
   else:
    K=np.array(c['cutting_pose']);K[:3,:3]=Rotation.from_euler(axis,angle,degrees=True).as_matrix()@K[:3,:3];K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);c['cutting_pose']=K.tolist()
   try:
    h=force_check_strict(c);b=old_board_force(m,c) if h['feasible'] else {};a=solve(c,force[i]['allocation']['part_normal_N']) if h['feasible'] and b.get('feasible') else {};t=dict(kind=kind,axis=axis,angle_deg=angle,hand=h.get('feasible'),board=b.get('feasible'),allocation=a)
    if h['feasible'] and b.get('feasible') and a.get('feasible'):t['checked']=validate(c,node['geometry']['audit']['arm_q']);found=t['checked']['passed']
   except ValueError as e:t=dict(kind=kind,axis=axis,angle_deg=angle,error=str(e))
   trials.append(t)
   if found:break
 rows.append(dict(source_sample=i,found=found,trials=trials));print(i,found,trials[-1].get('kind'),trials[-1].get('axis'),trials[-1].get('angle_deg'),flush=True);(P/'strict_force_repair_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline local alternatives; continuous path not yet checked'),indent=2))
