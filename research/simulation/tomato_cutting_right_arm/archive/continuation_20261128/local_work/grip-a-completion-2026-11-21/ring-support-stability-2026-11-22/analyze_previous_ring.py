from pathlib import Path
import json
R=Path(__file__).resolve().parent;p=R.parent/'pickup-placement-2026-11-22/pickup_placement_51/bridge_result.json';d=json.loads(p.read_text());ss=d['samples'];floor=d['plan']['minimum_target_q']-.005;changes=[]
for a,b in zip(ss[:-1],ss[1:]):
 delta=b['ring_command']-a['ring_command']
 if delta>1e-7:changes.append(dict(elapsed_s=b['elapsed_s'],preceding_mean_force_N=a['mean_loads']['ring'],unloading_delta_rad=delta))
final=ss[-5:];report=dict(scope='Recorded evidence, not a prediction of the new feedback outcome.',old_result=d['reason'],longest_support_hold_s=max(s['hold_s'] for s in ss),unloading_updates=len(changes),unloading_force_range_N=[min(x['preceding_mean_force_N'] for x in changes),max(x['preceding_mean_force_N'] for x in changes)],target_lower_bound_rad=floor,final_target_at_lower_bound=abs(ss[-1]['ring_command']-floor)<1e-8,last_five_window_loads_N=[s['mean_loads']['ring'] for s in final],original_support_failed_windows=sum(not s['existing_support'] for s in ss),unloading_events=changes,remaining_uncertainty='Whether avoiding unloading maintains stable contact at the same lower target bound; native test required.')
(R/'prior_ring_diagnosis.json').write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k!='unloading_events'})
