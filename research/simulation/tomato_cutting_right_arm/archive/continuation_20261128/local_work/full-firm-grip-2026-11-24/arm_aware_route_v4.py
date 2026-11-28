"""Offline endpoint search including arm clearance and opposed fingertip normals."""
from recruitment_screen import *
from scipy.optimize import least_squares
# Nominal seating poses, not acquisition preload commands. Existing seating
# policy clips commands to min(1.45, nominal+0.1); physical limits unchanged.
names_hand=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+d+'_mcp_pitch' for d in ['index','middle','ring','pinky']]
caps=np.array([m.hand.kin.limits[n][1] for n in names_hand]);caps[1]=.315;caps[2:4]=1.43
inventory=json.loads((B/'pickup-placement-2026-11-22/full_cooked_geometry_audit/cooked_shapes.json').read_text());armshapes=[]
for item in inventory:
 if 'right_AR5_' not in item['body']:continue
 X=np.array(item['mesh_to_body'])
 for cv in item['convexes']:v=np.array(cv['vertices']);armshapes.append((item['body_path'],v@X[:3,:3].T+X[:3,3]))
parts=['thumb','index','middle','ring','pinky'];names=['right_rh_'+x+'_distal' for x in parts]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
lo=np.r_[m.hand.kin.lower,np.zeros(6)+1e-6];hi=np.r_[m.hand.kin.upper,caps-1e-6];lo[5]=max(lo[5],-.9);hi[5]=min(hi[5],.9);hi[1]=min(hi[1],1.9)
row=json.loads((P/'arm_aware_route_v3.json').read_text())[-2];seed=np.r_[row['arm_q'],row['joint_rad']];results=[];start=row['goal_palm_gap_m']
for idx,goal in enumerate(np.r_[np.arange(start-.00005,0.,-.00005),.00005]):
 def unpack(x):
  poses=m.hand.kin.transforms(x[:7]);H=poses[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;return poses,rel,m.world(rel[:3,:3],rel[:3,3],x[7:])
 def fun(x):
  poses,rel,w=unpack(x);res=[10000*(signed(w[n])-.00005) for n in names];res.append(1000*(signed(w['right_rh_hand_base_link'])-goal))
  for n,vs in w.items():
   bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for v in vs);res.append(10000*min(0.,bg-.0035));bl=min(convex_distance(v,b)['distance_m'] for v in vs for b in m.blade);res.append(10000*min(0.,bl-.0025))
   if n not in names+['right_rh_hand_base_link']:res.append(10000*min(0.,signed(vs)-.00002))
  for body,v in armshapes:
   if body not in poses:continue
   T=poses[body];res.append(10000*min(0.,float((v@T[:3,:3].T+T[:3,3])[:,2].min()-board)-.0035))
  normals=[]
  for n in names[:2]:
   d=min((convex_distance(v,h) for v in w[n] for h in m.handle),key=lambda d:d['distance_m']);v=np.array(d['a_m'])-d['b_m'];normals.append(v/max(np.linalg.norm(v),1e-10))
  res.append(100*max(0.,float(normals[0]@normals[1])+.6));return np.r_[res,.0001*(x-seed)]
 fit=least_squares(fun,np.clip(seed,lo+1e-6,hi-1e-6),bounds=(lo,hi),diff_step=1e-4,max_nfev=160);poses,rel,w=unpack(fit.x);res=fun(fit.x);row=dict(seed=idx,goal_palm_gap_m=float(goal),arm_q=fit.x[:7].tolist(),joint_rad=fit.x[7:].tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),cutting_pose=K.tolist(),contact_errors_mm=res[:6].tolist(),residual_max=float(max(abs(res[:-13]))),partial_fit=False,native_qualified=False);aa=m.audit(rel[:3,:3],rel[:3,3],fit.x[7:]);gaps=[aa[n]['handle']['distance_m'] for n in names];pg=aa['right_rh_hand_base_link']['handle']['distance_m'];bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for vs in w.values() for v in vs);armbg=min(float((v@poses[body][:3,:3].T+poses[body][:3,3])[:,2].min()-board) for body,v in armshapes if body in poses);bl=min(a['blade_gap_m'] for a in aa.values());nn=[(np.array(aa[n]['handle']['a_m'])-aa[n]['handle']['b_m'])/max(aa[n]['handle']['distance_m'],1e-10) for n in names[:2]];opp=float(nn[0]@nn[1]);ov=max(a['handle_overlap_radius_m'] for a in aa.values());row.update(partial_fit=bool(min(gaps)>1e-6 and max(gaps)<.0001 and abs(pg-goal)<.0001 and min(bg,armbg)>.003 and bl>.002 and opp<-.5 and ov<1e-6),palm_gap_m=pg,board_gap_m=min(bg,armbg),blade_gap_m=bl,opposition=opp,handle_overlap_m=ov,contact_gaps_m=gaps);results.append(row);(P/'arm_aware_route_v4.json').write_text(json.dumps(results,indent=2));print(idx,row['partial_fit'],row['contact_errors_mm'],row['residual_max'],flush=True)

 # stop rather than carry a failed geometric fit forward
 if not row['partial_fit']:break
 seed=fit.x.copy()
