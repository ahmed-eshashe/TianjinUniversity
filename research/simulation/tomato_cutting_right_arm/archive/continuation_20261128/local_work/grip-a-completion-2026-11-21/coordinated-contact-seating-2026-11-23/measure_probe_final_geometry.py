from contact_control import *
import sys
run=P/sys.argv[1];initial=json.loads((run/'palm_measured_start.json').read_text());rows=[json.loads(x) for x in (run/'wrist_probe_progress.jsonl').read_text().splitlines()];ids=json.loads((run/'joint_names.json').read_text())['actor_indices'][7:]
def gap(s):
 rel=np.linalg.inv(matrix(s['knife_pose']))@matrix(s['hand_pose']);return m.audit(rel[:3,:3],rel[:3,3],np.array(s['q'])[ids])['right_rh_hand_base_link']['handle']['distance_m']
r=rows[-1];a,b=gap(initial),gap(r);report=dict(run=run.name,probe_elapsed_s=r['elapsed_s'],palm_gap_mm=b*1000,actual_inward_from_entry_mm=(a-b)*1000,palm_force_N=r['loads_N']['palm'],four_contact_support=r['four_contact_support'],knife_position_error_m=r['knife_position_error_m'],knife_rotation_error_rad=r['knife_rotation_error_rad'],original_progression_tracking_gate_passed=r['knife_position_error_m']<.001 and r['knife_rotation_error_rad']<.005,firm_grip_qualified=False,scope='Measured probe final geometry; no palm grip or lift qualification.');(P/(run.name+'_final_geometry.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
