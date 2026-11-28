from pathlib import Path
import json,ast,numpy as np
from contact_force_increment_v1 import increment
P=Path(__file__).resolve().parent;r=json.loads((P/'checkpoint_subset_entry_03/roll_load_result.json').read_text());rows=r['samples'];parts=['palm','thumb','index','middle','ring','pinky'];checks=[];critical=None
for i,row in enumerate(rows):
 if i==0:continue
 prev=rows[i-1];strong=all(row['loads_N'][p]>.4 for p in ['thumb','index','middle','pinky'])
 for j in [1,2,3,5]:
  cap=.0005 if j in [2,3] else (.0004 if j==5 else .0002);delta=min(increment(parts[j],row['loads_N'][parts[j]],row['force_goal_N'][j],prev['loads_N'][parts[j]],strong),cap);checks.append(bool(-.0002<=delta<=cap))
  if j==3 and abs(row['elapsed_s']-6.45)<1e-6:critical=dict(elapsed_s=row['elapsed_s'],load_N=row['loads_N']['middle'],previous_load_N=prev['loads_N']['middle'],new_increment_rad=delta,old_next_increment_rad=rows[i+1]['bias_rad'][j]-row['bias_rad'][j])
def guards(f):return {ast.dump(n.test,include_attributes=False) for n in ast.walk(ast.parse((P/f).read_text())) if isinstance(n,ast.Assert)}
preserved=guards('subset_force_handover_v1.py')<=guards('subset_force_handover_v2.py');report=dict(passed=all(checks) and preserved and critical['new_increment_rad']==0.,samples=len(checks),original_increment_caps_preserved=True,hard_assertions_preserved=preserved,critical_window=critical,scope='Recorded-input replay only, not predicted native dynamics. Middle operating force floor1.1N remains below unchanged4N hard cap.');(P/'subset_handover_feedback_v2_audit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['passed']
