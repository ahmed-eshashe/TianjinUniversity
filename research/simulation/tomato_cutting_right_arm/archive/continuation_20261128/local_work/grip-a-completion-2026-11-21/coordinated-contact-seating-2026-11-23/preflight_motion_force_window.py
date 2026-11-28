from contact_control import *
from measured_contact_projection import project
from clearance_cache import ClearanceCache
run=P/'native_observed_board_entry_19';rows=[json.loads(x) for x in (run/'palm_progress.jsonl').read_text().splitlines()];ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];checker=ClearanceCache();selected=[(i,r) for i,r in enumerate(rows) if r['state']=='motion' and r['loads_N']['ring']>1.2];checks=[]
for i,r in selected[::4]:
 projection=project(r,ids);cmd=np.array(r['target_q'])[ids[7:]];loaded=checker.check(projection['candidate'],cmd) if projection['passed'] else None;checks.append(dict(source_index=i,elapsed_s=r['elapsed_s'],ring_force_N=r['loads_N']['ring'],held_arm_command_rad=np.array(r['target_q'])[ids[:7]].tolist(),projection_passed=projection['passed'],loaded=loaded,passed=bool(loaded and loaded['passed'])))
report=dict(passed=bool(checks) and all(r['passed'] for r in checks),checked_states=len(checks),recorded_high_force_windows=len(selected),samples=checks,scope='One-step recorded-state clearance of retaining the already applied command at the proposed high-force pause. Does not predict sequential physics or qualify the modified controller. No limits changed.');(P/'motion_force_window_preflight.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2))
