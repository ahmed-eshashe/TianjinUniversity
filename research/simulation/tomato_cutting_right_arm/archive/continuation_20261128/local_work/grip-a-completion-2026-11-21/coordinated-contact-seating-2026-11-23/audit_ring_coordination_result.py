from pathlib import Path
import json,sys,numpy as np
P=Path(__file__).resolve().parent;run=P/sys.argv[1];rows=[json.loads(x) for x in (run/'palm_progress.jsonl').read_text().splitlines()];checks=[]
for a,b in zip(rows,rows[1:]):
 if b['state'] not in ['pressure_settle','motion']:continue
 step=b['ring_applied_command_rad']-a['ring_applied_command_rad'];ff=b['feedforward_rad'][4]-a['feedforward_rad'][4];checks.append(dict(sim_s=b['sim_s'],command_delta_rad=step,feedforward_delta_rad=ff,opening_paused=b['ring_feedforward_opening_paused'],opening_limited=b['ring_opening_slew_limited'],passed=bool(step<=.0002+1e-8 and (not b['ring_feedforward_opening_paused'] or ff<=1e-10))))
report=dict(windows=len(rows),supported_windows=sum(r['four_contact_support'] for r in rows),paused_opening_windows=sum(r['ring_feedforward_opening_paused'] for r in rows),limited_opening_windows=sum(r['ring_opening_slew_limited'] for r in rows),maximum_ring_opening_step_rad=max([r['command_delta_rad'] for r in checks],default=0),all_coordination_checks_pass=all(r['passed'] for r in checks),samples=checks,scope='Recorded command arithmetic only; does not qualify grip or establish physical causality.')
(P/(run.name+'_coordination_audit.json')).write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2))
