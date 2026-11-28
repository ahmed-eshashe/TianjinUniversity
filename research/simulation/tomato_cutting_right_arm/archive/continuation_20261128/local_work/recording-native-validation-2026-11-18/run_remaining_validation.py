"""Four bounded development validations; never invokes prospective pilot collection."""
from pathlib import Path
import subprocess,json,sys,os,shutil,hashlib,signal,time
R=Path(__file__).resolve().parent;P=Path('/home/omen/Documents/Codex/experiments')
cases={'medium':P/'vision_knife_pickup_open_thumb_20261115_v50/datasets/open_thumb_reused_diagnostic01/configuration.json','wide':P/'vision_knife_pickup_contact_order_20261115_v42/datasets/contact_order_validation01/validation_wide_face0_01/configuration.json'}
plan={'scope':'Previously successful development placements; same v52 actor; no pilot or training','cases':{k:str(v) for k,v in cases.items()},'timeout_s_per_run':1200,'order':['medium_off','medium_on','wide_off','wide_on'],'runner_sha256':hashlib.sha256((R/'run_case.py').read_bytes()).hexdigest()}
assert not (R/'remaining_validation_plan.json').exists()
(R/'remaining_validation_plan.json').write_text(json.dumps(plan,indent=2));rows=[]
for family,config in cases.items():
 for mode in ['off','on']:
  if shutil.disk_usage(R).free<10*2**30:raise RuntimeError('Disk reserve')
  mem=int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))*1024
  if mem<8*2**30:raise RuntimeError('RAM reserve')
  name=family+'_'+mode
  assert not(R/name).exists()
  print('START',name,flush=True)
  with (R/(name+'.log')).open('x') as log:
   child=subprocess.Popen([sys.executable,str(R/'run_case.py'),mode,str(config),family],stdout=log,stderr=subprocess.STDOUT,start_new_session=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'})
   timedout=False
   try:code=child.wait(timeout=1200)
   except subprocess.TimeoutExpired:
    timedout=True;os.killpg(child.pid,signal.SIGTERM)
    try:code=child.wait(timeout=20)
    except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
  f=R/name/'result.json';result=json.loads(f.read_text()) if f.exists() else {}
  row={'run':name,'exit':code,'timed_out':timedout,'success':result.get('success',False)};rows.append(row)
  (R/'remaining_validation_status.json').write_text(json.dumps(rows,indent=2));print('DONE',json.dumps(row),flush=True)
  if not row['success']:
   print('STOP family after failed validation; no adjustment/retry',family,flush=True);break
print('FINISHED',flush=True)
