from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;B=P.parent/'grip-a-completion-2026-11-21';sys.path.insert(0,str(B/'palm-seating-transition-2026-11-22'))
from cooked_model import Model,convex_distance,overlap_radius,W
m=Model();N=B/'coordinated-contact-seating-2026-11-23/native_release_orientation_27';trajectory=json.loads((N/'trajectory.json').read_text());ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];config=json.loads((W/'scene_config.json').read_text());board=config['board_world_bounds'][1][2];preset=np.array(json.loads((N/'isolated_placement.json').read_text())['pre_hand_joint_rad'])
def matrix(p):
 a=np.eye(4);a[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();a[:3,3]=p[:3];return a
lastdesc=next(x for x in reversed(trajectory) if x['phase']=='descend');H=matrix(lastdesc['hand_pose']);K=matrix(lastdesc['knife_pose']);relative=np.linalg.inv(K)@H
results=[]
for angle in [.1,.3,.5,.7,.9,1.1,1.3,1.5]:
 q=preset.copy();q[4:6]=angle;world=m.world(relative[:3,:3],relative[:3,3],q);per={}
 for digit in ['ring','pinky']:
  shapes=[v for n,vs in world.items() if 'right_rh_'+digit+'_' in n for v in vs];per[digit]=dict(board_gap_m=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for v in shapes),blade_gap_m=min(convex_distance(v,b)['distance_m'] for v in shapes for b in m.blade),handle_overlap_m=max(overlap_radius(v,h) for v in shapes for h in m.handle))
 results.append(dict(angle_rad=angle,digits=per,passed=all(v['board_gap_m']>0 and v['blade_gap_m']>.002 and v['handle_overlap_m']<1e-6 for v in per.values())))
 print(angle,per,flush=True)
phases=[]
for phase in ['settle','approach','preshape_settle','descend','close','grip_balance']:
 rows=[x for x in trajectory if x['phase']==phase]
 if rows:
  phases.append(dict(phase=phase,start_s=rows[0]['sim_s'],end_s=rows[-1]['sim_s'],first_command_rad=np.array(rows[0]['target_q'])[ids[7:]].tolist(),last_command_rad=np.array(rows[-1]['target_q'])[ids[7:]].tolist()))
(P/'approach_audit.json').write_text(json.dumps(dict(preset_rad=preset.tolist(),phases=phases,endpoint_sweep=results,scope='Offline cooked finger hull screen at recorded descent endpoint. Not a native run or full-robot path qualification.'),indent=2))
files=[W/'actor_guarded_approach_v02.py',W/'sequence_tripod_preflight_v01.py',W/'medium_original_handle_v01.usda',W/'scene_config.json',B/'palm-seating-transition-2026-11-22/placement_hook_51.py'];(P/'baseline_hashes.json').write_text(json.dumps({str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},indent=2))
