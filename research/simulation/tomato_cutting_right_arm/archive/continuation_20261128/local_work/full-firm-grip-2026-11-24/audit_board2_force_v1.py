from recruitment_screen import *
from roll_board2_force_check_v1 import check
from fast_full_geometry import GeometryCache
plan=json.loads((P/'combined_board_pivot_v1_preflight.json').read_text());g=GeometryCache();rows=[]
for i,n in enumerate(plan['samples']):
 c=n['candidate'];native=dict(knife_pose=plan['measured_start_knife_pose'],contacts=n['force']['observed_board_contacts']) if i==0 else None;force=check(c,native)[0];ok=force['feasible'];a=None
 if ok:
  q=np.array(force['command']);a=g.check(np.array(c['arm_q']),q,np.array(c['cutting_pose']));ok=bool(force['opposition']<-.5 and np.all(q>=0) and np.all(q<=caps) and 0<=q[4]-c['joint_rad'][4]<=.028+1e-10 and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002)
 rows.append(dict(index=i,passed=ok,force=force,geometry=a));print('BOARD2',i,ok,force.get('loads_N'),flush=True)
 if not ok:break
(P/'board2_force_v1_audit.json').write_text(json.dumps(dict(passed=len(rows)==41 and all(x['passed'] for x in rows),samples=rows,scope='Offline alternative board-load target within unchanged physical force bounds; no native controller or physics change'),indent=2))
