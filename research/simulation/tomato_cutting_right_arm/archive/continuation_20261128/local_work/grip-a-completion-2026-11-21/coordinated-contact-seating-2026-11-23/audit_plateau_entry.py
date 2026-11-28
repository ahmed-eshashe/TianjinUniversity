from plateau_entry_planner import *
from seating_force_targets import solve
n=P/'native_fast_tracked_staged_04';state=json.loads((n/'palm_measured_start.json').read_text());ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];cp=coarse(state,ids);result=dict(coarse=cp,passed=False,scope='Offline adaptation to recorded starting grip; no native qualification')
if cp['complete']:
 dp=densify(cp['samples']);result['dense']=dp
 if dp['complete']:
  result['allocations']=[solve(x['candidate'],[0,.6,.6,.6,.55,0]) for x in dp['samples']];result['passed']=all(x['feasible'] for x in result['allocations'])
(P/'plateau_entry_audit.json').write_text(json.dumps(result,indent=2));print('ENTRY',result['passed'],flush=True)
