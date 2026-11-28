"""Fixed roll geometry with two bounded force allocations for board feedback."""
from plan_early_roll_robust import plan as low_plan
from roll_target_board_force_check import check as high_check
from fast_full_geometry import GeometryCache
import numpy as np

def plan(state,actor_ids,native_board=None,degrees=1.):
 r=low_plan(state,actor_ids,native_board,degrees);g=GeometryCache()
 if not r['passed']:return r
 for i,n in enumerate(r['samples']):
  f=high_check(n['candidate'],native_board if i==0 else None)[0];n['high_board_force']=f;n['high_board_loaded_geometry']=None
  if f['feasible']:
   a=g.check(np.array(n['candidate']['arm_q']),np.array(f['command']),np.array(n['candidate']['cutting_pose']));n['high_board_loaded_geometry']=a;n['high_board_passed']=bool(not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002 and np.all(np.array(f['command'])>=0))
  else:n['high_board_passed']=False
  r['passed']=bool(r['passed'] and n['high_board_passed']);print('ADAPTIVE_BOARD_ALLOCATION',i,n['high_board_passed'],flush=True)
 r['scope']='Fixed authored roll with original low-force handover plus higher-board-support allocation; feedback mixing is bounded inside original physical limits. Native validation required.'
 return r
