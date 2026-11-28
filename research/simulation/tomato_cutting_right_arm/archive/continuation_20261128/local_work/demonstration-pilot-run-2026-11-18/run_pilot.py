from pathlib import Path
import sys,subprocess,json,hashlib,os,signal,shutil,time,traceback
from finalize_archive import finalize,write_json
R=Path(__file__).resolve().parent;T=R.parent/'knife-pickup-recording-pilot-2026-11-18'
manifest=json.loads((R/'pilot_manifest.json').read_text());rows=[]
assert not(R/'status.json').exists(),'No implicit resume or overwrite'
write_json(R/'status.json',{'running':True,'completed':rows,'planned':6})
for ep in manifest['episodes']:
 tag=ep['id'];output=R/(tag+'_on');assert not output.exists()
 frozen=json.loads((T/'freeze.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in frozen.items())
 if shutil.disk_usage(R).free<10*2**30:raise RuntimeError('Disk reserve')
 available=int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))*1024
 if available<8*2**30:raise RuntimeError('RAM reserve')
 write_json(R/'status.json',{'running':True,'current':tag,'completed':rows,'planned':6})
 print('START',tag,flush=True);start=time.monotonic();timeout=False
 with (R/(tag+'.log')).open('x') as log:
  child=subprocess.Popen([sys.executable,str(R/'native_child.py'),'on',str(R/(tag+'_configuration.json')),tag],stdout=log,stderr=subprocess.STDOUT,start_new_session=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'})
  try:code=child.wait(timeout=1200)
  except subprocess.TimeoutExpired:
   timeout=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=20)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 row={'id':tag,'exit_code':code,'timeout':timeout,'wall_s':time.monotonic()-start,'archive_valid':False}
 write_json(R/(tag+'_exit.json'),row)
 try:
  assert not timeout
  row['validation']=finalize(output,code,output);row['archive_valid']=True
 except Exception:
  row['validation_error']=traceback.format_exc()
 rows.append(row);print('DONE',json.dumps(row),flush=True)
 write_json(R/'status.json',{'running':False,'completed':rows,'planned':6,'stopped_on_failure':not row['archive_valid']})
 if not row['archive_valid']:break
print('PILOT STOPPED OR COMPLETE; NO TRAINING',flush=True)
