from pathlib import Path
import json
P=Path(__file__).resolve().parent
rows=[]
for p in sorted(P.glob('native_*')):
 if not p.is_dir():continue
 f=p/'palm_result.json'
 if not f.exists():continue
 x=json.loads(f.read_text());s=x.get('samples',[]);v=P/('VALIDATION_'+p.name+'.json');validation=json.loads(v.read_text()) if v.exists() else {}
 rows.append(dict(run=p.name,protocol_passed=x.get('passed'),reason=x.get('reason'),windows=len(s),supported_windows=sum(r['four_contact_support'] for r in s),maximum_palm_N=max([r['loads_N']['palm'] for r in s],default=0),last_state=s[-1]['state'] if s else None,actual_inward_mm=1000*validation['actual_inward_m'] if 'actual_inward_m' in validation else None,final_palm_gap_mm=1000*validation['final_palm_gap_m'] if 'final_palm_gap_m' in validation else None))
(P/'NATIVE_PROGRESS_SUMMARY.json').write_text(json.dumps(dict(trials=rows,firm_grip_qualified=False,training_started=False),indent=2))
for r in rows:print(r)
