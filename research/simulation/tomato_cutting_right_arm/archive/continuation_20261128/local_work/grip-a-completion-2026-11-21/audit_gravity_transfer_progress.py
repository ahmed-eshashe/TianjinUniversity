import json,numpy as np
from scipy.spatial.transform import Rotation,Slerp
from cooked_model import Model,R
m=Model();route=json.loads((R/'supported_surface_route_complete.json').read_text());nodes=[route['baseline']]+route['rows'];fs=np.array([0]+[x['fraction'] for x in route['rows']]);rs=Rotation.from_matrix([n['hand_rotation_in_knife'] for n in nodes]);sr=Slerp(fs,rs);hc=(m.handle[0].min(0)+m.handle[0].max(0))/2

def mat(p):
 T=np.eye(4);T[:3,3]=p[:3];T[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();return T
out=[]
for tag in ['gravity_wrist_clear_transfer_13','gravity_retained_preload_14']:
 d=json.loads((R/tag/'result.json').read_text());last=d['last'];sample=d['samples'][-1];f=sample['fraction'];i=min(len(fs)-2,np.searchsorted(fs,f,side='right')-1);u=(f-fs[i])/(fs[i+1]-fs[i]);rr=sr(f).as_matrix();tt=(1-u)*np.array(nodes[i]['hand_root_in_knife_m'])+u*np.array(nodes[i+1]['hand_root_in_knife_m']);H=mat(last['hand_pose']);K=mat(last['knife_pose']);actual=np.linalg.inv(K)@H;initial=json.loads((R/'surface_transfer_10.json').read_text());jn=json.loads((R.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on/joint_names.json').read_text());q=np.array(last['q'])[jn['actor_indices']][7:];a=m.audit(actual[:3,:3],actual[:3,3],q);desired_handle_in_hand=rr.T@(hc-tt);actual_handle_in_hand=actual[:3,:3].T@(hc-actual[:3,3]);row=dict(tag=tag,fraction=f,relative_tracking_error_m=float(np.linalg.norm(desired_handle_in_hand-actual_handle_in_hand)),palm_gap_m=a['right_rh_hand_base_link']['handle']['distance_m'],actual_hand_root_in_knife=actual[:3,3].tolist(),desired_hand_root_in_knife=tt.tolist());out.append(row)
(R/'gravity_transfer_progress_audit.json').write_text(json.dumps(out,indent=2));print(out)
