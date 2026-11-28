from board_supported_force_targets import *
from clearance_cache import ClearanceCache
source=P/'native_measured_ring_ceiling_10';path=json.loads((source/'palm_live_route.json').read_text())['samples'];history=json.loads((source/'orientation_result.json').read_text())['samples'];floor=.8*np.mean([[x['loads_N'][k] for k in ['thumb','index','middle']] for x in history[-20:]],axis=0);checker=ClearanceCache();rows=[];desired=[0,*floor.tolist(),.6,0]
for i,node in enumerate(path):
 a=solve(node['candidate'],desired,floor);l=checker.check(node['candidate'],np.array(node['candidate']['joint_rad'])+a['preload_rad']) if a['feasible'] else None;r=dict(index=i,allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));rows.append(r);print(i,r['passed'],flush=True)
 if a['feasible']:desired=a['part_normal_N']
(P/'board_supported_entry_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),minimum_finger_forces_N=floor.tolist(),scope='Offline minimum 1.5N board-support target entry under actual controller caps and tighter minimum forces; no native proof'),indent=2))
