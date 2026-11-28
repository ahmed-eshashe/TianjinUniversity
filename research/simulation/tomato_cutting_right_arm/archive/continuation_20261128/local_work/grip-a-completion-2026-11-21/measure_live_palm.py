import sys,json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R
name=sys.argv[1];rows=(R/name/'diagnostic_progress.jsonl').read_text().splitlines();x=json.loads(rows[-1]);m=Model()
def matrix(p):
 T=np.eye(4);T[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();T[:3,3]=p[:3];return T
T=np.linalg.inv(matrix(x['knife_pose']))@matrix(x['hand_pose']);a=m.audit(T[:3,:3],T[:3,3],x['actual_q'][7:]);out=dict(sim_s=x['sim_s'],palm_gap_mm=1000*a['right_rh_hand_base_link']['handle']['distance_m'],rotation_deg=float(np.degrees(x['acquisition_rotation_rad'])),loaded_fingers=x['metrics']['loaded_fingers'],mean_loads=x['mean_loads'],geometry=a);(R/(name+'_live_geometry.json')).write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k!='geometry'})
