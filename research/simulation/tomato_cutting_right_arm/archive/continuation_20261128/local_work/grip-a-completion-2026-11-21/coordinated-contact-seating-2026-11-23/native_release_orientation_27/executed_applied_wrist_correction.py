"""Offline preparation: represent an applied command using existing correction states.
This does not recenter the knife reference or change motion/force limits.
"""
from contact_control import m,np
from scipy.spatial.transform import Rotation
from orientation_target import MAX_ROTATION
from wrist_tracking_target import MAX_TRANSLATION

def reconstruct(candidate, measured_knife, applied_arm, arm_bias):
 expected=np.array(candidate['cutting_pose']);relative=np.eye(4);relative[:3,:3]=candidate['hand_rotation_in_knife'];relative[:3,3]=candidate['hand_root_in_knife_m'];base=expected@relative
 seed=np.array(applied_arm)-np.array(arm_bias);kin=m.hand.kin;applied=kin.transforms(seed)[kin.hand_path];Q=applied[:3,:3]@base[:3,:3].T;rotation=Rotation.from_matrix(Q).as_rotvec();pivot=np.array(measured_knife)[:3,3];translation=applied[:3,3]-(pivot+Q@(base[:3,3]-pivot));rebuilt=base.copy();rebuilt[:3,:3]=Q@base[:3,:3];rebuilt[:3,3]=pivot+Q@(base[:3,3]-pivot)+translation
 return dict(rotation_correction_rad=rotation.tolist(),translation_correction_m=translation.tolist(),ik_seed=seed.tolist(),reconstruction_error=float(np.max(abs(rebuilt-applied))),rotation_norm_rad=float(np.linalg.norm(rotation)),translation_norm_m=float(np.linalg.norm(translation)),within_existing_caps=bool(np.linalg.norm(rotation)<=MAX_ROTATION and np.linalg.norm(translation)<=MAX_TRANSLATION and np.all(seed>=kin.lower) and np.all(seed<=kin.upper)))
