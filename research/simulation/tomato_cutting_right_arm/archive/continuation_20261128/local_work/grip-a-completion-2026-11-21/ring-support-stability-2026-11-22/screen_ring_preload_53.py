"""Bounded extra ring target-preload screen; no simulator or physics edit."""
import json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,W,convex_distance,overlap_radius
m=Model();run=R/'closer_ring_margin_52';d=json.loads((run/'bridge_result.json').read_text());s=d['last'];ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];q=np.array(s['q'])[ids[7:]];T=np.linalg.inv(s['relative_tool']);rr=T[:3,:3];tt=T[:3,3];kr=Rotation.from_quat(s['knife_pose'][3:]).as_matrix();kp=np.array(s['knife_pose'][:3]);board=json.loads((W/'scene_config.json').read_text())['board_world_bounds'][1][2];old=d['plan']['minimum_target_q']-.005;new=old-.003;lim=m.hand.kin.limits['right_rh_ring_mcp_pitch'];rows=[]
# Inspect the entire remaining virtual target range as well as actual-to-target motion; handle contact is intended.
for x in np.linspace(q[4],new,25):
 qq=q.copy();qq[4]=x;world=m.world(rr,tt,qq);moving={n:vs for n,vs in world.items() if 'ring' in n};blade=min(convex_distance(v,h)['distance_m'] for vs in moving.values() for v in vs for h in m.blade);bad=[]
 for n,vs in moving.items():
  for other,ovs in world.items():
   if 'ring' in other or other=='right_rh_hand_base_link':continue
   ov=max(overlap_radius(a,b) for a in vs for b in ovs)
   if ov>1e-6:bad.append(dict(a=n,b=other,overlap_m=ov))
 zgap=min(float((v@kr.T+kp)[:,2].min()-board) for vs in moving.values() for v in vs);rows.append(dict(q=float(x),blade_gap_m=blade,board_gap_m=zgap,cross_digit_intersections=bad,passed=bool(blade>.002 and zgap>.003 and not bad and lim[0]<x<lim[1])))
p=dict(scope='Isolated ring position-preload calibration, not a physical joint-limit change. Virtual target geometry allows intended handle contact; native force and motion guards remain authoritative.',additional_opening_preload_rad=.003,previous_contact_relative_target_lower_offset_rad=.025,new_contact_relative_target_lower_offset_rad=.028,previous_virtual_target_floor_rad=old,new_virtual_target_floor_rad=new,unchanged_physical_joint_limits_rad=lim.tolist(),additional_static_drive_torque_at_fixed_actual_q_Nm=.009,unchanged_physical_finger_effort_cap_Nm=.3,samples=rows,passed=all(x['passed'] for x in rows),no_native_execution=True);(R/'ring_preload_screen_53.json').write_text(json.dumps(p,indent=2));print(p['passed'],old,new,min(x['blade_gap_m'] for x in rows))
