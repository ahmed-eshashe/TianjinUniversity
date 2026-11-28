from seating_force_targets import *
source=P/'native_pressure_hold_05';goals=[json.loads(x) for x in (source/'live_goal_checks.jsonl').read_text().splitlines()];desired=[0,.6,.6,.6,.55,0];rows=[]
for i,g in enumerate(goals):
 r=solve(g['candidate'],desired);r['source_check']=i;rows.append(r)
 if r['feasible']:desired=r['part_normal_N']
 print(i,r['feasible'],r.get('part_normal_N'),flush=True)
result=dict(samples=rows,passed=bool(rows) and all(x['feasible'] for x in rows),scope='Offline previous-target preference replay, not dynamic proof')
if result['passed']:
 values=np.array([r['part_normal_N'] for r in rows]);result['minimum_targets_N']=values.min(0).tolist();result['maximum_targets_N']=values.max(0).tolist();result['maximum_target_step_N']=np.abs(np.diff(values,axis=0)).max(0).tolist()
(P/'continuous_pressure_final_replay.json').write_text(json.dumps(result,indent=2))
