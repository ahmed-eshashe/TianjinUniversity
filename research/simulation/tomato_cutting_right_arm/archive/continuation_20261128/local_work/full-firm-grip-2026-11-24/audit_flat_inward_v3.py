from recruitment_screen import *
from roll_board2_force_check_v2 import check
from fast_full_geometry import GeometryCache
from scipy.spatial.transform import Slerp
r=json.loads((P/'flat_inward_v1_preflight.json').read_text());prior=json.loads((P/'checkpoint_combined_entry_03/checkpoint_hold_result.json').read_text());native=dict(knife_pose=prior['last']['knife_pose'],contacts=prior['samples'][-1]['board_contacts']);g=GeometryCache();checks=[]
for n in r['samples']:
 c=n['candidate'];force=check(c,native)[0];n['force']=force;n['high_board_force']=force;ok=force['feasible'];a=None
 if ok:
  q=np.array(force['command']);a=g.check(np.array(c['arm_q']),q,np.array(c['cutting_pose']));ok=bool(force['opposition']<-.5 and np.all(q>=0) and np.all(q<=caps) and 0<=q[4]-c['joint_rad'][4]<=.028+1e-10 and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002)
 n['loaded']=a;n['passed']=bool(n['passed'] and ok);n['high_board_passed']=ok;checks.append(ok)
r['passed']=bool(all(checks));r['scope']=r['scope']+' Thumb operating minimum1.8N, inside unchanged8N cap.';(P/'flat_inward_v3_preflight.json').write_text(json.dumps(r,indent=2));assert r['passed'];checks=[]
for i in range(40):
 A=r['samples'][i];B=r['samples'][i+1];arm=(np.array(A['candidate']['arm_q'])+B['candidate']['arm_q'])/2;q=(np.array(A['force']['command'])+B['force']['command'])/2;K=np.array(A['candidate']['cutting_pose']);assert np.max(abs(K-np.array(B['candidate']['cutting_pose'])))<1e-12;a=g.check(arm,q,K);ok=bool(abs(arm[5])<=.9 and arm[1]<=1.9 and np.all(q>=0) and np.all(q<=caps) and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002);checks.append(dict(index=i,passed=ok,geometry=a))
report=dict(passed=all(x['passed'] for x in checks),samples=checks,scope='Offline loaded midpoint and fixed-knife reference audit. Original limits retained; no native qualification.');(P/'flat_inward_v3_loaded_audit.json').write_text(json.dumps(report,indent=2));print('FLAT_V2',r['passed'],report['passed'],'loads start/end',r['samples'][0]['force']['loads_N'],r['samples'][-1]['force']['loads_N'])
