from controller_force_allocation import *
from polish_contacts_extended import polish
from palm_planner import validate
from scipy.spatial.transform import Rotation
route=json.loads((P/'plateau_v7_sampled_route_audit.json').read_text())['samples'];rows=[]
for i in [21,23,24]:
 node=route[i];trials=[]
 for axis,angle in [(a,d) for d in [.1,-.1,.25,-.25,.5,-.5,1.,-1.] for a in ['x','y','z']]:
  c=dict(node['candidate'],hand_rotation_in_knife=(Rotation.from_euler(axis,angle,degrees=True).as_matrix()@np.array(node['candidate']['hand_rotation_in_knife'])).tolist());c,_=polish(c)
  try:a=solve(c,[0,1.37,.78,.6,.55,0]);r=dict(axis=axis,angle_deg=angle,allocation=a)
  except ValueError as e:r=dict(axis=axis,angle_deg=angle,error=str(e));a={}
  if a.get('feasible'):r['checked']=validate(c,node['geometry']['audit']['arm_q'])
  trials.append(r)
 row=dict(source_sample=i,trials=trials,passing_angles=[(r['axis'],r['angle_deg']) for r in trials if r.get('checked',{}).get('passed')]);rows.append(row);print(i,row['passing_angles'],flush=True);(P/'wrist_command_cap_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline small wrist-rotation alternatives under unchanged controller caps; no native qualification'),indent=2))
