"""Isolated bounded Cartesian command compensation; no physics changes."""
from orientation_target import *
MAX_TRANSLATION=.0005
MAX_TRANSLATION_RATE=.0001

def tracked_target(c,measuredK,measuredH,seed,previous_rotation=None,previous_translation=None,advance=True):
 r=oriented_target(c,measuredK,seed,previous_rotation,advance)
 if not r['passed']:return r
 fitted=r['candidate'];K=np.array(fitted['cutting_pose']);rel=np.eye(4);rel[:3,:3]=fitted['hand_rotation_in_knife'];rel[:3,3]=fitted['hand_root_in_knife_m'];H=K@rel;error=H[:3,3]-np.array(measuredH)[:3,3];correction=np.zeros(3) if previous_translation is None else np.array(previous_translation).copy();increment=.5*.2*error if advance else np.zeros(3);length=np.linalg.norm(increment)
 if length>MAX_TRANSLATION_RATE*.2:increment*=MAX_TRANSLATION_RATE*.2/length
 correction+=increment;length=np.linalg.norm(correction)
 if length>MAX_TRANSLATION:correction*=MAX_TRANSLATION/length
 H[:3,3]+=correction;rel=np.linalg.inv(K)@H;c2=refit(dict(fitted,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist()));out=validate(c2,seed)
 for key in ['orientation_error_world_rad','rotation_correction_world_rad','grounding_m','correction_limit_rad','correction_rate_limit_rad_s']:out[key]=r[key]
 out.update(wrist_position_error_world_m=error.tolist(),translation_correction_world_m=correction.tolist(),translation_limit_m=MAX_TRANSLATION,translation_rate_limit_m_s=MAX_TRANSLATION_RATE)
 return out
