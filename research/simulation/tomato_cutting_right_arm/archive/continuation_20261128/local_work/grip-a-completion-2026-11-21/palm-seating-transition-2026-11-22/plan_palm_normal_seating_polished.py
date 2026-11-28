"""Seat directly along the palm's closest-surface normal, with corrected wrist orientation held fixed."""
import json,numpy as np
from transition_checks import m,R
from contact_interpolation_v2 import interpolate
start=next(x for x in json.loads((R/'wrist_detour_search.json').read_text()) if x['kind']=='ry' and x['value']==1.);assert start['full_audit']['passed'];a=start['candidate'];r=np.array(a['hand_rotation_in_knife']);t=np.array(a['hand_root_in_knife_m']);q=np.array(a['joint_rad']);g=m.audit(r,t,q)['right_rh_hand_base_link']['handle'];direction=(np.array(g['b_m'])-g['a_m'])/g['distance_m'];end=dict(a,hand_root_in_knife_m=(t+direction*(g['distance_m']-.00005)).tolist());rows=[];seed=start['full_audit']['arm_q']
for f in [.25,.5,.75,1.]:
 row=interpolate(a,end,f,seed,refit=True);rows.append(row);print('normal',f,row['passed'],row['audit'].get('actual_palm_gap_m'),row['audit'].get('force',{}).get('feasible'),flush=True);(R/'palm_normal_seating_polished.json').write_text(json.dumps(dict(scope='Offline sampled palm-normal seating with fixed wrist orientation. Not a native acquired grip or continuous-path validation.',start_candidate=a,nominal_end_candidate=end,samples=rows,complete=False),indent=2))
 if not row['passed']:break
 seed=row['audit']['arm_q']
d=json.loads((R/'palm_normal_seating_polished.json').read_text());d['complete']=bool(rows[-1]['segment_fraction']==1 and all(x['passed'] for x in rows) and rows[-1]['audit']['actual_palm_gap_m']<.0001);(R/'palm_normal_seating_polished.json').write_text(json.dumps(d,indent=2))
