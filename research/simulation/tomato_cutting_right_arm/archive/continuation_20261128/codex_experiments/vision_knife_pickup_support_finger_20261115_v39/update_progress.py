"""Read-only evaluation monitor plus user-facing status files; never changes the candidate."""
from pathlib import Path
import json,datetime
W=Path(__file__).resolve().parent;run=W/'datasets/support_independent01';progress=json.loads((run/'progress.json').read_text());rows=progress['completed'];done=(run/'results.json').exists();passed=sum(r['success'] for r in rows);current=progress.get('current');failures=[dict(id=r['id'],reason=r['failure']) for r in rows if not r['success']]
groups={(r['family'],r['face']) for r in rows if r['success']};expected={(f,t) for f in ['short','wide','medium','novel'] for t in [0,180]};violations=[r for r in rows if any(t in (r['failure'] or '') for t in ['Contact stop','Blade/'])];qualified=done and len(rows)==14 and passed>=12 and groups==expected and not violations
now=datetime.datetime.now().astimezone().isoformat();status=dict(updated=now,status=('bounded_independent_gate_passed' if qualified else 'independent_gate_not_passed') if done else 'frozen_independent_evaluation',original_setup_unchanged=True,active_simulation=not done,active_run=str(run),frozen_candidate=str(W/'FROZEN_CANDIDATE.json'),independent_passed=passed,independent_attempted=len(rows),independent_planned=14,unattempted=14-len(rows),failures=failures,current=current,independent_gate_passed=qualified,new_development_passes=4,inherited_development_passes=4,inherited_validation_scope='Byte-identical unchanged branches only; not four additional trials.',no_rl_motion_policy=True)
(W/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
p=Path('/home/omen/Documents/Codex/2026-10-31/tomato-project-handoff/outputs/learning-roadmap.json');d=json.loads(p.read_text());d['updated']=now;st=next(x for x in d['stages'] if str(x['id'])=='10');st['phase']=(f'Fresh v39 evaluation: {passed}/{len(rows)} attempted passed, {14-len(rows)} remaining.' if not done else f'Fresh v39 evaluation complete: {passed}/14 pickups passed; '+('bounded generalization gate passed.' if qualified else 'generalization gate remains open.'))
if not done and current:
 ep=next(e for e in json.loads((W/'generalization_curriculum_v01.json').read_text())['episodes'] if e['id']==current)
 lp=run/current/'progress.json';live=json.loads(lp.read_text()) if lp.exists() else {};label={'approach':'approaching','preshape_settle':'setting finger position','descend':'lowering to handle','close':'closing fingers','grip_balance':'checking grip','add_support':'adding middle-finger support','load_transfer':'transferring weight','lift':'lifting','hold':'holding','settle':'settling'}.get(live.get('phase'),'starting')
 st['phase']=f'Fresh trial {len(rows)+1}/14: {ep["family"]} knife, {"opposite face" if ep["rest_roll_deg"] else "first face"} — {label}. {passed} passed so far.'
d['pickup_generalization'].update(candidate=str(W/'FROZEN_CANDIDATE.json'),independent_passed=passed,independent_attempted=len(rows),independent_planned=14,status=status['status'],current_independent_passed=passed,current_independent_attempted=len(rows),current_independent_planned=14,current_failures=failures,active_simulation=not done,independent_gate_passed=qualified,new_development_passes=4,inherited_development_passes=4)
for item in st['items']:
 if item['id']=='10.7':
  item['status']='complete' if qualified else 'in_progress';item['evidence']=f'v39 adds middle-finger support before lifting short/wide knives and preserves the reachable medium-knife grasp. Four new development cases passed lift/3-second hold; four medium cases are inherited through audited unchanged branches, not counted as new runs. Frozen fresh campaign: {passed}/{len(rows)} attempted passed, {14-len(rows)} not yet attempted. Four related knife variants, two flat faces, bounded positions/angles only. No attachment or physical-limit changes. Previous failures retained.'
 if item['id']=='10.4' and qualified:
  item['status']='complete';item['evidence']='Four related knife models, two flat resting faces, and randomized positions/angles within the bounded board region prepared and evaluated. v39 independent gate passed. Arbitrary knives, clutter, tilted/edge rests and the entire board remain outside this qualification.'
d['latest_progress']['learning']=st['phase']+' Learned head RGB-D grasp estimation/selection with engineered motion and real contact; no attachment. Original setup unchanged.'
p.write_text(json.dumps(d,indent=2)+'\n')
compact=dict(passed=passed,attempted=len(rows),planned=14,current=current,done=done,gate_passed=qualified,failures=failures)
if current and (run/current/'progress.json').exists():
 live=json.loads((run/current/'progress.json').read_text());compact['live']={k:live[k] for k in ['phase','sim_s','support_N','hold_s']}
print(json.dumps(compact))
