from pathlib import Path
import argparse,json,subprocess,sys,time,os
W=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--tag',required=True);p.add_argument('--actor',default='actor_guarded_approach_v01.py');args=p.parse_args()
out=W/'datasets'/args.tag;assert not out.exists();out.parent.mkdir(exist_ok=True)
cfg=json.loads((args.source/'configuration.json').read_text())['args'];cfg.update(output=str(out),grasp=str(W/'grasp_candidate_v09.json'),neutral_start=str(W/'reports/neutral_start.json'))
cmd=[sys.executable,'-u',str(W/args.actor)]
for k,v in cfg.items():
 if isinstance(v,bool):
  if v:cmd.append('--'+k.replace('_','-'))
 elif v is not None:cmd.extend(['--'+k.replace('_','-'),str(v)])
start=time.monotonic()
with (out.parent/(args.tag+'.log')).open('w') as log:r=subprocess.run(cmd,cwd=W,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'})
result=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else {}
failure=(out/'failure.txt').read_text().splitlines()[-1] if (out/'failure.txt').exists() else None
report=dict(success=r.returncode==0 and result.get('success',False),failure=failure,wall_s=time.monotonic()-start,independent=False,reused_source=str(args.source),physics_changed=False,actor=str(W/args.actor))
(W/'reports'/f'{args.tag}.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
