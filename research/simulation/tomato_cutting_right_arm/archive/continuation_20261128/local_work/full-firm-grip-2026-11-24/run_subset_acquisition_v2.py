from pathlib import Path
import sys,json,ast,hashlib,os,shutil
F=Path(__file__).resolve().parent;P=F.parent/'wrist-delayed-closure-2026-11-24';O=P.parent/'open-finger-approach-2026-11-24';B=P.parent/'grip-a-completion-2026-11-21';N=B/'coordinated-contact-seating-2026-11-23/native_release_orientation_27';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');out=F/sys.argv[1];assert not out.exists();assert shutil.disk_usage(P).free>1024**3
assert json.loads((O/'open_route_screen.json').read_text())['passed']
for mf in [F/'checkpoint_onboard_roll_01_hashes.json',F/'native_recruitment_12_hashes.json',F/'checkpoint_roll_load_02_hashes.json',F/'checkpoint_wrist_14_hashes.json',F/'native_recruitment_10_hashes.json',F/'checkpoint_wrist_09_hashes.json',F/'native_recruitment_09_hashes.json',F/'native_recruitment_08_hashes.json',F/'native_recruitment_07_hashes.json',F/'native_recruitment_06_hashes.json',F/'native_recruitment_05_hashes.json',F/'native_recruitment_04_hashes.json',F/'native_recruitment_03_hashes.json',F/'native_recruitment_02_hashes.json',F/'native_recruitment_01_hashes.json',P/'native_delayed_closure_02_hashes.json',O/'baseline_hashes.json',B/'coordinated-contact-seating-2026-11-23/native_release_orientation_27_hashes.json']:
 for f,h in json.loads(mf.read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
assert json.loads((F/'closer_open_placement_preflight.json').read_text())['passed'];assert json.loads((F/'closer_thumb124_recruitment_preflight.json').read_text())['passed']
assert json.loads((F/'pinky_placement_v1_preflight.json').read_text())['passed'];assert json.loads((F/'subset_acquisition_v2_preflight.json').read_text())['passed']
s=(N/'executed_source.py').read_text();marker=" (out/'selected_execution_configuration.json').write_text";assert s.count(marker)==1;s=s.replace(marker," exec(compile(Path("+repr(str(O/'open_hook.py'))+").read_text(),"+repr(str(O/'open_hook.py'))+",'exec'),globals())\n"+marker)
s=s.replace("pre_lift_sequence=sequence_source.split(marker)[0]", "pre_lift_sequence=sequence_source.split(marker)[0].split(\" phase='close';close_start_s=step*dt\")[0]")
a=s.index(" exec(compile(Path(",s.index(" exec(compile(pre_lift_sequence"));b=s.index(" capture('final')",a)
s=s[:a]+""" phase='open_at_handle';open_arrival=dict(sim_s=step*dt,hand_pose=last['hand_pose'],knife_pose=last['knife_pose'],q=last['q'],target_q=last['target_q']);capture('open_at_handle')
 for _ in range(round(1./dt)):tick(last_ik)
 (out/'open_reach_result.json').write_text(json.dumps(dict(reach_completed=True,closure_executed=False,reason='Closing sweep blocked by board in offline geometry screen; no closure or lift attempted',arrival=open_arrival,last=last,checks=open_checks,firm_grip_qualified=False,training_started=False),indent=2));print('OPEN_REACH_COMPLETE',step*dt,flush=True)
"""+s[b:]
assert json.loads((P/'path_preflight.json').read_text())['passed'];assert json.loads((P/'preload_016_audit.json').read_text())['passed'];marker=" capture('final')";assert s.count(marker)==1;s=s.replace(marker," exec(compile(Path("+repr(str(F/'pinky_closure_hook_v1.py'))+").read_text(),"+repr(str(F/'pinky_closure_hook_v1.py'))+",'exec'),globals())\n"+marker);s=s.replace(" capture('final')"," assert json.loads((out/'delayed_closure_result.json').read_text())['passed'], 'Prefix support failed'\n exec(compile(Path("+repr(str(F/'subset_recruitment_hook_v2.py'))+").read_text(),"+repr(str(F/'subset_recruitment_hook_v2.py'))+",'exec'),globals())\n capture('final')");a=s.index("(out/'result.json')");b=s.index('scope=',a);e=s.index(',last=last',b);s=s[:b]+"scope='Fresh open-hand thumb/index/middle/little acquisition diagnostic; no full grip, palm or lift qualification'"+s[e:]
def functions(x):return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(x)) if isinstance(n,ast.FunctionDef)}
fns=functions(s.replace((N/'isolated_tick_injection.txt').read_text(),''));assert all(fns[k]==v for k,v in functions((W/'actor_guarded_approach_v02.py').read_text()).items())
ast.parse(s);args=json.loads((N/'launch_args.json').read_text());assert not args.get('record_demo') and not args.get('policy');args['output']=str(out);out.mkdir();[(out/('executed_'+fn)).write_text((P/fn).read_text()) for fn in ['closure_hook_v2.py','plan_path_v2.py','full_geometry.py','screen.py']];[(out/('executed_'+fn)).write_text((F/fn).read_text()) for fn in ['pinky_closure_hook_v1.py','plan_pinky_placement_v1.py','subset_recruitment_hook_v2.py','plan_subset_recruitment_v2.py','recruitment_screen.py']];(out/'executed_source.py').write_text(s);(out/'open_hook.py').write_text((O/'open_hook.py').read_text());(out/'launch_args.json').write_text(json.dumps(args,indent=2));(out/'isolated_tick_injection.txt').write_text((N/'isolated_tick_injection.txt').read_text());
if '--prepare-only' in sys.argv:
 print('Prepared isolated fresh-open-hand subset acquisition; no simulator launched',out);sys.exit(0)
sys.argv=[str(W/'actor_guarded_approach_v02.py')]
for k,v in args.items():
 if isinstance(v,bool):
  if v:sys.argv.append('--'+k.replace('_','-'))
 elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
sys.path.insert(0,str(W));os.chdir(W);exec(compile(s,str(W/'actor_guarded_approach_v02.py'),'exec'),{'__name__':'__main__','__file__':str(W/'actor_guarded_approach_v02.py')})
