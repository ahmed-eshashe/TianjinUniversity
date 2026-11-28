from recruitment_screen import *
from plan_adaptive_board_roll import plan
from fast_full_geometry import GeometryCache
s=json.loads((P/'native_recruitment_13/recruitment_result.json').read_text());r=plan(s['last'],ids,dict(knife_pose=s['last']['knife_pose'],contacts=s['samples'][-1]['board_contacts']));(P/'adaptive_board_roll_preflight.json').write_text(json.dumps(r,indent=2));assert r['passed'];g=GeometryCache();rows=[]
for i,n in enumerate(r['samples']):
 for mix in np.linspace(0,1,11):
  q=(1-mix)*np.array(n['force']['command'])+mix*np.array(n['high_board_force']['command']);loads=(1-mix)*np.array(n['force']['loads_N'])+mix*np.array(n['high_board_force']['loads_N']);a=g.check(np.array(n['candidate']['arm_q']),q,np.array(n['candidate']['cutting_pose']));ok=bool(np.all(loads<=np.array([4,8,4,4,4,4])) and np.all(q>=0) and np.all(q<=caps) and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002);rows.append(dict(node=i,mix=float(mix),passed=ok,geometry=a))
 print('ADAPTIVE_MIX_GEOMETRY',i,all(x['passed'] for x in rows[-11:]),flush=True)
(P/'adaptive_board_roll_interpolation_audit.json').write_text(json.dumps(dict(passed=len(rows)==451 and all(x['passed'] for x in rows),samples=rows,scope='Offline interpolation only; native validation required'),indent=2))
