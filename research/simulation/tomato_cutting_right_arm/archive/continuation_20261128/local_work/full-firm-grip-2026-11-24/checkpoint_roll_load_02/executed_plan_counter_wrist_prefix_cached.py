"""Exact cached planning result; all native force/loaded checks remain live."""
from pathlib import Path
import json,hashlib
from plan_counter_wrist_prefix4 import plan as fresh_plan
P=Path(__file__).resolve().parent

def eligible(state,actor_ids,manifest):
 values={k:state[k] for k in ['q','target_q','knife_pose','hand_pose']};values['actor_ids']=actor_ids
 return values==manifest['input'] and all(Path(name).is_file() and hashlib.sha256(Path(name).read_bytes()).hexdigest()==h for name,h in manifest['dependencies'].items())

def plan(state,actor_ids):
 manifest=json.loads((P/'counter_exact_plan_cache_manifest.json').read_text())
 if eligible(state,actor_ids,manifest):
  result=json.loads(Path(manifest['source']).read_text());assert result['passed'];result['exact_cache_provenance']=dict(source=manifest['source'],exact_state_match=True,dependency_hashes_verified=True,native_force_and_loaded_checks_still_required=True);print('EXACT_PLANNING_CACHE_MATCH',flush=True);return result
 print('EXACT_PLANNING_CACHE_MISS_RECOMPUTING',flush=True);return fresh_plan(state,actor_ids)
if __name__=='__main__':
 import copy
 manifest=json.loads((P/'counter_exact_plan_cache_manifest.json').read_text());state=manifest['input'];ids=state['actor_ids'];assert eligible(state,ids,manifest);r=plan(state,ids);r.pop('exact_cache_provenance');assert r==json.loads(Path(manifest['source']).read_text());changed=copy.deepcopy(state);changed['q'][0]+=1e-9;assert not eligible(changed,ids,manifest);bad=copy.deepcopy(manifest);bad['dependencies'][str(P/'plan_wrist_prefix4.py')]='bad';assert not eligible(state,ids,bad);(P/'counter_exact_plan_cache_audit.json').write_text(json.dumps(dict(passed=True,exact_output_matches=True,changed_state_rejected=True,changed_dependency_rejected=True),indent=2));print('PASS')
