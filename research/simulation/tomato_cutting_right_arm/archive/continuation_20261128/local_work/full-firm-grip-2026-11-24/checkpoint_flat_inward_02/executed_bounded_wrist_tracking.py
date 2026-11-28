"""Original bounded rotation plus shared pressure/XY tracking translation budget."""
import numpy as np
from scipy.spatial.transform import Rotation
from bounded_wrist_rotation import MAX_ROTATION,MAX_RATE,MAX_TRANSLATION,MAX_TRANSLATION_RATE

def correct(nominalH,expectedK,actualK,previous_rotation,previous_translation,previous_relief,board_force,supported=True,dt=.05,actualH=None):
 assert actualH is not None
 H=np.array(nominalH).copy();H[:3,:3]=Rotation.from_matrix(H[:3,:3]).as_matrix();pivot=np.array(expectedK)[:3,3];old=np.array(previous_rotation);old_t=np.array(previous_translation);error=Rotation.from_matrix(np.array(expectedK)[:3,:3]@np.array(actualK)[:3,:3].T).as_rotvec();inc=.5*dt*error if supported else np.zeros(3);length=np.linalg.norm(inc)
 if length>MAX_RATE*dt:inc*=MAX_RATE*dt/length
 rc=old+inc;length=np.linalg.norm(rc)
 if length>MAX_ROTATION:rc*=MAX_ROTATION/length
 assert (Rotation.from_rotvec(rc)*Rotation.from_rotvec(old).inv()).magnitude()<=MAX_RATE*dt+1e-10
 Q=Rotation.from_rotvec(rc).as_matrix();rotation_shift=pivot+Q@(H[:3,3]-pivot)-H[:3,3];rotated=H.copy();rotated[:3,:3]=Q@H[:3,:3];rotated[:3,3]+=rotation_shift;tracking_error=rotated[:3,3]-np.array(actualH)[:3,3]
 increment=np.r_[.5*dt*tracking_error[:2],.0001*(board_force-2.5)*dt] if supported else np.zeros(3);proposed=old_t+increment;proposed[2]=max(0.,proposed[2]);length=np.linalg.norm(proposed)
 if length>MAX_TRANSLATION:proposed*=MAX_TRANSLATION/length
 delta=proposed-old_t;length=np.linalg.norm(delta)
 if length>MAX_TRANSLATION_RATE*dt:delta*=MAX_TRANSLATION_RATE*dt/length
 tc=old_t+delta;assert np.linalg.norm(tc)<=MAX_TRANSLATION+1e-10 and tc[2]>=-1e-12
 command=rotated.copy();command[:3,3]+=tc;goal=rotated.copy();goal[2,3]+=tc[2]
 return dict(hand_world=command.tolist(),geometric_hand_world=goal.tolist(),rotation_correction_rad=rc.tolist(),translation_correction_m=tc.tolist(),rotation_induced_translation_m=rotation_shift.tolist(),total_hand_position_correction_m=(rotation_shift+tc).tolist(),pressure_relief_m=float(tc[2]),board_force_N=float(board_force),pressure_target_N=2.5,error_world_rad=error.tolist(),wrist_tracking_error_world_m=tracking_error.tolist(),accepted_fraction=1.,rotation_cap_rad=MAX_ROTATION,rotation_rate_cap_rad_s=MAX_RATE,translation_cap_m=MAX_TRANSLATION,translation_rate_cap_m_s=MAX_TRANSLATION_RATE,semantics='Original independent pivot rotation and additive translation bounds; XY tracking and upward pressure relief share additive budget. Advancement checks measured hand against geometric goal, not servo feedforward command.')
