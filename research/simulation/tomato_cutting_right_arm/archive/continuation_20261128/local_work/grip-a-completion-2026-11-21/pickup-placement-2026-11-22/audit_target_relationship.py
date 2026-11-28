import json,numpy as np
from scipy.spatial.transform import Rotation
from cooked_model import R
p=json.loads((R/'placement_route_audit_51.json').read_text());c=p['candidate'];g=json.loads((R.parent/'palm-first-transfer-2026-11-21/near_supported_elevated_candidates.json').read_text())[3]['candidate'];angle=float(np.degrees(Rotation.from_matrix(np.array(g['hand_rotation_in_knife'])@np.array(c['hand_rotation_in_knife']).T).magnitude()));result=dict(scope='Offline planned pre-contact relative pose versus earlier initialized palm target. Not the native initial-lift reference or a qualified path.',rotation_difference_deg=angle,palm_target_not_yet_reached=True);(R/'target_relationship_51.json').write_text(json.dumps(result,indent=2));print(result)
