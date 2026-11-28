from board_target_scan_model import *
from clearance_cache import ClearanceCache
floor=np.array(json.loads((P/'moderate_pressure_entry_audit.json').read_text())['minimum_finger_forces_N']);checker=ClearanceCache();rows=[]
collections=[('entry',json.loads((P/'native_moderate_pressure_entry_11/palm_live_route.json').read_text())['samples']),('gap_cap',json.loads((P/'palm_gap_feedback_cap_audit.json').read_text())['samples'])]
for name,nodes in collections:
 for i,node in enumerate(nodes):
  a=solve(node['candidate'],[0,*floor.tolist(),.6,0],floor,board_min=.75);l=checker.check(node['candidate'],np.array(node['candidate']['joint_rad'])+a['preload_rad']) if a['feasible'] else None;r=dict(group=name,index=i,allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));rows.append(r);print(name,i,r['passed'],flush=True)
(P/'board_gap_combination_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),minimum_finger_forces_N=floor.tolist(),scope='Offline combined board-force and bounded palm-gap correction feasibility; native performance untested'),indent=2))
