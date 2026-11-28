from pathlib import Path
import json,numpy as np,hashlib,sys
R=Path(__file__).resolve().parent;tag=sys.argv[1];on=R/(tag+'_on');off=R/(tag+'_off')
a={x['step']:x for x in json.loads((off/'trajectory.json').read_text())};b={x['step']:x for x in json.loads((on/'trajectory.json').read_text())}
first={}
for k in ['q','target_q','knife_pose','force_max_N']:
 for step in sorted(set(a)&set(b)):
  delta=float(np.max(np.abs(np.asarray(a[step][k])-np.asarray(b[step][k]))))
  if delta>1e-9:first[k]={'step':step,'sim_s':step/1920,'delta':delta};break
cam=[json.loads(x) for x in (on/'camera_freshness.jsonl').read_text().splitlines()]
frames=sorted((on/'recording').glob('*.npz'));prev=None;last=None;stats=[]
for p in frames:
 with np.load(p,allow_pickle=False) as d:
  step=int(d['step']);assert last is None or step-last==96
  assert prev is None or np.allclose(d['previous_target'],prev,atol=1e-7,rtol=0)
  assert np.allclose(d['action'],d['target']-d['previous_target'],atol=1e-7,rtol=0)
  assert np.isfinite(d['q']).all() and np.isfinite(d['qd']).all()
  assert np.all(np.abs(d['action'])<=np.array([.04]*7+[.02]*6)+1e-6)
  i=len(stats);assert step==cam[i]['step'] and hashlib.sha256(d['rgb'].tobytes()).hexdigest()==cam[i]['rgb_hash']
  prev=d['target'].copy();last=step;stats.append({'step':step,'phase':str(d['phase']),'valid_depth':float(d['depth_valid'].mean())})
r={'frames':len(frames),'metadata':json.loads((on/'recording/metadata.json').read_text()),'all_frame_schema_timing_chain_bounds_and_rgb_hash_checks':True,'first_logged_differences':first,'differences_precede_recording':(all(x['step']<960 for x in first.values()) if first else None),'repeat_checks':[x for x in cam if 'repeat_rgb_mean_abs_delta' in x],'unique_images':len(set(x['rgb_hash'] for x in cam)),'phases':sorted(set(x['phase'] for x in stats)),'recording_bytes':sum(f.stat().st_size for f in (on/'recording').iterdir()),'validation_output_bytes':sum(f.stat().st_size for f in R.rglob('*') if f.is_file())}
(R/(tag+'_frame_audit.json')).write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k not in ['repeat_checks','metadata']},indent=2));print('repeats',[(x['phase'],x['repeat_rgb_mean_abs_delta'],x['repeat_depth_max_delta']) for x in r['repeat_checks']])
