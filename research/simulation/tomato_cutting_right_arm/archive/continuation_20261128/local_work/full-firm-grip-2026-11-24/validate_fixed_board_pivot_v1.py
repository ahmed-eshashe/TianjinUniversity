from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;N=P/sys.argv[1];plan=json.loads((N/'live_roll_plan.json').read_text());pivot=np.array(plan['fixed_initial_board_pivot_world']);local=np.array(plan['fixed_initial_board_pivot_local']);nodes=plan['samples'];checks=[]
for n in nodes:
 K=np.array(n['candidate']['cutting_pose']);checks.append(np.linalg.norm((K[:3,:3]@local+K[:3,3]-pivot)[:2])<1e-10)
r=json.loads((N/'onboard_roll_result.json').read_text());errors=[]
for row in r['samples']:
 E=np.array(row['expected_knife_world']);errors.append(float(np.linalg.norm((E[:3,:3]@local+E[:3,3]-pivot)[:2])))
report=dict(passed=bool(all(checks) and max(errors,default=0)<1e-7),all_authored_node_pivots_fixed=bool(all(checks)),maximum_interpolated_pivot_xy_error_m=max(errors,default=0),scope='Fixed authored board-pivot reference only. Does not replace root tracking limits or qualify a grip.')
(P/(N.name+'_fixed_pivot_validation.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
