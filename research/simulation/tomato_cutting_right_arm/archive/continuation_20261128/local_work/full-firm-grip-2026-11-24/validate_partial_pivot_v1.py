from recruitment_screen import *
from scipy.spatial.transform import Slerp
import sys
N=P/sys.argv[1];rows=[json.loads(x) for x in (N/'onboard_roll_progress.jsonl').read_text().splitlines()];plan=json.loads((N/'live_roll_plan.json').read_text());nodes=plan['samples'];parts=['palm','thumb','index','middle','ring','pinky'];checks=[];lost=np.zeros(5,dtype=int);old=None
for row in rows:
 u=row['commanded_roll_deg']/nodes[-1]['degrees']*40;i=min(int(u),39);f=u-i;A=np.array(nodes[i]['candidate']['cutting_pose']);B=np.array(nodes[i+1]['candidate']['cutting_pose']);E=(1-f)*A+f*B;E[:3,:3]=Slerp([0,1],Rotation.from_matrix([A[:3,:3],B[:3,:3]]))(f).as_matrix();K=mat(row['knife_pose']);position=float(np.linalg.norm(K[:3,3]-E[:3,3]));angle=Rotation.from_matrix(K[:3,:3].T@E[:3,:3]).magnitude();loads=np.array([row['loads_N'][p] for p in parts]);lost=np.where(loads[1:]>.3,0,lost+1);ok=bool(np.max(abs(E-np.array(row['expected_knife_world'])))<1e-12 and abs(position-row['knife_position_error_m'])<1e-12 and abs(angle-row['knife_rotation_error_rad'])<1e-12 and position<.001 and np.all(loads<=np.array([4,8,4,4,4,4])) and max(lost)<=4 and .65<=row['board_support_N']<=4 and row['board_gap_m']>0 and row['blade_gap_m']>.002)
 if old is not None:
  delta=np.abs(np.array(row['target_q'])[ids]-np.array(old['target_q'])[ids]);ok=bool(ok and max(delta[:7])<=.040001 and max(delta[7:])<=.020001)
 checks.append(ok);old=row
report=dict(recorded_window_checks_passed=all(checks),complete_jsonl_rows=len(rows),last_elapsed_s=rows[-1]['elapsed_s'],maximum_recorded_root_error_m=max(x['knife_position_error_m'] for x in rows),authored_motion_started=any(x['commanded_roll_deg']>0 for x in rows),pressure_qualified=any(x['pressure_settled'] for x in rows),native_stage_complete=False,native_stage_passed=False,firm_grip_qualified=False,terminal_physics_step_available=False,scope='Partial control-window recording only. Operator interruption; terminal physics/trajectory and full-stage qualification unavailable.')
(P/(N.name+'_partial_validation.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert all(checks)
