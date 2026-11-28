# Isolated reach-only experiment; all original tick/motor/physics settings retained.
import sys as open_sys
open_sys.path.insert(0,'/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/palm-seating-transition-2026-11-22')
from cooked_model import Model as OpenModel
open_model=OpenModel();open_original_pre=pre_hand.copy();pre_hand=pre_hand.copy();pre_hand[4:6]=.1;row=dict(row);row['pre_hand_joint_rad']=pre_hand.tolist();open_original_tick=tick;open_checks=[]
(out/'open_finger_contract.json').write_text(json.dumps(dict(original_preshape_rad=open_original_pre.tolist(),experimental_preshape_rad=pre_hand.tolist(),changed_coordinates=['right_rh_ring_mcp_pitch','right_rh_pinky_mcp_pitch'],scope='Keep ring/little at original neutral0.1rad through reach and descent. Hold at handle; no closure because offline closure arc intersects board. Original arm route, motor and command slew limits, physics, scene and safety unchanged. No lift or training.'),indent=2))
def open_guarded_tick(qgoal,pressure=False):
 open_original_tick(qgoal,pressure)
 if step%control_stride==0:
  handq=np.array(last['q'])[hids];K=matrix(last['knife_pose']);H=matrix(last['hand_pose']);rel=np.linalg.inv(K)@H;world=open_model.world(rel[:3,:3],rel[:3,3],handq);z=float(c['board_world_bounds'][1][2]);gaps={name:min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-z) for v in vs) for name,vs in world.items() if 'right_rh_ring_' in name or 'right_rh_pinky_' in name};cmd=np.array(last['target_q'])[hids];v=np.array(last['knife_velocity']);check=dict(sim_s=step*dt,phase=phase,ring_little_command_rad=cmd[4:6].tolist(),ring_little_actual_rad=handq[4:6].tolist(),minimum_board_gap_m=min(gaps.values()),knife_velocity=last['knife_velocity']);open_checks.append(check)
  with (out/'open_approach_checks.jsonl').open('a') as f:f.write(json.dumps(check)+'\n')
  assert np.max(abs(cmd[4:6]-.1))<1e-6,'Ring/little closed before handle arrival'
  assert min(gaps.values())>0,'Open ring/little board clearance rejected'
  assert np.linalg.norm(v[:3])<=.2 and np.linalg.norm(v[3:])<=1.,'Existing continuation velocity limit exceeded'
  if step%(20*control_stride)==0:print('OPEN_REACH_PROGRESS',phase,step*dt,handq[4:6].tolist(),min(gaps.values()),flush=True)
tick=open_guarded_tick
