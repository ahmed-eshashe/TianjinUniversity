from wrist_tracking_target import *
n=P/'native_oriented_staged_02';rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];route=json.loads((n/'palm_live_route.json').read_text())['samples'];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];correction=np.zeros(3);checks=[]
motion_ids=[i for i,s in enumerate(rows) if s["state"]=="motion"];selected=[motion_ids[int(k)] for k in np.linspace(0,len(motion_ids)-1,7)]
for i in selected:
 s=rows[i]
 if s['state']!='motion':continue
 u=s['path_fraction']*(len(route)-1);k=min(int(u),len(route)-2);c=interpolated(route[k]['candidate'],route[k+1]['candidate'],u-k);r=tracked_target(c,matrix(s['knife_pose']),matrix(s['hand_pose']),np.array(s['q'])[ids[:7]],s['rotation_correction_rad'],correction,advance=False)
 # Exercise full conservative correction envelope in observed error direction.
 err=np.array(r.get('wrist_position_error_world_m',[0,0,0]));norm=np.linalg.norm(err)
 if norm:correction=MAX_TRANSLATION*err/norm
 r=tracked_target(c,matrix(s['knife_pose']),matrix(s['hand_pose']),np.array(s['q'])[ids[:7]],s['rotation_correction_rad'],correction,advance=False);cmd=np.array(r['candidate']['joint_rad'])+s['bias_rad'];cmd[1]=min(.315,cmd[1]);r['loaded_clearance']=command_clearance(r['candidate'],cmd);r['source_sample']=i;r['passed']=bool(r['passed'] and r['loaded_clearance']['passed']);checks.append(r)
 (P/'wrist_tracking_sparse_partial.json').write_text(json.dumps(checks,indent=2));print(i,r['passed'],flush=True)
 if not r['passed']:break
(P/'wrist_tracking_sparse_replay.json').write_text(json.dumps(dict(samples=checks,source_rows=len(rows),selected_samples=selected,passed=len(checks)==len(selected) and all(x['passed'] for x in checks),scope='Offline 0.5mm compensation-envelope checks on recorded native poses; not execution proof'),indent=2))
