import json,numpy as np
from scipy.optimize import least_squares
from recruitment_planner import RecruitmentPlanner
from cooked_model import Model,R,convex_distance,overlap_radius
m=Model();d=json.loads((R/'pickup_ring_recruitment_47/bridge_result.json').read_text());state=d['last'];ids=json.loads((R/'pickup_ring_recruitment_47/joint_names.json').read_text())['actor_indices'];qa=np.array([state['q'][i] for i in ids]);q0=qa[7:].copy();q0=np.array(json.loads((R/'thumb_slide_preview_47.json').read_text())['rows'][-1]['joint_rad']);K=RecruitmentPlanner.matrix(state['knife_pose']);T=np.linalg.inv(K)@RecruitmentPlanner.matrix(state['hand_pose']);rr=T[:3,:3];tt=T[:3,3];names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];jn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[x] for x in jn])
def fun(q):
 w=m.world(rr,tt,q);res=[]
 for n in names:
  ds=[(convex_distance(a,b)['distance_m'],a,b) for a in w[n] for b in m.handle];dist,a,b=min(ds,key=lambda x:x[0]);signed=dist-2*overlap_radius(a,b) if dist<1e-8 else dist;res.append((signed-.00005)*1000)
 return np.r_[res,(q-q0)*.01]
s=least_squares(fun,q0,bounds=(lim[:,0]+1e-6,lim[:,1]-1e-6),diff_step=1e-4,max_nfev=100,ftol=1e-10,xtol=1e-10,gtol=1e-10);p=dict(hand_rotation_in_knife=rr.tolist(),hand_root_in_knife_m=tt.tolist(),joint_rad=s.x.tolist(),cutting_pose=K.tolist(),geometry=m.audit(rr,tt,s.x),scope='Offline normalized contact geometry based on successful actual pickup 45, plus geometrically planned thumb shift; native ring force was below gate. Not a native recruited-grip checkpoint.',normalization_delta_rad=(s.x-q0).tolist());(R/'thumb_shift_ring_reference_candidate.json').write_text(json.dumps(p,indent=2));print('deltas',p['normalization_delta_rad'],'palm',p['geometry']['right_rh_hand_base_link']['handle']['distance_m'])
