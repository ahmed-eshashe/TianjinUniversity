from contact_control import *
from scipy.spatial.transform import Rotation
rows=json.loads((P/'margin_route_v4_nodes.json').read_text());print(type(rows),list(rows)[:2] if isinstance(rows,dict) else len(rows))
v=json.loads((P/'native_force_response_17/force_response_vectors.jsonl').read_text().splitlines()[0]);K=matrix(v['knife_pose']);points=[K[:3,:3].T@(np.array(c['point_m'])-K[:3,3]) for c in v['board_contacts'] if c['force_N']>1e-6];assert len(points)==2;edge=points[1]-points[0];edge/=np.linalg.norm(edge)
if isinstance(rows,dict):rows=rows['samples']
a=[]
for i,row in enumerate(rows):
 c=row.get('candidate',row);R=np.array(c['cutting_pose'])[:3,:3];e=R@edge;angle=float(np.arcsin(np.clip(e[2],-1,1)));a.append(dict(index=i,edge_tilt_deg=float(np.rad2deg(angle))))
(P/'blade_support_orientation_audit.json').write_text(json.dumps(dict(measured_edge_in_knife=edge.tolist(),scope='Orientation diagnostic only; measured contact span is not necessarily an exact supporting mesh edge for other poses.',samples=a),indent=2));print('tilt range',min(x['edge_tilt_deg'] for x in a),max(x['edge_tilt_deg'] for x in a))
