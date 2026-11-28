"""Authored initial board-pivot path; never recenters on live slip."""
from recruitment_screen import *
from plan_combined_entry_v2 import plan as original_plan
from roll_robust_force_check import check as low_check
from roll_target_board_force_check import check as high_check
from fast_full_geometry import GeometryCache

def plan(state,actor_ids,native_board=None,degrees=.5):
 assert native_board is not None,'Initial observed board contacts required'
 r=original_plan(state,actor_ids,native_board,degrees)
 if not r['passed']:return r
 K0=mat(state['knife_pose']);contacts=native_board['contacts'];valid=[ct for ct in contacts if ct['force_N']>1e-6 and np.array(ct['normal'])[2]>.99]
 assert valid
 # Blade points extend toward negative knife-local X. Choose the observed
 # blade-side endpoint before execution; keep this reference fixed throughout.
 pivot=min(valid,key=lambda ct:(K0[:3,:3].T@(np.array(ct['point'])-K0[:3,3]))[0]);worldpivot=np.array(pivot['point']);localpivot=K0[:3,:3].T@(worldpivot-K0[:3,3]);g=GeometryCache();seed=np.array(state['q'])[actor_ids[:7]]
 for i,n in enumerate(r['samples']):
  c=n['candidate'];K=np.array(c['cutting_pose']);X=np.linalg.inv(K)@np.array(n['hand_world']);desired=worldpivot-K[:3,:3]@localpivot
  # Preserve the original lowest-vertex height constraint. The pivot fixes XY.
  if i:K[:2,3]=desired[:2]
  H=K@X;seed,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed)
  c.update(cutting_pose=K.tolist(),arm_q=seed.tolist());n['hand_world']=H.tolist();n['geometry']=g.check(seed,np.array(c['joint_rad']),K)
  low=low_check(c,native_board if i==0 else None)[0];high=high_check(c,native_board if i==0 else None)[0];n['force']=low;n['high_board_force']=high;checks=[]
  for f in [low,high]:
   if not f['feasible']:checks.append(False);continue
   q=np.array(c['joint_rad']);command=np.array(f['command']);a=g.check(seed,command,K);checks.append(bool(f['opposition']<-.5 and np.all(command>=0) and np.all(command<=caps) and 0<=command[4]-q[4]<=.028+1e-10 and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002))
  n['passed']=bool(n['passed'] and all(checks) and pe<.0003 and re<.003 and abs(seed[5])<=.9 and seed[1]<=1.9 and n['geometry']['passed']);n['high_board_passed']=checks[-1];n['pivot_world']=worldpivot.tolist();n['pivot_height_error_m']=float((K[:3,:3]@localpivot+K[:3,3]-worldpivot)[2]);r['passed']=bool(r['passed'] and n['passed'])
 r['fixed_initial_board_pivot_world']=worldpivot.tolist();r['fixed_initial_board_pivot_local']=localpivot.tolist();r['scope']='Authored board-pivot XY path fixed from initial observed blade-side board contact. Original height, force, geometry, and tracking limits retained; no live recentering. Offline planning only.'
 return r

if __name__=='__main__':
 source=P/'checkpoint_combined_entry_03';prior=json.loads((source/'checkpoint_hold_result.json').read_text());state=prior['last'];native=dict(knife_pose=state['knife_pose'],contacts=prior['samples'][-1]['board_contacts']);r=plan(state,ids,native);(P/'combined_board_pivot_v1_preflight.json').write_text(json.dumps(r,indent=2));print('PIVOT_PREFLIGHT',r['passed'])
