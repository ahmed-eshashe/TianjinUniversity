"""Use original independent rotation-about-knife and additive translation bounds.
Matches board_gap_target.py/orientation_target.py/wrist_tracking_target.py semantics.
No grounding of measured knife pose, no reference reset, no object writes.
"""
import numpy as np
from scipy.spatial.transform import Rotation
from bounded_wrist_rotation import MAX_ROTATION,MAX_RATE,MAX_TRANSLATION,MAX_TRANSLATION_RATE

def correct(nominalH,expectedK,actualK,previous_rotation,previous_translation,previous_relief,board_force,supported=True,dt=.05):
 H=np.array(nominalH).copy();H[:3,:3]=Rotation.from_matrix(H[:3,:3]).as_matrix();pivot=np.array(expectedK)[:3,3];old=np.array(previous_rotation);old_t=np.array(previous_translation);error=Rotation.from_matrix(np.array(expectedK)[:3,:3]@np.array(actualK)[:3,:3].T).as_rotvec();inc=.5*dt*error if supported else np.zeros(3);length=np.linalg.norm(inc)
 if length>MAX_RATE*dt:inc*=MAX_RATE*dt/length
 # Original helper uses bounded accumulated world rotation vector.
 rc=old+inc;length=np.linalg.norm(rc)
 if length>MAX_ROTATION:rc*=MAX_ROTATION/length
 angle=float((Rotation.from_rotvec(rc)*Rotation.from_rotvec(old).inv()).magnitude());assert angle<=MAX_RATE*dt+1e-10
 dz=float(np.clip(.0001*(board_force-2.5)*dt,-MAX_TRANSLATION_RATE*dt,MAX_TRANSLATION_RATE*dt)) if supported else 0.;relief=float(np.clip(previous_relief+dz,0.,MAX_TRANSLATION));tc=np.array([0.,0.,relief]);assert np.linalg.norm(tc-old_t)<=MAX_TRANSLATION_RATE*dt+1e-10
 Q=Rotation.from_rotvec(rc).as_matrix();rotation_shift=pivot+Q@(H[:3,3]-pivot)-H[:3,3];out=H.copy();out[:3,:3]=Q@H[:3,:3];out[:3,3]+=rotation_shift+tc
 return dict(hand_world=out.tolist(),rotation_correction_rad=rc.tolist(),translation_correction_m=tc.tolist(),rotation_induced_translation_m=rotation_shift.tolist(),total_hand_position_correction_m=(rotation_shift+tc).tolist(),pressure_relief_m=relief,board_force_N=float(board_force),pressure_target_N=2.5,error_world_rad=error.tolist(),accepted_fraction=1.,rotation_cap_rad=MAX_ROTATION,rotation_rate_cap_rad_s=MAX_RATE,translation_cap_m=MAX_TRANSLATION,translation_rate_cap_m_s=MAX_TRANSLATION_RATE,semantics='Original independent pivot rotation and additive translation bounds; total spatial displacement logged separately')
