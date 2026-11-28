"""Knife retention feedback: original correction limits, fixed authored knife reference."""
import numpy as np
from grasp_reference_v1 import GRASP_LOCAL
from scipy.spatial.transform import Rotation
from bounded_wrist_rotation import MAX_ROTATION,MAX_RATE,MAX_TRANSLATION,MAX_TRANSLATION_RATE
MAX_TRANSLATION=.0004
MAX_TRANSLATION_RATE=.00008

def correct(nominalH,expectedK,actualK,previous_rotation,previous_translation,previous_relief,board_force,supported=True,dt=.05,actualH=None):
 assert actualH is not None
 H=np.array(nominalH).copy();H[:3,:3]=Rotation.from_matrix(H[:3,:3]).as_matrix();pivot=H[:3,3].copy();old=np.array(previous_rotation);old_t=np.array(previous_translation);error=Rotation.from_matrix(np.array(expectedK)[:3,:3]@np.array(actualK)[:3,:3].T).as_rotvec();rotation_goal=1.0*error;goal_length=np.linalg.norm(rotation_goal)
 if goal_length>MAX_ROTATION:rotation_goal*=MAX_ROTATION/goal_length
 inc=rotation_goal-old if supported else np.zeros(3);length=np.linalg.norm(inc)
 if length>MAX_RATE*dt:inc*=MAX_RATE*dt/length
 rc=old+inc;length=np.linalg.norm(rc)
 if length>MAX_ROTATION:rc*=MAX_ROTATION/length
 assert (Rotation.from_rotvec(rc)*Rotation.from_rotvec(old).inv()).magnitude()<=MAX_RATE*dt+1e-10
 Q=Rotation.from_rotvec(rc).as_matrix();rotation_shift=pivot+Q@(H[:3,3]-pivot)-H[:3,3];rotated=H.copy();rotated[:3,:3]=Q@H[:3,:3];rotated[:3,3]+=rotation_shift;old_servo=old_t-np.array([0.,0.,previous_relief]);goal=rotated.copy();goal[2,3]+=previous_relief;root_tracking_error=np.array(expectedK)[:3,3]-np.array(actualK)[:3,3];tracking_error=root_tracking_error+np.array(expectedK)[:3,:3]@GRASP_LOCAL-np.array(actualK)[:3,:3]@GRASP_LOCAL
 dp=float(np.clip(.0001*(board_force-1.0)*dt,-MAX_TRANSLATION_RATE*dt,MAX_TRANSLATION_RATE*dt)) if supported else 0.;proposed_relief=float(np.clip(previous_relief+dp,0.,MAX_TRANSLATION));proposed_servo=old_servo+(.5*dt*tracking_error if supported else np.zeros(3))
 # Under board compression, prevent downward tracking integral from opposing relief.
 if supported and board_force>1.0:
  proposed_servo[2]=max(proposed_servo[2],min(0.,old_servo[2]+MAX_TRANSLATION_RATE*dt))
 length=np.linalg.norm(proposed_servo)
 if length>MAX_TRANSLATION:proposed_servo*=MAX_TRANSLATION/length
 # Project the proposed retention component into both unchanged budgets.
 # This permits tangential correction and pressure release at saturation.
 for _ in range(100):
  length=np.linalg.norm(proposed_servo)
  if length>MAX_TRANSLATION:proposed_servo*=MAX_TRANSLATION/length
  total=proposed_servo+np.array([0.,0.,proposed_relief]);length=np.linalg.norm(total)
  if length>MAX_TRANSLATION:total*=MAX_TRANSLATION/length;proposed_servo=total-np.array([0.,0.,proposed_relief])
  if np.linalg.norm(proposed_servo)<=MAX_TRANSLATION+1e-14:break
 assert np.linalg.norm(proposed_servo)<=MAX_TRANSLATION+1e-12
 def candidate(f):
  relief=previous_relief+f*(proposed_relief-previous_relief);servo=old_servo+f*(proposed_servo-old_servo);tc=servo+np.array([0.,0.,relief]);ok=bool(np.linalg.norm(tc)<=MAX_TRANSLATION+1e-12 and np.linalg.norm(tc-old_t)<=MAX_TRANSLATION_RATE*dt+1e-12 and np.linalg.norm(servo-old_servo)<=MAX_TRANSLATION_RATE*dt+1e-12);return ok,relief,servo,tc
 assert candidate(0.)[0]
 lo,hi=0.,1.
 if candidate(hi)[0]:lo=hi
 else:
  for _ in range(35):
   mid=(lo+hi)/2
   if candidate(mid)[0]:lo=mid
   else:hi=mid
 ok,relief,servo,tc=candidate(lo);assert ok and np.linalg.norm(servo)<=MAX_TRANSLATION+1e-10 and 0<=relief<=MAX_TRANSLATION
 command=rotated.copy();command[:3,3]+=tc;goal=rotated.copy();goal[2,3]+=relief
 return dict(hand_world=command.tolist(),geometric_hand_world=command.tolist(),rotation_correction_rad=rc.tolist(),translation_correction_m=tc.tolist(),tracking_component_m=servo.tolist(),rotation_induced_translation_m=rotation_shift.tolist(),total_hand_position_correction_m=(rotation_shift+tc).tolist(),pressure_relief_m=float(relief),board_force_N=float(board_force),pressure_target_N=1.0,error_world_rad=error.tolist(),knife_position_error_world_m=root_tracking_error.tolist(),grasp_point_error_world_m=tracking_error.tolist(),fixed_grasp_point_local_m=GRASP_LOCAL.tolist(),accepted_fraction=lo,rotation_cap_rad=MAX_ROTATION,rotation_rate_cap_rad_s=MAX_RATE,translation_cap_m=MAX_TRANSLATION,translation_rate_cap_m_s=MAX_TRANSLATION_RATE,semantics='Original independent rotation and one additive translation budget. Knife-position retention and pressure relief share total .5mm/.1mm/s; each component also bounded. Corrected command is the intentional hand goal.')
