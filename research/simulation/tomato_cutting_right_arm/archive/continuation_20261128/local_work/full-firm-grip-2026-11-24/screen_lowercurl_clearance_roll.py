from recruitment_screen import *
from fast_full_geometry import GeometryCache
from lowercurl_full_path_force_check import check
from scipy.spatial.transform import Slerp
from copy import deepcopy
src=json.loads((P/'lowercurl_full_path_preflight_v1.json').read_text());c0=src['samples'][-1]['candidate'];K0=np.array(src['authored_start_knife_reference']);end=json.loads((P/'lower_curl_yaw094_margin_audit.json').read_text())['candidate'];endK=np.array(end['cutting_pose']);rs=Slerp([0,1],Rotation.from_matrix([K0[:3,:3],endK[:3,:3]]));total=Rotation.from_matrix(K0[:3,:3].T@endK[:3,:3]).magnitude();verts=np.concatenate(m.handle+m.blade);g=GeometryCache();rows=[]
for deg in [2.,4.,6.,8.,10.,12.,16.,20.,24.,30.,40.]:
 c=deepcopy(c0);K=K0.copy();K[:3,:3]=rs(np.deg2rad(deg)/total).as_matrix();K[2,3]=board-min((verts@K[:3,:3].T)[:,2]);X=np.eye(4);X[:3,:3]=c['hand_rotation_in_knife'];X[:3,3]=c['hand_root_in_knife_m'];H=K@X;arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],np.array(c['arm_q']));c.update(arm_q=arm.tolist(),cutting_pose=K.tolist());a=g.check(arm,np.array(c['joint_rad']),K);f=check(c)[0];loaded=g.check(arm,np.array(f['command']),K) if f['feasible'] else None;ok=bool(pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and a['passed'] and loaded and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections']);rows.append(dict(degrees=deg,passed=ok,candidate=c,geometry=a,force=f,loaded=loaded));print('CLEARANCE_ROLL',deg,ok,a['board_gap_m'],f['feasible'],flush=True)
(P/'lowercurl_clearance_roll_screen.json').write_text(json.dumps(dict(samples=rows,scope='Isolated static screening of failed path node; not a connected or native validated path.'),indent=2))
