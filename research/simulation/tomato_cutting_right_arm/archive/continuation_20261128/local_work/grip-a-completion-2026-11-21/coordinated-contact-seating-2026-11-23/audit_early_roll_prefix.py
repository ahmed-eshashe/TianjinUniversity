from ring_loading_force_targets import *
from measured_contact_projection import project
from palm_planner import validate
from clearance_cache import ClearanceCache
from scipy.spatial.transform import Rotation
n=P/'native_ring_loading_entry_15';state=json.loads((n/'palm_measured_start.json').read_text());ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];base=project(state,ids);assert base['passed'];c0=base['candidate'];q=np.array(c0['joint_rad']);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,q[2:4]+.1);seed=np.array(state['q'])[ids[:7]];rows=[];checker=ClearanceCache();orientation=json.loads((n/'orientation_result.json').read_text());parts=['thumb','index','middle'];floor=.6*np.mean([[s['loads_N'][part] for part in parts] for s in orientation['samples'][-20:]],axis=0);desired=[0,*np.maximum(.6,floor).tolist(),.8,0]
for angle in np.arange(0,32,2):
 K=np.array(c0['cutting_pose']);K[:3,:3]=K[:3,:3]@Rotation.from_euler('x',angle,degrees=True).as_matrix();K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);c=dict(c0,cutting_pose=K.tolist());a=solve(c,desired,floor,board_min=.75,command_caps=caps);g=validate(c,seed) if a['feasible'] else None;l=checker.check(c,q+a['preload_rad']) if g and g['passed'] else None;r=dict(angle_deg=float(angle),candidate=c,allocation=a,geometry=g,loaded=l,passed=bool(g and g['passed'] and l and l['passed']));rows.append(r);print(angle,r['passed'],flush=True)
 if g and g['passed']:seed=g['audit']['arm_q']
(P/'early_roll_prefix_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(r['passed'] for r in rows),scope='Offline early knife-roll prefix with constant relative grip, board contact retained by geometric grounding. No native knife pose commands or teleportation; connecting samples/native control not qualified.'),indent=2))
