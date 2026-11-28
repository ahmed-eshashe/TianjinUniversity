from recruitment_screen import *
from plan_subset_full_path_v2 import plan
from copy import deepcopy
s=deepcopy(json.loads((P/'native_subset_acquisition_01/subset_recruitment_result.json').read_text())['last'])
r=plan(s,ids,beta_end=.645,roll_degrees=48.384);r['scope']='Offline route from measured four-finger acquisition. Does not qualify native path execution.'
(P/'subset_measured_full_path_v2_preflight.json').write_text(json.dumps(r,indent=2));print('RESULT',r['passed'])
