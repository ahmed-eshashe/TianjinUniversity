from recruitment_screen import *
import sys
N=P/sys.argv[1];result=json.loads((N/'onboard_roll_result.json').read_text());prior=json.loads((N/'roll_load_result.json').read_text());plan=json.loads((N/'live_roll_plan.json').read_text());joint_ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];assert joint_ids==ids

def gap(row):
 K=mat(row['knife_pose']);H=mat(row['hand_pose']);X=np.linalg.inv(K)@H;world=m.world(X[:3,:3],X[:3,3],np.array(row['q'])[ids[7:]]);return min(convex_distance(v,h)['distance_m'] for v in world['right_rh_hand_base_link'] for h in m.handle)
initial=gap(prior['last']);required=max(0.,plan['samples'][0]['palm_gap_m']-plan['samples'][-1]['palm_gap_m']-.0001);rows=result['samples'][-60:];checks=[];measurements=[];target_roll=plan['samples'][-1]['degrees']
for row in rows:
 measured=initial-gap(row);measurements.append(measured);checks.append(abs(measured-row['palm_progress_m'])<1e-8 and abs(required-row['required_palm_progress_m'])<1e-10)
held=bool(len(rows)==60 and all(measured>=required and row['five_finger_opposed_support'] and row['commanded_roll_deg']>=target_roll-1e-9 and row['actual_roll_deg']>=.5*target_roll and row['knife_position_error_m']<.001 and row['knife_rotation_error_rad']<.005 for measured,row in zip(measurements,rows)))
report=dict(passed=bool(result['passed'] and all(checks) and held),source_passed=result['passed'],measurement_recomputation_matches=all(checks),initial_palm_gap_m=initial,required_progress_m=required,final_measured_progress_m=measurements[-1] if measurements else None,three_second_combined_motion_hold_qualified=held,palm_contact_qualified=bool(len(rows)==60 and all(row['loads_N']['palm']>=.3 for row in rows)),firm_grip_qualified=False,training_started=False,scope='Combined small inward/roll stage only; no palm/lift/full-start proof')
(P/(N.name+'_palm_progress_validation.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
