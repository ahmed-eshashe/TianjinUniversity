from pathlib import Path
import json,sys,hashlib,ast,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;N=P/sys.argv[1];O=P.parent/'open-finger-approach-2026-11-24';B=P.parent/'grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23/native_release_orientation_27';W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');bad=[]
for mf in [O/'baseline_hashes.json',P.parent/'wrist-delayed-closure-2026-11-24/native_delayed_closure_02_hashes.json',O/'native_open_reach_02_hashes.json',B.parent/'native_release_orientation_27_hashes.json']:
 for f,h in json.loads(mf.read_text()).items():
  if hashlib.sha256(Path(f).read_bytes()).hexdigest()!=h:bad.append(f)
def funcs(s):return {x.name:ast.dump(x,include_attributes=False) for x in ast.walk(ast.parse(s)) if isinstance(x,ast.FunctionDef)}
s=(N/'executed_source.py').read_text().replace((N/'isolated_tick_injection.txt').read_text(),'');a=funcs(s);b=funcs((W/'actor_guarded_approach_v02.py').read_text());physics={f:json.loads((N/f).read_text())==json.loads((B/f).read_text()) for f in ['runtime_knife_materials.json','solver_order_audit.json']};args=json.loads((N/'launch_args.json').read_text());original=json.loads((B/'launch_args.json').read_text());diff=[k for k in args if args[k]!=original[k]];assert not bad and all(a.get(k)==v for k,v in b.items()) and all(physics.values()) and diff==['output']

r=json.loads((N/'delayed_closure_result.json').read_text());rows=r['samples'];trajectory=json.loads((N/'trajectory.json').read_text());ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];cmd=np.array([x['target_q'] for x in trajectory]);delta=abs(np.diff(cmd[:,ids],axis=0));early=[x for x in trajectory if x['phase'] in ['approach','preshape_settle','descend','open_at_handle','wrist_clearance_reposition']];checks=dict(baseline_preserved=not bad,physics_preserved=all(physics.values()),ring_little_open_through_reposition=bool(early) and all(np.max(abs(np.array(x['target_q'])[ids[11:13]]-.1))<1e-6 for x in early),arm_slew=bool(delta[:,:7].max()<=.040001),hand_slew=bool(delta[:,7:].max()<=.020001),part_force_caps=all(all(x['loads_N'][k]<=v for k,v in zip(['palm','thumb','index','middle','ring','pinky'],[4,8,4,4,4,4])) for x in rows),board_force=all(.65<=x['board_support_N']<=4 for x in rows),clearance=all(x['board_gap_m']>0 and x['blade_gap_m']>.002 for x in rows),unselected_contact_absent=all(all(x['loads_N'][k]<.05 for k in ['thumb','index','middle','ring']) for x in rows))
latched=False;lost=0;timely=True
for i,x in enumerate(rows):
 latched=latched or x['loads_N']['pinky']>.3;lost=lost+1 if latched and x['loads_N']['pinky']<=.3 else 0
 if lost>4 and i!=len(rows)-1:timely=False
checks['support_stop_timely']=timely
hold=bool(len(rows)>=60 and all(x['loads_N']['pinky']>.3 and x['knife_position_error_m']<.001 and x['knife_rotation_error_rad']<.005 for x in rows[-60:]))
report=dict(stage_passed=r['passed'],reason=r['reason'],checks=checks,three_second_initial_support_recomputed=hold,firm_grip_qualified=False,training_started=False,scope='Original-start reach and delayed little-finger acquisition only; no palm or lift proof')
(P/('VALIDATION_PREFIX_'+N.name+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert not r['passed'] or hold
