import json,numpy as np
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,PALM_OFFSET
from wrench_model import build,CAPS,STIFF
m=Model();route=json.loads((R/'supported_surface_route_complete.json').read_text());staging=json.loads((R/'board_staging_low_candidates.json').read_text())[0];K=np.array(staging['knife_pose']);base=json.loads((R.parent/'grip-a-contact-establishment-2026-11-21/endpoint_baseline.json').read_text());seed=np.array(staging['checks'][0]['arm']);z=(m.blade[0]@K[:3,:3].T)[:,2];point=m.blade[0][np.argmin(z)];normal=K[:3,:3].T@np.array([0,0,1]);u=np.cross(normal,np.eye(3)[np.argmin(abs(normal))]);u/=np.linalg.norm(u);v=np.cross(normal,u);boardA=np.array([np.r_[f,np.cross(point-m.com,f)] for a in np.arange(8)*np.pi/4 for f in [normal+.3*(np.cos(a)*u+np.sin(a)*v)]]).T;limits=np.array([m.hand.kin.limits[n] for n in ['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']]])
rows=[]
for p in route['rows']:
 p=dict(p,cutting_pose=K.tolist());b=build(m,p,threshold=.0005);A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];A=np.c_[A,boardA];T=np.c_[T,np.zeros((6,8))];ng=G.shape[0];G=np.block([[G,np.zeros((ng,8))],[np.zeros((1,G.shape[1])),np.ones((1,8))]]);P=np.c_[P,np.zeros(6)];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));minforces=np.array([0,.6,.6,.6,0,0]);boardrow=G[-1:];sol=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-P@G,-boardrow],b_ub=np.r_[hi,-lo,[20]*(ng+1),-minforces,-.2],bounds=(0,None),method='highs');r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);arm,pe,re=m.hand.kin.solve(K[:3,3]+K[:3,:3]@(t+r@PALM_OFFSET),K[:3,:3]@r,seed);seed=arm;row=dict(fraction=p['fraction'],feasible=bool(sol.success),arm_rad=arm.tolist(),ik_position_error_m=pe,ik_rotation_error_rad=re)
 if sol.success:row.update(hand_command=(q+T@sol.x/STIFF).tolist(),normal_forces=(P@G@sol.x).tolist(),board_force_N=float(G[-1]@sol.x))
 rows.append(row)
report=dict(scope='Offline board-supported equilibrium including a conservative 0.3 board friction cone; actual scene physics unchanged.',knife_pose=K.tolist(),support_point_local_m=point.tolist(),staging=staging,rows=rows)
(R/'board_low_transfer_plan.json').write_text(json.dumps(report,indent=2));print([(round(r['fraction'],2),r['feasible'],round(r['ik_position_error_m'],5)) for r in rows])
