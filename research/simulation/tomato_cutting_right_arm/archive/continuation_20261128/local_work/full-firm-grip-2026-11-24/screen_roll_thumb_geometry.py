from recruitment_screen import *
from scipy.optimize import brentq
from fast_full_geometry import GeometryCache
import wrench_model_friction_margin as wm
from roll_friction_margin_force_check import check
source=json.loads((P/'checkpoint_roll_load_02/live_roll_plan.json').read_text())['samples'][1]['candidate'];R=np.array(source['hand_rotation_in_knife']);t=np.array(source['hand_root_in_knife_m']);K=np.array(source['cutting_pose']);arm=np.array(source['arm_q']);q0=np.array(source['joint_rad']);g=GeometryCache();rows=[]
for yaw in np.arange(.96,1.301,.02):
 q=q0.copy();q[0]=yaw
 def err(pitch):q[1]=pitch;return digit_gap(R,t,q,'thumb')[0]-.00005
 grid=np.linspace(.02,.315,61);vals=[err(x) for x in grid];roots=[brentq(err,a,b,xtol=1e-10) for a,b,fa,fb in zip(grid,grid[1:],vals,vals[1:]) if fa*fb<0]
 if not roots:continue
 q[1]=min(roots,key=lambda x:abs(x-q0[1]));c=dict(source,joint_rad=q.tolist());nom=g.check(arm,q,K)
 for mu in [.55,.5,.45,.4]:
  wm.MODEL_HAND_FRICTION=mu;force=check(c)[0];loaded=g.check(arm,np.array(force['command']),K) if force['feasible'] else None;ok=bool(nom['passed'] and loaded and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and np.all(np.array(force['command'])<=caps) and force['command'][4]-q[4]<=.028 and force['opposition']<-.5);rows.append(dict(yaw_rad=float(yaw),model_hand_friction=mu,passed=ok,candidate=c,force=force,geometry=nom,loaded=loaded));print(round(yaw,3),mu,ok,force.get('loads_N'),flush=True)
 (P/'roll_thumb_geometry_screen.json').write_text(json.dumps(dict(scope='Offline robust-contact screening; physical friction and all original limits unchanged',samples=rows),indent=2))
