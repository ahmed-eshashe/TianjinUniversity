"""Offline repaired path with original full checks plus controller-compatible allocation."""
from friction_board_force_schedule import *
from palm_planner import interpolated,validate
from fast_extended_contact_target import fast_checked
old=json.loads((P.parent/'palm-force-clearance-2026-11-22/repaired_sampled_route.json').read_text())['samples'];replacements={}
for file in ['board_force_pose_exploration.json','hand_force_pose_exploration.json']:
 for row in json.loads((P/file).read_text())['samples']:
  if row['found']:replacements[row['index']]=row['trials'][-1]['full_check']
base=[replacements.get(i,x) for i,x in enumerate(old)];rows=[];seed=base[0]['audit']['arm_q'];desired=[0,2.4,1.4,1.3,.55,0]
for i,node in enumerate(base):
 targets=[(1.,node['candidate'])]
 if i and (i in replacements or i-1 in replacements):targets=[(f,interpolated(base[i-1]['candidate'],node['candidate'],f)) for f in [.25,.5,.75,1.]]
 for f,c in targets:
  checked=fast_checked(c,seed);allocation=None
  if checked['passed']:
   allocation=solve(checked['candidate'],desired)
   if allocation['feasible']:desired=allocation['part_normal_N']
  row=dict(original_index=i,fraction=f,geometry=checked,allocation=allocation,passed=bool(checked['passed'] and allocation and allocation['feasible']));rows.append(row);print(i,f,row['passed'],flush=True)
  if row['passed']:seed=checked['audit']['arm_q']
  (P/'force_ready_route_partial.json').write_text(json.dumps(dict(samples=rows,scope='Offline only, not executable'),indent=2))
(P/'force_ready_route_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),replaced_indices=sorted(replacements),scope='Offline poses and quarter-step transitions; no native validation, not executable'),indent=2))
