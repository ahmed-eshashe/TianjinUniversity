"""Offline endpoint search including arm clearance and opposed fingertip normals."""
from recruitment_screen import *
from scipy.optimize import least_squares
# Offline nominal knife roll, consistent with existing seating expectedK path.
source_node=json.loads((P/'lowercurl_full_path_preflight_v2.json').read_text())['samples'][-1];K=np.array(source_node['candidate']['cutting_pose']).copy()
# Nominal seating poses, not acquisition preload commands. Existing seating
# policy clips commands to min(1.45, nominal+0.1); physical limits unchanged.
names_hand=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+d+'_mcp_pitch' for d in ['index','middle','ring','pinky']]
caps=np.array([m.hand.kin.limits[n][1] for n in names_hand]);caps[1]=.315;caps[2:4]=1.43;caps[4:6]=np.minimum(caps[4:6],1.55)
inventory=json.loads((B/'pickup-placement-2026-11-22/full_cooked_geometry_audit/cooked_shapes.json').read_text());armshapes=[]
for item in inventory:
 if 'right_AR5_' not in item['body']:continue
 X=np.array(item['mesh_to_body'])
 for cv in item['convexes']:v=np.array(cv['vertices']);armshapes.append((item['body_path'],v@X[:3,:3].T+X[:3,3]))
parts=['thumb','index','middle','ring','pinky'];names=['right_rh_'+x+'_distal' for x in parts]
def part_shapes(w,part):return [v for n,vs in w.items() if 'right_rh_'+part+'_' in n for v in vs]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
lo=np.r_[m.hand.kin.lower,np.zeros(6)+1e-6];hi=np.r_[m.hand.kin.upper,caps-1e-6];lo[5]=max(lo[5],-.9);hi[5]=min(hi[5],.9);hi[1]=min(hi[1],1.9)
prior=source_node['candidate'];target_x=prior['hand_root_in_knife_m'][0];X=np.eye(4);X[:3,:3]=prior['hand_rotation_in_knife'];X[:3,3]=prior['hand_root_in_knife_m'];H=K@X;qa,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],prior['arm_q']);seeds=[]
for angle,yaw in [(0.,1.5),(-.12,1.3),(.12,1.3)]:
 Rseed=Rotation.from_rotvec([angle,0,0]).as_matrix()@X[:3,:3];Hs=K.copy();Hs[:3,:3]=K[:3,:3]@Rseed;Hs[:3,3]=(K@X)[:3,3];aa,_,_=m.hand.kin.solve(Hs[:3,3]+Hs[:3,:3]@np.array([0,0,.065]),Hs[:3,:3],qa);qh=np.array(prior['joint_rad']);qh[0]=yaw;seeds.append(np.r_[aa,qh])
results=[]
for idx,seed in enumerate(seeds):
 def unpack(x):
  poses=m.hand.kin.transforms(x[:7]);H=poses[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;return poses,rel,m.world(rel[:3,:3],rel[:3,3],x[7:])
 def fun(x):
  poses,rel,w=unpack(x);res=[1000*(signed(part_shapes(w,part))-.00005) for part in parts];res.append(1000*(signed(w['right_rh_hand_base_link'])-source_node['palm_gap_m']));res.append(1000*(rel[0,3]-target_x))
  for n,vs in w.items():
   bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for v in vs);res.append(1000*min(0.,bg-.0035));bl=min(convex_distance(v,b)['distance_m'] for v in vs for b in m.blade);res.append(1000*min(0.,bl-.0025))
   res.append(1000*min(0.,signed(vs)))
  for body,v in armshapes:
   if body not in poses:continue
   T=poses[body];res.append(1000*min(0.,float((v@T[:3,:3].T+T[:3,3])[:,2].min()-board)-.0035))
  normals=[]
  for part in parts[:2]:
   d=min((convex_distance(v,h) for v in part_shapes(w,part) for h in m.handle),key=lambda d:d['distance_m']);v=np.array(d['a_m'])-d['b_m'];normals.append(v/max(np.linalg.norm(v),1e-10))
  res.append(100*max(0.,float(normals[0]@normals[1])+.6));return np.r_[res,.0001*(x-seed)]
 fit=least_squares(fun,np.clip(seed,lo+1e-6,hi-1e-6),bounds=(lo,hi),diff_step=1e-4,max_nfev=120);poses,rel,w=unpack(fit.x);res=fun(fit.x);row=dict(seed=idx,arm_q=fit.x[:7].tolist(),joint_rad=fit.x[7:].tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),cutting_pose=K.tolist(),contact_errors_mm=res[:6].tolist(),residual_max=float(max(abs(res[:-13]))),partial_fit=bool(max(abs(res[:-13]))<.1),native_qualified=False);results.append(row);(P/'lowercurl_midpath_repair_v2.json').write_text(json.dumps(results,indent=2));print(idx,row['partial_fit'],row['contact_errors_mm'],row['residual_max'],flush=True)
