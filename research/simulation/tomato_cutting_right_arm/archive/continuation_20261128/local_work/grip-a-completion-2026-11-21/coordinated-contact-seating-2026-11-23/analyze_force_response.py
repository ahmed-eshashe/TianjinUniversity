from pathlib import Path
import json,sys,numpy as np
P=Path(__file__).resolve().parent;n=P/sys.argv[1];result=json.loads((n/'force_response_result.json').read_text());rows=result['samples'];parts=['palm','thumb','index','middle','ring','pinky'];analyses=[]
def values(seq):return np.array([[r['board_support_N'],*[r['loads_N'][p] for p in parts]] for r in seq])
for pulse in result['pulses']:
 start=60+66*pulse['index'];before=[r for r in rows if start-20<=r['control_index']<start];during=[r for r in rows if start<=r['control_index']<start+5];after=[r for r in rows if start+46<=r['control_index']<start+66];complete=len(before)==20 and len(during)==5 and len(after)==20;r=dict(pulse=pulse,complete_windows=complete)
 if complete and pulse['accepted']:
  a,b,c=values(before),values(during),values(after);r.update(before_mean_N=a.mean(0).tolist(),before_std_N=a.std(0).tolist(),pulse_delta_N=(b.mean(0)-a.mean(0)).tolist(),late_return_delta_N=(c.mean(0)-a.mean(0)).tolist(),all_support_preserved=all(x['four_contact_support'] for x in before+during+after))
 analyses.append(r)
summary=dict(samples=analyses,column_order=['board',*parts],scope='Single-run local pulse responses; return offsets expose hysteresis. No trained policy/model and no extrapolation to different grasps. Validate command isolation and support before interpreting responses.')
(P/(n.name+'_pulse_analysis.json')).write_text(json.dumps(summary,indent=2));print(json.dumps([dict(part=r['pulse']['part'],delta_rad=r['pulse']['delta_rad'],complete=r['complete_windows'],force_delta_N=r.get('pulse_delta_N'),return_offset_N=r.get('late_return_delta_N')) for r in analyses],indent=2))
