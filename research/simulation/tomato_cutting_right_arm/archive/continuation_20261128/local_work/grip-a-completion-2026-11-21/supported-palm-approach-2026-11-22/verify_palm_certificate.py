"""Independent high-precision support check plus explicit extremising rotation and sampling."""
import json,numpy as np,mpmath as mp
from scipy.spatial.transform import Rotation
from cooked_model import Model,R,convex_distance
from pxr import UsdPhysics,UsdGeom
m=Model();d=json.loads((R/'palm_reachability_certificate.json').read_text());run=R.parent/'ring-support-stability-2026-11-22/closer_ring_repeat_54';ref=json.loads((run/'transfer_reference.json').read_text());A=np.array(ref['hand_from_knife']);gp=np.array(ref['fixed_grip_point_in_knife']);g=A[:3,:3]@gp+A[:3,3];palm=np.concatenate(m.shapes['right_rh_hand_base_link']);handle=np.concatenate(m.handle);vs=(handle-gp)@A[:3,:3].T;n=np.array(d['separating_normal_in_hand']);n/=np.linalg.norm(n);theta=.261799;shift=.01
mp.mp.dps=60
M=lambda x:mp.mpf(str(float(x)))
nm=[M(x) for x in n];nm=[x/mp.sqrt(sum(v*v for v in nm)) for x in nm];gm=[M(x) for x in g];dot=lambda a,b:sum(x*y for x,y in zip(a,b));vals=[]
for v in vs:
 vm=[M(x) for x in v];length=mp.sqrt(dot(vm,vm));a=dot(nm,vm);ct=mp.cos(M(theta));st=mp.sin(M(theta));val=length if a>=length*ct else a*ct+mp.sqrt(max(mp.mpf('0'),length*length-a*a))*st;vals.append(val)
max_projection=dot(nm,gm)+max(vals)+M(shift);min_projection=min(dot(nm,[M(x) for x in p]) for p in palm);gap=min_projection-max_projection
# Explicitly attain the maximum projection with a legal rotation and translation.
i=int(np.argmax([float(x) for x in vals]));v=vs[i];ang=np.arccos(np.clip(n@v/np.linalg.norm(v),-1,1));axis=np.cross(v,n);axis/=np.linalg.norm(axis);D=Rotation.from_rotvec(axis*min(theta,ang)).as_matrix();B=np.eye(4);B[:3,:3]=D@A[:3,:3];B[:3,3]=g+shift*n-B[:3,:3]@gp;reach=handle@B[:3,:3].T+B[:3,3];achieved=float(max(reach@n));witness_gap=min(convex_distance(p,h@B[:3,:3].T+B[:3,3])['distance_m'] for p in m.shapes['right_rh_hand_base_link'] for h in m.handle)
# Independent random admissible motions; all projections must lie behind the certified support plane.
rng=np.random.default_rng(54);max_sample=-1e9
for _ in range(20000):
 axis=rng.normal(size=3);axis/=np.linalg.norm(axis);rot=Rotation.from_rotvec(axis*rng.uniform(0,theta)).as_matrix();delta=rng.normal(size=3);delta/=np.linalg.norm(delta);delta*=rng.uniform(0,shift);projection=max((vs@rot.T+g+delta)@n);max_sample=max(max_sample,float(projection))
q=np.array(json.loads((run/'bridge_result.json').read_text())['last']['q']);ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];palm_identity=np.allclose(m.hand.transforms(q[ids[7:]])['right_rh_hand_base_link'],np.eye(4));offsets=[]
for p in m.stage.Traverse():
 if not p.HasAPI(UsdPhysics.CollisionAPI):continue
 body=p
 while body and not body.HasAPI(UsdPhysics.RigidBodyAPI):body=body.GetParent()
 if body and (body.GetName()=='right_rh_hand_base_link' or str(p.GetPath()).endswith('/CollisionHandle')):
  offsets.append(dict(path=str(p.GetPath()),contact_offset=float(p.GetAttribute('physxCollision:contactOffset').Get()),rest_offset=float(p.GetAttribute('physxCollision:restOffset').Get())))
assert len(offsets)==2 and palm_identity;combined=sum(x['contact_offset'] for x in offsets);assert abs(float(gap)-d['certified_plane_gap_m'])<1e-12 and abs(achieved-float(max_projection))<1e-10 and max_sample<=float(max_projection)+1e-12 and float(gap)>combined+1e-6
report=dict(passed=True,high_precision_plane_gap=str(gap),explicit_support_attainment_error=achieved-float(max_projection),sampled_legal_poses=20000,largest_sampled_projection=max_sample,analytic_projection_bound=float(max_projection),palm_body_transform_is_identity=palm_identity,collision_offsets=offsets,combined_contact_offsets=combined,gap_beyond_combined_contact_offsets=float(gap)-combined,rest_offsets_zero=all(x['rest_offset']==0 for x in offsets),usd_meters_per_unit_metadata=UsdGeom.GetStageMetersPerUnit(m.stage),units_note='All geometric coordinates, offsets and retention thresholds are compared in the same existing native/controller coordinate convention. No stage-units setting is changed.',extreme_allowed_hand_from_knife=B.tolist(),extreme_pose_grip_displacement=float(np.linalg.norm(B[:3,:3]@gp+B[:3,3]-g)),extreme_pose_rotation=float(Rotation.from_matrix(B[:3,:3]@A[:3,:3].T).magnitude()),extreme_pose_actual_palm_gap=witness_gap,extreme_pose_is_not_a_supported_motion_plan=True)
(R/'certificate_verification.json').write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k not in ['extreme_allowed_hand_from_knife','collision_offsets']})
