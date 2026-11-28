"""Isolated initialized endpoint hold test; not a pickup or demonstration."""
from pathlib import Path
import sys,json,hashlib,ast,os
R=Path(__file__).resolve().parent
W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
actor=W/'actor_guarded_approach_v02.py';source=actor.read_text()
freeze=json.loads((R/'frozen_hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in freeze.items())
review=json.loads((R/'endpoint.json').read_text());assert review['geometry_gate_pass']
out=R/'touch_yield_01';assert not out.exists();out.mkdir()
base=json.loads(Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_qualification_20261115_v53/base_configuration.json').read_text());base.update(output=str(out),record_demo=False,render=True,scene=str(W/'medium_original_handle_v01.usda'))
prefix=source[:source.index(' control_stride=')]
prefix=prefix.replace(' dt=1/args.physics_hz;'," review=json.loads(Path("+repr(str(R/'endpoint.json'))+").read_text())\n dt=1/args.physics_hz;")
prefix=prefix.replace(" home['right_rh_thumb_ip']=", " for n,v in zip(kin.names,review['arm_rad']):home[n]=v\n for n,v in zip(hand_names,review['joint_rad']):home[n]=v\n home['right_rh_thumb_ip']=")
prefix=prefix.replace(' knife=RigidObject('," reset_pose=np.array(review['knife_pose_xyzw'])\n knife=RigidObject(")
observe=source[source.index(' def observe():'):source.index(' def tick(')]
suffix='''
 phase='touch_yield_endpoint';samples=[];diagnostics=[];first_thumb=True;initial_command=target.clone();passed=False;reason=None;maxslip=0.;maxrot=0.;maxload=0.
 # Pre-step renders were stale in the previous test; do not use them as pose evidence.
 T0=matrix(knife.data.root_pose_w.torch[0].numpy());H0=matrix(r.data.body_link_pose_w.torch[0,palm_id].numpy());ref=np.linalg.inv(H0)@T0
 try:
  for _ in range(round(3*args.physics_hz)):
   if step%96==0 and last is not None:
    actual=r.data.joint_pos.torch[0]
    for j,part in [(1,'thumb'),(2,'index'),(3,'middle'),(4,'ring'),(5,'pinky')]:
     force=last['loads'][part]
     if part=='thumb' and force>.05 and first_thumb:
      delta=-.02;first_thumb=False
     elif force>4.:delta=-min(.02,.003*(force-4.))
     elif force<1.5:delta=.002
     else:delta=0.
     target[0,hids[j]]=torch.clamp(target[0,hids[j]]+delta,initial_command[0,hids[j]]-.10,initial_command[0,hids[j]]+.10)
   effort=torch.zeros_like(target);effort[:,arms]=r.data.gravity_compensation_forces.torch[:,arms]
   r.set_joint_position_target_index(target=target);r.set_joint_velocity_target_index(target=torch.zeros_like(target));r.set_joint_effort_target_index(target=effort);r.write_data_to_sim();knife.write_data_to_sim();sim.step(render=False);r.update(dt);knife.update(dt);step+=1
   last=observe();diagnostics.append(dict(step=step,time_s=step*dt,q=last['q'],hand_pose=last['hand_pose'],knife_pose=last['knife_pose'],knife_velocity=last['knife_velocity'],loads=last['loads'],contacts=last['contacts'],windowed_pair_max_N=last['force_max_N'],raw_pair_max_N=last['raw_step_force_max_N']));rel=np.array(last['relative_tool']);slip=float(np.linalg.norm(rel[:3,:3]@hc+rel[:3,3]-ref[:3,:3]@hc-ref[:3,3]));rot=float(Rotation.from_matrix(rel[:3,:3]@ref[:3,:3].T).magnitude());maxslip=max(maxslip,slip);maxrot=max(maxrot,rot);maxload=max(maxload,last['force_max_N'])
   if step%96==0:samples.append(dict(sim_s=step*dt,slip_m=slip,rotation_rad=rot,contacts=last['contacts'],opposed=last['opposed'],support_N=last['support_N'],maximum_load_N=last['force_max_N']))
   if slip>.01 or rot>.261799:raise ValueError(('Retention limit',slip,rot))
   if last['minimum_tool_height_m']<.003 or last['support_N']>.05:raise ValueError('Knife no longer unsupported')
  passed=bool(last['opposed'])
  if not passed:reason='No opposing contact at end'
 except Exception as e:reason=repr(e)
 (out/'physics_diagnostics.json').write_text(json.dumps(diagnostics))
 capture('final')
 (out/'hold_result.json').write_text(json.dumps(dict(scope='Initialized endpoint with touch-triggered thumb yield and low-rate force feedback; not pickup/regrasp/training',passed=passed,reason=reason,sim_s=step*dt,max_slip_m=maxslip,max_rotation_rad=maxrot,max_contact_load_N=maxload,last=last,samples=samples,external_load_test_performed=False,physics_parameters_unchanged=True),indent=2))
 print('HOLD_RESULT',passed,reason,flush=True)
except Exception:
 (out/'failure.txt').write_text(traceback.format_exc());traceback.print_exc()
finally:
 if app:app.close()
'''
patched=prefix+observe+suffix;ast.parse(patched);(out/'executed_source.py').write_text(patched);(out/'test_manifest.json').write_text(json.dumps({'source_actor_sha256':hashlib.sha256(source.encode()).hexdigest(),'experimental_controller':'20 Hz; first thumb touch yields 0.02 rad; later 1.5–4 N deadband, +0.002 rad close / at most 0.02 rad open; +/-0.1 rad envelope around initial posture; arm targets fixed.', 'scope':'Reuses baseline native physics setup and observe guards. Replaces initialization and sequence only in this separate test. No recorder or policy.','args':base},indent=2))
sys.argv=[str(actor)]
for k,v in base.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path.insert(0,str(W));os.chdir(W)
scope={'__name__':'__main__','__file__':str(actor)}
exec(compile(patched,str(actor),'exec'),scope)
