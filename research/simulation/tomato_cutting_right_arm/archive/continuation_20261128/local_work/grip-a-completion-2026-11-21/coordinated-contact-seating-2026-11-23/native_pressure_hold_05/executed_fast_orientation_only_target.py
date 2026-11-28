"""Same bounded feedback geometry, single validated contact-root fit."""
from fast_extended_contact_target import *
from wrist_tracking_target import MAX_TRANSLATION,MAX_TRANSLATION_RATE

def tracked_target(c,measuredK,measuredH,seed,previous_rotation=None,previous_translation=None,advance=True):
 expected=np.array(c['cutting_pose']);K=np.array(measuredK).copy();rc=np.zeros(3) if previous_rotation is None else np.array(previous_rotation).copy();error=Rotation.from_matrix(expected[:3,:3]@K[:3,:3].T).as_rotvec();inc=.1*error if advance else np.zeros(3);length=np.linalg.norm(inc)
 if length>MAX_RATE*.2:inc*=MAX_RATE*.2/length
 rc=(Rotation.from_rotvec(inc)*Rotation.from_rotvec(rc)).as_rotvec();length=np.linalg.norm(rc)
 if length>MAX_ROTATION:rc*=MAX_ROTATION/length
 Q=Rotation.from_rotvec(rc).as_matrix();rel=np.eye(4);rel[:3,:3]=c['hand_rotation_in_knife'];rel[:3,3]=c['hand_root_in_knife_m'];H=expected@rel;pivot=K[:3,3].copy();H[:3,3]=pivot+Q@(H[:3,3]-pivot);H[:3,:3]=Q@H[:3,:3];werror=H[:3,3]-np.array(measuredH)[:3,3];tc=np.zeros(3) if previous_translation is None else np.array(previous_translation).copy();inc=.1*werror if advance else np.zeros(3);length=np.linalg.norm(inc)
 if length>MAX_TRANSLATION_RATE*.2:inc*=MAX_TRANSLATION_RATE*.2/length
 tc=np.zeros(3);length=np.linalg.norm(tc)
 if length>MAX_TRANSLATION:tc*=MAX_TRANSLATION/length
 H[:3,3]+=tc;grounding=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3])[:,2]);assert abs(grounding)<.0002;K[2,3]+=grounding;rel=np.linalg.inv(K)@H;fitted=dict(c,cutting_pose=K.tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());r=fast_checked(fitted,seed);r.update(orientation_error_world_rad=error.tolist(),rotation_correction_world_rad=rc.tolist(),grounding_m=float(grounding),correction_limit_rad=float(MAX_ROTATION),correction_rate_limit_rad_s=float(MAX_RATE),wrist_position_error_world_m=werror.tolist(),translation_correction_world_m=tc.tolist(),translation_limit_m=MAX_TRANSLATION,translation_rate_limit_m_s=MAX_TRANSLATION_RATE);return r
