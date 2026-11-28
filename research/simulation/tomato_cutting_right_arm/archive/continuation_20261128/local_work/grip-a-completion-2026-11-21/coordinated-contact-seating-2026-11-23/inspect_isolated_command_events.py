from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parent;events=[]
for name in ['native_adaptive_board_entry_13','native_recovery_entry_14','native_ring_loading_entry_15']:
 n=P/name;rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];commands=np.array([r['target_q'] for r in rows])[:,ids];path=np.array([r['path_fraction'] for r in rows])
 for k in range(3,len(rows)-6):
  if max(path[k-3:k+6])-min(path[k-3:k+6])>1e-10:continue
  delta=commands[k]-commands[k-1];active=np.flatnonzero(abs(delta)>1e-6)
  if len(active)!=1 or active[0] not in [8,9,10,11]:continue
  j=int(active[0]);others=[x for x in range(len(ids)) if x!=j]
  if np.max(np.ptp(commands[k-3:k+6,others],axis=0))>1e-7:continue
  if np.max(abs(commands[k+1:k+6,j]-commands[k,j]))>1e-7:continue
  part={8:'thumb',9:'index',10:'middle',11:'ring'}[j];before=np.mean([rows[t]['board_support_N'] for t in range(k-3,k)]);after=np.mean([rows[t]['board_support_N'] for t in range(k+3,k+6)]);events.append(dict(run=name,elapsed_s=rows[k]['elapsed_s'],part=part,command_delta_rad=float(delta[j]),board_delta_N=float(after-before),contact_delta_N=float(np.mean([rows[t]['loads_N'][part] for t in range(k+3,k+6)])-np.mean([rows[t]['loads_N'][part] for t in range(k-3,k)]))))
(P/'isolated_command_events.json').write_text(json.dumps(dict(samples=events,scope='Observational event filter only, not causal system identification. Controller-triggered selection and contact hysteresis remain confounders; no policy/model training.'),indent=2));print('matching events',len(events));print(events[:8])
