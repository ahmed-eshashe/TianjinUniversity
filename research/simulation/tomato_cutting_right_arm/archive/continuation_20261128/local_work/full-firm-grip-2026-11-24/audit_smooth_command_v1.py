from recruitment_screen import *
from fast_full_geometry import GeometryCache
from smooth_command_v1 import interpolate
rows=json.loads((P/'checkpoint_onboard_roll_12/onboard_roll_result.json').read_text())['samples'];g=GeometryCache();checks=[];samples=[]
for i,(a,b) in enumerate(zip(rows,rows[1:])):
 qa=np.array(a['target_q']);qb=np.array(b['target_q']);series=np.array([interpolate(qa,qb,j,96) for j in range(96)]);checks.append(bool(np.max(abs(series[-1]-qb))<1e-12 and np.max(abs(np.diff(np.r_[qa[None],series],axis=0)))<=np.max(abs(qb-qa))/96+1e-12 and np.all(series>=np.minimum(qa,qb)-1e-12) and np.all(series<=np.maximum(qa,qb)+1e-12)))
 if i%5:continue
 for u in [.25,.5,.75]:
  q=qa+(qb-qa)*u;K=mat(b['knife_pose']);a_geo=g.check(q[ids[:7]],q[ids[7:]],K);ok=bool(not a_geo['self_intersections'] and not a_geo['knife_nonhand_intersections'] and a_geo['board_gap_m']>.003 and a_geo['blade_gap_m']>.002);samples.append(dict(index=i,fraction=u,passed=ok,geometry=a_geo))
  if not ok:break
 if not samples[-1]['passed']:break
 print('SMOOTH_COMMAND_GEOMETRY',i,True,flush=True)
(P/'smooth_command_v1_audit.json').write_text(json.dumps(dict(passed=len(checks)==len(rows)-1 and all(checks) and all(x['passed'] for x in samples),arithmetic_windows=len(checks),geometry_samples=samples,scope='Recorded-command interpolation arithmetic and sampled loaded geometry only; native validation required. No physics change.'),indent=2))
