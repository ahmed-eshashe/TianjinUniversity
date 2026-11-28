from recruitment_screen import *
from scipy.optimize import brentq
sys.path.insert(0,str(D))
from full_geometry import full_check

def plan(state,actor_ids):
 K=mat(state['knife_pose']);H=mat(state['hand_pose']);relative=np.linalg.inv(K)@H;R=relative[:3,:3];t=relative[:3,3];qactual=np.array(state['q'])[actor_ids[7:]];command=np.array(state['target_q'])[actor_ids[7:]];seed=np.array(state['q'])[actor_ids[:7]];a=m.audit(R,t,qactual)['right_rh_hand_base_link']['handle'];direction=np.array(a['b_m'])-a['a_m'];direction/=np.linalg.norm(direction);rows=[];fit=qactual.copy();bias=None
 for distance in np.linspace(0,.004,41):
  tt=t+distance*direction
  for j,digit in enumerate(['thumb','index','middle','ring','pinky'],1):
   def gap(angle):
    z=fit.copy();z[j]=angle;return digit_gap(R,tt,z,digit)[0]-.00005
   lo=max(.000001,fit[j]-.05);hi=min(caps[j]-1e-6,fit[j]+.05);assert gap(lo)>0 and gap(hi)<0,'First-contact branch unavailable';fit[j]=brentq(gap,lo,hi,xtol=1e-10)
  if bias is None:bias=command-fit
  cmd=fit+bias;X=H.copy();X[:3,3]=K[:3,:3]@tt+K[:3,3];seed,pe,re=m.hand.kin.solve(X[:3,3]+X[:3,:3]@np.array([0,0,.065]),X[:3,:3],seed);check=full_check(seed,fit,K);world=m.world(R,tt,cmd);bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for vs in world.values() for v in vs);bl=min(convex_distance(v,b)['distance_m'] for vs in world.values() for v in vs for b in m.blade);bad=[]
  for x,vs in world.items():
   dx=next((d for d in ['thumb','index','middle','ring','pinky'] if d in x),None)
   if dx is None:continue
   for y,ys in world.items():
    if dx in y or y=='right_rh_hand_base_link':continue
    if max(overlap_radius(v,w) for v in vs for w in ys)>1e-6:bad.append([x,y])
  ok=bool(check['passed'] and pe<.0003 and re<.003 and abs(seed[5])<=.9 and seed[1]<=1.9 and bg>.003 and bl>.002 and not bad and np.all(cmd>=0) and np.all(cmd<=caps));rows.append(dict(distance_m=float(distance),arm_q=seed.tolist(),contact_q=fit.tolist(),hand_command=cmd.tolist(),hand_world=X.tolist(),full_geometry=check,loaded_board_gap_m=bg,loaded_blade_gap_m=bl,cross_digit_intersections=bad,passed=ok))
  if not ok:break
 return dict(passed=len(rows)==41 and all(x['passed'] for x in rows),samples=rows,command_bias=bias.tolist(),initial_command=command.tolist(),scope='Isolated 4mm palmward prefix, loaded geometry and full robot. No force qualification or authorization to skip native guards.')
if __name__=='__main__':
 n=P/sys.argv[1];r=json.loads((n/'recruitment_result.json').read_text());assert r['passed'];x=plan(r['last'],ids);(P/'palm_prefix4_preflight.json').write_text(json.dumps(x,indent=2));print(x['passed'])
