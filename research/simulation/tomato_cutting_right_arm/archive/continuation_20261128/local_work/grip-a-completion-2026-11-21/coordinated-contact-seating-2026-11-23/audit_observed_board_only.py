from contact_control import *
from measured_contact_projection import project
from observed_board_force_targets import solve
import sys
run=P/sys.argv[1];vectors=[json.loads(x) for x in (run/'force_response_vectors.jsonl').read_text().splitlines()];rows=[json.loads(x) for x in (run/'force_response_progress.jsonl').read_text().splitlines()];bytime={r['sim_s']:r for r in vectors};ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];nominal=np.array(json.loads((run/'palm_live_route.json').read_text())['samples'][0]['candidate']['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,nominal[2:4]+.1);results=[]
for row in rows[::60]:
 if row['sim_s'] not in bytime:continue
 vector=bytime[row['sim_s']];state=dict(row,contacts=vector['contacts']);candidate=project(state,ids);assert candidate['passed'];desired=[row['loads_N'][p] for p in ['palm','thumb','index','middle','ring','pinky']]
 for target in [.65,.75,1.,1.25]:
  a=solve(candidate['candidate'],desired,[.6,.6,.6],target,caps,state,None);b=solve(candidate['candidate'],desired,[.6,.6,.6],target,caps,state,vector['board_contacts']);results.append(dict(sim_s=row['sim_s'],board_target_N=target,exact_lowest_vertices=a,native_board_manifold=b))
report=dict(scope='Offline comparison with identical geometric hand contact model and bounds. Only board support points differ. Neither model controls tangential contact forces independently.',samples=results)
(P/(run.name+'_observed_board_only_audit.json')).write_text(json.dumps(report,indent=2));print(json.dumps([dict(sim_s=r['sim_s'],board_target=r['board_target_N'],old_feasible=r['exact_lowest_vertices']['feasible'],native_feasible=r['native_board_manifold']['feasible'],old_forces=r['exact_lowest_vertices'].get('part_normal_N'),native_forces=r['native_board_manifold'].get('part_normal_N')) for r in results],indent=2))
