"""Offline supported-contact geometry proposal for a NEW, board-supported acquisition.
It cannot be executed from the existing lifted/reference-latched grip.
"""
import json,time,sys,numpy as np
family=int(sys.argv[1]);endpoint_index=int(sys.argv[2]);output_name=f"route_family_{family}_endpoint_{endpoint_index}_buffered.json"
from scipy.optimize import least_squares,linprog
from scipy.spatial.transform import Rotation,Slerp
from cooked_model import Model,R,W,convex_distance,overlap_radius
from wrench_model import build,CAPS,STIFF
m=Model();run=R.parent/'ring-support-stability-2026-11-22/closer_ring_repeat_54';s=json.loads((run/'bridge_result.json').read_text())['last'];ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];q0=np.array(s['q'])[ids[7:]];T0=np.linalg.inv(s['relative_tool']);r0=T0[:3,:3];t0=T0[:3,3];g=json.loads((R/f'qualified_family_{family}.json').read_text());target=g['candidate'];endpoint=g['cases'][endpoint_index]['pose'];r1=np.array(target['hand_rotation_in_knife']);t1=np.array(target['hand_root_in_knife_m']);q1=np.array(target['joint_rad']);board=json.loads((W/'scene_config.json').read_text())['board_world_bounds'][1][2];K0=np.eye(4);rest=next(x for x in reversed(json.loads((run/'trajectory.json').read_text())) if x['phase']=='settle');K0[:3,:3]=Rotation.from_quat(rest['knife_pose'][3:]).as_matrix();K0[:3,3]=rest['knife_pose'][:3];knifev=np.concatenate(m.handle+m.blade);K0[2,3]+=board-float((knifev@K0[:3,:3].T+K0[:3,3])[:,2].min());K1=np.array(endpoint['knife_world']);pivot=np.concatenate(m.handle).mean(0);pivotworld=K1[:3,:3]@pivot+K1[:3,3];K0[:3,3]=pivotworld-K0[:3,:3]@pivot;K0[2,3]+=board-float((knifev@K0[:3,:3].T+K0[:3,3])[:,2].min());knife_slerp=Slerp([0,1],Rotation.from_matrix([K0[:3,:3],K1[:3,:3]]));omega=Rotation.from_matrix(r1@r0.T).as_rotvec();names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];jn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[n] for n in jn]);x=np.r_[np.zeros(3),t0*100,q0];rows=[];seedarm=np.array(s['q'])[ids[:7]];starts=json.loads((R/'route_start_screen.json').read_text());known=next((x for x in starts if x.get('passed') and g['cases'][endpoint_index]['pose']['handle_xy']==json.loads((R/'qualified_family_270.json').read_text())['cases'][x['endpoint_index']]['pose']['handle_xy']),None);seedarm=np.array(known['arm_q']) if known else seedarm;started=time.time()
def signed(vs):
 ds=[(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle];d,v,h=min(ds,key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d
def decode(z):return Rotation.from_rotvec(z[:3]).as_matrix()@r0,z[3:6]/100,z[6:]
original=json.loads((R/f'route_family_{family}_endpoint_{endpoint_index}.json').read_text())
rows=[]
for node in original['nodes']:
 if not all(node.get(k,False) for k in ['geometry_gate','gravity_support_model_feasible','arm_corridor_passed','full_robot_intersection_screen_passed']):break
 rows.append(node)
if rows:
 last=rows[-1];prior=last['candidate'];x=np.r_[Rotation.from_matrix(np.array(prior['hand_rotation_in_knife'])@r0.T).as_rotvec(),np.array(prior['hand_root_in_knife_m'])*100,prior['joint_rad']];seedarm=np.array(last['arm_q'])
for fraction in np.linspace(0,1,21)[len(rows):]:
 K=K0.copy();K[:3,:3]=knife_slerp(fraction).as_matrix();K[:3,3]=pivotworld-K[:3,:3]@pivot;K[2,3]+=board-float((knifev@K[:3,:3].T+K[:3,3])[:,2].min());guide=np.r_[fraction*omega,100*(t0*(1-fraction)+t1*fraction),(1-fraction)*q0+fraction*q1];previous=x.copy()
 def fun(z):
  r,t,q=decode(z);world=m.world(r,t,q);res=[10000*(signed(world[n])-.00005) for n in names]
  res.extend(10000*min(0.,signed(vs)-.00002) for n,vs in world.items() if n not in names)
  res.extend(10000*max(0.,.0012-float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board)) for vs in world.values() for v in vs)
  res.extend(10000*max(0.,.002-min(convex_distance(v,h)['distance_m'] for v in vs for h in m.blade)) for vs in world.values())
  res.extend(2*(z[:6]-guide[:6]));res.extend(.05*(z[6:]-guide[6:]));res.extend(.01*(z-previous));return res
 lo=np.r_[guide[:3]-.12,guide[3:6]-.4,limits[:,0]+1e-5];hi=np.r_[guide[:3]+.12,guide[3:6]+.4,limits[:,1]-1e-5];sol=least_squares(fun,np.clip(x,lo+1e-7,hi-1e-7),bounds=(lo,hi),diff_step=1e-4,max_nfev=100,xtol=1e-9,ftol=1e-9,gtol=1e-9);x=sol.x;r,t,q=decode(x);a=m.audit(r,t,q);world=m.world(r,t,q);zmin=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for vs in world.values() for v in vs);dots=[];norms=[]
 for n in names:
  c=a[n]['handle'];norms.append((np.array(c['a_m'])-c['b_m'])/max(c['distance_m'],1e-12))
 valid=bool(all(.00001<a[n]['handle']['distance_m']<.0001 for n in names) and max(c['handle_overlap_radius_m'] for c in a.values())<1e-6 and min(c['blade_gap_m'] for c in a.values())>.002-1e-6 and zmin>.001-1e-6 and norms[0]@norms[1]<-.5);candidate=dict(hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist(),cutting_pose=K.tolist(),geometry=a);row=dict(fraction=float(fraction),geometry_gate=valid,palm_gap_m=a['right_rh_hand_base_link']['handle']['distance_m'],minimum_hand_board_gap_m=zmin,candidate=candidate)
 if valid:
  b=build(m,candidate);A,T,G,P,grav,qq=[b[k] for k in ['A','T','G','P','g','q']];hi_t=np.minimum(CAPS,STIFF*(limits[:,1]-qq));lo_t=np.maximum(-CAPS,STIFF*(limits[:,0]-qq));mins=np.array([.3 if row['palm_gap_m']<.00035 else 0,.3,.3,.3,.3,0]);lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[grav,[0,0,0]],A_ub=np.r_[T,-T,P@G,-P@G],b_ub=np.r_[hi_t,-lo_t,[4,8,4,4,4,4],-mins],bounds=(0,None),method='highs');row['gravity_support_model_feasible']=bool(lp.success);hr=K[:3,:3]@r;hp=K[:3,:3]@t+K[:3,3];seedarm,pe,re=m.hand.kin.solve(hp+hr@np.array([0,0,.065]),hr,seedarm);row.update(arm_q=seedarm.tolist(),ik_position_error_m=pe,ik_rotation_error_rad=re,arm_corridor_passed=bool(pe<.0002 and re<.002 and abs(seedarm[5])<=.9 and seedarm[1]<=1.9))
 if row.get('arm_corridor_passed'):
  from search_initial_pose import extract,collisions
  full,filtered=extract(m.stage,m.hand,seedarm,q);hits=collisions([(n,v) for n,v,_ in full if '/right_rh_' in n or '/right_AR5_' in n]);row['robot_environment_intersections']=hits
  row['full_robot_intersection_screen_passed']=not hits
 rows.append(row);(R/output_name).write_text(json.dumps(dict(scope='Offline new-acquisition candidate only. Start is a hypothetical board-supported counterpart of run54, not a native-acquired prelift grip. Does not reset or bypass run54 retention reference. No native execution or training.',nodes=rows,elapsed_wall_s=time.time()-started),indent=2));print('NODE',fraction,'geom',valid,'palm_mm',row['palm_gap_m']*1000,'board_mm',zmin*1000,'gravity',row.get('gravity_support_model_feasible'),'arm',row.get('arm_corridor_passed'),flush=True)
 if not valid or not row.get('gravity_support_model_feasible') or not row.get('arm_corridor_passed') or not row.get('full_robot_intersection_screen_passed'):break
