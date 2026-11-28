from measured_contact_projection import *
from clearance_cache import ClearanceCache
n=P/'native_continuous_pressure_entry_06';rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];goals=[json.loads(x) for x in (n/'live_goal_checks.jsonl').read_text().splitlines()];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];source=json.loads((P/'measured_contact_projection_audit.json').read_text());assert source['passed'];checker=ClearanceCache();checks=[]
for r in source['samples']:
 s=rows[r['source_sample']];c=r['candidate'];cmd=np.array(c['joint_rad'])+s['bias_rad'];cmd[0]=s['target_q'][ids[7]];cmd[5]=s['target_q'][ids[12]];cmd[1]=min(.315,cmd[1]);cmd[2:4]=np.minimum(cmd[2:4],1.45)
 if s['loads_N']['ring']<=.65:cmd[4]=min(cmd[4],s['target_q'][ids[11]])
 effective=cmd[4]-c['joint_rad'][4];actual_check=checker.check(c,cmd);prior=[g for g in goals if g['sim_s']<=s['sim_s']+1e-9];planned_check=checker.check(prior[-1]['candidate'],cmd) if prior else actual_check;x=dict(source_sample=r['source_sample'],actual=actual_check,planned=planned_check,effective_ring_bias_rad=float(effective),passed=bool(actual_check['passed'] and planned_check['passed'] and -.028-1e-10<=effective<=1e-10));checks.append(x);print(x['source_sample'],x['passed'],flush=True)
(P/'measured_projection_loads_audit.json').write_text(json.dumps(dict(samples=checks,passed=all(x['passed'] for x in checks),scope='Offline actual/planned wrist command clearances with ring-opening gate; no native proof'),indent=2))
