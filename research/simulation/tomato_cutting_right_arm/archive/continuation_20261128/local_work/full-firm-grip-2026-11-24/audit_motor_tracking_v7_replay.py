from recruitment_screen import *
from scipy.spatial.transform import Slerp
from bounded_knife_motor_tracking_v7 import correct
from fast_full_geometry import GeometryCache
N=P/'checkpoint_combined_entry_03';r=json.loads((N/'onboard_roll_result.json').read_text());nodes=json.loads((N/'live_roll_plan.json').read_text())['samples'];rc=np.zeros(3);tc=np.zeros(3);motor=np.zeros(3);relief=0.;aggregate=np.zeros(3);g=GeometryCache();checks=[]
for k,row in enumerate(r['samples']):
 u=row['commanded_roll_deg']/nodes[-1]['degrees']*40;i=min(int(u),39);f=u-i;A=np.array(nodes[i]['hand_world']);B=np.array(nodes[i+1]['hand_world']);H=(1-f)*A+f*B;H[:3,:3]=Slerp([0,1],Rotation.from_matrix([A[:3,:3],B[:3,:3]]))(f).as_matrix();E=np.array(row['expected_knife_world']);K=mat(row['knife_pose']);actualH=mat(row['hand_pose']);c=correct(H,E,K,rc,tc,relief,row['board_support_N'],supported=row['five_finger_opposed_support'],actualH=actualH,previous_motor=motor,motor_enabled=row['pressure_settled']);nr=np.array(c['rotation_correction_rad']);nt=np.array(c['translation_correction_m']);na=np.array(c['tracking_component_m']);ok=bool(np.linalg.norm(nt)<=.0005+1e-10 and np.linalg.norm(nt-tc)<=.000005+1e-10 and np.linalg.norm(na)<=.0005+1e-10 and np.linalg.norm(na-aggregate)<=.000005+1e-10 and np.linalg.norm(nr)<=np.deg2rad(1)+1e-10 and (Rotation.from_rotvec(nr)*Rotation.from_rotvec(rc).inv()).magnitude()<=np.deg2rad(.5)*.05+1e-10)
 if k%20==0 or k==len(r['samples'])-1:
  HH=np.array(c['hand_world']);seed=np.array(row['target_q'])[ids[:7]];arm,pe,re=m.hand.kin.solve(HH[:3,3]+HH[:3,:3]@np.array([0,0,.065]),HH[:3,:3],seed);a=g.check(arm,np.array(row['target_q'])[ids[7:]],K);ok=bool(ok and pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002)
 checks.append(dict(index=k,passed=ok));rc,tc,motor,relief,aggregate=nr,nt,np.array(c['motor_tracking_correction_m']),c['pressure_relief_m'],na
report=dict(passed=all(x['passed'] for x in checks),samples=checks,scope='Moving authored-reference replay with recorded disturbances and sampled loaded geometry. Not native effectiveness proof.')
(P/'motor_tracking_v7_replay_audit.json').write_text(json.dumps(report,indent=2));print(report['passed'])
