from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial.transform import Rotation as Rot,Slerp
from scipy.spatial import ConvexHull
from pxr import Usd,UsdGeom
R=Path(__file__).resolve().parent;S=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(S/'rl'),str(S/'scripts')]
from offline_grasp_audit import HandGeometry,collider_inventory,convex_distance,overlap_radius
from reach_kinematics import PALM_OFFSET
stage=Usd.Stage.Open('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/medium_original_handle_v01.usda');m=HandGeometry(stage);_,geo=collider_inventory(stage,m);vs={n:v[0][0][ConvexHull(v[0][0]).vertices] for n,v in geo.items()}
hv=np.array(UsdGeom.Mesh(stage.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionHandle')).GetPointsAttr().Get());bv=np.array(UsdGeom.Mesh(stage.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionBlade')).GetPointsAttr().Get())
prior=json.loads((R.parent/'grip-feasibility-review-2026-11-18/candidate_review.json').read_text());b=prior['candidates'][0];p=json.loads((R/'polished_candidate.json').read_text());r0=np.array(b['hand_rotation_in_knife']);r1=np.array(p['hand_rotation_in_knife']);t0=np.array(b['hand_root_in_knife_m']);t1=np.array(p['hand_root_in_knife_m']);q0=np.array(b['joint_rad']);q1=np.array(p['joint_rad']);slerp=Slerp([0,1],Rot.from_matrix([r0,r1]))
ep=R.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on';last=json.loads((ep/'result.json').read_text())['last'];jn=json.loads((ep/'joint_names.json').read_text());pose=np.array(last['knife_pose']);kr=Rot.from_quat(pose[3:]).as_matrix();armseed=np.array(last['q'])[jn['actor_indices']][:7];rows=[]
for f in np.linspace(0,1,21):
 r=slerp(f).as_matrix();t=(1-f)*t0+f*t1;q=(1-f)*q0+f*q1;links=m.transforms(q);overlaps=[];blade=[];gaps={};z=[]
 for n,v in vs.items():
  l=links[n];v=(v@l[:3,:3].T+l[:3,3])@r.T+t;ov=overlap_radius(v,hv)
  if ov>1e-6:overlaps.append({'body':n,'radius_m':ov})
  bo=overlap_radius(v,bv)
  if bo>1e-6:blade.append({'body':n,'radius_m':bo})
  if n.endswith('_distal') or 'hand_base' in n:gaps[n]=convex_distance(v,hv)['distance_m']
  z.append(float((v@kr.T+pose[:3])[:,2].min()))
 arm,pe,re=m.kin.solve(pose[:3]+kr@(t+r@PALM_OFFSET),kr@r,armseed);armseed=arm
 rows.append({'fraction':float(f),'handle_intersections':overlaps,'blade_intersections':blade,'contact_gaps_m':gaps,'board_plane_clearance_m':min(z),'arm_error_m':pe,'arm_error_rad':re})
report={'scope':'21-point diagnostic linear pose/joint interpolation with knife assumed stationary at saved lifted pose. Not an executable or continuously collision-free regrasp; no simulated object constraint applied.','rows':rows,'maximum_handle_intersection_radius_m':max((o['radius_m'] for row in rows for o in row['handle_intersections']),default=0),'maximum_blade_intersection_radius_m':max((o['radius_m'] for row in rows for o in row['blade_intersections']),default=0),'maximum_thumb_gap_m':max(row['contact_gaps_m']['right_rh_thumb_distal'] for row in rows),'minimum_board_plane_clearance_m':min(row['board_plane_clearance_m'] for row in rows)}
(R/'transition_screen.json').write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k!='rows'})
