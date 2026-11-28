"""Existing board's frictionless normal reaction added to offline equilibrium only."""
import numpy as np
from scipy.optimize import linprog
from wrench_model import build,CAPS,STIFF

def solve(m,c):
 b=build(m,c);A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];K=np.array(c['cutting_pose']);verts=np.concatenate(m.handle+m.blade);wv=verts@K[:3,:3].T+K[:3,3];ids=np.flatnonzero(wv[:,2]<=wv[:,2].min()+1e-7);config=__import__('json').loads(__import__('cooked_model').W.joinpath('scene_config.json').read_text());bounds=np.array(config['board_world_bounds']);assert abs(wv[:,2].min()-bounds[1,2])<1e-7
 ids=[i for i in ids if np.all(wv[i,:2]>=bounds[0,:2]+.001) and np.all(wv[i,:2]<=bounds[1,:2]-.001)]
 if not ids:return dict(feasible=False,reason='No exact low point inside board footprint')
 normal=K[:3,:3].T@np.array([0.,0.,1.]);B=np.array([np.r_[normal,np.cross(verts[i]-m.com,normal)] for i in ids]).T;nb=len(ids);nw=A.shape[1];AA=np.c_[A,B];TT=np.c_[T,np.zeros((6,nb))];PG=np.c_[P@G,np.zeros((6,nb))];br=np.r_[np.zeros(nw),np.ones(nb)];names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[n] for n in names]);hi=np.minimum(CAPS,STIFF*(lim[:,1]-q));lo=np.maximum(-CAPS,STIFF*(lim[:,0]-q));palm=b['audit']['right_rh_hand_base_link']['handle']['distance_m'];mins=np.array([.3 if palm<.00035 else 0.,.3,.3,.3,.3,0]);lp=linprog(np.ones(nw+nb),A_eq=AA,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[TT,-TT,PG,-PG,br[None],-br[None]],b_ub=np.r_[hi,-lo,[4,8,4,4,4,4],-mins,4.,-.05],bounds=(0,None),method='highs');out=dict(feasible=bool(lp.success),scope='Offline static board-normal model only; zero board friction contribution; hand minima/torque caps unchanged. Board normal constrained to 0.05–4 N as conservative planning bounds, not simulator settings.',board_points_local=verts[ids].tolist(),board_points_world=wv[ids].tolist())
 if lp.success:out.update(board_normal_N=float(br@lp.x),part_normal_N=(PG@lp.x).tolist(),joint_torque_Nm=(TT@lp.x).tolist(),equilibrium_residual=float(max(abs(AA@lp.x+np.r_[g,[0,0,0]]))))
 return out
if __name__=='__main__':
 import json
 from cooked_model import Model,R
 m=Model();node=json.loads((R/'route_family_315_endpoint_1_buffered.json').read_text())['nodes'][-1];out=solve(m,node['candidate']);(R/'board_force_failure_recheck.json').write_text(json.dumps(out,indent=2));print(out)
