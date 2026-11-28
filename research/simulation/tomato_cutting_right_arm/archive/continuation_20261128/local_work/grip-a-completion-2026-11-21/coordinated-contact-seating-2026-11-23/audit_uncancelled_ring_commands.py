from contact_control import *
from measured_contact_projection import project
from clearance_cache import ClearanceCache
n=P/'native_balanced_ring_entry_16';rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];checker=ClearanceCache();checks=[]
for a,r in zip(rows,rows[1:]):
 if r['state']!='motion':continue
 dff=r['feedforward_rad'][4]-a['feedforward_rad'][4];dc=r['ring_applied_command_rad']-a['ring_applied_command_rad'];low=bool(r['pressure_paused_for_ring'] and dff>5e-5);high=bool(dc>.0002+1e-8)
 if not(low or high):continue
 cmd=np.array(r['target_q'])[ids[7:]];difference=dff if low else dc-.0002;cmd[4]-=difference;ff=np.array(r['feedforward_rad']);ff[4]-=dff if low else 0.;bias=cmd-ff;projection=project(r,ids);l=checker.check(projection['candidate'],cmd) if projection['passed'] else None;bounds=bool(-.028-1e-8<=bias[4]<=1e-8 and cmd[4]<=r['q'][ids[11]]+1e-8 and np.all(cmd>=limits[:,0]) and np.all(cmd<=limits[:,1]));checks.append(dict(elapsed_s=r['elapsed_s'],low_support_case=low,opening_cap_case=high,old_step_rad=dc,one_step_counterfactual_rad=dc-difference,projection_passed=projection['passed'],loaded=l,original_bounds_pass=bounds,passed=bool(projection['passed'] and l and l['passed'] and bounds)))
(P/'uncancelled_ring_command_audit.json').write_text(json.dumps(dict(samples=checks,passed=all(r['passed'] for r in checks),scope='One-step counterfactual command/clearance checks on recorded states; not a simulated response or sequential replay. Original command bounds retained; no change to physical parameters or safety gates.'),indent=2));print(len(checks),'cases',all(r['passed'] for r in checks))
