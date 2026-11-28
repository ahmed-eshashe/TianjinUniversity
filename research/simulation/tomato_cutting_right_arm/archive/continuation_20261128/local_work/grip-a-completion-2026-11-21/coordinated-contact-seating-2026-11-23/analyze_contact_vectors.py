"""Read-only diagnostics; report alternative API force accounting explicitly."""
from pathlib import Path
import json,sys,numpy as np
P=Path(__file__).resolve().parent;n=P/sys.argv[1];rows=[json.loads(x) for x in (n/'contact_vector_diagnostics.jsonl').read_text().splitlines()];mass=.19756182;results=[]
for r in rows:
 normal_hand=np.zeros(3);friction_hand=np.zeros(3);normal_board=np.zeros(3);friction_board=np.zeros(3);normal_match=[];part_vectors={part:np.zeros(3) for part in ['palm','thumb','index','middle','ring','pinky']}
 for pair in r['pairs']:
  force=np.array(pair['contact_matrix_N']);friction=np.array(pair['friction_N']).reshape(-1,3).sum(axis=0)
  if 'right_rh_' in pair['body']:
   normal_hand+=force;friction_hand+=friction
   part=next((part for part in part_vectors if part!='palm' and part in pair['body']),'palm');part_vectors[part]-=force+friction
  else:normal_board+=force;friction_board+=friction
 gravity=np.array([0,0,-mass*9.81]);a=normal_board-normal_hand+gravity;b=a+friction_board-friction_hand
 results.append(dict(sim_s=r['sim_s'],part_total_vertical_on_knife_N=[float(part_vectors[part][2]) for part in part_vectors],normal_hand_N=normal_hand.tolist(),friction_hand_N=friction_hand.tolist(),normal_board_N=normal_board.tolist(),friction_board_N=friction_board.tolist(),matrix_only_residual_N=float(np.linalg.norm(a)),matrix_plus_friction_residual_N=float(np.linalg.norm(b))))
recent=results[-min(100,len(results)):];report=dict(samples=results,last_window_mean={key:np.mean([x[key] for x in recent],axis=0).tolist() for key in results[-1] if key!='sim_s'},part_order=['palm','thumb','index','middle','ring','pinky'],scope='Diagnostic alternatives assume force-on-sensor convention. Equilibrium residuals indicate consistency, not proof of force API semantics; no controller or physics changes.')
(P/(n.name+'_contact_vector_analysis.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report['last_window_mean'],indent=2))
