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
d=json.loads((R.parent/'grip-feasibility-review-2026-11-18/candidate_review.json').read_text());a=json.loads((R/'refined_candidate.json').read_text());a['knife_cutting_pose']=a['cutting_pose']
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
start=time.monotonic();best={'cost':float('inf'),'x':x0};count=0
class Deadline(Exception):pass
def fun(x):
 global count
 if time.monotonic()-start>120:raise Deadline()
 count+=1;r,world,g,b=state(x)
 residual=np.r_[[(convex_distance(world[n],hv)['distance_m']-.00015)*1000 for n in targets],np.maximum(.00005-np.array(list(g.values())),0)*5000,np.maximum(.002-b,0)*5000,(x[:3]-t0)*4,x[3:6]*.15,(x[6:]-q0)*.04]
 cost=float(residual@residual)
 if cost<best['cost']:best.update(cost=cost,x=x.copy())
 return residual
status='finished'
try:least_squares(fun,x0,bounds=(lo,hi),max_nfev=160,diff_step=1e-4,ftol=1e-8,xtol=1e-8,gtol=1e-8)
except Deadline:status='bounded 120-second exact-distance refinement'
x=best['x'];r,world,g,b=state(x);checks={}
for n,v in world.items():checks[n]={'distance':convex_distance(v,hv),'overlap_radius_m':overlap_radius(v,hv),'blade_distance':convex_distance(v,bv),'blade_overlap_radius_m':overlap_radius(v,bv)}
# Only cross-digit checks: adjacent links intentionally meet at their joints.
selfchecks=[]
for i,n in enumerate(world):
 for o in list(world)[i+1:]:
  pn=n.removeprefix('right_rh_').split('_')[0];po=o.removeprefix('right_rh_').split('_')[0]
  if pn==po or 'hand_base' in n or 'hand_base' in o:continue
  ov=overlap_radius(world[n],world[o])
  if ov>1e-6:selfchecks.append({'a':n,'b':o,'overlap_radius_m':ov})
result={'status':status,'wall_s':time.monotonic()-start,'evaluations':count,'objective':best['cost'],'hand_rotation_in_knife':r.tolist(),'hand_root_in_knife_m':x[:3].tolist(),'joint_rad':x[6:].tolist(),'geometry':checks,'cross_digit_intersections':selfchecks,'blade_separation_lower_bound_m':float(b.min()),'cutting_pose':a['knife_cutting_pose'],'source_candidate':'A','scope':'Offline candidate refinement. Not a simulated stable grip.','native_validation':False,'training':False,'collection':False}
(R/'polished_candidate.json').write_text(json.dumps(result,indent=2));(R/'frozen_hashes.json').write_text(json.dumps(freeze,indent=2));print(json.dumps({k:result[k] for k in ['status','wall_s','evaluations','objective','cross_digit_intersections']},indent=2));print({n:round(c['distance']['distance_m']*1000,3) for n,c in checks.items()})
