from orientation_target import *
n=P.parent/'ring-supported-handover-2026-11-22/native_handover_03';rows=json.loads((n/'palm_result.json').read_text())['samples'];route=json.loads((n/'palm_live_route.json').read_text())['samples'];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];correction=np.zeros(3);checks=[]
for i in range(0,len(rows),4):
 s=rows[i];u=s['path_fraction']*(len(route)-1);k=min(int(u),len(route)-2);c=interpolated(route[k]['candidate'],route[k+1]['candidate'],u-k);r=oriented_target(c,matrix(s['knife_pose']),np.array(s['q'])[ids[:7]],correction);r['source_sample']=i;checks.append(r);print(i,r['passed'],np.linalg.norm(r['rotation_correction_world_rad']),flush=True)
 if not r['passed']:break
 correction=np.array(r['rotation_correction_world_rad'])
(P/'orientation_replay.json').write_text(json.dumps(dict(samples=checks,passed=len(checks)==len(range(0,len(rows),4)) and all(x['passed'] for x in checks),scope='Static replay on old recorded poses, not dynamic closed-loop proof'),indent=2))
