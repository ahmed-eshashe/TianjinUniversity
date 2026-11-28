import json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,PALM_OFFSET
m=Model();route=json.loads((R/'supported_surface_route_complete.json').read_text());base=json.loads((R.parent/'grip-a-contact-establishment-2026-11-21/endpoint_baseline.json').read_text());screen=next(x for x in json.loads((R/'gravity_orientation_screen.json').read_text()) if x['roll_deg']==270);K=np.eye(4);K[:3,:3]=screen['knife_rotation'];hc=(m.handle[0].min(0)+m.handle[0].max(0))/2;pose0=route['baseline'];r0=np.array(pose0['hand_rotation_in_knife']);t0=np.array(pose0['hand_root_in_knife_m']);trials=[]
for x,y,z in [(-.1,-.7,.22),(-.04,-.65,.22),(-.1,-.65,.3),(-.04,-.6,.3),(.04,-.6,.25)]:
 K[:3,3]=np.array([x,y,z])-K[:3,:3]@hc
 for seed in [np.array(base['arm_rad']),np.array(base['arm_rad'])+np.array([0,0,0,0,0,0,2.5]),np.array(base['arm_rad'])+np.array([0,0,0,0,-2,0,0])]:
  arm,pe,re=m.hand.kin.solve(K[:3,3]+K[:3,:3]@(t0+r0@PALM_OFFSET),K[:3,:3]@r0,seed)
  if pe<.0002 and re<.002:trials.append(dict(K=K.copy(),arm=arm,pe=pe,re=re));break
 if trials:break
assert trials,'No initial reachable palm-assisted pose';K=trials[0]['K'];arm0=trials[0]['arm'];seed=arm0;commands=[np.r_[arm0,np.array(base['command_target'])[7:]].tolist()];geometries=[np.r_[arm0,base['joint_rad']].tolist()];fractions=[0.];checks=[]
for p,s in zip(route['rows'],screen['rows']):
 r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);arm,pe,re=m.hand.kin.solve(K[:3,3]+K[:3,:3]@(t+r@PALM_OFFSET),K[:3,:3]@r,seed);seed=arm;assert s['feasible'];commands.append(arm.tolist()+s['hand_command']);geometries.append(arm.tolist()+p['joint_rad']);fractions.append(p['fraction']);checks.append(dict(fraction=p['fraction'],pe=pe,re=re))
report=dict(knife_pose=K.tolist(),initial_arm=arm0.tolist(),checks=checks);(R/'gravity_transfer_reach.json').write_text(json.dumps(report,indent=2));assert all(x['pe']<.0002 and x['re']<.002 for x in checks),checks
spec=dict(base,tag='gravity_transfer_13',arm_rad=arm0.tolist(),knife_pose_xyzw=np.r_[K[:3,3],Rotation.from_matrix(K[:3,:3]).as_quat()].tolist(),hand_command=commands[0][7:],command_target=commands[0],route_commands=commands,route_geometries=geometries,route_fractions=fractions,route_duration_s=20.,max_s=24.,geometry_gate_pass=True,scope='Restored pinch rotated 270 degrees around knife axis; gravity-directed surface transfer. Diagnostic, not full visual pickup.',natural_hold_contract=json.loads((R/'route_supported_load_06.json').read_text())['natural_hold_contract'])
(R/'gravity_transfer_13.json').write_text(json.dumps(spec,indent=2));print('Ready gravity-directed transfer',K[:3,3],max(x['pe'] for x in checks))
