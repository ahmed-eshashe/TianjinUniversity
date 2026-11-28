import json,os,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent;p=json.loads((R/'route_supported_load_06.json').read_text())
for tag,force in [('route_supported_down_07',[0,-1,0]),('route_supported_side_plus_08',[0,0,.5]),('route_supported_side_minus_09',[0,0,-.5])]:
 spec=dict(p,tag=tag,load_vector_local_N=force,scope='Initialized palm-supported wrap under blade load '+str(force)+' N; not a pickup or tomato-cutting test.')
 (R/(tag+'.json')).write_text(json.dumps(spec,indent=2))
 with (R/(tag+'.log')).open('x') as log:
  result=subprocess.run([os.sys.executable,str(R/'native_supported_load.py'),str(R/(tag+'.json'))],stdout=log,stderr=log,timeout=240)
 if not (R/tag/'result.json').exists():raise RuntimeError((tag,'Missing result',result.returncode))
 out=json.loads((R/tag/'result.json').read_text());print(tag,out['passed'],out['reason'],flush=True)
 if out['max_contact_load_N']>50:break
