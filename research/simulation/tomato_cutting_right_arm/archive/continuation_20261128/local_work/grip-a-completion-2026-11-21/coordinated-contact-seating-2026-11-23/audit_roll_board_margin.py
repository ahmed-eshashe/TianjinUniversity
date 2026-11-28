from full_ring_loading_force_targets import *
from clearance_cache import ClearanceCache
source=json.loads((P/'ring_loading_roll_extended_search.json').read_text())['samples'];checker=ClearanceCache();rows=[]
for group in source:
 trial=next(t for t in group['trials'] if t['passed'] and t['wrist_y_deg']==-1. and t['knife_local_x_deg']==8.)
 c=trial['candidate'];q=np.array(c['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,q[2:4]+.1)
 for target in [.3,.5,.65,.75]:
  a=solve(c,trial['allocation']['part_normal_N'],board_min=target,command_caps=caps,support_minima=[.6,.6,.5,.75]);l=checker.check(c,q+a['preload_rad']) if a['feasible'] else None;r=dict(index=group['index'],board_target_N=target,allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));rows.append(r);print(group['index'],target,r['passed'],flush=True)
(P/'roll_board_margin_audit.json').write_text(json.dumps(dict(samples=rows,scope='Offline board-force margin scan at alternative wrist/roll anchors only.'),indent=2))
