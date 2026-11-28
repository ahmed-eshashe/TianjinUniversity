from pathlib import Path
import sys,json,time,hashlib
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as Rot
from scipy.optimize import least_squares
from pxr import Usd,UsdGeom
R=Path(__file__).resolve().parent;S=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');sys.path[:0]=[str(S/'rl'),str(S/'scripts')]
from offline_grasp_audit import collider_inventory,convex_distance,overlap_radius,HandGeometry
freeze=json.loads((R.parent/'knife-pickup-recording-pilot-2026-11-18/freeze.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in freeze.items())
d=json.loads((R.parent/'grip-feasibility-review-2026-11-18/candidate_review.json').read_text());a=json.loads((R.parent/'grip-a-refinement-2026-11-21/polished_candidate.json').read_text())
stage=Usd.Stage.Open(str(W/'medium_original_handle_v01.usda'));m=HandGeometry(stage);inventory,geometry=collider_inventory(stage,m)
def hull(v):
 h=ConvexHull(v);return v[h.vertices],np.unique(np.round(h.equations,10),axis=0)
hulls={n:hull(vs[0][0]) for n,vs in geometry.items()};hv,he=hull(np.array(UsdGeom.Mesh(stage.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionHandle')).GetPointsAttr().Get()));bv,be=hull(np.array(UsdGeom.Mesh(stage.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionBlade')).GetPointsAttr().Get()))
r0=np.array(a['hand_rotation_in_knife']);t0=np.array(a['hand_root_in_knife_m']);q0=np.array(a['joint_rad']);x0=np.r_[t0,np.zeros(3),q0]
lim=np.deg2rad(d['effective_limits_deg']);lo=np.r_[t0-.025,[-.35]*3,lim[:,0]+.001];hi=np.r_[t0+.025,[.35]*3,lim[:,1]-.001]
targets=['right_rh_hand_base_link','right_rh_thumb_distal']+['right_rh_'+f+'_distal' for f in ['index','middle','ring','pinky']]
def state(x):
 r=Rot.from_rotvec(x[3:6]).as_matrix()@r0;t=x[:3];links=m.transforms(x[6:]);world={};gaps={};blade=[]
 for n,(v,eq) in hulls.items():
  l=links[n];br=r@l[:3,:3];bp=t+r@l[:3,3];vv=v@br.T+bp;world[n]=vv
  def gap(ov,oe):return max(float(((ov-bp)@br@eq[:,:3].T+eq[:,3]).min(0).max()),float((vv@oe[:,:3].T+oe[:,3]).min(0).max()))
  gaps[n]=gap(hv,he);blade.append(gap(bv,be))
 return r,world,gaps,np.array(blade)

# Continue from the measured successful pickup, preserving thumb/index witnesses.
rf=r0.copy();tf=t0.copy();qf=q0.copy();base=d['candidates'][0];r0=np.array(base['hand_rotation_in_knife']);t0=np.array(base['hand_root_in_knife_m']);q0=np.array(base['joint_rad']);x=np.r_[t0,np.zeros(3),q0]
ep=R.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on';last=json.loads((ep/'result.json').read_text())['last'];kp=np.array(last['knife_pose']);kr=Rot.from_quat(kp[3:]).as_matrix();links=m.transforms(q0);anchors=[]
for part in ['thumb','index']:
 c=max((c for c in last['contacts'] if c['part']==part),key=lambda c:c['force_N']);name='right_rh_'+part+'_distal';l=links[name];br=r0@l[:3,:3];bp=t0+r0@l[:3,3];pt=kr.T@(np.array(c['point'])-kp[:3]);anchors.append((name,br.T@(pt-bp),pt))
_,_,initial_g,_=state(x);allowed=np.minimum(np.array(list(initial_g.values())),.00005)-.0001
lo=np.r_[np.minimum(t0,tf)-.03,[-2.5]*3,lim[:,0]+.001];hi=np.r_[np.maximum(t0,tf)+.03,[2.5]*3,lim[:,1]-.001]
omega=Rot.from_matrix(rf@r0.T).as_rotvec();start=time.monotonic();rows=[];status='complete'
class Deadline(Exception):pass
for fraction in np.linspace(0,1,21)[1:]:
 prev=x.copy();goal=np.r_[(1-fraction)*t0+fraction*tf,fraction*omega,(1-fraction)*q0+fraction*qf]
 def evaluate(z):
  rr,world,g,b=state(z);ll=m.transforms(z[6:]);errors=[]
  for name,local,pt in anchors:
   l=ll[name];errors.append(rr@(l[:3,:3]@local+l[:3,3])+z[:3]-pt)
  return np.array(errors),g,b
 def residual(z):
  if time.monotonic()-start>180:raise Deadline()
  e,g,b=evaluate(z)
  return np.r_[e.ravel()*2000,np.maximum(allowed-np.array(list(g.values())),0)*6000,np.maximum(.002-b,0)*6000,(z[:3]-goal[:3])*60,(z[3:6]-goal[3:6])*.5,(z[6:]-goal[6:])*.08,(z-prev)*.01]
 try:sol=least_squares(residual,x,bounds=(lo,hi),max_nfev=40,diff_step=1e-4);x=sol.x
 except Deadline:status='wall budget reached';break
 e,g,b=evaluate(x);error=float(np.linalg.norm(e,axis=1).max());penetration_violation=float(np.max(allowed-np.array(list(g.values()))));row={'fraction':float(fraction),'x':x.tolist(),'anchor_error_m':error,'handle_gap_bound_violation_m':penetration_violation,'minimum_blade_gap_bound_m':float(b.min()),'target_translation_error_m':float(np.linalg.norm(x[:3]-goal[:3]))};rows.append(row)
 print('fraction',fraction,'anchor',error,'gap violation',penetration_violation,'target error',row['target_translation_error_m'],flush=True)
 if error>.0005 or penetration_violation>.0001 or b.min()<.0019:status='geometric constraints exceeded';break
 if row['target_translation_error_m']>.005:status='contact-preserving solution cannot follow target';break
out={'scope':'Offline bounded anchor-preserving path attempt. Knife stationary assumption only; no attachment or commanded trajectory in physics. Not a certified path.','status':status,'wall_s':time.monotonic()-start,'rows':rows,'training':False,'collection':False};(R/'anchor_path_attempt.json').write_text(json.dumps(out,indent=2));print(status)
