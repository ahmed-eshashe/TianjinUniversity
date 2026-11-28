from cooked_model import Model,R
from wrench_model import analyze
import json
m=Model();p=json.loads((R/'supported_surface_route_complete.json').read_text())['rows'][-1];K=json.loads((R/'route_supported_force_equilibrium.json').read_text())['fixed_knife'][-1]['knife_pose'];p=dict(p,cutting_pose=K)
rows=[]
for mins in [[.6,.6,.6,.6,0,.6],[1,1,.8,.8,0,.8],[.6,.6,.6,.6,.6,0]]:
 try:w=analyze(m,p,force_scale=0,part_min=mins);rows.append(dict(part_min=mins,result=w))
 except Exception as e:rows.append(dict(part_min=mins,error=repr(e)))
(R/'final_route_preloads.json').write_text(json.dumps(rows,indent=2));print([(x['part_min'],x.get('result',{}).get('cases',[{}])[0].get('feasible'),x.get('error')) for x in rows])
