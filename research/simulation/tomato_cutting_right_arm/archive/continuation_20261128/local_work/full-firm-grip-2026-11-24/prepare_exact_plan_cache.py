from recruitment_screen import *
import hashlib
from fast_full_geometry import GeometryCache
import plan_wrist_prefix4
source=P/'checkpoint_wrist_02';manifest=json.loads((P/'checkpoint_wrist_02_hashes.json').read_text())
for name in ['live_inward_plan.json','checkpoint_hold_result.json','executed_plan_wrist_prefix4.py','executed_recruitment_screen.py','executed_fast_full_geometry.py']:
 path=source/name;assert hashlib.sha256(path.read_bytes()).hexdigest()==manifest[str(path)]
for name in ['plan_wrist_prefix4.py','recruitment_screen.py','fast_full_geometry.py']:assert (P/name).read_bytes()==(source/('executed_'+name)).read_bytes()
g=GeometryCache();paths=set()
for module in list(sys.modules.values()):
 fn=getattr(module,'__file__',None)
 if fn and fn.endswith('.py') and (fn.startswith('/home/omen/Documents/') or fn.startswith('/home/omen/teamwork_projects/')):paths.add(Path(fn).resolve())
for layer in m.stage.GetUsedLayers():
 if layer.realPath and Path(layer.realPath).is_file():paths.add(Path(layer.realPath).resolve())
for name in [W/'scene_config.json',P/'wrapped_seating_shift12.json',B/'palm-seating-transition-2026-11-22/cooked_geometry_audit/cooked_shapes.json',B/'pickup-placement-2026-11-22/full_cooked_geometry_audit/cooked_shapes.json',source/'live_inward_plan.json',source/'checkpoint_hold_result.json']:paths.add(name)
# Full-robot cooked geometry source is executed by full_geometry; hash the containing audit inputs too.
for base in [B/'palm-seating-transition-2026-11-22',D]:
 for path in base.rglob('*.json'):
  if 'cooked' in str(path):paths.add(path.resolve())
state=json.loads((source/'checkpoint_hold_result.json').read_text())['last'];input={k:state[k] for k in ['q','target_q','knife_pose','hand_pose']};input['actor_ids']=ids
report=dict(source=str(source/'live_inward_plan.json'),input=input,dependencies={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)},scope='Exact-input planning cache only; native runtime force and loaded preflight still rerun. Any dependency/input mismatch recomputes.')
(P/'exact_plan_cache_manifest.json').write_text(json.dumps(report,indent=2));print('Recorded',len(paths),'dependencies')
