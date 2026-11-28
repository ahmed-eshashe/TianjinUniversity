from measured_normal_force_targets import *
from clearance_cache import ClearanceCache
n=P/'native_adaptive_board_entry_13';trajectory=json.loads((n/'trajectory.json').read_text());rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];projections=[json.loads(x) for x in (n/'measured_contact_checks.jsonl').read_text().splitlines()];path=json.loads((n/'palm_live_route.json').read_text())['samples'];hqpath=np.array([x['candidate']['joint_rad'] for x in path]);times=np.arange(len(path))*.5;checks=[];checker=ClearanceCache()
for anchor in [projections[0],projections[len(projections)//2],projections[-1]]:
 r=min(rows,key=lambda x:abs(x['sim_s']-anchor['sim_s']));s=min(trajectory,key=lambda x:abs(x['sim_s']-anchor['sim_s']));hq=np.array([np.interp(r['path_s'],times,hqpath[:,j]) for j in range(6)]);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,hq[2:4]+.1)
 for goal in [.65,.75,.85,.89,.9]:
  try:
   a=solve(anchor['projection']['candidate'],r['pressure_target_N'],r['minimum_finger_forces_N'],board_min=goal,command_caps=caps,measured_state=s);l=checker.check(anchor['projection']['candidate'],np.array(anchor['projection']['candidate']['joint_rad'])+a['preload_rad']) if a['feasible'] else None;row=dict(sim_s=s['sim_s'],goal_board_N=goal,allocation=a,loaded=l,feasible=bool(a['feasible'] and l and l['passed']))
  except Exception as e:row=dict(sim_s=s['sim_s'],goal_board_N=goal,feasible=False,error=repr(e))
  checks.append(row);print(s['sim_s'],goal,row['feasible'],flush=True)
(P/'measured_normal_allocation_audit.json').write_text(json.dumps(dict(samples=checks,scope='Offline diagnostic only, observed contact normals/points with unchanged friction and torque limits. Not enabled in native controller; friction distribution and compliance still unmodeled.'),indent=2))
