from pathlib import Path
import json,subprocess,sys,os,time
W=Path(__file__).resolve().parent;a=json.loads((W/'diagnostic_arguments.json').read_text());out=Path(a['output']);out.parent.mkdir(exist_ok=True);assert not out.exists();cmd=[sys.executable,'-u',str(W/'actor_open_thumb_v01.py')]
for k,v in a.items():
 if isinstance(v,bool):
  if v:cmd+=['--'+k.replace('_','-')]
 elif v is not None:cmd+=['--'+k.replace('_','-'),str(v)]
t=time.monotonic()
with (out.parent/'open_thumb_reused_diagnostic01.log').open('w') as f:r=subprocess.run(cmd,cwd=W,stdout=f,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'1'})
x=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else {};failure=(out/'failure.txt').read_text().splitlines()[-1] if (out/'failure.txt').exists() else None
report=dict(success=bool(x.get('success')) and r.returncode==0,failure=failure,wall_s=time.monotonic()-t,independent=False,reused_failed_case=True,physical_parameters_unchanged=True);(W/'reports/open_thumb_reused_diagnostic.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
