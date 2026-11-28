from recruitment_screen import *
from wrench_model import build,CAPS,STIFF
from scipy.optimize import linprog
c=json.loads((P/'wrapped_seating_endpoint_search.json').read_text())[4];K=np.array(c['cutting_pose']);caps=np.array([m.hand.kin.limits[n][1] for n in ['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+d+'_mcp_pitch' for d in ['index','middle','ring','pinky']]]);caps[1]=.315;caps[2:4]=np.minimum(1.45,np.array(c['joint_rad'])[2:4]+.1);b=build(m,c,threshold=.0001);A,T,G,PG,g,q=b['A'],b['T'],b['G'],b['P']@b['G'],b['g'],b['q'];normals={x['part']:x['normal'] for x in b['contacts']};opposition=float(np.array(normals.get('thumb',[0,0,0]))@normals.get('index',[0,0,0]));lo=np.maximum(-CAPS,STIFF*(np.zeros(6)-q));hi=np.minimum(CAPS,STIFF*(caps-q));lo[1:4]=np.maximum(lo[1:4],0.);lo[4]=max(lo[4],-.028*3);hi[4]=min(hi[4],0.);results=[]
for on_board in [True,False]:
 AA=A.copy();TT=T.copy();PP=PG.copy();br=None
 if on_board:
  verts=np.concatenate(m.handle+m.blade);world=verts@K[:3,:3].T+K[:3,3];low=np.flatnonzero(world[:,2]<=world[:,2].min()+1e-7);n=K[:3,:3].T@np.array([0,0,1.]);tx=K[:3,:3].T@np.array([1.,0,0]);ty=K[:3,:3].T@np.array([0,1.,0]);forces=[n+.6*(np.cos(a)*tx+np.sin(a)*ty) for a in np.arange(8)*np.pi/4];BB=np.array([np.r_[f,np.cross(verts[i]-m.com,f)] for i in low for f in forces]).T;nb=BB.shape[1];AA=np.c_[A,BB];TT=np.c_[T,np.zeros((6,nb))];PP=np.c_[PG,np.zeros((6,nb))];br=np.r_[np.zeros(A.shape[1]),np.ones(nb)]
 ub=np.r_[TT,-TT,PP,-PP];rhs=np.r_[hi,-lo,[4,8,4,4,4,4],-np.array([.3,.31,.31,.31,.31,.31])]
 if br is not None:ub=np.r_[ub,br[None],-br[None]];rhs=np.r_[rhs,4.,-.65]
 sol=linprog(np.ones(AA.shape[1]),A_eq=AA,b_eq=-np.r_[g,[0,0,0]],A_ub=ub,b_ub=rhs,bounds=(0,None),method='highs');r=dict(on_board=on_board,feasible=bool(sol.success),opposition=opposition,contacts=b['contacts'],message=sol.message)
 if sol.success:r.update(loads_N=(PP@sol.x).tolist(),torque_Nm=(TT@sol.x).tolist(),command=(q+TT@sol.x/STIFF).tolist(),board_normal_N=float(br@sol.x) if br is not None else 0.)
 results.append(r)
(P/'wrapped_endpoint_4_force_check.json').write_text(json.dumps(results,indent=2));print([(x['on_board'],x['feasible'],x['opposition']) for x in results])
