"""Offline candidate: bounded early-entry palm-gap feedback; not native qualified."""
from fast_extended_contact_target import *
from wrist_tracking_target import MAX_TRANSLATION,MAX_TRANSLATION_RATE

def tracked_target(c,measuredK,measuredH,seed,previous_rotation=None,previous_translation=None,advance=True):
 expected=np.array(c['cutting_pose']);K=np.array(measuredK).copy();rc=np.zeros(3) if previous_rotation is None else np.array(previous_rotation).copy();error=Rotation.from_matrix(expected[:3,:3]@K[:3,:3].T).as_rotvec();inc=.1*error if advance else np.zeros(3);length=np.linalg.norm(inc)
 if length>MAX_RATE*.2:inc*=MAX_RATE*.2/length
 rc=(Rotation.from_rotvec(inc)*Rotation.from_rotvec(rc)).as_rotvec();length=np.linalg.norm(rc)
 if length>MAX_ROTATION:rc*=MAX_ROTATION/length
 Q=Rotation.from_rotvec(rc).as_matrix();rel=np.eye(4);rel[:3,:3]=c['hand_rotation_in_knife'];rel[:3,3]=c['hand_root_in_knife_m'];H=expected@rel;pivot=K[:3,3].copy();H[:3,3]=pivot+Q@(H[:3,3]-pivot);H[:3,:3]=Q@H[:3,:3];werror=H[:3,3]-np.array(measuredH)[:3,3];tc=np.zeros(3) if previous_translation is None else np.array(previous_translation).copy();actual_rel=np.linalg.inv(K)@np.array(measuredH);actual_audit=m.audit(actual_rel[:3,:3],actual_rel[:3,3],np.array(c['joint_rad']))['right_rh_hand_base_link']['handle'];planned_gap=m.audit(np.array(c['hand_rotation_in_knife']),np.array(c['hand_root_in_knife_m']),np.array(c['joint_rad']))['right_rh_hand_base_link']['handle']['distance_m'];actual_gap=actual_audit['distance_m'];assert actual_gap>.005 and planned_gap>.005,'Palm-gap feedback is restricted to the early entry segment';normal=(np.array(actual_audit['a_m'])-np.array(actual_audit['b_m']))/actual_gap;gap_error=actual_gap-planned_gap;inc=-.1*gap_error*(K[:3,:3]@normal) if advance else np.zeros(3);length=np.linalg.norm(inc)
 if length>MAX_TRANSLATION_RATE*.2:inc*=MAX_TRANSLATION_RATE*.2/length
 tc+=inc;length=np.linalg.norm(tc)
 if length>MAX_TRANSLATION:tc*=MAX_TRANSLATION/length
 H[:3,3]+=tc;grounding=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3])[:,2]);assert abs(grounding)<.0002;K[2,3]+=grounding;rel=np.linalg.inv(K)@H;fitted=dict(c,cutting_pose=K.tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());r=fast_checked(fitted,seed);r.update(orientation_error_world_rad=error.tolist(),rotation_correction_world_rad=rc.tolist(),grounding_m=float(grounding),correction_limit_rad=float(MAX_ROTATION),correction_rate_limit_rad_s=float(MAX_RATE),measured_palm_gap_m=float(actual_gap),planned_palm_gap_m=float(planned_gap),palm_gap_error_m=float(gap_error),wrist_position_error_world_m=werror.tolist(),translation_correction_world_m=tc.tolist(),translation_limit_m=MAX_TRANSLATION,translation_rate_limit_m_s=MAX_TRANSLATION_RATE);return r
