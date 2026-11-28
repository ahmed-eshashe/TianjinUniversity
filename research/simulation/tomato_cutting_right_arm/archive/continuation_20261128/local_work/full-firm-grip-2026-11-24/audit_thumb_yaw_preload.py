from recruitment_screen import *
from fast_full_geometry import GeometryCache
N=P/'checkpoint_wrist_13';plan=json.loads((N/'live_inward_plan.json').read_text());force=json.loads((N/'inward_preflight.json').read_text());K=mat(json.loads((N/'checkpoint_hold_result.json').read_text())['last']['knife_pose']);g=GeometryCache();rows=[]
for i,n in enumerate(plan['samples']):
 for u in [0.,.25,.5,.75,1.]:
  cmd=np.array(n['hand_command']);desired=force[i]['force']['command'][0];cmd[0]=(1-u)*cmd[0]+u*desired;a=g.check(np.array(n['arm_q']),cmd,K);ok=bool(not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002 and np.all(cmd<=caps) and np.all(cmd>=0));rows.append(dict(node=i,fraction=u,passed=ok,geometry=a))
(P/'thumb_yaw_preload_audit.json').write_text(json.dumps(dict(passed=all(x['passed'] for x in rows),samples=rows,scope='Loaded command geometry only; native contact/retention validation required'),indent=2));print(all(x['passed'] for x in rows),len(rows))
