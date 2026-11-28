"""Knife/pressure feedback and arm tracking share the original total budget."""
import numpy as np
from bounded_knife_tracking_reserved_v11 import correct as knife_correct

def correct(nominalH,expectedK,actualK,previous_rotation,previous_translation,previous_relief,board_force,supported=True,dt=.05,actualH=None,previous_motor=None,motor_enabled=False):
 oldmotor=np.zeros(3) if previous_motor is None else np.array(previous_motor);oldbase=np.array(previous_translation)-oldmotor
 # Only remove sub-picometre subtraction roundoff at the reserved cap.
 length=np.linalg.norm(oldbase)
 if length>.0004:
  assert length<=.0004+2e-12
  oldbase*= (.0004-1e-15)/length
 r=knife_correct(nominalH,expectedK,actualK,previous_rotation,oldbase,previous_relief,board_force,supported=supported,dt=dt,actualH=actualH);goal=np.array(r['hand_world']);error=goal[:3,3]-np.array(actualH)[:3,3];inc=.5*dt*error if supported and motor_enabled else np.zeros(3)
 if np.linalg.norm(inc)>.00002*dt:inc*=.00002*dt/np.linalg.norm(inc)
 motor=oldmotor+inc
 if np.linalg.norm(motor)>.0001:motor*=.0001/np.linalg.norm(motor)
 assert np.linalg.norm(motor-oldmotor)<=.00002*dt+1e-12
 base=np.array(r['translation_correction_m']);command=goal.copy();command[:3,3]+=motor;total=base+motor
 assert np.linalg.norm(total)<=.0005+1e-12 and np.linalg.norm(total-np.array(previous_translation))<=.0001*dt+1e-11
 r.update(hand_world=command.tolist(),geometric_hand_world=goal.tolist(),translation_correction_m=total.tolist(),tracking_component_m=(np.array(r['tracking_component_m'])+motor).tolist(),total_hand_position_correction_m=total.tolist(),motor_tracking_correction_m=motor.tolist(),knife_pressure_translation_component_m=base.tolist(),motor_tracking_error_m=error.tolist(),motor_enabled=bool(motor_enabled),translation_cap_m=.0005,translation_rate_cap_m_s=.0001,semantics='Original total .5mm/.1mm/s shared: knife/pressure feedback .4mm/.08mm/s, motor tracking .1mm/.02mm/s. Wrist lag measured to intentional geometric goal before motor correction. Original rotation/physics/safety limits unchanged.')
 return r
