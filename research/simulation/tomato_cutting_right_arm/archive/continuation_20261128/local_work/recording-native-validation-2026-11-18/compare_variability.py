"""Descriptive paired comparison; no post-hoc equivalence threshold or success redefinition."""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
R=Path(__file__).resolve().parent
names=['short_off','short_repeat_off','short_retry_on']
runs={}
for n in names:
 p=R/n
 result=json.loads((p/'result.json').read_text())
 trace=json.loads((p/'trajectory.json').read_text())
 cfg=json.loads((p/'validation_provenance.json').read_text())
 phase={}
 for x in trace:phase.setdefault(x['phase'],x['sim_s'])
 runs[n]={'result':result,'trace':trace,'configuration':cfg,'phase_first_sample_s':phase}
def metrics(x,y):
 A={z['step']:z for z in x['trace']};B={z['step']:z for z in y['trace']};steps=sorted(A.keys()&B.keys())
 r={'shared_steps':len(steps),'same_step_sequence':list(A)==list(B),'same_phase_at_shared_steps':all(A[s]['phase']==B[s]['phase'] for s in steps),'first_differences_above_1e_9':{}}
 for key in ['q','target_q','force_max_N','support_N']:
  delta=np.array([np.max(np.abs(np.asarray(A[s][key])-np.asarray(B[s][key]))) for s in steps])
  r[key]={'max_abs':float(delta.max()),'rms_of_sample_max_abs':float(np.sqrt(np.mean(delta**2)))}
  nz=np.flatnonzero(delta>1e-9)
  r['first_differences_above_1e_9'][key]=None if not len(nz) else {'sim_s':A[steps[nz[0]]]['sim_s'],'delta':float(delta[nz[0]])}
 pos=[];angle=[]
 for s in steps:
  p=np.asarray(A[s]['knife_pose']);q=np.asarray(B[s]['knife_pose'])
  pos.append(np.linalg.norm(p[:3]-q[:3])*1000)
  angle.append((Rotation.from_quat(p[3:]).inv()*Rotation.from_quat(q[3:])).magnitude()*180/np.pi)
 r['knife_position_max_mm']=float(max(pos));r['knife_rotation_max_deg']=float(max(angle))
 r['phase_first_sample_delta_s']={k:y['phase_first_sample_s'][k]-v for k,v in x['phase_first_sample_s'].items() if k in y['phase_first_sample_s']}
 r['all_logged_values_exact']=all(r[k]['max_abs']==0 for k in ['q','target_q','force_max_N','support_N']) and max(pos)==0 and max(angle)==0 and r['same_step_sequence'] and r['same_phase_at_shared_steps']
 return r
pairs={a+'__'+b:metrics(runs[a],runs[b]) for a,b in [(names[0],names[1]),(names[0],names[2]),(names[1],names[2])]}
configs=[]
for n in names:
 c=runs[n]['configuration']['settings'].copy();c.pop('output');c.pop('record_demo');configs.append(c)
assert configs[0]==configs[1]==configs[2]
summary={n:{'success':v['result']['success'],'wall_s':v['result']['wall_s'],'maximum_contact_load_N':v['result']['maximum_contact_load_N'],'hold_s':v['result']['last']['hold_s'],'phase_first_sample_s':v['phase_first_sample_s']} for n,v in runs.items()}
pilot=R.parent/'knife-pickup-recording-pilot-2026-11-18';freeze=json.loads((pilot/'freeze.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in freeze.items());assert not(pilot/'runs').exists()
report={'runs':summary,'pairs':pairs,'same_configuration_except_recording_and_output':True,'frozen_hashes_verified':len(freeze),'pilot_unstarted':True,'limits':'Two off runs and one on run on one development placement; descriptive comparison, not statistical equivalence or zero-latency camera validation.'}
(R/'baseline_variability.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
