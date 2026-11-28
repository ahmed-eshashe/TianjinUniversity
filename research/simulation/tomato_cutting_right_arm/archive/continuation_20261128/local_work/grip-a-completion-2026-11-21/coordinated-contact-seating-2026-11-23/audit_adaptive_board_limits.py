from adaptive_board_force_targets import *
from clearance_cache import ClearanceCache
n=P/'native_board_gap_entry_12';samples=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];projections=[json.loads(x) for x in (n/'measured_contact_checks.jsonl').read_text().splitlines()];path=json.loads((n/'palm_live_route.json').read_text())['samples'];hqpath=np.array([x['candidate']['joint_rad'] for x in path]);times=np.arange(len(path))*.5;rows=[];checker=ClearanceCache()
for anchor in [projections[0],projections[-1]]:
 r=min(samples,key=lambda x:abs(x['sim_s']-anchor['sim_s']));hq=np.array([np.interp(r['path_s'],times,hqpath[:,j]) for j in range(6)]);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,hq[2:4]+.1);checks=[]
 for target in [.75,.8,.85,.9,.95,1.]:
  alloc=solve(anchor['projection']['candidate'],r['pressure_target_N'],r['minimum_finger_forces_N'],board_min=target,command_caps=caps);l=checker.check(anchor['projection']['candidate'],np.array(anchor['projection']['candidate']['joint_rad'])+alloc['preload_rad']) if alloc['feasible'] else None;ok=bool(alloc['feasible'] and l and l['passed']);checks.append(dict(target_board_N=target,allocation=alloc,loaded=l,accepted=ok));print(r['elapsed_s'],target,ok,flush=True)
  if alloc['feasible']:assert np.all(np.array(anchor['projection']['candidate']['joint_rad'])+alloc['preload_rad']<=caps+1e-9)
 rows.append(dict(source_elapsed_s=r['elapsed_s'],command_caps_rad=caps.tolist(),samples=checks,baseline_target_feasible=checks[0]['accepted']))
(P/'adaptive_board_limits_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['baseline_target_feasible'] for x in rows),scope='Offline proposed-target acceptance includes original nominal command caps and loaded clearances; infeasible increases must be rejected, not applied'),indent=2))
