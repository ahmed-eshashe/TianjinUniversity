from recruitment_screen import *
from fast_full_geometry import GeometryCache
from lowercurl_full_path_force_check import check
from scipy.optimize import least_squares
from copy import deepcopy
src=json.loads((P/'lowercurl_full_path_preflight_v2.json').read_text());g=GeometryCache();rows=[]
for node in [src['samples'][11],src['samples'][-1]]:
 c0=node['candidate'];R=np.array(c0['hand_rotation_in_knife']);t=np.array(c0['hand_root_in_knife_m']);q0=np.array(c0['joint_rad'])
 for yaw in np.linspace(.8,1.5,29):
  q=q0.copy();q[0]=yaw
  def fun(z):
   q[1]=z[0];return [1000*(digit_gap(R,t,q,'thumb')[0]-.00005)]
  fit=least_squares(fun,[q0[1]],bounds=([.000001],[.314999]),diff_step=1e-4,max_nfev=45);q[1]=fit.x[0];c=deepcopy(c0);c['joint_rad']=q.tolist();f=check(c)[0];a=g.check(np.array(c['arm_q']),q,np.array(c['cutting_pose']));loaded=g.check(np.array(c['arm_q']),np.array(f['command']),np.array(c['cutting_pose'])) if f['feasible'] else None;ok=bool(abs(fun(fit.x)[0])<.05 and f['feasible'] and f['opposition']<-.5 and a['passed'] and loaded and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections']);rows.append(dict(beta=node['beta'],yaw=float(yaw),passed=ok,force=f,geometry=a,loaded=loaded,candidate=c));print('OPPOSITION_SCAN',node['beta'],yaw,ok,f['opposition'],flush=True)
(P/'lowercurl_opposition_scan.json').write_text(json.dumps(dict(samples=rows,scope='Static hand-contact alternatives only; native support and connecting path unqualified'),indent=2))
