from contact_control import *
from scipy.spatial.transform import Rotation
from palm_planner import validate,refit
MAX_ROTATION=np.deg2rad(1.)
MAX_RATE=np.deg2rad(.5)
def oriented_target(c,measuredK,seed,previous=None,advance=True):
 expected=np.array(c['cutting_pose']);K=np.array(measuredK).copy();correction=np.zeros(3) if previous is None else np.array(previous).copy();error=Rotation.from_matrix(expected[:3,:3]@K[:3,:3].T).as_rotvec();increment=.5*.2*error if advance else np.zeros(3);length=np.linalg.norm(increment)
 if length>MAX_RATE*.2:increment*=MAX_RATE*.2/length
 total=Rotation.from_rotvec(increment)*Rotation.from_rotvec(correction);correction=total.as_rotvec();length=np.linalg.norm(correction)
 if length>MAX_ROTATION:correction*=MAX_ROTATION/length
 Q=Rotation.from_rotvec(correction).as_matrix();rel=np.eye(4);rel[:3,:3]=c['hand_rotation_in_knife'];rel[:3,3]=c['hand_root_in_knife_m'];H=expected@rel;pivot=K[:3,3].copy();H[:3,3]=pivot+Q@(H[:3,3]-pivot);H[:3,:3]=Q@H[:3,:3]
 grounding=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3])[:,2]);assert abs(grounding)<.0002;K[2,3]+=grounding;relative=np.linalg.inv(K)@H;fitted=refit(dict(c,cutting_pose=K.tolist(),hand_rotation_in_knife=relative[:3,:3].tolist(),hand_root_in_knife_m=relative[:3,3].tolist()));r=validate(fitted,seed);r.update(orientation_error_world_rad=error.tolist(),rotation_correction_world_rad=correction.tolist(),grounding_m=float(grounding),correction_limit_rad=float(MAX_ROTATION),correction_rate_limit_rad_s=float(MAX_RATE));return r
