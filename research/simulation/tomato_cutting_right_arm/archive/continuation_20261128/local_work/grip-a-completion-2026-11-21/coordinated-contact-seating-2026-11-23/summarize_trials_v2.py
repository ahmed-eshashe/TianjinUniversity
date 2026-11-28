from pathlib import Path
import json
P=Path(__file__).resolve().parent;rows=[]
for n in sorted(P.glob('native_*')):
 if not n.is_dir():continue
 progress=n/'palm_progress.jsonl';result=n/'palm_result.json';interruption=n/'interruption_record.json'
 if not progress.exists():continue
 samples=[json.loads(x) for x in progress.read_text().splitlines()];r=json.loads(result.read_text()) if result.exists() else {};interrupted=json.loads(interruption.read_text()) if interruption.exists() else {};gapfile=P/(n.name+'_gap.json');gap=json.loads(gapfile.read_text()) if gapfile.exists() else {};vfile=P/('VALIDATION_'+n.name+'.json');v=json.loads(vfile.read_text()) if vfile.exists() else {}
 rows.append(dict(run=n.name,status='interrupted' if interrupted else ('complete' if result.exists() else 'running_or_incomplete'),protocol_passed=r.get('passed',False),reason=interrupted.get('reason',r.get('reason')),windows=len(samples),supported_windows=sum(x['four_contact_support'] for x in samples),final_elapsed_s=samples[-1]['elapsed_s'] if samples else None,final_path_fraction=samples[-1]['path_fraction'] if samples else None,maximum_palm_N=max((x['loads_N']['palm'] for x in samples),default=0),final_actual_inward_mm=gap.get('actual_inward_mm',v.get('actual_inward_m',0)*1000 if 'actual_inward_m' in v else None),validation_present=bool(v)))
(P/'NATIVE_PROGRESS_SUMMARY_V2.json').write_text(json.dumps(dict(trials=rows,firm_grip_qualified=False,training_started=False,scope='Research status only; protocol pass is not firm grip qualification.'),indent=2));print(json.dumps(rows[-4:],indent=2))
