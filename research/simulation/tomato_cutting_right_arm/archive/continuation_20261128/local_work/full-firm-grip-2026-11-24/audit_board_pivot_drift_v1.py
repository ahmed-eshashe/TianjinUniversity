from recruitment_screen import *
source=P/'checkpoint_combined_entry_03';r=json.loads((source/'onboard_roll_result.json').read_text());plan=json.loads((source/'live_roll_plan.json').read_text());K0=np.array(plan['samples'][0]['candidate']['cutting_pose']);contacts=plan['samples'][0]['force']['observed_board_contacts'];pivot=min(contacts,key=lambda ct:(K0[:3,:3].T@(np.array(ct['point'])-K0[:3,3]))[0]);point=np.array(pivot['point']);rows=[]
for row in r['samples']:
 K=mat(row['knife_pose']);Q=K[:3,:3]@K0[:3,:3].T;pred=point+Q@(K0[:3,3]-point);rows.append(dict(elapsed_s=row['elapsed_s'],root_tracking_error_m=row['knife_position_error_m'],fixed_board_pivot_rotation_residual_m=float(np.linalg.norm(K[:3,3]-pred))))
report=dict(source=str(source),fixed_initial_pivot_world=point.tolist(),last=rows[-1],samples=rows,scope='Diagnostic explanation using measured rotation. This does not replace or relax the original tracking guard and does not qualify a new path.')
(P/'board_pivot_drift_v1_audit.json').write_text(json.dumps(report,indent=2));print(report['last'])
