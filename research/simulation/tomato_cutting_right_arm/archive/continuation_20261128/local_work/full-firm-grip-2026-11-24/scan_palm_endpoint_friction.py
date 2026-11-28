from recruitment_screen import *
import types
from palm_target_mu04_force_check import check
source=(P/'wrench_model_mu04.py').read_text();c=json.loads((P/'staged_palm_preflight_v2.json').read_text())['samples'][-1]['candidate'];rows=[]
for mu in [.4,.45,.5,.55,.6]:
 ns={'__name__':'planning_only_friction_scan'};exec(compile(source.replace('f=-n+.4*','f=-n+'+str(mu)+'*'),'planning_only_friction_scan','exec'),ns);g=check.__globals__.copy();g['build']=ns['build'];fn=types.FunctionType(check.__code__,g,check.__name__,check.__defaults__);r=fn(c);rows.append(dict(planning_hand_mu=mu,force=r));print(mu,[(x['on_board'],x['feasible'],x.get('loads_N')) for x in r],flush=True)
(P/'palm_endpoint_friction_margin_scan.json').write_text(json.dumps(dict(candidate=c,samples=rows,scope='Planning coefficient sweep only. No physical material or acceptance limit changed. Native qualification required.'),indent=2))
