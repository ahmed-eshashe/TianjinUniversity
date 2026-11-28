"""Offline small simultaneous seating/roll entry; no native qualification."""
from recruitment_screen import *
from plan_after_roll_lowercurl_v1 import plan as seating_plan
from roll_robust_force_check import check as low_check
from roll_target_board_force_check import check as high_check
from fast_full_geometry import GeometryCache

def plan(state,actor_ids,native_board=None,degrees=1.):
 r=seating_plan(state,actor_ids,mat(state['knife_pose']),beta_end=.01,roll_degrees=degrees);g=GeometryCache()
 if not r['passed']:return r
 for i,n in enumerate(r['samples']):
  c=n['candidate'];low=low_check(c,native_board if i==0 else None)[0];high=high_check(c,native_board if i==0 else None)[0];n['force']=low;n['high_board_force']=high;n['high_board_passed']=False
  checks=[]
  for f in [low,high]:
   if not f['feasible']:checks.append(False);continue
   q=np.array(c['joint_rad']);command=np.array(f['command']);a=g.check(np.array(c['arm_q']),command,np.array(c['cutting_pose']));checks.append(bool(f['opposition']<-.5 and np.all(command>=0) and np.all(command<=caps) and 0<=command[4]-q[4]<=.028+1e-10 and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002))
  n['passed']=bool(n['passed'] and all(checks));n['high_board_passed']=checks[-1];r['passed']=bool(r['passed'] and n['passed']);print('COMBINED_ENTRY',i,n['passed'],flush=True)
 r['command_bias']=(np.array(state['target_q'])[actor_ids[7:]]-np.array(r['samples'][0]['contact_q'])).tolist();r['initial_command']=np.array(state['target_q'])[actor_ids[7:]].tolist();r['scope']='Small planned simultaneous inward/roll entry with fixed authored knife reference; native validation required.'
 return r
if __name__=='__main__':
 state=json.loads((P/'native_recruitment_13/recruitment_result.json').read_text())['last'];r=plan(state,ids);(P/'combined_entry_preflight_v1.json').write_text(json.dumps(r,indent=2));print('RESULT',r['passed'])
