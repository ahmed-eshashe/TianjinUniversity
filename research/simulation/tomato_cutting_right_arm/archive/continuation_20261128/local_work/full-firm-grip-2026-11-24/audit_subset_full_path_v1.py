from recruitment_screen import *
from plan_subset_full_path_v1 import plan
from copy import deepcopy
s=deepcopy(json.loads((P/'native_recruitment_13/recruitment_result.json').read_text())['last']);opened=json.loads((P/'native_recruitment_13/live_closure_plan.json').read_text())['initial_hand_q']
for key in ['q','target_q']:s[key][ids[11]]=opened[4]
r=plan(s,ids,beta_end=.645,roll_degrees=48.384);r['scope']='Offline synthetic ring-open state from prior recorded wrist; not native achieved or qualified. Replan from actual acquisition required.'
(P/'subset_full_path_v1_preflight.json').write_text(json.dumps(r,indent=2));print('RESULT',r['passed'])
