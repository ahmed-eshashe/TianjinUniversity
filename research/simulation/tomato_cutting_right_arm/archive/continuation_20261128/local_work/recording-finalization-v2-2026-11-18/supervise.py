from pathlib import Path
import os,sys,subprocess,json,signal,hashlib,shutil
from finalize_archive import finalize
R=Path(__file__).resolve().parent
config=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/datasets/open_index_short_development03/configuration.json')
output=R/'finalization_check_on';assert not output.exists()
assert shutil.disk_usage(R).free>10*2**30
with (R/'native_validation.log').open('x') as log:
 child=subprocess.Popen([sys.executable,str(R/'native_child.py'),'on',str(config),'finalization_check'],stdout=log,stderr=subprocess.STDOUT,start_new_session=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'})
 try:code=child.wait(timeout=1200)
 except subprocess.TimeoutExpired:
  os.killpg(child.pid,signal.SIGTERM)
  try:code=child.wait(timeout=20)
  except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
  raise RuntimeError('Native timeout; archive remains incomplete')
(R/'child_exit.json').write_text(json.dumps({'exit_code':code,'expected_output':str(output)},indent=2))
print(finalize(output,code,output),flush=True)
