from recruitment_screen import *
from fast_full_geometry import GeometryCache
from itertools import product
p=P/'checkpoint_wrist_02';plan=json.loads((p/'live_inward_plan.json').read_text());K=mat(json.loads((p/'checkpoint_hold_result.json').read_text())['last']['knife_pose']);bias0=np.array(plan['command_bias']);g=GeometryCache();rows=[]
for n in plan['samples']:
 for bits in product([0,1],repeat=2):
  q=np.array(n['contact_q']);bias=bias0.copy()
  for j,b in zip([2,3],bits):bias[j]=0 if b==0 else bias0[j]+.01
  command=np.minimum(q+bias,caps);geo=g.check(n['arm_q'],command,K);ok=bool(not geo['self_intersections'] and not geo['knife_nonhand_intersections'] and geo['board_gap_m']>.003 and geo['blade_gap_m']>.002 and np.all(command>=0) and np.all(command<=caps));rows.append(dict(distance_m=n['distance_m'],upper_choices=bits,passed=ok,geometry=geo))
report=dict(passed=all(x['passed'] for x in rows),scope='Index/middle preload lower bound zero already permitted by originalseatingcontroller; upperunchanged. Geometry only, native supportguards mandatory.',samples=rows);(P/'unloading_envelope_audit.json').write_text(json.dumps(report,indent=2));print(report['passed'],len(rows))
