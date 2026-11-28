from pathlib import Path
import json,sys,numpy as np
P=Path(__file__).resolve().parent;pulse_name,control_name=sys.argv[1:3];runs={name:[json.loads(x) for x in (P/name/'wrist_probe_progress.jsonl').read_text().splitlines()] for name in [pulse_name,control_name]};a,b=runs[pulse_name],runs[control_name];keys=['control_index','command_rad','arm_command_rad','knife_pose','hand_pose','q','target_q','loads_N','board_support_N'];n=min(60,len(a),len(b));different=[i for i in range(n) if any(a[i][k]!=b[i][k] for k in keys)];report=dict(pulse=pulse_name,control=control_name,compared_pre_pulse_windows=n,exact_pre_pulse_match=bool(n==60 and not different),different_pre_pulse_windows=different,calibrated_controller_gain=False,firm_grip_qualified=False,training_started=False,scope='One matched comparison. Causal interpretation requires matched pre-pulse records; persistent settling or return changes prevent treating a ratio as a general control gain.',windows={})
parts=['thumb','index','middle','ring']
for label,low,high in [('baseline',1.5,3),('outward_hold',6.5,8),('return_hold',11.5,13)]:
 stats={}
 for name,rows in runs.items():
  w=[r for r in rows if low<=r['control_index']/20<high];stats[name]=dict(samples=len(w),forces={p:float(np.mean([r['loads_N'][p] for r in w])) for p in parts} if w else {},board_N=float(np.mean([r['board_support_N'] for r in w])) if w else None,knife_position_m=np.mean([r['knife_pose'][:3] for r in w],axis=0).tolist() if w else None,hand_position_m=np.mean([r['hand_pose'][:3] for r in w],axis=0).tolist() if w else None)
 report['windows'][label]=stats
if all(report['windows'][k][name]['samples']==30 for k in report['windows'] for name in runs):
 baseline=report['windows']['baseline'];report['pulse_minus_control_change_N']={k:{part:(report['windows'][k][pulse_name]['forces'][part]-baseline[pulse_name]['forces'][part])-(report['windows'][k][control_name]['forces'][part]-baseline[control_name]['forces'][part]) for part in parts} for k in ['outward_hold','return_hold']}
report['support']={name:dict(windows=len(rows),supported=sum(r['four_contact_support'] for r in rows)) for name,rows in runs.items()};(P/(control_name+'_matched_comparison.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
