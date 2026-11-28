from controller_force_allocation import *
from polish_contacts_extended import polish
from palm_planner import validate
route=json.loads((P/'plateau_v7_sampled_route_audit.json').read_text())['samples'];rows=[]
for i in [20,21,22,23,24,25,26,27]:
 node=route[i];base=node['candidate'];audit=m.audit(np.array(base['hand_rotation_in_knife']),np.array(base['hand_root_in_knife_m']),np.array(base['joint_rad']));p=audit['right_rh_hand_base_link']['handle'];direction=(np.array(p['b_m'])-p['a_m'])/p['distance_m'];trials=[]
 for distance in [.0001,.00025,.0005,.00075,.001]:
  c=dict(base,hand_root_in_knife_m=(np.array(base['hand_root_in_knife_m'])+distance*direction).tolist());c,_=polish(c)
  try:a=solve(c,[0,1.37,.78,.6,.55,0]);r=dict(inward_offset_m=distance,allocation=a)
  except ValueError as e:r=dict(inward_offset_m=distance,error=str(e));a={}
  if a.get('feasible'):r['checked']=validate(c,node['geometry']['audit']['arm_q'])
  trials.append(r)
 row=dict(source_sample=i,trials=trials,passing_offsets_m=[r['inward_offset_m'] for r in trials if r.get('checked',{}).get('passed')]);rows.append(row);print(i,row['passing_offsets_m'],flush=True);(P/'palm_normal_command_cap_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline earlier palm approach alternatives under unchanged controller caps; no native qualification'),indent=2))
