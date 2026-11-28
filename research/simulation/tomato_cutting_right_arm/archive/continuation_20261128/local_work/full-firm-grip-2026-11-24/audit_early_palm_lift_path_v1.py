from recruitment_screen import *
from lowercurl_margin_force_check_v1 import check
from fast_full_geometry import GeometryCache
from copy import deepcopy
c0=json.loads((P/'lowercurl_early_palm_air_audit.json').read_text())['samples'][-1]['candidate'];f=check(c0)[1];assert f['feasible'];K0=np.array(c0['cutting_pose']);X=np.eye(4);X[:3,:3]=c0['hand_rotation_in_knife'];X[:3,3]=c0['hand_root_in_knife_m'];seed=np.array(c0['arm_q']);g=GeometryCache();rows=[]
for z in np.linspace(0,.08,81):
 K=K0.copy();K[2,3]+=z;H=K@X;arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed);a=g.check(arm,np.array(c0['joint_rad']),K);loaded=g.check(arm,np.array(f['command']),K);ok=bool(pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and np.all(arm>=m.hand.kin.lower) and np.all(arm<=m.hand.kin.upper) and np.max(abs(arm-seed))<=.04 and a['passed'] and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002);rows.append(dict(lift_m=float(z),passed=ok,arm_q=arm.tolist(),knife_world=K.tolist(),geometry=a,loaded=loaded));seed=arm;print('PALM_LIFT_GEOMETRY',z,ok,flush=True)
 if not ok:break
(P/'early_palm_lift_path_v1_audit.json').write_text(json.dumps(dict(passed=len(rows)==81 and all(r['passed'] for r in rows),samples=rows,air_force=f,scope='Static lift-route geometry and force feasibility; no native transfer/lift qualification'),indent=2))
