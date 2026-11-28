"""Read-only audit of finalized pilot archives; writes separate aggregate reports."""
from pathlib import Path
import json, hashlib, collections
import numpy as np
R=Path(__file__).resolve().parent
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
status=load(R/'status.json')
assert not status['running'], 'Pilot still running'
frozen=load(R.parent/'knife-pickup-recording-pilot-2026-11-18/freeze.json')
assert all(sha(Path(p))==h for p,h in frozen.items())
base=load(Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_qualification_20261115_v53/base_configuration.json'))
manifest=load(R/'pilot_manifest.json');rows=[]
for run,ep in zip(status['completed'],manifest['episodes']):
 assert run['id']==ep['id']
 if not run['archive_valid']:
  rows.append({'id':run['id'],'valid':False,'error':run.get('validation_error')});continue
 out=R/(ep['id']+'_on');folder=out/'recording'
 cfg=load(out/'configuration.json')['args'];expected=dict(base)
 expected.update({k:ep[k] for k in ['scene','dx','dy','yaw_deg','rest_roll_deg']})
 expected.update(output=str(out),record_demo=True)
 assert cfg==expected, 'Unexpected controller/configuration change'
 meta=load(folder/'metadata.json');proof=load(folder/'completion_manifest.json');res=load(out/'result.json')
 assert meta['complete'] is True and meta['success'] is True
 assert sha(folder/'completion_manifest.json')==meta['completion_manifest_sha256']
 assert sha(out/'result.json')==proof['result_sha256'] and sha(out/'configuration.json')==proof['configuration_sha256']
 fresh=[json.loads(l) for l in (out/'camera_freshness.jsonl').read_text().splitlines()]
 assert len(fresh)==meta['count']==len(proof['frames'])
 phases=collections.Counter();previous=None;last_step=None;byte_count=0
 for i,(f,c) in enumerate(zip(proof['frames'],fresh)):
  p=folder/f['file'];assert f['file']==f'{i:06d}.npz' and sha(p)==f['sha256'] and p.stat().st_size==f['bytes'];byte_count+=f['bytes']
  assert c['physical_state_unchanged'] is True and all(b>a for a,b in zip(c['frame_before'],c['frame_after']))
  assert abs(c['physics_time']-c['sim_s'])<1e-8
  with np.load(p,allow_pickle=False) as d:
   step=int(d['step']);phase=str(d['phase']);phases[phase]+=1
   assert step==c['step'] and phase==c['phase'] and abs(float(d['sim_s'])-c['sim_s'])<1e-9
   assert last_step is None or step-last_step==96
   assert d['rgb'].shape==(480,640,3) and d['rgb'].dtype==np.uint8
   assert hashlib.sha256(d['rgb'].tobytes()).hexdigest()==c['rgb_hash']
   assert d['depth'].shape==(480,640) and d['depth'].dtype==np.float32
   assert abs(float(d['depth_valid'].mean())-c['valid_depth'])<1e-9
   assert previous is None or np.allclose(previous,d['previous_target'],rtol=0,atol=1e-7)
   assert np.allclose(d['action'],d['target']-d['previous_target'],rtol=0,atol=1e-7)
   previous=d['target'].copy();last_step=step
 assert set(['approach','close','lift','hold'])<=phases.keys()
 rows.append({'id':ep['id'],'family':ep['family'],'face_deg':ep['rest_roll_deg'],'valid':True,'frames':meta['count'],'phase_frames':dict(phases),'archive_bytes':byte_count,'hold_s':res['last']['hold_s'],'maximum_contact_load_N':res['maximum_contact_load_N'],'camera_rows_verified':len(fresh),'min_valid_depth_fraction':min(c['valid_depth'] for c in fresh),'max_repeat_depth_delta':max(c.get('repeat_depth_max_delta',0) for c in fresh),'wall_s':run['wall_s']})
report={'planned':6,'attempted':len(rows),'valid':sum(r['valid'] for r in rows),'total_frames':sum(r.get('frames',0) for r in rows),'frozen_hashes_verified':len(frozen),'training_started':False,'split':'development_pilot','episodes':rows,'limitations':['Development demonstrations, not independent generalization evaluation.','Camera counters and unchanged physics state verified; exact camera latency not independently measured.','Previously missing kitchen sublayer remains unresolved.']}
(R/'validation_report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
