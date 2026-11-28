from pathlib import Path
import json,datetime
W=Path(__file__).resolve().parent
runs=['safe_tripod_validation02','safe_tripod_validation03'];rows=[];active=None;current=None
for tag in runs:
 p=W/'datasets'/tag/'progress.json'
 if p.exists():
  q=json.loads(p.read_text());rows+=q['completed']
  if q.get('current'):active=str(p.parent);current=q['current']
passed=sum(r['success'] for r in rows);now=datetime.datetime.now().astimezone().isoformat()
status=dict(updated=now,status='corrected_grasp_development',active_simulation=bool(current),active_run=active,current=current,development_passed=passed,development_attempted=len(rows),development_planned=6,original_setup_unchanged=True,actor=str(W/'actor_safe_tripod_v02.py'),qualification=False,prior_known_gate='v44 failed:2/4attempted passed,8unattempted',prior_broad_gate='v42 failed:3/4attempted passed,10unattempted')
(W/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
f=Path('/home/omen/Documents/Codex/2026-10-31/tomato-project-handoff/outputs/learning-roadmap.json');d=json.loads(f.read_text());s=next(x for x in d['stages'] if str(x['id'])=='10');s['phase']=f'Corrected grip development: {passed}/{len(rows)} attempted passed; six model/face checks planned. Fresh qualification still pending.';d['latest_progress']['learning']=s['phase'];d['updated']=now;d['pickup_generalization'].update(status=status['status'],active_simulation=status['active_simulation'],active_run=active,candidate=str(W),development=status)
for i in s['items']:
 if i['id']=='10.7':i.update(status='in_progress',evidence=f'Known-model fresh test v44 failed:2/4attempted,8unattempted. Separate correction uses full tripod on identical short/medium handles, positive-elbow approach and bounded geometric board clearance. Development {passed}/{len(rows)}; new prospective reachable-placement qualification required. Original four-family/unseen-narrow gate remains failed.')
f.write_text(json.dumps(d,indent=2)+'\n')
Path('/home/omen/Documents/Codex/RESUME_KNIFE_PICKUP.txt').write_text(f'Active development:{W}\nUser priority:qualify three trained knife models across new placements. Read PLAN.txt and STATUS.json. Latest development {passed}/{len(rows)},6planned;run={active};current={current}. Inspect workers before launch;one native process only. v44 known-model fresh evaluation failed2/4attempted,8unattempted. v45 shared tripod failed0/2;v46 validation01 startup assertions failed before motion;all saved. Native candidate actor_safe_tripod_v02.py corrects elbow branch and board clearance. Frozen v42 and original setup/physics limits unchanged. Qualification remains pending. No attachment or new training.\n')
print(json.dumps(status))
