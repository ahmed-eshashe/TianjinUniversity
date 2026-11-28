from contact_control import *
from measured_contact_projection import project
from clearance_cache import ClearanceCache
run=P/'native_wrist_release_probe_24';ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];rows=[json.loads(x) for x in (run/'wrist_probe_progress.jsonl').read_text().splitlines()];checker=ClearanceCache();results=[]
for i in [0,59,99,139,159,199,229,259]:
 s=rows[i];projected=project(s,ids);cmd=np.array(s['target_q'])[ids[7:]];ff=np.array(projected['candidate']['joint_rad']);bias=cmd-ff;bounds=bool(np.all(bias[1:4]>=0) and np.all(bias[1:4]<=.1) and -.028<=bias[4]<=0);loaded=checker.check(projected['candidate'],cmd);r=dict(source_index=i,elapsed_s=s['elapsed_s'],projected=projected,unchanged_command_rad=cmd.tolist(),rebased_feedforward_rad=ff.tolist(),rebased_bias_rad=bias.tolist(),original_bias_bounds_passed=bounds,loaded_clearance=loaded,passed=bool(projected['passed'] and bounds and loaded['passed']));results.append(r);print(i,r['passed'],flush=True)
(P/'post_probe_finger_handover_audit.json').write_text(json.dumps(dict(samples=results,passed=all(x['passed'] for x in results),scope='Offline contact projection and representation of unchanged commands. Does not authorize an instantaneous bias/FF jump: a future controller must retain existing step bounds with compensated gradual updates. No native handover or force model claim.'),indent=2))
