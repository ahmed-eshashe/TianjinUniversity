from plan_subset_entry_geometry_v2 import plan as base_plan
from recruitment_screen import *
def plan(state,actor_ids,authored_knife_reference=None):
 r=base_plan(state,actor_ids,authored_knife_reference,beta_end=.005,roll_degrees=1.)
 for n in r['samples']:n['high_board_force']=n['force'];n['path_fraction']=n['u']
 return r
