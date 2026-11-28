from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from pxr import Usd,UsdGeom
R=Path(__file__).resolve().parent;sys.path[:0]=['/home/omen/teamwork_projects/tomato_cutting_right_arm/rl','/home/omen/teamwork_projects/tomato_cutting_right_arm/scripts']
from plan_contact_seating import HandGeometry
from reach_kinematics import PALM_OFFSET
p=json.loads((R.parent/'grip-a-refinement-2026-11-21/polished_candidate.json').read_text());ep=json.loads((R/'endpoint.json').read_text());g=p['geometry']['right_rh_hand_base_link']['distance'];n=np.array(g['a_m'])-g['b_m'];n/=np.linalg.norm(n);roll=np.arctan2(n[1],n[2])+np.pi
s=Usd.Stage.Open('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52/medium_original_handle_v01.usda');m=HandGeometry(s);hv=np.array(UsdGeom.Mesh(s.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionHandle')).GetPointsAttr().Get());hc=(hv.min(0)+hv.max(0))/2;r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);trials=[]
for height in [.16,.22,.28]:
 for yaw in range(-180,180,30):
  kr=Rot.from_euler('z',yaw,degrees=True).as_matrix()@Rot.from_euler('x',roll).as_matrix();pos=np.array([-.10,-.78,height])-kr@hc;wr=kr@r;wt=pos+kr@t;q,pe,re=m.kin.solve(wt+wr@PALM_OFFSET,wr,ep['arm_rad']);trials.append((pe+.15*re,q,pe,re,kr,pos,yaw,height))
_,arm,pe,re,kr,pos,yaw,height=min(trials,key=lambda a:a[0]);e={'geometry_gate_pass':bool(pe<.0002 and re<.002),'arm_rad':arm.tolist(),'joint_rad':p['joint_rad'],'knife_pose_xyzw':np.r_[pos,Rot.from_matrix(kr).as_quat()].tolist(),'position_error_m':pe,'rotation_error_rad':re,'roll_deg':float(np.rad2deg(roll)),'yaw_deg':yaw,'handle_height_m':height,'palm_direction_world':(kr@n).tolist(),'scope':'Same relative grip, reoriented at reset so palm is below handle. No attachment or environmental support added. Endpoint-only diagnostic.'};(R/'endpoint_palm_support.json').write_text(json.dumps(e,indent=2));print(e)
