import json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,PALM_OFFSET
m=Model();base=json.loads((R.parent/'grip-a-contact-establishment-2026-11-21/endpoint_baseline.json').read_text());route=json.loads((R/'supported_surface_route_complete.json').read_text());screen=json.loads((R/'route_supported_force_equilibrium.json').read_text())['fixed_knife'];K=np.array(screen[0]['knife_pose']);p=route['baseline'];rr=np.array(p['hand_rotation_in_knife']);tt=np.array(p['hand_root_in_knife_m']);arm,pe,re=m.hand.kin.solve(K[:3,3]+K[:3,:3]@(tt+rr@PALM_OFFSET),K[:3,:3]@rr,base['arm_rad']);assert pe<.0002 and re<.002
cmd0=np.r_[arm,np.array(base['command_target'])[7:]];geo0=np.r_[arm,base['joint_rad']];commands=[cmd0.tolist()];geometries=[geo0.tolist()];fractions=[0.]
for p,s in zip(route['rows'],screen):
 assert s['feasible'] and s['ik_position_error_m']<.0002 and s['ik_rotation_error_rad']<.002
 commands.append(s['arm_rad']+s['hand_command']);geometries.append(s['arm_rad']+p['joint_rad']);fractions.append(p['fraction'])
spec=dict(base,tag='surface_transfer_10',arm_rad=arm.tolist(),knife_pose_xyzw=np.r_[K[:3,3],Rotation.from_matrix(K[:3,:3]).as_quat()].tolist(),hand_command=cmd0[7:].tolist(),command_target=cmd0.tolist(),route_commands=commands,route_geometries=geometries,route_fractions=fractions,route_duration_s=15.,max_s=19.,geometry_gate_pass=True,scope='Restored successful pinch at a raised staging pose, then model-guided surface transfer. Diagnostic only; not full visual pickup.',natural_hold_contract=json.loads((R/'route_supported_load_06.json').read_text())['natural_hold_contract'])
(R/'surface_transfer_10.json').write_text(json.dumps(spec,indent=2));print('Ready',len(commands),'nodes')
