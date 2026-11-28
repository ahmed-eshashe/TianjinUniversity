"""Check whether sparse offline nodes can be directly interpolated without losing geometry."""
import json,numpy as np
from scipy.spatial.transform import Rotation,Slerp
from cooked_model import Model,R
m=Model();d=json.loads((R/'route_family_315_endpoint_1_buffered.json').read_text());nodes=[n for n in d['nodes'] if n.get('full_robot_intersection_screen_passed')];names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];kv=np.concatenate(m.handle+m.blade);rows=[];stop=False
for left,right in zip(nodes,nodes[1:]):
 a,b=left['candidate'],right['candidate'];rs=Slerp([0,1],Rotation.from_matrix([a['hand_rotation_in_knife'],b['hand_rotation_in_knife']]));ks=Slerp([0,1],Rotation.from_matrix([np.array(a['cutting_pose'])[:3,:3],np.array(b['cutting_pose'])[:3,:3]]))
 for f in [.25,.5,.75]:
  r=rs(f).as_matrix();t=(1-f)*np.array(a['hand_root_in_knife_m'])+f*np.array(b['hand_root_in_knife_m']);q=(1-f)*np.array(a['joint_rad'])+f*np.array(b['joint_rad']);K=(1-f)*np.array(a['cutting_pose'])+f*np.array(b['cutting_pose']);K[:3,:3]=ks(f).as_matrix();K[2,3]=-min((kv@K[:3,:3].T)[:,2]);audit=m.audit(r,t,q);world=m.world(r,t,q);gap=min((v@K[:3,:3].T+K[:3,3])[:,2].min() for vs in world.values() for v in vs);contacts={n:audit[n]['handle']['distance_m'] for n in names};overlaps={n:x['handle_overlap_radius_m'] for n,x in audit.items() if x['handle_overlap_radius_m']>1e-6};blade=min(x['blade_gap_m'] for x in audit.values());passed=bool(not overlaps and all(.00001<v<.0001 for v in contacts.values()) and blade>.002-1e-6 and gap>.001-1e-6);row=dict(left_fraction=left['fraction'],right_fraction=right['fraction'],segment_fraction=f,contact_gaps_m=contacts,overlaps_m=overlaps,blade_gap_m=blade,hand_board_gap_m=float(gap),passed=passed);rows.append(row);print(row,flush=True)
  if not passed:stop=True;break
 if stop:break
(R/'interpolation_audit.json').write_text(json.dumps(dict(scope='Sparse-node interpolation screen; rolled knife height recomputed geometrically on board. Not a native object motion or controller.',source_node_count=len(nodes),samples=rows,passed=all(x['passed'] for x in rows),complete_continuous_path_validated=False),indent=2))
