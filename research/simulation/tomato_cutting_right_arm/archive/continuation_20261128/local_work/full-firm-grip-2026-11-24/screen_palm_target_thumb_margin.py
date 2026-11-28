from recruitment_screen import *
from scipy.optimize import least_squares
from palm_target_mu04_force_check import check
from fast_full_geometry import GeometryCache
from copy import deepcopy
base=json.loads((P/'staged_palm_preflight_v2.json').read_text())['samples'][-1]['candidate'];R=np.array(base['hand_rotation_in_knife']);t=np.array(base['hand_root_in_knife_m']);K=np.array(base['cutting_pose']);arm=np.array(base['arm_q']);q0=np.array(base['joint_rad']);g=GeometryCache();rows=[]
for yaw in np.linspace(.5,1.4,46):
 q=q0.copy();q[0]=yaw
 def fun(v):
  q[1]=v[0];return [1000*(digit_gap(R,t,q,'thumb')[0]-.00005)]
 fit=least_squares(fun,[q0[1]],bounds=([1e-6],[.315-1e-6]),diff_step=1e-4,max_nfev=80);q[1]=fit.x[0];c=deepcopy(base);c['joint_rad']=q.tolist();row=dict(yaw_rad=float(yaw),contact_error_mm=float(fun(fit.x)[0]),candidate=c,passed=False)
 if abs(row['contact_error_mm'])<.05:
  try:
   forces=check(c);geo=g.check(arm,q,K);loaded=[g.check(arm,np.array(f['command']),K) if f['feasible'] else None for f in forces];ok=geo['passed'] and all(f['feasible'] and f['opposition']<-.5 for f in forces) and all(x and not x['self_intersections'] and not x['knife_nonhand_intersections'] and x['board_gap_m']>.003 and x['blade_gap_m']>.002 for x in loaded);row.update(force=forces,geometry=geo,loaded=loaded,passed=bool(ok))
  except Exception as e:row['error']=repr(e)
 rows.append(row);print('PALM_THUMB_MARGIN',yaw,row['passed'],row['contact_error_mm'],flush=True);(P/'palm_target_thumb_margin_screen.json').write_text(json.dumps(dict(samples=rows,scope='Offline endpoint variation; physical friction unchanged, planningmu0.4. No native qualification and no path yet.'),indent=2))
