"""Alternative IK branches at identical knife/hand pose; no controller or physics changes."""
import json,numpy as np
from search_initial_pose import m,R,extract,collisions,overlap_radius
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
node=json.loads((R/'late_roll_family_315_endpoint_1.json').read_text())['nodes'][-1];c=node['candidate'];q=np.array(c['joint_rad']);K=np.array(c['cutting_pose']);hr=K[:3,:3]@np.array(c['hand_rotation_in_knife']);hp=K[:3,:3]@np.array(c['hand_root_in_knife_m'])+K[:3,3]+hr@np.array([0,0,.065]);seed=np.array(node['arm_q']);kin=m.hand.kin;lo=kin.lower.copy();hi=kin.upper.copy();lo[5]=max(lo[5],-.9);hi[5]=min(hi[5],.9);hi[1]=min(hi[1],1.9);seeds=[]
for j in [2,3,1]:
 for amount in [-.6,-.3,.3,.6]:
  s=seed.copy();s[j]+=amount;seeds.append(s)
rows=[]
for i,s in enumerate(seeds):
 def fun(a):
  p,r=kin.pose(a);return np.r_[p-hp,.15*Rotation.from_matrix(hr@r.T).as_rotvec(),.0002*(a-s)]
 sol=least_squares(fun,np.clip(s,lo+1e-8,hi-1e-8),bounds=(lo,hi),max_nfev=200,ftol=1e-10,xtol=1e-10,gtol=1e-10);a=sol.x;p,r=kin.pose(a);pe=np.linalg.norm(p-hp);re=np.linalg.norm(Rotation.from_matrix(hr@r.T).as_rotvec());passed=bool(pe<.0002 and re<.002);row=dict(seed_index=i,arm_q=a.tolist(),position_error_m=float(pe),rotation_error_rad=float(re),pose_passed=passed)
 if passed:
  geom,filtered=extract(m.stage,m.hand,a,q);hits=collisions([(n,v) for n,v,_ in geom if '/right_rh_' in n or '/right_AR5_' in n]);selfhits=[]
  if not hits:
   for j,(pa,va,_) in enumerate(geom):
    for pb,vb,_ in geom[j+1:]:
     if pa==pb or frozenset((pa,pb)) in filtered:continue
     if overlap_radius(va,vb)>1e-6:selfhits.append([pa,pb])
  row.update(environment_hits=hits,self_hits=selfhits,intersection_screen_passed=not hits and not selfhits)
 rows.append(row);print(i,row.get('intersection_screen_passed',False),pe,re,flush=True)
(R/'alternative_elbow_search.json').write_text(json.dumps(dict(scope='Static alternative arm branches only. No inter-branch motion or full clearance-margin certification.',candidate=c,cases=rows),indent=2))
