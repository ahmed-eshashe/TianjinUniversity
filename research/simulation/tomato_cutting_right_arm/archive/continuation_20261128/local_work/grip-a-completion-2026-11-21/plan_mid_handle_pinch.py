import json,time,numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as Rot
from scipy.optimize import least_squares
from cooked_model import Model,R,convex_distance,overlap_radius
m=Model();prior=json.loads((R.parent/'grip-feasibility-review-2026-11-18/candidate_review.json').read_text());base=prior['candidates'][0];r0=np.array(base['hand_rotation_in_knife']);q0=np.array(base['joint_rad']);rest=json.loads((R.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on/rest_pose_probe.json').read_text())['probe_reset'];K=np.eye(4);K[:3,:3]=Rot.from_quat(rest[3:]).as_matrix();K[:3,3]=rest[:3];hulls={n:(vs[0],ConvexHull(vs[0]).equations) for n,vs in m.shapes.items()};hv=m.handle[0];he=ConvexHull(hv).equations;bv=m.blade[0];be=ConvexHull(bv).equations;limits=np.deg2rad(prior['effective_limits_deg']);targets=['right_rh_'+f+'_distal' for f in ['thumb','index','middle']];results=[];start=time.monotonic()
class Deadline(Exception):pass
for shift in [.04,.03,.02]:
 t0=np.array(base['hand_root_in_knife_m'])+np.array([shift,0,0]);x0=np.r_[t0,np.zeros(3),q0];lo=np.r_[t0-.02,[-.4]*3,limits[:,0]+.001];hi=np.r_[t0+.02,[.4]*3,limits[:,1]-.001];best={'cost':float('inf'),'x':x0}
 def state(x):
  rr=Rot.from_rotvec(x[3:6]).as_matrix()@r0;tt=x[:3];ll=m.hand.transforms(x[6:]);world={};g=[];b=[];height=[]
  for n,(v,eq) in hulls.items():
   l=ll[n];br=rr@l[:3,:3];bp=tt+rr@l[:3,3];vv=v@br.T+bp;world[n]=vv
   def gap(ov,oe):return max(float(((ov-bp)@br@eq[:,:3].T+eq[:,3]).min(0).max()),float((vv@oe[:,:3].T+oe[:,3]).min(0).max()))
   g.append(gap(hv,he));b.append(gap(bv,be));height.append(float((vv@K[:3,:3].T+K[:3,3])[:,2].min()))
  ds=[convex_distance(world[n],hv) for n in targets];return rr,world,np.array(g),np.array(b),np.array(height),ds
 def fun(x):
  if time.monotonic()-start>180:raise Deadline()
  rr,w,g,b,height,ds=state(x);d=np.array([z['distance_m'] for z in ds]);normals=np.array([(np.array(z['a_m'])-np.array(z['b_m']))/max(z['distance_m'],1e-8) for z in ds]);opposed=np.array([normals[0]@normals[j] for j in [1,2]]);res=np.r_[(d-.00012)*2500,np.maximum(.00005-g,0)*6000,np.maximum(.002-b,0)*6000,np.maximum(.0015-height,0)*6000,np.maximum(opposed+.6,0)*2,(x[:3]-t0)*40,x[3:6]*.4,(x[6:]-q0)*.04];cost=float(res@res)
  if cost<best['cost']:best.update(cost=cost,x=x.copy())
  return res
 try:least_squares(fun,x0,bounds=(lo,hi),max_nfev=160,diff_step=1e-4,ftol=1e-8,xtol=1e-8,gtol=1e-8)
 except Deadline:pass
 x=best['x'];rr,w,g,b,height,ds=state(x);a=m.audit(rr,x[:3],x[6:]);row=dict(shift_m=shift,objective=best['cost'],hand_rotation_in_knife=rr.tolist(),hand_root_in_knife_m=x[:3].tolist(),joint_rad=x[6:].tolist(),geometry=a,min_board_clearance_m=float(height.min()),cutting_pose=K.tolist(),scope='Offline alternative initial pinch farther along the handle; not a tested pickup.');results.append(row);print('mid pinch',shift,best['cost'],height.min(),[d['distance_m'] for d in ds],flush=True)
 if time.monotonic()-start>180:break
(R/'mid_handle_pinch_candidates.json').write_text(json.dumps(results,indent=2))
