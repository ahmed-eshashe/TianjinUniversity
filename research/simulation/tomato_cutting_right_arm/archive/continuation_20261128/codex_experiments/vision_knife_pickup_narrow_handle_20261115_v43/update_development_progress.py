from pathlib import Path
import json,datetime
W=Path(__file__).resolve().parent
run=W/'datasets/contact_order_validation01';progress=json.loads((run/'progress.json').read_text());rows=progress['completed'];passed=1+sum(x['success'] for x in rows);attempted=1+len(rows);current=progress['current'];done=(run/'results.json').exists();now=datetime.datetime.now().astimezone().isoformat()
status=dict(updated=now,status='solver_order_development_validation',active_simulation=not done,active_run=str(run),original_setup_unchanged=True,development_passed=passed,development_attempted=attempted,development_planned=6,reused_failure_diagnostic_passes=1,diagnostic_is_independent=False,current=current,failures=[r for r in rows if not r['success']])
if done:status['status']='six_combination_validation_passed' if passed==6 else 'development_validation_failed'
(W/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
p=Path('/home/omen/Documents/Codex/2026-10-31/tomato-project-handoff/outputs/learning-roadmap.json');d=json.loads(p.read_text());st=next(x for x in d['stages'] if str(x['id'])=='10');st['phase']=f'v42 contact-order validation: {passed}/{attempted} completed development pickups passed; 6 planned. Fresh generalization still pending.';d['latest_progress']['learning']=st['phase'];d['updated']=now;d['pickup_generalization'].update(status=status['status'],active_simulation=not done,active_run=str(run),development_passed=passed,development_attempted=attempted,development_planned=6,reused_failure_diagnostic_passes=1,diagnostic_is_independent=False)
p.write_text(json.dumps(d,indent=2)+'\n')
Path('/home/omen/Documents/Codex/RESUME_KNIFE_PICKUP.txt').write_text(f'''Current isolated candidate: {W}
Read STATUS.json and PLAN.txt. One native worker at a time. Current validation is datasets/contact_order_validation01; inspect progress before relaunching. Completed {passed}/{attempted} development passes,6planned; one reused failed case also passed separately as diagnostic, not independent. Original setup unchanged.
Numerical change: documented PhysX solveArticulationContactLast=true, same1920Hz. Physical parameters/controller/limits unchanged. v40 failed frozen fresh trial on force spike;v41 smaller timestep failed support dwell. Both preserved.
After all6development combinations pass, run freeze_contact_order_v01.py; it verifies source, criteria, no attachment, old evidence, and14new test placements seed2026111510. Only then launch order_independent01 with IDs in evaluation_order.json. The14fresh test runner stops if unchanged12/14+everyfamilyface+zero blade/contact violation gate is impossible. Do not fit old test images or count diagnostic as fresh. Finalize with finalize_evaluation_report.py and update_progress.py.
''')
small={k:status[k] for k in ['development_passed','development_attempted','development_planned','current','failures']}
if current and (run/current/'progress.json').exists():
 live=json.loads((run/current/'progress.json').read_text());small['live']={k:live[k] for k in ['phase','sim_s','support_N','hold_s']}
print(json.dumps(small))
