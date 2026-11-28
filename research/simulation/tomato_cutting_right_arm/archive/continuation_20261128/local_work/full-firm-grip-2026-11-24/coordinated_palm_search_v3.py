"""Offline contact fitting only. Not executable or native-qualified."""
from recruitment_screen import *
from scipy.optimize import least_squares
q=np.array(json.loads((P/'recruitment_preflight.json').read_text())['contact_hand_q']);q[4:]=q0[4:];R=rel[:3,:3].copy();t=rel[:3,3].copy();rows=[];parts=['thumb','index','middle','ring','pinky'];names=['right_rh_'+p+'_distal' for p in parts]
def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
saved=json.loads((P/'coordinated_palm_search_v2.json').read_text())[:-1];v=saved[-1];R=np.array(v['hand_rotation_in_knife']);t=np.array(v['hand_root_in_knife_m']);q=np.array(v['joint_rad']);rows=saved;start=v['goal_gap_m']
for goal in np.arange(start-.00025,-.00025,-.00025):
 goal=max(.00005,float(goal));R0=R.copy();t0=t.copy();previous=q.copy()
 def unpack(x):return Rotation.from_rotvec(x[6:9]*.01).as_matrix()@R0,t0+x[9:12]*.001,x[:6]
 def fun(x):
  r,tt,z=unpack(x);w=m.world(r,tt,z);res=[1000*(signed(w[n])-.00005) for n in names];res.append(1000*(signed(w['right_rh_hand_base_link'])-goal))
  for n,vs in w.items():
   bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for v in vs);res.append(1000*min(0.,bg-.0035))
   bl=min(convex_distance(v,b)['distance_m'] for v in vs for b in m.blade);res.append(1000*min(0.,bl-.0025))
   if n not in names+['right_rh_hand_base_link']:res.append(1000*min(0.,signed(vs)-.00002))
  return np.r_[res,.01*(z-previous),.01*x[6:9],.001*x[9:12]]
 x0=np.r_[q,np.zeros(6)];lo=np.r_[np.zeros(6)+1e-6,[-3]*3,[-4]*3];hi=np.r_[caps-1e-6,[3]*3,[4]*3];fit=least_squares(fun,np.clip(x0,lo+1e-6,hi-1e-6),bounds=(lo,hi),diff_step=1e-4,max_nfev=150);R,t,q=unpack(fit.x);w=m.world(R,t,q);a=m.audit(R,t,q);bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for vs in w.values() for v in vs);err=fun(fit.x)[:6];bl=min(x['blade_gap_m'] for x in a.values());ok=bool(max(abs(err))<.1 and bg>.003 and bl>.002)
 row=dict(goal_gap_m=goal,palm_gap_m=a['right_rh_hand_base_link']['handle']['distance_m'],contact_error_mm=err.tolist(),joint_rad=q.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist(),cutting_pose=K.tolist(),board_gap_m=bg,blade_gap_m=bl,partial_geometry_fit=ok,native_qualified=False,scope='Contact/board/blade fit only. Full robot, self collision, force and loaded path checks still required.');rows.append(row);(P/'coordinated_palm_search_v3.json').write_text(json.dumps(rows,indent=2));print(goal,ok,bg,bl,max(abs(err)),flush=True)
 if not ok or goal<=.00005:break
