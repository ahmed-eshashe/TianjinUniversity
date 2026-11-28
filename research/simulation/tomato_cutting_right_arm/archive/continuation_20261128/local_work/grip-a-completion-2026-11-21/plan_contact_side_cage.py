import json,time,numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as Rot
from scipy.optimize import least_squares
from cooked_model import Model,R,convex_distance,overlap_radius
m=Model();prior=json.loads((R.parent/'grip-feasibility-review-2026-11-18/candidate_review.json').read_text());base=prior['candidates'][0];r0=np.array(base['hand_rotation_in_knife']);t0=np.array(base['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);last=json.loads((R.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on/result.json').read_text())['last'];Krot=Rot.from_quat(last['knife_pose'][3:]).as_matrix();Kpos=np.array(last['knife_pose'][:3]);links=m.hand.transforms(q0);anchors=[]
for part in ['thumb','index']:
 c=max((c for c in last['contacts'] if c['part']==part),key=lambda c:c['force_N']);name='right_rh_'+part+'_distal';l=links[name];br=r0@l[:3,:3];bp=t0+r0@l[:3,3];pt=Krot.T@(np.array(c['point'])-Kpos);anchors.append((name,br.T@(pt-bp),pt))
hulls={n:(vs[0],ConvexHull(vs[0]).equations) for n,vs in m.shapes.items()};hv=m.handle[0];he=ConvexHull(hv).equations;bv=m.blade[0];be=ConvexHull(bv).equations;limits=np.deg2rad(prior['effective_limits_deg']);lo=np.r_[t0-.025,[-.8]*3,limits[:,0]+.001];hi=np.r_[t0+.025,[.8]*3,limits[:,1]-.001]
def state(x):
 rr=Rot.from_rotvec(x[3:6]).as_matrix()@r0;tt=x[:3];ll=m.hand.transforms(x[6:]);world={};gaps={};blade=[]
 for n,(v,eq) in hulls.items():
  l=ll[n];br=rr@l[:3,:3];bp=tt+rr@l[:3,3];vv=v@br.T+bp;world[n]=vv
  def gap(ov,oe):return max(float(((ov-bp)@br@eq[:,:3].T+eq[:,3]).min(0).max()),float((vv@oe[:,:3].T+oe[:,3]).min(0).max()))
  gaps[n]=gap(hv,he);blade.append(gap(bv,be))
 errors=[rr@(ll[n][:3,:3]@local+ll[n][:3,3])+tt-pt for n,local,pt in anchors];return rr,world,np.array(list(gaps.values())),np.array(blade),np.array(errors)
x0=np.r_[t0,np.zeros(3),q0];_,_,initial,_,_=state(x0);allowed=np.minimum(initial,.0001)-.000005;targets=['right_rh_'+f+'_distal' for f in ['middle','ring','pinky']];results=[];start=time.monotonic()
class Deadline(Exception):pass
for seed in [q0.copy(),np.r_[q0[:4],1.12,1.15],np.r_[q0[:4],1.,1.]]:
 x=np.clip(np.r_[t0,np.zeros(3),seed],lo+1e-7,hi-1e-7);best={'cost':float('inf'),'x':x}
 def fun(z):
  if time.monotonic()-start>180:raise Deadline()
  rr,w,g,b,e=state(z);ds=[convex_distance(w[n],hv) for n in targets];d=np.array([z['distance_m'] for z in ds]);nz=np.array([(np.array(z['a_m'])-np.array(z['b_m']))[2]/max(z['distance_m'],1e-7) for z in ds]);bz=np.array([z['b_m'][2] for z in ds]);palm=convex_distance(w['right_rh_hand_base_link'],hv)['distance_m'];res=np.r_[e.ravel()*5000,(d-.00015)*2500,np.maximum(nz-.2,0)*3,np.maximum(bz-.004,0)*2000,np.maximum(allowed-g,0)*7000,np.maximum(.002-b,0)*7000,(palm-.025)*100,(z[:3]-t0)*4,z[3:6]*.02,(z[6:]-q0)*.01];cost=float(res@res)
  if cost<best['cost']:best.update(cost=cost,x=z.copy())
  return res
 try:least_squares(fun,x,bounds=(lo,hi),max_nfev=200,diff_step=1e-4,ftol=1e-8,xtol=1e-8,gtol=1e-8)
 except Deadline:pass
 x=best['x'];rr,w,g,b,e=state(x);audit=m.audit(rr,x[:3],x[6:]);row=dict(objective=best['cost'],hand_rotation_in_knife=rr.tolist(),hand_root_in_knife_m=x[:3].tolist(),joint_rad=x[6:].tolist(),max_anchor_error_m=float(np.linalg.norm(e,axis=1).max()),geometry=audit,palm_gap_m=audit['right_rh_hand_base_link']['handle']['distance_m'],cutting_pose=np.block([[Krot,Kpos[:,None]],[np.array([[0,0,0,1]])]]).tolist());results.append(row);print('cage',row['objective'],row['max_anchor_error_m'],row['palm_gap_m'],{n:round(audit[n]['handle']['distance_m']*1000,3) for n in targets},flush=True)
 if time.monotonic()-start>180:break
(R/'contact_side_cage_candidates.json').write_text(json.dumps(results,indent=2))
