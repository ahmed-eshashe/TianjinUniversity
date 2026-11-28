from pathlib import Path
import json,sys,datetime
W=Path(__file__).resolve().parent;tag=sys.argv[1];run=W/'datasets'/tag
p=json.loads((run/'progress.json').read_text()) if (run/'progress.json').exists() else {}
report=W/'reports'/f'{tag}.json';done=report.exists();r=json.loads(report.read_text()) if done else None
status=dict(updated=datetime.datetime.now().astimezone().isoformat(),status='recovery_diagnostic_finished' if done else 'recovery_diagnostic_running',active_simulation=not done,active_run=str(run),independent=False,physics_changed=False,original_setup_unchanged=True,live=p,result=r,previous_qualification='v51FAILED4/6attempted,6unattempted')
(W/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
f=Path('/home/omen/Documents/Codex/2026-10-31/tomato-project-handoff/outputs/learning-roadmap.json');d=json.loads(f.read_text());s=next(x for x in d['stages'] if str(x['id'])=='10');s['phase']='Three-knife new-placement gate not passed:4/6attempted. Separate contact-aware approach diagnostic: '+('PASS' if r and r['success'] else 'FAIL' if done else str(p.get('phase','starting')))+'. Reused case,not independent qualification.';d['updated']=status['updated'];d['latest_progress']['learning']=s['phase'];d['pickup_generalization'].update(status=status['status'],active_simulation=not done,active_run=str(run),candidate=str(W));f.write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(dict(done=done,phase=p.get('phase'),sim_s=p.get('sim_s'),loads=p.get('loads'),support_N=p.get('support_N'),hold_s=p.get('hold_s'),result=r)))
