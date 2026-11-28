from friction_board_force_schedule import *
from polish_contacts_extended import polish
from strict_contact_force import force_check_strict
from strict_board_wrench import solve as old_board_force
from palm_planner import validate
nodes=json.loads((P/'plateau_v6_sampled_route_audit.json').read_text())['samples'];bridges=json.loads((P/'plateau_v6_bridges_audit.json').read_text())['samples'];cases=[('entry405',nodes[405]['geometry'])]+[(str(x['fraction']),x['geometry']) for x in bridges if x['end_index']==406];rows=[]
for label,original in cases:
 trials=[]
 for offset in [.0005,-.0005,.001,-.001,.002,-.002,.004,-.004,.008,-.008]:
  c=dict(original['candidate']);q=np.array(c['joint_rad']);q[0]+=offset;c['joint_rad']=q.tolist();c,_=polish(c)
  try:
   h=force_check_strict(c);b=old_board_force(m,c) if h['feasible'] else {};a=solve(c,[0,2.4,1.4,1.3,.55,0]) if h['feasible'] and b.get('feasible') else {};r=dict(offset_rad=offset,hand=h['feasible'],board=b.get('feasible'),allocation=a)
   if h['feasible'] and b.get('feasible') and a.get('feasible'):r['checked']=validate(c,original['audit']['arm_q'])
  except ValueError as e:r=dict(offset_rad=offset,error=str(e))
  trials.append(r)
 row=dict(label=label,trials=trials,passing_offsets=[x['offset_rad'] for x in trials if x.get('checked',{}).get('passed')]);rows.append(row);print(label,row['passing_offsets'],flush=True);(P/'thumb_contact_transition_search.json').write_text(json.dumps(dict(samples=rows,scope='Offline local thumb-yaw alternatives; no native qualification'),indent=2))
