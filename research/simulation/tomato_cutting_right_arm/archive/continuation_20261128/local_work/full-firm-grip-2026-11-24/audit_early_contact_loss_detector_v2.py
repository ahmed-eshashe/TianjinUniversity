import json
from pathlib import Path
from early_contact_loss_detector_v2 import Detector
P=Path(__file__).resolve().parent;rows=[]
for name in ['checkpoint_onboard_roll_13','checkpoint_onboard_roll_14','checkpoint_onboard_roll_15']:
 samples=json.loads((P/name/'onboard_roll_physics_tail.json').read_text());detector=Detector();events=[]
 for r in samples:
  flag,mean=detector.update(r['contacts'])
  if flag:events.append(dict(step=r['step'],sim_s=r['sim_s'],window_loads_N=mean,time_before_terminal_s=samples[-1]['sim_s']-r['sim_s']))
 rows.append(dict(run=name,event_count=len(events),first_event=events[0] if events else None));print(rows[-1])
report=dict(passed=rows[-1]['first_event'] is not None and rows[-1]['first_event']['time_before_terminal_s']>0,samples=rows,scope='Read-only replay of recorded contact traces. Detectability only; physical recovery is unproven. Original safety guards unchanged.')
(P/'early_contact_loss_detector_v2_audit.json').write_text(json.dumps(report,indent=2))
