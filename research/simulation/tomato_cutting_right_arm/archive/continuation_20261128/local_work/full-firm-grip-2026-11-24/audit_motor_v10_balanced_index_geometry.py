from scipy.spatial.transform import Slerp
from recruitment_screen import *
from bounded_knife_motor_tracking_v10 import correct
from fast_full_geometry import GeometryCache
N=P/'checkpoint_sticking_roll_04';records=json.loads((N/'sticking_roll_result.json').read_text())['samples'];plan=json.loads((N/'live_sticking_roll_plan.json').read_text());K0=np.array(plan['samples'][0]['candidate']['cutting_pose']);X=np.linalg.inv(K0)@np.array(plan['samples'][0]['hand_world']);g=GeometryCache();rows=[]
for index in np.linspace(0,len(records)-1,4,dtype=int):
 s=records[index];expected=np.array(s['expected_knife_world']);u=s['path_fraction']/plan['samples'][-1]['path_fraction']*40;k=min(int(u),39);f=u-k;A=np.array(plan['samples'][k]['hand_world']);B=np.array(plan['samples'][k+1]['hand_world']);H=(1-f)*A+f*B;H[:3,:3]=Slerp([0,1],Rotation.from_matrix([A[:3,:3],B[:3,:3]]))(f).as_matrix();K=mat(s['knife_pose']);actualH=mat(s['hand_pose']);seed=np.array(s['target_q'])[ids[:7]];hand=np.array(s['target_q'])[ids[7:]];rc=np.zeros(3);tc=np.zeros(3);relief=0.;motor=np.zeros(3)
 for j in range(100):
  c=correct(H,expected,K,rc,tc,relief,s['board_support_N'],actualH=actualH,previous_motor=motor,motor_enabled=True);rc=np.array(c['rotation_correction_rad']);tc=np.array(c['translation_correction_m']);relief=c['pressure_relief_m'];motor=np.array(c['motor_tracking_correction_m']);HH=np.array(c['hand_world']);arm,pe,re=m.hand.kin.solve(HH[:3,3]+HH[:3,:3]@np.array([0,0,.065]),HH[:3,:3],seed);a=g.check(arm,hand,K);ok=bool(pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and np.max(abs(arm-seed))<=.04 and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002);rows.append(dict(index=int(index),step=j,passed=ok,geometry=a,correction=c));seed=arm
  if not ok:break
 print('FEEDBACK_GEOMETRY',int(index),ok,flush=True)
 if not ok:break
(P/'motor_tracking_v10_balanced_index_geometry_audit.json').write_text(json.dumps(dict(passed=len(rows)==400 and all(x['passed'] for x in rows),scope='Offline bounded-feedback geometry only; native validation required',samples=rows),indent=2));print('RESULT',len(rows)==400 and all(x['passed'] for x in rows))
