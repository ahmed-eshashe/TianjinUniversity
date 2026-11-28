import json
from transition_checks import R
from contact_interpolation import interpolate
nodes=json.loads((R/'force_aware_seating_route.json').read_text())['nodes'];start=next(n for n in reversed(nodes) if n['audit']['passed']);end=next(x for x in json.loads((R/'wrist_detour_search.json').read_text()) if x['kind']=='ry' and x['value']==1.);rows=[];seed=start['audit']['arm_q']
for f in [.25,.5,.75,1.]:
 row=interpolate(start['candidate'],end['candidate'],f,seed,refit=f!=1.);rows.append(row);print(f,row['passed'],row['audit'].get('actual_palm_gap_m'),row['audit'].get('force',{}).get('feasible'),flush=True);(R/'detour_connection.json').write_text(json.dumps(dict(scope='Refitted interior pose samples, not continuous or native validation.',samples=rows,complete=False),indent=2))
 if not row['passed']:break
 seed=row['audit']['arm_q']
d=json.loads((R/'detour_connection.json').read_text());d['complete']=bool(rows[-1]['segment_fraction']==1 and all(x['passed'] for x in rows));(R/'detour_connection.json').write_text(json.dumps(d,indent=2))
