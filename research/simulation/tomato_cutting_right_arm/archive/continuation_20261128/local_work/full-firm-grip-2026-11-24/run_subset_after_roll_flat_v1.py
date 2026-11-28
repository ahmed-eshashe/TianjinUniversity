raise SystemExit('DISABLED: reset-at-handover candidate lacks correction-budget continuity validation. Use only a separately validated continuous path; do not run this launcher.')
from pathlib import Path
import sys,json,hashlib,ast,os,shutil
F=Path(__file__).resolve().parent;N=F/'native_subset_acquisition_01';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');out=F/sys.argv[1]
assert not out.exists() and shutil.disk_usage(F).free>1024**3
for manifest in [F/'checkpoint_sticking_roll_04_hashes.json',F/'checkpoint_subset_entry_04_hashes.json',F/'native_subset_acquisition_01_hashes.json',F/'checkpoint_flat_inward_03_hashes.json',F.parent/'open-finger-approach-2026-11-24/baseline_hashes.json']:
 for name,h in json.loads(manifest.read_text()).items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==h,name
for name in ['balanced_index_entry_v1_preflight.json','force_priority_v1_audit.json','little_roll_brake_v1_audit.json','authored_axis_roll_v1_midpoints.json','authored_axis_roll_v1_preflight.json','authored_axis_roll_v1_motion.json','subset_entry_v2_envelope.json','subset_handover_v2_envelope.json','subset_relative_force_start_v3_audit.json','subset_acquisition_v2_guard_audit.json','subset_handover_feedback_v2_audit.json','motor_tracking_v11_limits_audit.json','motor_tracking_v11_geometry_audit.json','subset_sticking_roll_v1_preflight.json','sticking_roll_v1_envelope.json','sticking_roll_force_start_v1_audit.json','sticking_roll_v1_midpoints.json']:
 d=json.loads((F/name).read_text());assert d.get('passed',d.get('original_hard_assertions_preserved',False))
s=(N/'executed_source.py').read_text();marker=' knife.write_root_pose_to_sim_index(root_pose=torch.tensor(reset_pose[None],dtype=torch.float32))';assert s.count(marker)==1
s=s.replace(marker,f" checkpoint_source=json.loads(Path({str(N/'subset_recruitment_result.json')!r}).read_text());assert checkpoint_source['passed'];checkpoint_state=checkpoint_source['last'];reset_pose=np.array(checkpoint_state['knife_pose'])\n"+marker)
s=s.replace('root_velocity=torch.zeros((1,6))','root_velocity=torch.tensor([checkpoint_state[\'knife_velocity\']],dtype=torch.float32)')
old='target=torch.tensor([[home[n] for n in r.joint_names]],dtype=torch.float32);r.write_joint_state_to_sim_index(position=target,velocity=torch.zeros_like(target))';assert s.count(old)==1
s=s.replace(old,"target=torch.tensor([checkpoint_state['target_q']],dtype=torch.float32);r.write_joint_state_to_sim_index(position=torch.tensor([checkpoint_state['q']],dtype=torch.float32),velocity=torch.zeros_like(target))")
a=s.index(" phase='settle'\n");b=s.index(" capture('final')",a)
prefix=" last_ik=np.array(checkpoint_state['target_q'])[right];last_command=target.clone();initial_height=float(checkpoint_state['handle_height_m']);initial_board_support=float(checkpoint_state['support_N']);torch.set_num_threads(2)\n"
prefix+=f" (out/'checkpoint_provenance.json').write_text(json.dumps(dict(source={str(N)!r},source_full_pickup_executed_in_this_run=False,joint_velocity_initialization='zero; recorded joint velocities unavailable',cold_contact_solver=True,training_started=False),indent=2))\n"
for fn in ['checkpoint_subset_hold_v1.py','subset_force_handover_v4.py','sticking_roll_hook_v8.py','subset_after_roll_flat_hook_v1.py']:
 prefix+=f" exec(compile(Path({str(F/fn)!r}).read_text(),{str(F/fn)!r},'exec'),globals())\n"
s=s[:a]+prefix+s[b:]
a=s.index("(out/'result.json')");b=s.index('scope=',a);e=s.index(',last=last',b);s=s[:b]+"scope='Reconstructed supported roll followed by flat-knife inward diagnostic. Actual palm approach required; no full-grip or original-start qualification.'"+s[e:]
def funcs(x):return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(x)) if isinstance(n,ast.FunctionDef)}
injection=(N/'isolated_tick_injection.txt').read_text();a=funcs(s.replace(injection,''));assert all(a[k]==v for k,v in funcs((W/'actor_guarded_approach_v02.py').read_text()).items());ast.parse(s)
args=json.loads((N/'launch_args.json').read_text());assert not args.get('record_demo') and not args.get('policy');args['output']=str(out);out.mkdir();(out/'executed_source.py').write_text(s);(out/'launch_args.json').write_text(json.dumps(args,indent=2));(out/'isolated_tick_injection.txt').write_text(injection)
for fn in ['checkpoint_subset_hold_v1.py','subset_force_handover_v4.py','sticking_roll_hook_v8.py','subset_after_roll_flat_hook_v1.py','plan_subset_flat_entry_v2.py','plan_subset_flat_geometry_v2.py','motion_force_check_v2.py','motion_wrench_v1.py','project_subset_contacts_v1.py','plan_subset_entry_v3.py','plan_subset_axis_roll_v1.py','plan_subset_entry_geometry_v3.py','subset_entry_force_check_v3.py','contact_force_increment_v1.py','little_roll_brake_v1.py','force_priority_v1.py','bounded_knife_motor_tracking_v11.py','bounded_knife_tracking_reserved_v11.py','thumb_retention_goal_v1.py','friction_telemetry_v2.py','grasp_reference_v1.py','observed_axis_v1_hypothesis.json','fast_full_geometry.py','recruitment_screen.py','wrench_model_mu04.py']:(out/('executed_'+fn)).write_text((F/fn).read_text())
if '--prepare-only' in sys.argv:print('Prepared only',out);sys.exit(0)
sys.argv=[str(W/'actor_guarded_approach_v02.py')]
for k,v in args.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path.insert(0,str(F));sys.path.insert(0,str(W));os.chdir(W);exec(compile(s,str(W/'actor_guarded_approach_v02.py'),'exec'),{'__name__':'__main__','__file__':str(W/'actor_guarded_approach_v02.py')})
