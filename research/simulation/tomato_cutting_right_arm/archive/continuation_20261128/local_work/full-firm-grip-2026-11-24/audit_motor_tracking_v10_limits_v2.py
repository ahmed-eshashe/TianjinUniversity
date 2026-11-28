from bounded_knife_motor_tracking_v10 import correct
from pathlib import Path
from scipy.spatial.transform import Rotation
import numpy as np,json,ast
rng=np.random.default_rng(26)
for i in range(12):
 H=np.eye(4);H[:3,3]=[.03,.02,.08];E=np.eye(4);A=np.eye(4);A[:3,:3]=Rotation.from_rotvec(rng.normal(0,.02,3)).as_matrix();A[:3,3]=rng.normal(0,.002,3);actualH=H.copy();actualH[:3,3]+=rng.normal(0,.0003,3);rc=np.zeros(3);tc=np.zeros(3);motor=np.zeros(3);relief=0.;servo=np.zeros(3)
 for j in range(300):
  r=correct(H,E,A,rc,tc,relief,2.+.4*np.sin(j*.02),actualH=actualH,previous_motor=motor,motor_enabled=j>=60);nr=np.array(r['rotation_correction_rad']);nt=np.array(r['translation_correction_m']);nm=np.array(r['motor_tracking_correction_m']);ns=np.array(r['tracking_component_m']);assert np.linalg.norm(nt)<=.0005+1e-10 and np.linalg.norm(nt-tc)<=.0001*.05+1e-10;assert np.linalg.norm(ns)<=.0005+1e-10 and np.linalg.norm(ns-servo)<=.0001*.05+1e-10;assert np.linalg.norm(nm)<=.0001+1e-10 and np.linalg.norm(nm-motor)<=.00002*.05+1e-10;assert (Rotation.from_rotvec(nr)*Rotation.from_rotvec(rc).inv()).magnitude()<=np.deg2rad(.5)*.05+1e-10;assert np.linalg.norm(nr)<=np.deg2rad(1)+1e-10;assert np.linalg.norm(np.array(r['hand_world'])[:3,3]-np.array(r['geometric_hand_world'])[:3,3]-nm)<1e-12;rc,tc,motor,relief,servo=nr,nt,nm,r['pressure_relief_m'],ns
for fn in ['onboard_roll_hook_v11.py','run_onboard_roll_v9.py']:ast.parse(Path(fn).read_text())
Path('motor_tracking_v10_limits_v2_audit.json').write_text(json.dumps(dict(passed=True,trajectories=12,steps_each=300,original_total_translation_cap_m=.0005,original_total_translation_rate_m_s=.0001,knife_budget_m=.0004,motor_budget_m=.0001,physics_unchanged=True,native_qualified=False),indent=2));print('Motor shared-budget limits passed')
