"""Discrete cooked-geometry and unchanged command-corridor checks; not native proof."""
import json,inspect,sys,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,W,convex_distance,overlap_radius
import offline_grasp_audit as audit
sys.path.insert(0,str(W));from motion_preflight import preflight
from reach_kinematics import PALM_OFFSET
m=Model();old=R.parent/'pickup-to-palm-connection-2026-11-21/pickup_ring_preload_48';rows=json.loads((R/'refined_placement_screen.json').read_text())['candidates'];eligible=[c for c in rows if c['contact_geometry_gate'] and c['preshape_minimum_board_gap_m']>.001 and c['closed_q'][1]<.30];candidate=min(eligible,key=lambda c:c['palm_gap_m']);thumb=next(x for x in json.loads((R/'thumb_preshape_screen_v2.json').read_text()) if x['yaw_delta_rad']==.05);candidate['closed_q']=thumb['closed_q'];candidate['pre_hand_joint_rad'][0]=thumb['closed_q'][0];candidate['thumb_preshape_yaw_delta_rad']=.05;K=np.eye(4);K[:3,:3]=Rotation.from_quat(candidate['knife_pose'][3:]).as_matrix();K[:3,3]=candidate['knife_pose'][:3];T=np.eye(4);T[:3,:3]=candidate['hand_rotation_in_knife'];T[:3,3]=candidate['hand_root_in_knife_m'];H=K@T;base=np.array(json.loads((old/'reach_adjustment.json').read_text())['selected']);offset=np.linalg.inv(base)@H;pre=H.copy();pre[2,3]+=.045;end=H.copy();end[2,3]+=.08;neutral=json.loads((W/'reports/neutral_start.json').read_text());seed=json.loads((old/'selected_execution_configuration.json').read_text())['hand_configuration']['q'];qpre,pe,re=m.hand.kin.solve(pre[:3,3]+pre[:3,:3]@PALM_OFFSET,pre[:3,:3],seed);corridor=preflight(m.hand.kin,neutral['arm_joint_rad'],qpre,pre,H,end);(R/'placement_motion_preflight_50.json').write_text(json.dumps(corridor,indent=2));assert corridor['accepted'];preq=np.array(candidate['pre_hand_joint_rad']);closed=np.array(candidate['closed_q']);board=json.loads((W/'scene_config.json').read_text())['board_world_bounds'][1][2]
source=inspect.getsource(audit.full_robot_self_check).replace("ROOT / 'docs/rl/phase3_physics.json'","W / 'scene_config.json'").replace("if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue", "if str(p.GetPath()).startswith('/dual_ar5_o6/MountedKnife'): continue\n        if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue").replace("v = np.array(UsdGeom.Mesh(p).GetPointsAttr().Get()); v = v @ matrix[:3, :3].T + matrix[:3, 3]\n        geometry.append((path, v, UsdPhysics.MeshCollisionAPI(p).GetApproximationAttr().Get()))", "for cv in cooked[str(p.GetPath())]['convexes']:\n            v=np.array(cv['vertices']);v=v@matrix[:3,:3].T+matrix[:3,3];geometry.append((path,v,'convexHull'))").replace('    overlaps = []; tested = 0','    return geometry,filtered\n    overlaps = []; tested = 0');ns=dict(vars(audit),W=W,cooked={c['path']:c for c in json.loads((R/'full_cooked_geometry_audit/cooked_shapes.json').read_text())});exec(source,ns);samples=[]
initialhand=np.array([.9455827496252832,.015,.1,.1,.1,.1]);nodes=[]
for u in np.linspace(0,1,25):nodes.append(('approach',float(u),np.array(neutral['arm_joint_rad'])*(1-u)+qpre*u,initialhand*(1-u)+preq*u))
seed=qpre
for u in np.linspace(0,1,25):
 X=pre*(1-u)+H*u;seed,e1,e2=m.hand.kin.solve(X[:3,3]+X[:3,:3]@PALM_OFFSET,X[:3,:3],seed);assert e1<.0003 and e2<.003;nodes.append(('descend',float(u),seed.copy(),preq.copy()))
# Ordered closure envelope: index contact, thumb opposition, then middle contact.
qs=[preq.copy()];qs.append(qs[-1].copy());qs[-1][2]=closed[2];qs.append(qs[-1].copy());qs[-1][1]=closed[1];qs.append(closed)
for phase,(a,b) in enumerate(zip(qs[:-1],qs[1:])):
 for u in np.linspace(0,1,13):nodes.append(('closure_'+str(phase),float(u),seed.copy(),a*(1-u)+b*u))
knife=[v@K[:3,:3].T+K[:3,3] for v in m.handle];blade=[v@K[:3,:3].T+K[:3,3] for v in m.blade]
for label,u,arm,hand in nodes:
 geom,filtered=ns['full_robot_self_check'](m.stage,m.hand,arm,hand);bad=[]
 for i,(pa,a,_) in enumerate(geom):
  for pb,b,_ in geom[i+1:]:
   if pa==pb or frozenset((pa,pb)) in filtered:continue
   if overlap_radius(a,b)>1e-6:bad.append([pa,pb])
 rh=[v for name,v,_ in geom if '/right_rh_' in name];right=[v for name,v,_ in geom if '/right_rh_' in name or '/right_AR5_' in name];boardgap=min(float(v[:,2].min()-board) for v in right);bladegap=min(convex_distance(v,b)['distance_m'] for v in rh for b in blade);handleoverlap=max(overlap_radius(v,h) for v in rh for h in knife);nonhand=[name for name,v,_ in geom if '/right_rh_' not in name and max(overlap_radius(v,h) for h in knife+blade)>1e-6];passed=not bad and not nonhand and boardgap>0 and bladegap>.002 and handleoverlap<1e-6;samples.append(dict(phase=label,u=u,passed=bool(passed),self_intersections=bad,knife_nonhand_intersections=nonhand,minimum_board_gap_m=boardgap,blade_gap_m=bladegap,handle_overlap_m=handleoverlap));print(label,u,passed,boardgap,bladegap,flush=True)
 if not passed:break
result=dict(scope='Discrete authored cooked hull samples, not continuous collision or force proof. Left side stays at baseline home. Contact margins and dynamics require native checks.',passed=bool(len(samples)==len(nodes) and all(x['passed'] for x in samples)),planned_samples=len(nodes),samples=samples,candidate=candidate,visual_hand_local_transform=offset.tolist(),pre_hand_joint_rad=preq.tolist(),baseline_physics_and_guards_unchanged=True);(R/'placement_route_audit_50.json').write_text(json.dumps(result,indent=2));print('GATE',result['passed'],candidate['angle_deg'],candidate['offset_mm'],flush=True)
