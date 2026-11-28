from contact_control import *
from scipy.spatial.transform import Rotation
n=P/'native_hybrid_prefix_01';names=json.loads((n/'joint_names.json').read_text());states={'start':json.loads((n/'palm_measured_start.json').read_text()),'end':json.loads((n/'palm_result.json').read_text())['last']};result={}
for label,s in states.items():
 K=matrix(s['knife_pose']);H=matrix(s['hand_pose']);rel=np.linalg.inv(K)@H;q=np.array(s['q'])[names['actor_indices'][7:]];links=m.hand.transforms(q);rows=[]
 for name in m.shapes:
  actual=matrix(s['body_poses'][s['body_names'].index(name)]);predicted=H@links[name];A=np.linalg.inv(K)@actual;vs=[v@A[:3,:3].T+A[:3,3] for v in m.shapes[name]];closest=min((convex_distance(v,h) for v in vs for h in m.handle),key=lambda x:x['distance_m']);rows.append(dict(body=name,position_model_error_m=float(np.linalg.norm(actual[:3,3]-predicted[:3,3])),rotation_model_error_rad=float(Rotation.from_matrix(actual[:3,:3]@predicted[:3,:3].T).magnitude()),actual_handle_gap_m=closest['distance_m'],actual_handle_overlap_m=max(overlap_radius(v,h) for v in vs for h in m.handle)))
 mimic={f:float(s['q'][names['all'].index('right_rh_'+f+'_dip')]-.89*q[j+2]) for j,f in enumerate(['index','middle','ring','pinky'])};result[label]=dict(body_geometry=rows,mimic_errors_rad=mimic,contacts=s['contacts']);print(label,'ring',[x for x in rows if 'ring' in x['body']],'mimic',mimic,flush=True)
(P/'native_geometry_audit.json').write_text(json.dumps(result,indent=2))
