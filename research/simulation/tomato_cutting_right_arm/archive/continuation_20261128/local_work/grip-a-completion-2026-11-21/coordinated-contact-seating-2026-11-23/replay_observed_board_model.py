from contact_control import *
from observed_board_force_targets import solve as observed
from ring_loading_force_targets import solve as original
import sys
run=P/sys.argv[1];inputs=[json.loads(x) for x in (run/'board_model_inputs.jsonl').read_text().splitlines()];allocations={r['sim_s']:r['allocation'] for r in [json.loads(x) for x in (run/'pressure_allocation_checks.jsonl').read_text().splitlines()]};rows=[]
for r in inputs:
 args=(r['candidate'],r['desired_part_normal_N'],r['minimum_finger_forces_N'],.75,r['command_caps']);a=original(*args)
 try:b=observed(*args,measured_state=r['state'],board_contacts=r['board_contacts']);error=None
 except Exception as e:b=None;error=repr(e)
 logged=allocations.get(r['sim_s']);matches=bool(logged is None or (b is not None and logged==b));rows.append(dict(sim_s=r['sim_s'],original_feasible=a['feasible'],observed_feasible=None if b is None else b['feasible'],mapping_error=error,logged_allocation_present=logged is not None,logged_allocation_matches_replay=matches,native_instant_board_support_N=r['state']['support_N']))
report=dict(samples=rows,original_feasible_count=sum(r['original_feasible'] for r in rows),observed_feasible_count=sum(bool(r['observed_feasible']) for r in rows),all_logged_allocations_match=all(r['logged_allocation_matches_replay'] for r in rows),scope='Read-only replay of actual recorded model inputs under unchanged bounds. Missing allocation means model rejected before output logging; no force result is fabricated.');(P/(run.name+'_board_model_replay.json')).write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2))
