from recruitment_screen import *
import types
from palm_target_mu04_force_check import check
source=(P/'wrench_model_mu04.py').read_text();rows=[]
for name,c in [('repaired_lowcurl',json.loads((P/'palm_endpoint_lower_curl_repaired.json').read_text())['candidate']),('nearer2mm',json.loads((P/'palm_nearer_blade_2mm_fresh.json').read_text())[0])]:
 for mu in [.45,.5,.55,.6]:
  ns={'__name__':'planning_only_friction_scan'};exec(compile(source.replace('f=-n+.4*','f=-n+'+str(mu)+'*'),'planning_only_friction_scan','exec'),ns);g=check.__globals__.copy();g['build']=ns['build'];fn=types.FunctionType(check.__code__,g,check.__name__,check.__defaults__);r=fn(c);rows.append(dict(candidate_name=name,candidate=c,planning_mu=mu,force=r));print(name,mu,[x['feasible'] for x in r],flush=True)
(P/'lower_curl_friction_margin_scan.json').write_text(json.dumps(dict(samples=rows,scope='Offline planning-only coefficient sweep. Actual materials and all native acceptance bounds unchanged.'),indent=2))
