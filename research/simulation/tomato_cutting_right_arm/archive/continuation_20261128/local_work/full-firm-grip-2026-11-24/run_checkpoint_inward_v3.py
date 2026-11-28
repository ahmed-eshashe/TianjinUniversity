from pathlib import Path
import sys,json,hashlib,ast,os,shutil
F=Path(__file__).resolve().parent;N=F/'native_recruitment_10';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');out=F/sys.argv[1];assert not out.exists();assert shutil.disk_usage(F).free>1024**3
for mf in [F/'native_inward_02_hashes.json',F/'native_recruitment_10_hashes.json',F/'native_inward_01_hashes.json',F.parent/'open-finger-approach-2026-11-24/baseline_hashes.json']:
 for name,h in json.loads(mf.read_text()).items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==h,name
for report in ['fast_geometry_equivalence.json','fast_geometry_perturbation_equivalence.json','measured_projection_inward01_audit.json','inward_v2_envelope.json']:assert json.loads((F/report).read_text())['passed']
s=(N/'executed_source.py').read_text();marker=" knife.write_root_pose_to_sim_index(root_pose=torch.tensor(reset_pose[None],dtype=torch.float32))";assert s.count(marker)==1;s=s.replace(marker," checkpoint_source=json.loads(Path("+repr(str(N/'recruitment_result.json'))+").read_text());assert checkpoint_source['passed'];checkpoint_state=checkpoint_source['last'];reset_pose=np.array(checkpoint_state['knife_pose'])\n"+marker)
s=s.replace("root_velocity=torch.zeros((1,6))", "root_velocity=torch.tensor([checkpoint_state['knife_velocity']],dtype=torch.float32)")
old="target=torch.tensor([[home[n] for n in r.joint_names]],dtype=torch.float32);r.write_joint_state_to_sim_index(position=target,velocity=torch.zeros_like(target))";assert s.count(old)==1;s=s.replace(old,"target=torch.tensor([checkpoint_state['target_q']],dtype=torch.float32);r.write_joint_state_to_sim_index(position=torch.tensor([checkpoint_state['q']],dtype=torch.float32),velocity=torch.zeros_like(target))")
a=s.index(" phase='settle'\n");b=s.index(" capture('final')",a);s=s[:a]+" last_ik=np.array(checkpoint_state['target_q'])[right];last_command=target.clone();torch.set_num_threads(2)\n (out/'checkpoint_provenance.json').write_text(json.dumps(dict(source="+repr(str(N))+",source_sha256=hashlib.sha256(Path("+repr(str(N/'recruitment_result.json'))+").read_bytes()).hexdigest(),source_full_pickup_executed_in_this_run=False,joint_velocity_initialization='zero;recordedjointvelocitiesunavailable',cold_contact_solver=True,original_physics_and_safety_limits_retained=True,training_started=False),indent=2))\n exec(compile(Path("+repr(str(F/'checkpoint_hold_hook.py'))+").read_text(),"+repr(str(F/'checkpoint_hold_hook.py'))+",'exec'),globals())\n exec(compile(Path("+repr(str(F/'checkpoint_inward_hook_v3.py'))+").read_text(),"+repr(str(F/'checkpoint_inward_hook_v3.py'))+",'exec'),globals())\n"+s[b:]
a=s.index("(out/'result.json')");b=s.index('scope=',a);e=s.index(',last=last',b);s=s[:b]+"scope='Reconstructed recorded-grip native diagnostic; no end-to-end pickup qualification.'"+s[e:];s=s.replace('Learned head RGB-D location/orientation with engineered thumb/index/middle controller and unchanged rigid contact. No object truth for grasp targeting.','Reconstructed recorded-grip initial condition for native diagnostics; no learned policy or pickup replay in this run.')
def funcs(x):return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(x)) if isinstance(n,ast.FunctionDef)}
injection=(N/'isolated_tick_injection.txt').read_text();a=funcs(s.replace(injection,''));assert all(a[k]==v for k,v in funcs((W/'actor_guarded_approach_v02.py').read_text()).items());ast.parse(s)
args=json.loads((N/'launch_args.json').read_text());assert not args.get('record_demo') and not args.get('policy');args['output']=str(out);out.mkdir();(out/'executed_source.py').write_text(s);(out/'launch_args.json').write_text(json.dumps(args,indent=2));(out/'isolated_tick_injection.txt').write_text(injection)
for fn in ['checkpoint_hold_hook.py','checkpoint_inward_hook_v3.py','project_live_contacts.py','plan_palm_prefix4.py','audit_connection_margin.py','fast_full_geometry.py','recruitment_screen.py']:(out/('executed_'+fn)).write_text((F/fn).read_text())
if '--prepare-only' in sys.argv:
 print('Prepared diagnostic; no simulator launched',out);sys.exit(0)
sys.argv=[str(W/'actor_guarded_approach_v02.py')]
for k,v in args.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path.insert(0,str(W));os.chdir(W);exec(compile(s,str(W/'actor_guarded_approach_v02.py'),'exec'),{'__name__':'__main__','__file__':str(W/'actor_guarded_approach_v02.py')})
