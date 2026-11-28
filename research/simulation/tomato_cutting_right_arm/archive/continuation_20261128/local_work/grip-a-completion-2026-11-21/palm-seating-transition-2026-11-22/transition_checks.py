"""Read-only offline grasp checks. Does not launch Isaac Sim or modify scene settings."""
import json,numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import linprog
from search_initial_pose import m,R,W,extract,collisions,meshes,overlap_radius,convex_distance
from wrench_model import build,CAPS,STIFF
OLD=R.parent/'initial-palm-acquisition-2026-11-22'
env={k:np.unique(tri.reshape(-1,3),axis=0) for k,(tri,_,_) in meshes.items()};env={k:v[ConvexHull(v).vertices] for k,v in env.items()}
jn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[n] for n in jn]);board=np.array(json.loads((W/'scene_config.json').read_text())['board_world_bounds'])

def force_check(c):
 b=build(m,c);A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));palm=b['audit']['right_rh_hand_base_link']['handle']['distance_m'];mins=np.array([.3 if palm<.00035 else 0.,.3,.3,.3,.3,0]);lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,P@G,-P@G],b_ub=np.r_[hi,-lo,[4,8,4,4,4,4],-mins],bounds=(0,None),method='highs');out=dict(feasible=bool(lp.success),palm_gap_m=palm,contacts=b['contacts'])
 if lp.success:out.update(part_normal_N=(P@G@lp.x).tolist(),joint_torque_Nm=(T@lp.x).tolist())
 return out

def check_pose(c,seed,check_force=True):
 K=np.array(c['cutting_pose']);q=np.array(c['joint_rad']);hr=K[:3,:3]@np.array(c['hand_rotation_in_knife']);hp=K[:3,:3]@np.array(c['hand_root_in_knife_m'])+K[:3,3];arm,pe,re=m.hand.kin.solve(hp+hr@np.array([0,0,.065]),hr,seed);row=dict(arm_q=arm.tolist(),ik_position_error_m=pe,ik_rotation_error_rad=re,arm_corridor_passed=bool(pe<.0002 and re<.002 and abs(arm[5])<=.9 and arm[1]<=1.9),passed=False)
 if not row['arm_corridor_passed']:return row
 kv=np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3];low=kv[kv[:,2]<=kv[:,2].min()+1e-7];row['knife_board_contact_inside_footprint']=bool(abs(kv[:,2].min()-board[1,2])<1e-6 and np.all((low[:,:2]>=board[0,:2]+.001)&(low[:,:2]<=board[1,:2]-.001)))
 if not row['knife_board_contact_inside_footprint']:return row
 geom,filtered=extract(m.stage,m.hand,arm,q);right=[(n,v) for n,v,_ in geom if '/right_rh_' in n or '/right_AR5_' in n];hits=collisions(right);row['environment_intersections']=hits
 if hits:return row
 closest=[]
 for n,v in right:
  for label,e in env.items():
   lb=np.linalg.norm(np.maximum(np.maximum(v.min(0)-e.max(0),e.min(0)-v.max(0)),0))
   if lb>.02:continue
   distance=convex_distance(v,e)['distance_m'];closest.append(dict(body=n,environment=label,gap_m=distance))
 row['minimum_environment_clearance_m']=min((x['gap_m'] for x in closest),default=.02);row['closest_environment']=min(closest,key=lambda x:x['gap_m']) if closest else None
 if row['minimum_environment_clearance_m']<=.001:return row
 selfhits=[]
 for i,(pa,a,_) in enumerate(geom):
  for pb,b,_ in geom[i+1:]:
   if pa==pb or frozenset((pa,pb)) in filtered:continue
   if overlap_radius(a,b)>1e-6:selfhits.append([pa,pb])
 row['self_intersections']=selfhits
 if selfhits:return row
 knife=[v@K[:3,:3].T+K[:3,3] for v in m.handle+m.blade];khits=[n for n,v,_ in geom if n.rsplit('/',1)[-1] not in m.shapes and max(overlap_radius(v,h) for h in knife)>1e-6];row['knife_nonhand_intersections']=khits
 if khits:return row
 H=m.hand.kin.transforms(arm)[m.hand.kin.hand_path];actual=np.linalg.inv(K)@H;ac=dict(c,hand_rotation_in_knife=actual[:3,:3].tolist(),hand_root_in_knife_m=actual[:3,3].tolist());audit=m.audit(actual[:3,:3],actual[:3,3],q);required=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];row['actual_contact_gaps_m']={n:audit[n]['handle']['distance_m'] for n in required};row['actual_palm_gap_m']=audit['right_rh_hand_base_link']['handle']['distance_m'];row['actual_max_handle_overlap_m']=max(x['handle_overlap_radius_m'] for x in audit.values());row['actual_min_blade_gap_m']=min(x['blade_gap_m'] for x in audit.values());nn=[]
 for n in ['right_rh_thumb_distal','right_rh_index_distal']:
  d=audit[n]['handle'];nn.append((np.array(d['a_m'])-d['b_m'])/max(d['distance_m'],1e-12))
 row['thumb_index_opposition']=float(nn[0]@nn[1]);row['actual_hand_geometry_passed']=bool(row['thumb_index_opposition']<-.5 and all(.00001<x<.0001 for x in row['actual_contact_gaps_m'].values()) and row['actual_max_handle_overlap_m']<1e-6 and row['actual_min_blade_gap_m']>.002-1e-6)
 if not row['actual_hand_geometry_passed']:return row
 if check_force:row['force']=force_check(ac)
 row['passed']=bool(not check_force or row['force']['feasible']);return row
