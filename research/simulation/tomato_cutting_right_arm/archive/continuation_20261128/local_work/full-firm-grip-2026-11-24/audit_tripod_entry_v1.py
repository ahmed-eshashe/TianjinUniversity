from recruitment_screen import *
from tripod_entry_force_check_v1 import check
from fast_full_geometry import GeometryCache
plan=json.loads((P/'combined_board_pivot_v1_preflight.json').read_text());closure=json.loads((P/'native_recruitment_13/live_closure_plan.json').read_text());opened=np.array(closure['initial_hand_q'])[4:];g=GeometryCache();rows=[]
for i in [0,1,10,20,30,40]:
 n=plan['samples'][i];c=dict(n['candidate']);q=np.array(c['joint_rad']);q[4:]=opened;c['joint_rad']=q.tolist();native=dict(knife_pose=plan['measured_start_knife_pose'],contacts=n['force']['observed_board_contacts']) if i==0 else None;force=check(c,native)[0];ok=force['feasible'];a=None
 if ok:
  command=np.array(force['command']);a=g.check(np.array(c['arm_q']),command,np.array(c['cutting_pose']));ok=bool(force['opposition']<-.5 and np.all(command>=0) and np.all(command<=caps) and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002)
 rows.append(dict(index=i,passed=ok,force=force,geometry=a,candidate=c));print('TRIPOD',i,ok,force.get('loads_N'),flush=True)
(P/'tripod_entry_v1_audit.json').write_text(json.dumps(dict(passed=all(x['passed'] for x in rows),samples=rows,scope='Offline alternative closing order only. Must begin from original open-hand approach; may not release already acquired ring/little contacts. No native controller or safety-limit change.'),indent=2))
