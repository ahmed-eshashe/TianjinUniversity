"""Isolated orientation and board-pressure target shaping; original bounds retained."""
import numpy as np
from scipy.spatial.transform import Rotation
from bounded_wrist_rotation import MAX_ROTATION,MAX_RATE,MAX_TRANSLATION,MAX_TRANSLATION_RATE

def correct(nominalH,expectedK,actualK,previous_rotation,previous_translation,previous_relief,board_force,supported=True,dt=.05):
 H=np.array(nominalH).copy();H[:3,:3]=Rotation.from_matrix(H[:3,:3]).as_matrix();pivot=np.array(expectedK)[:3,3];old=np.array(previous_rotation);old_t=np.array(previous_translation);error=Rotation.from_matrix(np.array(expectedK)[:3,:3]@np.array(actualK)[:3,:3].T).as_rotvec();increment=.5*dt*error if supported else np.zeros(3);length=np.linalg.norm(increment)
 if length>MAX_RATE*dt:increment*=MAX_RATE*dt/length
 # Smoothly relieve downward loading; no downward relief, no target changes at handover.
 pressure_error=board_force-2.5;dz=float(np.clip(.0001*pressure_error*dt,-MAX_TRANSLATION_RATE*dt,MAX_TRANSLATION_RATE*dt)) if supported else 0.
 desired_relief=float(np.clip(previous_relief+dz,0.,MAX_TRANSLATION))
 def candidate(fraction):
  rc=(Rotation.from_rotvec(fraction*increment)*Rotation.from_rotvec(old)).as_rotvec();relief=previous_relief+fraction*(desired_relief-previous_relief);Q=Rotation.from_rotvec(rc).as_matrix();p=pivot+Q@(H[:3,3]-pivot)+np.array([0.,0.,relief]);tc=p-H[:3,3];angle=float((Rotation.from_rotvec(rc)*Rotation.from_rotvec(old).inv()).magnitude());ok=bool(np.linalg.norm(rc)<=MAX_ROTATION+1e-12 and np.linalg.norm(tc)<=MAX_TRANSLATION+1e-12 and angle<=MAX_RATE*dt+1e-12 and np.linalg.norm(tc-old_t)<=MAX_TRANSLATION_RATE*dt+1e-12);out=H.copy();out[:3,3]=p;out[:3,:3]=Q@H[:3,:3];return ok,rc,tc,out,relief
 assert candidate(0.)[0],'Nominal motion cannot retain feedback within original limits'
 lo,hi=0.,1.
 if candidate(hi)[0]:lo=hi
 else:
  for _ in range(35):
   mid=(lo+hi)/2
   if candidate(mid)[0]:lo=mid
   else:hi=mid
 ok,rc,tc,out,relief=candidate(lo);assert ok
 return dict(hand_world=out.tolist(),rotation_correction_rad=rc.tolist(),translation_correction_m=tc.tolist(),pressure_relief_m=float(relief),board_force_N=float(board_force),pressure_target_N=2.5,error_world_rad=error.tolist(),accepted_fraction=lo,rotation_cap_rad=MAX_ROTATION,rotation_rate_cap_rad_s=MAX_RATE,translation_cap_m=MAX_TRANSLATION,translation_rate_cap_m_s=MAX_TRANSLATION_RATE)
