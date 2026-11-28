from pathlib import Path
import sys,json,ast,hashlib,os
ROOT=Path(__file__).resolve().parent
TOOLS=ROOT.parent/'knife-pickup-recording-pilot-2026-11-18';sys.path.insert(0,str(TOOLS))
from recorder import Recorder
W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
mode=sys.argv[1];config=Path(sys.argv[2]);tag=sys.argv[3]
assert mode in ['off','on']
freeze=json.loads((TOOLS/'freeze.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in freeze.items())
settings=json.loads(config.read_text())['args'];out=ROOT/(tag+'_'+mode);out.mkdir(exist_ok=False)
settings.update(output=str(out),record_demo=mode=='on')
actor=W/'actor_guarded_approach_v02.py';source=actor.read_text();tree=ast.parse(source)
fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='save_demo_observation')
replacement=""" def save_demo_observation():
  if '_record_writer' not in globals():
   globals()['_record_writer']=Recorder(out/'recording',[r.joint_names[i] for i in controlled],args.physics_hz,args.control_hz)
  before_q=r.data.joint_pos.torch.clone();before_knife=knife.data.root_pose_w.torch.clone();before_time=(sim.get_physics_step_count()*dt)
  before_frame=cameras['head'].frame.numpy().copy()
  rgb,depth=current_images()
  after_frame=cameras['head'].frame.numpy().copy()
  assert torch.equal(before_q,r.data.joint_pos.torch) and torch.equal(before_knife,knife.data.root_pose_w.torch) and before_time==(sim.get_physics_step_count()*dt), 'Rendering advanced physical state'
  audit=dict(step=step,phase=phase,sim_s=step*dt,physics_time=before_time,frame_before=before_frame.tolist(),frame_after=after_frame.tolist(),rgb_hash=hashlib.sha256(rgb.tobytes()).hexdigest(),rgb_std=float(rgb.std()),valid_depth=float(np.mean(np.isfinite(depth)&(depth>0)&(depth<3))),physical_state_unchanged=True)
  if phase not in globals().setdefault('_seen_phases',set()):
   _seen_phases.add(phase)
   again,z=current_images()
   audit['repeat_rgb_mean_abs_delta']=float(np.abs(again.astype(float)-rgb.astype(float)).mean())
   mask=np.isfinite(depth)&np.isfinite(z)
   audit['repeat_depth_max_delta']=float(np.abs(z[mask]-depth[mask]).max()) if mask.any() else None
   assert torch.equal(before_q,r.data.joint_pos.torch) and torch.equal(before_knife,knife.data.root_pose_w.torch) and before_time==(sim.get_physics_step_count()*dt)
  with (out/'camera_freshness.jsonl').open('a') as f:f.write(json.dumps(audit)+'\\n')
  _record_writer.append(step=step,phase=phase,rgb=rgb,depth=depth,q=before_q[0,controlled].numpy().copy(),qd=r.data.joint_vel.torch[0,controlled].numpy().copy(),previous_target=last_command[0,controlled].numpy().copy(),target=target[0,controlled].numpy().copy())
"""
lines=source.splitlines(keepends=True);patched=''.join(lines[:fn.lineno-1])+replacement+''.join(lines[fn.end_lineno:])
def stripped(s):
 t=ast.parse(s)
 for n in ast.walk(t):
  if isinstance(n,ast.FunctionDef) and n.name=='save_demo_observation':n.body=[ast.Pass()]
 return ast.dump(t,include_attributes=False)
assert stripped(source)==stripped(patched)
(out/'executed_source.py').write_text(patched)
(out/'validation_provenance.json').write_text(json.dumps(dict(mode=mode,source_configuration=str(config),settings=settings,original_hash=hashlib.sha256(source.encode()).hexdigest(),executed_hash=hashlib.sha256(patched.encode()).hexdigest(),scope='Development regression, not six-case pilot or training'),indent=2))
sys.argv=[str(actor)]
for k,v in settings.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path.insert(0,str(W));os.chdir(W);scope={'__name__':'__main__','__file__':str(actor),'Recorder':Recorder}
try:exec(compile(patched,str(actor),'exec'),scope)
finally:
 if '_record_writer' in scope:
  result=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else {}
  scope['_record_writer'].finish(result.get('success',False),'Validation-only recording')
