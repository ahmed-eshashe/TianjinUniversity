"""Multistart IK with unchanged guard corridor as offline solver constraints."""
import sys,json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from search_initial_pose import m,R,extract,collisions,overlap_radius
file=R/sys.argv[1];data=json.loads(file.read_text());assert data['complete'];c=data['candidate'];rr=np.array(c['hand_rotation_in_knife']);tt=np.array(c['hand_root_in_knife_m']);q=np.array(c['joint_rad']);kin=m.hand.kin;lo=kin.lower.copy();hi=kin.upper.copy();lo[5]=max(lo[5],-.9);hi[5]=min(hi[5],.9);hi[1]=min(hi[1],1.9);rng=np.random.default_rng(2226);rows=[];survivors=[]
for i,row in enumerate(data['fixed_wrist_clear_cases']):
 K=np.array(row['knife_world']);hr=K[:3,:3]@rr;hp=K[:3,:3]@tt+K[:3,3]+hr@np.array([0,0,.065]);best=None
 def fun(a):
  p,r=kin.pose(a);return np.r_[p-hp,.15*Rotation.from_matrix(hr@r.T).as_rotvec()]
 seeds=[row['arm_q'],(lo+hi)/2]+[rng.uniform(lo,hi) for _ in range(3)]
 for seed in seeds:
  sol=least_squares(fun,np.clip(seed,lo+1e-8,hi-1e-8),bounds=(lo,hi),max_nfev=160,ftol=1e-10,xtol=1e-10,gtol=1e-10);p,r=kin.pose(sol.x);pe=float(np.linalg.norm(p-hp));re=float(np.linalg.norm(Rotation.from_matrix(hr@r.T).as_rotvec()));score=pe+.15*re
  if best is None or score<best['score']:best=dict(score=score,position_error_m=pe,rotation_error_rad=re,arm_q=sol.x.tolist())
  if pe<.0002 and re<.002:
   full,filtered=extract(m.stage,m.hand,sol.x,q);hits=collisions([(n,a) for n,a,_ in full if '/right_rh_' in n or '/right_AR5_' in n]);selfhits=[]
   if not hits:
    for j,(pa,a,_) in enumerate(full):
     for pb,b,_ in full[j+1:]:
      if pa==pb or frozenset((pa,pb)) in filtered:continue
      if overlap_radius(a,b)>1e-6:selfhits.append([pa,pb])
   knife=[a@K[:3,:3].T+K[:3,3] for a in m.handle+m.blade];khits=[n for n,a,_ in full if '/right_rh_' not in n and max(overlap_radius(a,h) for h in knife)>1e-6] if not hits and not selfhits else []
   best.update(environment_hits=hits,self_hits=selfhits,knife_nonhand_hits=khits)
   if not hits and not selfhits and not khits:survivors.append(dict(row,**{k:v for k,v in best.items() if k not in row},arm_q=sol.x.tolist()));break
 rows.append(dict(input_index=i,best=best));print(i+1,'/',len(data['fixed_wrist_clear_cases']),'best',best['position_error_m'],best['rotation_error_rad'],'survivors',len(survivors),flush=True)
 (R/(file.stem+'_multistart.json')).write_text(json.dumps(dict(source=file.name,scope='Offline multistart IK and intersection screening, not path or dynamic qualification.',candidate=c,results=rows,survivors=survivors,complete=False),indent=2))
d=json.loads((R/(file.stem+'_multistart.json')).read_text());d['complete']=True;(R/(file.stem+'_multistart.json')).write_text(json.dumps(d,indent=2))
