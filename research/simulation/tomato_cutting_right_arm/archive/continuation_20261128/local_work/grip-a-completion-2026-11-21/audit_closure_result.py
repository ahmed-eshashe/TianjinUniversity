"""Offline contact-geometry diagnostics; never labels an initialized grasp a pickup."""
import json,sys,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R
name=sys.argv[1];result=json.loads((R/name/'result.json').read_text());m=Model()
def matrix(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
rows=[]
samples=result['samples'];indices=sorted(set([0,len(samples)-1]+list(range(0,len(samples),20))))
for i in indices:
 x=samples[i];T=np.linalg.inv(matrix(x['knife_pose']))@matrix(x['hand_pose']);a=m.audit(T[:3,:3],T[:3,3],x['actual_q'][7:]);row=dict(sim_s=x['sim_s'],joint_rad=x['actual_q'][7:],command=x['command_target'][7:],palm_gap_m=a['right_rh_hand_base_link']['handle']['distance_m'] if 'right_rh_hand_base_link' in a else None,geometry=a);rows.append(row);print(x['sim_s'],{k:round(v['handle']['distance_m']*1000,2) for k,v in a.items()},flush=True)
(R/(name+'_geometry_diagnostics.json')).write_text(json.dumps(dict(scope='Sampled actual trajectory geometry only. Does not replace native contact checks or certify pickup.',rows=rows),indent=2))
