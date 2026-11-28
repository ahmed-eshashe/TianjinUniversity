from controller_force_allocation import *
from polish_contacts_extended import polish
from palm_planner import validate
route=json.loads((P/'plateau_v7_sampled_route_audit.json').read_text())['samples'];rows=[]
for i in [20,21,22,23,24,25,26,27]:
 node=route[i];trials=[]
 for offset in [.002,-.002,.004,-.004,.008,-.008,.016,-.016]:
  c=dict(node['candidate']);q=np.array(c['joint_rad']);q[0]+=offset;c['joint_rad']=q.tolist();c,_=polish(c)
  try:r=solve(c,[0,1.37,.78,.6,.55,0]);t=dict(offset_rad=offset,allocation=r)
  except ValueError as e:t=dict(offset_rad=offset,error=str(e));r={}
  if r.get('feasible'):t['checked']=validate(c,node['geometry']['audit']['arm_q'])
  trials.append(t)
 row=dict(source_sample=i,trials=trials,passing_offsets=[t['offset_rad'] for t in trials if t.get('checked',{}).get('passed')]);rows.append(row);print(i,row['passing_offsets'],flush=True);(P/'thumb_command_cap_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline pose alternatives under unchanged thumb command cap; no native qualification'),indent=2))
