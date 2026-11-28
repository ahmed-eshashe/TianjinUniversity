from feedback_target import *
n=PRIOR/'native_level_01';rows=json.loads((n/'open_result.json').read_text())['samples'];route=json.loads((n/'open_live_plan.json').read_text())['samples'];start=json.loads((n/'open_measured_start.json').read_text());ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];correction=np.zeros(3);warm=None;checks=[]
for j in range(0,160,4):
 s=rows[j];u=s['path_fraction']*(len(route)-1);k=min(int(u),len(route)-2);c=interpolated(route[k]['candidate'],route[k+1]['candidate'],u-k);r=corrected_target(c,matrix(s['knife_pose']),matrix(start['knife_pose']),np.array(s['q'])[ids[:7]],gain=.5,previous_correction=correction,warm_q=warm);r['source_sample']=j;checks.append(r);print(j,r['passed'],flush=True)
 if not r['passed']:break
 correction=np.array(r['correction_m']);warm=r['candidate']['joint_rad']
(P/'rate_limited_replay.json').write_text(json.dumps(dict(samples=checks,passed=len(checks)==40 and all(x['passed'] for x in checks)),indent=2))
