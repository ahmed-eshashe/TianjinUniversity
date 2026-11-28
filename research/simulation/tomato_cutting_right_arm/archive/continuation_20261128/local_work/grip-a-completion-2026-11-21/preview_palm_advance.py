import json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,PALM_OFFSET
m=Model();spec=json.loads((R/'contact_directed_seating_22.json').read_text());q=np.array(spec['arm_rad']);pos,rot=m.hand.kin.pose(q);root=pos-rot@PALM_OFFSET;Krot=Rotation.from_quat(spec['knife_pose_xyzw'][3:]).as_matrix();direction=np.array(json.loads((R/'contact_motion_preview.json').read_text())['palm_direction_knife']);rows=[]
for distance in np.linspace(0,.035,15):
 target=root-Krot@direction*distance;qq,pe,re=m.hand.kin.solve(target+rot@PALM_OFFSET,rot,q);rows.append(dict(distance_m=float(distance),arm_rad=qq.tolist(),position_error_m=pe,rotation_error_rad=re));q=qq
out=dict(scope='Offline reach screening for moving palm toward held handle; no contact/physics success claim.',direction_world=(Krot@direction).tolist(),rows=rows,reachable=all(x['position_error_m']<.0002 and x['rotation_error_rad']<.002 for x in rows));(R/'palm_advance_reach_preview.json').write_text(json.dumps(out,indent=2));print('reachable',out['reachable'],'max errors',max(x['position_error_m'] for x in rows),max(x['rotation_error_rad'] for x in rows))
