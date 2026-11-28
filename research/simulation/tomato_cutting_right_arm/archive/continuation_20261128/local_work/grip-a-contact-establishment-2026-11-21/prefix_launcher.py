"""Isolated initialized endpoint hold test; not a pickup or demonstration."""
from pathlib import Path
import sys,json,hashlib,ast,os
R=Path(__file__).resolve().parent
W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
actor=W/'actor_guarded_approach_v02.py';source=actor.read_text()
freeze=json.loads((R/'frozen_hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in freeze.items())
review=json.loads((R/'endpoint_prefix.json').read_text());assert review['geometry_gate_pass']
out=R/'anchored_prefix_06';assert not out.exists();out.mkdir()
base=json.loads(Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_qualification_20261115_v53/base_configuration.json').read_text());base.update(output=str(out),record_demo=False,render=True,scene=str(W/'medium_original_handle_v01.usda'))
prefix=source[:source.index(' control_stride=')]
prefix=prefix.replace(' dt=1/args.physics_hz;'," review=json.loads(Path("+repr(str(R/'endpoint_prefix.json'))+").read_text())\n dt=1/args.physics_hz;")
prefix=prefix.replace(" home['right_rh_thumb_ip']=", " for n,v in zip(kin.names,review['arm_rad']):home[n]=v\n for n,v in zip(hand_names,review['joint_rad']):home[n]=v\n home['right_rh_thumb_ip']=")
prefix=prefix.replace(' knife=RigidObject('," reset_pose=np.array(review['knife_pose_xyzw'])\n knife=RigidObject(")
observe=source[source.index(' def observe():'):source.index(' def tick(')]
suffix='''
 phase='anchored_prefix';samples=[];final_hold_opposed_steps=0;passed=False;reason=None;maxslip=0.;maxrot=0.;maxload=0.
 target[0,right+hids]=torch.tensor(review['command_target'],dtype=torch.float32)
 T0=matrix(knife.data.root_pose_w.torch[0].numpy());H0=matrix(r.data.body_link_pose_w.torch[0,palm_id].numpy());ref=np.linalg.inv(H0)@T0
 try:
  for _ in range(round(9*args.physics_hz)):
   if step%96==0:
    fraction=float(np.clip((step*dt-1.)/5.,0,1));commands=np.array(review['route_commands']);u=fraction*(len(commands)-1);i=min(int(u),len(commands)-2);goal=(1-(u-i))*commands[i]+(u-i)*commands[i+1]
    old=target[0,right+hids].clone();bound=torch.tensor([.04]*7+[.02]*6);target[0,right+hids]=old+torch.clamp(torch.tensor(goal,dtype=torch.float32)-old,-bound,bound)
   effort=torch.zeros_like(target);effort[:,arms]=r.data.gravity_compensation_forces.torch[:,arms]
   r.set_joint_position_target_index(target=target);r.set_joint_velocity_target_index(target=torch.zeros_like(target));r.set_joint_effort_target_index(target=effort);r.write_data_to_sim();knife.write_data_to_sim();sim.step(render=False);r.update(dt);knife.update(dt);step+=1
   last=observe();rel=np.array(last['relative_tool']);currentT=matrix(last['knife_pose']);slip=float(np.linalg.norm(currentT[:3,:3]@hc+currentT[:3,3]-T0[:3,:3]@hc-T0[:3,3]));rot=float(Rotation.from_matrix(currentT[:3,:3]@T0[:3,:3].T).magnitude());maxslip=max(maxslip,slip);maxrot=max(maxrot,rot);maxload=max(maxload,last['force_max_N'])
   if step*dt>6. and last['opposed']:final_hold_opposed_steps+=1
   if step%96==0:samples.append(dict(sim_s=step*dt,slip_m=slip,rotation_rad=rot,contacts=last['contacts'],opposed=last['opposed'],support_N=last['support_N'],maximum_load_N=last['force_max_N']))
   if slip>.01 or rot>.261799:raise ValueError(('Retention limit',slip,rot))
   if last['minimum_tool_height_m']<.003 or last['support_N']>.05:raise ValueError('Knife no longer unsupported')
  passed=bool(last['opposed'] and final_hold_opposed_steps>=round(3*args.physics_hz))
  if not passed:reason='No opposing contact at end'
 except Exception as e:reason=repr(e)
 capture('final')
 (out/'hold_result.json').write_text(json.dumps(dict(scope='Partial anchored regrasp from restored baseline; world knife drift checked; not full A or pickup',passed=passed,final_hold_opposed_steps=final_hold_opposed_steps,reason=reason,sim_s=step*dt,max_slip_m=maxslip,max_rotation_rad=maxrot,max_contact_load_N=maxload,last=last,samples=samples,external_load_test_performed=False,physics_parameters_unchanged=True),indent=2))
 print('HOLD_RESULT',passed,reason,flush=True)
except Exception:
 (out/'failure.txt').write_text(traceback.format_exc());traceback.print_exc()
finally:
 if app:app.close()
'''
patched=prefix+observe+suffix;ast.parse(patched);(out/'executed_source.py').write_text(patched);(out/'test_manifest.json').write_text(json.dumps({'source_actor_sha256':hashlib.sha256(source.encode()).hexdigest(),'scope':'Reuses baseline native physics setup and observe guards. Replaces initialization and sequence only in this separate test. No recorder or policy.','args':base},indent=2))
sys.argv=[str(actor)]
for k,v in base.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path.insert(0,str(W));os.chdir(W)
scope={'__name__':'__main__','__file__':str(actor)}
exec(compile(patched,str(actor),'exec'),scope)
