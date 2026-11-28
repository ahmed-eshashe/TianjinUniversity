from recruitment_screen import *
from early_contact_loss_detector_v2 import Detector
from fast_full_geometry import GeometryCache
N=P/'checkpoint_onboard_roll_15';data=json.loads((N/'onboard_roll_physics_tail.json').read_text());plan=json.loads((N/'live_roll_plan.json').read_text());contact=np.array(plan['samples'][0]['contact_q']);upper=np.array(json.loads((N/'adaptive_roll_force_envelope.json').read_text())['upper_bias']);g=GeometryCache();detector=Detector();rows=[]
for state in data:
 flag,mean=detector.update(state['contacts'])
 if not flag:continue
 q=np.array(state['target_q']);before=q[ids[7:]].copy();after=before.copy();after[2:5]=np.minimum(after[2:5]+.002,(contact+upper)[2:5]);q[ids[7:]]=after;geo=g.check(q[ids[:7]],after,mat(state['knife_pose']));ok=bool(np.all(after>=before-1e-9) and np.max(abs(after-before))<=.002+1e-9 and np.all(after<=caps) and after[4]-contact[4]<=.028+1e-9 and not geo['self_intersections'] and not geo['knife_nonhand_intersections'] and geo['board_gap_m']>.003 and geo['blade_gap_m']>.002);rows.append(dict(step=state['step'],passed=ok,mean_loads_N=mean,increment_rad=(after-before).tolist(),geometry=geo));print('BOUNDED_RECOVERY',state['step'],ok,flush=True)
(P/'bounded_support_reflex_v1_audit.json').write_text(json.dumps(dict(passed=bool(rows and all(x['passed'] for x in rows)),samples=rows,scope='One-off0.002rad maximum target recovery inside existing preload/joint/force envelopes; geometry only, native effectiveness unproven.'),indent=2))
