"""Grasp-centred rotation with a shared, stricter total wrist-position budget."""
import numpy as np
from scipy.spatial.transform import Rotation
from bounded_wrist_rotation import MAX_ROTATION,MAX_RATE,MAX_TRANSLATION,MAX_TRANSLATION_RATE

def correct(nominalH,expectedK,actualK,previous_rotation,previous_translation,previous_relief,board_force,supported=True,dt=.05,actualH=None):
 assert actualH is not None
 H=np.array(nominalH).copy();H[:3,:3]=Rotation.from_matrix(H[:3,:3]).as_matrix();E=np.array(expectedK);A=np.array(actualK);pivot=E[:3,3]+E[:3,:3]@np.array([-.136,0.,.007]);old=np.array(previous_rotation);old_t=np.array(previous_translation)
 def rotation_shift(rc):return pivot+Rotation.from_rotvec(rc).apply(H[:3,3]-pivot)-H[:3,3]
 old_shift=rotation_shift(old);old_servo=old_t-old_shift-np.array([0.,0.,previous_relief]);error=Rotation.from_matrix(E[:3,:3]@A[:3,:3].T).as_rotvec();inc=.5*dt*error if supported else np.zeros(3)
 if np.linalg.norm(inc)>MAX_RATE*dt:inc*=MAX_RATE*dt/np.linalg.norm(inc)
 proposed_rc=old+inc
 if np.linalg.norm(proposed_rc)>MAX_ROTATION:proposed_rc*=MAX_ROTATION/np.linalg.norm(proposed_rc)
 dp=float(np.clip(.0001*(board_force-1.)*dt,-MAX_TRANSLATION_RATE*dt,MAX_TRANSLATION_RATE*dt)) if supported else 0.;proposed_relief=float(np.clip(previous_relief+dp,0.,MAX_TRANSLATION));tracking_error=E[:3,3]-A[:3,3];proposed_servo=old_servo+(.5*dt*tracking_error if supported else np.zeros(3))
 if supported and board_force>1.:proposed_servo[2]=max(proposed_servo[2],min(0.,old_servo[2]+MAX_TRANSLATION_RATE*dt))
 def candidate(f):
  rc=old+f*(proposed_rc-old);relief=previous_relief+f*(proposed_relief-previous_relief);servo=old_servo+f*(proposed_servo-old_servo);shift=rotation_shift(rc);total=shift+servo+np.array([0.,0.,relief]);angular=(Rotation.from_rotvec(rc)*Rotation.from_rotvec(old).inv()).magnitude();ok=bool(np.linalg.norm(servo)<=MAX_TRANSLATION+1e-12 and np.linalg.norm(servo-old_servo)<=MAX_TRANSLATION_RATE*dt+1e-12 and np.linalg.norm(total)<=MAX_TRANSLATION+1e-12 and np.linalg.norm(total-old_t)<=MAX_TRANSLATION_RATE*dt+1e-12 and angular<=MAX_RATE*dt+1e-12 and np.linalg.norm(rc)<=MAX_ROTATION+1e-12);return ok,rc,relief,servo,shift,total
 assert candidate(0.)[0]
 lo,hi=0.,1.
 if candidate(1.)[0]:lo=1.
 else:
  for _ in range(35):
   mid=(lo+hi)/2
   if candidate(mid)[0]:lo=mid
   else:hi=mid
 ok,rc,relief,servo,shift,total=candidate(lo);assert ok
 command=H.copy();command[:3,:3]=Rotation.from_rotvec(rc).as_matrix()@H[:3,:3];command[:3,3]+=total
 return dict(hand_world=command.tolist(),geometric_hand_world=command.tolist(),rotation_correction_rad=rc.tolist(),translation_correction_m=total.tolist(),tracking_component_m=servo.tolist(),rotation_induced_translation_m=shift.tolist(),total_hand_position_correction_m=total.tolist(),pressure_relief_m=relief,board_force_N=float(board_force),pressure_target_N=1.,error_world_rad=error.tolist(),knife_position_error_world_m=tracking_error.tolist(),accepted_fraction=lo,rotation_cap_rad=MAX_ROTATION,rotation_rate_cap_rad_s=MAX_RATE,translation_cap_m=MAX_TRANSLATION,translation_rate_cap_m_s=MAX_TRANSLATION_RATE,pivot_world_m=pivot.tolist(),semantics='Rotation about authored grasp centre; all induced translation, retention, and pressure relief share original .5mm/.1mm/s total budget. Original rotation limits retained. No reference recentering.')
