"""Couple wrist rotation to its grasp-point translation within existing budgets."""
import numpy as np
from scipy.spatial.transform import Rotation
from bounded_wrist_rotation import MAX_ROTATION, MAX_RATE
from grasp_reference_v1 import GRASP_LOCAL as LOCAL_REFERENCE
MAX_TRANSLATION=.0004
MAX_TRANSLATION_RATE=.00008

def correct(nominalH,expectedK,actualK,previous_rotation,previous_translation,previous_relief,board_force,supported=True,dt=.05,actualH=None):
 assert actualH is not None
 H=np.array(nominalH).copy();H[:3,:3]=Rotation.from_matrix(H[:3,:3]).as_matrix();E=np.array(expectedK);A=np.array(actualK);pivot=E[:3,:3]@np.array(LOCAL_REFERENCE)+E[:3,3];old=np.array(previous_rotation);old_t=np.array(previous_translation);old_ag=old_t-np.array([0.,0.,previous_relief]);error=Rotation.from_matrix(E[:3,:3]@A[:3,:3].T).as_rotvec();goal=error.copy()
 if np.linalg.norm(goal)>MAX_ROTATION:goal*=MAX_ROTATION/np.linalg.norm(goal)
 inc=goal-old if supported else np.zeros(3)
 if np.linalg.norm(inc)>MAX_RATE*dt:inc*=MAX_RATE*dt/np.linalg.norm(inc)
 tracking_error=E[:3,3]-A[:3,3];translation_inc=.5*dt*tracking_error if supported else np.zeros(3)
 if np.linalg.norm(translation_inc)>MAX_TRANSLATION_RATE*dt:translation_inc*=MAX_TRANSLATION_RATE*dt/np.linalg.norm(translation_inc)
 if supported and board_force>2.:translation_inc[2]=max(translation_inc[2],0.)
 relief_goal=float(np.clip(previous_relief+(.0001*(board_force-2.)*dt if supported else 0.),0.,MAX_TRANSLATION))
 def shift(rc):return pivot+Rotation.from_rotvec(rc).as_matrix()@(H[:3,3]-pivot)-H[:3,3]
 old_shift=shift(old)
 def candidate(f):
  rc=old+f*inc;relief=previous_relief+f*(relief_goal-previous_relief);orbit=shift(rc);aggregate=old_ag+(orbit-old_shift)+f*translation_inc;total=aggregate+np.array([0.,0.,relief]);angle=(Rotation.from_rotvec(rc)*Rotation.from_rotvec(old).inv()).magnitude();ok=bool(np.linalg.norm(rc)<=MAX_ROTATION+1e-12 and angle<=MAX_RATE*dt+1e-12 and np.linalg.norm(total)<=MAX_TRANSLATION+1e-12 and np.linalg.norm(aggregate)<=MAX_TRANSLATION+1e-12 and np.linalg.norm(total-old_t)<=MAX_TRANSLATION_RATE*dt+1e-12 and np.linalg.norm(aggregate-old_ag)<=MAX_TRANSLATION_RATE*dt+1e-12)
  return ok,rc,relief,orbit,aggregate,total
 assert candidate(0.)[0]
 lo,hi=0.,1.
 if candidate(1.)[0]:lo=1.
 else:
  for _ in range(35):
   mid=(lo+hi)/2
   if candidate(mid)[0]:lo=mid
   else:hi=mid
 ok,rc,relief,orbit,aggregate,total=candidate(lo);assert ok
 command=H.copy();command[:3,:3]=Rotation.from_rotvec(rc).as_matrix()@H[:3,:3];command[:3,3]+=total
 return dict(hand_world=command.tolist(),geometric_hand_world=command.tolist(),rotation_correction_rad=rc.tolist(),translation_correction_m=total.tolist(),tracking_component_m=aggregate.tolist(),rotation_induced_translation_m=orbit.tolist(),total_hand_position_correction_m=total.tolist(),pressure_relief_m=relief,board_force_N=float(board_force),pressure_target_N=2.,error_world_rad=error.tolist(),knife_position_error_world_m=tracking_error.tolist(),accepted_fraction=lo,rotation_cap_rad=MAX_ROTATION,rotation_rate_cap_rad_s=MAX_RATE,translation_cap_m=MAX_TRANSLATION,translation_rate_cap_m_s=MAX_TRANSLATION_RATE,fixed_grasp_pivot_world=pivot.tolist(),semantics='Rotation about fixed authored grasp point shares the existing translation budget with pressure and retention; no independent orbit allowance or reference recentering.')
