from recruitment_screen import *
import wrench_model_friction_margin as wm
from roll_friction_margin_force_check import check
plan=json.loads((P/'checkpoint_roll_load_02/live_roll_plan.json').read_text());rows=[]
for mu in [.6,.55,.5,.45,.4,.35,.3]:
 wm.MODEL_HAND_FRICTION=mu;r=check(plan['samples'][1]['candidate'])[0];rows.append(dict(model_hand_friction=mu,force=r));print(mu,r['feasible'],r.get('loads_N'),r.get('command'),flush=True)
(P/'roll_friction_margin_screen.json').write_text(json.dumps(dict(scope='Offline friction-assumption screening only; actual simulator materials unchanged',samples=rows),indent=2))
