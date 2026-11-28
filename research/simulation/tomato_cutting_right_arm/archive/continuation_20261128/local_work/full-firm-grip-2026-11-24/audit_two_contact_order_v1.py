"""Offline alternative acquisition order; never releases established native contacts."""
from recruitment_screen import *
from fast_full_geometry import GeometryCache
from subset_entry_force_check_v3 import check
source=json.loads((P/'subset_measured_full_path_v2_preflight.json').read_text());g=GeometryCache();rows=[]
for index in list(range(0,259,10))+[258]:
 n=source['samples'][index];c=dict(n['candidate']);q=np.array(c['joint_rad']);q[3:]=.1;c['joint_rad']=q.tolist();force=check(c,required_parts=('thumb','index'))[0];geo=g.check(np.array(c['arm_q']),q,np.array(c['cutting_pose']));loaded=g.check(np.array(c['arm_q']),np.array(force['command']),np.array(c['cutting_pose'])) if force['feasible'] else None;unselected=any(x['part'] in ['middle','ring','pinky'] for x in force['contacts']);ok=bool(force['feasible'] and force['opposition']<-.5 and not unselected and geo['passed'] and loaded and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002);rows.append(dict(index=index,beta=n['beta'],passed=ok,force=force,geometry=geo,loaded=loaded,candidate=c));print('TWO_CONTACT_ORDER',index,ok,force['feasible'],flush=True)
r=dict(passed=all(x['passed'] for x in rows),samples=rows,scope='Static sparse screening only: thumb/index acquired first, remaining fingers unacquired/open from the start. Does not authorize releasing existing support; no native acquisition or training.');(P/'two_contact_order_v1_audit.json').write_text(json.dumps(r,indent=2))
