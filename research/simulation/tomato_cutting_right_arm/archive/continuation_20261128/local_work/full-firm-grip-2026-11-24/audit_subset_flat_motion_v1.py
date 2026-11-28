from recruitment_screen import *
from plan_subset_flat_geometry_v1 import plan
from motion_force_check_v1 import check
source=json.loads((P/'checkpoint_subset_entry_05/roll_load_result.json').read_text());r=plan(source['last'],ids,np.array(source['knife_reference']),beta_end=.005,roll_degrees=0.);rows=[]
if r['passed']:
 for i,(a,b) in enumerate(zip(r['samples'],r['samples'][1:])):
  c=dict(a['candidate'],motion_next=b['candidate']);f=check(c,required_parts=('thumb','index','middle','pinky'))[0];rows.append(dict(index=i,feasible=f['feasible'],force=f));print('FLAT_MOTION',i,f['feasible'],flush=True)
r['motion_friction']=rows;r['motion_friction_passed']=len(rows)==40 and all(x['feasible'] for x in rows);(P/'subset_flat_motion_v1_preflight.json').write_text(json.dumps(r,indent=2));print('RESULT',r['passed'],r['motion_friction_passed'])
