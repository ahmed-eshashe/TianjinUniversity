"""Conservative endpoint margins and gravity feasibility; not native validation."""
import json,numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull
from search_initial_pose import m,R,W,extract,meshes,collisions,convex_distance,overlap_radius
from wrench_model import build,CAPS,STIFF
route=json.loads((R/'route_family_315_endpoint_1_buffered.json').read_text());nodes=[n for n in route['nodes'] if n.get('full_robot_intersection_screen_passed')];q=np.array(nodes[0]['candidate']['joint_rad']);names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[n] for n in names]);out=[]
# Capsule-free exact convex-to-triangle distances via a convex-hull support LP:
# distance to the entire convex hull of each environment mesh is a conservative lower bound.
# Board/counter may be nonconvex: a positive lower bound is safe, zero is inconclusive.
env={k:np.unique(tri.reshape(-1,3),axis=0) for k,(tri,_,_) in meshes.items()};env={k:v[ConvexHull(v).vertices] for k,v in env.items()}
for i,node in enumerate(nodes):
 c=node['candidate'];q=np.array(c['joint_rad']);K=np.array(c['cutting_pose']);row=dict(knife_world=K.tolist(),arm_q=node['arm_q'],fraction=node['fraction']);geom,filtered=extract(m.stage,m.hand,row['arm_q'],q);gaps=[]
 for name,v,_ in geom:
  if '/right_rh_' not in name and '/right_AR5_' not in name:continue
  for label,e in env.items():
   # AABB gap is already a valid conservative Euclidean lower bound.
   lo=np.maximum(v.min(0)-e.max(0),e.min(0)-v.max(0));lb=np.linalg.norm(np.maximum(lo,0))
   if lb>.02:continue
   dd=convex_distance(v,e)['distance_m'];gaps.append(dict(body=name,environment=label,gap_m=dd))
 mingap=min((x['gap_m'] for x in gaps),default=.02);b=build(m,dict(c,cutting_pose=K.tolist()));A,T,G,P,g,qq=[b[k] for k in ['A','T','G','P','g','q']];hi=np.minimum(CAPS,STIFF*(lim[:,1]-qq));lo=np.maximum(-CAPS,STIFF*(lim[:,0]-qq));caps=np.array([4.,8.,4.,4.,4.,4.]);mins=np.array([.3 if node['palm_gap_m']<.00035 else 0.,.3,.3,.3,.3,0.]);sol=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,P@G,-P@G],b_ub=np.r_[hi,-lo,caps,-mins],bounds=(0,None),method='highs');force=dict(feasible=bool(sol.success))
 if sol.success:force.update(part_normal_N=(P@G@sol.x).tolist(),joint_torque_Nm=(T@sol.x).tolist(),hand_command=(q+T@sol.x/STIFF).tolist(),equilibrium_residual=float(np.max(abs(A@sol.x+np.r_[g,[0,0,0]]))))
 # Exact sampled target retains fixed contact geometry; knife has board contact but may require finger torque to prevent tipping.
 kv=np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3];bottom=kv[kv[:,2]<kv[:,2].min()+.0002];com=K[:3,:3]@m.com+K[:3,3];support=linprog(np.zeros(len(bottom)),A_eq=np.r_[bottom[:,:2].T,np.ones((1,len(bottom)))],b_eq=np.r_[com[:2],1],bounds=(0,None),method='highs');self_hits=[]
 for j,(pa,va,_) in enumerate(geom):
  for pb,vb,_ in geom[j+1:]:
   if pa==pb or frozenset((pa,pb)) in filtered:continue
   if overlap_radius(va,vb)>1e-6:self_hits.append([pa,pb])
 r=dict(index=i,self_intersections=self_hits,pose=row,minimum_environment_convex_hull_gap_m=mingap,near_environment_gaps=gaps,gravity=force,unheld_static_support_polygon_contains_com=bool(support.success),lowest_knife_world_z_m=float(kv[:,2].min()),endpoint_margin_and_gravity_passed=bool(mingap>.001 and sol.success and not self_hits));out.append(r);print(i,'margin_mm',mingap*1000,'gravity',sol.success,'unheld-rest',support.success,flush=True);(R/'route_prefix_clearance_audit.json').write_text(json.dumps(dict(scope='Offline static geometry/force screening. Convex environment hull distances are conservative lower bounds. Not a physical grip or acquisition path.',candidate=c,cases=out,complete=False),indent=2))
d=json.loads((R/'route_prefix_clearance_audit.json').read_text());d['complete']=True;(R/'route_prefix_clearance_audit.json').write_text(json.dumps(d,indent=2))
