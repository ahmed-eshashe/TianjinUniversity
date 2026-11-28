"""Offline fixed-offset pickup candidates. No simulator or physics modifications."""
import json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,W,convex_distance,overlap_radius
m=Model();old=R.parent/'pickup-to-palm-connection-2026-11-21/pickup_ring_preload_48';state=json.loads((old/'balanced_before_lift.json').read_text());ids=json.loads((old/'joint_names.json').read_text())['actor_indices'];q0=np.array(state['q'])[ids[7:]];cfg=json.loads((old/'selected_execution_configuration.json').read_text());preq=np.array(cfg['hand_configuration']['pre_hand_joint_rad']);board=json.loads((W/'scene_config.json').read_text())['board_world_bounds'][1][2]
def mat(p):
 T=np.eye(4);T[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();T[:3,3]=p[:3];return T
K=mat(state['knife_pose']);H=mat(state['hand_pose']);T=np.linalg.inv(K)@H;rr=T[:3,:3];t0=T[:3,3];a=m.audit(rr,t0,q0);palm=a['right_rh_hand_base_link']['handle'];toward=np.array(palm['b_m'])-palm['a_m'];toward/=np.linalg.norm(toward);local=rr.T@toward;records=[]
# Fixed orientation and unchanged thumb yaw/ring/pinky targets; solve only joints already pressure controlled.
for mm in [0,1,2,4,6,8,12]:
 t=t0+toward*mm/1000
 def fun(z):
  q=q0.copy();q[1:4]=z;world=m.world(rr,t,q);res=[]
  for part in ['thumb','index','middle']:
   ds=[(convex_distance(v,h)['distance_m'],v,h) for v in world['right_rh_'+part+'_distal'] for h in m.handle];d,v,h=min(ds,key=lambda x:x[0]);signed=d-2*overlap_radius(v,h) if d<1e-8 else d;res.append((signed-.00005)*1000)
  return np.r_[res,.01*(z-q0[1:4])]
 sol=least_squares(fun,q0[1:4],bounds=([.015,.1,.1],[.315,1.45,1.45]),diff_step=1e-4,max_nfev=100,xtol=1e-9,ftol=1e-9,gtol=1e-9);q=q0.copy();q[1:4]=sol.x;closed=m.audit(rr,t,q);pg=m.audit(rr,t,preq);world=m.world(rr,t,preq);boardgap=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for vs in world.values() for v in vs);contacts={part:closed['right_rh_'+part+'_distal']['handle']['distance_m'] for part in ['thumb','index','middle']};row=dict(offset_mm=mm,local_translation_m=(local*mm/1000).tolist(),palm_gap_m=closed['right_rh_hand_base_link']['handle']['distance_m'],closed_q=q.tolist(),closed_contact_gaps_m=contacts,closed_blade_gap_m=min(v['blade_gap_m'] for v in closed.values()),closed_overlap_m=max(v['handle_overlap_radius_m'] for v in closed.values()),preshape_blade_gap_m=min(v['blade_gap_m'] for v in pg.values()),preshape_handle_overlap_m=max(v['handle_overlap_radius_m'] for v in pg.values()),preshape_minimum_board_gap_m=boardgap,hand_rotation_in_knife=rr.tolist(),hand_root_in_knife_m=t.tolist(),knife_pose=state['knife_pose']);row['contact_geometry_gate']=bool(max(contacts.values())<.0002 and row['closed_blade_gap_m']>.002 and row['closed_overlap_m']<1e-6 and row['preshape_blade_gap_m']>.002 and row['preshape_handle_overlap_m']<1e-6 and boardgap>.0015);records.append(row);(R/'placement_screen.json').write_text(json.dumps(dict(scope='Offline geometry screening at recorded on-board balanced pose; fitted joints are feasibility evidence only, not changed controller targets.',baseline_palm_gap_m=palm['distance_m'],candidates=records),indent=2));print(mm,row['contact_geometry_gate'],'palm',row['palm_gap_m'],'preOverlap',row['preshape_handle_overlap_m'],'board',boardgap,'blade',row['preshape_blade_gap_m'],flush=True)
