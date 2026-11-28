import json,numpy as np
from transition_checks import m,R
from contact_interpolation_v2 import interpolate
from strict_contact_force import force_check_strict
from strict_board_wrench import solve
start=json.loads((R/'palm_normal_seating_polished.json').read_text())['samples'][1];end=next(x for x in json.loads((R/'local_palm_targets.json').read_text()) if x['palm_target_passed']);rows=[];seed=start['audit']['arm_q']
for f in [.25,.5,.75,1.]:
 row=interpolate(start['candidate'],end['candidate'],f,seed,refit=f!=1.)
 if row['audit']['passed']:
  c=row['candidate'];K=np.array(c['cutting_pose']);H=m.hand.kin.transforms(row['audit']['arm_q'])[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;ac=dict(c,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());row['strict_force']=force_check_strict(ac);row['strict_board_force']=solve(m,ac);row['passed']=bool(row['passed'] and row['strict_force']['feasible'] and row['strict_board_force']['feasible'])
 rows.append(row);print(f,row['passed'],row['audit'].get('actual_palm_gap_m'),row.get('strict_force',{}).get('feasible'),flush=True);(R/'palm_contact_connection.json').write_text(json.dumps(dict(scope='Refitted final-seating samples with contact forces disabled beyond 0.1 mm gap. No native or continuous-path qualification.',samples=rows,complete=False),indent=2))
 if not row['passed']:break
 seed=row['audit']['arm_q']
d=json.loads((R/'palm_contact_connection.json').read_text());d['complete']=bool(rows[-1]['segment_fraction']==1 and all(x['passed'] for x in rows));(R/'palm_contact_connection.json').write_text(json.dumps(d,indent=2))
