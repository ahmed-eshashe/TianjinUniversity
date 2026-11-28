"""Re-evaluate selected target using actual FK rather than ideal requested hand pose."""
import json,numpy as np
from scipy.optimize import linprog
from cooked_model import R
from search_initial_pose import m,extract,collisions,overlap_radius
from wrench_model import build,CAPS,STIFF
p=json.loads((R/'qualified_family_315.json').read_text());row=p['cases'][1];c=p['candidate'];q=np.array(c['joint_rad']);K=np.array(row['pose']['knife_world']);H=m.hand.kin.transforms(row['pose']['arm_q'])[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;c=dict(c,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),cutting_pose=K.tolist());b=build(m,c);a=b['audit'];A,T,G,P,g,qq=[b[k] for k in ['A','T','G','P','g','q']];names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[n] for n in names]);hi=np.minimum(CAPS,STIFF*(lim[:,1]-qq));lo=np.maximum(-CAPS,STIFF*(lim[:,0]-qq));normal_caps=[4,8,4,4,4,4];U=np.r_[T,-T,P@G,-P@G];bounds=np.r_[hi,-lo,normal_caps,[-.3,-.3,-.3,-.3,-.3,0]];lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=U,b_ub=bounds,bounds=(0,None),method='highs')
# Maximize shared support margin within the same limits (diagnostic endpoint reserve).
M=np.r_[np.c_[T,np.zeros(6)],np.c_[-T,np.zeros(6)],np.c_[P@G,np.zeros(6)],np.c_[-(P@G)[:5],np.ones(5)]];bb=np.r_[hi,-lo,normal_caps,np.zeros(5)];margin=linprog(np.r_[np.zeros(A.shape[1]),-1.],A_eq=np.c_[A,np.zeros(6)],b_eq=-np.r_[g,[0,0,0]],A_ub=M,b_ub=bb,bounds=[(0,None)]*A.shape[1]+[(0,None)],method='highs');full,filtered=extract(m.stage,m.hand,row['pose']['arm_q'],q);hits=collisions([(n,v) for n,v,_ in full if '/right_rh_' in n or '/right_AR5_' in n]);selfhits=[]
for i,(pa,va,_) in enumerate(full):
 for pb,vb,_ in full[i+1:]:
  if pa==pb or frozenset((pa,pb)) in filtered:continue
  if overlap_radius(va,vb)>1e-6:selfhits.append([pa,pb])
contacts={x['part']:x['gap_m'] for x in b['contacts']};out=dict(scope='Actual FK endpoint geometry/static wrench validation only, not measured forces or a native acquisition.',family_deg=315,endpoint_index=1,candidate=c,pose=row['pose'],contact_gaps_m=contacts,minimum_hand_blade_gap_m=min(x['blade_gap_m'] for x in a.values()),maximum_handle_overlap_m=max(x['handle_overlap_radius_m'] for x in a.values()),minimum_right_robot_environment_gap_lower_bound_m=row['minimum_environment_convex_hull_gap_m'],environment_intersections=hits,self_intersections=selfhits,gravity_feasible=bool(lp.success),maximum_common_part_support_N=float(margin.x[-1]) if margin.success else None,passed=bool(lp.success and not hits and not selfhits and all(.00001<contacts.get(n,1)<.0001 for n in ['palm','thumb','index','middle','ring'])))
if lp.success:out['static_part_normal_N']=(P@G@lp.x).tolist()
(R/'selected_endpoint_verification.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k not in ['candidate','pose']})
