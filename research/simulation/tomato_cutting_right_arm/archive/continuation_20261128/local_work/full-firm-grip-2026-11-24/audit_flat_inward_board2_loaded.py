from recruitment_screen import *
from fast_full_geometry import GeometryCache
r=json.loads((P/'flat_inward_v1_preflight.json').read_text());assert r['passed'];g=GeometryCache();checks=[]
for i in range(40):
 A=r['samples'][i];B=r['samples'][i+1];arm=(np.array(A['candidate']['arm_q'])+B['candidate']['arm_q'])/2;q=(np.array(A['force']['command'])+B['force']['command'])/2;K=np.array(A['candidate']['cutting_pose']);assert np.max(abs(K-np.array(B['candidate']['cutting_pose'])))<1e-12;a=g.check(arm,q,K);ok=bool(abs(arm[5])<=.9 and arm[1]<=1.9 and np.all(q>=0) and np.all(q<=caps) and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002);checks.append(dict(index=i,passed=ok,geometry=a))
report=dict(passed=all(x['passed'] for x in checks),samples=checks,scope='Offline loaded midpoint and fixed-knife reference audit. Original limits retained; no native qualification.');(P/'flat_inward_board2_loaded_audit.json').write_text(json.dumps(report,indent=2));print('FLAT_V2',r['passed'],report['passed'],'loads start/end',r['samples'][0]['force']['loads_N'],r['samples'][-1]['force']['loads_N'])
