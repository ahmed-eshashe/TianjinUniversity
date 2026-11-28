from pathlib import Path
import json,sys,numpy as np
P=Path(__file__).resolve().parent
results={}
for name in sys.argv[1:]:
 r=json.loads((P/name/'open_result.json').read_text());rows=r['samples'];start=json.loads((P/name/'open_measured_start.json').read_text());stages=json.loads((P/name/'probe_schedule.json').read_text());metrics={}
 def meanpos(s):return np.mean([x['knife_pose'][:3] for x in s],axis=0)
 for stage in stages:
  tag=stage['name'];s=[x for x in rows if x['stage']==tag]
  if not s:continue
  end=s[-1]['elapsed_s'];tail=[x for x in s if x['elapsed_s']>=end-.5]
  before=[x for x in rows if s[0]['elapsed_s']-.55<=x['elapsed_s']<s[0]['elapsed_s']]
  metrics[tag]=dict(samples=len(s),last_stage_time_s=s[-1]['stage_time_s'],mean_final_position_m=meanpos(tail).tolist(),shift_from_preceding_window_mm=((meanpos(tail)-meanpos(before))*1000).tolist() if before else None,minimum_ring_N=min(x['loads_N']['ring'] for x in s),all_supported=all(x['four_contact_support'] for x in s))
 effects={}
 for tag in metrics:
  if not tag.endswith('_hold') or tag=='initial_hold':continue
  probe=tag[:-5];ramp=probe+'_ramp';rec=probe+'_recovery';rs=[x for x in rows if x['stage']==ramp];before=[x for x in rows if rs[0]['elapsed_s']-.55<=x['elapsed_s']<rs[0]['elapsed_s']]
  if not before:continue
  origin=meanpos(before);eff=np.array(metrics[tag]['mean_final_position_m'])-origin
  effects[probe]=dict(knife_delta_mm=(eff*1000).tolist(),recovery_residual_mm=((np.array(metrics[rec]['mean_final_position_m'])-origin)*1000).tolist() if rec in metrics else None,complete=rec in metrics and metrics[rec]['last_stage_time_s']>1.9)
 result=dict(passed=r['passed'],reason=r['reason'],elapsed_s=rows[-1]['elapsed_s'] if rows else None,all_supported=all(x['four_contact_support'] for x in rows),max_position_mm=max(x['knife_position_error_m'] for x in rows)*1000 if rows else None,stages=metrics,effects=effects);results[name]=result
(P/'probe_analysis.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps({n:{k:v for k,v in r.items() if k!='stages'} for n,r in results.items()},indent=2))
