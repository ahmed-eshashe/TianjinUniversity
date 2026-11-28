from recruitment_screen import *
from plan_subset_sticking_roll_v1 import plan
from motion_force_check_v1 import check
source=json.loads((P/'checkpoint_subset_entry_05/roll_load_result.json').read_text());assert source['passed'];r=plan(source['last'],ids,np.array(source['knife_reference']));motion=[]
if r['passed']:
 for i,(a,b) in enumerate(zip(r['samples'],r['samples'][1:])):
  c=dict(a['candidate'],motion_next=b['candidate']);f=check(c,required_parts=('thumb','index','middle','pinky'))[0];motion.append(dict(index=i,feasible=f['feasible'],force=f))
r['motion_friction']=motion;r['motion_friction_passed']=len(motion)==40 and all(x['feasible'] for x in motion);(P/'subset_sticking_roll_v1_preflight.json').write_text(json.dumps(r,indent=2));print('RESULT',r['passed'],r['motion_friction_passed'])
