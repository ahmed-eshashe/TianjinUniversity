from contact_control import *
from measured_contact_projection import project
from clearance_cache import ClearanceCache
from scipy.spatial.transform import Rotation
run=P/'native_force_window_wrist_entry_20';inp=json.loads((run/'board_model_inputs.jsonl').read_text().splitlines()[-1]);state=inp['state'];ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];projection=project(state,ids);assert projection['passed'];c=projection['candidate'];K=matrix(state['knife_pose']);R=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);q=np.array(c['joint_rad']);cts=[x for x in state['contacts'] if x['part']=='ring' and x['force_N']>0];normal=sum(x['force_N']*np.array(x['normal']) for x in cts);normal/=np.linalg.norm(normal);n=K[:3,:3].T@normal;body='right_rh_ring_distal'
def gap(root,joints):return signed(m.world(R,root,joints)[body])
lo=q.copy();hi=q.copy();lo[4]-=1e-5;hi[4]+=1e-5;dq=(gap(t,hi)-gap(t,lo))/2e-5;dt=(gap(t+1e-6*n,q)-gap(t-1e-6*n,q))/2e-6;cmd=np.array(state['target_q'])[ids[7:]];checker=ClearanceCache();trials=[]
for distance in [0.,1e-6,2e-6,5e-6,1e-5,2e-5]:
 moved=dict(c,hand_root_in_knife_m=(t+distance*n).tolist());loaded=checker.check(moved,cmd);trials.append(dict(outward_distance_m=distance,commanded_ring_gap_m=gap(t+distance*n,cmd),loaded=loaded))
report=dict(ring_normal_world=normal.tolist(),ring_gap_derivative_m_per_rad=dq,outward_translation_gap_derivative=dt,samples=trials,scope='Offline sensitivity at the stalled20 state. Positive reported-normal translation opens ring geometry; not a measured force response, not an implemented controller, and not a native support guarantee.');(P/'ring_unloading_geometry_diagnosis.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
