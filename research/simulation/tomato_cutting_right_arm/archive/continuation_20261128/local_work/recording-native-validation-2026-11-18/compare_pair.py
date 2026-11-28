from pathlib import Path
import json,sys,numpy as np
R=Path(__file__).resolve().parent;tag=sys.argv[1]
a=R/(tag+'_off');b=R/(sys.argv[2] if len(sys.argv)>2 else tag+'_on')
results=[json.loads((p/'result.json').read_text()) for p in [a,b]]
traces=[json.loads((p/'trajectory.json').read_text()) for p in [a,b]]
A={x['step']:x for x in traces[0]};B={x['step']:x for x in traces[1]};shared=sorted(set(A)&set(B));report={'tag':tag,'success_off':results[0]['success'],'success_on':results[1]['success'],'same_sample_steps':list(A)==list(B),'shared_samples':len(shared)}
for key in ['q','target_q','knife_pose','hand_pose','force_max_N','support_N']:
 report[key+'_max_abs_delta']=max(float(np.max(np.abs(np.asarray(A[s][key])-np.asarray(B[s][key])))) for s in shared)
report['same_phase_per_shared_step']=all(A[s]['phase']==B[s]['phase'] for s in shared)
report['max_contact_off_on']=[r['maximum_contact_load_N'] for r in results]
report['wall_seconds_off_on']=[r['wall_s'] for r in results]
cam=[json.loads(l) for l in (b/'camera_freshness.jsonl').read_text().splitlines()]
report['camera']={'samples':len(cam),'frame_counter_always_advanced':all(x['frame_after'][0]>x['frame_before'][0] for x in cam),'physical_state_unchanged':all(x['physical_state_unchanged'] for x in cam),'unique_rgb_hashes':len(set(x['rgb_hash'] for x in cam)),'repeat_checks':[x for x in cam if 'repeat_rgb_mean_abs_delta' in x],'minimum_valid_depth':min(x['valid_depth'] for x in cam),'minimum_rgb_std':min(x['rgb_std'] for x in cam)}
report['exact_logged_trajectory_match']=report['same_sample_steps'] and report['same_phase_per_shared_step'] and all(report[k+'_max_abs_delta']==0 for k in ['q','target_q','knife_pose','hand_pose','force_max_N','support_N'])
report['scope']='Matched existing development placement. Counters and temporal changes alone do not prove zero-frame physical-to-render latency.'
(R/(tag+'_comparison.json')).write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='camera'},indent=2));print('CAMERA',len(cam),report['camera']['frame_counter_always_advanced'],report['camera']['physical_state_unchanged'])
