from plan_subset_flat_geometry_v2 import plan as base_plan
from recruitment_screen import *
from motion_force_check_v2 import check as motion_check
def plan(state,actor_ids,authored_knife_reference=None):
 r=base_plan(state,actor_ids,authored_knife_reference,beta_end=.005,roll_degrees=0.)
 for n in r['samples']:n['high_board_force']=n['force'];n['path_fraction']=n['u']
 moving=[motion_check(dict(a['candidate'],motion_next=b['candidate']),required_parts=('thumb','index','middle','pinky'))[0] for a,b in zip(r['samples'][:-1],r['samples'][1:])]
 r['directed_motion_checks']=moving;r['passed']=r['passed'] and all(x['feasible'] for x in moving)
 return r
