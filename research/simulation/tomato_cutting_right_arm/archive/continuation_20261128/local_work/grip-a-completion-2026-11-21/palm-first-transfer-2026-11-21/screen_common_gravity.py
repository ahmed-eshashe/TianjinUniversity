"""Screen wrist orientations, not gravity settings; the world gravity remains unchanged."""
import json,numpy as np
from scipy.optimize import linprog
from cooked_model import Model,R
from wrench_model import build,CAPS,STIFF
m=Model();route=json.loads((R/'palm_first_route_v3.json').read_text());states=[route['start']]+[n['candidate'] for n in route['nodes'] if n['geometry_gate']];models=[];names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[n] for n in names])
for p in states:
 b=build(m,p);A,T,G,P,q=[b[k] for k in ['A','T','G','P','q']];hi=np.minimum(CAPS,STIFF*(lim[:,1]-q));lo=np.maximum(-CAPS,STIFF*(lim[:,0]-q));cap=[8 if c['part'] in ['palm','thumb'] else 4 for c in b['contacts']];models.append(dict(A=A,T=T,G=G,P=P,q=q,ub=np.r_[T,-T,G,-P@G],bound=np.r_[hi,-lo,cap,-np.array([0,.5,.35,.35,.35,.35])]))
g0=np.array(states[0]['cutting_pose'])[:3,:3].T@np.array([0,0,-1.]);dirs=[g0];N=160
for i in range(N):
 z=1-2*(i+.5)/N;a=np.pi*(3-np.sqrt(5))*i;dirs.append(np.array([np.sqrt(1-z*z)*np.cos(a),np.sqrt(1-z*z)*np.sin(a),z]))
rows=[]
for k,d in enumerate(dirs):
 results=[];costs=[]
 for b in models:
  s=linprog(np.ones(b['A'].shape[1]),A_eq=b['A'],b_eq=-np.r_[d*m.mass*9.81,[0,0,0]],A_ub=b['ub'],b_ub=b['bound'],bounds=(0,None),method='highs');results.append(bool(s.success));costs.append(float(s.fun) if s.success else None)
 prefix=next((j for j,v in enumerate(results) if not v),len(results));rows.append(dict(gravity_in_knife_unit=d.tolist(),orientation_change_rad=float(np.arccos(np.clip(d@g0,-1,1))),feasible_nodes=results,continuous_prefix_nodes=prefix,total_feasible=sum(results),max_force_cost=max([c for c in costs if c is not None],default=None)))
 if k%40==0:print(k,'best_prefix',max(x['continuous_prefix_nodes'] for x in rows),'states',len(states),flush=True)
rows.sort(key=lambda x:(-x['continuous_prefix_nodes'],-x['total_feasible'],x['orientation_change_rad']));(R/'common_gravity_screen.json').write_text(json.dumps(dict(scope='Finite offline orientation screen. Unchanged world gravity, physics, actuator limits and native safety envelope. Not a path or native stability proof.',state_count=len(states),last_palm_gap_m=states[-1]['geometry']['right_rh_hand_base_link']['handle']['distance_m'],rows=rows),indent=2));print('BEST',rows[:3],flush=True)
