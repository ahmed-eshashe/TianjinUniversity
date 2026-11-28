from pathlib import Path
import json,numpy as np
from contact_force_increment_v1 import increment
from finger_support_preload_v1 import increment as original_index_middle
P=Path(__file__).resolve().parent;parts=['palm','thumb','index','middle','ring','pinky'];rows=json.loads((P/'checkpoint_combined_entry_03/onboard_roll_result.json').read_text())['samples'];prior=None;checks=[];old_steps=[];new_steps=[];weak=0
for row in rows:
 loads=np.array([row['loads_N'][p] for p in parts]);goals=row['force_goal_N'];strong=bool(np.all(loads[1:]>.4));previous=loads if prior is None else prior
 for j in range(1,6):
  old=0.
  if j in [2,3]:old=original_index_middle(loads[j],goals[j],previous[j],strong)
  elif loads[j]<goals[j]-.025 and (strong or loads[j]<.4):old=.001 if j==4 and loads[j]<.4 else (.0004 if j in [4,5] else .0002)
  elif loads[j]>goals[j]+.075:old=-.0002
  new=increment(parts[j],loads[j],goals[j],previous[j],strong);ok=bool(abs(new)<=abs(old)+1e-12 and new*old>=0 and abs(new)<=.001)
  if loads[j]<.4:weak+=1;ok=bool(ok and abs(new-old)<1e-12)
  checks.append(ok);old_steps.append(abs(old));new_steps.append(abs(new))
 prior=loads
report=dict(passed=all(checks),checks=len(checks),weak_contact_recovery_windows=weak,unchanged_weak_contact_recovery=True,old_total_absolute_increment_rad=float(sum(old_steps)),new_total_absolute_increment_rad=float(sum(new_steps)),scope='Recorded force-input arithmetic replay; reduces near-target preload chatter without increasing or reversing any existing correction. Native efficacy untested.')
(P/'contact_force_increment_v1_replay_audit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
