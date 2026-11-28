from recovery_gap_target import *
from clearance_cache import ClearanceCache
from adaptive_board_force_targets import solve
n=P/'native_adaptive_board_entry_13';rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];s=rows[-1];path=json.loads((n/'palm_live_route.json').read_text())['samples'];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];u=s['path_fraction']*(len(path)-1);i=min(int(u),len(path)-2);c=interpolated(path[i]['candidate'],path[i+1]['candidate'],u-i);tc=np.array(s['translation_correction_m']);rc=np.array(s['rotation_correction_rad']);checker=ClearanceCache();checks=[]
for k in range(60):
 r=tracked_target(c,matrix(s['knife_pose']),matrix(s['hand_pose']),np.array(s['q'])[ids[:7]],rc,tc,advance=False,translation_advance=True,translation_recovery=True)
 nt=np.array(r['translation_correction_world_m']);cmd=np.array(s['target_q'])[ids[7:]];l=checker.check(r['candidate'],cmd);ok=bool(r['passed'] and l['passed'] and np.linalg.norm(nt)<=MAX_TRANSLATION+1e-10 and np.linalg.norm(nt-tc)<=MAX_TRANSLATION_RATE*.2+1e-10 and np.allclose(r['rotation_correction_world_rad'],rc));r.update(loaded_current_command=l,passed=ok,source_elapsed_s=s['elapsed_s']);checks.append(r);tc=nt;print(k,ok,np.linalg.norm(tc),flush=True)
(P/'recovery_gap_audit.json').write_text(json.dumps(dict(passed=all(r['passed'] for r in checks),samples=checks,scope='Offline frozen-state bounded recovery geometry only. Path remains paused. Native support response not established.'),indent=2))
