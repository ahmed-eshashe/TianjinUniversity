from recruitment_screen import *
from fast_full_geometry import GeometryCache
c=json.loads((P/'lower_curl_yaw094_margin_audit.json').read_text())['candidate'];source=(P/'palm_target_mu04_force_check.py').read_text();g=GeometryCache();rows=[]
for board_goal in [.75,.85,.95]:
 for palm_min in [.4,.5,.6]:
  for finger_min in [.4,.5,.6]:
   s=source.replace('else 0.,.4,.4,.4,.4,.4','else 0.,'+','.join([str(finger_min)]*5)).replace('[.35 if','['+str(palm_min)+' if').replace('rhs=np.r_[rhs,4.,-.65]','rhs=np.r_[rhs,'+str(board_goal+.025)+',-'+str(board_goal-.025)+']').replace(' for on_board in [True,False]:',' if closing_sign>0:hi[4]=min(hi[4],.028*STIFF[4])\n for on_board in [True,False]:');ns={'__name__':'offline_margin_scan'};exec(compile(s,'offline_margin_scan','exec'),ns);f=ns['check'](c)[0];row=dict(board_goal_N=board_goal,palm_min_N=palm_min,finger_min_N=finger_min,force=f,passed=False)
   if f['feasible']:
    a=g.check(np.array(c['arm_q']),np.array(f['command']),np.array(c['cutting_pose']));row.update(loaded_geometry=a,passed=bool(f['opposition']<-.5 and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002))
   rows.append(row);print('SUPPORTED_MARGIN',board_goal,palm_min,finger_min,row['passed'],flush=True)
(P/'lowercurl_supported_margin_scan.json').write_text(json.dumps(dict(candidate=c,samples=rows,scope='Offline force target preferences inside unchanged physical and native safety bounds. Native validation required.'),indent=2))
