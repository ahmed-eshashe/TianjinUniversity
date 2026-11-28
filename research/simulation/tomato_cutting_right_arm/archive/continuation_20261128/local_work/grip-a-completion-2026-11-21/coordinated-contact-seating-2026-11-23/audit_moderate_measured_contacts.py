from moderate_pressure_force_targets import *
from clearance_cache import ClearanceCache
n=P/'native_measured_ring_ceiling_10';rows=[json.loads(x) for x in (n/'measured_contact_checks.jsonl').read_text().splitlines()];floor=np.array(json.loads((P/'moderate_pressure_entry_audit.json').read_text())['minimum_finger_forces_N']);checker=ClearanceCache();checks=[]
for i in range(0,len(rows),5):
 r=rows[i];c=r['projection']['candidate'];a=solve(c,[0,*floor.tolist(),.6,0],floor);l=checker.check(c,np.array(c['joint_rad'])+a['preload_rad']) if a['feasible'] else None;checks.append(dict(source_index=i,sim_s=r['sim_s'],allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed'])));print(i,checks[-1]['passed'],flush=True)
(P/'moderate_measured_contact_audit.json').write_text(json.dumps(dict(samples=checks,passed=all(x['passed'] for x in checks),scope='Offline moderate-force feasibility on recorded measured contact projections; not dynamics'),indent=2))
