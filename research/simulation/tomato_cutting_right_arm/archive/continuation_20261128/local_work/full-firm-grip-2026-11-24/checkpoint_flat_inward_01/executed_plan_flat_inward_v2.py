"""Small inward hand motion with a fixed knife pose and observed board manifold."""
from recruitment_screen import *
from plan_flat_inward_geometry_v1 import plan as geometry_plan
from roll_target_board_force_check import check
from fast_full_geometry import GeometryCache

def plan(state,actor_ids,native_board):
 r=geometry_plan(state,actor_ids,mat(state['knife_pose']),beta_end=.01,roll_degrees=0.);g=GeometryCache()
 if not r['passed']:return r
 for n in r['samples']:
  c=n['candidate'];force=check(c,native_board)[0];n['force']=force;ok=force['feasible'];loaded=None
  if ok:
   q=np.array(force['command']);loaded=g.check(np.array(c['arm_q']),q,np.array(c['cutting_pose']));ok=bool(force['opposition']<-.5 and np.all(q>=0) and np.all(q<=caps) and 0<=q[4]-c['joint_rad'][4]<=.028+1e-10 and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002)
  n['passed']=bool(n['passed'] and ok);n['loaded']=loaded;n['path_fraction']=n['u'];n.pop('degrees');n['high_board_force']=force;n['high_board_passed']=ok;r['passed']=bool(r['passed'] and n['passed'])
 r['command_bias']=(np.array(state['target_q'])[actor_ids[7:]]-np.array(r['samples'][0]['contact_q'])).tolist();r['initial_command']=np.array(state['target_q'])[actor_ids[7:]].tolist();r['scope']='Offline flat-knife inward path, fixed initial observed board manifold, board operating target1N inside unchanged0.65–4N safety bounds. No native qualification.'
 return r
if __name__=='__main__':
 prior=json.loads((P/'checkpoint_combined_entry_03/checkpoint_hold_result.json').read_text());state=prior['last'];native=dict(knife_pose=state['knife_pose'],contacts=prior['samples'][-1]['board_contacts']);r=plan(state,ids,native);(P/'flat_inward_v2_preflight.json').write_text(json.dumps(r,indent=2));print('FLAT_PREFLIGHT',r['passed'])
