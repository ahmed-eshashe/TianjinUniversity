from contact_control import *
from polish_contacts_extended import polish
from fast_extended_contact_target import fast_checked
from ring_loading_force_targets import solve
from clearance_cache import ClearanceCache
source=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'];orientation=json.loads((P/'native_force_window_wrist_entry_20/orientation_result.json').read_text());mins=.6*np.mean([[r['loads_N'][part] for part in ['thumb','index','middle']] for r in orientation['samples'][-20:]],axis=0);checker=ClearanceCache();results=[]
for i in [35,65,85,345,390,500,663]:
 node=source[i];trials=[]
 for shift in [.001,-.001,.002,-.002,.004,-.004,.008,-.008]:
  try:
   c=dict(node['candidate'],hand_root_in_knife_m=(np.array(node['candidate']['hand_root_in_knife_m'])+[shift,0,0]).tolist());c,polishing=polish(c);q=np.array(c['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,q[2:4]+.1);allocation=solve(c,[0.,1.5,.9,.75,.8,0.],mins,.75,caps);geometry=fast_checked(c,node['geometry']['audit']['arm_q']) if allocation['feasible'] else None;loaded=checker.check(c,q+allocation['preload_rad']) if geometry and geometry['passed'] else None;r=dict(shift_m=shift,candidate=c,polishing=polishing,allocation=allocation,geometry=geometry,loaded=loaded,passed=bool(loaded and loaded['passed']))
  except Exception as e:r=dict(shift_m=shift,passed=False,error=repr(e))
  trials.append(r)
 results.append(dict(index=i,trials=trials,passing_shifts_m=[r['shift_m'] for r in trials if r['passed']]));print(i,results[-1]['passing_shifts_m'],flush=True);(P/'handle_axis_translation_search.json').write_text(json.dumps(dict(minimum_finger_forces_N=mins.tolist(),samples=results,scope='Offline planned-hand shifts along knife-local handle axis; knife asset/placement and physics unchanged. Same current0.75N board and ring0.75–0.85N planning constraints. Anchors only, not a continuous executable path.'),indent=2))
