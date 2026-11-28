from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'palm-force-clearance-2026-11-22'))
from search import m,signed,validate,limits,names,convex_distance
N=P.parent/'ring-supported-handover-2026-11-22/native_handover_03'
def mat(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
def start_candidate(state,ids):
 K=mat(state['knife_pose']);H=mat(state['hand_pose']);rel=np.linalg.inv(K)@H;K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);return dict(cutting_pose=K.tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=np.array(state['q'])[ids[7:]].tolist())
def fit(c,ring,pinky,dz=0.):
 R=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);q=np.array(c['joint_rad']);q[4]=ring;q[5]=pinky;up=np.array(c['cutting_pose'])[:3,:3].T@np.array([0.,0.,1.])
 def unpack(x):return Rotation.from_rotvec(x[3:6]*.01).as_matrix()@R,t+(x[:3]-up*(up@x[:3]))*.001+up*dz,np.r_[x[6:],ring,pinky]
 def fun(x):
  rr,tt,qq=unpack(x);world=m.world(rr,tt,qq);res=[1000*(signed(world[n])-.00005) for n in names];res.extend(1000*min(0,signed(vs)-.00002) for n,vs in world.items() if n not in names);res.extend(1000*min(0,min(convex_distance(v,b)['distance_m'] for v in vs for b in m.blade)-.0023) for vs in world.values());return np.r_[res,.001*x[:6],.001*(qq[:4]-q[:4])]
 lo=np.r_[[-5]*3,[-5]*3,limits[:4,0]+1e-5];hi=np.r_[[5]*3,[5]*3,limits[:4,1]-1e-5]
 sol=least_squares(fun,np.r_[np.zeros(6),q[:4]],bounds=(lo,hi),diff_step=1e-4,max_nfev=75,ftol=1e-9,xtol=1e-9,gtol=1e-9);rr,tt,qq=unpack(sol.x);return dict(c,hand_rotation_in_knife=rr.tolist(),hand_root_in_knife_m=tt.tolist(),joint_rad=qq.tolist()),dict(cost=float(sol.cost),nfev=sol.nfev,wrist_translation_change_m=(tt-t).tolist(),wrist_rotation_change_rad=(sol.x[3:6]*.01).tolist())
if __name__=='__main__':
 state=json.loads((N/'orientation_result.json').read_text())['last'];ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];base=start_candidate(state,ids);rows=[]
 for rd,pd in [(68,80),(65,75)]:
  c,fitinfo=fit(base,np.deg2rad(rd),np.deg2rad(pd));r=validate(c,np.array(state['q'])[ids[:7]]);r.update(ring_deg=rd,pinky_deg=pd,fit=fitinfo);rows.append(r);(P/'level_candidates.json').write_text(json.dumps(rows,indent=2));print(rd,pd,r['passed'],r['audit'].get('actual_contact_gaps_m'),r['audit'].get('minimum_environment_clearance_m'),flush=True)
