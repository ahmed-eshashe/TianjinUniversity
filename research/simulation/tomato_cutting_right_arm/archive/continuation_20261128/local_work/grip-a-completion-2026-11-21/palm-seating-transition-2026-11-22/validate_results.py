import pathlib,json,hashlib,ast
p=pathlib.Path('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/palm-seating-transition-2026-11-22');n=p/'native_pre_lift_start_01';ring=p.parent/'ring-support-stability-2026-11-22';w=pathlib.Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
v={};total=0;bad=[]
for f in [p/'frozen_hashes.json',p/'previous_artifact_hashes.json',ring/'final_artifact_hashes.json']:
 d=json.loads(f.read_text());total+=len(d)
 for name,h in d.items():
  q=pathlib.Path(name)
  if not q.is_absolute():q=f.parent/q
  if not q.exists() or hashlib.sha256(q.read_bytes()).hexdigest()!=h:bad.append(str(q))
v.update(preservation_manifest_entries=total,preservation_mismatches=bad)
a=json.loads((n/'launch_args.json').read_text());b=json.loads((ring/'closer_ring_repeat_54/launch_args.json').read_text());v['argument_changes']={k:[b.get(k),a.get(k)] for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
v['runtime_physics_matches']={f:json.loads((n/f).read_text())==json.loads((ring/'closer_ring_repeat_54'/f).read_text()) for f in ['runtime_knife_materials.json','solver_order_audit.json']}
def funcs(s):return {x.name:ast.dump(x,include_attributes=False) for x in ast.walk(ast.parse(s)) if isinstance(x,ast.FunctionDef)}
base=funcs((w/'actor_guarded_approach_v02.py').read_text());actual=funcs((n/'executed_source.py').read_text());v['original_actor_functions_unchanged']=all(actual.get(k)==x for k,x in base.items());v['original_pre_lift_sequence_unchanged']=(n/'executed_pre_lift_sequence.py').read_text()==(w/'sequence_tripod_preflight_v01.py').read_text().split('\n retention_command_floor=')[0]
r=json.loads((n/'pre_lift_probe_result.json').read_text());hold=r['samples'][-60:];v['native_start_probe']={'passed':r['passed'],'stable_hold_s':hold[-1]['stable_hold_s'],'minimum_board_support_N':min(x['board_support_N'] for x in hold),'hold_loads_N':{f:{'minimum':min(x['loads_N'][f] for x in hold),'mean':sum(x['loads_N'][f] for x in hold)/len(hold),'maximum':max(x['loads_N'][f] for x in hold)} for f in ['palm','thumb','index','middle','ring']},'probe_maximum_fixed_window_load_N':r['maximum_probe_load_N'],'exit_code':1,'exit_explanation':'Original full-pickup success flag remains false because probe stops before retention/lift; actor closes app with exit code 1. Custom pre-lift result passed; no failure.txt.'}
d=json.loads((p/'dense_route_v4.json').read_text());v['dense_route']={'complete':d['complete'],'passing_samples':sum(x['passed'] for x in d['samples']),'tested_samples':len(d['samples']),'failure_segment':d['samples'][-1]['segment'],'failure_fraction':d['samples'][-1]['fraction'],'palm_gap_m':d['samples'][-1]['audit']['actual_palm_gap_m'],'reason':'Strict hand-only gravity wrench infeasible. Tested positive thumb-yaw recoveries encounter board intersection.'}
v['training_started']=False;v['demonstrations_collected']=False;v['palm_route_executed']=False
assert not bad and all(v['runtime_physics_matches'].values()) and v['original_actor_functions_unchanged'] and v['original_pre_lift_sequence_unchanged'];assert set(v['argument_changes'])=={'output','dx','dy'}
(p/'VALIDATION.json').write_text(json.dumps(v,indent=2));print(json.dumps(v,indent=2))
