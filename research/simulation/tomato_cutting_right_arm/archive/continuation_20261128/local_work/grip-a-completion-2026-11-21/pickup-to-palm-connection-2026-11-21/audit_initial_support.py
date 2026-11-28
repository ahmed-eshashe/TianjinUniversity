import json,numpy as np
from cooked_model import Model,R
from wrench_model import analyze
m=Model();p=json.loads((R/'live_reference_candidate.json').read_text());out=[]
for minload in [[0,.5,.5,.5,0,0],[0,.5,.5,.5,0,.35],[0,.5,.5,.5,0,.5]]:
 a=analyze(m,p,part_min=minload);out.append(dict(minimum_loads=minload,audit=a));print(minload,a['cases'][0],flush=True)
(R/'initial_support_model_audit.json').write_text(json.dumps(out,indent=2))
