from pathlib import Path
import json,subprocess,sys,os
W=Path(__file__).resolve().parent;previous=W.parent/'vision_knife_pickup_reachable_qualification_20261115_v47/datasets/reachable_independent01/reachable_test_wide_face180_00';out=W/'datasets/wrist_rejection_diagnostic01';out.parent.mkdir(exist_ok=True);assert not out.exists()
a=json.loads((previous/'configuration.json').read_text())['args'];a.update(output=str(out),grasp=str(W/'grasp_candidate_v09.json'),neutral_start=str(W/'reports/neutral_start.json'))
cmd=[sys.executable,'-u',str(W/'actor_preflight_v01.py')]
for k,v in a.items():
 if isinstance(v,bool):
  if v:cmd+=['--'+k.replace('_','-')]
 elif v is not None:cmd+=['--'+k.replace('_','-'),str(v)]
with (out.parent/'wrist_rejection_diagnostic01.log').open('w') as f:r=subprocess.run(cmd,cwd=W,stdout=f,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'1'})
p=json.loads((out/'motion_preflight.json').read_text());t=json.loads((out/'trajectory.json').read_text());assert r.returncode!=0 and not p['accepted'];assert {x['phase'] for x in t}=={'settle'};assert not(out/'stop_state.json').exists()
report=dict(expected_early_rejection=True,grasp_success=False,independent=False,reused_prior_failure=str(previous),phase='settle only;no approach commanded',reason=p['reason'],maximum_planned_wrist_rad=p.get('maximum_wrist_abs_rad'),physical_safety_limits_unchanged=True)
(W/'reports/wrist_rejection_diagnostic.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
