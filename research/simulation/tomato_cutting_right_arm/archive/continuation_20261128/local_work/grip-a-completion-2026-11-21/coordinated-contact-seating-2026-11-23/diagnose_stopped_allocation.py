from contact_control import *
from measured_contact_projection import project
from ring_loading_force_targets import solve
import sys
run=P/sys.argv[1];d=json.loads((run/'palm_result.json').read_text());state=d['last'];rows=d['samples'];last=rows[-1];ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];projection=project(state,ids);assert projection['passed'];path=json.loads((run/'palm_live_route.json').read_text())['samples'];times=np.arange(len(path))*.5;hq=np.array([np.interp(last['path_s'],times,[x['candidate']['joint_rad'][j] for x in path]) for j in range(6)]);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,hq[2:4]+.1);result=[]
for board_min in [0.,.05,.3,.65,.75]:
 a=solve(projection['candidate'],last['pressure_target_N'],last['minimum_finger_forces_N'],board_min,caps);result.append(dict(board_min_N=board_min,allocation=a));print(board_min,a['feasible'])
(P/(run.name+'_stopped_allocation_diagnosis.json')).write_text(json.dumps(dict(samples=result,scope='Read-only sensitivity diagnosis. Lower objectives are never used natively; all current gates and safety limits remain unchanged.',projection=projection),indent=2))
